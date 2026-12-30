# env1/links/NAME.txt 의 주소(또는 env1/b64)에서 집 그림을 받아 검사하고 env1/out/NAME.png 로 둔다. 결과는 env1/out/log.txt, 모아 보기는 env1/preview.jpg
import base64,glob,html,io,os,re,http.cookiejar,urllib.request
from urllib.parse import urlparse,urljoin
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
SETS={'env1':('n01','n03','n06','n12'),'env2':('n04','n07','n10','n15')}
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36'}
MAX=25*1024*1024;HOSTS=('litter.catbox.moe','tmpfiles.org','uguu.se');Image.MAX_IMAGE_PIXELS=40_000_000
def allowed(u):
    p=urlparse(u);h=(p.hostname or '').lower();return p.scheme=='https' and any(h==a or h.endswith('.'+a) for a in HOSTS)
class Red(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,q,fp,code,msg,hd,new):
        if not allowed(new):raise ValueError('허용 안 된 곳으로 넘어감')
        return super().redirect_request(q,fp,code,msg,hd,new)
OP=urllib.request.build_opener(Red,urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(u,ref=''):
    if not allowed(u):raise ValueError('허용 안 된 주소: '+(urlparse(u).hostname or ''))
    with OP.open(urllib.request.Request(u,headers=dict(UA,**({'Referer':ref} if ref else {}))),timeout=90) as r:
        b=r.read(MAX+1)
        if len(b)>MAX:raise ValueError('너무 큼')
        return b
isimg=lambda b:b[:8]==b'\x89PNG\r\n\x1a\n' or b[:3]==b'\xff\xd8\xff' or b[8:12]==b'WEBP'
def fetch(u):
    u=re.sub(r'^https?://tmpfiles\.org/(?!dl/)','https://tmpfiles.org/dl/',u);b=get(u)
    if isimg(b):return b
    pg=u.replace('tmpfiles.org/dl/','tmpfiles.org/')
    for base in dict.fromkeys([u,pg]):
        x=html.unescape(get(base).decode('utf-8','ignore')).replace('\\/','/')
        for v in re.findall(r'''(?:href|src)=["']([^"'\s]+)''',x):
            v=urljoin(base,v)
            if allowed(v) and '/dl/' in v:
                b=get(v,pg)
                if isimg(b):return b
    raise ValueError('그림 파일이 아님 (주소가 끝났을 수 있음)')
def bgmask(a):
    f=a.astype(np.float32);return (np.minimum(f[...,0],f[...,2])-f[...,1]>120)&(np.abs(f[...,0]-f[...,2])<70)
# 그 나라의 원래 집도 벽이 크림색일 수 있어 기준을 나라마다 둔다
YEL={'n01':46,'n03':42,'n04':40,'n07':90,'n10':55,'n15':50}
def check(im,nat=''):
    a=np.asarray(im);h,w=a.shape[:2];E=[]
    if min(w,h)<1000:E.append(f'너무 작음 {w}x{h}, 1024x1024 이상')
    m=bgmask(a);c=np.concatenate([m[:8].ravel(),m[-8:].ravel(),m[:,:8].ravel(),m[:,-8:].ravel()])
    if c.mean()<.985:E.append(f'가장자리가 자홍 바탕이 아님 ({c.mean()*100:.0f}%) - 집이 잘렸거나 바탕이 다름')
    g=ndi.binary_opening(~m,iterations=2);l,n=ndi.label(g)
    if n:
        s=ndi.sum(g,l,range(1,n+1));k=int(np.argmax(s))+1
        if s.max()<.9*s.sum():E.append('집이 하나가 아니거나 조각이 떨어져 있음')
        y,x=np.where(l==k);bw=(x.max()-x.min())/w;bh=(y.max()-y.min())/h
        if max(bw,bh)<.55:E.append('집이 너무 작게 그려짐')
        q=a[(l==k)].astype(np.float32);br=q[(q.min(1)>205)]
        if len(br)>2000 and (br[:,0]-br[:,2]).mean()>YEL.get(nat,30):E.append(f'흰색이 누런색 ({(br[:,0]-br[:,2]).mean():.0f}, 기준 {YEL.get(nat,30)})')
    else:E.append('집이 없음')
    return E
def run(E):
    log=[]
    for n in [f'{a}_{b}' for a in SETS[E] for b in('home2','home3')]:
        o=f'{E}/out/{n}.png';tag=f'{E}/out/{n}.src';lk=f'{E}/links/{n}.txt';dn=f'{E}/b64/{n}.done';src=b=None
        try:
            if os.path.exists(dn):
                t=''.join(''.join(open(x,encoding='ascii',errors='ignore').read().split()) for x in sorted(glob.glob(f'{E}/b64/{n}.[0-9][0-9][0-9].txt')));src=f'b64:{len(t)}:{t[-24:]}'
            elif os.path.exists(lk):
                u=re.search(r'https://\S+',open(lk,encoding='utf-8',errors='ignore').read())
                if not u:raise ValueError('주소 없음')
                src=u[0].rstrip('.,)>"\'`')
            else:continue
            if os.path.exists(o) and os.path.exists(tag) and open(tag).read()==src:log.append(f'{n} 있음');continue
            b=base64.b64decode(t,validate=True) if src.startswith('b64:') else fetch(src)
            if len(b)>MAX or not isimg(b):raise ValueError('그림 파일이 아님')
            im=Image.open(io.BytesIO(b));im.load()
            if im.mode in('RGBA','LA','P'):
                im=im.convert('RGBA');z=Image.new('RGBA',im.size,(255,0,255,255));z.alpha_composite(im);im=z
            im=im.convert('RGB');errs=check(im,n[:3])
            if errs:im.resize((704,704)).save(f'{E}/out/{n}.bad.jpg',quality=88)
            if errs:raise ValueError(' / '.join(errs))
            im.save(o);os.path.exists(o[:-4]+'.bad.jpg') and os.remove(o[:-4]+'.bad.jpg');open(tag,'w').write(src);log.append(f'{n} 받음 {im.width}x{im.height}')
        except Exception as e:log.append(f'{n} 실패 {str(e)[:400]}')
    open(f'{E}/out/log.txt','w').write('\n'.join(log)+'\n');print('\n'.join(log))
    P=Image.new('RGB',(1290,4*330),(120,150,110))
    for j,k in enumerate(SETS[E]):
        s=Image.open(f'{E}/ref/{k}_style.png').convert('RGB');L=[s.crop((10,0,435,440)),s.crop((435,0,860,440))]+[Image.open(f'{E}/out/{k}_{h}.png').convert('RGB') if os.path.exists(f'{E}/out/{k}_{h}.png') else None for h in('home2','home3')]
        for i,q in enumerate(L):
            if q is None:continue
            m=~bgmask(np.asarray(q));y,x=np.where(ndi.binary_opening(m,iterations=1));q=q.crop((x.min(),y.min(),x.max()+1,y.max()+1));m=Image.fromarray((ndi.binary_erosion(m)[y.min():y.max()+1,x.min():x.max()+1]*255).astype('uint8'));z=min(300/q.width,310/q.height);sz=(int(q.width*z),int(q.height*z));P.paste(q.resize(sz),(i*322+10,j*330+320-sz[1]),m.resize(sz))
    P.save(f'{E}/preview.jpg',quality=88)
if __name__=='__main__':
    for E in SETS:run(E)
