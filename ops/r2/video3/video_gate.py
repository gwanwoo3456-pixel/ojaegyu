"""Private exact three silent H264 game videos. No networking or remote operations."""
import hashlib,json,os,re,shutil,subprocess,tempfile
from pathlib import Path
PIN='8016ec8788cbe8d251141264c2fb65034e5b905d772d018e2f9fd6e03622d6ed'
TOTAL=16747258
EXPECTED=[{'logical': 'event-film/cut23-f21-1080.mp4', 'bytes': 2374520, 'sha256': '2c2e2488ae5b31a0255ec8df4afd99499ec64288b1c816e09d2ea51971b99505', 'contentType': 'video/mp4', 'width': 1920, 'height': 1080, 'fps': 24, 'frames': 145, 'audioStreams': 0, 'codec': 'h264', 'approval': 'F21-cut23'}, {'logical': 'event-film/cut25-f21-v2-1080.mp4', 'bytes': 2713743, 'sha256': '888d46d988b7f1598e84d3fc78853d8944fc41da77afd84e394a0640f1b69582', 'contentType': 'video/mp4', 'width': 1920, 'height': 1080, 'fps': 24, 'frames': 145, 'audioStreams': 0, 'codec': 'h264', 'approval': 'F21-cut25-v2'}, {'logical': 'event-film/cut69-f01-1080.mp4', 'bytes': 11658995, 'sha256': '6a8e217fbbe7760e9144df16b0af8d18ac616cf1cddcad3bfcf201f8f9a7ef0b', 'contentType': 'video/mp4', 'width': 1920, 'height': 1080, 'fps': 24, 'frames': 145, 'audioStreams': 0, 'codec': 'h264', 'approval': 'F01'}]
class Rejected(ValueError):pass
def need(ok,msg):
 if not ok:raise Rejected(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def approved_manifest(raw):
 need(sha(raw)==PIN,'manifest not exact approved candidate')
 m=json.loads(raw)
 need(set(m)=={'scope','enabled','entries'} and m['enabled'] is False and m['scope']=='OWNER_APPROVED_F01_F21_EXACT_VIDEO3_PRIVATE_STAGE_ONLY' and m['entries']==EXPECTED,'wrong exact scope')
 need(len(m['entries'])==3 and sum(e['bytes'] for e in m['entries'])==TOTAL,'wrong total')
 return m['entries']
def inspect(e,raw,probe=True):
 need(e in EXPECTED and len(raw)==e['bytes'] and sha(raw)==e['sha256'],'video digest/size mismatch')
 need(len(raw)>16 and raw[4:8]==b'ftyp','wrong ISO BMFF container')
 if probe:
  need(shutil.which('ffprobe') is not None,'ffprobe missing')
  with tempfile.TemporaryDirectory(prefix='ojaegyu-verified-video-') as tmp:
   p=Path(tmp)/'clip.mp4';p.write_bytes(raw)
   q=subprocess.run(['ffprobe','-v','error','-protocol_whitelist','file','-f','mov','-i',str(p),'-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration:format=format_name','-of','json'],capture_output=True,timeout=20,check=False)
   need(q.returncode==0 and not q.stderr,'ffprobe rejected video')
   j=json.loads(q.stdout);ss=j.get('streams',[]);need(len(ss)==1 and 'mp4' in j['format']['format_name'].split(','),'unexpected stream/container')
   s=ss[0];need(s['codec_type']=='video' and s['codec_name']=='h264' and s['width']==1920 and s['height']==1080 and s['r_frame_rate']=='24/1' and int(s['nb_frames'])==145 and abs(float(s['duration'])-145/24)<1e-5,'ffprobe mismatch')
def exact_tree(root,expected):
 root=Path(root);need(root.is_dir() and not root.is_symlink(),'root not regular directory')
 seen=set();dirs=set()
 for dp,ds,fs in os.walk(root,followlinks=False):
  for d in ds:
   p=Path(dp)/d;need(not p.is_symlink(),'symlink directory rejected');dirs.add(p.relative_to(root).as_posix())
  for f in fs:
   p=Path(dp)/f;need(p.is_file() and not p.is_symlink(),'nonregular file rejected');seen.add(p.relative_to(root).as_posix())
 need(seen==set(expected) and dirs=={'event-film'},'extra or missing video input')
def validate(raw,root):
 es=approved_manifest(raw);exact_tree(root,[e['logical'] for e in es]);out=[]
 for e in es:
  p=Path(root)/e['logical'];need(not p.is_symlink() and p.is_file() and Path(root).resolve() in p.resolve().parents,'invalid source containment')
  inspect(e,p.read_bytes());out.append({**e,'source':str(p),'object':'assets/'+e['sha256']+'/'+e['logical']})
 return out
