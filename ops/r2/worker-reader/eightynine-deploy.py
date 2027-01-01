"""Approved exact 10 NPC WebPs plus existing 79; Worker-only. Fail closed before one PUT."""
import hashlib,json,os,re,sys,importlib.util,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='8d08129e878afe426dc31bd710d8038b5ea7f60a6bb8d13d7ff470dd9a02e20c'
NEW='bea58f7d5c01c7cd49d55b0a57676bd84eb87af75c16157516f4607a0403d0af'
HELPER='3ca9da8554ac5dbc5aceb55c0ad81f6e776b48b1aa764a7fc6928d629c516a7c'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
UNKNOWN=HOST+'/assets/'+'0'*64+'/hd1/qa-not-released.webp'
EXPECTED_PARENT='7c023e38e6b2f034af64ecc96acb41f45f23a424'
RECEIPT='f626f091075428f582eb6c4ef6ebceeb4b7770d2f12e030842635a337fbdc1fc'
MANIFEST='c62507854a8e748a0c6b926110264135ba1c959809db2f63265a35ff91d1e14c'
ALLOWLIST='c618e3228e5c68b1d5666dc352e289bf0124a864714cad29770e5a0639eb94c4'
ADDITIONS='c2c8c853aa4b97294d99193376b729f8a43a5a4ddc11b0f3b5ed504d175b4b9e'
STAGE_RUN='53135434852'
STAGE_COMMIT='392681fa177243470241fff72740536fe9fa7cdf'
STAGE_FINAL='d049c2f8fcb808d136b09e7ef389d1df0ab5215231f2bd17e2aed2f47303d2c5'
STAGE_BASE='52c04df0210865bd47705c57c26354fbc23a2070'
DATA='869ebb9a2f06c6df4df1ca589d1ae313bff96266'
BATCH='hd-c34-8-9-next-private-1016'
APPROVAL='5bb3d0a8644e74861c73fdca51dd9fd31c7da52b6ed5a728889ead472f1a95f3'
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
 q=json.loads(receipt);m=json.loads(manifest)
 need(C(q)==receipt and set(q)=={'approval_sha256','assets','base','batch','data_commit'} and q['approval_sha256']==APPROVAL and q['base']==STAGE_BASE and q['batch']==BATCH and q['data_commit']==DATA)
 a=dict(enabled=True,batch=BATCH,base=STAGE_BASE,data_commit=DATA,team_manifest_sha256={'npc':MANIFEST});need(H(C(a))==APPROVAL)
 need(C(m)==manifest and set(m)=={'batch','team','entries'} and m['batch']==BATCH and m['team']=='npc')
 old=rows(base);all_entries=rows(source);add=all_entries[79:]
 need(all_entries[:79]==old and len(old)==79 and len(add)==10 and sum(e['bytes']for e in old)==40564848 and sum(e['bytes']for e in add)==7794262 and H(J(all_entries))==ALLOWLIST and H(J(add))==ADDITIONS)
 expected={f'hd1/{i}_{k}.webp' for i in ('c34_8','c34_9') for k in ('act','face','life','walk1','walk2')}
 need(set(q['assets'])=={e['logical']for e in add}==expected and len(m['entries'])==10 and {e['logical']for e in m['entries']}==expected)
 for e in add:
  a=q['assets'][e['logical']];p=next(x for x in m['entries'] if x['logical']==e['logical'])
  need(set(a)=={'object','bytes','sha256'} and a=={k:e[k] for k in ('object','bytes','sha256')} and e['contentType']=='image/webp')
  need(set(p)=={'logical','local','sha256','bytes'} and p['local']=='npc/'+e['logical'][4:] and p['sha256']==e['sha256'] and p['bytes']==e['bytes'])
 for e in all_entries:
  need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 16<e['bytes']<=32*1024*1024)
 need(len(all_entries)==len({e['logical']for e in all_entries})==len({e['object']for e in all_entries})==len({e['sha256']for e in all_entries})==89 and sum(e['bytes']for e in all_entries)==48359110)
 b=base.splitlines();a=source.splitlines();need(len(b)==len(a));changed=[(o,n)for o,n in zip(b,a)if o!=n];need(len(changed)==1 and changed[0][0].startswith(b'const releaseAssets=') and changed[0][1].startswith(b'const releaseAssets='))
 return all_entries
def request(raw):
 q=json.loads(raw);need(C(q)==raw)
 fixed=dict(operation='approved-npc10-reader-union',approved_public_read=True,deployment_scope='ten-exact-c34-8-c34-9-webps-plus-existing-seventynine-no-game',expected_parent=EXPECTED_PARENT,previous_source_sha256=OLD,previous_binding_state='exact_ASSETS',source_sha256=NEW,actual_private_receipt_sha256=RECEIPT,new_manifest_sha256=MANIFEST,allowlist_sha256=ALLOWLIST,stage_runs=[STAGE_RUN],private_stage_final=STAGE_FINAL,private_stage_commit=STAGE_COMMIT,new_assets=10,new_bytes=7794262,existing_assets=79,total_assets=89,total_bytes=48359110)
 need(q==fixed and q['approved_public_read'] is True and all(type(q[k]) is int for k in ('new_assets','new_bytes','existing_assets','total_assets','total_bytes')))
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
 allowed={HOST+'/'+e['object'] for e in E};allowed|={x+'?unknown=1' for x in list(allowed)}|{UNKNOWN,HOST+'/'}
 def go(url,method,headers,limit):
  need(url in allowed and method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers) and 0<=limit<=48359110)
  r=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Exact-Eightynine-Proof/1','Accept-Encoding':'identity',**headers})
  try:x=opener.open(r,timeout=20)
  except urllib.error.HTTPError as e:x=e
  with x:
   b=x.read(limit+1);need(len(b)<=limit);return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
if __name__=='__main__':
 try:
  mode=sys.argv[1];source=read('reader-eightynine.mjs',NEW);E=validate_source(source,read('reader-seventynine.mjs',OLD),read('receipt-c34-8-9-verified.json',RECEIPT),read('manifest-c34-8-9-private.json',MANIFEST));q=request((ROOT/'eightynine-release-request.json').read_bytes());m=helper()
  if mode=='validate-local':
   print(json.dumps(dict(source_sha256=NEW,assets=len(E),bytes=48359110,local_only=True,deploy=False)));sys.exit(0)
  need(mode=='approved-reader-union' and os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
  match=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
  need(match is not None and token and not any(c.isspace()for c in token))
  base='https://api.cloudflare.com/client/v4/accounts/'+match.group(1)+'/workers/scripts/ojaegyu-visual-reader'
  need(m.state(base,token,OLD)==(OLD,'exact_ASSETS'))
  transport=transport_for(E,m.opener)
  pre=public_verify(E[:79],transport);need(len(pre)==713)
  for e in E[79:]:
   st,hd,body=transport(HOST+'/'+e['object'],'GET',{'Origin':ORIGIN},0);need(st==404 and not body)
  print(json.dumps(dict(precheck_existing=79,precheck_new_denied=10,source_sha256=OLD)),flush=True)
  deploy(q,base,token,source,m.state,m.upload)
  print(json.dumps(dict(stage='worker_postcheck',source_sha256=NEW,binding_state='exact_ASSETS',game_release=False)),flush=True)
  checks=public_verify(E,transport_for(E,m.opener));need(len(checks)==803);print(json.dumps(dict(public_checks=checks,assets=89,new_assets=10,existing_assets=79,game_release=False)))
 except Exception:
  print('Union stopped. If upload was attempted, inspect actual Worker state before retry. No automatic retry.',file=sys.stderr);sys.exit(1)
