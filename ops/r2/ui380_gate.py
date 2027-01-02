import hashlib,json,re
from collections import defaultdict
from pathlib import Path
BATCH='ui380-private-20270103'
MH='a815eeffd1a2a65763289d848e3fd93b7ffc47ad6556b8aa602d1bf6d586dca1'
COUNT=380
TOTAL=486944
MANIFEST_BYTES=68503
ALIASES={
'1e53bfc0d9f5c1bfeff6a7bfd590b9a585418455394e09cbb075e2e25f411519':frozenset('ui/dlg/'+p+'button_disabled.webp' for p in ['']+[f'n{i:02}/' for i in range(18)]),
'68a02a3edacd6597b1b142224edd64a67b268ad1e6c4c15e0e7ec7ef44b59dc6':frozenset('ui/menu/'+p+'card_disabled.webp' for p in ['']+[f'n{i:02}/' for i in range(18)])}
def H(b):return hashlib.sha256(b).hexdigest()
def canon(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def need(c):
 if not c:raise ValueError('UI380 exact gate rejected')
def parse(raw):
 need(type(raw) is bytes and len(raw)==MANIFEST_BYTES and H(raw)==MH)
 o=json.loads(raw);need(canon(o)==raw and set(o)=={'batch','team','entries'} and o['batch']==BATCH and o['team']=='art' and type(o['entries']) is list and len(o['entries'])==COUNT)
 E=o['entries'];seen=set();groups=defaultdict(set);n=0
 for e in E:
  need(set(e)=={'local','logical','sha256','bytes'})
  p,h,b=e['logical'],e['sha256'],e['bytes']
  need(type(p) is str and re.fullmatch(r'ui/[A-Za-z0-9_/-]+\.webp',p) is not None and all(x not in ('','.','..') for x in p.split('/')) and e['local']=='art/'+p and p not in seen)
  need(type(h) is str and re.fullmatch('[a-f0-9]{64}',h) is not None and type(b) is int and 0<b<=32*1024*1024)
  seen.add(p);groups[h].add(p);n+=b
 need(n==TOTAL and len(groups)==344 and {h:frozenset(v) for h,v in groups.items() if len(v)>1}==ALIASES)
 need(E==sorted(E,key=lambda e:e['logical']))
 return E
def verify(raw,read):
 E=parse(raw);result=[]
 for e in E:
  b=read(e['local']);need(type(b) is bytes and len(b)==e['bytes'] and H(b)==e['sha256'] and len(b)>=12 and b[:4]==b'RIFF' and b[8:12]==b'WEBP' and int.from_bytes(b[4:8],'little')+8==len(b))
  result.append({**e,'team':'art','object':'assets/'+e['sha256']+'/'+e['logical']})
 return result
def local_exact(raw,root):
 root=Path(root);need(not root.is_symlink() and root.is_dir());root=root.resolve();need(not (root/'art').is_symlink() and (root/'art').is_dir())
 E=parse(raw);expected={e['local'] for e in E}
 actual=set()
 for p in root.rglob('*'):
  need(not p.is_symlink())
  if p.is_file():actual.add(p.relative_to(root).as_posix())
  else:need(p.is_dir())
 need(actual==expected)
 def read(p):
  q=(root/p).resolve();need(root in q.parents and q.is_file());return q.read_bytes()
 return [{**e,'source':str(root/e['local'])} for e in verify(raw,read)]
