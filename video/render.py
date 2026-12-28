"""경기 영상 렌더. 이미 만든 장은 건너뛰어요.
  python render.py 대본.json 출력폴더 [--part 0/8] [--size 576x1024] [--spp 4] [--step 1] [--only 샷이름,…]"""
import sys,os,json,time,argparse,zlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from char3d import *; from poses import *; from stage import *; import field,timeline
from field import BASE,MOUND
from bpy_extras.object_utils import world_to_camera_view as w2c
ap=argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('out'); ap.add_argument('--part',default='0/1'); ap.add_argument('--size',default='%dx%d'%(576,1024)); ap.add_argument('--spp',type=int,default=4); ap.add_argument('--step',type=int,default=1); ap.add_argument('--only')
A=ap.parse_args(); W,H=map(int,A.size.split('x')); os.makedirs(A.out,exist_ok=True)
SP=json.load(open(A.spec,encoding='utf8')); TEAM=SP['team']; U=TEAMS[TEAM]; FPS=timeline.FPS; short=SP['opp'].split('(')[0].strip()
TEAMS['opp']=dict(OPP[TEAM],logo=[short,'bh.ttf',120],logoFill=OPP[TEAM]['txt'],logoEdge=OPP[TEAM]['edge'],logoWidth=4,capLogo=[short[0].upper(),'bh.ttf'],capColor=OPP[TEAM]['trim'])

bpy.ops.wm.read_factory_settings(use_empty=True); SUN=field.day(); FILL=light('SUN',(0,-9,1),(0,0,0),1.1,.5,(1,.82,.76))   # 모자챙 그늘·잔디 반사로 얼굴이 초록빛이 되지 않게
ads=[(SP['league'] or 'PLAY BALL!','bh.ttf','#FFFFFF','#1B3F73'),U['ad'],('PLAY BALL!','gr.ttf','#FFFFFF','#B23A2E'),('끝날 때까지 끝난 게 아니다','bh.ttf','#1B2A41','#FFD21E')]
fans=field.build(ads,U['fans'])

# ---- 등장인물: 필요한 모습만 그때그때 만든다 ----
_c={}
def us(n,kind='cap',mouth='smile'):
    """우리 선수. kind: cap 모자, glove 수비, mask 포수, run 헬멧(주자), bat 타자"""
    k=(n,kind,mouth)
    if k not in _c:
        p=SP['people'].get(n) or dict(num='',throws='R',bats='R',look=n)
        _c[k]=Char(n,p['num'],TEAM,p['throws'],p['bats'],gear={'mask':'mask','run':'helmet','bat':'helmet'}.get(kind,'cap'),glove=kind in('glove','mask'),batting=kind=='bat',mouth=mouth,seed=zlib.crc32(p['look'].encode()))
    c=_c[k]; c.show(True); return c
def op(i,kind='glove',mouth='focus'):
    k=('opp',i,kind,mouth)
    if k not in _c: _c[k]=Char(short,'','opp',gear={'mask':'mask','bat':'helmet','run':'helmet'}.get(kind,'cap'),glove=kind in('glove','mask'),batting=kind=='bat',mouth=mouth,seed=i+1)
    c=_c[k]; c.show(True); return c
def ump():
    if 'ump' not in _c: _c['ump']=Char('','','ump',gear='mask',mouth='focus',seed=20)
    _c['ump'].show(True); return _c['ump']
P=lambda n: SP['people'].get(n) or dict(num='',throws='R',bats='R')

g=Geo(); g.ell((0,0,0),1,mat('ball','#FFFFFF',.5,emit=.25),None,18,12); rd=mat('seam','#D22F2F',.6)
for x in(-1,1): g.tube([(x*(.62+.25*math.cos(a)*math.cos(a)),math.cos(a)*.75,math.sin(a)*.75) for a in[i*.52 for i in range(13)]],.05,rd,None,6)
ball=g.obj('ball'); TRn=16; tm=mat('trail','#FFE9A8',.5,emit=1.0); trail=bpy.data.objects.new('trail',bpy.data.meshes.new('t')); bpy.context.scene.collection.objects.link(trail)
CF=[]; cr=random.Random(9)
for i,c in enumerate((U['main'],'#FFFFFF',U['cap'],'#FFD95E','#E8604C')):
    g=Geo(); g.box((0,0,0),(.05,.03,.002),mat('cf%d'%i,c,.6,emit=.15)); o=g.obj('cf%d'%i); o.hide_render=True
    for k in range(60):
        p=bpy.data.objects.new('c',o.data); bpy.context.scene.collection.objects.link(p); p.rotation_mode='QUATERNION'; CF.append((p,V((cr.uniform(-4,4),cr.uniform(-3,4),cr.uniform(3,9))),cr.uniform(.9,1.7),V((cr.uniform(-1,1),cr.uniform(-1,1),cr.uniform(-1,1))),cr.uniform(3,9)))
yaw=lambda v: math.degrees(math.atan2(v[0],-v[1]))
def put(o,p,s): o.matrix_world=M.Translation(p)@M.Scale(s,4); o.hide_render=False
def noball(): ball.hide_render=True; trail.hide_render=True
def confetti(t):
    for p,o,v,ax,w in CF:
        p.hide_render=t is None or t<0
        if t is not None and t>=0:
            z=o.z-v*t; z=z if z>.02 else .02; q=Q(ax.normalized(),w*t if z>.02 else 0); p.matrix_world=M.Translation((o.x+.3*S(w*t*.5),o.y+.2*S(w*t*.4+1),z))@q.to_matrix().to_4x4()
def crowd(t,amp):
    for i,(o,z,ph) in enumerate(fans): o.location.z=z+amp*abs(S(t*5+ph))
def trailset(f,t,dt,s0):
    P_=[p for p in (f(t-i*dt) for i in range(TRn)) if p is not None]; trail.hide_render=len(P_)<3
    if len(P_)<3: return
    g=Geo(); g.tube(P_,[max(.004,s0*.75*(1-i/(len(P_)-1))) for i in range(len(P_))],tm,None,8); o=g.obj('x'); old=trail.data; trail.data=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(old)
ez=lambda u:(lambda x:x*x*(3-2*x))(min(1,max(0,u)))
mix=lambda a,b,u:V(a).lerp(V(b),u)
TALL={'wide':(.92,(0,0,-1.5)),'run':(.72,(-.1,0,.1)),'home':(.78,(0,0,-.05)),'end':(.80,(.80,0,-.42)),'fly':(.85,(0,0,0)),'wall':(.95,(0,0,-.6)),'kswing':(.80,(.05,0,0)),'slow':(.86,(0,0,0)),'base':(.95,(0,0,0)),'drop':(.8,(0,0,0)),'trot':(.95,(0,0,0))}   # 샷: (화각 배율, 바라보는 점 이동)
SHOT=None
def look(loc,to,lens,f=None,at=None,front=True):
    """카메라. front면 해를 카메라 쪽에 두어 얼굴이 밝게"""
    k,o=TALL.get(SHOT,(1,(0,0,0))); loc,to=V(loc),V(to)+V(o); c=cam(loc,to,lens*k); c.data.dof.use_dof=f is not None
    if f: c.data.dof.focus_distance=((V(at) if at else to)-loc).length; c.data.dof.aperture_fstop=f
    if front: h=to-loc; h.z=0; h.normalize(); a=math.radians(32); d=V((h.x*math.cos(a)-h.y*math.sin(a),h.x*math.sin(a)+h.y*math.cos(a),-.68))
    else: d=V((14,16,-24))
    SUN.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); FILL.hide_render=not front
    if front: h.z=-.06; FILL.rotation_euler=h.to_track_quat('-Z','Y').to_euler()

# ---- 장면 부품 ----
FP={'1B':(13.2,17),'2B':(6,26.5),'SS':(-6,26.5),'3B':(-13.2,17),'LF':(-23,40),'CF':(2,44),'RF':(23,40)}
ANG=dict(LL=-41,LF=-27,LC=-13,CF=4,RC=14,RF=27,RL=41,SS=-14,**{'3B':-37,'2B':14,'1B':37},P=2,C=2)
class Sc:
    """한 타석: 위치·궤적 등 좌우타석에 맞춘 값"""
    def __init__(s,d):
        s.d=d; s.k=d['kind']; s.ours=d['half']=='us'; s.bats=P(d['name'])['bats'] if s.ours else 'R'
        s.m=-1 if s.bats=='L' else 1; s.BL=V((-.86*s.m,-.02,0)); s.IP=V((-.08*s.m,.54,.70)); s.yaw=90*s.m
        s.thr=P(d['pit'])['throws'] if not s.ours else 'R'; s.pm=-1 if s.thr=='L' else 1
        h=P_REL['hR']; s.REL=MOUND+V((h[0]*s.pm,h[1]-.06,h[2]+.03)); a=math.radians(ANG.get(d['dir'],4)); s.a=a; s.dirv=V((math.sin(a),math.cos(a),0))
        s.inf=d['dir'] in('SS','3B','2B','1B','P','C')
        if s.k=='hr': a=max(-.6,min(.6,a)); s.a=a; s.dirv=V((math.sin(a),math.cos(a),0)); s.land=s.dirv*67.8+V((0,0,9.5)); s.apex=15
        else: s.land=s.dirv*({'dp':17,'h1':21 if s.inf else 34,'h2':46,'h3':50,'ghr':51,'sac':39}[s.k] if s.k!='k' else 20)+V((0,0,.12 if s.k!='sac' else 1.2)); s.apex={'dp':.25,'h1':1.2 if s.inf else 3.6,'h2':7,'h3':8,'ghr':8,'sac':14}.get(s.k,3)
        s.dur=3.1 if s.k=='hr' else {'h1':1.1,'h2':1.6,'h3':1.7,'ghr':1.7,'sac':2.1,'dp':.9}.get(s.k,1.5)
    def flight(s,u):
        p=s.IP.lerp(s.land,u); p.z=s.IP.z+(s.land.z-s.IP.z)*u+4*s.apex*u*(1-u); return p
    def after(s,t):
        """떨어진 뒤 튀며 굴러감 (t초)"""
        if s.k=='sac': return s.land
        r={'h1':5,'h2':8,'h3':6,'ghr':5.6}[s.k]*(1-math.exp(-t*1.5)); p=s.land+s.dirv*r; p.z=.12+.9*abs(S(t*6))*math.exp(-t*2.6); return p
def swing(sc,t,tc,miss=False):
    k=[(tc-.95,BAT_READY),(tc-.55,BAT_LOAD),(tc-.2,BAT_STRIDE),(tc-.10,BAT_SLOT,'i'),(tc-.045,BAT_LAG,'l'),(tc,BAT_CONTACT,'l'),(tc+.045,BAT_EXT,'l'),(tc+.16,BAT_WRAP,'l'),(tc+.38,BAT_FIN,'o')]
    p=dict(keys(k,t))
    if t<tc-.55: a=min(1,(tc-.55-t)/.3); b=p['bat']; p['bat']=(b[0]+.12*S(t*6)*a,b[1]+.08*S(t*6+1)*a,b[2]); p['bg']=tuple(V(p['bg'])+V((0,.012*S(t*6),.012*S(t*3))))
    return mir(p) if sc.bats=='L' else p
def pitch(sc,t,t0):
    p=keys([(t0,P_SET),(t0+.55,P_UP),(t0+.72,P_UP),(t0+.88,P_SEP,'i'),(t0+1.05,P_STR,'o'),(t0+1.15,P_COCK,'l'),(t0+1.22,P_REL,'l'),(t0+1.44,P_FOL,'o'),(t0+2.1,P_END)],t); return mir(p) if sc.thr=='L' else p
def batter(sc,mouth='focus'): return us(sc.d['name'],'bat',mouth) if sc.ours else op(11,'bat')
def pitcher(sc,mouth='focus'): return op(0) if sc.ours else us(sc.d['pit'],'glove',mouth)
def defense(sc,t,skip=()):
    for i,(k,p) in enumerate(FP.items()):
        if k in skip: continue
        c=op(3+i) if sc is None or sc.ours else us(SP['def'].get(k,k),'glove','focus'); c.pose(ready(t,i),(p[0],p[1],0),yaw((-p[0],-p[1])))
def battery(sc,t):
    c=op(1,'mask') if sc is None or sc.ours else us(SP['def'].get('C','포수'),'mask','focus'); c.pose(CATCH,(0,-1.35,0),180); ump().pose(UMP,(.25,-2.35,0),180)
def runners(sc,t,go=None):
    """go: 타구가 맞은 뒤 지난 시간. 앞 주자부터 0.5초(12장)씩 늦게 출발"""
    o=[]
    for b,n in enumerate(sc.d['before']['bases']):
        if not n: continue
        c=us(n,'run','open') if sc.ours else op(12+b,'run'); q=BASE[(b+2)%4]; b0=BASE[b+1]; v=(q-b0).normalized(); p=b0+v*1.4
        g=-1 if go is None else go-.5*sum(1 for x in sc.d['before']['bases'][b+1:] if x)
        if g>0: s_=min(g*5,17.5); c.pose(run(s_/.62*math.pi/1.05,.9),p+v*s_,yaw(v))
        else: c.pose(ready(t,b),p,yaw(-p if b<2 else V((1,-.15,0))))
        o.append((c,n if sc.ours else ''))
    return o
def common(sc,t,skip=(),go=None):
    for c in _c.values(): c.show(False)
    noball(); confetti(None); defense(sc,t,skip); battery(sc,t); return runners(sc,t,go) if sc else []
def thrown(sc,t,t0,tc,hit=True):
    tr=t0+1.22; end=sc.IP if hit else V((.0,-1.75,.62))
    te=tc if hit else tc+.09
    def f(x):
        if x<tr or x>tc+.6: return None
        if x<te: u=(x-tr)/(te-tr); return sc.REL.lerp(end,u)+V((0,0,.7*u*(1-u)))
        return sc.flight(min(1,(x-tc)/sc.dur)) if hit else end
    b=f(t)
    if b is None: noball()
    else: put(ball,b,.075); trailset(f,t,.006,.032)
def bench(n,skip=()): return [x for x in SP['bench'] if x not in skip][:n]

# ---- 샷 ----
SC0=Sc(SP['scenes'][0]) if SP['scenes'] else None
def s_wide(sc,t):
    sc=SC0; lab=common(sc,t)
    if sc: batter(sc).pose(swing(sc,t,99),sc.BL,sc.yaw); pitcher(sc).pose(mir(P_SET) if sc.thr=='L' else P_SET,MOUND,0)
    crowd(t,.12); u=ez(t/3.2); look(mix((8,-10,10),(4.5,-9.5,4.2),u),mix((0,30,3),(0,22,3.2),u),24,front=False); return []
def s_hero(sc,t):
    common(sc,t); batter(sc).pose(swing(sc,t,99),sc.BL,sc.yaw); pitcher(sc).pose(P_SET,MOUND,0); crowd(t,.1); u=t/2.4; m=sc.m
    look(mix((1.95*m,1.75,.8),(1.55*m,1.45,.95),u),(-.86*m,.0,1.16),34,1.2,(-.9*m,0,1)); return []
def s_run(sc,t):
    lab=common(sc,t); batter(sc).pose(swing(sc,t,99),sc.BL,sc.yaw); pitcher(sc).pose(P_SET,MOUND,0); crowd(t,.1); u=t/2.2
    b=max(i for i,n in enumerate(sc.d['before']['bases']) if n); p=BASE[b+1]
    if b==2: look(p+mix((3.0,-3.9,1.15),(2.3,-4.1,1.25),u),p+V((1.1,2.,1.15)),30)
    elif b==1: look(p+mix((-3.4,-4.2,1.2),(-2.8,-4.4,1.25),u),p+V((-.9,.5,1.2)),32)
    else: look(p+mix((-4.6,-2.2,1.2),(-4.4,-1.6,1.25),u),p+V((-.6,1.4,1.15)),32)
    return lab
def s_pitch(sc,t):
    common(sc,t); tc=timeline.CONTACT; pitcher(sc).pose(pitch(sc,t,.35),MOUND,0); thrown(sc,t,.35,tc); batter(sc).pose(swing(sc,t,tc),sc.BL,sc.yaw); crowd(t,.1); u=t/3; m=sc.m
    look(mix((1.9*m,33,4.6),(1.6*m,30,4.2),u),(-.15*m,2,1.17),145); return [(batter(sc),sc.d['name'])] if t<1.4 else []
def s_slow(sc,t):
    tt=timeline.SLOW_T(t); common(sc,tt); pitcher(sc).pose(pitch(sc,tt,.35),MOUND,0); thrown(sc,tt,.35,timeline.CONTACT); batter(sc).pose(swing(sc,tt,timeline.CONTACT),sc.BL,sc.yaw); crowd(tt,.05); u=t/2.4; m=sc.m
    x=t-timeline.HIT_T; z=0 if x<0 else 1-ez((x-timeline.HOLD)/.4)   # 맞는 순간 살짝 줌인
    look(mix((3.15*m,1.35,.78),(2.85*m,1.95,.88),u),mix((-.55*m,.22,.95),(-.55*m,.32,.95),u),33*(1+.09*z),2.4,(-.8*m,.2,1)); return []
def s_fly(sc,t):
    common(sc,t,('CF',),t+.5); u=min(1,(t+.12)/sc.dur); batter(sc).pose(mir(BAT_FIN) if sc.bats=='L' else BAT_FIN,sc.BL,sc.yaw); pitcher(sc).pose(P_END,MOUND,0); b=sc.flight(u); put(ball,b,.09+.30*u); trailset(lambda x:sc.flight(max(0,min(1,(x+.12)/sc.dur))) if x>-.1 else None,t,.05,.08+.26*u)
    v=sc.dirv*55-V((2,44,0)); k=min(t/2.6,1); op(8).pose(run(t*13,1),V((2,44,0))+v*k,yaw(v)); crowd(t,.15+.5*u)
    look(mix((2.2,-7.5,2.6),(1.5,-2,4.6),ez(u)),mix(sc.flight(max(0,u-.03)),sc.dirv*50+V((0,0,6)),.2),30+22*ez(u),front=False); return []
def s_wall(sc,t):
    common(sc,t,('CF',)); u0=.80; u=u0+t/(sc.dur*1.7)
    if u<1: put(ball,sc.flight(u),.26); trailset(lambda x:sc.flight(u0+x/(sc.dur*1.7)),t,.04,.22)
    rot=M.Rotation(-(sc.a-math.radians(6)),4,'Z'); z=ez((t-.15)/.35)*(1-ez((t-.62)/.35)); p=rot@V((5.5,55.6,0))
    op(8).pose(dict(pel=(0,0,.56+.75*z),tr=(-8,0,0),hr=(-30,0,0),hL=(.12,-.12,1.45+.75*z),hR=(-.36,-.05,.75+.7*z),fL=(.12,.04*z,.075+.72*z),fR=(-.12,.12*z,.075+.66*z),fpL=30*z,fpR=40*z),p,176-math.degrees(sc.a-math.radians(6)))
    crowd(t,.25+.45*ez((t-.4)/.5)); look(rot@mix((9.5,47.5,1.0),(9.0,48.2,1.1),t/2),rot@mix((5.6,57,3.6),(5.8,58,4.2),t/2),22,front=False); return []
def s_drop(sc,t):
    """안타 타구가 떨어지고 수비가 쫓아감"""
    near=min(FP,key=lambda k:(V((*FP[k],0))-sc.land).length) if not(sc.inf and sc.k=='h1') else {'P':'2B','C':'3B'}.get(sc.d['dir'],sc.d['dir'])
    common(sc,t,(near,)); batter(sc).pose(mir(BAT_FIN) if sc.bats=='L' else BAT_FIN,sc.BL,sc.yaw); pitcher(sc).pose(P_END,MOUND,0)
    t0=max(0,sc.dur-.95); x=t+t0; f=lambda x: sc.flight(x/sc.dur) if x<sc.dur else sc.after(x-sc.dur); b=f(x); put(ball,b,.16); trailset(lambda y:f(y) if y>t0-.2 else None,x,.014,.10) if x<sc.dur else None; trail.hide_render=trail.hide_render or x>=sc.dur
    p0=V((*FP[near],0)); c=op(3+list(FP).index(near))
    if sc.k=='sac':
        q=sc.land-sc.dirv*.1; q.z=0; k=min(1,x/(sc.dur-.15)); v=q-p0
        if k<1 and v.length>.3: c.pose(run(x*13,1),p0+v*k,yaw(v))
        else: c.pose(dict(pel=(0,0,.58),hr=(-22,0,0),hL=(.10,-.24,1.36),hR=(-.12,-.24,1.30),eL=(1,.1,0),eR=(-1,.1,0)),q,yaw(-sc.dirv))
        if x>=sc.dur-.02: put(ball,q+V((-.10*sc.dirv.x,-.10*sc.dirv.y,1.55)),.08); trail.hide_render=True
    else:
        q=sc.after(2.2); q.z=0; side=V((sc.dirv.y,-sc.dirv.x,0))*(1.6 if (p0-q).dot(V((sc.dirv.y,-sc.dirv.x,0)))>0 else -1.6); q=q+side-sc.dirv*(2.2 if sc.inf else .6); k=min(1,(x+.1)/(sc.dur+1.5)); v=q-p0
        if k<1 and v.length>.5: c.pose(run(x*13,1),p0+v*k,yaw(v))
        else: c.pose(ready(t),q,yaw(b-q))
    crowd(t,.3+.3*ez(t)); e=sc.land; e=V((e.x,e.y,0)); w=c.o['torso'].matrix_world.translation; far=min(1,(w-b).length/14); r=11
    look(e-sc.dirv*r+V((0,0,2.9 if sc.k!='sac' else 1.7)),V(b).lerp(w,.45)*(1-.25*far)+(e+V((0,0,.8)))*.25*far,30); return []
def cheer(t,m=1): return dict(pel=(0,0,.60+.02*abs(S(t*7))),tr=(-5,0,4*m),hr=(-6,0,0),**({'hL':(.46,-.12,1.46+.06*S(t*11)),'eL':(1,.1,.1),'hR':(-.36,-.12,.72)} if m>0 else {'hR':(-.46,-.12,1.46+.06*S(t*11)),'eR':(-1,.1,.1),'hL':(.36,-.12,.72)}))
def s_base(sc,t):
    """타자 주자가 베이스에 도착"""
    b={'h1':1,'h2':2,'h3':3}[sc.k]; fk={1:'1B',2:'2B',3:'3B'}[b]; common(sc,t,(fk,)); pitcher(sc).pose(P_END,MOUND,0); batter(sc).show(False); c=us(sc.d['name'],'bat','open')
    for n in sc.d['before']['bases']: 
        if n: us(n,'run','open').show(False)
    B0=BASE[b]; v=(B0-BASE[b-1]).normalized(); T=.85; e=B0-v*.05+V((0,0,.1))
    inw=(V((0,14.1,0))-B0).normalized()
    if t<T: k=t/T; p=e-v*(1-k)*4.6; p.z=.1*max(0,1-(p-B0).length/.5); q=run(k*4.6/.62*math.pi/1.05,.9); q['bat']=None; c.pose(q,p,yaw(v))
    else: u=ez((t-T)/.35); c.pose(cheer(t,1),e,yaw(v)+(yaw(inw)-yaw(v)+180)%360*u-180*u)
    f=B0+v*1.6+inw*.5;   # 수비수는 베이스 안쪽(페어 지역)으로 비켜 선다
    op(3+list(FP).index(fk)).pose(dict(idle(t),hL=(.3,-.2,.7)),f,yaw(e-f)); crowd(t,.35)
    w=B0+inw*5.0-v*1.4; look(mix(w+V((0,0,1.5)),w-inw*.7+V((0,0,1.3)),t/2.1),e+V((0,0,.95))-v*.8*(1-ez(t/T))+v*.7*ez(t/T),31,2.4,e+V((0,0,1))); return [(c,sc.d['name'])] if t>T else []
def s_trot(sc,t):
    """홈런 친 타자가 손을 들고 2루로"""
    common(sc,t,('2B',)); batter(sc).show(False); c=us(sc.d['name'],'bat','open')
    for n in sc.d['before']['bases']:
        if n: us(n,'run','open').show(False)
    v=(BASE[2]-BASE[1]).normalized(); p=BASE[1]+v*(6+t*4.4); r=run(t*4.4/.62*math.pi/1.05,.8); r.update(hL=(.42,-.14,1.52+.05*S(t*16)),eL=(1,.1,.1),hr=(-10,0,-8),bat=None); c.pose(r,p,yaw(v))
    q=V((8,24,0)); op(3+list(FP).index('2B')).pose(dict(tr=(18,0,0),hr=(22,0,0),hL=(.2,-.2,.62),hR=(-.2,-.2,.62)),q,yaw(p-q))
    crowd(t,.6); look(p+mix((-4.6,.2,1.1),(-3.5,-1.6,.95),t/2.8),p+V((-.15,0,1.13)),36,2.2,p+V((0,0,1))); return []
RING=[(-1.35,-1.5),(1.25,-1.6),(.0,-2.3),(2.15,-.75),(-2.3,-1.0),(2.7,.4),(-.75,-2.9),(.85,-3.1)]
def s_home(sc,t):
    d=sc.d; hr='hr' in d['kind']; big=timeline.big(d); common(sc,t,('C',)); (op(1,'mask')).show(False); batter(sc).show(False)
    on=[n for n in d['before']['bases'] if n]; run_=sc.d['name'] if hr else (d['before']['bases'][2] or d['before']['bases'][1] or d['before']['bases'][0] or bench(1)[0])
    for n in on: us(n,'run','open').show(False)
    ump().pose(UMP,(5.2,-2.2,0),200); a=V((-4.9,4.9,0)); T=timeline.home_t(d); c=us(run_,'bat' if hr else 'run','open'); others=[(n,'run') for n in on if n!=run_] if hr else []
    if t<T: k=t/T; p=a.lerp(V((-.55,.55,0)),1-(1-k)*T/(1.45 if big else 1.1)); q=run(k*6.1*T/(1.45 if big else 1.1)/.62*math.pi/1.05,.85); q['bat']=None; c.pose(q,p,yaw(-a))
    else:
        k=min(1,(t-T)/.42); p=V((-.55,.55,0)).lerp(V((0,.02,0)),k); z=.55*4*k*(1-k)*(1 if big else .5)
        if k<1: c.pose(dict(pel=(0,0,.60+z),hr=(-8,0,0),tr=(-6,0,0),hL=(.44,-.08,1.46+z),hR=(-.44,-.08,1.46+z),eL=(1,.1,.1),eR=(-1,.1,.1),fL=(.15,.08,.12+z),fR=(-.15,.10,.12+z),fpL=30,fpR=30),p,yaw(-a)*(1-k)+180*k)
        else: c.pose(jump(t-T-.42,0,.22 if big else .12),p,180)
    if big and hr:   # 앞 주자들이 간격을 두고 먼저 홈을 밟고 줄로 들어간다
        for i,n in enumerate(reversed(on)):
            x=t-(T-timeline.STAG*(len(on)-i)); h0=V((-.2,.25,0)); r1=V((*RING[i],0)); w=r1-h0; o=us(n,'run','open'); sp=6.1/1.45
            if x<0: q=run(x*sp/.62*math.pi/1.05,.85); o.pose(q,h0+(a-h0).normalized()*(-x*sp),yaw(-a))
            elif x*3.4<w.length: o.pose(run(x*13,.7),h0+w.normalized()*x*3.4,yaw(w))
            else: o.pose(jump(t,i*1.3,.3),r1,yaw(V((-.3,.9,0))-r1))
    ring=(others+[(n,'cap') for n in bench(12,on+[run_])])[:8 if big else 3+len(others)]; amp=(.12 if big else .05)+(.24 if big else .13)*ez((t-T+.25)/.6)
    for i,((n,k),p) in enumerate(zip(ring,RING)):
        if big and hr and i<len(others): continue
        us(n,k,'open').pose(jump(t,i*1.3,amp),(p[0],p[1],0),yaw(V((-.3,.9,0))-V((*p,0))))
    crowd(t,.7 if big else .45); confetti(t-1.5 if big and (d['end'] or hr) else None); u=t/4.4
    look(mix((3.2,8.6,2.6),(.9,7.0,1.9),ez(u)) if big else mix((2.4,7.4,2.1),(1.4,6.7,1.8),ez(u)),mix((-.5,0,1.1),(0,-.6,1.2),ez(u)),34); return [(c,run_)] if not hr and t<T else []
def s_board(sc,t):
    """득점 뒤 전광판 숫자가 바뀜"""
    common(sc,t); on=timeline.state(SP,SP['scenes'].index(sc.d),'board',t)[0]; crowd(t,.75 if on else .4); u=ez(t/1.4)
    look(mix((-3,31,4.5),(-1.5,36,5.5),u),(0,field.FENCE+7,8.4),mix((31,0,0),(33.5,0,0),u).x,front=False); return []
def s_dpturn(sc,t):
    """병살: 2루에서 받아 1루로"""
    d=sc.d['dir']; piv='SS' if d in('2B','1B') else '2B'; T=1.25; common(sc,t,(piv,'1B')); batter(sc).show(False)
    for b,n in enumerate(sc.d['before']['bases']): 
        if n and b==0: op(12,'run').show(False)
    D=lambda k,m='focus': us(SP['def'].get(k,k),'glove',m); B1,B2=BASE[1],BASE[2]; v=(B1-B2).normalized(); a=D(piv,'open' if t<T else 'focus'); c=D('1B','open'); F=V((*FP.get(d,(0,13)),1.0)); L=B2+V((0,-.1,0)); hand=L+V((0,-.25,1.15)); crowd(t,.5 if t>T+.7 else .2)
    if t<T:
        c.pose(ready(t),B1,yaw(-v)); q=op(12,'run'); w=-v; q.pose(run(t*13,1),B2-w*(5.6-3.0*t),yaw(w))
        if t<.42: a.pose(dict(ready(t),hL=(.10,-.40,1.0),pel=(0,0,.55)),L,yaw(F-L))
        else: a.pose(keys([(.42,dict(P_STR,hR=(-.2,.1,1.0))),(.62,P_STR),(.73,P_COCK,'l'),(.80,P_REL,'l'),(1.1,P_FOL,'o')],t),L,yaw(v))
        if t<.42: put(ball,F.lerp(hand,t/.42)+V((0,0,.5*(t/.42)*(1-t/.42))),.075); trail.hide_render=True
        elif t>.80: put(ball,L+v*(.8+(t-.8)*24)+V((0,0,1.3)),.075); trail.hide_render=True
        else: noball()
        look(B2+mix((-.6,-6.0,1.5),(.2,-5.6,1.35),t/T),B2+V((.35,0,.95)),30,2.6,B2+V((0,0,1))); return [(a,SP['def'].get(piv,''))]
    x=t-T; g=-v; got=x>=.5; r=V((d_:=1/math.sqrt(2),d_,0)); h=dict(pel=(.03,-.22,.42),tr=(14,0,0),hr=(-12,0,0),fL=(.06,-.66,.075),fR=(-.08,.22,.075),kL=(.2,-1,0),kR=(-.4,-1,0),fpR=25,hL=(.14,-.72,1.02),hR=(-.34,.02,.82),eL=(.6,.2,-.6))
    c.pose(lerp(h,dict(cheer(x,1)),ez((x-.75)/.3)),B1,yaw(g)); q=op(11,'bat'); y=run(x*13,1); y['bat']=None; q.pose(y,B1+r*min(3.5,-3.6+x*4.6)+V((.55,-.55,0)),yaw(r)); a.pose(P_END,L,yaw(v))
    m=B1+g*.86+V((0,0,1.02)); 
    if not got: put(ball,(B1+g*9+V((0,0,1.5))).lerp(m,x/.5),.075); trail.hide_render=True
    elif x<.75: put(ball,m,.07); trail.hide_render=True
    else: noball()
    look(B1+mix((-5.0,.6,1.35),(-4.5,.9,1.25),x/1.6),B1+V((-.1,.05,.95)),32,2.6,B1+V((0,0,1))); return [(c,SP['def'].get('1B',''))]
def s_kpitch(sc,t):
    common(sc,t); c=pitcher(sc); c.pose(pitch(sc,t,.45),MOUND,0); batter(sc).show(False); (us(SP['def'].get('C','포수'),'mask','focus')).show(False); ump().show(False); crowd(t,.1)
    tr=.45+1.22
    if t>=tr: b=sc.REL.lerp(V((0,0,.8)),(t-tr)/.6); put(ball,b,.09)
    u=t/2; m=sc.pm; look(MOUND+mix((1.5*m,-5.0,.75),(1.1*m,-4.5,.85),u),MOUND+mix((0,0,1.02),(0,-.3,.98),u),36,1.6,MOUND+V((0,-.3,1))); return [(c,sc.d['name'])] if t<1.2 else []
def s_kswing(sc,t):
    tt=t+1.28; tc=timeline.CONTACT; common(sc,tt); pitcher(sc).pose(pitch(sc,tt,.35),MOUND,0); p=swing(sc,tt,tc-.05)
    batter(sc).pose(p,sc.BL,sc.yaw); thrown(sc,tt,.35,tc,False)
    if tt>tc+.09: put(ball,(-.02,-1.80,.72),.07); trail.hide_render=True
    crowd(t,.1+.4*ez((t-.9)/.3)); u=t/1.4; look(mix((2.9*sc.m,2.5,1.15),(2.5*sc.m,2.4,1.1),u),(-.42*sc.m,-.1,.98),33); return []
def s_kfist(sc,t):
    common(sc,t); c=pitcher(sc,'open'); k=ez(t/.35); m=sc.pm; p=dict(pel=(0,0,.60+.10*max(0,S(t*6))*(1-ez((t-1)/.4))),tr=(-6*k,0,10*k),hr=(-6*k,0,0),hR=(-.42,-.18+.06*S(t*14),1.05+.42*k),eR=(-1,.1,-.1),hL=(.32,-.16,.78)); c.pose(mir(p) if m<0 else p,MOUND+V((0,-.6,0)),8*m); batter(sc).show(False); us(SP['def'].get('C','포수'),'mask','focus').show(False); ump().show(False)
    crowd(t,.5); u=t/1.9; look(MOUND+mix((-.9*m,-4.6,.8),(-.6*m,-4.2,.95),u),MOUND+V((0,-.5,1.08)),36,1.4,MOUND+V((0,-.6,1))); return []
def s_end(sc,t):
    for c in _c.values(): c.show(False)
    noball(); n=SP['best']['name']; pit=SP['best'].get('pit'); win=SP['res']=='win'; L=P(n)[('throws' if pit else 'bats')]=='L'; b=S(t*4)
    c=us(n,'glove' if pit else 'bat','open' if win else 'smile')
    if win and not pit: p=dict(pel=(0,0,.60+.012*b),tr=(-4,0,8),hr=(-4,4*S(t*2),-4),bg=(-.33,-.16,.98),bat=(-.35,.62,.70),one='L',hL=(.46,-.12,1.46+.05*S(t*8)),eL=(1,.1,.1),fL=(.17,0,.075),fR=(-.15,.02,.075))
    elif win: p=dict(pel=(0,0,.60+.012*b),tr=(-4,0,-6),hr=(-4,4*S(t*2),4),hR=(-.46,-.12,1.46+.05*S(t*8)),eR=(-1,.1,.1),hL=(.26,-.30,.86))
    elif pit: p=dict(idle(t),hL=(.20,-.32,.86),hR=(-.40,-.05,.66))
    else: p=dict(idle(t),bg=(-.33,-.18,.92),bat=(-.42,.50,.75),one='L',hL=(.38,-.06,.66))
    c.pose(mir(p) if L else p,(0,1.2,0),(180-14) if not L else 180+6)
    q=[(1.7,-1.6),(-1.1,-2.2),(-2.6,-1.4)]
    for i,(m,xy) in enumerate(zip(bench(3,[n]),q)): us(m,'cap','open' if win else 'smile').pose(jump(t,i*1.4,.2) if win else dict(idle(t,i*2),hL=(.38,-.05,.67),hR=(-.38,-.05,.67)),(xy[0],xy[1],0),180)
    crowd(t,.6 if win else .12); confetti(t+.3 if win else None); e=mix((-.75,5.1,1.05),(-.65,4.8,1.1),t/5); look(e,(-.85,1.2,1.0),36,1.6,(0,1.2,1)); return []

def innings(sc,after):
    """그 장면 때의 전광판"""
    a,h=('us','th') if SP['away'] else ('th','us'); nm={'us':SP['teamName'],'th':short}
    if sc is None: s={'us':0,'th':0} if not after else {'us':SP['us'],'th':SP['th']}; n=len(SP['usInn']); f=lambda w:SP[w+'Inn'] if after else ['']*n
    else:
        d=sc.d; s=d['after' if after else 'before']['score']; n=len(SP['usInn']); cur=d['half']
        def f(w):   # 끝난 이닝 + 지금 공격 중인 이닝의 득점
            o=[]
            for i in range(1,n+1):
                full=i<d['inn'] or (i==d['inn'] and w==a and cur==h); o.append(SP[w+'Inn'][i-1] if full else '')
            if w==cur:
                k=d['inn']-1; q=s[w]-sum(int(x) for x in o[:k] if str(x).isdigit())
                if q>0: o[k]=str(q)
            return o
    return [(nm[w],f(w),s[w]) for w in(a,h)]
def setboard(name,sc,st):
    if name=='end': field.board(innings(None,True),{'win':SP['headline'] if len(SP['headline'])<12 else '승리!','lose':'수고했어요','draw':'무승부'}[SP['res']]); return
    if sc is None: field.board(innings(None,False),'플레이볼!'); return
    d=sc.d; on,o=st; field.board(innings(sc,on),d['title'] if on and d['runs'] and len(d['title'])<11 else '%d회%s %s'%(d['inn'],d['side'],'무사' if not o else '%d사'%o))

if __name__=='__main__':
    s=setup(A.spp,W,H); ext='png' if A.step==1 else 'jpg'; s.render.image_settings.file_format='PNG' if A.step==1 else 'JPEG'; s.render.image_settings.compression=15
    shots,total=timeline.frames(SP); pi,pn=map(int,A.part.split('/')); lo,hi=total*pi//pn,total*(pi+1)//pn; lab={}; tt=time.time(); done=0; cam((0,0,1),(0,1,1),30)
    for name,f0,n,i,off in shots:
        if A.only and name not in A.only.split(','): continue
        sc=Sc(SP['scenes'][i]) if i is not None else None; shown=None
        for k in range(A.step//2,n,A.step):
            f=f0+k; t=k/FPS+off; SHOT=name
            if not lo<=f<hi: continue
            st=timeline.state(SP,i,name,t) if sc else (False,0)
            if st!=shown: setboard(name,sc,st); shown=st
            L=globals()['s_'+name](sc,t); bpy.context.view_layer.update()
            lab[f]=[(txt,q.x,1-q.y,q.z) for c,txt in L if txt for q in[w2c(s,s.camera,c.head_top)]]
            p='%s/%04d.%s'%(A.out,f,ext)
            if not os.path.exists(p): s.render.filepath=p; bpy.ops.render.render(write_still=True); done+=1
        print('SHOT',name,f0,n,round(time.time()-tt),flush=True)
    json.dump(lab,open('%s/labels-%d.json'%(A.out,pi),'w'),ensure_ascii=False); print('DONE',done,'장',round(time.time()-tt),'초, 전체',total,flush=True)
