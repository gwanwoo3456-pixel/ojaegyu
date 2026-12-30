# links/NN.txt 의 주소에서 영상을 받아 확인하고 out/NN.mp4 로 둔다. 결과는 out/log.txt
import base64,glob,html,http.cookiejar,json,os,re,subprocess,urllib.request
from urllib.parse import urlparse
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36'}
MAX=60*1024*1024
HOSTS=('litter.catbox.moe','tmpfiles.org','uguu.se','fbcdn.net')   # 여기서만 받는다
def allowed(u):
    p=urlparse(u);h=(p.hostname or '').lower()
    return p.scheme=='https' and (any(h==a or h.endswith('.'+a) for a in HOSTS) or u.startswith('https://raw.githubusercontent.com/gwanwoo3456-pixel/ojaegyu/'))
class Red(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,q,fp,code,msg,hd,new):
        if not allowed(new):raise ValueError('허용 안 된 곳으로 넘어감: '+(urlparse(new).hostname or ''))
        return super().redirect_request(q,fp,code,msg,hd,new)
OP=urllib.request.build_opener(Red,urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(u,ref=''):
    if not allowed(u):raise ValueError('허용 안 된 주소: '+(urlparse(u).hostname or ''))
    with OP.open(urllib.request.Request(u,headers=dict(UA,**({'Referer':ref} if ref else {}))),timeout=90) as r:
        b=r.read(MAX+1)
        if len(b)>MAX:raise ValueError('너무 큼')
        return b,r.headers.get('Content-Type','')
def ok(p):
    try:
        d=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',p],capture_output=True,text=True,timeout=60).stdout)
        s=d['streams'][0];t=float(d['format']['duration']);return f"{s['width']}x{s['height']} {t:.1f}s" if s['width']>=400 and 2<=t<=16 else ''
    except Exception:return ''
def thumb(p):return subprocess.run(['ffmpeg','-v','error','-i',p,'-frames:v','1','-vf','scale=48:32,format=gray','-f','rawvideo','-'],capture_output=True,timeout=60).stdout
def differ(v,n):
    # 영상의 첫 화면이 그 장면 그림과 얼마나 다른가 (0 같음)
    a,b=thumb(v),thumb(f'scenes/{n}.jpg')
    return sum(abs(x-y) for x,y in zip(a,b))/len(b) if len(a)==len(b)>0 else 255
log=[]
for f in sorted(glob.glob('links/[0-9][0-9].txt')):
    n=os.path.basename(f)[:2];o=f'out/{n}.mp4';u=re.search(r'https://\S+',open(f,encoding='utf-8',errors='ignore').read())
    if not u:log.append(f'{n} 주소 없음');continue
    u=u[0].rstrip('.,)>"\'`');u=re.sub(r'^https?://tmpfiles\.org/(?!dl/)','https://tmpfiles.org/dl/',u);tag=f'out/{n}.src'
    if os.path.exists(o) and os.path.exists(tag) and open(tag).read()==u:log.append(f'{n} 있음');continue
    try:
        b,t=get(u)
        if b'ftyp' not in b[:64]:
            # 안내 페이지: 그 안의 내려받기 주소를 따라간다
            from urllib.parse import urljoin
            pg=u.replace('tmpfiles.org/dl/','tmpfiles.org/');seen=[]
            for base in dict.fromkeys([u,pg]):
                x=html.unescape(get(base)[0].decode('utf-8','ignore')).replace('\\/','/')
                for v in re.findall(r'''(?:href|src|action|data-url)=["']([^"']+)''',x)+re.findall(r'https://[^\s"\'<>]+',x):
                    v=urljoin(base,v)
                    if v not in seen and not re.search(r'\s',v) and allowed(v) and re.search(r'/dl/|\.mp4|download',v):seen.append(v)
            for v in seen:
                try:b,t=get(v,pg)
                except Exception as e:last=str(e);continue
                if b'ftyp' in b[:64]:break
            else:
                x=re.sub(r'<(script|style).*?</\1>',' ',x,flags=re.S);raise ValueError('영상 파일이 아님: '+t+f' 후보 {len(seen)} / '+' '.join(re.sub(r'<[^>]+>',' ',x).split())[:300]+' / '+' '.join(urlparse(v).path[:60] for v in seen[:5]))
        open('/tmp/v.mp4','wb').write(b);r=ok('/tmp/v.mp4')
        if not r:raise ValueError('열리지 않는 영상')
        if int(r.split('x')[0])<1100:raise ValueError(f'720p가 아님 ({r}) - 720p로 다시 만들 것, 720p 한도면 중단')
        d=differ('/tmp/v.mp4',n)
        if d>22:raise ValueError(f'장면 {n} 그림과 다른 영상 (차이 {d:.0f})')
        open(o,'wb').write(b);open(tag,'w').write(u);log.append(f'{n} 받음 {r}')
    except Exception as e:log.append(f'{n} 실패 {type(e).__name__} {str(e)[:600]}')
# 글자로 바꿔 올린 영상: b64/NN.000.txt, NN.001.txt … 다 올라오면 b64/NN.done
for f in sorted(glob.glob('b64/[0-9][0-9].done')):
    n=os.path.basename(f)[:2];L=sorted(glob.glob(f'b64/{n}.[0-9][0-9][0-9].txt'));t=''.join(''.join(open(x,encoding='ascii',errors='ignore').read().split()) for x in L);tag=f'out/{n}.src';h='b64:'+str(len(t))+':'+t[-24:]
    if os.path.exists(f'out/{n}.mp4') and os.path.exists(tag) and open(tag).read()==h:continue
    try:
        b=base64.b64decode(t,validate=True)
        if len(b)>MAX or b'ftyp' not in b[:64]:raise ValueError('영상 파일이 아님')
        open('/tmp/v.mp4','wb').write(b);r=ok('/tmp/v.mp4')
        if not r:raise ValueError('열리지 않는 영상 (잘린 조각이 있는지 확인)')
        if int(r.split('x')[0])<1100:raise ValueError(f'720p가 아님 ({r})')
        d=differ('/tmp/v.mp4',n)
        if d>22:raise ValueError(f'장면 {n} 그림과 다른 영상 (차이 {d:.0f})')
        open(f'out/{n}.mp4','wb').write(b);open(tag,'w').write(h);log.append(f'{n} 받음 {r}')
    except Exception as e:log.append(f'{n} 실패 {type(e).__name__} {str(e)[:300]}')
open('out/log.txt','w').write('\n'.join(log)+'\n');print('\n'.join(log))
