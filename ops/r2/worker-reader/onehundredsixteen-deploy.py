"""Approved exact three silent cutscene MP4 and sword-draw WAV plus existing 112; rock remains private. Worker-only."""
import hashlib,json,os,re,sys,importlib.util,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD='95e4fbba039a3bfb93d722b9e7a763956c02d8da49fa5e1176ad93cbffde63ae'
NEW='f261d00e372fc89467b9d356657ae5f382d4d04ffc879b9e691317b131f833a6'
HELPER='3ca9da8554ac5dbc5aceb55c0ad81f6e776b48b1aa764a7fc6928d629c516a7c'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
UNKNOWN=HOST+'/assets/'+'0'*64+'/event-film/qa-not-released.mp4'
EXPECTED_PARENT='c17b1e6d3effd9bd350e2117a2fcd6a0e9d323e9'
VIDEO_RECEIPT='4f6bc137566b3e7d1f869c3c7b55bcd54467ce49b1d240961f0120b13df25df1'
VIDEO_MANIFEST='8016ec8788cbe8d251141264c2fb65034e5b905d772d018e2f9fd6e03622d6ed'
AUDIO_RECEIPT='be19bdc4886cf258d7324a371392097d869aac808dfff434f658bbdc552ecf58'
ALLOWLIST='e1bbfd1841b4d3848bb961b0ba02a4b0c26bb34220b7bccf007f06be39002f8a'
ADDITIONS='04290b386bd32fb496a6187c27b3c460172adaacbdb995ee7f8a008585b957ae'
VIDEO_BINDING={"data_commit":"b7670a63c74d98d1df7f912cdaf5e3097a52fe4b","final_sha256":"0b6ae48e111a5b81c87b2f922b0c2f881c41a53a5ee1cc1fce21e4165c13d159","manifest_sha256":"8016ec8788cbe8d251141264c2fb65034e5b905d772d018e2f9fd6e03622d6ed","request_sha256":"bdc192a8703d7be72047f1e01a273e79ff0ef1467c400da75d451770fea2bc0e","run_id":"53151155748"}
AUDIO_BINDING={'data_commit':'53adbe474b5254614b5300e8d73254fe16dd834f','final_sha256':'2dfe016c4763a4f6c3d81c67fdc7262098c2e1e2a8aa2ae2a0c7f0973249669c','manifest_sha256':'8e82b5bf57987b62eecd9f06d7f894413cf32a3f0ce2c35c493a6dedd8b14f4d','request_sha256':'8539d4c2f9608250b626ac8e5a76774cb619068bcd0b8650ebb94938fd1fd0b7','run_id':'53143527714'}
SWORD='environment-foley/sword-draw.wav'
ROCK='environment-foley/rocks-debris-fall.wav'
HELD=['assets/7c99747fa12f7822cc569a64917536eebbb6458e1faafccf3197828181743b99/'+ROCK]
def H(b):return hashlib.sha256(b).hexdigest()
def C(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def need(ok):
 if not ok:raise ValueError('union gate rejected')
def read(name,sha):
 b=(ROOT/name).read_bytes();need(H(b)==sha);return b
def rows(s):
 a=re.findall(rb'^const releaseAssets=Object.freeze\((\[.*?\])\);$',s,re.M);need(len(a)==1);return json.loads(a[0])
def J(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()
def validate_source(source,base,vreceipt,manifest,areceipt):
 need(H(source)==NEW and H(base)==OLD and H(vreceipt)==VIDEO_RECEIPT and H(manifest)==VIDEO_MANIFEST and H(areceipt)==AUDIO_RECEIPT)
 def receipt(raw,kind,binding,count):
  q=json.loads(raw);need(C(q)==raw and set(q)=={'kind','activated','publicRead','binding','assets'} and q['kind']==kind and q['activated'] is False and q['publicRead'] is False and q['binding']==binding and len(q['assets'])==count)
  return q['assets']
 v=receipt(vreceipt,'video3-silent-private',VIDEO_BINDING,3);a=receipt(areceipt,'audio24-nonmusic-private',AUDIO_BINDING,24)
 m=json.loads(manifest);need(C(m)==manifest and set(m)=={'enabled','entries','scope'} and m['enabled'] is False and m['scope']=='OWNER_APPROVED_F01_F21_EXACT_VIDEO3_PRIVATE_STAGE_ONLY' and len(m['entries'])==3)
 old=rows(base);all_entries=rows(source);add=all_entries[112:];need(all_entries[:112]==old and len(old)==112 and len(add)==4 and sum(e['bytes']for e in old)==53822504 and sum(e['bytes']for e in add)==16954574 and H(J(all_entries))==ALLOWLIST and H(J(add))==ADDITIONS)
 def asset(q,e,mime):
  need(set(q)=={'object','bytes','sha256','contentType','cacheControl'} and q['cacheControl']=='private, no-store' and q['contentType']==mime and {k:v for k,v in q.items()if k!='cacheControl'}=={k:e[k]for k in ('object','bytes','sha256','contentType')})
 sources=[]
 for e in m['entries']:
  need(set(e)=={'approval','audioStreams','bytes','codec','contentType','fps','frames','height','logical','sha256','width'} and e['codec']=='h264' and e['audioStreams']==0 and e['fps']==24 and e['frames']==145 and e['width']==1920 and e['height']==1080 and e['contentType']=='video/mp4')
  z=dict(logical=e['logical'],object='assets/'+e['sha256']+'/'+e['logical'],sha256=e['sha256'],bytes=e['bytes'],contentType=e['contentType'])
  asset(v[e['logical']],z,'video/mp4');sources.append(z)
 need(set(v)=={e['logical']for e in sources} and add[:3]==sources and sum(e['bytes']for e in sources)==16747258)
 need(add[3]['logical']==SWORD and add[3]['sha256']=='8785a736e8053a19b5b591785ad8b50aa101b03a850644c1c44730c211c33220' and add[3]['bytes']==207316)
 asset(a[SWORD],add[3],'audio/wav')
 need(a[ROCK]['object']==HELD[0] and a[ROCK]['bytes']==613916 and a[ROCK]['sha256']=='7c99747fa12f7822cc569a64917536eebbb6458e1faafccf3197828181743b99' and a[ROCK]['contentType']=='audio/wav' and a[ROCK]['cacheControl']=='private, no-store' and ROCK not in {e['logical']for e in all_entries})
 for e in all_entries:
  need(e['object']=='assets/'+e['sha256']+'/'+e['logical'] and re.fullmatch('[a-f0-9]{64}',e['sha256']) and type(e['bytes']) is int and 16<e['bytes']<=32*1024*1024)
 need(len(all_entries)==len({e['logical']for e in all_entries})==len({e['object']for e in all_entries})==len({e['sha256']for e in all_entries})==116 and sum(e['bytes']for e in all_entries)==70777078)
 need(source.replace(J(all_entries),J(old),1)==base)
 return all_entries
def request(raw):
 q=json.loads(raw);need(C(q)==raw)
 fixed=dict(operation='approved-video3-sword1-reader-union',approved_public_read=True,deployment_scope='three-silent-exact-video-and-one-sword-wav-existing-112-rock-private-no-game',expected_parent=EXPECTED_PARENT,previous_source_sha256=OLD,previous_binding_state='exact_ASSETS',source_sha256=NEW,actual_video_private_receipt_sha256=VIDEO_RECEIPT,video_manifest_sha256=VIDEO_MANIFEST,actual_audio_private_receipt_sha256=AUDIO_RECEIPT,allowlist_sha256=ALLOWLIST,additions_sha256=ADDITIONS,stage_runs=[VIDEO_BINDING['run_id'],AUDIO_BINDING['run_id']],new_assets=4,held_assets=1,new_bytes=16954574,existing_assets=112,total_assets=116,total_bytes=70777078)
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
  need(url in allowed and method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers) and 0<=limit<=70777078)
  r=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Exact-116-Proof/1','Accept-Encoding':'identity',**headers})
  try:x=opener.open(r,timeout=20)
  except urllib.error.HTTPError as e:x=e
  with x:
   b=x.read(limit+1);need(len(b)<=limit);return x.code,{k.lower():v for k,v in x.headers.items()},b
 return go
if __name__=='__main__':
 try:
  mode=sys.argv[1];source=read('reader-onehundredsixteen.mjs',NEW);E=validate_source(source,read('reader-onehundredtwelve.mjs',OLD),read('receipt-video3-verified.json',VIDEO_RECEIPT),read('manifest-video3-private.json',VIDEO_MANIFEST),read('receipt-audio24-verified.json',AUDIO_RECEIPT));q=request((ROOT/'onehundredsixteen-release-request.json').read_bytes());m=helper()
  if mode=='validate-local':
   print(json.dumps(dict(source_sha256=NEW,assets=len(E),bytes=70777078,local_only=True,deploy=False)));sys.exit(0)
  need(re.fullmatch('[a-f0-9]{40}',EXPECTED_PARENT) and mode=='approved-reader-union' and os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
  token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
  match=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
  need(match is not None and token and not any(c.isspace()for c in token))
  base='https://api.cloudflare.com/client/v4/accounts/'+match.group(1)+'/workers/scripts/ojaegyu-visual-reader'
  need(m.state(base,token,OLD)==(OLD,'exact_ASSETS'))
  transport=transport_for(E,m.opener)
  pre=public_verify(E[:112],transport);need(len(pre)==1010)
  new_denied=[]
  for e in E[112:]:
   for method,h in [('GET',{}),('HEAD',{}),('GET',{'Range':'bytes=0-15'})]:
    st,hd,body=transport(HOST+'/'+e['object'],method,{'Origin':ORIGIN,**h},0);need(st==404 and not body and hd.get('cache-control')=='no-store');new_denied.append(dict(object=e['object'],method=method,range=bool(h),status=st,bytes=len(body)))
  held_pre=held_denied(transport);need(len(held_pre)==3 and len(new_denied)==12)
  print(json.dumps(dict(precheck_existing=112,precheck_new_denied=4,new_denial_checks=new_denied,held_precheck=held_pre,source_sha256=OLD)),flush=True)
  deploy(q,base,token,source,m.state,m.upload)
  print(json.dumps(dict(stage='worker_postcheck',source_sha256=NEW,binding_state='exact_ASSETS',game_release=False)),flush=True)
  post_transport=transport_for(E,m.opener);checks=public_verify(E,post_transport);need(len(checks)==1046);held_post=held_denied(post_transport);need(len(held_post)==3)
  print(json.dumps(dict(public_checks=checks,held_postcheck=held_post,assets=116,new_assets=4,existing_assets=112,held_assets=1,game_release=False)))
 except Exception:
  print('Union stopped. If upload was attempted, inspect actual Worker state before retry. No automatic retry.',file=sys.stderr);sys.exit(1)
