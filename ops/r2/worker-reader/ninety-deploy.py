"""Approved exact shellgame visual atlas plus existing 89; Worker-only. Fail closed before one PUT."""
import hashlib,json,os,re,sys,importlib.util,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='bea58f7d5c01c7cd49d55b0a57676bd84eb87af75c16157516f4607a0403d0af'
NEW='6cebeb09fc842fe53d08bd2941e4af1b0bf0011f074ac0ca38c9766d1c2df50a'
HELPER='3ca9da8554ac5dbc5aceb55c0ad81f6e776b48b1aa764a7fc6928d629c516a7c'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
UNKNOWN=HOST+'/assets/'+'0'*64+'/hd1/qa-not-released.webp'
EXPECTED_PARENT='976758cf86eca7e0ae8ad241c8d5f20392cdce2e'
RECEIPT='a92a4ac084539f69823e4fdb80afca9e39ad827c8a35be9ba42c376aad5b01b7'
MANIFEST='c467e95872a51fdaef6351839dcf8f76ea5ef9e3a24e13d45194e04d3db7930e'
ALLOWLIST='9af0e79ee5d99380894c20390cd85253494d87f02a16f13e0949233da6a8860f'
ADDITIONS='cc3bd7374d299e0a9b0d9d6f9b1f3149f68469815a728cec64ffe4ffc039f310'
STAGE_RUN='53141034287'
STAGE_BASE='376c4519354062ef4a2ef4dfbe3d0175208950c2'
DATA='ca57b4be06ee290c3d3d38b9388255ce75775bc0'
BATCH='ui-shellgame-next-private-1016'
APPROVAL='6ba57134bdec40746f7039c34ea8d3cf6833a6aa6c74c6dd3db0d2f686d23408'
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
 q=json.loads(receipt);need(C(q)==receipt and set(q)=={'approval_sha256','assets','base','batch','data_commit'} and q['approval_sha256']==APPROVAL and q['base']==STAGE_BASE and q['batch']==BATCH and q['data_commit']==DATA)
 m=json.loads(manifest);need(C(m)==manifest and set(m)=={'batch','team','entries'} and m['batch']==BATCH and m['team']=='art' and len(m['entries'])==1)
 need(H(C(dict(enabled=True,batch=BATCH,base=STAGE_BASE,data_commit=DATA,team_manifest_sha256={'art':MANIFEST})))==APPROVAL)
 old=rows(base);all_entries=rows(source);add=all_entries[89:]
 need(all_entries[:89]==old and len(old)==89 and len(add)==1 and sum(e['bytes']for e in old)==48359110 and sum(e['bytes']for e in add)==1399942 and H(J(all_entries))==ALLOWLIST and H(J(add))==ADDITIONS)
 expected={'ui/minigame/shellgame.webp'};need(set(q['assets'])=={e['logical']for e in add}==expected)
 for e in add:
  a=q['assets'][e['logical']];need(set(a)=={'object','bytes','sha256'} and a=={k:e[k] for k in ('object','bytes','sha256')} and e['contentType']=='image/webp');p=m['entries'][0];need(p==dict(logical=e['logical'],local='art/shellgame.webp',bytes=e['bytes'],sha256=e['sha256']))
 for e in all_entries:
  need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 16<e['bytes']<=32*1024*1024)
 need(len(all_entries)==len({e['logical']for e in all_entries})==len({e['object']for e in all_entries})==len({e['sha256']for e in all_entries})==90 and sum(e['bytes']for e in all_entries)==49759052)
 b=base.splitlines();a=source.splitlines();need(len(b)==len(a));changed=[(o,n)for o,n in zip(b,a)if o!=n];need(len(changed)==1 and changed[0][0].startswith(b'const releaseAssets=') and changed[0][1].startswith(b'const releaseAssets='))
 return all_entries
def request(raw):
 q=json.loads(raw);need(C(q)==raw)
 fixed=dict(operation='approved-shellgame1-reader-union',approved_public_read=True,deployment_scope='one-exact-shellgame-atlas-plus-existing-eightynine-no-game',expected_parent=EXPECTED_PARENT,previous_source_sha256=OLD,previous_binding_state='exact_ASSETS',source_sha256=NEW,actual_private_receipt_sha256=RECEIPT,new_manifest_sha256=MANIFEST,allowlist_sha256=ALLOWLIST,stage_runs=[STAGE_RUN],new_assets=1,new_bytes=1399942,existing_assets=89,total_assets=90,total_bytes=49759052)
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
  need(url in allowed and method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers) and 0<=limit<=49759052)
  r=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Exact-Ninety-Proof/1','Accept-Encoding':'identity',**headers})
  try:x=opener.open(r,timeout=20)
  except urllib.error.HTTPError as e:x=e
  with x:
   b=x.read(limit+1);need(len(b)<=limit);return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
if __name__=='__main__':
 try:
  mode=sys.argv[1];source=read('reader-ninety.mjs',NEW);E=validate_source(source,read('reader-eightynine.mjs',OLD),read('receipt-shellgame-verified.json',RECEIPT),read('manifest-shellgame-private.json',MANIFEST));q=request((ROOT/'ninety-release-request.json').read_bytes());m=helper()
  if mode=='validate-local':
   print(json.dumps(dict(source_sha256=NEW,assets=len(E),bytes=49759052,local_only=True,deploy=False)));sys.exit(0)
  need(re.fullmatch('[a-f0-9]{40}',EXPECTED_PARENT) and mode=='approved-reader-union' and os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
  match=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
  need(match is not None and token and not any(c.isspace()for c in token))
  base='https://api.cloudflare.com/client/v4/accounts/'+match.group(1)+'/workers/scripts/ojaegyu-visual-reader'
  need(m.state(base,token,OLD)==(OLD,'exact_ASSETS'))
  transport=transport_for(E,m.opener)
  pre=public_verify(E[:89],transport);need(len(pre)==803)
  for e in E[89:]:
   st,hd,body=transport(HOST+'/'+e['object'],'GET',{'Origin':ORIGIN},0);need(st==404 and not body)
  print(json.dumps(dict(precheck_existing=89,precheck_new_denied=1,source_sha256=OLD)),flush=True)
  deploy(q,base,token,source,m.state,m.upload)
  print(json.dumps(dict(stage='worker_postcheck',source_sha256=NEW,binding_state='exact_ASSETS',game_release=False)),flush=True)
  checks=public_verify(E,transport_for(E,m.opener));need(len(checks)==812);print(json.dumps(dict(public_checks=checks,assets=90,new_assets=1,existing_assets=89,game_release=False)))
 except Exception:
  print('Union stopped. If upload was attempted, inspect actual Worker state before retry. No automatic retry.',file=sys.stderr);sys.exit(1)
