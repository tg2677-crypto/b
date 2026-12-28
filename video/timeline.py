"""대본(spec) → 샷 목록. 렌더(render.py)와 자막·소리(compose.py)가 같이 써요.
세로 1분 영상: 가장 중요한 장면(top) 하나는 12~17초, 나머지는 4~6초."""
FPS=24
SIZE=(720,1280)       # 완성 영상 크기
def shots(sp):
    """[(샷 이름, 길이(초), 장면 번호 또는 None, 앞을 잘라낸 시간(초))]"""
    L=[('wide',2.4,None,.3)]
    for i,s in enumerate(sp['scenes']):
        k,top=s['kind'],s['top']; add=lambda n,short,long: L.append((n,*(long if top else short),i))
        if k=='k': add('kpitch',(1.4,.5),(1.7,.3)); add('kswing',(1.15,.25),(1.3,.1)); add('kfist',(1.4,0),(2.0,0))
        elif k=='dp': add('slow',(1.5,.75),(1.9,.45)); add('dpturn',(2.7,0),(3.0,0))
        else:
            if top: add('hero',None,(1.9,0))
            if top and any(s['before']['bases']): add('run',None,(1.4,0))
            if top: add('pitch',None,(1.9,.5))
            add('slow',(1.5,.75),(2.0,10/24))
            if k=='hr':
                add('fly',(1.7,.1),(2.2,0))
                if top: add('wall',None,(1.5,0)); add('trot',None,(1.6,0))
                add('home',(1.9,.5),(3.3+wait(s),.7))
            else:
                add('drop',(1.6,0),(1.9,0))
                if k=='ghr': add('home',(1.9,.5),(3.3+wait(s),.7))
                elif k=='sac': add('home',(1.8,.5),(2.6,.4)) if s['runs'] else None
                else:
                    if top or not s['runs']: add('base',(1.5,.4),(1.7,.35))
                    if s['runs']: add('home',(1.8,.5),(3.2,.6))
            if s['runs']: add('board',(1.2,.1),(1.7,0))
    L.append(('end',4.4,None,0)); return [(n,d,i,o) for n,d,*r in L for i,o in [r if r[0] is None else (r[1],r[0])]]
def frames(sp):
    """[(이름, 시작 장, 장수, 장면 번호, 앞을 잘라낸 시간)], 전체 장수"""
    o=[];f=0
    for n,d,i,off in shots(sp): k=round(d*FPS); o.append((n,f,k,i,off)); f+=k
    return o,f
CONTACT=2.15          # pitch·slow 샷에서 공이 맞는 시각
HIT_T,HOLD=34/24,3/24     # slow 샷에서 맞는 순간, 거기서 화면을 멈추는 시간(3장, 히트스톱)
def SLOW_T(t):
    """slow 샷 시각 → 실제 동작 시각. 맞기 전후는 느리게, 맞는 순간은 잠깐 멈춤"""
    x=t-HIT_T
    if x>0: x=max(0,x-HOLD)
    return CONTACT+(x*.24 if x<.48 else .115+(x-.48)*.6)
def big(s): return bool(s['top'] and 'hr' in s['kind'] or s['end'])      # 온 팀이 뛰어나오는 홈인
STAG=.55              # 홈런 때 주자끼리 홈에 들어오는 간격(초)
def wait(s): return .35*sum(1 for x in s['before']['bases'] if x) if big(s) and 'hr' in s['kind'] else 0
def home_t(s): return 1.45+wait(s) if big(s) else 1.10                    # home 샷에서 홈을 밟기 시작하는 시각
BOARD_T=.5            # board 샷에서 숫자가 바뀌는 시각
def state(sp,i,n,t):
    """이 순간의 (점수 반영 여부, 아웃 수). 위쪽 점수판(compose)과 3D 전광판(render)이 같이 써서 늘 같은 장에서 바뀐다"""
    s=sp['scenes'][i]; names=[x[0] for x in shots(sp) if x[2]==i]; k=s['kind']; t+=1e-6
    if k=='k': on=n=='kfist'
    elif k=='dp': on=n=='dpturn' and t>=1.75
    elif n=='board': on=t>=BOARD_T
    elif 'board' in names: on=False
    elif 'home' in names: on=n=='home' and t>=home_t(s)+(.42 if big(s) else .1)
    else: on=n=='base'
    return on,min(2,s['before']['outs']+({'k':1,'sac':1,'dp':2}.get(k,0) if on else 0))
