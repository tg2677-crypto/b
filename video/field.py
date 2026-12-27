"""야구장: 원점=홈, +Y=중견수 방향. 카툰 비율로 베이스 사이 20m."""
import bpy,math,random
from mathutils import Vector as V, Matrix as M
from char3d import *
from PIL import Image,ImageDraw,ImageFont
B=20.; d=B/math.sqrt(2); BASE={0:V((0,0,0)),1:V((d,d,0)),2:V((0,2*d,0)),3:V((-d,d,0))}; MOUND=V((0,13.4,.22)); FENCE=58.
def ffill(g,poly,z,m): g.add([(x,y,z) for x,y in poly],[tuple(range(len(poly)))],m)
def arc(c,r,a0,a1,n=48): return [(c[0]+r*math.cos(math.radians(a0+(a1-a0)*i/n)),c[1]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def noisy(name,c1,c2,scale,rough=.95,stripes=None,bump=.15):
    m=mat(name,c1,rough); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new; b.inputs['Specular IOR Level'].default_value=.15
    g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=4; L(g.outputs['Position'],n.inputs['Vector'])
    r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; r.color_ramp.elements[0].color=lin(c1); r.color_ramp.elements[1].color=lin(c2); L(n.outputs[0],r.inputs[0]); out=r.outputs[0]
    if stripes:
        sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); vals=[]
        for ax in stripes[0]:
            ma=N('ShaderNodeMath'); ma.operation='MULTIPLY'; ma.inputs[1].default_value=math.pi/stripes[1]; L(sp.outputs[ax],ma.inputs[0]); si=N('ShaderNodeMath'); si.operation='SINE'; L(ma.outputs[0],si.inputs[0]); gt=N('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=0; L(si.outputs[0],gt.inputs[0]); vals.append(gt.outputs[0])
        v=vals[0]
        if len(vals)>1: ad=N('ShaderNodeMath'); ad.operation='AVERAGE' if False else 'ADD'; L(vals[0],ad.inputs[0]);L(vals[1],ad.inputs[1]); hf=N('ShaderNodeMath'); hf.operation='MULTIPLY'; hf.inputs[1].default_value=.5; L(ad.outputs[0],hf.inputs[0]); v=hf.outputs[0]
        hs=N('ShaderNodeHueSaturation'); mr=N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.86; mr.inputs['To Max'].default_value=1.14; L(v,mr.inputs[0]); L(mr.outputs[0],hs.inputs['Value']); L(out,hs.inputs['Color']); out=hs.outputs[0]
    L(out,b.inputs['Base Color'])
    n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale*9; L(g.outputs['Position'],n2.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; L(n2.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def text_png(key,W,H,bg,items):
    im=Image.new('RGB',(W,H),bg); dr=ImageDraw.Draw(im)
    for it in items:
        t,f,s,x,y,c=it[:6]; dr.text((x,y),t,font=ImageFont.truetype(F+f,s),fill=c,anchor=it[6] if len(it)>6 else 'mm')
    p=TEX+key+'.png'; im.save(p); return p
def panel(name,w,h,img,loc,rz,emit=.0,rx=0):
    g=Geo(); g.add([(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(0,1,2,3)],mat(name,img=img,rough=.5,emit=emit),None,[(0,0),(1,0),(1,1),(0,1)]); o=g.obj(name); o.matrix_world=M.Translation(loc)@M.Rotation(rz,4,'Z')@M.Rotation(rx,4,'X'); return o
def build(ads,fan_cols):
    GR=noisy('grass','#3F9A3C','#4FAE45',1.2,stripes=('XY',3.2)); DI=noisy('dirt','#B9743F','#C98650',2.2); TRK=noisy('track','#A8693C','#B87848',1.5); OUT=noisy('outside','#5E9A4C','#6DAA56',.4)
    # 잔디에서 튕긴 빛은 회색빛으로 (선수 얼굴이 초록빛으로 물들지 않게)
    nt=GR.node_tree; bc=nt.nodes['Principled BSDF'].inputs['Base Color']; src=bc.links[0].from_socket; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'
    nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs['Is Diffuse Ray'],mx.inputs[0]); nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(.2,.19,.15,1); nt.links.new(mx.outputs[2],bc)
    LN=mat('line','#FFFFFF',.8); g=Geo()
    ffill(g,[(-400,-400),(400,-400),(400,400),(-400,400)],-.05,OUT)
    fan=lambda r,a=45,back=-9:[(-9,back),(9,back)]+[(9+0,back)]+arc((0,0),r,a-8,180-a+8,64)
    ffill(g,arc((0,0),FENCE,0,360,120)[:-1],-.012,TRK); ffill(g,arc((0,0),FENCE-4.2,0,360,120)[:-1],-.006,GR)
    # 내야 흙: 마운드 중심 원호와 파울선 사이
    r=27*20/27.43*1.06; pts=arc((0,13.4),r,-18,198,72); ffill(g,pts+[(-3.2,-3.2),(3.2,-3.2)],0,DI)
    q=B-2.6; o=1.6*math.sqrt(2)
    sq=[(0,o),(q/1.414+o*.0,q/1.414+o),(0,2*q/1.414+o),(-q/1.414,q/1.414+o)]
    # 안쪽 잔디 (모서리 둥글게)
    inn=[];sc=V((0,d,0)); 
    for i,(x,y) in enumerate(sq):
        p=V((x,y,0)); a=V((*sq[i-1],0)); b=V((*sq[(i+1)%4],0)); rr=2.0
        p1=p+(a-p).normalized()*rr; p2=p+(b-p).normalized()*rr
        for k in range(7): t=k/6; w=p1*(1-t)**2+p*2*t*(1-t)+p2*t*t; inn.append((w.x,w.y))
    ffill(g,inn,.006,GR); g.lathe([(-.03,4.1,4.1),(.010,3.9,3.9)],DI,None,64)
    g.lathe([(0.0,2.3,2.3),(.10,1.7,1.7),(.20,1.0,1.0),(.22,.7,.7)],DI,M.Translation((0,13.4,.0)),40); g.box((0,13.4,.235),(.32,.08,.02),LN)
    for x in(-1,1):
        u=V((x,1,0)).normalized(); w=V((u.y,-u.x,0))*.05; a=u*1.1; b=u*(FENCE-.3); g.add([a-w+V((0,0,.014)),a+w+V((0,0,.014)),b+w+V((0,0,.014)),b-w+V((0,0,.014))],[(0,1,2,3) if True else 0],LN)
        # 타석
        cx=x*.98; 
        for (sx,sy,hx,hy) in((cx,.95,.585,.035),(cx,-.95,.585,.035),(cx-.55,0,.035,.915),(cx+.55,0,.035,.915)): g.box((sx,sy,.012),(hx,hy,.004),LN)
        g.lathe([(0,.07,.07),(9,.07,.07)],mat('pole','#FFD21E',.5),M.Translation(u*(FENCE-.1)),12)
    g.add([(-.26,.26,.03),(.26,.26,.03),(.26,0,.03),(0,-.26,.03),(-.26,0,.03)],[(4,3,2,1,0)],LN); g.add([(-.26,.26,.0),(.26,.26,.0),(.26,0,.0),(0,-.26,.0),(-.26,0,.0)],[(0,1,2,3,4)],LN)
    for i in(1,2,3): 
        g.box(tuple(BASE[i]+V((0,0,.05))),(.24,.24,.05),LN,M.Translation(BASE[i])@M.Rotation(math.pi/4,4,'Z')@M.Translation(-BASE[i]))
    g.obj('ground',smooth=False)
    # 담장·관중석
    g=Geo(); W=mat('wall','#1E4E8C',.6); WT=mat('walltop','#FFD21E',.5); CON=mat('concrete','#C9CCD2',.9); n=72
    ar=lambda r,z:[(p[0],p[1],z) for p in arc((0,0),r,38,142,n)]
    def strip(a,b,m): g.add(a+b,[(i,i+1,n+2+i,n+1+i) for i in range(n)],m)
    strip(ar(FENCE,0),ar(FENCE,2.6),W); strip(ar(FENCE-.04,2.6),ar(FENCE-.04,2.85),WT); strip(ar(FENCE,2.85),ar(FENCE+.5,2.85),WT)
    rows=8
    for r in range(rows):
        z=3+r*.95; R=FENCE+1.5+r*1.35; strip(ar(R,z-.95),ar(R,z),CON); strip(ar(R,z),ar(R+1.35,z),CON)
    # 홈 뒤 관중석
    HB=11.; bk=lambda r,z:[(p[0],p[1],z) for p in arc((0,0),r,188,352,n)]
    strip(bk(HB,0),bk(HB,1.5),W); strip(bk(HB-.03,1.5),bk(HB-.03,1.68),WT)
    for r_ in range(rows):
        z=1.6+r_*.85; R=HB+.6+r_*1.3; strip(bk(R,z-.85),bk(R,z),CON); strip(bk(R,z),bk(R+1.3,z),CON)
    g.obj('stands',smooth=False)
    for i,a in enumerate((52,68,112,128)):
        t=ads[i]; im=text_png('ad%d'%i,1200,220,t[3],[(t[0],t[1],108 if len(t[0])<16 else 88,600,110,t[2])]); an=math.radians(a); panel('ad%d'%i,11,2,im,(math.cos(an)*(FENCE-.45),math.sin(an)*(FENCE-.45),.3),an-math.pi/2)
    # 관중 (몇 종류 메시를 공유)
    rnd=random.Random(3); kinds=[]
    A,B_,C_=fan_cols; cols=[A,B_,C_,A,'#D8483B','#3B74C4','#FFFFFF','#2E2F45','#6FB26A',A]
    for i,c in enumerate(cols):
        g=Geo(); m=mat('fan%d'%i,c,.8); sk=mat('fsk%d'%(i%3),SKIN[i%3],.6); h=mat('fh%d'%(i%4),['#1A1412',B_,A,'#22243D'][i%4],.7)
        g.ell((0,0,.45),(.27,.2,.42),m,None,10,7); g.ell((0,0,1.0),(.23,.22,.24),sk,None,10,8); g.ell((0,.02,1.05),(.25,.24,.24),h,None,10,8,None,lambda q:q.z>.1 or q.y>.3)
        for x in(-1,1): g.tube([(x*.25,0,.65),(x*.38,-.05,.95 if i%2 else .5),(x*.33,-.08,1.35 if i%2 else .35)],.07,m,None,6)
        o=g.obj('fanK%d'%i); o.location=(0,-300,0); kinds.append(o.data); bpy.data.objects.remove(o)
    fans=[]
    for r in range(rows-1):
        z=3+r*.95; R=FENCE+2.2+r*1.35; k=int(R*math.radians(100)/.95)
        for i in range(k):
            a=40+100*(i+.5)/k
            if rnd.random()<.13 or (abs(a-90)<9.5 and r>2): continue
            o=bpy.data.objects.new('fan',rnd.choice(kinds)); bpy.context.scene.collection.objects.link(o); an=math.radians(a); o.location=(math.cos(an)*R,math.sin(an)*R,z); o.rotation_euler=(0,0,an-math.pi/2+rnd.uniform(-.2,.2)); fans.append((o,z,rnd.uniform(0,6.28)))
    for r in range(rows):
        z=1.6+r*.85; R=11+1.25+r*1.3; k=int(R*math.radians(160)/.92)
        for i in range(k):
            a=190+160*(i+.5)/k
            if rnd.random()<.12: continue
            o=bpy.data.objects.new('fan',rnd.choice(kinds)); bpy.context.scene.collection.objects.link(o); an=math.radians(a); o.location=(math.cos(an)*R,math.sin(an)*R,z); o.rotation_euler=(0,0,an-math.pi/2+rnd.uniform(-.2,.2)); fans.append((o,z,rnd.uniform(0,6.28)))
    # 전광판
    g=Geo(); BD=mat('board','#14161D',.5); g.box((0,FENCE+8.5,11.2),(9.2,.4,4.6),BD); g.box((0,FENCE+8.5,15.95),(9.4,.5,.16),mat('gold2','#F0A02A',.4))
    for x in(-6,6): g.box((x,FENCE+8.9,4),(.35,.35,4),CON)
    # 조명탑, 아파트, 산, 나무
    for a in(48,132): 
        an=math.radians(a); p=V((math.cos(an)*(FENCE+17),math.sin(an)*(FENCE+17),0)); X=M.Translation(p)@M.Rotation(an-math.pi/2,4,'Z'); g.box((0,0,11),(.35,.35,11),CON,X); g.box((0,-.3,23),(3.4,.3,1.8),mat('lamp','#E8EBF0',.4),X)
    AP=[mat('apt%d'%i,c,.9) for i,c in enumerate(('#E9E4DA','#D9DEE6','#EFE6D2'))]; WI=mat('win','#7E98B5',.3)
    for i in range(36):
        a=math.radians(-15+210*i/35+rnd.uniform(-2,2)); R=rnd.uniform(135,185); h=rnd.uniform(11,22); X=M.Translation((math.cos(a)*R,math.sin(a)*R,0))@M.Rotation(a-math.pi/2,4,'Z'); w=rnd.uniform(5,8); g.box((0,0,h),(w,4,h),AP[i%3],X)
        for f in range(int(h*2/3)-1): g.box((0,-4.05,3+f*3),(w*.9,.05,.75),WI,X)
    MT=mat('mt','#7FAE93',1); MT2=mat('mt2','#A3C6BC',1)
    for i in range(9): g.ell((-260+65*i,290+rnd.uniform(0,40),-8),(75,40,rnd.uniform(30,48)),MT if i%2 else MT2,None,24,14)
    TR=[mat('tree%d'%i,c,.9) for i,c in enumerate(('#3E8B45','#57A24C','#2F7A44'))]
    for i in range(170):
        a=math.radians(rnd.uniform(-25,205)); R=rnd.uniform(84,120) if 32<math.degrees(a)<148 else rnd.uniform(66,95); s=rnd.uniform(2,3.6); g.ell((math.cos(a)*R,math.sin(a)*R,s*1.1),(s,s,s*1.25),TR[i%3],None,10,7)
    # 홈 뒤 그물 기둥·더그아웃
    for x in(-1,1):
        X=M.Translation((x*19,5,0))@M.Rotation(x*-math.pi/4,4,'Z'); DG=mat('dug' ,'#1E4E8C',.6); g.box((0,0,2.5),(6,1.5,.12),DG,X); g.box((0,-1.4,1.2),(6,.1,1.3),DG,X); g.box((0,-.6,.45),(5.5,.3,.06),mat('bench','#C98B4A',.6),X)
    g.obj('scenery',smooth=True)
    return fans
_bd={}
def board(rows,note):
    """전광판 글자. rows=[(팀,[이닝점수],합계)]"""
    key='bd_'+str(zlib.crc32((str(rows)+note).encode())); n=max(5,len(rows[0][1])); st=min(105,525/n)
    its=[('%d'%(i+1),'gr.ttf',56,455+i*st,70,'#9AA3B5') for i in range(n)]+[('R','gr.ttf',56,1060,70,'#F0A02A')]
    for j,(t,inn,tot) in enumerate(rows):
        y=190+j*130; sz=84
        while ImageFont.truetype(F+'bh.ttf',sz).getlength(t)>360: sz-=4
        its.append((t,'bh.ttf',sz,205,y,'#FFFFFF')); its+=[(str(v),'gr.ttf',78 if len(str(v))<2 else 62,455+i*st,y,'#FFE9B8') for i,v in enumerate(inn)]; its.append((str(tot),'gr.ttf',96 if len(str(tot))<2 else 84,1060,y,'#F0A02A'))
    its.append((note,'bh.ttf',96,600,480,'#FFD21E')); 
    for o in _bd.values(): o.hide_render=True
    if key not in _bd: _bd[key]=panel(key,17.6,8.4,text_png(key,1200,570,'#0C0E14',its),(0,FENCE+8.05,7),0,.9)
    _bd[key].hide_render=False
def day():
    from stage import world,light
    world('#3E8FE0','#D5ECFA',.75); return light('SUN',(-14,-16,24),(0,0,0),3.6,.03,(1,.95,.86))
