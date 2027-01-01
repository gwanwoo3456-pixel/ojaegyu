"""Fixed synthetic tiny text. No game data; no delete; no version/manifest mutation."""
import sys,time
from r2_client import R2Client,digest,Permanent,Transient
BODY=b'ojaegyu-r2-smoke-v1\n'
KEY='smoke/'+digest(BODY)+'.txt'
def smoke(client):
 for i in range(3):
  try:
   outcome=client.ensure(KEY,BODY,'text/plain; charset=utf-8')
   if client.get(KEY,len(BODY))!=BODY:raise Permanent('final smoke readback mismatch')
   return {'ok':True,'scope':'synthetic smoke only','bytes':len(BODY),'sha256':digest(BODY),'outcome':outcome}
  except Transient:
   if i==2:raise
   time.sleep(2**i)
if __name__=='__main__':
 import json
 try:print(json.dumps(smoke(R2Client.env())))
 except (Permanent,Transient)as e:print('R2 smoke failed: '+str(e),file=sys.stderr);sys.exit(1)
 except Exception:print('R2 smoke failed safely (unexpected local error)',file=sys.stderr);sys.exit(1)
