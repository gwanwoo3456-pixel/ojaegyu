import hashlib,json,os,re,struct,subprocess,sys,time
from pathlib import Path
from asset_queue import preflight,canon
from media_gate import validate
from materialize import blob
BATCH='hd-face10-private-1016'
BASE='3f8db6032ce421e9e017333de0289f23ca6ce0c8'
MH='ace26e4b96aa1088f42e6c02f3e8c0569837eb63678ba16cb492f94722822f99'
TOTAL=11210014; LIMIT=TOTAL+65536; CHUNK=600000
NAMES={'c33_9_face.webp','c33_14_face.webp','c33_15_face.webp','c33_16_face.webp','c34_2_face.webp','c34_13_face.webp','c34_14_face.webp','c34_16_face.webp','e34_face.webp','g34_face.webp'}
REQ='ops/r2/relay/face10-request.json'; FINAL='ops/r2/relay/face10-final.json'
def H(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg='relay rejected'):
 if not ok:raise ValueError(msg)
def hexn(v,n):return isinstance(v,str) and re.fullmatch('[0-9a-f]{'+str(n)+'}',v) is not None and v!='0'*n
def pairs(a):
 d={}
 for k,v in a:need(k not in d);d[k]=v
 return d
def j(b):return json.loads(b,object_pairs_hook=pairs)
def run(args,data=None,timeout=90):
 p=subprocess.run(args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
 need(p.returncode==0,'command failed safely')
 return p.stdout
def req(raw):
 o=j(raw);need(set(o)=={'enabled','batch','base','nonce','team_manifest_sha256'} and o['enabled'] is True and o['batch']==BATCH and o['base']==BASE and hexn(BASE,40) and hexn(o['nonce'],32) and o['team_manifest_sha256']=={'npc':MH})
 return o
def hdr(raw,runid,attempt,cert):
 r=req(raw);need(re.fullmatch('[1-9][0-9]{0,20}',runid) and re.fullmatch('[1-9][0-9]{0,8}',attempt))
 return dict(request_sha256=H(raw),batch=BATCH,base=BASE,nonce=r['nonce'],run_id=runid,run_attempt=attempt,cert_sha256=H(cert),manifest_sha256=MH)
def entries(m):
 need(H(m)==MH);o=j(m);need(set(o)=={'batch','team','entries'} and o['batch']==BATCH and o['team']=='npc' and len(o['entries'])==10)
 seen=set();n=0
 for e in o['entries']:
  need(set(e)=={'local','logical','sha256','bytes'} and e['local'].startswith('npc/hd1/') and e['logical']==e['local'][4:] and e['local'][8:] in NAMES and e['local'] not in seen and hexn(e['sha256'],64) and type(e['bytes']) is int and 0<e['bytes']<=32*1024*1024)
  seen.add(e['local']);n+=e['bytes']
 need(n==TOTAL and seen=={'npc/hd1/'+k for k in NAMES})
 return o['entries']
def webp(b):return len(b)>=12 and b[:4]==b'RIFF' and b[8:12]==b'WEBP' and int.from_bytes(b[4:8],'little')+8==len(b)
def pack(raw,runid,attempt,cert,asset_root):
 m=(asset_root/'npc'/('manifest-'+BATCH+'.json')).read_bytes();E=entries(m);h=canon(hdr(raw,runid,attempt,cert));parts=[]
 for e in E:
  b=(asset_root/e['local']).read_bytes();need(len(b)==e['bytes'] and H(b)==e['sha256'] and webp(b));parts.append(b)
 return b'OJRL1'+struct.pack('>II',len(h),len(m))+h+m+b''.join(parts)
def unpack(b,raw,runid,attempt,cert):
 need(13<=len(b)<=LIMIT and b[:5]==b'OJRL1')
 hn,mn=struct.unpack('>II',b[5:13]);need(0<hn<=4096 and 0<mn<=32768 and len(b)==13+hn+mn+TOTAL)
 need(j(b[13:13+hn])==hdr(raw,runid,attempt,cert));i=13+hn+mn;m=b[13+hn:i];E=entries(m);D={}
 for e in E:
  n=e['bytes'];p=b[i:i+n];i+=n;need(len(p)==n and H(p)==e['sha256'] and webp(p));D[e['local']]=p
 need(i==len(b));return m,D
def final(f,raw,runid,attempt,cert):
 o=j(f);h=hdr(raw,runid,attempt,cert);need(set(o)=={'enabled','request_sha256','nonce','run_id','run_attempt','cert_sha256','data_commit','cipher_sha256','cipher_bytes','parts'} and o['enabled'] is True)
 for k in ('request_sha256','nonce','run_id','run_attempt','cert_sha256'):need(o[k]==h[k])
 need(hexn(o['data_commit'],40) and hexn(o['cipher_sha256'],64) and type(o['cipher_bytes']) is int and TOTAL<o['cipher_bytes']<=LIMIT)
 n=o['cipher_bytes'];P=o['parts'];need(isinstance(P,list) and len(P)==(n+CHUNK-1)//CHUNK)
 for i,p in enumerate(P):
  need(set(p)=={'path','bytes','sha256'} and p['path']==f"asset-relay/{h['nonce']}/cipher.{i:03d}" and type(p['bytes']) is int and p['bytes']==min(CHUNK,n-i*CHUNK) and hexn(p['sha256'],64))
 return o
def head(repo):
 run(['git','-C',str(repo),'-c','protocol.version=2','fetch','--depth=1','--no-tags','--filter=blob:none','origin','refs/heads/main'])
 return run(['git','-C',str(repo),'rev-parse','FETCH_HEAD']).decode().strip()
def readpin(repo,commit,path):
 return blob(repo,commit,path,cap=32768)
def latest(repo,raw,expected=None):
 c=head(repo);need(readpin(repo,c,REQ)==raw,'request changed/disabled')
 start=os.environ.get('GITHUB_SHA','')
 need(hexn(start,40),'missing pinned request commit')
 if c!=start:
  # A single exact final-pin addition, no ordinary main mixed into this session.
  run(['git','-C',str(repo),'-c','protocol.version=2','fetch','--depth=2','--no-tags','--filter=blob:none','origin',c])
  need(run(['git','-C',str(repo),'rev-list','--parents','-n1',c]).decode().strip()==c+' '+start,'main diverged from exact one-step final pin')
  need(run(['git','-C',str(repo),'diff-tree','--no-commit-id','--name-status','--no-renames','-r',start,c]).decode().strip()=='A\t'+FINAL,'unexpected final main change')
 try:f=readpin(repo,c,FINAL)
 except Exception:
  if expected is not None:raise
  return None
 if expected is not None:need(f==expected,'final changed/disabled')
 return f
def wait(repo,W,runid,attempt):
 raw=(W/'request.json').read_bytes();cert=(W/'cert.pem').read_bytes();h=hdr(raw,runid,attempt,cert);deadline=time.monotonic()+900
 while time.monotonic()<deadline:
  f=latest(repo,raw)
  if f:
   o=j(f)
   if o.get('request_sha256')==h['request_sha256'] and o.get('run_id')==runid and o.get('run_attempt')==attempt:
    F=final(f,raw,runid,attempt,cert);break
  time.sleep(15)
 else:raise ValueError('relay timeout, no R2 request')
 run(['git','-C',str(repo),'-c','protocol.version=2','fetch','--depth=1','--no-tags','--filter=blob:none','origin',F['data_commit']])
 need(run(['git','-C',str(repo),'rev-parse','FETCH_HEAD']).decode().strip()==F['data_commit'])
 C=[]
 for p in F['parts']:
  b=blob(repo,F['data_commit'],p['path'],expected=p['bytes'],cap=CHUNK);need(H(b)==p['sha256']);C.append(b)
 c=b''.join(C);need(len(c)==F['cipher_bytes'] and H(c)==F['cipher_sha256'])
 # Never materialize partial decrypt output; process must exit 0.
 b=run(['openssl','cms','-decrypt','-binary','-inform','DER','-recip',str(W/'cert.pem'),'-inkey',str(W/'key.pem')],c)
 m,D=unpack(b,raw,runid,attempt,cert);latest(repo,raw,f)
 out=W/'input';need(not out.exists());(out/'assets'/'npc'/'hd1').mkdir(parents=True);(out/'manifests').mkdir()
 approved=dict(enabled=True,batch=BATCH,base=BASE,data_commit=F['data_commit'],team_manifest_sha256={'npc':MH})
 (out/'approval.json').write_bytes(canon(approved));(out/'manifests'/'npc.json').write_bytes(m)
 for k,v in D.items():(out/'assets'/k).write_bytes(v)
 E=preflight(out/'assets',[out/'manifests'/'npc.json'],approved);need(len(E)==10);validate(E)
 (W/'final.json').write_bytes(f)
 print(json.dumps(dict(verified=len(E),bytes=TOTAL,data_commit=F['data_commit'],final_sha256=H(f),activated=False)))
def local_pack(root,W,runid,attempt):
 raw=(W/'request.json').read_bytes();cert=(W/'cert.pem').read_bytes();p=pack(raw,runid,attempt,cert,root)
 # Public cert must be exact trusted CI cert; verify independently against log fingerprint before invoking.
 c=run(['openssl','cms','-encrypt','-binary','-aes-256-gcm','-outform','DER','-recip',str(W/'cert.pem'),'-keyopt','rsa_padding_mode:oaep','-keyopt','rsa_oaep_md:sha256','-keyopt','rsa_mgf1_md:sha256'],p)
 need(TOTAL<len(c)<=LIMIT)
 dest=W/'cipher';dest.mkdir();nonce=req(raw)['nonce'];P=[]
 for i in range(0,len(c),CHUNK):
  b=c[i:i+CHUNK];name=f'cipher.{i//CHUNK:03d}';(dest/name).write_bytes(b);P.append(dict(path=f'asset-relay/{nonce}/{name}',bytes=len(b),sha256=H(b)))
 h=hdr(raw,runid,attempt,cert);F={k:h[k] for k in ('request_sha256','nonce','run_id','run_attempt','cert_sha256')}
 F.update(enabled=True,data_commit='PENDING_EXACT_COMMIT',cipher_sha256=H(c),cipher_bytes=len(c),parts=P)
 (W/'final-draft.json').write_bytes(canon(F));print(json.dumps(dict(parts=len(P),cipher_bytes=len(c),cipher_sha256=H(c),request_sha256=h['request_sha256'])))
if __name__=='__main__':
 try:
  op=sys.argv[1]
  if op=='pack':local_pack(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4],sys.argv[5])
  elif op=='wait':wait(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4],sys.argv[5])
  elif op=='check':
   W=Path(sys.argv[3]);raw=(W/'request.json').read_bytes();f=(W/'final.json').read_bytes();final(f,raw,sys.argv[4],sys.argv[5],(W/'cert.pem').read_bytes());latest(Path(sys.argv[2]),raw,f)
  else:raise ValueError('bad relay mode')
 except Exception as e:
  print('Relay failed safely; no public activation.',file=sys.stderr);sys.exit(1)
