"""Trusted main code only. Reads approved exact data commit as regular blobs; never checks it out or runs it."""
import json,sys,subprocess,re,os
from pathlib import Path
from asset_queue import sha,preflight,TEAM,Permanent,MAXOBJ
from media_gate import validate
REPO='https://github.com/gwanwoo3456-pixel/ojaegyu.git'
HEX40=re.compile(r'[a-f0-9]{40}\Z')
SAFE_BATCH=re.compile(r'[A-Za-z0-9_-]{1,64}\Z')
MAX_MANIFEST=1_000_000
MAX_BATCH=500_000_000
def git(repo,*args,cap=MAX_BATCH):
 # Never accept shell interpolation. No output from git or branch payload is echoed.
 p=subprocess.run(['git','-C',str(repo),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 if p.returncode or len(p.stdout)>cap:raise Permanent('pinned Git data read failed')
 return p.stdout
def validate_approval(a):
 if a.get('enabled')is not True or not SAFE_BATCH.fullmatch(a.get('batch','')) or not HEX40.fullmatch(a.get('base',''))or not HEX40.fullmatch(a.get('data_commit','')):raise Permanent('invalid or disabled approved batch')
 teams=a.get('team_manifest_sha256',{})
 if not isinstance(teams,dict)or not teams or not set(teams)<=set(TEAM):raise Permanent('invalid approved team set')
 if any(not isinstance(h,str)or not re.fullmatch('[a-f0-9]{64}',h)for h in teams.values()):raise Permanent('invalid approved team manifest digest')
 return teams
def blob(repo,commit,rel,expected=None,cap=MAXOBJ):
 if not re.fullmatch('[A-Za-z0-9_./-]+',rel)or '..'in rel.split('/') or rel.startswith('/'):raise Permanent('unsafe data path')
 line=git(repo,'ls-tree','-z',commit,'--',rel,cap=4096)
 rows=[x for x in line.split(b'\0')if x]
 if len(rows)!=1:raise Permanent('missing or non-file data blob')
 left,found=rows[0].split(b'\t',1);mode,kind,oid=left.decode().split()
 if mode!='100644'or kind!='blob'or found.decode()!=rel:raise Permanent('data must be non-executable regular blob, no symlink')
 n=int(git(repo,'cat-file','-s',oid,cap=32))
 if n>cap or expected is not None and n!=expected:raise Permanent('pinned data size mismatch')
 b=git(repo,'cat-file','blob',oid,cap=cap)
 if len(b)!=n:raise Permanent('short Git data object')
 return b
def prepare(repo,approval_path,out,fetch=True):
 repo=Path(repo).resolve();out=Path(out).resolve()
 if out.exists():raise Permanent('fresh output directory required')
 a=json.loads(Path(approval_path).read_bytes());teams=validate_approval(a);commit=a['data_commit']
 if fetch:
  if git(repo,'remote','get-url','origin',cap=500).decode().strip()!=REPO:raise Permanent('unexpected data repository remote')
  # Fetch only exact approved SHA from this repository; never checkout branch or execute its contents.
  git(repo,'fetch','--depth=1','--no-tags','--filter=blob:none','origin',commit,cap=4000)
 if git(repo,'rev-parse','--verify',commit+'^{commit}',cap=100).decode().strip()!=commit:raise Permanent('data commit unavailable')
 assets=out/'assets';man=out/'manifests';assets.mkdir(parents=True);man.mkdir();total=0;files=[];seen=set()
 for team,expected_sha in sorted(teams.items()):
  rel='asset-inbox/'+team+'/manifest-'+a['batch']+'.json'
  b=blob(repo,commit,rel,cap=MAX_MANIFEST)
  if sha(b)!=expected_sha:raise Permanent('approved team manifest SHA mismatch')
  m=json.loads(b)
  if m.get('team')!=team or m.get('batch')!=a['batch']or not isinstance(m.get('entries'),list)or not m['entries']:raise Permanent('invalid manifest team/batch')
  f=man/(team+'.json');f.write_bytes(b);files.append(f)
  for e in m['entries']:
   p=e.get('logical','');local=e.get('local','');h=e.get('sha256','');n=e.get('bytes')
   if not isinstance(p,str)or not TEAM[team].fullmatch(p)or '..'in p.split('/')or p in seen:raise Permanent('duplicate or unapproved logical path')
   if not isinstance(local,str)or not local.startswith(team+'/')or '..'in local.split('/')or not re.fullmatch('[A-Za-z0-9_./-]+',local):raise Permanent('unapproved source path')
   if not isinstance(n,int)or not 0<n<=MAXOBJ or not re.fullmatch('[a-f0-9]{64}',h):raise Permanent('invalid source size/digest')
   seen.add(p);total+=n
   if total>MAX_BATCH:raise Permanent('approved batch exceeds initial size budget')
   data=blob(repo,commit,'asset-inbox/'+local,expected=n)
   if sha(data)!=h:raise Permanent('pinned source SHA mismatch')
   target=assets/local;target.parent.mkdir(parents=True,exist_ok=True)
   if target.exists():raise Permanent('duplicate local source path')
   target.write_bytes(data)
 (out/'approval.json').write_bytes(Path(approval_path).read_bytes())
 entries=preflight(assets,files,a);validate(entries);return {'batch':a['batch'],'assets':len(entries),'bytes':total,'data_commit':commit}
if __name__=='__main__':
 try:
  if len(sys.argv)!=4:raise Permanent('usage: materialize.py TRUSTED_REPO APPROVAL_JSON NEW_OUTPUT')
  print(json.dumps(prepare(*sys.argv[1:])))
 except (Permanent,ValueError,KeyError,TypeError,UnicodeError):print('Asset materialization rejected safely; check approval/pin/size/path',file=sys.stderr);sys.exit(1)
 except Exception:print('Asset materialization failed safely',file=sys.stderr);sys.exit(1)
