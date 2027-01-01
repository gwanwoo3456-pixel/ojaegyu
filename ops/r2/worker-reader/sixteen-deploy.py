"""Exact approved 5-NPC plus prior eleven Worker-only union. No game deployment."""
import hashlib,json,os,re,sys,importlib.util,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='228bb70918d01df2a57e536f24c090921c73c866c4c5061573ba43245bc88df6'
NEW='a321d8bb29d1f1140bf51e3f042256df588ecb802d5173f18c073ea04a39bc44'
PILOT='f481351a06c1a5dde6d87d790fd42de65635f1a5380d0769dc82ffd95c1beb13'
NPC='786f238915c6d4bd24e75e78bc8cb2778c715ee43720fa00736738308230539a'
NEXT='68d92737944f5a19974bb7a9ac7326fe74a059ad2247772e7dc9cde43c1422f0'
HELPER='3ca9da8554ac5dbc5aceb55c0ad81f6e776b48b1aa764a7fc6928d629c516a7c'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
NAMES={'hd1/c34_'+str(i)+'_'+k+'.webp' for i in (19,21) for k in ('act','face','life','walk1','walk2')}
NEXT_NAMES={'hd1/c34_22_'+k+'.webp' for k in ('act','face','life','walk1','walk2')}
UNKNOWN=HOST+'/assets/'+'0'*64+'/hd1/qa-not-released.webp'
def H(b):return hashlib.sha256(b).hexdigest()
def C(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def need(ok):
 if not ok:raise ValueError('union gate rejected')
def read(name,sha):
 b=(ROOT/name).read_bytes();need(H(b)==sha);return b
def entries(q):return [dict(logical=k,bytes=e['bytes'],object=e['object'],sha256=e['sha256'],contentType='image/webp')for k,e in q['assets'].items()]
def validate_source(source,base,pilot,npc,next_receipt):
 need(H(source)==NEW and H(base)==OLD and H(pilot)==PILOT and H(npc)==NPC and H(next_receipt)==NEXT)
 A=json.loads(pilot);B=json.loads(npc)
 need(set(A['assets'])=={'ui/action149/choice-ochre.webp'} and set(B['assets'])==NAMES and B['batch']=='hd-c34-19-21-first-private-1015' and B['data_commit']=='bf1cfab40c418c3dbf589ad3c91fb8d4dd5757e5')
 D=json.loads(next_receipt);need(set(D['assets'])==NEXT_NAMES and D['batch']=='hd-c34-22-next-private-1015' and D['data_commit']=='8210b9d4015dbe0e9660a3a341463a32cbee5f1d')
 a=entries(A)+entries(B);E=a+entries(D);need(len(E)==len({e['object']for e in E})==16 and sum(e['bytes'] for e in E)==11378534)
 for e in E:need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 0<e['bytes']<=32*1024*1024)
 old=re.findall(rb'^const releaseAssets=.*$',base,re.M);need(len(old)==1 and old[0]==('const releaseAssets=Object.freeze('+json.dumps(a,separators=(',',':'))+');').encode())
 new=('const releaseAssets=Object.freeze('+json.dumps(E,separators=(',',':'))+');').encode();need(source==base.replace(old[0],new,1))
 return E
def request(raw):
 q=json.loads(raw);need(C(q)==raw)
 fixed=dict(operation='approved-npc-5-reader-union',approved_public_read=True,deployment_scope='five-exact-npc-webps-plus-existing-eleven-no-game',previous_source_sha256=OLD,previous_binding_state='exact_ASSETS',source_sha256=NEW,pilot_receipt_sha256=PILOT,npc_receipt_sha256=NPC,next_receipt_sha256=NEXT,stage_run='53117493595',new_assets=5,new_bytes=4347100)
 need(set(q)==set(fixed)|{'expected_parent'} and all(q[k]==v for k,v in fixed.items()) and q['approved_public_read'] is True and type(q['new_assets']) is int and type(q['new_bytes']) is int and re.fullmatch('[a-f0-9]{40}',q['expected_parent']))
 return q
def helper():
 p=ROOT/'pilot-deploy.py';need(H(p.read_bytes())==HELPER)
 s=importlib.util.spec_from_file_location('verified_pilot_lowlevel',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 return m
def deploy(q,base,token,source,state,upload):
 need(H(source)==NEW and re.fullmatch(r'https://api\.cloudflare\.com/client/v4/accounts/[a-f0-9]{32}/workers/scripts/ojaegyu-visual-reader',base) and q['approved_public_read'] is True and q['previous_source_sha256']==OLD and q['previous_binding_state']=='exact_ASSETS')
 old=(OLD,'exact_ASSETS');need(state(base,token,OLD)==old);need(state(base,token,OLD)==old)
 need(upload(base,token,source) is True);need(state(base,token,NEW)==(NEW,'exact_ASSETS'))
def public_verify(E,transport):
 rows=[]
 def go(label,u,m,h,lim,check):
  status,heads,b=transport(u,m,h,lim);need(check(status,heads,b));rows.append(dict(test=label,status=status,bytes=len(b)));return heads,b
 for e in E:
  u=HOST+'/'+e['object'];n=e['bytes'];sha=e['sha256'];h0={'Origin':ORIGIN}
  def common(h):return h.get('access-control-allow-origin')==ORIGIN and h.get('content-type')=='image/webp' and h.get('x-asset-sha256')==sha and h.get('accept-ranges')=='bytes' and 'immutable' in h.get('cache-control','') and bool(h.get('etag'))
  h,b=go(e['logical']+' GET',u,'GET',h0,n,lambda s,h,b:s==200 and common(h) and h.get('content-length')==str(n) and len(b)==n and H(b)==sha);et=h['etag']
  go(e['logical']+' HEAD',u,'HEAD',h0,0,lambda s,h,b:s==200 and common(h) and h.get('content-length')==str(n) and h.get('etag')==et and not b)
  go(e['logical']+' OPTIONS',u,'OPTIONS',{**h0,'Access-Control-Request-Method':'GET','Access-Control-Request-Headers':'Range'},0,lambda s,h,b:s==204 and h.get('access-control-allow-origin')==ORIGIN and 'GET' in h.get('access-control-allow-methods','') and 'range' in h.get('access-control-allow-headers','').lower())
  go(e['logical']+' prefix',u,'GET',{**h0,'Range':'bytes=0-15'},16,lambda s,h,x:s==206 and common(h) and h.get('content-range')==f'bytes 0-15/{n}' and x==b[:16])
  go(e['logical']+' suffix',u,'GET',{**h0,'Range':'bytes=-16'},16,lambda s,h,x:s==206 and common(h) and h.get('content-range')==f'bytes {n-16}-{n-1}/{n}' and x==b[-16:])
  go(e['logical']+' invalid',u,'GET',{**h0,'Range':f'bytes={n}-'},0,lambda s,h,x:s==416 and h.get('content-range')==f'bytes */{n}' and not x)
  go(e['logical']+' ETag',u,'GET',{**h0,'If-None-Match':et},0,lambda s,h,x:s==304 and not x)
  go(e['logical']+' origin denied',u,'GET',{'Origin':'https://invalid.example'},0,lambda s,h,x:s==403 and not h.get('access-control-allow-origin') and not x)
  go(e['logical']+' query denied',u+'?unknown=1','GET',h0,0,lambda s,h,x:s==404 and not x)
 for u in(UNKNOWN,HOST+'/'):go('unlisted denied',u,'GET',{'Origin':ORIGIN},0,lambda s,h,b:s==404 and not b)
 return rows
def transport_for(E,opener):
 allowed={HOST+'/'+e['object'] for e in E};allowed|={x+'?unknown=1' for x in list(allowed)}|{UNKNOWN,HOST+'/'}
 def go(url,method,headers,limit):
  need(url in allowed and method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers) and 0<=limit<=11378534)
  r=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Exact-Eleven-Proof/1','Accept-Encoding':'identity',**headers})
  try:x=opener.open(r,timeout=20)
  except urllib.error.HTTPError as e:x=e
  with x:
   b=x.read(limit+1);need(len(b)<=limit);return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
if __name__=='__main__':
 try:
  mode=sys.argv[1];source=read('reader-sixteen.mjs',NEW);E=validate_source(source,read('reader-eleven.mjs',OLD),read('receipt-reconstructed-verified.json',PILOT),read('receipt-hd-10-verified.json',NPC),read('receipt-hd-c34-22-5-verified.json',NEXT));q=request((ROOT/'sixteen-release-request.json').read_bytes());m=helper()
  if mode=='validate-local':
   print(json.dumps(dict(source_sha256=NEW,assets=len(E),bytes=11378534,local_only=True,deploy=False)));sys.exit(0)
  need(mode=='approved-reader-union' and os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
  match=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
  need(match is not None and token and not any(c.isspace()for c in token))
  base='https://api.cloudflare.com/client/v4/accounts/'+match.group(1)+'/workers/scripts/ojaegyu-visual-reader'
  deploy(q,base,token,source,m.state,m.upload)
  print(json.dumps(dict(stage='worker_postcheck',source_sha256=NEW,binding_state='exact_ASSETS',game_release=False)),flush=True)
  checks=public_verify(E,transport_for(E,m.opener));need(len(checks)==146);print(json.dumps(dict(public_checks=checks,assets=16,new_assets=5,game_release=False)))
 except Exception:
  print('Union stopped. If upload was attempted, inspect actual Worker state before retry. No automatic retry.',file=sys.stderr);sys.exit(1)
