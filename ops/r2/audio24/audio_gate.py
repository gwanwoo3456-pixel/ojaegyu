"""Exact private audio24 gate. No network, credentials, writes or activation."""
import hashlib,json,os,re,shutil,struct,subprocess
from pathlib import Path
from collections import Counter
PIN='8e82b5bf57987b62eecd9f06d7f894413cf32a3f0ce2c35c493a6dedd8b14f4d'
TOTAL=4884684
COUNTS={'environment-foley':13,'monster-sfx':10,'ship-sfx':1}
class Rejected(ValueError): pass
def need(ok,msg):
 if not ok:raise Rejected(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def approved_manifest(raw):
 need(sha(raw)==PIN,'manifest not exact approved candidate')
 m=json.loads(raw);need(set(m)=={'scope','enabled','entries'} and m['enabled'] is False and m['scope']=='OWNER_APPROVED_EXACT_SFX24_PRIVATE_ONLY_NO_ACTIVATION','wrong scope')
 es=m['entries'];need(len(es)==24 and sum(e['bytes'] for e in es)==TOTAL,'wrong count or total')
 need(len({e['logical'] for e in es})==len({e['sha256'] for e in es})==24,'duplicate key or digest')
 need(Counter(e['logical'].split('/')[0] for e in es)==COUNTS,'wrong exact group counts')
 for e in es:
  need(set(e)=={'logical','bytes','sha256','contentType','sampleRate','channels','samples','source','credit'},'unexpected entry fields')
  need(re.fullmatch(r'(?:ship-sfx|magic-foley|environment-foley|monster-sfx)/[A-Za-z0-9_-]+\.wav',e['logical']) is not None and e['contentType']=='audio/wav' and re.fullmatch('[a-f0-9]{64}',e['sha256']) is not None,'invalid audio key, MIME, digest')
  need(type(e['bytes']) is int and 44<e['bytes']<=799136 and e['sampleRate'] in (44100,48000) and e['channels'] in (1,2) and 0<e['samples']<=10*e['sampleRate'],'invalid size or format')
  c=e['credit'];need(set(c)=={'scope','source_group','start_seconds','end_seconds','segment_manifest_sha256','sword_draw_hold'},'unexpected owner source fields')
  need(c['scope']=='owner-provided nonmusic SFX; explicit game reuse permission confirmed' and c['source_group'] in ('truck','sword','arrow','orc','monster-appear','extra','claw') and c['segment_manifest_sha256'] in ['4c4d4c52826335c893b3388c4bc0ec7d85728f3352e049ee50f10b9d8f241085', '03c497d368dd9e5a77725b475ac7e1f45aa8bfbc84264437164fe6e715610e69', '8b7b7876a39513c258a0805e3bb3e4cfbe8e6d37b440e899a49def18af3f8901', '1386b9f58a969314f3803edd74596a0538baf08c9e691282ba135bbec1c5aba1', '20544a6d17fed80575db27629bb382287286815f2bef1eb31c440676c133dec2', 'bf92b4f15f5da22adcacd19be9fcc1541c0ac1600393e701efbbe0779c941286', 'db733d3f050671d996fa53eaf0e0a7d3c687bc138257bf939fe6b33c16bbcda9'] and type(c['sword_draw_hold']) is bool and c['sword_draw_hold']==e['logical'].endswith('/sword-draw.wav'),'wrong owner source binding')
  need(e['logical']==('monster-sfx/' if c['source_group'] in ('orc','monster-appear','claw') else 'ship-sfx/' if e['source']=='ship-cannon-impact.wav' else 'environment-foley/')+e['source'] and (e['source'].startswith(c['source_group']+'-') if c['source_group']!='extra' else e['source'] in ('ship-cannon-impact.wav','rocks-debris-fall.wav')) and 0<=c['start_seconds']<c['end_seconds'] and abs(e['samples']/e['sampleRate']-(c['end_seconds']-c['start_seconds']))<0.0001,'invalid exact owner excerpt')
 return es
def inspect(e,raw,probe=True):
 need(len(raw)==e['bytes'] and sha(raw)==e['sha256'],'audio digest/size mismatch')
 need(raw[:4]==b'RIFF' and raw[8:20]==b'WAVEfmt '+struct.pack('<I',16) and struct.unpack_from('<I',raw,4)[0]==len(raw)-8,'invalid RIFF or fmt')
 fmt,ch,sr,br,ba,bits,tag,n=struct.unpack_from('<HHIIHHII',raw,20)
 need(fmt==1 and ch==e['channels'] and sr==e['sampleRate'] and bits==16 and ba==ch*2 and br==sr*ba and tag==1635017060 and n==len(raw)-44==e['samples']*ba and n>0 and n<=sr*ba*10,'invalid PCM/data or extra chunks')
 if probe:
  need(shutil.which('ffprobe') is not None,'ffprobe missing')
  q=subprocess.run(['ffprobe','-v','error','-protocol_whitelist','file,pipe','-f','wav','-i','pipe:0','-show_entries','stream=codec_type,codec_name,channels,sample_rate,bits_per_sample:format=format_name','-of','json'],input=raw,capture_output=True,timeout=15,check=False)
  need(q.returncode==0,'ffprobe rejected audio')
  j=json.loads(q.stdout);ss=j.get('streams',[]);need(len(ss)==1 and j['format']['format_name']=='wav','unexpected stream/container')
  s=ss[0];need(s['codec_type']=='audio' and s['codec_name']=='pcm_s16le' and s['channels']==ch and int(s['sample_rate'])==sr and s['bits_per_sample']==16,'ffprobe mismatch')
def exact_tree(root,expected):
 root=Path(root);need(root.is_dir() and not root.is_symlink(),'root not regular directory')
 seen=set();dirs=set()
 for dp,ds,fs in os.walk(root,followlinks=False):
  for d in ds:
   p=Path(dp)/d;need(not p.is_symlink(),'symlink directory rejected');dirs.add(p.relative_to(root).as_posix())
  for f in fs:
   p=Path(dp)/f;need(p.is_file() and not p.is_symlink(),'symlink or nonregular file rejected');seen.add(p.relative_to(root).as_posix())
 need(seen==set(expected) and dirs=={x.split('/')[0] for x in expected},'extra or missing audio input')
def validate(raw,root):
 es=approved_manifest(raw);exact_tree(root,[e['logical'] for e in es])
 out=[]
 for e in es:
  p=Path(root)/e['logical'];need(not p.is_symlink() and p.is_file() and Path(root).resolve() in p.resolve().parents,'invalid source containment')
  inspect(e,p.read_bytes());out.append({**e,'source':str(p),'object':'assets/'+e['sha256']+'/'+e['logical']})
 return out
