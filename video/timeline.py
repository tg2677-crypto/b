"""대본(spec) → 샷 목록. 렌더(render.py)와 자막·소리(compose.py)가 같이 써요."""
FPS=24
def shots(sp):
    """[(샷 이름, 길이(초), 장면 번호 또는 None)]"""
    L=[('wide',3.4,None)]
    for i,s in enumerate(sp['scenes']):
        k,top=s['kind'],s['top']; add=lambda n,d:L.append((n,d,i))
        if k=='k': add('kpitch',2.0); add('kswing',1.4); add('kfist',1.9)
        else:
            if top: add('hero',2.4)
            if top and any(s['before']['bases']): add('run',1.8)
            if top: add('pitch',2.4)
            add('slow',2.4)
            if k=='hr':
                add('fly',2.7)
                if top: add('wall',1.6); add('trot',2.4)
                add('home',4.4 if top else 3.2)
            else:
                add('drop',2.3)
                if k=='ghr': add('home',4.4 if top else 3.2)
                elif k=='sac': add('home',2.8) if s['runs'] else None
                else:
                    add('base',2.1)
                    if s['runs']: add('home',4.2 if s['end'] else 2.8)
    L.append(('end',5.0,None)); return L
def frames(sp):
    """[(이름, 시작 장, 장수, 장면 번호)], 전체 장수"""
    o=[];f=0
    for n,d,i in shots(sp): k=round(d*FPS); o.append((n,f,k,i)); f+=k
    return o,f
CONTACT=2.15          # pitch·slow 샷에서 공이 맞는 시각
SLOW_T=lambda t: CONTACT+(-.34+t*.24 if t<1.9 else .116+(t-1.9)*.6)
HOME_T=1.45           # home 샷에서 홈을 밟기 시작하는 시각
