# links/NN.txt 의 주소에서 영상을 받아 확인하고 out/NN.mp4 로 둔다. 결과는 out/log.txt
import glob,html,json,os,re,subprocess,urllib.request
from urllib.parse import urlparse
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36'}
MAX=60*1024*1024
HOSTS=('x.ai','grok.com','grokusercontent.com','video.twimg.com')   # 여기서만 받는다
def allowed(u):
    p=urlparse(u);h=(p.hostname or '').lower()
    return p.scheme=='https' and (any(h==a or h.endswith('.'+a) for a in HOSTS) or u.startswith('https://raw.githubusercontent.com/gwanwoo3456-pixel/ojaegyu/'))
class Red(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,q,fp,code,msg,hd,new):
        if not allowed(new):raise ValueError('허용 안 된 곳으로 넘어감: '+(urlparse(new).hostname or ''))
        return super().redirect_request(q,fp,code,msg,hd,new)
OP=urllib.request.build_opener(Red)
def get(u):
    if not allowed(u):raise ValueError('허용 안 된 주소: '+(urlparse(u).hostname or ''))
    with OP.open(urllib.request.Request(u,headers=UA),timeout=90) as r:
        b=r.read(MAX+1)
        if len(b)>MAX:raise ValueError('너무 큼')
        return b,r.headers.get('Content-Type','')
def ok(p):
    try:
        d=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',p],capture_output=True,text=True,timeout=60).stdout)
        s=d['streams'][0];t=float(d['format']['duration']);return f"{s['width']}x{s['height']} {t:.1f}s" if s['width']>=400 and 2<=t<=16 else ''
    except Exception:return ''
log=[]
for f in sorted(glob.glob('links/[0-9][0-9].txt')):
    n=os.path.basename(f)[:2];o=f'out/{n}.mp4';u=re.search(r'https://\S+',open(f,encoding='utf-8',errors='ignore').read())
    if not u:log.append(f'{n} 주소 없음');continue
    u=u[0].rstrip('.,)>"\'`');tag=f'out/{n}.src'
    if os.path.exists(o) and os.path.exists(tag) and open(tag).read()==u:log.append(f'{n} 있음');continue
    try:
        b,t=get(u)
        if b'ftyp' not in b[:64]:
            # 공유 페이지이면 그 안의 영상 주소를 찾는다
            x=html.unescape(b.decode('utf-8','ignore')).replace('\\u002F','/').replace('\\/','/')
            m=[v for v in re.findall(r'https://[^\s"\'<>\\]+?\.mp4[^\s"\'<>\\]*',x) if allowed(v)]
            m+=['https://assets.grok.com/'+v for v in re.findall(r'users/[0-9a-f-]{36}/[^\s"\'<>\\]*?\.mp4',x)]
            m=[v for v in dict.fromkeys(m) if '/users/' in v or 'imagine-public' in v or 'generated' in v]
            ids=len(set(re.findall(r'generated/([0-9a-f-]{36})',x)))
            if not m:raise ValueError(f'페이지에 우리 영상 주소가 없음 (그림 번호 {ids}개, imagine_videos {x.count("imagine_videos")}번)')
            b,t=get(m[0])
        open('/tmp/v.mp4','wb').write(b);r=ok('/tmp/v.mp4')
        if not r:raise ValueError('열리지 않는 영상')
        open(o,'wb').write(b);open(tag,'w').write(u);log.append(f'{n} 받음 {r}')
    except Exception as e:log.append(f'{n} 실패 {type(e).__name__} {str(e)[:120]}')
open('out/log.txt','w').write('\n'.join(log)+'\n');print('\n'.join(log))
