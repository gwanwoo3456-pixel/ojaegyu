"""Read-only diagnostics for the already deployed exact approved 79 objects. No secrets, no PUT."""
import json,hashlib,re,urllib.request,urllib.error,sys
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='8d08129e878afe426dc31bd710d8038b5ea7f60a6bb8d13d7ff470dd9a02e20c'
RECEIPT='a6e99eb81cf87eb8964e2908e7b3b807d980bb907c95e74dd0d84c441e011e2f'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
UNKNOWN=HOST+'/assets/'+'0'*64+'/audio/qa-not-released.wav'
def need(x):
 if not x:raise ValueError('exact source gate rejected')
def load():
 b=(P/'reader-seventynine.mjs').read_bytes();r=(P/'receipt-audio38-verified.json').read_bytes();need(H(b)==SOURCE and H(r)==RECEIPT)
 m=re.findall(rb'^const releaseAssets=Object.freeze\((\[.*?\])\);$',b,re.M);need(len(m)==1);E=json.loads(m[0]);q=json.loads(r)
 need(len(E)==len({e['object']for e in E})==79 and sum(e['bytes']for e in E)==40564848 and sum(e['bytes']for e in E[41:])==9573506)
 need(q['publicRead'] is False and q['activated'] is False and set(q['assets'])=={e['logical']for e in E[41:]})
 for e in E:
  need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 16<e['bytes']<=32*1024*1024)
  if e in E[41:]:need(e['contentType']=='audio/wav' and q['assets'][e['logical']]['sha256']==e['sha256'])
  else:need(e['contentType']=='image/webp')
 return E
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
def transport(E):
 urls={HOST+'/'+e['object']for e in E};urls|={u+'?unknown=1'for u in list(urls)}|{UNKNOWN,HOST+'/'}
 op=urllib.request.build_opener(NoRedirect())
 def go(u,m,h,limit):
  need(u in urls and m in ('GET','HEAD','OPTIONS') and 0<=limit<=32*1024*1024 and not any(k.lower()in('authorization','cookie')for k in h))
  req=urllib.request.Request(u,method=m,headers={'User-Agent':'Ojaegyu-ReadOnly-79-Diagnostic/1','Accept-Encoding':'identity',**h})
  try:x=op.open(req,timeout=15)
  except urllib.error.HTTPError as e:x=e
  with x:
   # Read a bounded number even on unexpected server responses. No body printed.
   b=x.read(limit+1)
   return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
def run(E,tr,emit=lambda row:None):
 results=[]
 def check(e,label,u,m,h,lim,valid):
  row={'asset':e['logical'] if e else 'unlisted','test':label}
  try:
   status,heads,b=tr(u,m,h,lim);row.update(status=status,bytes=len(b),checks=valid(status,heads,b))
   row['pass']=all(row['checks'].values()) and len(b)<=lim
  except Exception as ex:
   row.update(pass_=False,error_type=type(ex).__name__);row['pass']=False;heads={};b=b''
  results.append(row);emit(row);return heads,b,row['pass']
 h0={'Origin':ORIGIN}
 for e in E:
  u=HOST+'/'+e['object'];n=e['bytes'];sha=e['sha256']
  def common(h):return {'cors':h.get('access-control-allow-origin')==ORIGIN,'mime':h.get('content-type')==e['contentType'],'hash_header':h.get('x-asset-sha256')==sha,'accept_ranges':h.get('accept-ranges')=='bytes','immutable':'immutable'in h.get('cache-control',''),'etag_present':bool(h.get('etag'))}
  h,b,getok=check(e,'GET',u,'GET',h0,n,lambda s,h,b:{'status':s==200,**common(h),'content_length':h.get('content-length')==str(n),'byte_length':len(b)==n,'digest':H(b)==sha});et=h.get('etag')
  check(e,'HEAD',u,'HEAD',h0,0,lambda s,h,x:{'status':s==200,**common(h),'content_length':h.get('content-length')==str(n),'etag_match':bool(et) and h.get('etag')==et,'body_empty':not x})
  check(e,'OPTIONS',u,'OPTIONS',{**h0,'Access-Control-Request-Method':'GET','Access-Control-Request-Headers':'Range'},0,lambda s,h,x:{'status':s==204,'cors':h.get('access-control-allow-origin')==ORIGIN,'method':'GET'in h.get('access-control-allow-methods',''),'range':'range'in h.get('access-control-allow-headers','').lower(),'body_empty':not x})
  check(e,'prefix',u,'GET',{**h0,'Range':'bytes=0-15'},16,lambda s,h,x:{'status':s==206,**common(h),'range':h.get('content-range')==f'bytes 0-15/{n}','bytes_match':getok and x==b[:16]})
  check(e,'suffix',u,'GET',{**h0,'Range':'bytes=-16'},16,lambda s,h,x:{'status':s==206,**common(h),'range':h.get('content-range')==f'bytes {n-16}-{n-1}/{n}','bytes_match':getok and x==b[-16:]})
  check(e,'invalid',u,'GET',{**h0,'Range':f'bytes={n}-'},0,lambda s,h,x:{'status':s==416,'range':h.get('content-range')==f'bytes */{n}','body_empty':not x})
  if et:
   check(e,'ETag',u,'GET',{**h0,'If-None-Match':et},0,lambda s,h,x:{'status':s==304,'body_empty':not x})
  else:
   row={'asset':e['logical'],'test':'ETag','pass':False,'error_type':'no_get_etag'};results.append(row);emit(row)
  check(e,'origin denied',u,'GET',{'Origin':'https://invalid.example'},0,lambda s,h,x:{'status':s==403,'no_cors':not h.get('access-control-allow-origin'),'body_empty':not x})
  check(e,'query denied',u+'?unknown=1','GET',h0,0,lambda s,h,x:{'status':s==404,'body_empty':not x})
 for u in (UNKNOWN,HOST+'/'):check(None,'unknown/root denied',u,'GET',h0,0,lambda s,h,x:{'status':s==404,'body_empty':not x})
 need(len(results)==713)
 return results
def summarize(rows):
 bad=[r for r in rows if not r['pass']]
 return {'total':len(rows),'passed':len(rows)-len(bad),'failed':len(bad),'failures':bad,'assets':79,'new_audio':38,'read_only':True,'no_game_change':True}
if __name__=='__main__':
 E=load()
 rows=run(E,transport(E),lambda row:print(json.dumps(row,separators=(',',':')),flush=True))
 summary=summarize(rows);print(json.dumps(summary,separators=(',',':')),flush=True)
 sys.exit(0 if not summary['failed'] else 1)
