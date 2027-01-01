import hashlib,json,os,re,sys,socket,subprocess,urllib.request,urllib.error
from email import policy
from email.parser import BytesParser
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):return None
opener=urllib.request.build_opener(NoRedirect)
JS={'application/javascript','text/javascript','application/javascript+module','text/javascript+module','application/x-javascript'}
SAFE=JS|{'application/octet-stream','text/plain'}
def content_enum(value):
    key=value.split(';',1)[0].strip().lower()
    if key in JS:return 'javascript'
    if key.startswith('multipart/'):return 'multipart'
    if key=='application/json' or key.endswith('+json'):return 'json'
    if key=='application/octet-stream':return 'octet-stream'
    if key=='text/plain':return 'plain-text'
    if key=='text/html':return 'html'
    return 'missing' if not key else 'other'
def get(base,suffix,token,stage):
    rec={'stage':stage,'http_status':None,'content_type':'not_received','shape':'not_parsed'}
    if suffix not in ('','/settings'):return rec,None,'invalid_internal_path'
    req=urllib.request.Request(base+suffix,method='GET',headers={'Authorization':'Bearer '+token,'User-Agent':'Ojaegyu-Worker-Corrected-Inspect/1','Accept-Encoding':'identity'})
    try:
        with opener.open(req,timeout=20) as response:
            rec['http_status']=response.status;typ=response.headers.get('Content-Type','')
            rec['content_type']=content_enum(typ)
            if response.status!=200:return rec,None,'unexpected_status'
            data=response.read(1048577)
            if len(data)>1048576:return rec,None,'oversized_response'
            return rec,(typ,data),None
    except urllib.error.HTTPError as e:
        rec['http_status']=e.code;rec['content_type']=content_enum(e.headers.get('Content-Type','') if e.headers else '')
        e.close();return rec,None,'http_error'
    except (TimeoutError,socket.timeout):return rec,None,'timeout'
    except urllib.error.URLError:return rec,None,'transport_error'
    except Exception:return rec,None,'request_error'
def verified_source(typ,data,rec,expected=None):
    if not data:return None,'empty'
    outer=content_enum(typ)
    if outer=='multipart':
        try:
            msg=BytesParser(policy=policy.default).parsebytes(('Content-Type: '+typ+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+data)
            if msg.defects or not msg.is_multipart():return None,'multipart_invalid'
            parts=list(msg.iter_parts())
            if len(parts)!=1:return None,'multipart_zero_or_multiple'
            part=parts[0]
            if part.defects or part.is_multipart():return None,'multipart_invalid'
            # Disallow metadata/data parts, even if labeled text/plain/octet-stream.
            n=(part.get_param('name',header='content-disposition') or '').lower()
            f=(part.get_filename() or '').lower()
            if n in ('metadata','metadata.json') or f in ('metadata','metadata.json') or f.endswith(('.json','.html','.htm','.wasm','.map')):return None,'multipart_metadata_or_non_source'
            # A missing MIME header is the exact observed Cloudflare response.
            # Only absence (not present empty/malformed type) gets the narrow exception.
            # Remaining strict UTF8, Worker shape and syntax gates are mandatory.
            missing_mime=part.get('Content-Type') is None
            mt='' if missing_mime else part.get_content_type().lower()
            rec['part_content_type']=content_enum(mt)
            if not missing_mime and (not str(part.get('Content-Type')).strip() or mt not in SAFE):return None,'multipart_unsupported_part_type'
            raw=part.get_payload(decode=True)
            if part.defects or not isinstance(raw,bytes) or not raw:return None,'multipart_empty_or_invalid'
            shape='multipart_single_verified_source'
        except Exception:return None,'multipart_invalid'
    else:
        mt=typ.split(';',1)[0].strip().lower()
        if mt not in SAFE:return None,'unsupported_response_type'
        raw=data;shape='single_verified_source'
    try:txt=raw.decode('utf-8-sig',errors='strict')
    except UnicodeError:return None,'invalid_utf8'
    if not txt.strip() or any(ord(c)<32 and c not in '\t\n\r' or 127<=ord(c)<=159 for c in txt):return None,'empty_or_binary_control'
    if txt.lstrip().startswith(('<','{','[')):return None,'html_json_or_metadata'
    # This is only the owner-created plain Worker module or legacy fetch handler.
    # Require actual Worker-shaped tokens and JS syntax; unknown shapes are HOLD.
    lead=txt.lstrip()
    while lead.startswith(("//","/*")):
        if lead.startswith("//"):
            j=lead.find("\n")
            if j<0:return None,'unrecognized_worker_source'
            lead=lead[j+1:].lstrip()
        else:
            j=lead.find("*/",2)
            if j<0:return None,'unrecognized_worker_source'
            lead=lead[j+2:].lstrip()
    module=bool(re.match(r'export\s+default\s*\{',lead) and re.search(r'\bfetch\s*(?:\(|:)',lead))
    legacy=bool(re.match(r'addEventListener\s*\(\s*[\'"]fetch[\'"]',lead))
    known=expected is not None and hashlib.sha256(raw).hexdigest()==expected
    if expected is not None and not known:return None,'source_hash_mismatch'
    if not (module or legacy or known):return None,'unrecognized_worker_source'
    # Syntax parse only, never execute/download/import the source. stdin, no raw
    # code in argv/files/logs; suppress parse diagnostics (may contain source).
    try:
        result=subprocess.run(['node','--input-type=module','--check'],input=raw,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10,check=False,env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'LANG':'C'})
        if result.returncode!=0:return None,'javascript_syntax_invalid'
    except Exception:return None,'javascript_syntax_unavailable'
    rec['worker_shape']='exact_pinned_source' if known else 'module_fetch' if module else 'legacy_fetch'
    return raw,shape
def settings_shape(typ,data):
    if content_enum(typ)!='json':return 'unsupported_response_type'
    try:v=json.loads(data)
    except Exception:return 'invalid_json'
    if not isinstance(v,dict) or v.get('success') is not True or not isinstance(v.get('result'),dict):return 'unexpected_envelope'
    bs=v['result'].get('bindings')
    if not isinstance(bs,list):return 'bindings_missing_or_invalid'
    if not bs:return 'bindings_empty'
    if len(bs)!=1 or not isinstance(bs[0],dict):return 'unexpected_bindings'
    b=bs[0]
    return 'bindings_exact_ASSETS' if b.get('name')=='ASSETS' and b.get('type')=='r2_bucket' and b.get('bucket_name')=='ojaegyu-assets' and not b.get('jurisdiction') else 'unexpected_bindings'

# Exact owner-approved one public pilot; actual prior inspection proof pinned below.
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NAME='ojaegyu-visual-reader';BUCKET='ojaegyu-assets'
HOST='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev'
ORIGIN='https://gwanwoo3456-pixel.github.io'
SOURCE_SHA='d2a9603913a137fa1cd9a378e3af1a86f355c1322fef055515689daaef32dc70'
BASE_SOURCE_SHA='e907977c1d4b41ce26aa63480931dc110cbd50f0b85b396187db19d6ffe5cba1'
RECEIPT_SHA='f481351a06c1a5dde6d87d790fd42de65635f1a5380d0769dc82ffd95c1beb13'
ASSET_SHA='49b072434d97d44158586f5e720f5454b0cc8944fd3c7cc9391d142ea58d55e1';SIZE=23690
LOGICAL='ui/action149/choice-ochre.webp';KEY='assets/'+ASSET_SHA+'/'+LOGICAL
EXPECTED_PARENT='01746520a9503ce4beed36f79e5e392f6d01ba39'
EXPECTED_PREV='ae89ea004b0daef8d8334bf043e52d5277a7ff5d3884b07951f56063ba38888f'
EXPECTED_INSPECTION='53109007965'
META={'main_module':'reader-one-pilot.mjs','compatibility_date':'2026-12-31','bindings':[{'name':'ASSETS','type':'r2_bucket','bucket_name':BUCKET}]}
def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok):
    if not ok:raise ValueError('precondition failed')
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def validate_source(source,receipt,base_source):
    require(sha(source)==SOURCE_SHA and sha(receipt)==RECEIPT_SHA and sha(base_source)==BASE_SOURCE_SHA)
    a=json.loads(receipt)['assets'];require(a=={LOGICAL:{'bytes':SIZE,'object':KEY,'sha256':ASSET_SHA}})
    expected=base_source.replace(b'const releaseAssets=Object.freeze([]);',('const releaseAssets=Object.freeze('+json.dumps([{'logical':LOGICAL,**a[LOGICAL],'contentType':'image/webp'}],separators=(',',':'))+');').encode())
    require(source==expected)
def request_validate(raw):
    # No final deploy request can be generated until root receives and reviews actual prior hash.
    q=json.loads(raw);require(canon(q)==raw)
    required={'operation','expected_parent','source_sha256','receipt_sha256','approved_public_read','logical','object_sha256','previous_code_sha256','previous_binding_state','inspection_run','deployment_scope'}
    require(set(q)==required and q['operation']=='approved-one-pilot' and q['approved_public_read'] is True and q['logical']==LOGICAL and q['object_sha256']==ASSET_SHA and q['source_sha256']==SOURCE_SHA and q['receipt_sha256']==RECEIPT_SHA and q['deployment_scope']=='one-approved-public-webp-no-game')
    require(re.fullmatch(r'[a-f0-9]{40}',q['expected_parent']) is not None and re.fullmatch(r'[a-f0-9]{64}',q['previous_code_sha256']) is not None and q['previous_code_sha256']!='0'*64 and q['previous_binding_state'] in ('empty','exact_ASSETS') and re.fullmatch(r'[0-9]+',q['inspection_run']) is not None)
    require(q['expected_parent']==EXPECTED_PARENT and q['previous_code_sha256']==EXPECTED_PREV and q['previous_binding_state']=='empty' and q['inspection_run']==EXPECTED_INSPECTION)
    return q
def multipart(source):
    boundary='----OjaegyuOnePilotPinned20261231';require(boundary.encode() not in source)
    body=(f'--{boundary}\r\nContent-Disposition: form-data; name="metadata"\r\nContent-Type: application/json\r\n\r\n'.encode()+canon(META)+
          f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="reader-one-pilot.mjs"; filename="reader-one-pilot.mjs"\r\nContent-Type: application/javascript+module\r\n\r\n'.encode()+source+f'\r\n--{boundary}--\r\n'.encode())
    return 'multipart/form-data; boundary='+boundary,body
def upload(base,token,source):
    ct,payload=multipart(source)
    req=urllib.request.Request(base,method='PUT',headers={'Authorization':'Bearer '+token,'User-Agent':'Ojaegyu-Worker-One-Pilot/1','Content-Type':ct,'Accept-Encoding':'identity'},data=payload)
    try:
        with opener.open(req,timeout=25)as response:
            require(response.status==200 and response.headers.get('Content-Type','').startswith('application/json'))
            raw=response.read(1048577);require(len(raw)<=1048576)
            v=json.loads(raw);require(v.get('success') is True and isinstance(v.get('result'),dict))
            return True
    except Exception:return False
def state(base,token,expected=None):
    rec,result,err=get(base,'',token,'script_get')
    require(not err and result is not None)
    raw,shape=verified_source(*result,rec,expected=expected);require(raw is not None)
    rec,result,err=get(base,'/settings',token,'settings_get')
    require(not err and result is not None)
    b=settings_shape(*result);require(b in ('bindings_empty','bindings_exact_ASSETS'))
    return sha(raw),'empty' if b=='bindings_empty' else 'exact_ASSETS'
def deploy(q,base,token,source,state_fn=state,upload_fn=upload):
    require(sha(source)==SOURCE_SHA and re.fullmatch(r'https://api\.cloudflare\.com/client/v4/accounts/[a-f0-9]{32}/workers/scripts/'+NAME,base) is not None)
    require(q['approved_public_read'] is True and q['logical']==LOGICAL and q['object_sha256']==ASSET_SHA)
    # GET existing state precondition, repeat immediately, no new Worker/create.
    old=(q['previous_code_sha256'],q['previous_binding_state'])
    require(old==(EXPECTED_PREV,'empty'))
    require(state_fn(base,token,old[0])==old)
    require(state_fn(base,token,old[0])==old)
    require(upload_fn(base,token,source) is True)
    require(state_fn(base,token,SOURCE_SHA)==(SOURCE_SHA,'exact_ASSETS'))
    return {'source_sha256':SOURCE_SHA,'binding_state':'exact_ASSETS','one_public_pilot':True}
def public_http(url,method,headers,limit):
    require(url==HOST+'/'+KEY or url==HOST+'/'+KEY+'?unknown=1' or url==HOST+'/assets/'+'0'*64+'/ui/qa-not-released.webp' or url==HOST+'/')
    require(method in ('GET','HEAD','OPTIONS') and not any(k.lower()=='authorization'for k in headers))
    req=urllib.request.Request(url,method=method,headers={'User-Agent':'Ojaegyu-Pilot-Public-Proof/1','Accept-Encoding':'identity',**headers})
    try:r=opener.open(req,timeout=15)
    except urllib.error.HTTPError as e:r=e
    with r:
        b=r.read(limit+1);require(len(b)<=limit)
        return r.code,{k.lower():v for k,v in r.headers.items()},b
def public_verify(transport=public_http):
    url=HOST+'/'+KEY;h0={'Origin':ORIGIN};rows=[]
    def common(h):
        return h.get('access-control-allow-origin')==ORIGIN and h.get('content-type')=='image/webp' and h.get('x-asset-sha256')==ASSET_SHA and h.get('accept-ranges')=='bytes' and 'immutable' in h.get('cache-control','') and bool(h.get('etag'))
    def go(label,u,m,h,lim,check):
        s,hd,b=transport(u,m,h,lim);require(check(s,hd,b));rows.append({'test':label,'http_status':s,'bytes':len(b),'pass':True});return hd,b
    hd,blob=go('GET exact public WebP',url,'GET',h0,SIZE,lambda s,h,b:s==200 and common(h) and h.get('content-length')==str(SIZE) and len(b)==SIZE and sha(b)==ASSET_SHA)
    etag=hd['etag']
    go('HEAD exact',url,'HEAD',h0,0,lambda s,h,b:s==200 and common(h) and h.get('content-length')==str(SIZE) and h.get('etag')==etag and not b)
    go('CORS OPTIONS',url,'OPTIONS',{**h0,'Access-Control-Request-Method':'GET','Access-Control-Request-Headers':'Range'},0,lambda s,h,b:s==204 and h.get('access-control-allow-origin')==ORIGIN and 'GET' in h.get('access-control-allow-methods','') and 'range' in h.get('access-control-allow-headers','').lower())
    go('Range prefix',url,'GET',{**h0,'Range':'bytes=0-15'},16,lambda s,h,b:s==206 and common(h) and h.get('content-range')==f'bytes 0-15/{SIZE}' and b==blob[:16])
    go('Range suffix',url,'GET',{**h0,'Range':'bytes=-16'},16,lambda s,h,b:s==206 and common(h) and h.get('content-range')==f'bytes {SIZE-16}-{SIZE-1}/{SIZE}' and b==blob[-16:])
    go('Invalid range',url,'GET',{**h0,'Range':f'bytes={SIZE}-'},0,lambda s,h,b:s==416 and h.get('content-range')==f'bytes */{SIZE}' and not b)
    go('ETag',url,'GET',{**h0,'If-None-Match':etag},0,lambda s,h,b:s==304 and not b)
    go('Wrong origin',url,'GET',{'Origin':'https://invalid.example'},0,lambda s,h,b:s==403 and not h.get('access-control-allow-origin') and not b)
    go('Unknown key',HOST+'/assets/'+'0'*64+'/ui/qa-not-released.webp','GET',h0,0,lambda s,h,b:s==404 and not b)
    go('Query denied',url+'?unknown=1','GET',h0,0,lambda s,h,b:s==404 and not b)
    go('Root denied',HOST+'/','GET',h0,0,lambda s,h,b:s==404 and not b)
    return rows
if __name__=='__main__':
    try:
        mode=sys.argv[1]if len(sys.argv)==2 else ''
        source=(ROOT/'reader-one-pilot.mjs').read_bytes();receipt=(ROOT/'receipt-reconstructed-verified.json').read_bytes();base_source=(ROOT/'reader-empty-dashboard.mjs').read_bytes()
        validate_source(source,receipt,base_source)
        if mode=='validate-local':
            request_validate((ROOT/'pilot-release-request.json').read_bytes())
            print(json.dumps({'source_sha256':SOURCE_SHA,'receipt_sha256':RECEIPT_SHA,'local_only':True,'deploy':False}));sys.exit(0)
        require(mode=='approved-one-pilot')
        q=request_validate((ROOT/'pilot-release-request.json').read_bytes())
        require(os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='gwanwoo3456-pixel/ojaegyu' and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('BEFORE_SHA')==q['expected_parent'])
        token=os.environ.get('CLOUDFLARE_WORKER_API_TOKEN','');endpoint=os.environ.get('R2_ENDPOINT','')
        m=re.fullmatch(r'https://([a-f0-9]{32})\.r2\.cloudflarestorage\.com(?:/|/ojaegyu-assets/?)?',endpoint.strip(' \t\r\n'))
        require(m is not None and token and not any(c.isspace()for c in token))
        base='https://api.cloudflare.com/client/v4/accounts/'+m.group(1)+'/workers/scripts/'+NAME
        result=deploy(q,base,token,source)
        print(json.dumps({'stage':'worker_postcheck','source_sha256':SOURCE_SHA,'binding_state':'exact_ASSETS','game_release':False},separators=(',',':')),flush=True)
        result['public_checks']=public_verify();result['game_release']=False
        print(json.dumps(result,separators=(',',':')))
    except Exception:
        print('Pilot validation/deployment stopped. If upload attempted, inspect actual Worker state before any new action; no automatic retry.',file=sys.stderr);sys.exit(1)
