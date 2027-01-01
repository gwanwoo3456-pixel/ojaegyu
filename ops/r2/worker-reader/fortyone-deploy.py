"""Exact approved 25-NPC plus prior sixteen Worker-only union. No game deployment."""
import hashlib,json,os,re,sys,importlib.util,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='a321d8bb29d1f1140bf51e3f042256df588ecb802d5173f18c073ea04a39bc44'
NEW='ea969974d8294c61bdb099deca63834f289a7dcc92a31b8932e28031774debe7'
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
GROUPS=[{'path': 'receipt-hd-c34-20-verified.json', 'sha': '8c029bf4370dc6c1de1afac63d25f9cd1bf1e73a3be04c5022180be0bc5a8236', 'batch': 'hd-c34-20-next-private-1016', 'data_commit': 'd4c5cb8d351c6bfb2e0b1a57ecca8970ef75f548', 'base': '92c3a4e028fbd0df63be28f3d29a28a74344a4a7', 'approval_sha256': '649d261eb02324a11f6ef96fe3e9ca1da9df89047f92a0640e8b70c884ce4804', 'ids': [20], 'count': 5, 'bytes': 3648418}, {'path': 'receipt-hd-c34-23-verified.json', 'sha': 'd15bc0357342d28e4bbaea84254b691f5e881f77867340e9c99950763761076a', 'batch': 'hd-c34-23-next-private-1016', 'data_commit': '8a76947af1544839df59a94970c182de80ff86a2', 'base': '06cf05abf958218020a11d47bae11318afc8bd98', 'approval_sha256': '2e05e87885fdb5eaf2fa43ae29aeb99afd7e6eb123adf4f7fc57ee72cd4116d0', 'ids': [23], 'count': 5, 'bytes': 4227292}, {'path': 'receipt-hd-c34-24-25-verified.json', 'sha': '5a15aab246c08e1f3e16d69fa9892c811f438fcb7215c1c4e6b9c1ce9e053ef1', 'batch': 'hd-c34-24-25-next-private-1016', 'data_commit': '039728495d01cadfd95b649becf5ea6a9b6829eb', 'base': 'c399acd645df98aa55c4270d6c10c28fa41c9546', 'approval_sha256': 'dcc7a66aecff6e3461ff59de236a7d3684c2bd403860dcca966aea4b3bf91bd9', 'ids': [24, 25], 'count': 10, 'bytes': 8272292}, {'path': 'receipt-hd-c34-1-verified.json', 'sha': '35ef8f250587b427232cf207feadbcff369a4530e70a8ab21e004e760ed2761d', 'batch': 'hd-c34-1-next-private-1016', 'data_commit': '0258515a1dbe68e4783e51648b5d2d8c399811f3', 'base': 'feee909371651e7aeced0967f1e0cc02096b4068', 'approval_sha256': '312d80fea6ef8745bbe710289c7da2823d313649cf3284cacc9bf96621072bb2', 'ids': [1], 'count': 5, 'bytes': 3464806}]
EXPECTED_PARENT='9bc6280dfdbb4cae01241014a6614ed77bf4145e'
OLD_NAMES= NAMES | NEXT_NAMES | {'ui/action149/choice-ochre.webp'}
def validate_source(source,base,pilot,npc,next_receipt,new_receipts):
 need(H(source)==NEW and H(base)==OLD and H(pilot)==PILOT and H(npc)==NPC and H(next_receipt)==NEXT)
 A=json.loads(pilot);B=json.loads(npc);D=json.loads(next_receipt)
 need(set(A['assets'])=={'ui/action149/choice-ochre.webp'} and set(B['assets'])==NAMES and B['batch']=='hd-c34-19-21-first-private-1015' and B['data_commit']=='bf1cfab40c418c3dbf589ad3c91fb8d4dd5757e5')
 need(set(D['assets'])==NEXT_NAMES and D['batch']=='hd-c34-22-next-private-1015' and D['data_commit']=='8210b9d4015dbe0e9660a3a341463a32cbee5f1d')
 old=entries(A)+entries(B)+entries(D)
 need(len(old)==16 and set(e['logical'] for e in old)==OLD_NAMES and sum(e['bytes']for e in old)==11378534)
 need(len(new_receipts)==len(GROUPS));add=[]
 for raw,g in zip(new_receipts,GROUPS):
  need(H(raw)==g['sha']);q=json.loads(raw);need(C(q)==raw)
  for k in ('batch','data_commit','base','approval_sha256'):need(q[k]==g[k])
  names={'hd1/c34_'+str(i)+'_'+k+'.webp' for i in g['ids']for k in ('act','face','life','walk1','walk2')}
  need(set(q['assets'])==names and len(q['assets'])==g['count'] and sum(e['bytes']for e in q['assets'].values())==g['bytes'])
  add+=entries(q)
 E=old+add;need(len(add)==25 and sum(e['bytes']for e in add)==19612808 and len(E)==len({e['logical']for e in E})==len({e['object']for e in E})==len({e['sha256']for e in E})==41 and sum(e['bytes']for e in E)==30991342)
 for e in E:need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 0<e['bytes']<=32*1024*1024 and e['logical'].endswith('.webp'))
 a=re.findall(rb'^const releaseAssets=.*$',base,re.M);need(len(a)==1 and a[0]==('const releaseAssets=Object.freeze('+json.dumps(old,separators=(',',':'))+');').encode())
 line=('const releaseAssets=Object.freeze('+json.dumps(E,separators=(',',':'))+');').encode();need(source==base.replace(a[0],line,1))
 return E
def request(raw):
 q=json.loads(raw);need(C(q)==raw)
 fixed=dict(operation='approved-npc-25-reader-union',approved_public_read=True,deployment_scope='twenty-five-exact-npc-webps-plus-existing-sixteen-no-game',expected_parent=EXPECTED_PARENT,previous_source_sha256=OLD,previous_binding_state='exact_ASSETS',source_sha256=NEW,pilot_receipt_sha256=PILOT,npc_receipt_sha256=NPC,next_receipt_sha256=NEXT,new_receipt_sha256=[g['sha']for g in GROUPS],stage_runs=['53119998762','53122019849','53121062739','53125214727'],new_assets=25,new_bytes=19612808,existing_assets=16,total_assets=41,total_bytes=30991342)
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
  need(url in allowed and method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers) and 0<=limit<=30991342)
  r=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Exact-Fortyone-Proof/1','Accept-Encoding':'identity',**headers})
  try:x=opener.open(r,timeout=20)
  except urllib.error.HTTPError as e:x=e
  with x:
   b=x.read(limit+1);need(len(b)<=limit);return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
if __name__=='__main__':
 try:
  mode=sys.argv[1];source=read('reader-fortyone.mjs',NEW);E=validate_source(source,read('reader-sixteen.mjs',OLD),read('receipt-reconstructed-verified.json',PILOT),read('receipt-hd-10-verified.json',NPC),read('receipt-hd-c34-22-5-verified.json',NEXT),[read(g['path'],g['sha'])for g in GROUPS]);q=request((ROOT/'fortyone-release-request.json').read_bytes());m=helper()
  if mode=='validate-local':
   print(json.dumps(dict(source_sha256=NEW,assets=len(E),bytes=30991342,local_only=True,deploy=False)));sys.exit(0)
  need(mode=='approved-reader-union' and os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
  match=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
  need(match is not None and token and not any(c.isspace()for c in token))
  base='https://api.cloudflare.com/client/v4/accounts/'+match.group(1)+'/workers/scripts/ojaegyu-visual-reader'
  need(m.state(base,token,OLD)==(OLD,'exact_ASSETS'))
  transport=transport_for(E,m.opener)
  pre=public_verify(E[:16],transport);need(len(pre)==146)
  for e in E[16:]:
   st,hd,body=transport(HOST+'/'+e['object'],'GET',{'Origin':ORIGIN},0);need(st==404 and not body)
  print(json.dumps(dict(precheck_existing=16,precheck_new_denied=25,source_sha256=OLD)),flush=True)
  deploy(q,base,token,source,m.state,m.upload)
  print(json.dumps(dict(stage='worker_postcheck',source_sha256=NEW,binding_state='exact_ASSETS',game_release=False)),flush=True)
  checks=public_verify(E,transport_for(E,m.opener));need(len(checks)==371);print(json.dumps(dict(public_checks=checks,assets=41,new_assets=25,existing_assets=16,game_release=False)))
 except Exception:
  print('Union stopped. If upload was attempted, inspect actual Worker state before retry. No automatic retry.',file=sys.stderr);sys.exit(1)
