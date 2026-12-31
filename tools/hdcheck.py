#!/usr/bin/env python3
"""Check the finished images of an HD job (hd1, hd2 ...). The game is not touched.
usage:  python tools/hdcheck.py hd1 [person id]
Needs:  pip install numpy pillow opencv-python-headless
Writes only  jobs/<job>/preview/  : one overview per person and the four walking loops as moving pictures (GIF)
PROBLEMS must be drawn again. LOOK AT is for a person to judge by eye."""
import sys,os,io,json,glob
import numpy as np,cv2
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));job=sys.argv[1];only=sys.argv[2] if len(sys.argv)>2 else None
J=os.path.join(R,'jobs',job);JB=json.load(open(os.path.join(J,'job.json'),encoding='utf-8'));assert JB.get('kind')=='hd','not an HD job'
O=os.path.join(J,'out');V=os.path.join(J,'preview');BAD=[];SEE=[];todo=[];good=0
bad=lambda f,m:BAD.append(f'{f}: {m}');see=lambda f,m:SEE.append(f'{f}: {m}')
known=set(JB['map'])
for f in os.listdir(O):
    b=f.rsplit('.',1)[0] if f.rsplit('.',1)[-1].isdigit() else f
    if f!='.gitkeep' and b not in known:bad(f,'this name is not in the list')
def read(f):
    p=os.path.join(O,f);d=b'';k=0
    if os.path.exists(p+'.0'):
        while os.path.exists(f'{p}.{k}'):
            c=open(f'{p}.{k}','rb').read();d+=c;k+=1
            if len(c)>600000:see(f,f'piece {k-1} is larger than 600000 bytes')
    elif os.path.exists(p):d=open(p,'rb').read()
    else:return None
    if d[:8]!=b'\x89PNG\r\n\x1a\n' or not d.endswith(b'IEND\xaeB`\x82'):bad(f,'no complete PNG, a piece is missing or cut off, upload it again');return 0
    try:im=Image.open(io.BytesIO(d));im.load()
    except Exception as e:bad(f,f'the PNG is broken ({e})');return 0
    if im.size!=(1536,1024):bad(f,f'size is {im.size[0]}x{im.size[1]}, must be 1536x1024');return 0
    return np.array(im.convert('RGB'))
def mask(a):
    g=a.astype(int);return ~((np.minimum(g[...,0],g[...,2])-g[...,1])>110)
def norm(a,m,b):
    y0,y1,x0,x1=b;c=a[y0:y1,x0:x1].copy();c[~m[y0:y1,x0:x1]]=128;return cv2.resize(c,(96,128),interpolation=cv2.INTER_AREA).astype(np.float32)
def same(p,q):return float(np.abs(p-q).mean())
def cells(f,a,W,H):
    m=mask(a);L=[]
    for k in range(1536//W*(1024//H)):
        x,y=k%(1536//W)*W,k//(1536//W)*H;c=m[y:y+H,x:x+W].astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(c,connectivity=8);c=np.isin(lb,[i for i in range(1,n) if st[i][4]>=60])
        if c.sum()<2500:bad(f,f'drawing {k+1} is missing');L.append(None);continue
        ys=np.flatnonzero(c.any(1));xs=np.flatnonzero(c.any(0));b=(ys[0],ys[-1]+1,xs[0],xs[-1]+1)
        if ys[0]<2 or ys[-1]>H-3 or xs[0]<2 or xs[-1]>W-3:bad(f,f'drawing {k+1} touches the edge of its cell or is cut off')
        s=a[y:y+H,x:x+W];L.append(dict(b=b,a=s,m=c,n=norm(s,c,b),h=int(b[1]-b[0])))
    return L
def colors(f,a):
    g=a.astype(int)
    if not all(c[0]>200 and c[1]<70 and c[2]>200 for c in g[[2,2,-3,-3],[2,-3,2,-3]]):bad(f,'the background is not flat magenta #FF00FF')
    w=(g.min(2)>205)&(g.max(2)-g.min(2)<45)
    if w.sum()>3000:
        y=float(np.median((g[...,0]-g[...,2])[w]))
        if y>27:bad(f,f'white parts are yellow ({y:.0f}, should be under 12)')
        elif y>15:see(f,f'white parts are a little creamy ({y:.0f}, should be under 12)')
def double(f,L,G,what):
    for g in G:
        for i in g:
            for j in g:
                if i<j and L[i] and L[j] and abs(L[i]['h']-L[j]['h'])<4 and same(L[i]['n'],L[j]['n'])<2.2:bad(f,f'{what} {i+1} and {j+1} are the same picture, every drawing must be a new pose')
def foot(f,L,ix,lim=6):
    y=[L[i]['b'][1] for i in ix if L[i]]
    if y and max(y)-min(y)>lim:see(f,f'feet are not on one line in {ix[0]+1}-{ix[-1]+1} (difference {max(y)-min(y)} px)')
def gif(p,q):
    fr=[]
    for c in q:
        if not c:return
        y0,y1,x0,x1=c['b'];o=np.full((256,384,3),(96,140,96),np.uint8);mx=int(np.flatnonzero(c['m'][y0:y0+(y1-y0)//2].any(0)).mean());dx=192-mx
        yy,xx=np.nonzero(c['m']);z=(xx+dx>=0)&(xx+dx<384);o[yy[z],xx[z]+dx]=c['a'][yy[z],xx[z]];fr.append(Image.fromarray(o))
    fr[0].save(p,save_all=True,append_images=fr[1:],duration=97,loop=0)
os.makedirs(V,exist_ok=True)
for i in JB['ids']:
    if only and i!=only:continue
    G={};A={}
    for k in('face','walk1','walk2','life','act'):
        f=f'{i}_{k}.png';a=read(f)
        if a is None:todo.append(f);continue
        if isinstance(a,int):continue
        n0=len(BAD);A[k]=a;colors(f,a);L=G[k]=cells(f,a,*((512,512) if k=='face' else (384,256)))
        if k=='face':
            for n,c in enumerate(L):
                if c and c['h']<430:bad(f,f'face {n+1} is only {c["h"]} px high, must be 430 to 475')
                elif c and c['h']>490:see(f,f'face {n+1} is {c["h"]} px high, should be 430 to 475')
            double(f,L,[range(6)],'faces')
        elif k in('walk1','walk2'):
            double(f,L,[range(8),range(8,16)],'steps')
            for r in(range(8),range(8,16)):
                foot(f,L,r,10);h=[L[n]['h'] for n in r if L[n]]
                if h and np.median(h)<205:bad(f,f'the person is too small in {r[0]+1}-{r[-1]+1} ({int(np.median(h))} px, should be 215 to 235)')
                if h and max(h)-min(h)>26:see(f,f'the height jumps between the steps {r[0]+1}-{r[-1]+1} ({min(h)} to {max(h)} px)')
        else:double(f,L,[range(7)],'drawings');foot(f,L,range(8 if k=='act' else 16),12)
        good+=len(BAD)==n0
    if 'walk1' in G and 'walk2' in G:
        for r,t in((0,'front'),(8,'back')):
            q=[same(G['walk1'][n]['n'],G['walk2'][n]['n'][:,::-1]) for n in range(r,r+8) if G['walk1'][n] and G['walk2'][n]]
            if q and np.median(q)<2.2:bad(f'{i}_walk2.png',f'the {t} left row is only a mirror of the {t} right row, draw it')
    for k,d in(('walk1',('front_right','back_right')),('walk2',('front_left','back_left'))):
        if k in G:gif(os.path.join(V,f'{i}_{d[0]}.gif'),G[k][:8]);gif(os.path.join(V,f'{i}_{d[1]}.gif'),G[k][8:])
    if A:Image.fromarray(np.vstack([cv2.resize(A[k],(1152,768),interpolation=cv2.INTER_AREA) for k in A])).save(os.path.join(V,f'{i}.png'))
n=len(JB['ids'])*5 if not only else 5
print(f'{job}: {n-len(todo)} of {n} images are here, {good} without problems');print('still missing:',', '.join(todo) or 'none')
if SEE:print('LOOK AT:\n  '+'\n  '.join(SEE))
if BAD:print('PROBLEMS, draw these again:\n  '+'\n  '.join(BAD));sys.exit(1)
