"""Local-only immutable asset queue. No network, Git writes, credentials or real uploads."""
import hashlib,json,re,time,threading,os,tempfile,concurrent.futures,fcntl
from pathlib import Path
from collections import Counter,defaultdict

TEAM={
 'film':re.compile(r'(?:op/\d+\.mp4|event-film/[A-Za-z0-9_-]+\.mp4)\Z'),
 'npc':re.compile(r'(?:rn/\d+_\d+\.bin|hd[12]/[A-Za-z0-9_-]+\.webp)\Z'),
 'art':re.compile(r'(?:ui/[A-Za-z0-9_/-]+\.webp|ot/[A-Za-z0-9_-]+\.webp)\Z'),
 'environment':re.compile(r'(?:vn/[A-Za-z0-9_-]+\.webp|rowboat/[A-Za-z0-9_-]+\.webp)\Z')
}
MAXOBJ=32*1024*1024
def canon(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def digest_file(p):
 h=hashlib.sha256();n=0
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(262144),b''):h.update(b);n+=len(b)
 return h.hexdigest(),n
class QueueError(Exception):pass
class Permanent(QueueError):pass
class Transient(QueueError):pass

def preflight(asset_root,manifest_files,approval):
 """Strict expected manifest hashes, owner namespaces, all source bytes before store mutation."""
 root=Path(asset_root).resolve();entries=[];seen={};content={}
 if len(manifest_files)!=len(approval['team_manifest_sha256']):raise Permanent('missing or extra team manifest')
 teams=set()
 for f in manifest_files:
  f=Path(f);raw=f.read_bytes();m=json.loads(raw);team=m['team']
  if team not in TEAM or team in teams:raise Permanent('invalid or repeated team')
  teams.add(team)
  if sha(raw)!=approval['team_manifest_sha256'].get(team) or m['batch']!=approval['batch']:raise Permanent('manifest not approved or batch mismatch')
  for e in m['entries']:
   p=e['logical'];h=e['sha256'];n=e['bytes']
   if not isinstance(p,str) or '..' in p.split('/') or not TEAM[team].fullmatch(p):raise Permanent('outside approved team namespace')
   if not isinstance(h,str) or not re.fullmatch('[a-f0-9]{64}',h) or not isinstance(n,int) or not 0<n<=MAXOBJ:raise Permanent('invalid digest/size')
   rel=Path(e['local'])
   if rel.is_absolute() or '..' in rel.parts:raise Permanent('source traversal')
   source=(root/rel).resolve()
   if root not in source.parents or not source.is_file():raise Permanent('source outside root or missing')
   expected_local=(root/team).resolve()
   if expected_local not in source.parents:raise Permanent('source outside team tree')
   if digest_file(source)!=(h,n):raise Permanent('source checksum/size mismatch')
   if p in seen:raise Permanent('logical collision' if seen[p]!=h else 'duplicate logical entry')
   if h in content:raise Permanent('duplicate content across logical assets; explicit reviewed alias required')
   seen[p]=h;content[h]=p
   entries.append({**e,'team':team,'source':str(source),'object':'assets/'+h+'/'+p})
 if teams!=set(approval['team_manifest_sha256']):raise Permanent('missing team')
 return sorted(entries,key=lambda x:x['logical'])

class LocalStore:
 """Object key immutable; local atomic no-overwrite link, then independent read verification."""
 def __init__(self,root,faults=None):
  self.root=Path(root).resolve();self.root.mkdir(parents=True,exist_ok=True);self.faults=dict(faults or {});self.lock=threading.Lock();self.active=0;self.peak=0;self.attempts=Counter();self.writes=Counter();self.skips=Counter()
 def verify(self,e):
  p=self.root/e['object']
  return p.is_file() and digest_file(p)==(e['sha256'],e['bytes'])
 def put(self,e):
  p=self.root/e['object'];k=e['logical']
  with self.lock:self.active+=1;self.peak=max(self.peak,self.active);self.attempts[k]+=1
  try:
   time.sleep(.025) # synthetic latency proves bounded actual worker overlap
   if p.exists():
    if not self.verify(e):raise Permanent('immutable object collision or corruption')
    with self.lock:self.skips[k]+=1
    return 'skipped'
   if self.faults.get(k,0):
    with self.lock:
     if self.faults[k]>0:self.faults[k]-=1
    raise Transient('synthetic per-file outage')
   p.parent.mkdir(parents=True,exist_ok=True)
   temp=None
   try:
    with tempfile.NamedTemporaryFile(dir=p.parent,prefix='pending-',delete=False) as w:
     temp=Path(w.name)
     with open(e['source'],'rb') as f:
      for b in iter(lambda:f.read(262144),b''):w.write(b)
     w.flush();os.fsync(w.fileno())
    if digest_file(temp)!=(e['sha256'],e['bytes']):raise Permanent('source changed mid-copy')
    try:os.link(temp,p)
    except FileExistsError:
     if not self.verify(e):raise Permanent('immutable race/corrupt object')
     with self.lock:self.skips[k]+=1
     return 'skipped-race'
    if not self.verify(e):raise Permanent('readback mismatch')
    with self.lock:self.writes[k]+=1
    return 'created'
   finally:
    if temp:temp.unlink(missing_ok=True)
  finally:
   with self.lock:self.active-=1

def run(entries,store,max_workers=4,retries=3):
 if not 1<=max_workers<=4:raise Permanent('global worker limit is four')
 def worker(e):
  for trial in range(1,retries+1):
   try:return {'logical':e['logical'],'status':store.put(e),'attempts':trial}
   except Transient as x:
    if trial==retries:return {'logical':e['logical'],'status':'failed','attempts':trial,'error':str(x)}
    time.sleep(.02*2**(trial-1))
   except Exception as x:return {'logical':e['logical'],'status':'failed','attempts':trial,'error':str(x)}
 with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers)as pool:rows=list(pool.map(worker,entries))
 ok=all(x['status']!='failed' for x in rows) and all(store.verify(e)for e in entries)
 return {'ok':ok,'rows':rows,'peak':store.peak,'attempts':dict(store.attempts),'writes':dict(store.writes),'skips':dict(store.skips)}

def verify_manifest(entries,store,batch,base):
 if not all(store.verify(e)for e in entries):raise Permanent('readback incomplete')
 return {'batch':batch,'base':base,'assets':{e['logical']:{'object':e['object'],'sha256':e['sha256'],'bytes':e['bytes']} for e in entries}}

def activate_local(pointer,verified,expected_manifest_sha256,expected_head,store):
 """Simulates one release pointer commit under a process lock, not an actual deploy."""
 pointer=Path(pointer);pointer.parent.mkdir(parents=True,exist_ok=True);v=canon(verified)
 if sha(v)!=expected_manifest_sha256:raise Permanent('verified manifest not approved')
 for logical,e in verified['assets'].items():
  if e['object']!='assets/'+e['sha256']+'/'+logical or not store.verify({**e,'logical':logical}):raise Permanent('activation readback incomplete')
 with pointer.with_suffix('.lock').open('a+b')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
  old=json.loads(pointer.read_bytes()) if pointer.exists()else {'head':expected_head,'commits':0}
  if old.get('manifest_sha256')==sha(v):return {'status':'idempotent','head':old['head'],'commits':old['commits']}
  if old['head']!=expected_head or verified['base']!=expected_head:raise Permanent('stale expected head')
  state={'head':sha(v),'commits':old['commits']+1,'manifest_sha256':sha(v),'manifest':verified}
  with tempfile.NamedTemporaryFile(dir=pointer.parent,prefix='pointer-',delete=False)as f:
   tmp=Path(f.name);f.write(canon(state));f.flush();os.fsync(f.fileno())
  try:os.replace(tmp,pointer)
  finally:tmp.unlink(missing_ok=True)
  return {'status':'committed','head':state['head'],'commits':state['commits']}
