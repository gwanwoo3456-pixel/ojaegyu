"""Separate exact-key audio38 HTTPS transport. No environment credential reads."""
import re,ssl,urllib.request,urllib.error,urllib.parse
from audio_gate import approved_manifest,inspect,need
from r2_client import validate_endpoint,sign
BUCKET='ojaegyu-assets'
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
def wire(method,url,headers,body,cap):
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
 req=urllib.request.Request(url,data=body if method=='PUT' else None,headers=headers,method=method)
 try:
  with op.open(req,timeout=35) as r:
   n=r.headers.get('Content-Length')
   need(n is None or (n.isdecimal() and int(n)<=cap),'response length exceeds cap')
   b=r.read(cap+1);need(len(b)<=cap,'response exceeds cap')
   out={}
   for k in ('Content-Type','Cache-Control','X-Amz-Meta-Sha256','Content-Length'):
    vs=r.headers.get_all(k,[]);need(len(vs)<=1,'duplicate response metadata')
    if vs:out[k.lower()]=vs[0]
   return r.status,out,b
 except urllib.error.HTTPError as e:
  status=e.code;e.close();return status,{},b''
def make(manifest,endpoint,access,secret,http=wire):
 es={'assets/'+e['sha256']+'/'+e['logical']:e for e in approved_manifest(manifest)}
 host=validate_endpoint(endpoint)
 need(isinstance(access,str) and re.fullmatch('[A-Za-z0-9_-]{16,128}',access) is not None and isinstance(secret,str) and re.fullmatch('[A-Za-z0-9+/=_-]{20,256}',secret) is not None,'invalid credentials')
 def transport(method,key,headers,body,cap):
  need(method in ('GET','PUT') and key in es,'unapproved audio method/key')
  e=es[key]
  if method=='GET':
   need(headers=={} and body==b'' and cap==e['bytes'],'unapproved GET parameters')
  else:
   need(headers=={'if-none-match':'*','content-type':'audio/wav','cache-control':'private, no-store','x-amz-meta-sha256':e['sha256']} and cap==0,'unapproved PUT parameters');inspect(e,body)
  uri=urllib.parse.quote('/'+BUCKET+'/'+key,safe='/-_.~');h=sign(method,uri,{'host':host,**headers},body,access,secret)
  status,r,b=http(method,'https://'+host+uri,h,body,cap)
  need(type(status) is int and isinstance(r,dict) and isinstance(b,bytes) and len(b)<=cap,'invalid bounded response')
  return status,r,b
 return transport
