"""Publish only public ephemeral CI certificate + binding to fresh data-only ref."""
import base64,hashlib,json,os,re,ssl,sys,urllib.request,urllib.error
from pathlib import Path
from video_relay_format import bind,H,canon,need as _need,hexn
def need(ok,msg='audio public cert rejected'):_need(ok,msg)
REPO='gwanwoo3456-pixel/ojaegyu'
API='https://api.github.com/repos/'+REPO
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kw):return None
def api_client(token):
 need(isinstance(token,str) and bool(token))
 opener=urllib.request.build_opener(NoRedirect())
 def call(method,path,body=None,missing=False):
  need(path.startswith('/git/') and not any(x in path for x in ('..','?','#','://')))
  raw=None if body is None else canon(body)
  r=urllib.request.Request(API+path,data=raw,method=method,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ojaegyu-public-cert-only','Content-Type':'application/json'})
  try:
   with opener.open(r,timeout=20) as x:
    need(x.status in (200,201));b=x.read(65537);need(len(b)<=65536);return json.loads(b)
  except urllib.error.HTTPError as e:
   if missing and method=='GET' and e.code==404:return None
   raise ValueError('GitHub cert-only API failed') from None
 return call
def publish(call,raw,cert,runid,attempt,main,base,pin):
 need(hexn(main,40));h=bind(raw,base,pin,main,runid,attempt,H(cert));n=h['nonce']
 need(len(cert)<=4096 and re.fullmatch(rb'-----BEGIN CERTIFICATE-----\n(?:[A-Za-z0-9+/=]+\n)+-----END CERTIFICATE-----\n',cert))
 # Only a public certificate PEM and nonsecret approved binding. Never read key.pem.
 meta=canon(dict(h,publication='public_ephemeral_certificate_only',ref='refs/heads/r2-video-cert-'+n))
 ref='refs/heads/r2-video-cert-'+n;get='/git/ref/heads/r2-video-cert-'+n
 need(call('GET',get,missing=True) is None,'ref exists; never overwrite')
 files={'cert.pem':cert,'metadata.json':meta}
 t=call('POST','/git/trees',{'tree':[dict(path=k,mode='100644',type='blob',content=v.decode('utf-8')) for k,v in files.items()]})
 need(hexn(t.get('sha'),40));T=t['sha']
 tree=call('GET','/git/trees/'+T);need(tree.get('sha')==T and tree.get('truncated') is False and len(tree['tree'])==2 and {q['path'] for q in tree['tree']}==set(files))
 for q in tree['tree']:
  need(q['mode']=='100644' and q['type']=='blob' and hexn(q['sha'],40) and q['size']==len(files[q['path']]))
  b=call('GET','/git/blobs/'+q['sha']);need(b.get('sha')==q['sha'] and b.get('encoding')=='base64' and base64.b64decode(''.join(b['content'].split()),validate=True)==files[q['path']])
 c=call('POST','/git/commits',{'message':'One-time public relay certificate only','tree':T,'parents':[]})
 need(hexn(c.get('sha'),40) and c.get('tree',{}).get('sha')==T and c.get('parents')==[]);C=c['sha']
 f=call('POST','/git/refs',{'ref':ref,'sha':C});need(f.get('ref')==ref and f.get('object',{}).get('sha')==C and f.get('object',{}).get('type')=='commit')
 f=call('GET',get);need(f.get('ref')==ref and f.get('object',{}).get('sha')==C)
 return dict(ref=ref,commit=C,tree=T,cert_sha256=H(cert),metadata_sha256=H(meta),request_sha256=H(raw),run_id=runid,run_attempt=attempt,main_commit=main)
if __name__=='__main__':
 try:
  need(os.environ.get('GITHUB_REPOSITORY')==REPO and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_RUN_ATTEMPT')=='1')
  w=Path(sys.argv[1]);print(json.dumps(publish(api_client(os.environ['RELAY_CERT_TOKEN']),(w/'request.json').read_bytes(),(w/'cert.pem').read_bytes(),os.environ['GITHUB_RUN_ID'],os.environ['GITHUB_RUN_ATTEMPT'],os.environ['GITHUB_SHA'],sys.argv[2],sys.argv[3])))
 except Exception:
  print('Public cert publication rejected; relay stopped safely; no R2 request.',file=sys.stderr);sys.exit(1)
