"""No secrets/network. Gate exact reviewed JSON on trusted main."""
import json,re,sys
from pathlib import Path
FIELDS={'enabled','batch','base','data_commit','team_manifest_sha256'}
TEAMS={'film','npc','art','environment'}
def hexn(x,n):return isinstance(x,str) and re.fullmatch('[a-f0-9]{'+str(n)+'}',x) is not None and x!='0'*n
def unique_pairs(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError()
  d[k]=v
 return d
def read(p):
 raw=Path(p).read_bytes()
 if len(raw)>1_000_000:raise ValueError()
 a=json.loads(raw,object_pairs_hook=unique_pairs)
 if not isinstance(a,dict) or set(a)!=FIELDS or type(a['enabled']) is not bool:raise ValueError()
 if not a['enabled']:return None
 if not isinstance(a['batch'],str) or not re.fullmatch('[A-Za-z0-9_-]{1,64}',a['batch']) or not hexn(a['base'],40) or not hexn(a['data_commit'],40):raise ValueError()
 t=a['team_manifest_sha256']
 if not isinstance(t,dict) or not t or not set(t)<=TEAMS or not all(hexn(v,64) for v in t.values()):raise ValueError()
 return a
def pin(a):
 return None if a is None else (a['batch'],a['data_commit'],a['team_manifest_sha256'])
def decide(event,after,before=None):
 a=read(after)
 if a is None:return False
 if event=='workflow_dispatch':return True
 if event=='push':return pin(a)!=pin(read(before))
 raise ValueError()
def still_approved(trigger,latest):
 a,b=read(trigger),read(latest)
 return a is not None and a==b
if __name__=='__main__':
 try:
  if sys.argv[1]=='decide':
   print('true' if decide(*sys.argv[2:]) else 'false')
  elif sys.argv[1]=='check':
   if not still_approved(*sys.argv[2:]):raise ValueError()
  else:raise ValueError()
 except Exception:
  print('R2 approval gate rejected safely; review exact active manifest or stale pin',file=sys.stderr);sys.exit(1)
