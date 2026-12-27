"""야구 선수 3D 캐릭터: 이름·번호·투타만 주면 만들어지는 관절 인형."""
import bpy, math, random, zlib, os, json, tempfile
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); F=HERE+'/fonts/'; TEX=tempfile.mkdtemp()+'/'

_mats={}
def lin(c):
    if isinstance(c,str):
        c=c.lstrip('#'); c=[int(c[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c[:3])+(1,)
def mat(name,color=None,rough=.6,img=None,emit=0,metal=0,coat=0,sheen=0):
    if name in _mats: return _mats[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat
    if color: b.inputs['Base Color'].default_value=lin(color); m.diffuse_color=lin(color)
    if img:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); t.extension='CLIP'
        nt.links.new(t.outputs['Color'],b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
        if emit: nt.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    elif emit: b.inputs['Emission Color'].default_value=lin(color); b.inputs['Emission Strength'].default_value=emit
    _mats[name]=m; return m

class Geo:
    """여러 도형을 재질별로 한 메시에 모은다"""
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv={};s.mats=[]
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s,vs,fs,m,X=None,uvs=None):
        o=len(s.v); s.v+=[(X@V(p)) if X else V(p) for p in vs]; i=s.mi(m)
        for f in fs:
            if uvs: s.uv[len(s.f)]=[uvs[k] for k in f]
            s.f.append([k+o for k in f]); s.m.append(i)
    def lathe(s,prof,m,X=None,seg=28,cap=True,a0=0,a1=2*math.pi,off=0,uv=False,cy=None):
        """prof: (z, rx, ry[, y중심]) 목록. 부드럽게 보간"""
        P=spline(prof) if len(prof)>2 else [tuple(p)+(0,)*(4-len(p)) for p in prof]
        full=abs(a1-a0-2*math.pi)<1e-6; n=seg if full else seg+1; vs=[];uvs=[]
        z0,z1=P[0][0],P[-1][0]
        for z,rx,ry,yc in P:
            for i in range(n):
                a=a0+(a1-a0)*i/seg
                vs.append(((rx+off)*math.cos(a),(ry+off)*math.sin(a)+yc,z)); uvs.append((i/seg,(z-z0)/(z1-z0)))
        fs=[]
        for r in range(len(P)-1):
            for i in range(seg):
                j=(i+1)%n if full else i+1
                fs.append((r*n+i,r*n+j,(r+1)*n+j,(r+1)*n+i))
        if cap and full:
            for r,rev in((0,1),(len(P)-1,0)):
                c=len(vs); vs.append((0,P[r][3],P[r][0])); uvs.append((.5,.5))
                for i in range(n):
                    t=(r*n+i,r*n+(i+1)%n,c); fs.append(t[::-1] if rev else t)
        s.add(vs,fs,m,X,uvs if uv else None)
    def ell(s,c,r,m,X=None,seg=20,rings=12,R=None,test=None):
        if not hasattr(r,'__len__'): r=(r,r,r)
        T=M.Translation(c)@(R.to_4x4() if R else M())@M.Diagonal((*r,1))
        vs=[];fs=[]
        for j in range(rings+1):
            p=math.pi*j/rings
            for i in range(seg):
                a=2*math.pi*i/seg; vs.append((math.sin(p)*math.cos(a),math.sin(p)*math.sin(a),math.cos(p)))
        for j in range(rings):
            for i in range(seg):
                f=(j*seg+i,(j+1)*seg+i,(j+1)*seg+(i+1)%seg,j*seg+(i+1)%seg)
                if test:
                    q=sum((V(vs[k]) for k in f),V())/4
                    if not test(q): continue
                fs.append(f)
        s.add(vs,fs,m,(X@T) if X else T)
    def tube(s,pts,r,m,X=None,seg=10,flat=1):
        pts=[V(p) for p in pts]; vs=[];fs=[];n=len(pts)
        for k,p in enumerate(pts):
            d=(pts[min(k+1,n-1)]-pts[max(k-1,0)]).normalized(); u=d.cross(V((0,0,1)));
            if u.length<.05:u=d.cross(V((0,1,0)))
            u.normalize(); w=u.cross(d); rr=r[k] if hasattr(r,'__len__') else r
            for i in range(seg):
                a=2*math.pi*i/seg; vs.append(p+u*rr*math.cos(a)+w*rr*flat*math.sin(a))
        for k in range(n-1):
            for i in range(seg): fs.append((k*seg+i,k*seg+(i+1)%seg,(k+1)*seg+(i+1)%seg,(k+1)*seg+i))
        s.add(vs,fs,m,X)
        e=r if not hasattr(r,'__len__') else None
        s.ell(pts[0],r[0] if e is None else e,m,X,10,6); s.ell(pts[-1],r[-1] if e is None else e,m,X,10,6)
    def box(s,c,h,m,X=None):
        c=V(c); vs=[c+V((x*h[0],y*h[1],z*h[2])) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
        s.add(vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,X)
    def obj(s,name,coll=None,smooth=True):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m); me.polygons.foreach_set('use_smooth',[smooth]*len(s.f))
        if s.uv:
            u=me.uv_layers.new()
            for i,uvs in s.uv.items():
                for k,l in enumerate(me.polygons[i].loop_indices): u.data[l].uv=uvs[k]
        me.update()
        if smooth: me.set_sharp_from_angle(angle=math.radians(50))
        o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o)
        o.rotation_mode='QUATERNION'; return o

def spline(P,n=5):
    P=[tuple(p)+(0,)*(4-len(p)) for p in P]; out=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for k in range(n):
            t=k/n; q=[]
            for w in range(4):
                if w==0: q.append(b[0]+(c[0]-b[0])*t); continue
                m1=(c[w]-a[w])/2; m2=(d[w]-b[w])/2; t2,t3=t*t,t*t*t
                q.append((2*t3-3*t2+1)*b[w]+(t3-2*t2+t)*m1+(-2*t3+3*t2)*c[w]+(t3-t2)*m2)
            out.append(tuple(q))
    return out+[P[-1]]

# ---- 글자 그림 ----
def deco(key,W,H,items):
    p=TEX+key+'.png'
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for txt,font,size,y,fill,stroke,sw in items:
        f=ImageFont.truetype(F+font,size)
        while d.textlength(txt,font=f)>W*.94 and size>20: size-=4; f=ImageFont.truetype(F+font,size)
        d.text((W/2,y),txt,font=f,fill=fill,anchor='mm',stroke_width=sw,stroke_fill=stroke)
    # 투명 부분의 색을 테두리색으로 채워 가장자리 번짐을 막음
    bg=Image.new('RGBA',(W,H),items[0][5] if items[0][6] else items[0][4]); bg.putalpha(im.getchannel('A')); bg2=Image.new('RGBA',(W,H),(0,0,0,0))
    rgb=Image.alpha_composite(Image.new('RGBA',(W,H),items[0][5] if items[0][6] else items[0][4]),im).convert('RGB'); rgb.putalpha(im.getchannel('A')); rgb.save(p); return p

TEAMS=json.load(open(HERE+'/uniforms.json',encoding='utf8')); OPP=TEAMS.pop('opp')
SKIN=['#F3CBA6','#EDBE95','#E3AE84','#DBA67E','#F6D3B4']
HAIR=['#17120F','#211812','#2E2018','#120F10']

TORSO=[(.022,.207,.167),(.10,.215,.172),(.24,.235,.178),(.36,.24,.17),(.45,.19,.135),(.50,.105,.09)]
class Char:
    PARTS=('pelvis','torso','head','uarmL','uarmR','farmL','farmR','handL','handR','thighL','thighR','shinL','shinR','footL','footR')
    def __init__(s,name,num,team,throws='R',bats='R',gear='cap',glove=False,batting=False,seed=None,mouth='smile'):
        s.name=name;s.num=num;s.throws=throws;s.bats=bats
        T=TEAMS[team]; rnd=random.Random(zlib.crc32((name+num).encode()) if seed is None else seed)
        s.look=dict(skin=rnd.choice(SKIN),hair=rnd.choice(HAIR),style=rnd.choice(['short','short','side','curly','long']),
            build=rnd.uniform(.90,1.16),h=rnd.uniform(.95,1.06),eye=rnd.uniform(.88,1.1),brow=rnd.uniform(-.25,.35),browt=rnd.uniform(.8,1.35),
            face=rnd.uniform(.95,1.06),socks=rnd.random()<.45,band=rnd.random()<.5,black=rnd.random()<.25,cheek=False)
        L=s.look; B=L['build']; s.H=L['h']; s.B=B
        c=s.coll=bpy.data.collections.new(name+num); bpy.context.scene.collection.children.link(c)
        k=team+'_'; J=mat(k+'jersey',T['jersey'],.75); TR=mat(k+'trim',T['trim'],.7); SL=mat(k+'sleeve',T['sleeve'],.7); PA=mat(k+'pants',T['pants'],.75)
        CP=mat(k+'cap',T['cap'],.7); BR=mat(k+'brim',T['brim'],.65); BE=mat(k+'belt',T['belt'],.35); SO=mat(k+'sock',T['sock'],.8); SH=mat(k+'shoe',T['shoe'],.35)
        SK=mat('skin'+L['skin'],L['skin'],.5); HR=mat('hair'+L['hair'],L['hair'],.45,coat=.2); WH=mat('white','#FFFFFF',.4); GOLD=mat('gold','#E9B44A',.3,metal=.8)
        BK=mat('black','#0D0B0C',.12,coat=1); LE=mat('leather','#9A5A28',.5); LE2=mat('leather2','#5E3314',.5); LIP=mat('lip','#7A2B25',.6); CH=mat('cheek'+L['skin'],tuple(a*.93+b*.07 for a,b in zip([int(L['skin'][i:i+2],16)/255 for i in(1,3,5)],(.95,.15,.15))),.6)
        GL=mat('batglove'+team,T['trim'],.5)
        s.o={}
        def fin(g,n): s.o[n]=g.obj(name+'_'+n,c)
        # 골반 (원점 = 골반 중심)
        g=Geo(); g.lathe([(-.115,.11,.115),(-.07,.185,.155),(0,.205*1.0,.165),(.06,.198,.16)],PA,M.Diagonal((B,B,1,1)))
        g.lathe([(.035,.206,.168),(.05,.212,.174),(.075,.212,.174),(.09,.204,.166)],BE,M.Diagonal((B,B,1,1))); g.box((0,-.174*B,.062),(.026,.006,.018),GOLD); fin(g,'pelvis')
        # 몸통 (원점 = 허리)
        g=Geo(); S=M.Diagonal((B,B,1,1)); g.lathe(TORSO,J,S,40)
        g.lathe([(.018,.209,.169),(.028,.214,.173),(.040,.211,.171)],J,S,40)
        g.lathe([(.44,.075,.075),(.50,.078,.078),(.60,.078,.078)],SK,None,18)
        # 앞섶과 목 장식
        ys=[(z,-(sy)*B-.002) for z,_,sy,_ in spline(TORSO)]
        g.tube([(0,y,z) for z,y in ys if z<.46],.006,TR,None,8)
        g.lathe([(.462,.166,.122),(.475,.16,.119),(.488,.13,.104),(.497,.112,.095)],TR,S,30,cap=False,off=.004)
        for z in(.09,.19,.29,.385): 
            y=min(ys,key=lambda q:abs(q[0]-z))[1]; g.ell((.0,y-.005,z),(.011,.005,.011),TR,None,10,6)
        def patch(z0,z1,ac,half,img,off=.004):
            P=[p for p in spline(TORSO,12) if z0<=p[0]<=z1]
            g.lathe([P[0]]+P[1:-1:3]+[P[-1]],img,S,24,False,ac-half,ac+half,off,True)
        sz=T['logo']; lg=deco(k+'logo',760,200,[(sz[0],sz[1],sz[2],100,T['logoFill'],T['logoEdge'],T.get('logoWidth',9))])
        patch(.255,.375,-math.pi/2,1.02,mat(k+'logo',img=lg,rough=.6),.0095)
        bk=deco(k+'bk_'+name+num,600,640,[(name,'bh.ttf',165,86,T['txt'],T['txt'],0),(num,'gr.ttf',430,400,T['txt'],T['edge'],16)])
        patch(.05,.43,math.pi/2,.86,mat(k+'bk'+name+num,img=bk,rough=.6)); fin(g,'torso')
        # 머리 (원점 = 목 위, 중심은 z=.27)
        g=Geo(); f=L['face']; R=(.275*f,.262,.275); C=V((0,-.01,.27))
        g.ell(C,R,SK,None,36,24); g.ell(C+V((0,-.03,-.10)),(.215*f,.20,.17),SK,None,28,18)
        for x in(-1,1): g.ell(C+V((x*.272*f,.015,-.035)),(.04,.055,.07),SK,None,14,10); g.ell(C+V((x*.288*f,.0,-.035)),(.022,.032,.045),CH,None,12,8)
        def on(x,z,d=0):
            q=1-(x/R[0])**2-(z/R[2])**2; return C+V((x,-R[1]*math.sqrt(max(q,0))-d,z))
        e=L['eye']
        for x in(-1,1):
            p=on(x*.098,-.03,-.012); g.ell(p,(.030*e,.020,.043*e),BK,None,18,12); g.ell(p+V((x*-.002+.009,-.0185,.017)),(.009,.004,.011),WH,None,10,8); g.ell(p+V((-.009,-.0185,-.014)),(.005,.003,.006),WH,None,8,6)
            b=[on(x*(.055+.085*t),.055+L['brow']*.05*(t-.5)+.018*math.sin(math.pi*t),-.002) for t in(0,.25,.5,.75,1)]
            g.tube(b,[.007*L['browt'],.011*L['browt'],.012*L['browt'],.010*L['browt'],.006*L['browt']],HR,None,8)
            if L['cheek']: g.ell(on(x*.158,-.105,-.0005),(.034,.0035,.022),CH,None,16,8,Q((0,0,1),x*.62).to_matrix())
            if L['black']: g.tube([on(x*.075,-.088,-.001),on(x*.125,-.088,-.001)],.007,BK,None,6)
        g.ell(on(0,-.075,-.004),(.026,.026,.022),SK,None,14,10)
        def low(x,z): # 턱 쪽 표면
            q=1-(x/(.215*f))**2-((z+.10)/.17)**2; a=C.y-.03-.20*math.sqrt(max(q,0)); return V((x,min(a,on(x,z).y)-.001,C.z+z))
        if mouth=='smile': g.tube([low(x*.058,-.150+.022*x*x) for x in(-1,-.6,-.2,.2,.6,1)],.0065,LIP,None,8)
        elif mouth=='focus': g.tube([low(x*.036,-.148) for x in(-1,0,1)],.0065,LIP,None,8)
        else:
            vs=[];n=14
            for i in range(n+1): x=-1+2*i/n; vs+=[low(x*.075,-.128+.008*x*x)+V((0,-.004,0)),low(x*.075,-.128-.068*math.sqrt(1-x*x)+.008*x*x)+V((0,-.004,0))]
            g.add(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],LIP)
            vs=[]
            for i in range(n+1): x=-1+2*i/n; vs+=[low(x*.066,-.130+.006*x*x)+V((0,-.007,0)),low(x*.066,-.130-.018*math.sqrt(1-x*x))+V((0,-.007,0))]
            g.add(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],WH)
        # 머리카락: 뒤통수·옆머리
        st=L['style']; lowz={'short':-.30,'side':-.42,'curly':-.30,'long':-.62}[st]
        g.ell(C+V((0,.012,.0)),(R[0]*1.045,R[1]*1.06,R[2]*1.04),HR,None,40,26,None,lambda q:q.y>(-.30 if q.z>-.05 else .02 +.3*(-q.z if st!='side' else -q.z*.4)) and q.z>lowz)
        for x in(-1,1): g.ell(C+V((x*.262*f,-.075,-.01)),(.022,.030,.06),HR,None,12,8)
        if st=='curly':
            r2=random.Random(5)
            for i in range(110):
                a=r2.uniform(-.25,math.pi+.25); z=r2.uniform(-.14,.05); q=math.sqrt(1-(z/.29)**2); g.ell(C+V((.279*f*q*math.cos(a),.02+.268*q*math.sin(a),z)),r2.uniform(.024,.034),HR,None,8,6)
        # 모자/헬멧
        hel=gear=='helmet'; CC=mat(k+'helmet',T['cap'],.18,coat=1) if hel else CP; u=1.10 if hel else 1.075
        zc=.07
        g.ell(C+V((0,.012,.012)),(R[0]*u,R[1]*(u+.01),R[2]*(u+.02)),CC,None,40,28,None,lambda q:q.z>.22 or (hel and q.y>.25 and q.z>-.28) )
        brim=[];n=22
        for i in range(n+1):
            a=math.pi*(1+.10+.80*i/n); x=math.cos(a); y=math.sin(a)
            P0=C+V((x*R[0]*u*.965,.012+y*R[1]*u*.965,.078)); ext=.155*(math.sin(math.pi*i/n))**.55
            for t,dz in((0,0),(.5,.004),(1,-.018)): brim.append(P0+V((x*.25*ext*t,-ext*t,dz-.05*(abs(x)**2)*t)))
        top=len(brim); brim+=[p+V((0,0,-.014)) for p in brim]; fs=[]
        for i in range(n):
            for t in(0,1):
                a=i*3+t; fs+= [(a,a+1,a+4,a+3),(top+a,top+a+3,top+a+4,top+a+1)]
            fs.append((i*3+2,top+i*3+2,top+i*3+5,i*3+5))
        g.add(brim,fs,mat(k+'hbrim',T['brim'],.18,coat=1) if hel else BR)
        if not hel: g.ell(C+V((0,.012,.012+R[2]*(u+.02))),(.02,.02,.012),BR,None,12,8)
        if gear!='mask':
            im=deco(k+'cap',256,256,[(T['capLogo'][0],T['capLogo'][1],220,128,T['capColor'],T['capColor'],3)])
            vs=[];uv=[];n=8
            for j in range(n+1):
                for i in range(n+1):
                    x=(i/n-.5)*.17; z=.115+(j/n)*.13; q=1-(x/(R[0]*u))**2-(z/(R[2]*(u+.02)))**2
                    vs.append(C+V((x,.012-R[1]*(u+.01)*math.sqrt(q)-.004,.012+z))); uv.append((i/n,j/n))
            g.add(vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],mat(k+'capR',img=im,rough=.6),None,uv)
        if gear=='mask':
            W=mat('cage','#B9BECB',.3,metal=.7)
            for z in(-.19,-.12,-.05,.02,.08): g.tube([C+V((math.sin(a)*.30,-math.cos(a)*.335,z)) for a in[-1.2+.24*i for i in range(11)]],.0085,W,None,6)
            for a in(-.75,0,.75): g.tube([C+V((math.sin(a)*.30,-math.cos(a)*.335,z)) for z in(-.21,-.06,.10)],.0085,W,None,6)
        fin(g,'head')
        if gear=='mask':
            g=Geo(); g.lathe([(.04,.19,.165),(.15,.235,.19),(.30,.25,.195),(.42,.20,.155)],TR,S,20,False,math.pi*1.12,math.pi*1.88,.018); s.o['prot']=g.obj(name+'_prot',c)
        # 팔 (원점 = 위 관절, -Z로 뻗음)
        s.LU=.215;s.LF=.20;s.LT=.27;s.LS=.27
        aw=.5+.5*B
        for sd in 'LR':
            X=M.Diagonal((aw,aw,1,1)); g=Geo(); g.ell((0,0,0),.088*aw,J,None,20,12)
            g.lathe([(.02,.086,.086),(-.07,.090,.090),(-.155,.092,.092)][::-1],J,X,22); g.lathe([(-.165,.0925,.0925),(-.158,.0965,.0965),(-.142,.095,.095)],TR,X,22,off=.001)
            g.lathe([(-.12,.062,.062),(-.17,.062,.062),(-s.LU,.058,.058)][::-1],SL,X,18); g.ell((0,0,-s.LU),.058*aw,SL,None,16,10); fin(g,'uarm'+sd)
            band=L['band'] and not batting
            g=Geo(); g.lathe([(0,.058,.058),(-.06,.060,.058),(-.14,.050,.048),(-s.LF,.044,.044)][::-1],SL if sd!=throws or batting or band else SK,X,18)
            if sd==throws and not(batting or band): g.lathe([(.0,.0595,.0595),(-.035,.061,.060),(-.05,.060,.059)][::-1],SL,X,18,off=.003)
            if band: g.lathe([(-.185,.047,.047),(-.17,.053,.053),(-.15,.053,.053),(-.135,.050,.050)],BR,X,18,off=.003)
            fin(g,'farm'+sd)
            g=Geo(); HM=GL if batting else SK
            if glove and sd!=throws:
                g.ell((0,-.015,-.10),(.105,.05,.125),LE,None,18,12)
                for i,x in enumerate((-.075,-.026,.026,.075)): g.ell((x,-.02,-.185+abs(x)*.35),(.031,.036,.078),LE,None,12,10)
                g.ell((.105 if sd=='R' else -.105,-.045,-.105),(.034,.036,.075),LE,None,12,10); g.ell((0,-.062,-.115),(.062,.016,.075),LE2,None,14,10)
                g.lathe([(-.03,.06,.05),(-.01,.062,.055),(.015,.055,.05)],LE2,None,16)
            else:
                g.ell((0,0,-.045),(.056,.046,.062),HM,None,18,12); g.ell((.046 if sd=='R' else -.046,-.022,-.035),(.021,.021,.036),HM,None,10,8)
                for i in range(4): g.ell(((i-1.5)*.025,-.020,-.088),(.0165,.027,.024),HM,None,10,8)
            fin(g,'hand'+sd)
            # 다리
            lw=.4+.6*B; X=M.Diagonal((lw,lw,1,1))
            g=Geo(); g.ell((0,0,0),(.115*lw,.12*lw,.11),PA,None,20,12); g.lathe([(.0,.114,.12),(-.12,.112,.114),(-s.LT,.094,.096)][::-1],PA,X,22); g.ell((0,0,-s.LT),.094*lw,PA,None,18,12); fin(g,'thigh'+sd)
            g=Geo(); hi=L['socks']
            if hi:
                g.lathe([(0,.094,.096),(-.05,.096,.098),(-.085,.090,.092),(-.095,.078,.08)][::-1],PA,X,20); g.lathe([(-.07,.072,.074),(-.14,.072,.076),(-.22,.054,.056),(-s.LS,.05,.05)][::-1],SO,X,20)
                g.lathe([(-.125,.0735,.077),(-.110,.0735,.077)],BR,X,20,off=.002)
            else:
                g.lathe([(0,.094,.096),(-.10,.093,.096),(-.2,.086,.088),(-s.LS+.02,.088,.09)][::-1],PA,X,20)
            if gear=='mask': g.lathe([(0,.10,.11),(-.1,.105,.115),(-.25,.095,.105)][::-1],TR,X,16,False,math.pi*1.1,math.pi*1.9,.012)
            fin(g,'shin'+sd)
            g=Geo(); g.ell((0,-.045,-.028),(.073,.135,.052),SH,None,20,12,None,lambda q:q.z>-.75); g.ell((0,.02,.012),(.062,.07,.052),SH,None,16,10)
            g.lathe([(-.075,.074,.137,-.045),(-.055,.078,.141,-.045)],WH,None,24); g.tube([(-.03,-.10,.012),(.03,-.10,.012)],.006,WH,None,6); g.tube([(-.032,-.07,.022),(.032,-.07,.022)],.006,WH,None,6)
            fin(g,'foot'+sd)
        if batting:
            g=Geo(); W=mat('bat_'+team,T['bat'],.3,coat=.6); W2=mat('grip','#1D1B1B',.8)
            g.lathe([(-.06,.012,.012),(-.055,.030,.030),(-.035,.030,.030),(-.02,.019,.019),(.0,.018,.018)],W,None,16); g.lathe([(-.02,.0195,.0195),(.12,.0195,.0195),(.24,.020,.020)],W2,None,14)
            g.lathe([(.23,.019,.019),(.42,.027,.027),(.60,.043,.043),(.80,.047,.047),(.86,.040,.040),(.875,.02,.02)],W,None,20); s.o['bat']=g.obj(name+'_bat',c)
        s.pose({},(0,0,0),0)
    # --- 자세 ---
    REST=dict(pel=(0,0,.60),pr=(0,0,0),tr=(0,0,0),hr=(0,0,0),hL=(.36,-.03,.68),hR=(-.36,-.03,.68),fL=(.13,0,.075),fR=(-.13,0,.075),fyL=8,fyR=-8,fpL=0,fpR=0,eL=(.5,.9,-.2),eR=(-.5,.9,-.2),kL=(.15,-1,0),kR=(-.15,-1,0),bat=None,bg=None,palmL=None,palmR=None)
    def pose(s,p,loc,yaw):
        """p: REST와 같은 키. 각도는 도(앞숙임 x, 옆기울임 y, 비틀기 z), 위치는 캐릭터 기준 m"""
        P=dict(s.REST); P.update(p); W=M.Translation(loc)@M.Rotation(math.radians(yaw),4,'Z')@M.Scale(s.H,4)
        E=lambda r:(M.Rotation(math.radians(r[2]),4,'Z')@M.Rotation(math.radians(r[1]),4,'Y')@M.Rotation(math.radians(r[0]),4,'X'))
        pel=M.Translation(P['pel'])@E(P['pr']); tor=pel@M.Translation((0,0,.05))@E(P['tr'])
        hd=tor@M.Translation((0,0,.51))@E(P['hr'])
        o=s.o; S=lambda n,m: setattr(o[n],'matrix_world',W@m)
        S('pelvis',pel);S('torso',tor);S('head',hd)
        if 'prot' in o:S('prot',tor)
        hands={'L':V(P['hL']),'R':V(P['hR'])}
        if P['bat'] is not None and 'bat' in o:
            d=V(P['bat']).normalized(); g=V(P['bg']); top=s.bats
            bot='L' if top=='R' else 'R'
            S('bat',M.Translation(g)@d.to_track_quat('Z','Y').to_matrix().to_4x4())
            if P.get('one')!=bot: hands[bot]=g+d*.03
            if P.get('one')!=top: hands[top]=g+d*.14
        if 'bat' in o: o['bat'].hide_render=o['bat'].hide_viewport=P['bat'] is None
        def seg(n,a,dirv,front,L0,L1):
            z=-dirv.normalized(); x=front.cross(z) if abs(front.normalized().dot(z))<.999 else V((1,0,0)); x.normalize(); 
            # front은 -Y가 향할 쪽
            y=-front; y=(y-z*y.dot(z)); y=y.normalized() if y.length>1e-4 else V((0,1,0)); x=y.cross(z)
            m=M((x,y,z)).transposed().to_4x4(); m=M.Translation(a)@m@M.Diagonal((1,1,L1/L0,1)); S(n,m); return M.Translation(a)@M((x,y,z)).transposed().to_4x4()
        def ik(a,t,l1,l2,pole):
            d=t-a; D=d.length; k=1
            if D>(l1+l2)*.995: k=D/((l1+l2)*.995)
            l1*=k;l2*=k; u=d.normalized(); h=(l1*l1-l2*l2+D*D)/(2*D); r=math.sqrt(max(l1*l1-h*h,0)); pv=pole-u*pole.dot(u); pv=pv.normalized() if pv.length>1e-4 else V((0,0,1)); return a+u*h+pv*r
        for sd,sx in(('L',1),('R',-1)):
            a=(tor@V((sx*(.225*s.B+.012),0,.385))); t=hands[sd]; e=ik(a,t,s.LU,s.LF,tor.to_3x3()@V(P['e'+sd]))
            fr=tor.to_3x3()@V((0,-1,0)); seg('uarm'+sd,a,e-a,fr,s.LU,(e-a).length)
            bend=(e-a).normalized(); d=(t-e).normalized(); fr2=V(P['palm'+sd]) if P['palm'+sd] else fr
            seg('farm'+sd,e,t-e,fr2,s.LF,(t-e).length)
            if P['bat'] is not None and P.get('one')!=sd and 'bat' in o:
                # 손등이 팔 방향, 손가락이 배트를 감쌈
                bd=V(P['bat']).normalized(); y=d-bd*d.dot(bd); y=y.normalized() if y.length>1e-3 else fr; z=-y; x=bd; yy=z.cross(x); m=M((x,yy,z)).transposed().to_4x4(); S('hand'+sd,M.Translation(t-y*.045)@m)
            else: seg('hand'+sd,t,d,fr2,1,1)
            h=pel@V((sx*.105*(.5+.5*s.B),0,-.035)); ft=V(P['f'+sd]); kn=ik(h,ft,s.LT,s.LS,pel.to_3x3()@V(P['k'+sd]))
            kf=pel.to_3x3()@V(P['k'+sd]); seg('thigh'+sd,h,kn-h,kf,s.LT,(kn-h).length); seg('shin'+sd,kn,ft-kn,kf,s.LS,(ft-kn).length)
            S('foot'+sd,M.Translation(ft)@M.Rotation(math.radians(P['fy'+sd]),4,'Z')@M.Rotation(math.radians(P['fp'+sd]),4,'X'))
        s.head_top=W@hd@V((0,0,.62))
    def show(s,v):
        for o in s.o.values(): o.hide_render=o.hide_viewport=not v

def mir(p):
    """좌우 뒤집기(좌타·좌투)"""
    q={}
    for k,v in p.items():
        kk=k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[-1] in'LR' else k
        if k in('pr','tr','hr'): v=(v[0],-v[1],-v[2])
        elif k[:2] in('fy',): v=-v
        elif k[:2]=='fp': pass
        elif k=='one': v={'L':'R','R':'L'}[v]
        elif v is not None and hasattr(v,'__len__'): v=(-v[0],v[1],v[2])
        q[kk]=v
    return q
def lerp(a,b,t):
    r={}
    for k in set(a)|set(b):
        x=a.get(k,Char.REST.get(k)); y=b.get(k,Char.REST.get(k))
        if x is None or y is None or isinstance(x,str) or isinstance(y,str): r[k]=x if t<.5 else y
        elif hasattr(x,'__len__'):
            if k=='bat': r[k]=tuple(V(x).normalized().slerp(V(y).normalized(),t,V(y)))
            else: r[k]=tuple(p+(q-p)*t for p,q in zip(x,y))
        else: r[k]=x+(y-x)*t
    return r
def keys(K,t):
    """K=[(시간,자세,이즈)]"""
    if t<=K[0][0]: return K[0][1]
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); e=b[2] if len(b)>2 else 's'
            u=u*u*(3-2*u) if e=='s' else u*u if e=='i' else 1-(1-u)**2 if e=='o' else u
            return lerp(a[1],b[1],u)
    return K[-1][1]
