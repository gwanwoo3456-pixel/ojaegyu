"""Deny-all dedicated Worker deploy draft. No automatic public asset release.
Run locally with 'validate' or via exact approved manual trusted-main workflow.
Never log secrets, account ID, raw Cloudflare errors or previous script content.
"""
import hashlib,json,os,re,sys,urllib.request,urllib.error
from email import policy
from email.parser import BytesParser
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NAME='ojaegyu-visual-reader'
BUCKET='ojaegyu-assets'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
SOURCE='e907977c1d4b41ce26aa63480931dc110cbd50f0b85b396187db19d6ffe5cba1'
RECEIPT='f481351a06c1a5dde6d87d790fd42de65635f1a5380d0769dc82ffd95c1beb13'
APPROVAL='371e4e4bed611dea97bf663c459a8551a9534e291c2efe1a8a715625a00661c7'
KEY='assets/49b072434d97d44158586f5e720f5454b0cc8944fd3c7cc9391d142ea58d55e1/ui/action149/choice-ochre.webp'
META={'main_module':'reader-empty-dashboard.mjs','compatibility_date':'2026-12-31','bindings':[{'name':'ASSETS','type':'r2_bucket','bucket_name':BUCKET}]}
HEX64=re.compile(r'[a-f0-9]{64}\Z')
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def require(ok):
 if not ok:raise ValueError('precondition failed')
def validate(root=ROOT):
 s=(root/'reader-empty-dashboard.mjs').read_bytes();r=(root/'receipt-reconstructed-verified.json').read_bytes();a=(root/'approval-source.json').read_bytes()
 require(sha(s)==SOURCE and sha(r)==RECEIPT and sha(a)==APPROVAL and s.count(b'const releaseAssets=Object.freeze([]);')==1)
 v=json.loads(r);ap=json.loads(a);require(canon(v)==r and v['approval_sha256']==sha(a) and v['data_commit']==ap['data_commit'] and v['batch']==ap['batch'] and v['base']==ap['base'])
 require(set(v['assets'])=={'ui/action149/choice-ochre.webp'} and v['assets']['ui/action149/choice-ochre.webp']=={'bytes':23690,'object':KEY,'sha256':'49b072434d97d44158586f5e720f5454b0cc8944fd3c7cc9391d142ea58d55e1'})
 return s
def account(endpoint):
 m=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
 require(m is not None);return m.group(1)
def workflow_gate(env=os.environ):
 require(env.get('GITHUB_ACTIONS')=='true' and env.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and env.get('GITHUB_REF')=='refs/heads/main' and env.get('GITHUB_EVENT_NAME')=='workflow_dispatch')
 p=env.get('EXPECTED_MAIN','');require(re.fullmatch(r'[a-f0-9]{40}',p) is not None and p==env.get('GITHUB_SHA'))
 require(env.get('EXPECTED_SOURCE')==SOURCE and env.get('EXPECTED_RECEIPT')==RECEIPT)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*_a,**_kw):return None
opener=urllib.request.build_opener(NoRedirect)
def http(url,method='GET',headers=None,payload=None):
 req=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Worker-Reader/1','Accept-Encoding':'identity',**(headers or {})},data=payload)
 try:r=opener.open(req,timeout=20)
 except urllib.error.HTTPError as e:r=e
 with r:
  b=r.read(1048577);require(len(b)<=1048576)
  return r.code,dict((k.lower(),v)for k,v in r.headers.items()),b
def api_json(response):
 code,h,b=response;require(code==200 and h.get('content-type','').startswith('application/json'))
 v=json.loads(b);require(v.get('success') is True and 'result' in v)
 return v['result']
def module_bytes(response):
 code,h,b=response;require(code==200)
 t=h.get('content-type','')
 if t.split(';')[0] in ('application/javascript','text/javascript','application/javascript+module','text/javascript+module'):return b
 require(t.startswith('multipart/'))
 m=BytesParser(policy=policy.default).parsebytes(('Content-Type: '+t+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+b)
 parts=[x for x in m.iter_parts()];require(len(parts)==1 and parts[0].get_content_type() in ('application/javascript','text/javascript','application/javascript+module','text/javascript+module'))
 data=parts[0].get_payload(decode=True);require(isinstance(data,bytes) and data)
 return data
def binding_state(settings):
 require(isinstance(settings,dict) and isinstance(settings.get('bindings'),list))
 bs=settings['bindings'];require(len(bs)<=1)
 if not bs:return 'empty'
 b=bs[0];require(isinstance(b,dict) and b.get('type')=='r2_bucket' and b.get('name')=='ASSETS' and b.get('bucket_name')==BUCKET and not b.get('jurisdiction'))
 return 'exact_ASSETS'
def multipart(source):
 # Fixed boundary, exact module bytes, no externally provided metadata or route.
 boundary='----OjaegyuReaderDenyAllPinned20261231'
 require(boundary.encode() not in source)
 body=(f'--{boundary}\r\nContent-Disposition: form-data; name="metadata"\r\nContent-Type: application/json\r\n\r\n'.encode()+canon(META)+
 f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="reader-empty-dashboard.mjs"; filename="reader-empty-dashboard.mjs"\r\nContent-Type: application/javascript+module\r\n\r\n'.encode()+source+f'\r\n--{boundary}--\r\n'.encode())
 return 'multipart/form-data; boundary='+boundary,body
def plan(mode,base,token,source,previous='',transport=http):
 require(re.fullmatch(r'https://api\.cloudflare\.com/client/v4/accounts/[a-f0-9]{32}/workers/scripts/'+NAME,base) is not None)
 require(sha(source)==SOURCE and mode in ('inspect','deploy-deny-all') and token and not any(x.isspace()for x in token))
 headers={'Authorization':'Bearer '+token}
 def state():
  # Existing dedicated script must be readable. Failed 404 never creates it.
  raw=module_bytes(transport(base,'GET',headers,None))
  b=binding_state(api_json(transport(base+'/settings','GET',headers,None)))
  return sha(raw),b
 old,before=state()
 if mode=='inspect':return {'phase':'inspect','existing_code_sha256':old,'binding_state':before,'deployed':False,'public_allowlist_count':0}
 require(HEX64.fullmatch(previous) and old==previous)
 if old==SOURCE and before=='exact_ASSETS':return {'phase':'already-deny-all','source_sha256':old,'binding_state':before,'deployed':False,'public_allowlist_count':0}
 # Fresh repeat of code+settings immediately before PUT, not atomic CAS.
 require(state()==(old,before))
 ct,payload=multipart(source)
 result=api_json(transport(base,'PUT',{**headers,'Content-Type':ct},payload))
 require(isinstance(result,dict))
 # Fetch own script and binding again; response never logs secrets/account.
 after,binding=state();require(after==SOURCE and binding=='exact_ASSETS')
 return {'phase':'deploy-deny-all','source_sha256':after,'binding_state':binding,'deployed':True,'public_allowlist_count':0}
def deny_tests(transport=http):
 rows=[]
 for key,method,h,expected in [
  ('','GET',{},404),(KEY,'GET',{'Origin':ORIGIN},404),(KEY,'HEAD',{'Origin':ORIGIN},404),
  (KEY,'OPTIONS',{'Origin':ORIGIN,'Access-Control-Request-Method':'GET'},404),
  (KEY,'GET',{'Origin':'https://invalid.example'},403),
  ('assets/'+'0'*64+'/ui/qa-not-released.webp','GET',{'Origin':ORIGIN},404)]:
  status,headers,body=transport(HOST+'/'+key,method,h,None)
  require(status==expected and not body and headers.get('cache-control')=='no-store')
  if h.get('Origin')==ORIGIN:require(headers.get('access-control-allow-origin')==ORIGIN)
  rows.append({'method':method,'expected':expected,'actual':status,'pass':True})
 return rows
if __name__=='__main__':
 try:
  source=validate();mode=sys.argv[1]if len(sys.argv)==2 else ''
  if mode=='validate':print(json.dumps({'local_only':True,'source_sha256':SOURCE,'receipt_sha256':RECEIPT,'public_allowlist_count':0,'deployed':False}));sys.exit(0)
  workflow_gate()
  require(mode in ('inspect','deploy-deny-all'))
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','')
  aid=account(os.environ.get('R2_ENDPOINT',''))
  base='https://api.cloudflare.com/client/v4/accounts/'+aid+'/workers/scripts/'+NAME
  out=plan(mode,base,token,source,os.environ.get('EXPECTED_PREVIOUS',''))
  if mode=='deploy-deny-all':
   # Never pass the token to public-host tests.
   out['deny_tests']=deny_tests()
  print(json.dumps(out,separators=(',',':')))
 except Exception:
  print('Worker validation/deployment stopped; inspect only approved scope, no automatic retry. If PUT attempted, determine actual remote state before retry.',file=sys.stderr);sys.exit(1)
