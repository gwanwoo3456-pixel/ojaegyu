"""Approved exact four face-only WebP plus existing 116; rock remains private. Worker-only."""
import hashlib,json,os,re,sys,importlib.util,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='f261d00e372fc89467b9d356657ae5f382d4d04ffc879b9e691317b131f833a6'
NEW='74c2a84720eba8075276c3d520d81474677e1f1a6b75913310bfe66ae0b98134'
HELPER='3ca9da8554ac5dbc5aceb55c0ad81f6e776b48b1aa764a7fc6928d629c516a7c'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
UNKNOWN=HOST+'/assets/'+'0'*64+'/hd1/qa-not-released.webp'
EXPECTED_PARENT='ea5e8fee151dd9e6ff5502760a522820f732db0e'
RECEIPT='c2c57259ed327fc85247ee1825a4776be22d225b66b706e15ae979ca68a3a858'
MANIFEST='badb9dddbd045a21c078129b2e794300b749ba8f2411ddbbd04b29368cbcbdfb'
BATCH='hd-c33-22-23-c34-10-11-face-only-private-1016'
STAGE_BASE='015cc00a11eec341cb1f21ccff75ce4bc4e18c15'
STAGE_DATA='1ca31f9c01376a97974be63e7331d0aaf1430c33'
APPROVAL='140241f5075b70a16490da178f29dd045f6fa2d32b5e1e788313a9b5b6cccbd8'
STAGE_RUN='53165205495'
ALLOWLIST='bfb23c09e7fed00fd3e09246d11ba5d25a72edf2ac86aec8da014a1594ccd47c'
ADDITIONS='886da4374b9d7482f3d85135fda996598fa3e586871042ad6e53a78b0a42b72f'
HELD=['assets/7c99747fa12f7822cc569a64917536eebbb6458e1faafccf3197828181743b99/environment-foley/rocks-debris-fall.wav']
def H(b):return hashlib.sha256(b).hexdigest()
def C(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def need(ok):
 if not ok:raise ValueError('union gate rejected')
def read(name,sha):
 b=(ROOT/name).read_bytes();need(H(b)==sha);return b
def rows(s):
 a=re.findall(rb'^const releaseAssets=Object.freeze\((\[.*?\])\);$',s,re.M);need(len(a)==1);return json.loads(a[0])
def J(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()
def validate_source(source,base,receipt,manifest):
 need(H(source)==NEW and H(base)==OLD and H(receipt)==RECEIPT and H(manifest)==MANIFEST)
 q=json.loads(receipt);need(C(q)==receipt and set(q)=={'batch','base','assets','data_commit','approval_sha256'} and q['batch']==BATCH and q['base']==STAGE_BASE and q['data_commit']==STAGE_DATA and q['approval_sha256']==APPROVAL)
 ap=dict(enabled=True,batch=BATCH,base=STAGE_BASE,data_commit=STAGE_DATA,team_manifest_sha256={'npc':MANIFEST});need(H(C(ap))==APPROVAL)
 m=json.loads(manifest);need(C(m)==manifest and set(m)=={'batch','team','entries'} and m['team']=='npc' and m['batch']==BATCH and len(m['entries'])==4)
 old=rows(base);all_entries=rows(source);add=all_entries[116:]
 need(len(old)==116 and all_entries[:116]==old and len(add)==4 and sum(e['bytes']for e in old)==70777078 and sum(e['bytes']for e in add)==4432184 and H(J(all_entries))==ALLOWLIST and H(J(add))==ADDITIONS)
 expected={'hd1/c33_22_face.webp','hd1/c33_23_face.webp','hd1/c34_10_face.webp','hd1/c34_11_face.webp'}
 need(set(q['assets'])==expected and {e['logical']for e in m['entries']}==expected)
 sources=[]
 for e in m['entries']:
  need(set(e)=={'bytes','local','logical','sha256'} and e['local']=='npc/'+e['logical'] and re.fullmatch(r'hd1/[A-Za-z0-9_-]+_face\.webp',e['logical']))
  z=dict(logical=e['logical'],object='assets/'+e['sha256']+'/'+e['logical'],sha256=e['sha256'],bytes=e['bytes'],contentType='image/webp')
  need(q['assets'][e['logical']]=={k:z[k]for k in ('object','sha256','bytes')});sources.append(z)
 need(add==sources and not ({e['object']for e in all_entries}&set(HELD)))
 for e in all_entries:
  need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 16<e['bytes']<=32*1024*1024)
 need(len(all_entries)==len({e['logical']for e in all_entries})==len({e['object']for e in all_entries})==len({e['sha256']for e in all_entries})==120 and sum(e['bytes']for e in all_entries)==75209262)
 need(source.replace(J(all_entries),J(old),1)==base)
 return all_entries
def request(raw):
 q=json.loads(raw);need(C(q)==raw)
 fixed=dict(operation='approved-face4-reader-union',approved_public_read=True,deployment_scope='four-exact-face-only-webps-existing-116-rock-private-no-game',expected_parent=EXPECTED_PARENT,previous_source_sha256=OLD,previous_binding_state='exact_ASSETS',source_sha256=NEW,actual_private_receipt_sha256=RECEIPT,manifest_sha256=MANIFEST,allowlist_sha256=ALLOWLIST,additions_sha256=ADDITIONS,stage_run=STAGE_RUN,new_assets=4,held_assets=1,new_bytes=4432184,existing_assets=116,total_assets=120,total_bytes=75209262)
 need(q==fixed and q['approved_public_read'] is True and all(type(q[k])is int for k in ('new_assets','held_assets','new_bytes','existing_assets','total_assets','total_bytes')))
 return q
def held_denied(transport):
 rows=[]
 for k in HELD:
  for method,h in [('GET',{}),('HEAD',{}),('GET',{'Range':'bytes=0-15'})]:
   s,hd,b=transport(HOST+'/'+k,method,{'Origin':ORIGIN,**h},0)
   need(s==404 and not b and hd.get('cache-control')=='no-store');rows.append(dict(object=k,method=method,range=bool(h),status=s,bytes=len(b)))
 return rows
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
  try:
   status,heads,b=transport(u,m,h,lim)
  except Exception as err:
   print(json.dumps(dict(failed_label=label,method=m,error_type=type(err).__name__)),flush=True);raise
  if not check(status,heads,b):
   print(json.dumps(dict(failed_label=label,method=m,status=status,bytes=len(b),contentType=heads.get('content-type'),contentLength=heads.get('content-length'),contentRange=heads.get('content-range'),assetSha=heads.get('x-asset-sha256'),cacheControl=heads.get('cache-control'),actualSha256=H(b) if b else None)),flush=True);need(False)
  rows.append(dict(test=label,status=status,bytes=len(b)));return heads,b
 for e in E:
  u=HOST+'/'+e['object'];n=e['bytes'];sha=e['sha256'];h0={'Origin':ORIGIN}
  def common(h):return h.get('access-control-allow-origin')==ORIGIN and h.get('content-type')==e['contentType'] and h.get('x-asset-sha256')==sha and h.get('accept-ranges')=='bytes' and 'immutable' in h.get('cache-control','') and bool(h.get('etag'))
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
 allowed={HOST+'/'+e['object'] for e in E};allowed|={x+'?unknown=1' for x in list(allowed)}|{UNKNOWN,HOST+'/'}|{HOST+'/'+k for k in HELD}
 def go(url,method,headers,limit):
  need(url in allowed and method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers) and 0<=limit<=75209262)
  r=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Exact-120-Proof/1','Accept-Encoding':'identity',**headers})
  try:x=opener.open(r,timeout=20)
  except urllib.error.HTTPError as e:x=e
  with x:
   b=x.read(limit+1);need(len(b)<=limit);return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
if __name__=='__main__':
 try:
  mode=sys.argv[1];source=read('reader-onehundredtwenty.mjs',NEW);E=validate_source(source,read('reader-onehundredsixteen.mjs',OLD),read('receipt-face4-verified.json',RECEIPT),read('manifest-face4-private.json',MANIFEST));q=request((ROOT/'onehundredtwenty-release-request.json').read_bytes());m=helper()
  if mode=='validate-local':
   print(json.dumps(dict(source_sha256=NEW,assets=len(E),bytes=75209262,local_only=True,deploy=False)));sys.exit(0)
  need(re.fullmatch('[a-f0-9]{40}',EXPECTED_PARENT) and mode=='approved-reader-union' and os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
  match=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
  need(match is not None and token and not any(c.isspace()for c in token))
  base='https://api.cloudflare.com/client/v4/accounts/'+match.group(1)+'/workers/scripts/ojaegyu-visual-reader'
  need(m.state(base,token,OLD)==(OLD,'exact_ASSETS'))
  transport=transport_for(E,m.opener)
  pre=public_verify(E[:116],transport);need(len(pre)==1046)
  new_denied=[]
  for e in E[116:]:
   for method,h in [('GET',{}),('HEAD',{}),('GET',{'Range':'bytes=0-15'})]:
    st,hd,body=transport(HOST+'/'+e['object'],method,{'Origin':ORIGIN,**h},0);need(st==404 and not body and hd.get('cache-control')=='no-store');new_denied.append(dict(object=e['object'],method=method,range=bool(h),status=st,bytes=len(body)))
  held_pre=held_denied(transport);need(len(held_pre)==3 and len(new_denied)==12)
  print(json.dumps(dict(precheck_existing=116,precheck_new_denied=4,new_denial_checks=new_denied,held_precheck=held_pre,source_sha256=OLD)),flush=True)
  deploy(q,base,token,source,m.state,m.upload)
  print(json.dumps(dict(stage='worker_postcheck',source_sha256=NEW,binding_state='exact_ASSETS',game_release=False)),flush=True)
  post_transport=transport_for(E,m.opener);checks=public_verify(E[116:]+E[:116],post_transport);need(len(checks)==1082);held_post=held_denied(post_transport);need(len(held_post)==3)
  print(json.dumps(dict(public_checks=checks,held_postcheck=held_post,assets=120,new_assets=4,existing_assets=116,held_assets=1,game_release=False)))
 except Exception:
  print('Union stopped. If upload was attempted, inspect actual Worker state before retry. No automatic retry.',file=sys.stderr);sys.exit(1)
