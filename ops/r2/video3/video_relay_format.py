"""Private video3 framing and binding only. No remote/credential/cipher operations."""
import hashlib,json,re,struct
from video_gate import approved_manifest,inspect,need,PIN,TOTAL
KIND='video3-silent-private'
CHUNK=600000
LIMIT=TOTAL+131072
CREDITS={'F21-cut23': '2c2e2488ae5b31a0255ec8df4afd99499ec64288b1c816e09d2ea51971b99505', 'F21-cut25-v2': '888d46d988b7f1598e84d3fc78853d8944fc41da77afd84e394a0640f1b69582', 'F01': '6a8e217fbbe7760e9144df16b0af8d18ac616cf1cddcad3bfcf201f8f9a7ef0b'}
def H(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def hexn(x,n):return isinstance(x,str) and re.fullmatch('[0-9a-f]{'+str(n)+'}',x) is not None and x!='0'*n
def pairs(a):
 d={}
 for k,v in a:need(k not in d,'duplicate JSON field');d[k]=v
 return d
def j(b):return json.loads(b,object_pairs_hook=pairs)
def req(raw,base,request_pin):
 need(hexn(base,40) and hexn(request_pin,64) and H(raw)==request_pin,'request fingerprint mismatch')
 o=j(raw)
 need(raw==canon(o) and set(o)=={'kind','enabled','base','nonce','manifest_sha256','credits_sha256','files','bytes','public_read','activation'} and o['kind']==KIND and o['enabled'] is True and o['base']==base and hexn(o['nonce'],32) and o['manifest_sha256']==PIN and o['credits_sha256']==CREDITS and o['files']==3 and o['bytes']==TOTAL and o['public_read'] is False and o['activation'] is False,'request outside exact private scope')
 return o
def bind(raw,base,request_pin,main,runid,attempt,cert_sha):
 r=req(raw,base,request_pin)
 need(hexn(main,40) and main!=base and isinstance(runid,str) and re.fullmatch('[1-9][0-9]{0,20}',runid) is not None and attempt=='1' and hexn(cert_sha,64),'invalid trusted CI run binding')
 return {'kind':KIND,'request_sha256':request_pin,'parent':base,'main_commit':main,'nonce':r['nonce'],'run_id':runid,'run_attempt':attempt,'cert_sha256':cert_sha,'manifest_sha256':PIN,'credits_sha256':CREDITS}
def pack(manifest,assets,binding):
 es=approved_manifest(manifest);need(set(assets)=={e['logical'] for e in es},'wrong asset set')
 h=canon(binding);need(len(h)<=4096 and len(manifest)<=65536,'excess metadata')
 for e in es:inspect(e,assets[e['logical']])
 return b'OJVI1'+struct.pack('>II',len(h),len(manifest))+h+manifest+b''.join(assets[e['logical']] for e in es)
def unpack(raw,expected):
 need(13<=len(raw)<=LIMIT and raw[:5]==b'OJVI1','bad framing')
 hn,mn=struct.unpack('>II',raw[5:13]);need(0<hn<=4096 and 0<mn<=65536 and len(raw)==13+hn+mn+TOTAL,'bad framing lengths')
 need(raw[13:13+hn]==canon(expected),'wrong authenticated run binding')
 i=13+hn+mn;manifest=raw[13+hn:i];es=approved_manifest(manifest);assets={}
 for e in es:
  n=e['bytes'];b=raw[i:i+n];i+=n;inspect(e,b);assets[e['logical']]=b
 need(i==len(raw),'trailing plaintext')
 return manifest,assets
def final(raw,binding):
 o=j(raw);need(raw==canon(o) and set(o)=={'binding','data_commit','cipher_sha256','cipher_bytes','parts'} and o['binding']==binding,'wrong final marker')
 need(hexn(o['data_commit'],40) and hexn(o['cipher_sha256'],64) and type(o['cipher_bytes']) is int and TOTAL<o['cipher_bytes']<=LIMIT,'invalid ciphertext size/hash')
 n=o['cipher_bytes'];parts=o['parts'];need(isinstance(parts,list) and len(parts)==(n+CHUNK-1)//CHUNK,'wrong cipher count')
 for i,p in enumerate(parts):
  need(set(p)=={'path','bytes','sha256'} and p['path']==f"asset-relay-video/{binding['nonce']}/cipher.{i:03d}" and type(p['bytes']) is int and p['bytes']==min(CHUNK,n-i*CHUNK) and hexn(p['sha256'],64),'unexpected cipher part')
 return o
def reassemble(marker,parts):
 need(set(parts)=={p['path'] for p in marker['parts']},'extra/missing cipher path')
 for p in marker['parts']:
  b=parts[p['path']];need(len(b)==p['bytes'] and H(b)==p['sha256'],'cipher part bytes/hash mismatch')
 raw=b''.join(parts[p['path']] for p in marker['parts']);need(len(raw)==marker['cipher_bytes'] and H(raw)==marker['cipher_sha256'],'cipher envelope mismatch')
 return raw
