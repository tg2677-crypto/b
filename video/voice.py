"""장내 아나운서 음성 조각 만들기 (제미나이 음성 합성). 만든 조각은 video/voice/에 저장해 두고 compose.py가 골라 써요.
  python video/voice.py                 기록에 있는 우리 선수 이름과 상황 문구 중 아직 없는 것만 만들기
  python video/voice.py 홍길동 김철수     기록이 아직 없는 새 팀원 이름도 함께 만들기
  python video/voice.py --redo 홍길동    이미 있는 조각을 다시 만들기
선수 이름이 구글로 전송돼요. 열쇠는 환경 변수 GEMINI_API_KEY로 넣어요."""
import sys,os,json,base64,glob,subprocess,time,urllib.request,urllib.error,io,wave
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DIR=ROOT+'/video/voice'
MODEL=os.environ.get('VOICE_MODEL','gemini-3.8-flash-tts'); VOICE='Puck'; SR=24000; BATCH=25      # 무료 한도가 모델마다 하루 10번이라 한 번에 여러 줄을 읽혀요
HR=['홈런','2점 홈런','3점 홈런','만루홈런','그라운드 홈런']; HIT=['안타','2루타','3루타']
PHRASES=['플레이볼','타석에는','마운드에는','오늘의 선수','삼진','위기 탈출 삼진','병살','희생플라이']+HR+HIT+[a+' '+h for a in('적시','2타점','3타점') for h in HIT]+[a+' '+h for a in('역전','동점','끝내기') for h in HIT+['희생플라이','홈런','2점 홈런','3점 홈런','만루홈런','그라운드 홈런']]
SAY={'삼진':'삼진 아웃','위기 탈출 삼진':'위기 탈출, 삼진 아웃','병살':'병살, 더블 플레이','오늘의 선수':'오늘의 선수는'}   # 화면 글자와 다르게 읽는 것
CALM={'타석에는','마운드에는','오늘의 선수'}
def names():
    teams={t['dir']:t['name'] for t in json.load(open(ROOT+'/src/teams.json',encoding='utf8'))}; o=set()
    for d,n in teams.items():
        for f in glob.glob(f'{ROOT}/{d}/seasons/2*.json'):
            j=json.load(open(f,encoding='utf8'))
            for k in('boxBat','boxPit'):
                h=j[k]['head']; o|={r[h.index('이름')].strip() for r in j[k]['rows'] if r[h.index('팀')]==n}
    return {x for x in o if 2<=len(x)<=5 and all('가'<=c<='힣' for c in x) and x!='합계'}
def ask(lines,again=3):
    text='Say like an excited Korean baseball stadium announcer, with a silent 2 second pause between lines:\n\n'+'\n\n[long pause]\n\n'.join(l+('...' if l in CALM or l==SAY['오늘의 선수'] else '!') for l in lines)
    body={'contents':[{'parts':[{'text':text}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':VOICE}}}}}
    try:
        r=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',json.dumps(body).encode(),{'Content-Type':'application/json','x-goog-api-key':os.environ.get('GEMINI_API_KEY','dummy')})
        p=json.load(urllib.request.urlopen(r,timeout=170))['candidates'][0]['content']['parts'][0]['inlineData']; b=base64.b64decode(p['data'])
        if b[:4]==b'RIFF': b=wave.open(io.BytesIO(b)).readframes(10**9)
        return np.frombuffer(b[:len(b)//2*2],np.int16).astype(np.float32)/32768
    except urllib.error.HTTPError as e:
        t=e.read().decode(errors='ignore'); print('  오류',e.code,'오늘 무료 한도를 다 썼어요' if 'PerDay' in t else '')
        if 'PerDay' in t: sys.exit('내일 다시 돌리면 남은 것만 이어서 만들어요')
        if e.code in(429,500,503) and again: time.sleep(35); return ask(lines,again-1)      # 1분에 몇 번까지라는 한도
    except Exception as e: print('  오류',repr(e)[:120])
def split(x,n):
    """조용한 틈마다 잘라 n조각으로 나누기. 안 되면 None"""
    if os.environ.get('VOICE_RAW'): np.save(os.environ['VOICE_RAW']+'/%d.npy'%(time.time()*1000),x)
    h=SR//100; e=np.sqrt(np.convolve(x**2,np.ones(h*3)/(h*3),'same')[::h]); on=np.where(e>max(e)*.03)[0]
    if not len(on): return None
    for gap in range(120,38,-4):      # 줄 사이 틈은 부를 때마다 조금씩 달라서, 조각 수가 맞는 길이를 찾아요
        cut=[(a,b) for a,b in zip(on,on[1:]) if b-a>gap]; ends=[on[0]]+[v for g in cut for v in g]+[on[-1]]; o=list(zip(ends[::2],ends[1::2]))
        if len(o)==n+1 and o[0][1]-o[0][0]>350: o=o[1:]      # 맨 앞의 지시문까지 소리 내어 읽은 경우
        elif len(o)!=n: continue
        if max(b-a for a,b in o)<350: break
    else: return None
    return [x[max(0,(a-3)*h):(b+8)*h] for a,b in o]
def save(key,c):
    c=c/max(1e-6,np.sqrt(np.mean(c**2)))*.16; c=np.tanh(c*1.2)/1.2; f=np.minimum(1,np.minimum(np.arange(len(c))/200,np.arange(len(c))[::-1]/900)); pcm=(c*f*32000).clip(-32000,32000).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-c:a','libopus','-b:a','40k',f'{DIR}/{key}.ogg'],input=pcm,check=True)
if __name__=='__main__':
    os.makedirs(DIR,exist_ok=True); a=sys.argv[1:]; redo='--redo' in a; extra=[x for x in a if x!='--redo']
    want=extra if redo else PHRASES+sorted(names()|set(extra)); todo=[k for k in want if redo or not os.path.exists(f'{DIR}/{k}.ogg')]; print('만들 것',len(todo))
    size=BATCH
    while todo and size:
        left=[]; groups=[g for kind in(True,False) for t in [[k for k in todo if (k in PHRASES)==kind]] for g in [t[i:i+size] for i in range(0,len(t),size)]]
        for g,x in zip(groups,map(lambda g:ask([SAY.get(k,k) for k in g]),groups)):
            c=split(x,len(g)) if x is not None else None
            print('  ' if c else '실패',g,[round(len(y)/SR,2) for y in c] if c else '',flush=True)
            if c: [save(k,y) for k,y in zip(g,c)]
            else: left+=g
        todo=left; size//=2
    if todo: sys.exit('못 만든 것: '+', '.join(todo))
