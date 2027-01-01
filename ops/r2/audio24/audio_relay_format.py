"""Private audio24 framing and binding only. No remote/credential/cipher operations."""
import hashlib,json,re,struct
from audio_gate import approved_manifest,inspect,need,PIN,TOTAL
KIND='audio24-nonmusic-private'
CHUNK=600000
LIMIT=TOTAL+131072
CREDITS={'arrow_segments': '8b7b7876a39513c258a0805e3bb3e4cfbe8e6d37b440e899a49def18af3f8901', 'claw_segments': 'db733d3f050671d996fa53eaf0e0a7d3c687bc138257bf939fe6b33c16bbcda9', 'extra_segments': 'bf92b4f15f5da22adcacd19be9fcc1541c0ac1600393e701efbbe0779c941286', 'monster-appear_segments': '20544a6d17fed80575db27629bb382287286815f2bef1eb31c440676c133dec2', 'orc_segments': '1386b9f58a969314f3803edd74596a0538baf08c9e691282ba135bbec1c5aba1', 'sword_segments': '03c497d368dd9e5a77725b475ac7e1f45aa8bfbc84264437164fe6e715610e69', 'truck_pending_manifest': '689b50c3e3aeb73f36921dbd60e328a519db23dfff6ec043a6ad1935e9e5fc1f', 'truck_segments': '4c4d4c52826335c893b3388c4bc0ec7d85728f3352e049ee50f10b9d8f241085', 'weapon_pending_manifest': 'bd740bc164dd28770f12361cf540d5eb160faa34b154cba5ee15689f435613d2'}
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
 need(raw==canon(o) and set(o)=={'kind','enabled','base','nonce','manifest_sha256','credits_sha256','files','bytes','public_read','activation'} and o['kind']==KIND and o['enabled'] is True and o['base']==base and hexn(o['nonce'],32) and o['manifest_sha256']==PIN and o['credits_sha256']==CREDITS and o['files']==24 and o['bytes']==TOTAL and o['public_read'] is False and o['activation'] is False,'request outside exact private scope')
 return o
def bind(raw,base,request_pin,main,runid,attempt,cert_sha):
 r=req(raw,base,request_pin)
 need(hexn(main,40) and main!=base and isinstance(runid,str) and re.fullmatch('[1-9][0-9]{0,20}',runid) is not None and attempt=='1' and hexn(cert_sha,64),'invalid trusted CI run binding')
 return {'kind':KIND,'request_sha256':request_pin,'parent':base,'main_commit':main,'nonce':r['nonce'],'run_id':runid,'run_attempt':attempt,'cert_sha256':cert_sha,'manifest_sha256':PIN,'credits_sha256':CREDITS}
def pack(manifest,assets,binding):
 es=approved_manifest(manifest);need(set(assets)=={e['logical'] for e in es},'wrong asset set')
 h=canon(binding);need(len(h)<=4096 and len(manifest)<=65536,'excess metadata')
 for e in es:inspect(e,assets[e['logical']])
 return b'OJAU1'+struct.pack('>II',len(h),len(manifest))+h+manifest+b''.join(assets[e['logical']] for e in es)
def unpack(raw,expected):
 need(13<=len(raw)<=LIMIT and raw[:5]==b'OJAU1','bad framing')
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
  need(set(p)=={'path','bytes','sha256'} and p['path']==f"asset-relay-audio/{binding['nonce']}/cipher.{i:03d}" and type(p['bytes']) is int and p['bytes']==min(CHUNK,n-i*CHUNK) and hexn(p['sha256'],64),'unexpected cipher part')
 return o
def reassemble(marker,parts):
 need(set(parts)=={p['path'] for p in marker['parts']},'extra/missing cipher path')
 for p in marker['parts']:
  b=parts[p['path']];need(len(b)==p['bytes'] and H(b)==p['sha256'],'cipher part bytes/hash mismatch')
 raw=b''.join(parts[p['path']] for p in marker['parts']);need(len(raw)==marker['cipher_bytes'] and H(raw)==marker['cipher_sha256'],'cipher envelope mismatch')
 return raw
