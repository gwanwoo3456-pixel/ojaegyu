"""Production upload safety gate: genuine media is inspected before secret-bearing R2 step.
No install/network. Reject all audio-bearing MP4, unknown formats, missing ffprobe.
"""
import json,subprocess,shutil
from pathlib import Path
from asset_queue import Permanent
def validate(entries):
 for e in entries:
  p=Path(e['source']);logical=e['logical']
  if logical.endswith('.mp4'):
   if not shutil.which('ffprobe'):raise Permanent('film batch requires installed ffprobe; no automatic dependency install')
   # Restrict to local regular input; no URL/protocol lookup. Source path and SHA already approved.
   r=subprocess.run(['ffprobe','-v','error','-protocol_whitelist','file,pipe','-f','mov','-show_entries','stream=codec_type:format=format_name','-of','json',str(p)],capture_output=True,timeout=40,check=False)
   if r.returncode:raise Permanent('failed to inspect approved MP4')
   j=json.loads(r.stdout);streams=j.get('streams',[])
   if not any(x.get('codec_type')=='video'for x in streams)or any(x.get('codec_type')!='video'for x in streams)or 'mp4' not in j.get('format',{}).get('format_name',''):
    raise Permanent('only silent video-only MP4 can enter R2; audio/other tracks or non-MP4 rejected')
  elif logical.endswith('.webp'):
   with p.open('rb')as f:h=f.read(12)
   if len(h)!=12 or h[:4]!=b'RIFF'or h[8:12]!=b'WEBP':raise Permanent('approved WebP header mismatch')
  elif not logical.endswith('.bin'):raise Permanent('unsupported visual object')
 return True
