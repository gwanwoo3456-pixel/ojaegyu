"""Exact private audio38 gate. No network, credentials, writes or activation."""
import hashlib,json,os,re,shutil,struct,subprocess
from pathlib import Path
from collections import Counter
PIN='7dc08df330c9818d798967509d45659b29dc6a3c723928515484776a62c033c5'
TOTAL=9573506
COUNTS={'ship-sfx':6,'magic-foley':10,'environment-foley':4,'monster-sfx':18}
class Rejected(ValueError): pass
def need(ok,msg):
 if not ok:raise Rejected(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def approved_manifest(raw):
 need(sha(raw)==PIN,'manifest not exact approved candidate')
 m=json.loads(raw);need(set(m)=={'scope','enabled','entries'} and m['enabled'] is False and m['scope']=='LOCAL_AUDIO_ONLY_EXACT_PRIVATE_STAGE_CANDIDATE_OFF','wrong scope')
 es=m['entries'];need(len(es)==38 and sum(e['bytes'] for e in es)==TOTAL,'wrong count or total')
 need(len({e['logical'] for e in es})==len({e['sha256'] for e in es})==38,'duplicate key or digest')
 need(Counter(e['logical'].split('/')[0] for e in es)==COUNTS,'wrong exact group counts')
 for e in es:
  need(set(e)=={'logical','bytes','sha256','contentType','sampleRate','channels','samples','source','credit'},'unexpected entry fields')
  need(re.fullmatch(r'(?:ship-sfx|magic-foley|environment-foley|monster-sfx)/[A-Za-z0-9_-]+\.wav',e['logical']) is not None and e['contentType']=='audio/wav' and re.fullmatch('[a-f0-9]{64}',e['sha256']) is not None,'invalid audio key, MIME, digest')
  need(type(e['bytes']) is int and 44<e['bytes']<=1764044 and e['sampleRate'] in (44100,48000) and e['channels'] in (1,2) and 0<e['samples']<=10*e['sampleRate'],'invalid size or format')
  c=e['credit']
  if e['logical'].startswith('monster-sfx/'):
   need(c['license']=='CC0 1.0' and bool(c['credits']) and c['sourcePage'].startswith('https://freesound.org/people/') and bool(c['sourceScope']) and re.fullmatch('[a-f0-9]{64}',c['rawSourceSHA256']) is not None,'missing exact source provenance')
  else:
   s=c['source'];need(c['sha256']==e['sha256'] and c['logical']==e['logical'] and s['license'] in ('CC0 1.0','CC0 1.0 Universal Public Domain Dedication') and bool(s.get('author')) and str(s.get('source_page',s.get('page',''))).startswith('https://freesound.org/people/') and bool(s.get('recording_provenance',s.get('scope'))) and 'nonmusical field/physical recording' in c['source_type'],'invalid source provenance')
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
