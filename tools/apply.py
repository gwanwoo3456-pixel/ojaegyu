#!/usr/bin/env python3
"""Cut the finished drawings of a job and put them into the game.
usage:  python tools/apply.py star --game ../game [--check]
        --check only tests the drawings and writes jobs/star/preview.png, the game is not touched
Needs:  pip install numpy pillow opencv-python-headless
Writes in the game folder ONLY:  rn/<nation>_<pack>.bin   rnx.js   ver.json"""
import json,glob,os,sys,io,hashlib,argparse
import numpy as np,cv2
from PIL import Image
ap=argparse.ArgumentParser();ap.add_argument('job');ap.add_argument('--game');ap.add_argument('--check',action='store_true');A_=ap.parse_args()
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=os.path.join(R,'jobs',A_.job);JB=json.load(open(os.path.join(J,'job.json'),encoding='utf-8'));MAP=JB['map'];GV=set(JB.get('guards',[]));KEEP=set(JB.get('keep_pink',[]))
B=np.array([250,3,251],np.float32);S=.7;BAD=[];WARN=[]
# pieces out/<name>.png.0, .1, .2 ... are joined to one file; a cut off file is reported and counts as missing
for f in sorted(glob.glob(os.path.join(J,'out','*.png.0'))):
    d=b'';i=0
    while os.path.exists(f'{f[:-2]}.{i}'):d+=open(f'{f[:-2]}.{i}','rb').read();i+=1
    if d.endswith(b'IEND\xaeB`\x82'):open(f[:-2],'wb').write(d)
    else:BAD.append(os.path.basename(f)[:-2]+': the last piece is missing, upload the pieces again')
def bad(f,m):BAD.append(f'{f}: {m}')
def key(im):
    f=im.astype(np.float32);m=np.minimum(f[...,0],f[...,2])-f[...,1];core=(m>150).astype(np.uint8)
    d=cv2.distanceTransform(1-core,cv2.DIST_L2,3);near=d<3.2;a=np.ones(m.shape,np.float32);a[near]=np.clip(1-(m[near]-14)/228,0,1);a[core>0]=0;a[a<.06]=0
    o=f.copy();k=(a>0)&(a<1);o[k]=np.clip((f[k]-(1-a[k])[:,None]*B)/a[k][:,None],0,255)
    mm=np.minimum(o[...,0],o[...,2])-o[...,1];q=near&(a>0)&(mm>18);o[q,0]-=(mm[q]-18)*.8;o[q,2]-=(mm[q]-18)*.8
    return np.dstack([np.clip(o,0,255),a*255]).astype(np.uint8)
def rows(A,n):
    H=256;r=(A[...,3]>90).any(1).astype(np.int8);e=np.flatnonzero(np.diff(np.r_[0,r,0]));L=[(a,b) for a,b in zip(e[::2],e[1::2]) if b-a>40]
    if len(L)==n:return L
    c=(A[...,3]>90).sum(1);cu=[0]+[min(range(i*H-34,i*H+35),key=lambda y:(c[y],abs(y-i*H))) for i in range(1,n)]+[n*H];return [(cu[i],cu[i+1]) for i in range(n)]
def cells(A,y0,y1,cols):
    I0=A[y0:y1];mk_=(I0[...,3]>90).astype(np.uint8);W=1536/cols;n,lb,st,ct=cv2.connectedComponentsWithStats(mk_,connectivity=8);big={};sm=[];out=[]
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<5:continue
        if w>W*1.25 and a>4000:
            for c in range(int(x//W),int((x+w-1)//W)+1):big.setdefault(c,[]).append((i,c))
        elif a>2500:big.setdefault(int(ct[i][0]//W),[]).append((i,None))
        else:sm.append(i)
    M={c:np.zeros(mk_.shape,bool) for c in big}
    for c,l in big.items():
        for i,cc in l:
            q=lb==i
            if cc is not None:z=np.zeros_like(q);z[:,int(cc*W):int((cc+1)*W)]=1;q=q&z
            M[c]|=q
    if not M:return [None]*cols
    bb={c:(np.flatnonzero(M[c].any(0))[[0,-1]],np.flatnonzero(M[c].any(1))[[0,-1]]) for c in M}
    for i in sm:
        x,y=ct[i];b=min(M,key=lambda c:max(bb[c][0][0]-x,x-bb[c][0][1],0)+max(bb[c][1][0]-y,y-bb[c][1][1],0)*.5+(0 if int(x//W)==c else 12));M[b]|=lb==i
    for c in range(cols):
        if c not in M:out.append(None);continue
        q=cv2.dilate(M[c].astype(np.uint8),np.ones((5,5),np.uint8));I=I0.copy();I[q==0]=0;ys=np.flatnonzero((I[...,3]>12).any(1));xs=np.flatnonzero((I[...,3]>12).any(0))
        out.append(dict(im=I[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1],x=xs[0]-c*W,y=ys[0]+y0,yb=ys[-1]+1+y0,c=W/2,ar=float((I[...,3]>90).sum())))
    return out
def unpink(I):
    f=I.astype(np.float32);m=np.minimum(f[...,0],f[...,2])-f[...,1];core=((m>118)&(I[...,3]>60)).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(core,connectivity=8);k=np.zeros_like(core)
    for i in range(1,n):
        if st[i][4]>=5:k|=(lb==i).astype(np.uint8)
    if not k.any():return I
    z=cv2.dilate(k,np.ones((5,5),np.uint8))>0;z&=m>16;a=np.clip(1-(m-10)/225,0,1);a=np.where(a<.3,0,a);o=f.copy();q=z&(a>0);o[...,:3][q]=np.clip((f[...,:3][q]-(1-a[q])[:,None]*B)/a[q][:,None],0,255);mm=np.minimum(o[...,0],o[...,2])-o[...,1];q2=z&(mm>10);o[...,0][q2]-=mm[q2]-10;o[...,2][q2]-=mm[q2]-10;o[...,3]=np.where(z,f[...,3]*a,f[...,3]);return np.clip(o,0,255).astype(np.uint8)
def mk(I,p):
    a=(I[...,3]>90).astype(np.uint8)
    if p in GV:a=cv2.morphologyEx(cv2.copyMakeBorder(a,20,20,20,20,cv2.BORDER_CONSTANT),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))[20:-20,20:-20]
    return a>0
def mid(a):w=a.sum(0);return (np.arange(len(w))*w).sum()/max(1,w.sum())
def head(c,h0,p):a=mk(c['im'],p);return c['x']-c['c']+mid(a[max(0,len(a)-int(h0)):][:int(h0*.42)])
def feet(c,p):return c['x']-c['c']+mid(mk(c['im'],p)[-26:])
def rz(I,z):
    h,w=I.shape[:2];f=I.astype(np.float32);f[...,:3]*=f[...,3:]/255;o=cv2.resize(f,(max(1,round(w*z)),max(1,round(h*z))),interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC);a=np.clip(o[...,3:],0,255);o[...,:3]=np.where(a>0,o[...,:3]*255/np.maximum(a,1),0);o[...,3:]=a;return np.clip(o,0,255).astype(np.uint8)
def wb(im,q):b=io.BytesIO();Image.fromarray(im).save(b,'WEBP',quality=q,method=5,alpha_quality=88);return b.getvalue()
def sheet(fr):
    o=sorted(range(len(fr)),key=lambda i:-fr[i][0].shape[0]);Wd=720;x=y=H=0;pos={}
    for i in o:
        h,w=fr[i][0].shape[:2]
        if x+w>Wd:x=0;y+=H+2;H=0
        pos[i]=(x,y);x+=w+2;H=max(H,h)
    T=np.zeros((y+H,Wd,4),np.uint8);F=[]
    for i,(I,ax,ay) in enumerate(fr):X,Y=pos[i];h,w=I.shape[:2];T[Y:Y+h,X:X+w]=I;F+=[X,Y,w,h,round(float(ax),1),round(float(ay),1)]
    return T,F
def pack(p,q):
    b=q['b'];a=q.get('a');h0=b[0]['im'].shape[0]
    if p in GV:m=mk(b[0]['im'],p).any(1);h0=int(len(m)-np.flatnonzero(m)[0])
    st=feet(b[0],p);hd=head(b[0],h0,p);fr=[];bl=np.median([c['yb'] for c in b])
    for i,c in enumerate(b):
        ax=(head(c,h0,p)-(hd-st)) if i<5 or i==7 else st;up=max(0,bl-c['yb']) if i in(5,6) and bl-c['yb']>7 else 0;fr.append((rz(c['im'],S),(ax-(c['x']-c['c']))*S,c['im'].shape[0]*S+up*S))
    if a:
        ar=lambda c:mk(c['im'],p).sum();r=float((np.median([ar(b[i]) for i in range(5)])/np.median([ar(a[i]) for i in(2,3,4,5)]))**.5)*1.06;bl=np.median([c['yb'] for c in a]);sa=feet(a[3],p)
        if not .6<r<1.5:bad(p,f'action figures have a very different size ({r:.2f})')
        for i,c in enumerate(a):z=S*r;up=max(0,bl-c['yb']) if bl-c['yb']>9 else 0;fr.append((rz(c['im'],z),((sa if i<4 else 0)-(c['x']-c['c']))*z,(c['im'].shape[0]+up)*z))
    T,F=sheet(fr);f=q['f'];x0=min(c['x'] for c in f);x1=max(c['x']+c['im'].shape[1] for c in f);y0=min(c['y'] for c in f);y1=max(c['yb'] for c in f);fw,fh=int(np.ceil(x1-x0)),int(y1-y0);G=np.zeros((fh*2,fw*3,4),np.uint8)
    for i,c in enumerate(f):h,w=c['im'].shape[:2];X=min(int(c['x']-x0)+i%3*fw,(i%3+1)*fw-w);Y=int(c['y']-y0)+i//3*fh;G[Y:Y+h,X:X+w]=c['im']
    return wb(T,80),wb(G,80),fw,fh,round(h0*S),F
P={};todo=[]
for f,ids in MAP.items():
    fn=os.path.join(J,'out',f)
    if not os.path.exists(fn):todo.append(f);continue
    if not open(fn,'rb').read().endswith(b'IEND\xaeB`\x82'):bad(f,f'the file was cut off while uploading ({os.path.getsize(fn)} bytes), upload it again in pieces');todo.append(f);continue
    im=np.array(Image.open(fn).convert('RGB'))
    if im.shape!=(1024,1536,3):bad(f,f'size is {im.shape[1]}x{im.shape[0]}, must be 1536x1024');continue
    c=im[[2,2,-3,-3],[2,-3,2,-3]].astype(int)
    if not all(x[0]>200 and x[1]<70 and x[2]>200 for x in c):bad(f,'background is not flat magenta #FF00FF')
    g=im.astype(int);w=(g.min(2)>205)&(g.max(2)-g.min(2)<45)
    if w.sum()>3000:
        yl=float(np.median((g[...,0]-g[...,2])[w]))
        if yl>27:bad(f,f'white parts are yellow ({yl:.0f}, should be under 12), draw it again with neutral white')
        elif yl>15:WARN.append(f'{f}: white parts are a little creamy ({yl:.0f}, should be under 12)')
    act='act' in f;A=key(im);n=len(ids)*(1 if act else 2);L=rows(A,n) if n==4 else rows(A[:n*256+8],n)
    for i,p in enumerate(ids):
        q=P.setdefault(p,{});q.setdefault('files',[]).append(f);got={'a':cells(A,*L[i],6)} if act else {'f':cells(A,*L[i*2],6),'b':cells(A,*L[i*2+1],8)}
        for w_,v in got.items():
            if any(x is None for x in v):bad(f,f'person {i+1}: {sum(x is None for x in v)} of {len(v)} drawings missing in the {dict(a="action",f="face",b="body")[w_]} row');continue
            if p not in KEEP:
                for x in v:x['im']=unpink(x['im'])
            q[w_]=v
done=[p for p in P if 'b' in P[p] and 'f' in P[p]];out={};prev=[]
for p in done:
    r=pack(p,P[p]);out[p]=r;T=np.array(Image.open(io.BytesIO(r[0])).convert('RGBA'));F=r[5];c=np.full((200,14*150,3),(96,150,96),np.uint8)
    for i in range(len(F)//6):
        X,Y,w,h,ax,ay=F[i*6:i*6+6];x=int(i*150+75-ax);y=int(192-ay);y2=max(0,y);x2=max(0,x);x3=min(2100,x+w);y3=min(200,y+h)
        if x3>x2 and y3>y2:s=T[Y+y2-y:Y+y3-y,X+x2-x:X+x3-x];al=s[...,3:]/255;c[y2:y3,x2:x3]=c[y2:y3,x2:x3]*(1-al)+s[...,:3]*al
    prev.append(c)
if prev:Image.fromarray(np.vstack(prev)).save(os.path.join(J,'preview.png'))
print(f'people ready: {len(done)} of {len({p for v in MAP.values() for p in v})}');print('images still missing:',', '.join(todo) or 'none')
if WARN:print('WARNINGS, better draw again:\n  '+'\n  '.join(WARN))
if BAD:print('PROBLEMS, fix these images first:\n  '+'\n  '.join(BAD));sys.exit(1)
if A_.check or not done:sys.exit(0)
G=A_.game
if not G or not os.path.exists(os.path.join(G,'ver.json')) or not os.path.exists(os.path.join(G,'rnx.js')):sys.exit('--game must point to a checkout of the branch "main" (the folder with play.html, ver.json and rnx.js)')
N,K=str(JB['nation']),JB['pack'];d=bytearray();X=json.loads(open(os.path.join(G,'rnx.js'),encoding='utf-8').read()[len('window.RNX='):].rstrip().rstrip(';'));I=X.setdefault(N,{})
for p,(b,f,fw,fh,h0,F) in out.items():o=len(d);d+=b;o2=len(d);d+=f;I[p]=[K,o,len(b),o2,len(f),fw,fh,h0,F]
bn=f'rn/{N}_{K}.bin';open(os.path.join(G,bn),'wb').write(d);open(os.path.join(G,'rnx.js'),'w',encoding='utf-8').write('window.RNX='+json.dumps(X,separators=(',',':'))+';\n')
v=json.load(open(os.path.join(G,'ver.json'),encoding='utf-8'))
for f in(bn,'rnx.js'):x=open(os.path.join(G,f),'rb').read();v['files'][f]=[hashlib.sha1(x).hexdigest()[:10],len(x)]
v['v']+=1;json.dump(v,open(os.path.join(G,'ver.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print(f'OK. {len(out)} people are in the game, version {v["v"]}, {len(d)/1e6:.1f} MB. Commit {bn}, rnx.js and ver.json on "main".')
