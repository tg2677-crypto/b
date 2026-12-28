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
            add('slow',(1.5,.75),(2.0,.4))
            if k=='hr':
                add('fly',(1.7,.1),(2.2,0))
                if top: add('wall',None,(1.5,0)); add('trot',None,(1.6,0))
                add('home',(1.9,.5),(3.3,.7))
            else:
                add('drop',(1.6,0),(1.9,0))
                if k=='ghr': add('home',(1.9,.5),(3.3,.7))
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
SLOW_T=lambda t: CONTACT+(-.34+t*.24 if t<1.9 else .116+(t-1.9)*.6)
def big(s): return bool(s['top'] and 'hr' in s['kind'] or s['end'])      # 온 팀이 뛰어나오는 홈인
def home_t(s): return 1.45 if big(s) else 1.10                            # home 샷에서 홈을 밟기 시작하는 시각
BOARD_T=.5            # board 샷에서 숫자가 바뀌는 시각
