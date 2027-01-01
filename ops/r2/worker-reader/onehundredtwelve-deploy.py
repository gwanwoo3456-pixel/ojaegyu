"""Approved exact 22 mapped user WAVs plus existing 90; held2 remain private. Worker-only."""
import hashlib,json,os,re,sys,importlib.util,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='6cebeb09fc842fe53d08bd2941e4af1b0bf0011f074ac0ca38c9766d1c2df50a'
NEW='95e4fbba039a3bfb93d722b9e7a763956c02d8da49fa5e1176ad93cbffde63ae'
HELPER='3ca9da8554ac5dbc5aceb55c0ad81f6e776b48b1aa764a7fc6928d629c516a7c'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
UNKNOWN=HOST+'/assets/'+'0'*64+'/environment-foley/qa-not-released.wav'
EXPECTED_PARENT='a02ef2e25f3080fa2affa14591d8eb19057df1ff'
RECEIPT='be19bdc4886cf258d7324a371392097d869aac808dfff434f658bbdc552ecf58'
MANIFEST='cf966c90b5f5f7930398fef948c144b0c85550ce1ef940223feef53dd701ffaf'
ALLOWLIST='a454a388d005293ed55c3b93efc7f90bb5d9a08fc108b8ff168ddfcb7ce570ab'
ADDITIONS='d4d8b6936b05ad0deabcfe864143c7c0fed1dade6ce24361bd3ab4c9e3b44e78'
HOLD_SHA='4deb7d74e7127db41d4c98d3f7c006fbd423d5961e9074254131134da50d32a0'
STAGE_RUN='53143527714'
BINDING={'data_commit':'53adbe474b5254614b5300e8d73254fe16dd834f','final_sha256':'2dfe016c4763a4f6c3d81c67fdc7262098c2e1e2a8aa2ae2a0c7f0973249669c','manifest_sha256':'8e82b5bf57987b62eecd9f06d7f894413cf32a3f0ce2c35c493a6dedd8b14f4d','request_sha256':'8539d4c2f9608250b626ac8e5a76774cb619068bcd0b8650ebb94938fd1fd0b7','run_id':STAGE_RUN}
HELD=['assets/8785a736e8053a19b5b591785ad8b50aa101b03a850644c1c44730c211c33220/environment-foley/sword-draw.wav','assets/7c99747fa12f7822cc569a64917536eebbb6458e1faafccf3197828181743b99/environment-foley/rocks-debris-fall.wav']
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
 q=json.loads(receipt);need(C(q)==receipt and set(q)=={'kind','activated','publicRead','binding','assets'} and q['kind']=='audio24-nonmusic-private' and q['activated'] is False and q['publicRead'] is False and q['binding']==BINDING)
 m=json.loads(manifest);need(set(m)=={'enabled','receipt','entries','hold'} and m['enabled'] is False and m['receipt'] is None and len(m['entries'])==22 and len(m['hold'])==2)
 old=rows(base);all_entries=rows(source);add=all_entries[90:];hold=m['hold']
 need(all_entries[:90]==old and len(old)==90 and len(add)==22 and sum(e['bytes']for e in old)==49759052 and sum(e['bytes']for e in add)==4063452 and H(J(all_entries))==ALLOWLIST and H(J(add))==ADDITIONS and H(J(hold))==HOLD_SHA)
 need(add==[{k:e[k]for k in ('logical','object','sha256','bytes','contentType')}for e in m['entries']] and set(q['assets'])=={e['logical']for e in add+hold} and len(q['assets'])==24)
 need({e['object']for e in hold}==set(HELD) and sum(e['bytes']for e in hold)==821232 and not ({e['logical']for e in hold}&{e['logical']for e in all_entries}))
 for e in add+hold:
  a=q['assets'][e['logical']];need(set(a)=={'object','bytes','sha256','contentType','cacheControl'} and a['cacheControl']=='private, no-store' and {k:v for k,v in a.items()if k!='cacheControl'}=={k:e[k]for k in ('object','bytes','sha256','contentType')} and e['contentType']=='audio/wav' and re.fullmatch(r'(?:ship-sfx|environment-foley|monster-sfx)/[A-Za-z0-9_-]+\.wav',e['logical']))
 for e in all_entries:
  need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 16<e['bytes']<=32*1024*1024)
 need(len(all_entries)==len({e['logical']for e in all_entries})==len({e['object']for e in all_entries})==len({e['sha256']for e in all_entries})==112 and sum(e['bytes']for e in all_entries)==53822504)
 b=base.splitlines();a=source.splitlines();need(len(b)==len(a));changed=[(o,n)for o,n in zip(b,a)if o!=n];need(len(changed)==1 and changed[0][0].startswith(b'const releaseAssets=') and changed[0][1].startswith(b'const releaseAssets='))
 return all_entries
def request(raw):
 q=json.loads(raw);need(C(q)==raw)
 fixed=dict(operation='approved-mapped-audio22-reader-union',approved_public_read=True,deployment_scope='twenty-two-exact-mapped-user-wavs-plus-existing-ninety-held-two-private-no-game',expected_parent=EXPECTED_PARENT,previous_source_sha256=OLD,previous_binding_state='exact_ASSETS',source_sha256=NEW,actual_private_receipt_sha256=RECEIPT,mapped_manifest_sha256=MANIFEST,allowlist_sha256=ALLOWLIST,held_sha256=HOLD_SHA,stage_runs=[STAGE_RUN],new_assets=22,held_assets=2,new_bytes=4063452,existing_assets=90,total_assets=112,total_bytes=53822504)
 need(q==fixed and q['approved_public_read'] is True and all(type(q[k]) is int for k in ('new_assets','held_assets','new_bytes','existing_assets','total_assets','total_bytes')))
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
 allowed={HOST+'/'+e['object'] for e in E};allowed|={x+'?unknown=1' for x in list(allowed)}|{UNKNOWN,HOST+'/'}|{HOST+'/'+k for k in HELD}
 def go(url,method,headers,limit):
  need(url in allowed and method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers) and 0<=limit<=53822504)
  r=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Exact-112-Proof/1','Accept-Encoding':'identity',**headers})
  try:x=opener.open(r,timeout=20)
  except urllib.error.HTTPError as e:x=e
  with x:
   b=x.read(limit+1);need(len(b)<=limit);return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
if __name__=='__main__':
 try:
  mode=sys.argv[1];source=read('reader-onehundredtwelve.mjs',NEW);E=validate_source(source,read('reader-ninety.mjs',OLD),read('receipt-audio24-verified.json',RECEIPT),read('manifest-audio22-mapped.json',MANIFEST));q=request((ROOT/'onehundredtwelve-release-request.json').read_bytes());m=helper()
  if mode=='validate-local':
   print(json.dumps(dict(source_sha256=NEW,assets=len(E),bytes=53822504,local_only=True,deploy=False)));sys.exit(0)
  need(re.fullmatch('[a-f0-9]{40}',EXPECTED_PARENT) and mode=='approved-reader-union' and os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
  match=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
  need(match is not None and token and not any(c.isspace()for c in token))
  base='https://api.cloudflare.com/client/v4/accounts/'+match.group(1)+'/workers/scripts/ojaegyu-visual-reader'
  need(m.state(base,token,OLD)==(OLD,'exact_ASSETS'))
  transport=transport_for(E,m.opener)
  pre=public_verify(E[:90],transport);need(len(pre)==812)
  for e in E[90:]:
   st,hd,body=transport(HOST+'/'+e['object'],'GET',{'Origin':ORIGIN},0);need(st==404 and not body)
  held_pre=held_denied(transport);need(len(held_pre)==6)
  print(json.dumps(dict(precheck_existing=90,precheck_new_denied=22,held_precheck=held_pre,source_sha256=OLD)),flush=True)
  deploy(q,base,token,source,m.state,m.upload)
  print(json.dumps(dict(stage='worker_postcheck',source_sha256=NEW,binding_state='exact_ASSETS',game_release=False)),flush=True)
  post_transport=transport_for(E,m.opener);checks=public_verify(E,post_transport);need(len(checks)==1010);held_post=held_denied(post_transport);need(len(held_post)==6);print(json.dumps(dict(public_checks=checks,held_postcheck=held_post,assets=112,new_assets=22,existing_assets=90,held_assets=2,game_release=False)))
 except Exception:
  print('Union stopped. If upload was attempted, inspect actual Worker state before retry. No automatic retry.',file=sys.stderr);sys.exit(1)
