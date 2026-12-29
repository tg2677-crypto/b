"""자막·소리 합성: python compose.py 대본.json 프레임폴더 출력.mp4 [--sheet 확인용.png]
소리만 새로 넣기(그림은 그대로): python compose.py 대본.json 기존영상.mp4 출력.mp4 --audio"""
import sys,os,json,math,subprocess,glob,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
import numpy as np, timeline
SP=json.load(open(sys.argv[1],encoding='utf8')); D,OUT=sys.argv[2:4]
(W,H),FPS=timeline.SIZE,timeline.FPS; F=os.path.dirname(os.path.abspath(__file__))+'/fonts/'; ft=lambda n,s:ImageFont.truetype(F+n,s)
SH,TOTAL=timeline.frames(SP); SC=SP['scenes']; short=SP['opp'].split('(')[0].strip()
_u=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/uniforms.json',encoding='utf8')); rgb=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
DK=rgb(_u[SP['team']]['dark']); GO=rgb(_u[SP['team']]['main']); OC=rgb(_u['opp'][SP['team']]['main']); CR=(255,250,240)
lab={}
for f in glob.glob(D+'/labels*.json'): lab.update(json.load(open(f)))
eo=lambda x:1-(1-min(1,max(0,x)))**3
def tx(d,xy,t,f,c,a='lm',sw=0,sc=None): d.text(xy,t,font=f,fill=c,anchor=a,stroke_width=sw,stroke_fill=sc)
def fit(n,s,t,w):
    while ft(n,s).getlength(t)>w and s>12: s-=2
    return ft(n,s)
_b={}
def bug(score,inn,outs,bases):
    k=json.dumps([score,inn,outs,bases])
    if k in _b: return _b[k]
    im=Image.new('RGBA',(360,96)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,359,95),12,fill=(20,20,24,228)); order=('us','th') if SP['away'] else ('th','us')
    for y,w in zip((26,68),order): n=SP['teamName'] if w=='us' else short; d.rounded_rectangle((12,y-13,18,y+13),3,fill=GO if w=='us' else OC); tx(d,(30,y),n,fit('bh.ttf',26,n,128),CR); tx(d,(186,y),str(score[w]),ft('bh.ttf',32),CR,'mm')
    d.line((222,14,222,82),fill=(255,255,255,60),width=2)
    if outs is None: tx(d,(291,48),inn,ft('bh.ttf',28),GO,'mm')
    else:
        tx(d,(256,30),inn,fit('bh.ttf',22,inn,60),CR,'mm')
        for i in range(2): d.ellipse((240+i*20,58,252+i*20,70),fill=GO if i<outs else (255,255,255,60))
        for (x,y),on in zip(((335,50),(316,31),(297,50)),bases): d.polygon([(x,y-13),(x+13,y),(x,y+13),(x-13,y)],fill=GO if on else (255,255,255,55))
    _b[k]=im; return im
def lower(l1,l2,num=None):
    nw=max(112,int(ft('gr.ttf',64).getlength(num))+36) if num else 0; f1,f2=fit('bh.ttf',50,l1,430),fit('p.otf',25,l2,592-nw); w=int(max(f1.getlength(l1),f2.getlength(l2)))+56+nw; im=Image.new('RGBA',(w,122)); d=ImageDraw.Draw(im); x=28
    d.rounded_rectangle((0,0,w-1,121),14,fill=DK+(238,))
    if num: d.rounded_rectangle((0,0,nw,121),14,fill=GO+(255,)); d.rectangle((nw-20,0,nw,121),fill=GO+(255,)); tx(d,(nw/2,60),num,ft('gr.ttf',64),DK,'mm'); x=nw+24
    tx(d,(x,42),l1,f1,CR); tx(d,(x,91),l2,f2,GO); return im
def big(t,s,c=None):
    f=fit('bh.ttf',s,t,630); s=f.size; w=int(f.getlength(t))+60; im=Image.new('RGBA',(w,int(s*1.5))); tx(ImageDraw.Draw(im),(w/2,s*.75),t,f,c or GO,'mm',max(6,s//13),DK); return im
JOSA=lambda n,a,b: n+(a if n and '가'<=n[-1]<='힣' and (ord(n[-1])-0xAC00)%28 else b)
def opening():
    im=Image.new('RGBA',(640,190)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,639,189),20,fill=DK+(238,)); t=f"{SP['teamName']} vs {short}"; tx(d,(320,62),t,fit('bh.ttf',62,t,580),CR,'mm')
    for y,l in((116,SP['dateText']),(152,' · '.join(x for x in(SP['league'],SP['place']) if x))): tx(d,(320,y),l,fit('p.otf',27,l,590),GO,'mm')
    return im
OPEN=opening()
def situ(s): 
    b=s['before']; o='무사' if not b['outs'] else '%d사'%b['outs']; on=[i for i,x in enumerate(b['bases']) if x]; r='만루' if len(on)==3 else ' '.join(['·'.join(str(i+1) for i in on)+'루']) if on else '주자 없음'; return f"{s['inn']}회{s['side']} {o} {r}"
def who(s):
    if s['kind']=='dp': return lower(situ(s).replace('·',','),short+' 공격')   # 상대 타자가 나오는 장면이라 우리 선수 이름은 다음 샷에
    p=SP['people'].get(s['name'],{}); return lower(s['name'],situ(s)+(f" · {b['us']} 대 {b['th']}" if (b:=s['before']['score']) else ''),p.get('num') or None)
WHO=[who(s) for s in SC]; TTL=[big(s['title'],132 if s['top'] else 112) for s in SC]; HIT=big('딱!',130,(255,255,255)); HR=big('홈런!',170)
def card():
    b=SP['best']; im=Image.new('RGBA',(560,440)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,559,439),20,fill=DK+(242,)); mut=(205,205,205); a,h=(CR,mut) if SP['us']>=SP['th'] else (mut,CR)
    tx(d,(280,46),SP['headline'],fit('bh.ttf',34,SP['headline'],500),GO,'mm'); us,th=str(SP['us']),str(SP['th'])
    tx(d,(100,132),SP['teamName'],fit('bh.ttf',34,SP['teamName'],150),a,'mm'); tx(d,(464,132),short,fit('bh.ttf',34,short,150),h,'mm'); tx(d,(264,128),us,ft('bh.ttf',76),GO if SP['us']>=SP['th'] else mut,'rm'); tx(d,(282,122),':',ft('bh.ttf',50),CR,'mm'); tx(d,(302,128),th,ft('bh.ttf',76),h,'lm')
    d.line((36,200,524,200),fill=(255,255,255,60),width=2); num=SP['people'].get(b['name'],{}).get('num'); tx(d,(36,240),(num+'번 ' if num else '')+b['name'],ft('bh.ttf',42),CR); tx(d,(524,242),b['pos'],ft('p.otf',26),GO,'rm'); n=len(b['line'])
    for i,(k,v) in enumerate(b['line']): x=36+488*(i+.5)/n; tx(d,(x,322),str(v),ft('bh.ttf',66),GO,'mm'); tx(d,(x,382),k,ft('p.otf',25),CR,'mm')
    return im
CARD=card().resize((640,503),Image.LANCZOS)
def paste(im,o,x,y,a=1,s=1):
    if a<=0: return
    if s!=1: o=o.resize((max(1,int(o.width*s)),max(1,int(o.height*s))),Image.BICUBIC)
    if a<1: o=o.copy(); o.putalpha(o.getchannel('A').point(lambda v:int(v*a)))
    im.paste(o,(int(x),int(y)),o)
def pop(im,o,cx,cy,t,hold,rot=0):
    if t<0 or t>hold: return
    s=.5+.5*eo(t/.14)+.12*math.sin(min(1,t/.28)*math.pi); a=min(1,(hold-t)/.18)
    if rot: o=o.rotate(rot,expand=True,resample=Image.BICUBIC)
    paste(im,o,cx-o.width*s/2,cy-o.height*s/2,a,s)
FIRST={}   # 장면마다 이름 소개를 띄울 샷
for n,a,k,i,_o in SH:
    if i is not None and i not in FIRST: FIRST[i]=a
def shot(i):
    for n,a,k,sc,off in SH:
        if a<=i<a+k: return n,(i-a)/FPS+off,k/FPS,sc,a
def title_at(n,sc):
    """이 샷에서 결과 글자(안타! 삼진!)가 뜨는 시각. 없으면 None. 아나운서도 이때 외쳐요"""
    s=SC[sc]; names=[x[0] for x in SH if x[3]==sc]
    if n=='base' and 'home' in names: return None
    if n=='drop' and s['kind']=='sac' and 'home' not in names: return 1.1
    return {'kfist':.05,'base':.95,'dpturn':1.8,'home':timeline.home_t(s)+(.5 if timeline.big(s) else .12)}.get(n)
def frame(i):
    im=Image.open('%s/%04d.png'%(D,i)).convert('RGB'); 
    if im.size!=(W,H): im=im.resize((W,H),Image.LANCZOS)
    n,t,dur,sc,a=shot(i); d=ImageDraw.Draw(im,'RGBA'); fl=ft('bh.ttf',24)
    for nm,x,y,z in lab.get(str(i),[]):
        if z<=0 or not(.02<x<.98 and .04<y<.98): continue
        w=fl.getlength(nm)+22; X,Y=min(W-w/2-8,max(w/2+8,x*W)),y*H-20; d.rounded_rectangle((X-w/2,Y-17,X+w/2,Y+17),9,fill=DK+(225,)); tx(d,(X,Y),nm,fl,CR,'mm')
    if n=='wide': u=eo((t-.4)/.35)*(1-eo((t-2.45)/.25)); paste(im,OPEN,40,860+40*(1-u),u)
    elif n=='end': u=eo((t-.35)/.45); paste(im,CARD,40,745+60*(1-u),u)
    else:
        s=SC[sc]; af,outs=timeline.state(SP,sc,n,t); st=s['after' if af else 'before']; over=af and s['end']
        B=bug(st['score'],'경기 끝' if over else '%d회%s'%(s['inn'],s['side']),None if over else outs,[bool(x) for x in st['bases']] if not over else []); paste(im,B,(W-B.width*1.4)/2,92,1,1.4)
        T=(i-FIRST[sc])/FPS; u=eo((T-.15)/.3)*(1-eo((T-(1.75 if n=='hero' else 1.3))/.2)); paste(im,WHO[sc],36-60*(1-u),985,u)
        if n=='slow': pop(im,HIT,520 if P_L(s) else 200,330,t-timeline.HIT_T,.75,8)
        if n=='wall': pop(im,HR,360,960,t-.62,2,4)
        if n=='trot': pop(im,HR,360,960,t+.88,2.2,4)
        at=title_at(n,sc)
        if at is not None: pop(im,TTL[sc],W/2,1010,t-at,9)
    if i>TOTAL-14: im=Image.blend(Image.new('RGB',(W,H),(14,12,12)),im,(TOTAL-1-i)/13)
    return im
P_L=lambda s: SP['people'].get(s['name'],{}).get('bats')=='L'
VO=os.path.dirname(os.path.abspath(__file__))+'/voice/'      # 아나운서 음성 조각 (voice.py로 만들어요)
def call(title):
    """결과 글자에 맞는 음성 이름. 똑같은 것이 없으면 앞말을 하나씩 빼고 찾아요 (2점 그라운드 홈런 → 그라운드 홈런)"""
    w=title.rstrip('!').split()
    while w and not os.path.exists(VO+' '.join(w)+'.ogg'): w=w[1:]
    return ' '.join(w)
def voices():
    """아나운서 대사 [(외칠 시각, 음성 이름들, 늦어도 되는 시간)]"""
    o=[]
    for j,(n,a,c,i,off) in enumerate(SH):
        t=a/FPS
        if n=='wide': o.append((t+.55,['플레이볼'],.5))
        elif n=='end': o.append((t+.5,['오늘의 선수',SP['best']['name']],1.5))
        else:
            s=SC[i]
            if a==FIRST[i] and s['kind']!='dp': o.append((t+.08,(['마운드에는' if s['kind']=='k' else '타석에는'] if s['top'] else [])+[s['name']],.75))      # 병살은 상대 타석이라 이름을 안 불러요
            at=title_at(n,i)
            if at is not None: o.append((t+at-off,[call(s['title'])],1.2))
    return o
def announce(sr,N):
    """대사를 겹치지 않게 차례로 놓은 소리 한 줄"""
    v=np.zeros(N); free=0; miss=set()
    for t,keys,late in voices():
        have=[k for k in keys if k and os.path.exists(VO+k+'.ogg')]; miss|={k for k in keys if k and k not in have}
        if not have or keys[-1] not in have: continue      # 이름 음성이 없는 선수는 조용히 넘어가요
        x=np.concatenate([np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',VO+k+'.ogg','-f','s16le','-ar',str(sr),'-ac','1','-'],capture_output=True,check=True).stdout,np.int16)/32768 for k in have]); t0=max(t,free)
        if t0-t>late: print('아나운서 건너뜀 %.1f초'%t,have); continue
        a=int(t0*sr); x=x[:N-a]; v[a:a+len(x)]+=x; free=t0+len(x)/sr+.06; print('아나운서 %5.2f초 (%+.2f) %s'%(t0,t0-t,' '.join(have)))
    if miss: print('음성이 없는 말 (python video/voice.py 이름 으로 만들어요):',', '.join(sorted(miss)))
    return v
def audio(p):
    from scipy.signal import butter,sosfilt; from scipy.io import wavfile
    sr=44100; N=int(TOTAL/FPS*sr); r=np.random.default_rng(4); T=np.arange(N)/sr; end=TOTAL/FPS
    bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
    n1,n2=r.normal(size=(2,N)); crowd=np.stack([bp(n1,250,1400)+.35*bp(n2,1400,3800),bp(n2,250,1400)+.35*bp(n1,1400,3800)]); crowd/=np.std(crowd)
    k=[(0,.16)]; ev=[]
    for n,a,c,i,off in SH:
        t=a/FPS-off; L=c/FPS+off; k0=len(k); s=SC[i] if i is not None else {}; g=1 if s.get('top') else .75
        if n in('hero','run','pitch'): k+=[(t+.2,.15),(t+L-.1,.12)]
        if n=='pitch': ev.append(('whoosh',t+1.5,.2))
        if n=='slow': k+=[(t+.1,.12),(t+1.38,.05),(t+1.6,.3*g),(t+L,.45*g)]; ev+=[('whoosh',t+1.0,.35),('crack',t+timeline.HIT_T,.75)]
        if n=='fly': k+=[(t+L*.5,.45*g),(t+L,.6*g)]
        if n=='wall': k+=[(t+.5,.55),(t+.8,1)]
        if n=='trot': k+=[(t+.2,.95),(t+L,.7)]
        if n in('drop','base'): k+=[(t+L*.5,.6*g),(t+L,.5*g)]
        if n=='home': h=t+timeline.home_t(s); k+=[(t+.1,.5*g),(h+.1,.6*g),(h+.5,1.05*g),(t+L,.6*g)]; ev+=[('win' if s['top'] else 'riff',h+(.45 if s['top'] else .1),1)]
        if n=='dpturn': k+=[(t+.5,.25),(t+1.7,.4),(t+1.95,.95*g),(t+L,.5*g)]; ev+=[('mitt',t+.42,.6),('mitt',t+1.75,.8),('riff',t+1.9,.9)]
        if n=='board': k+=[(t+timeline.BOARD_T,.5*g),(t+timeline.BOARD_T+.25,.85*g),(t+L,.5*g)]; ev.append(('ding',t+timeline.BOARD_T,.5))
        if n=='kpitch': k+=[(t+.2,.15),(t+L,.12)]; ev.append(('whoosh',t+1.55,.2))
        if n=='kswing': k+=[(t+.6,.08),(t+.95,.5*g)]; ev+=[('whoosh',t+.72,.4),('mitt',t+.98,.7)]
        if n=='kfist': k+=[(t+.2,.8*g),(t+L,.45*g)]; ev.append(('riff',t+.05,.9))
        if n=='end': q=.7 if SP['res']=='win' else .28; k+=[(t+.5,q),(t+4,q*.65),(end,0)]; ev.append(('end' if SP['res']=='win' else 'calm',t+.35,1))
        k[k0:]=[(x,y) for x,y in k[k0:] if x>=a/FPS]      # 앞을 잘라낸 샷의 함성이 앞 샷에 끼어들지 않게
    k=sorted((max(0,x),y) for x,y in k); out=crowd*.16*np.interp(T,*zip(*k))*(1+.12*np.sin(T*5.1)*np.sin(T*1.7))
    def add(t,x,g=1):
        a=max(0,int(t*sr)); x=x[:max(0,N-a)]; out[:,a:a+len(x)]+=x*g
    q=np.arange(int(.35*sr))/sr; crack=(r.normal(size=len(q))*np.exp(-q*220)*1.2+np.sin(2*np.pi*1150*q)*np.exp(-q*60)*.7+np.sin(2*np.pi*620*q)*np.exp(-q*45)*.6+np.sin(2*np.pi*2100*q)*np.exp(-q*90)*.3)
    mitt=bp(r.normal(size=len(q)),120,900)*np.exp(-q*55)*3
    q=np.arange(int(.5*sr))/sr; wh=bp(r.normal(size=len(q)),500,2200)*np.sin(np.pi*q/.5)**2
    def note(f0,L):
        q=np.arange(int(L*sr))/sr; e=np.minimum(1,q/.012)*np.minimum(1,(L-q)/.06); return sum(a*np.sin(2*np.pi*f0*h*q+.15*np.sin(2*np.pi*6*q)) for h,a in((1,.6),(2,.45),(3,.2),(4,.22),(8,.06)))*e
    q=np.arange(int(.9*sr))/sr; ding=(np.sin(2*np.pi*1318.5*q)+.6*np.sin(2*np.pi*1975.5*q))*np.exp(-q*5)*.35
    def organ(t,seq,g):
        for ch,L in seq:
            for m in ch: add(t,note(440*2**((m-69)/12),L),g)
            t+=L+.03
    # 짧은 오르간 반주 (직접 만든 음)
    ORG=dict(open=[((60,64,67),.22),((60,64,67),.22),((62,65,69),.22),((64,67,72),.5)],riff=[((64,67,72),.16),((65,69,74),.16),((67,72,76),.5)],
        win=[((60,64,67,72),.2),((60,64,67,72),.2),((65,69,72,77),.36),((67,71,74,79),.36),((72,76,79,84),1.5)],end=[((65,69,72),.4),((67,71,74),.4),((60,64,67,72,76),2.6)],calm=[((60,64,69),.6),((62,65,69),.6),((60,64,67),2.2)])
    organ(.35,ORG['open'],.045)
    for n,t,g in ev:
        if n in ORG: organ(t,ORG[n],.045*g)
        else: add(t,{'crack':crack,'whoosh':wh,'mitt':mitt,'ding':ding}[n],g)
    # 아나운서: 말하는 동안 관중·반주를 줄이고, 구장 스피커처럼 살짝 울리게
    v=announce(sr,N); m=int(.12*sr); env=np.convolve(np.abs(v)>.01,np.ones(m)/m,'same').clip(0,1); out*=1-.5*env
    v=sosfilt(butter(2,150,'high',fs=sr,output='sos'),v)
    for d,g,ch in((.085,.22,0),(.11,.22,1),(.21,.12,0),(.25,.12,1)): k2=int(d*sr); out[ch,k2:]+=v[:-k2]*g*1.2
    out+=v*1.2
    out=np.tanh(out*1.1); wavfile.write(p,sr,(out.T/max(1,abs(out).max())*32000).astype(np.int16))
if __name__=='__main__':
    if '--audio' in sys.argv:
        wav=tempfile.mkdtemp()+'/a.wav'; audio(wav); sys.exit(subprocess.run(['ffmpeg','-y','-loglevel','error','-i',D,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',OUT]).returncode)
    if '--sheet' in sys.argv:   # 자막 위치 확인용 한 장
        have=sorted(int(os.path.basename(f)[:4]) for f in glob.glob(D+"/*.png")); im=Image.new('RGB',(9*216,((len(have)+8)//9)*384))
        for k,i in enumerate(have): im.paste(frame(i).resize((216,384)),(k%9*216,k//9*384))
        im.save(sys.argv[sys.argv.index('--sheet')+1]); sys.exit()
    miss=[i for i in range(TOTAL) if not os.path.exists('%s/%04d.png'%(D,i))]
    if miss: sys.exit('빠진 장 %d개: %s…'%(len(miss),miss[:5]))
    wav=tempfile.mkdtemp()+'/a.wav'; audio(wav)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264','-crf','27','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(TOTAL): ff.stdin.write(frame(i).tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit('ffmpeg 실패')
    # 표지: 가장 중요한 장면 (페이지에서 글자가 겹치지 않게 자막 없이)
    n,a,k,*_=next((x for x in SH if x[3] is not None and SC[x[3]]['top'] and x[0] in('home','kfist','dpturn','base')),SH[-1]); Image.open('%s/%04d.png'%(D,a+int(k*.75))).convert('RGB').save(os.path.splitext(OUT)[0]+'.jpg',quality=82)
    print('완성',OUT,round(os.path.getsize(OUT)/1e6,1),'MB')
