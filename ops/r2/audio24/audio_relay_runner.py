"""Audio24 relay orchestration; invoke only in reviewed private staging workflow."""
import os,sys,time,subprocess,re
from pathlib import Path
from audio_gate import validate,approved_manifest,need
from audio_relay_format import H,canon,hexn,req,bind,pack,unpack,final,reassemble,LIMIT,CHUNK,TOTAL
REPO='https://github.com/gwanwoo3456-pixel/ojaegyu.git'
REQ='ops/r2/audio24/audio24-request.json'
FINAL='ops/r2/audio24/audio24-final.json'
def run(args,data=None,cap=2*LIMIT,timeout=90):
 p=subprocess.run(args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
 need(p.returncode==0 and len(p.stdout)<=cap,'command rejected safely')
 return p.stdout
def git(repo,*args,cap=65536):
 return run(['git','-C',str(repo),*args],cap=cap)
def origin(repo):
 need(git(repo,'remote','get-url','origin',cap=500).decode().strip()==REPO,'wrong origin')
def fetch(repo,commit,depth=1):
 git(repo,'-c','protocol.version=2','fetch','--depth='+str(depth),'--no-tags','--filter=blob:none','origin',commit)
 c=git(repo,'rev-parse','FETCH_HEAD',cap=100).decode().strip()
 need(hexn(c,40),'invalid fetched commit')
 if hexn(commit,40):need(c==commit,'not exact commit')
 return c
def tree(repo,commit):
 rows=git(repo,'ls-tree','-z','-r','--full-tree',commit,cap=65536).split(b'\0')
 out={}
 for row in rows:
  if not row:continue
  left,path=row.split(b'\t',1);mode,kind,oid=left.decode().split();path=path.decode()
  need(mode=='100644' and kind=='blob' and hexn(oid,40) and path not in out,'nonregular or duplicate Git object');out[path]=oid
 return out
def blob(repo,commit,path,cap,expected=None):
 need(re.fullmatch('[A-Za-z0-9_./-]+',path) is not None and '..' not in path.split('/') and not path.startswith('/'),'unsafe data path')
 row=git(repo,'ls-tree','-z',commit,'--',path,cap=4096);parts=[x for x in row.split(b'\0') if x];need(len(parts)==1,'missing exact blob')
 left,name=parts[0].split(b'\t',1);mode,kind,oid=left.decode().split();need(mode=='100644' and kind=='blob' and name.decode()==path and hexn(oid,40),'bad blob type')
 n=int(git(repo,'cat-file','-s',oid,cap=32));need(0<n<=cap and (expected is None or n==expected),'bad blob size')
 b=git(repo,'cat-file','blob',oid,cap=cap);need(len(b)==n,'short blob');return b
def latest(repo,raw,start,base,pin,expected=None):
 origin(repo);req(raw,base,pin);need(hexn(start,40),'bad start')
 c=fetch(repo,'refs/heads/main')
 need(blob(repo,c,REQ,65536)==raw,'request changed')
 if c==start:
  need(expected is None,'final missing');return None
 fetch(repo,c,2)
 need(git(repo,'rev-list','--parents','-n1',c,cap=200).decode().strip()==c+' '+start,'main diverged from one final marker')
 need(git(repo,'diff-tree','--no-commit-id','--name-status','--no-renames','-r',start,c,cap=4096).decode().strip()=='A\t'+FINAL,'unexpected main change')
 f=blob(repo,c,FINAL,65536)
 if expected is not None:need(f==expected,'final marker changed')
 return f
def ctx(W,base,pin,main,runid,attempt):
 raw=(W/'request.json').read_bytes();cert=(W/'cert.pem').read_bytes()
 need(len(cert)<=4096 and re.fullmatch(rb'-----BEGIN CERTIFICATE-----\n(?:[A-Za-z0-9+/=]+\n)+-----END CERTIFICATE-----\n',cert) is not None,'invalid public cert')
 run(['openssl','x509','-in',str(W/'cert.pem'),'-noout','-checkend','0'],cap=4096)
 h=bind(raw,base,pin,main,runid,attempt,H(cert));return raw,h
def local_pack(W,root,manifest_path,base,pin,main,runid,attempt):
 raw,h=ctx(W,base,pin,main,runid,attempt)
 meta=canon(dict(h,publication='public_ephemeral_certificate_only',ref='refs/heads/r2-audio-cert-'+h['nonce']))
 need((W/'metadata.json').read_bytes()==meta,'trusted public cert binding mismatch')
 m=Path(manifest_path).read_bytes();E=validate(m,root);A={e['logical']:Path(e['source']).read_bytes() for e in E};p=pack(m,A,h)
 c=run(['openssl','cms','-encrypt','-binary','-aes-256-gcm','-outform','DER','-recip',str(W/'cert.pem'),'-keyopt','rsa_padding_mode:oaep','-keyopt','rsa_oaep_md:sha256','-keyopt','rsa_mgf1_md:sha256'],p,cap=LIMIT)
 need(TOTAL<len(c)<=LIMIT,'cipher length')
 dest=W/'cipher';dest.mkdir();parts=[]
 for i in range(0,len(c),CHUNK):
  b=c[i:i+CHUNK];name=f'cipher.{i//CHUNK:03d}';(dest/name).write_bytes(b);parts.append({'path':f"asset-relay-audio/{h['nonce']}/{name}",'bytes':len(b),'sha256':H(b)})
 f={'binding':h,'data_commit':'PENDING_EXACT_COMMIT','cipher_sha256':H(c),'cipher_bytes':len(c),'parts':parts};(W/'final-draft.json').write_bytes(canon(f))
 print(canon({'cipher_bytes':len(c),'parts':len(parts),'cipher_sha256':H(c)}).decode())
def wait(repo,W,base,pin,main,runid,attempt):
 raw,h=ctx(W,base,pin,main,runid,attempt);deadline=time.monotonic()+900
 while time.monotonic()<deadline:
  f=latest(repo,raw,main,base,pin)
  if f is not None:F=final(f,h);break
  time.sleep(15)
 else:raise ValueError('relay timed out')
 fetch(repo,F['data_commit']);names={p['path'] for p in F['parts']};need(set(tree(repo,F['data_commit']))==names,'data commit must contain ciphertext only')
 C={p['path']:blob(repo,F['data_commit'],p['path'],CHUNK,p['bytes']) for p in F['parts']};c=reassemble(F,C)
 p=run(['openssl','cms','-decrypt','-binary','-inform','DER','-recip',str(W/'cert.pem'),'-inkey',str(W/'key.pem')],c,cap=LIMIT)
 m,A=unpack(p,h);latest(repo,raw,main,base,pin,f)
 out=W/'input';need(not out.exists(),'nonfresh input');(out/'assets').mkdir(parents=True)
 (out/'manifest.json').write_bytes(m)
 for k,v in A.items():
  dest=out/'assets'/k;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(v)
 validate(m,out/'assets');(W/'final.json').write_bytes(f)
 print(canon({'verified':len(A),'bytes':TOTAL,'final_sha256':H(f),'activated':False}).decode())
def check(repo,W,base,pin,main,runid,attempt):
 raw,h=ctx(W,base,pin,main,runid,attempt);f=(W/'final.json').read_bytes();F=final(f,h);latest(repo,raw,main,base,pin,f)
 m=(W/'input'/'manifest.json').read_bytes();E=validate(m,W/'input'/'assets');A={e['logical']:Path(e['source']).read_bytes() for e in E}
 b={'request_sha256':pin,'final_sha256':H(f),'data_commit':F['data_commit'],'run_id':runid,'manifest_sha256':H(m)}
 return m,A,b
def upload(repo,W,base,pin,main,runid,attempt):
 m,A,b=check(repo,W,base,pin,main,runid,attempt)
 # Import and read credentials only after authenticated approval + all24 gate.
 from audio_private_queue import Client,queue
 from audio_transport import make
 T=make(m,os.environ.get('R2_ENDPOINT',''),os.environ.get('R2_ACCESS_KEY_ID',''),os.environ.get('R2_SECRET_ACCESS_KEY',''))
 R,counts=queue(m,A,Client(m,T),b)
 raw=(W/'request.json').read_bytes();f=(W/'final.json').read_bytes();latest(repo,raw,main,base,pin,f)
 dest=W/'verified.json';need(not dest.exists(),'receipt already exists');dest.write_bytes(canon(R))
 print(canon({'verified_receipt_sha256':H(canon(R)),'verified_assets':len(R['assets']),'counts':counts,'activated':False,'publicRead':False}).decode())
if __name__=='__main__':
 try:
  os.umask(0o077);op=sys.argv[1];base,pin,main,runid,attempt=sys.argv[-5:]
  if op=='pack':
   need(len(sys.argv)==10,'bad pack args');local_pack(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),base,pin,main,runid,attempt)
  else:
   need(len(sys.argv)==9 and op in ('wait','check','upload'),'bad runner args');fn={'wait':wait,'check':check,'upload':upload}[op];fn(Path(sys.argv[2]),Path(sys.argv[3]),base,pin,main,runid,attempt)
 except Exception:
  print('Audio relay stopped safely; no public activation.',file=sys.stderr);sys.exit(1)
