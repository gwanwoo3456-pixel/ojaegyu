"""Exact private audio38 create-only queue. Transport is injected; local fixture has no network."""
from audio_gate import approved_manifest,inspect,need,sha,Rejected
from pathlib import Path
import json,re
MIME='audio/wav'
CACHE='private, no-store'
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
class Client:
 def __init__(self,manifest,transport):
  self.entries={'assets/'+e['sha256']+'/'+e['logical']:e for e in approved_manifest(manifest)}
  self.transport=transport
 def call(self,method,key,body=b''):
  need(method in ('GET','PUT') and key in self.entries,'unapproved method/key')
  e=self.entries[key]
  if method=='PUT':
   inspect(e,body)
   headers={'if-none-match':'*','content-type':MIME,'cache-control':CACHE,'x-amz-meta-sha256':e['sha256']}
   cap=0
  else:
   need(body==b'','GET body forbidden');headers={};cap=e['bytes']
  status,h,b=self.transport(method,key,headers,body,cap)
  need(type(status) is int and isinstance(h,dict) and isinstance(b,bytes) and len(b)<=cap,'invalid bounded response')
  return status,{k.lower():v for k,v in h.items()},b
 def get(self,key):
  status,h,b=self.call('GET',key)
  if status==404:return None
  need(status==200,'GET rejected')
  e=self.entries[key]
  need(h.get('content-type')==MIME and h.get('cache-control')==CACHE and h.get('x-amz-meta-sha256')==e['sha256'] and h.get('content-length')==str(e['bytes']),'R2 MIME/cache/hash/length metadata mismatch')
  need(len(b)==e['bytes'] and sha(b)==e['sha256'],'R2 bytes mismatch')
  return b
 def ensure(self,key,body):
  need(key in self.entries,'unapproved key');inspect(self.entries[key],body)
  old=self.get(key)
  if old is not None:
   need(old==body,'immutable key collision');return 'skipped'
  status,_,_=self.call('PUT',key,body)
  need(status in (200,201,204,409,412),'create-only PUT rejected')
  check=self.get(key);need(check==body,'create-only readback mismatch/absent')
  return 'created' if status in (200,201,204) else 'existing-race'
def queue(manifest,assets,client,binding):
 es=approved_manifest(manifest)
 need(set(assets)=={e['logical'] for e in es},'wrong exact audio input')
 need(set(client.entries)=={'assets/'+e['sha256']+'/'+e['logical'] for e in es},'wrong client scope')
 need(set(binding)=={'request_sha256','final_sha256','data_commit','run_id','manifest_sha256'} and binding['manifest_sha256']==sha(manifest),'wrong verified relay binding')
 for k,n in (('request_sha256',64),('final_sha256',64),('data_commit',40),('manifest_sha256',64)):
  need(isinstance(binding[k],str) and re.fullmatch('[0-9a-f]{'+str(n)+'}',binding[k]) is not None and binding[k]!='0'*n,'invalid relay fingerprint')
 need(isinstance(binding['run_id'],str) and re.fullmatch('[1-9][0-9]{0,20}',binding['run_id']) is not None,'invalid run id')
 # All PCM/credits/bytes verified before first PUT, including entries after the first.
 for e in es:inspect(e,assets[e['logical']])
 receipt={};counts={'created':0,'skipped':0,'existing-race':0}
 for e in es:
  key='assets/'+e['sha256']+'/'+e['logical'];state=client.ensure(key,assets[e['logical']]);counts[state]+=1
  receipt[e['logical']]={'object':key,'sha256':e['sha256'],'bytes':e['bytes'],'contentType':MIME,'cacheControl':CACHE}
 for e in es:need(client.get(receipt[e['logical']]['object'])==assets[e['logical']],'final full readback mismatch')
 return {'kind':'audio38-nonmusic-private','activated':False,'publicRead':False,'binding':dict(binding),'assets':receipt},counts
