"""Approved exact 38 recorded WAVs plus existing 41; Worker-only. Fail closed before one PUT."""
import hashlib,json,os,re,sys,importlib.util,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='ea969974d8294c61bdb099deca63834f289a7dcc92a31b8932e28031774debe7'
NEW='8d08129e878afe426dc31bd710d8038b5ea7f60a6bb8d13d7ff470dd9a02e20c'
HELPER='3ca9da8554ac5dbc5aceb55c0ad81f6e776b48b1aa764a7fc6928d629c516a7c'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
UNKNOWN=HOST+'/assets/'+'0'*64+'/audio/qa-not-released.wav'
EXPECTED_PARENT='67614a0a779367dbc1349e9019be6df9f69333f0'
RECEIPT='a6e99eb81cf87eb8964e2908e7b3b807d980bb907c95e74dd0d84c441e011e2f'
BINDING={'data_commit': 'af76897c76e5fbc9b485f9ec18b179105470570f', 'final_sha256': '51519a714c9beff50fedab6445b0ab193174855f122f46b0b95d94d5a419a9e3', 'manifest_sha256': '7dc08df330c9818d798967509d45659b29dc6a3c723928515484776a62c033c5', 'request_sha256': '7837a7a512b549a5380e93f24cec15ae94085cf987bb9d2171157512e54db963', 'run_id': '53130964439'}
def H(b):return hashlib.sha256(b).hexdigest()
def C(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def need(ok):
 if not ok:raise ValueError('union gate rejected')
def read(name,sha):
 b=(ROOT/name).read_bytes();need(H(b)==sha);return b
def rows(s):
 a=re.findall(rb'^const releaseAssets=Object.freeze\((\[.*?\])\);$',s,re.M);need(len(a)==1);return json.loads(a[0])
def validate_source(source,base,receipt):
 need(H(source)==NEW and H(base)==OLD and H(receipt)==RECEIPT)
 q=json.loads(receipt);need(C(q)==receipt and set(q)=={'kind','activated','publicRead','binding','assets'})
 need(q['kind']=='audio38-nonmusic-private' and q['activated'] is False and q['publicRead'] is False and q['binding']==BINDING)
 need(set(BINDING)=={'request_sha256','final_sha256','data_commit','run_id','manifest_sha256'} and BINDING['run_id']=='53130964439')
 for k in ('request_sha256','final_sha256','manifest_sha256'):need(re.fullmatch('[a-f0-9]{64}',BINDING[k]))
 need(re.fullmatch('[a-f0-9]{40}',BINDING['data_commit']))
 old=rows(base);all_entries=rows(source);add=all_entries[41:]
 need(all_entries[:41]==old and len(old)==41 and len(add)==38 and sum(e['bytes']for e in old)==30991342 and sum(e['bytes']for e in add)==9573506)
 need(set(q['assets'])=={e['logical']for e in add})
 for e in add:
  a=q['assets'][e['logical']];need(set(a)=={'object','bytes','sha256','contentType','cacheControl'} and a['cacheControl']=='private, no-store')
  need({k:v for k,v in a.items() if k!='cacheControl'}=={k:v for k,v in e.items() if k!='logical'})
  need(e['contentType']=='audio/wav' and re.fullmatch(r'(?:ship-sfx|magic-foley|environment-foley|monster-sfx)/[A-Za-z0-9_-]+\.wav',e['logical']))
 for e in all_entries:
  need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 16<e['bytes']<=32*1024*1024)
 need(len(all_entries)==len({e['logical']for e in all_entries})==len({e['object']for e in all_entries})==len({e['sha256']for e in all_entries})==79 and sum(e['bytes']for e in all_entries)==40564848)
 # Only the explicit allowlist and three reviewed WAV contract lines may differ.
 b=base.splitlines();a=source.splitlines();need(len(b)==len(a));changed=[(o,n)for o,n in zip(b,a)if o!=n]
 need(len(changed)==4 and [o.split(b'=',1)[0] for o,n in changed]==[b'const releaseAssets',b'const LOGICAL',b'const MIME',b'const validObject'])
 return all_entries
def request(raw):
 q=json.loads(raw);need(C(q)==raw)
 fixed=dict(operation='approved-recorded-audio38-reader-union',approved_public_read=True,deployment_scope='thirty-eight-exact-recorded-wavs-plus-existing-fortyone-no-game',expected_parent=EXPECTED_PARENT,previous_source_sha256=OLD,previous_binding_state='exact_ASSETS',source_sha256=NEW,actual_private_receipt_sha256=RECEIPT,stage_runs=['53130964439'],new_assets=38,new_bytes=9573506,existing_assets=41,total_assets=79,total_bytes=40564848)
 need(q==fixed and q['approved_public_read'] is True and all(type(q[k]) is int for k in ('new_assets','new_bytes','existing_assets','total_assets','total_bytes')) and re.fullmatch('[a-f0-9]{40}',EXPECTED_PARENT) and re.fullmatch('[a-f0-9]{64}',RECEIPT))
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
  need(url in allowed and method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers) and 0<=limit<=40564848)
  r=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Exact-Seventynine-Proof/1','Accept-Encoding':'identity',**headers})
  try:x=opener.open(r,timeout=20)
  except urllib.error.HTTPError as e:x=e
  with x:
   b=x.read(limit+1);need(len(b)<=limit);return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
if __name__=='__main__':
 try:
  mode=sys.argv[1];source=read('reader-seventynine.mjs',NEW);E=validate_source(source,read('reader-fortyone.mjs',OLD),read('receipt-audio38-verified.json',RECEIPT));q=request((ROOT/'seventynine-release-request.json').read_bytes());m=helper()
  if mode=='validate-local':
   print(json.dumps(dict(source_sha256=NEW,assets=len(E),bytes=40564848,local_only=True,deploy=False)));sys.exit(0)
  need(mode=='approved-reader-union' and os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
  match=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
  need(match is not None and token and not any(c.isspace()for c in token))
  base='https://api.cloudflare.com/client/v4/accounts/'+match.group(1)+'/workers/scripts/ojaegyu-visual-reader'
  need(m.state(base,token,OLD)==(OLD,'exact_ASSETS'))
  transport=transport_for(E,m.opener)
  pre=public_verify(E[:41],transport);need(len(pre)==371)
  for e in E[41:]:
   st,hd,body=transport(HOST+'/'+e['object'],'GET',{'Origin':ORIGIN},0);need(st==404 and not body)
  print(json.dumps(dict(precheck_existing=41,precheck_new_denied=38,source_sha256=OLD)),flush=True)
  deploy(q,base,token,source,m.state,m.upload)
  print(json.dumps(dict(stage='worker_postcheck',source_sha256=NEW,binding_state='exact_ASSETS',game_release=False)),flush=True)
  checks=public_verify(E,transport_for(E,m.opener));need(len(checks)==713);print(json.dumps(dict(public_checks=checks,assets=79,new_assets=38,existing_assets=41,game_release=False)))
 except Exception:
  print('Union stopped. If upload was attempted, inspect actual Worker state before retry. No automatic retry.',file=sys.stderr);sys.exit(1)
