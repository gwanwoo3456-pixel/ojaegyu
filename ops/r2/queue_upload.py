"""Run only after trusted preflight and environment approval. Creates immutable assets, not an activation."""
from pathlib import Path
import sys,json
from asset_queue import preflight,run,verify_manifest,canon,sha,Permanent,Transient
from r2_client import R2Client,R2Store
from media_gate import validate
def upload(root,client):
 root=Path(root);a=json.loads((root/'approval.json').read_bytes())
 entries=preflight(root/'assets',sorted((root/'manifests').glob('*.json')),a);validate(entries)
 s=R2Store(client);r=run(entries,s,max_workers=4,retries=3)
 if not r['ok']:
  # No source paths, headers, credentials, error bodies in output.
  failed=[{'path':x['logical'],'attempts':x['attempts']}for x in r['rows']if x['status']=='failed']
  print(json.dumps({'ok':False,'failed':failed,'verified_partial_only':len(entries)-len(failed),'peak_workers':r['peak']}))
  raise Permanent('batch incomplete; rerun same approved manifest')
 v=verify_manifest(entries,s,a['batch'],a['base']);v['data_commit']=a['data_commit'];v['approval_sha256']=sha((root/'approval.json').read_bytes())
 return v,r
if __name__=='__main__':
 try:
  if len(sys.argv)!=3:raise Permanent('usage: queue_upload.py MATERIALIZED_INPUT NEW_RECEIPT')
  p=Path(sys.argv[2]);assert not p.exists()
  v,r=upload(sys.argv[1],R2Client.env());raw=canon(v);p.write_bytes(raw)
  print(json.dumps({'ok':True,'batch':v['batch'],'verified':len(v['assets']),'manifest_sha256':sha(raw),'created':sum(r['writes'].values()),'skips':sum(r['skips'].values()),'peak_workers':r['peak'],'activated':False}))
 except (Permanent,Transient):print('R2 queue stopped safely; no verified receipt or activation',file=sys.stderr);sys.exit(1)
 except Exception:print('R2 queue failed safely; no activation',file=sys.stderr);sys.exit(1)
