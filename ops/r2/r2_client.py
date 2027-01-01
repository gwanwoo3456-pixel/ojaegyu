"""Minimal standard-library R2 S3 client for create-only, verified asset upload.
Never prints credentials, response bodies, headers, or arbitrary URL. No delete operation.
"""
import os,re,hashlib,hmac,datetime,urllib.parse,urllib.request,urllib.error,ssl,socket,http.client
from pathlib import Path
from asset_queue import Permanent,Transient,MAXOBJ,sha
BUCKET='ojaegyu-assets'
ENDPOINT_RE=re.compile(r'[a-f0-9]{32}\.r2\.cloudflarestorage\.com\Z')
KEY_RE=re.compile(r'(?:smoke/[a-f0-9]{64}\.txt|assets/[a-f0-9]{64}/(?:op/\d+\.mp4|event-film/[A-Za-z0-9_-]+\.mp4|rn/\d+_\d+\.bin|hd[12]/[A-Za-z0-9_-]+\.webp|ui/[A-Za-z0-9_/-]+\.webp|ot/[A-Za-z0-9_-]+\.webp|vn/[A-Za-z0-9_-]+\.webp|rowboat/[A-Za-z0-9_-]+\.webp))\Z')
def validate_endpoint(s):
 # Accept only the standard account endpoint, with an optional exact bucket path.
 # Full-match raw text after outer ASCII whitespace trim; never parse away controls.
 s=s.strip(' \t\r\n')
 if not s:raise Permanent('R2_ENDPOINT missing')
 m=re.fullmatch(r'https://([a-f0-9]{32}\.r2\.cloudflarestorage\.com)(?:/|/ojaegyu-assets/?)?',s)
 if not m:raise Permanent('R2_ENDPOINT invalid (expected exact standard account HTTPS S3 endpoint)')
 return m.group(1)
def validate_credentials(endpoint,access,secret):
 # Report field names/status only. No values, lengths, hashes, or derived data.
 errors=[]
 try:host=validate_endpoint(endpoint)
 except Permanent as e:errors.append(str(e));host=None
 access=access.strip(' \t\r\n');secret=secret.strip(' \t\r\n')
 for name,value,pattern in (
  ('R2_ACCESS_KEY_ID',access,r'[A-Za-z0-9_-]{16,128}'),
  ('R2_SECRET_ACCESS_KEY',secret,r'[A-Za-z0-9+/=_-]{20,256}')):
  if not value:errors.append(name+' missing')
  elif not re.fullmatch(pattern,value):errors.append(name+' invalid (paste the matching Cloudflare R2 S3 credential only)')
 if errors:raise Permanent('; '.join(errors))
 return host,access,secret
def digest(b):return hashlib.sha256(b).hexdigest()
def sign(method,uri,headers,body,access,secret,region='auto',stamp=None):
 """Pure SigV4; AWS example uses region us-east-1. Production R2 uses auto."""
 stamp=stamp or datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
 date=stamp[:8];hh={k.lower():' '.join(str(v).strip().split()) for k,v in headers.items()}
 hh['x-amz-content-sha256']=digest(body);hh['x-amz-date']=stamp
 names=';'.join(sorted(hh));canonical=''.join(k+':'+hh[k]+'\n' for k in sorted(hh))
 req='\n'.join([method,uri,'',canonical,names,hh['x-amz-content-sha256']])
 scope=date+'/'+region+'/s3/aws4_request';sts='AWS4-HMAC-SHA256\n'+stamp+'\n'+scope+'\n'+digest(req.encode())
 def hm(k,s):return hmac.new(k,s.encode(),hashlib.sha256).digest()
 k=hm(hm(hm(hm(('AWS4'+secret).encode(),date),region),'s3'),'aws4_request')
 sig=hmac.new(k,sts.encode(),hashlib.sha256).hexdigest()
 hh['authorization']='AWS4-HMAC-SHA256 Credential='+access+'/'+scope+',SignedHeaders='+names+',Signature='+sig
 return hh
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
class R2Client:
 def __init__(self,endpoint,access,secret,transport=None):
  self.host,self.access,self.secret=validate_credentials(endpoint,access,secret)
  self.transport=transport or self.http
 @classmethod
 def env(cls):return cls(os.environ.get('R2_ENDPOINT',''),os.environ.get('R2_ACCESS_KEY_ID',''),os.environ.get('R2_SECRET_ACCESS_KEY',''))
 def http(self,method,url,headers,body,cap):
  # No ambient proxy configuration; TLS cert/hostname verified, no redirect.
  op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
  data=body if method=='PUT'else None
  req=urllib.request.Request(url,data=data,headers=headers,method=method)
  try:
   with op.open(req,timeout=35)as r:
    n=r.headers.get('Content-Length')
    if n is not None and (not n.isdecimal() or int(n)>cap):raise Permanent('R2 readback length exceeds expected')
    b=r.read(cap+1)
    if len(b)>cap:raise Permanent('R2 readback exceeds expected')
    return r.status,b
  except urllib.error.HTTPError as e:
   # Never read/log error body; may contain diagnostic/sensitive data.
   code=e.code;e.close();return code,b''
  except (urllib.error.URLError,TimeoutError,socket.timeout,ConnectionError,OSError,http.client.HTTPException) as e:
   raise Transient('R2 transport unavailable') from None
 def request(self,method,key,body=b'',mime=None,cap=0):
  if method not in ('GET','PUT') or not KEY_RE.fullmatch(key) or '..'in key.split('/'):raise Permanent('unapproved R2 method/key')
  if len(body)>MAXOBJ:raise Permanent('object exceeds allowed size')
  uri=urllib.parse.quote('/'+BUCKET+'/'+key,safe='/-_.~')
  h={'host':self.host}
  if method=='PUT':
   embedded=key.split('/')[1].removesuffix('.txt') if key.startswith('smoke/') else key.split('/')[1]
   if digest(body)!=embedded:raise Permanent('body digest does not match immutable key')
   if not mime:raise Permanent('missing MIME')
   h.update({'if-none-match':'*','content-type':mime,'cache-control':'private, no-store' if key.startswith('smoke/') else 'public, max-age=31536000, immutable','x-amz-meta-sha256':digest(body)})
  headers=sign(method,uri,h,body,self.access,self.secret)
  status,result=self.transport(method,'https://'+self.host+uri,headers,body,cap)
  if status in (408,429,500,502,503,504)or 505<=status<600:raise Transient('R2 retryable HTTP '+str(status))
  if status in (401,403):raise Permanent('R2 authorization rejected (check bucket scope/environment)')
  if 300<=status<400:raise Permanent('R2 redirect rejected')
  return status,result
 def get(self,key,n):
  status,b=self.request('GET',key,cap=n)
  if status==404:return None
  if status!=200:raise Permanent('R2 GET HTTP '+str(status))
  if len(b)!=n:raise Permanent('R2 readback size mismatch')
  return b
 def create_only(self,key,body,mime):
  status,_=self.request('PUT',key,body,mime,cap=0)
  if status in (200,201,204):return 'created'
  if status in (409,412):return 'existing-race'
  raise Permanent('R2 PUT HTTP '+str(status))
 def ensure(self,key,body,mime):
  old=self.get(key,len(body))
  if old is not None:
   if old!=body:raise Permanent('immutable R2 object content mismatch')
   return 'skipped'
  state=self.create_only(key,body,mime);check=self.get(key,len(body))
  if check is None:raise Transient('R2 object readback temporarily absent')
  if check!=body:raise Permanent('R2 immutable readback mismatch')
  return state

def mime_for(p):
 return {'mp4':'video/mp4','webp':'image/webp','bin':'application/octet-stream','txt':'text/plain; charset=utf-8'}.get(p.rsplit('.',1)[-1])
class R2Store:
 def __init__(self,client):
  import threading
  from collections import Counter
  self.client=client;self.lock=threading.Lock();self.active=0;self.peak=0;self.attempts=Counter();self.writes=Counter();self.skips=Counter()
 def verify(self,e):
  b=self.client.get(e['object'],e['bytes'])
  return b is not None and digest(b)==e['sha256']
 def put(self,e):
  k=e['logical'];p=Path(e['source'])
  with self.lock:self.active+=1;self.peak=max(self.peak,self.active);self.attempts[k]+=1
  try:
   # Revalidate source right before upload. Bound bytes, and content digest is in approved key.
   with p.open('rb')as f:b=f.read(e['bytes']+1)
   if len(b)!=e['bytes']or digest(b)!=e['sha256']:raise Permanent('source changed before R2 upload')
   if e['object']!='assets/'+e['sha256']+'/'+k:raise Permanent('object key not content addressed')
   status=self.client.ensure(e['object'],b,mime_for(k))
   with self.lock:
    if status=='created':self.writes[k]+=1
    else:self.skips[k]+=1
   return status
  finally:
   with self.lock:self.active-=1
