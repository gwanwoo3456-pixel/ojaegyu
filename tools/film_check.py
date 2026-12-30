#!/usr/bin/env python3
"""python tools/film_check.py 60      compares out/60_1.png, 60_2.png, 60_3.png with the start picture
python tools/film_check.py          checks everything that exists and lists what is missing"""
import os,re,sys,numpy as np,cv2
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'jobs','film');O=os.path.join(R,'out');bad=0;miss=[]
C={}
for l in open(os.path.join(R,'part_c.txt'),encoding='utf-8'):
    m=re.match(r'(\d+)\s{2,}(.+)',l)
    if m and 'start' not in m[2][:8]:C[int(m[1])]=not m[2].startswith('no blink.') and 'closed already' not in m[2]
A=re.findall(r'(\d+)\.png',open(os.path.join(R,'part_a.txt'),encoding='utf-8').read());B=re.findall(r'^((?:slime|wolf)_\d\.png)',open(os.path.join(R,'part_b.txt'),encoding='utf-8').read(),re.M)
def rd(p):return cv2.imread(p)
# pieces out/<name>.png.0, .1, .2 ... are joined to one file; a cut off file is reported and counts as missing
for f in sorted(x for x in os.listdir(O) if x.endswith('.png.0')):
    b=f[:-2];d=b'';i=0
    while os.path.exists(os.path.join(O,f'{b}.{i}')):d+=open(os.path.join(O,f'{b}.{i}'),'rb').read();i+=1
    if d[-12:]==b'\0\0\0\0IEND\xaeB`\x82':open(os.path.join(O,b),'wb').write(d);[os.remove(os.path.join(O,f'{b}.{j}')) for j in range(i)];print('joined',b)
    else:print('BAD  '+b+': pieces are not complete');bad+=1
broken=[f for f in os.listdir(O) if f.endswith('.png') and open(os.path.join(O,f),'rb').read()[-12:]!=b'\0\0\0\0IEND\xaeB`\x82']
for f in broken:print('BAD  '+f+': THE FILE IS CUT OFF, upload it again');bad+=1
def start(n):
    p=os.path.join(O,f'{n}.png');return rd(p) if os.path.exists(p) else rd(os.path.join(R,'base',f'{n}.jpg'))
def comp(n,i,p):
    global bad
    a,b=start(n),rd(p);t=os.path.basename(p)
    if b.shape!=(1024,1536,3):print(f'BAD  {t}: size {b.shape[1]}x{b.shape[0]}, must be 1536x1024');bad+=1;return
    g=lambda x:cv2.GaussianBlur(cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(768,512),interpolation=cv2.INTER_AREA),(0,0),2).astype(np.float32);x,y=g(a),g(b)
    W=np.eye(2,3,dtype=np.float32)
    try:_,W=cv2.findTransformECC(x,y,W,cv2.MOTION_AFFINE,(3,60,1e-4),None,5)
    except cv2.error:pass
    sh=float(np.hypot(W[0,2]+(W[0,0]-1)*384,W[1,2]+(W[1,1]-1)*256)*2);sc=float(abs(W[0,0]-1)*100);y2=cv2.warpAffine(y,W,(768,512),flags=cv2.INTER_LINEAR+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    d=np.abs(x-y2);ch=float((d>16).mean()*100);col=float(np.abs(np.median(a.reshape(-1,3).astype(int)-b.reshape(-1,3),axis=0)).max());e=[]
    if sh>14 or sc>1.6:e.append(f'camera moved ({sh:.0f} px, zoom {sc:.1f} %)')
    if col>12:e.append(f'colors changed ({col:.0f})')
    if i==1 and ch>9:e.append(f'too much changed for a blink ({ch:.0f} %)')
    if i>1 and ch<.5:e.append(f'almost nothing moves ({ch:.1f} %)')
    if i>1 and ch>45:e.append(f'too much changed, background is not the same ({ch:.0f} %)')
    print(('BAD  ' if e else 'ok   ')+t+': '+('; '.join(e) if e else f'{ch:.1f} % moves'));bad+=bool(e)
D=re.findall(r'^(\w+\.png)',open(os.path.join(R,'part_d.txt'),encoding='utf-8').read(),re.M)
for q in('part_e.txt','part_b2.txt','part_f.txt'):D+=re.findall(r'^(\w+\.png)',open(os.path.join(R,q),encoding='utf-8').read(),re.M)
only=int(sys.argv[1]) if len(sys.argv)>1 else None
for n,bl in C.items():
    if only is not None and n!=only:continue
    for i in(1,2,3):
        if i==1 and not bl:continue
        p=os.path.join(O,f'{n}_{i}.png')
        if os.path.exists(p):comp(n,i,p)
if only is None:
    miss=[x+'.png' for x in A if not os.path.exists(os.path.join(O,x+'.png'))]+[x for x in D+B if x in broken or not os.path.exists(os.path.join(O,x))]+[x+'.png' for x in miss];print(f'{len(miss)} pictures missing, next:',', '.join(miss[:8]) or 'none, the job is done')
sys.exit(1 if bad else 0)
