#!/usr/bin/env python3
"""Check the finished images of a gear job (gear1 ... gear4). The game is not touched.
usage:  python tools/gearcheck.py gear1
Needs:  pip install numpy pillow opencv-python-headless
PROBLEMS must be drawn again. LOOK AT is for a person to judge by eye."""
import sys,os,io,json
import numpy as np,cv2
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=os.path.join(R,'jobs',sys.argv[1]);JB=json.load(open(os.path.join(J,'job.json'),encoding='utf-8'));assert JB.get('kind')=='gear','not a gear job'
O=os.path.join(J,'out');BAD=[];SEE=[];todo=[];good=0;bad=lambda f,m:BAD.append(f'{f}: {m}');see=lambda f,m:SEE.append(f'{f}: {m}')
for f in os.listdir(O):
    b=f.rsplit('.',1)[0] if f.rsplit('.',1)[-1].isdigit() else f
    if f!='.gitkeep' and b not in JB['map']:bad(f,'this name is not in the list')
def read(f):
    p=os.path.join(O,f);d=b'';k=0
    while os.path.exists(f'{p}.{k}'):d+=open(f'{p}.{k}','rb').read();k+=1
    if not k:
        if not os.path.exists(p):return None
        d=open(p,'rb').read()
    if d[:8]!=b'\x89PNG\r\n\x1a\n' or not d.endswith(b'IEND\xaeB`\x82'):bad(f,'no complete PNG, upload it again');return 0
    try:im=Image.open(io.BytesIO(d));im.load()
    except Exception as e:bad(f,f'the PNG is broken ({e})');return 0
    if im.size!=(1536,1024):bad(f,f'size is {im.size[0]}x{im.size[1]}, must be 1536x1024');return 0
    return np.array(im.convert('RGB'))
for f in JB['map']:
    a=read(f)
    if a is None:todo.append(f);continue
    if isinstance(a,int):continue
    n0=len(BAD);W,H,N=JB['cells'][f];g=a.astype(int);m=~((np.minimum(g[...,0],g[...,2])-g[...,1])>110);L=[]
    if not all(c[0]>200 and c[1]<70 and c[2]>200 for c in g[[2,2,-3,-3],[2,-3,2,-3]]):bad(f,'the background is not flat magenta #FF00FF')
    w=(g.min(2)>205)&(g.max(2)-g.min(2)<45)
    if w.sum()>3000:
        y=float(np.median((g[...,0]-g[...,2])[w]))
        if y>27:bad(f,f'white parts are yellow ({y:.0f}, should be under 12)')
        elif y>15:see(f,f'white parts are a little creamy ({y:.0f})')
    for k in range(N):
        x,y=k%(1536//W)*W,k//(1536//W)*H;c=m[y:y+H,x:x+W].astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(c,connectivity=8);c=np.isin(lb,[i for i in range(1,n) if st[i][4]>=30])
        if c.sum()<250:
            (see if '_dir' in f and '-h-' in f and k>7 else bad)(f,f'drawing {k+1} is missing');L.append(None);continue
        ys=np.flatnonzero(c.any(1));xs=np.flatnonzero(c.any(0))
        if ys[0]<2 or ys[-1]>H-3 or xs[0]<2 or xs[-1]>W-3:bad(f,f'drawing {k+1} touches the edge of its cell or is cut off')
        s=a[y:y+H,x:x+W][ys[0]:ys[-1]+1,xs[0]:xs[-1]+1].copy();s[~c[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]]=128;L.append((s.shape[:2],cv2.resize(s,(96,96),interpolation=cv2.INTER_AREA).astype(np.float32)))
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            if L[i] and L[j] and max(abs(L[i][0][0]-L[j][0][0]),abs(L[i][0][1]-L[j][0][1]))<4:
                if np.abs(L[i][1]-L[j][1]).mean()<2.2:bad(f,f'drawings {i+1} and {j+1} are the same picture')
                elif np.abs(L[i][1]-L[j][1][:,::-1]).mean()<2.2:bad(f,f'drawing {j+1} is only a mirror of drawing {i+1}, draw it')
    good+=len(BAD)==n0
n=len(JB['map']);print(f'{sys.argv[1]}: {n-len(todo)} of {n} images are here, {good} without problems');print('still missing:',', '.join(todo) or 'none')
if SEE:print('LOOK AT:\n  '+'\n  '.join(SEE))
if BAD:print('PROBLEMS, draw these again:\n  '+'\n  '.join(BAD));sys.exit(1)
