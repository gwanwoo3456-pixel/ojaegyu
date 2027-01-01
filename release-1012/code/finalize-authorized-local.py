"""Offline only. Existing authorized exact 1.011 checkout in, new output directory out. No network or git."""
from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parent
assert len(sys.argv)==3,'Usage: python finalize-authorized-local.py EXISTING_AUTHORIZED_1011_CHECKOUT NEW_OUTPUT_DIR'
src=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
assert src!=out and not out.exists(),'New output dir required'
sha=lambda b:hashlib.sha256(b).hexdigest()
info=lambda b:{'sha256':sha(b),'sha1prefix':hashlib.sha1(b).hexdigest()[:10],'bytes':len(b)}
manifest=(src/'ver.json').read_bytes();original=(src/'bgm.js').read_bytes()
assert sha(manifest)=='968177858f16395f95f53b18edadd6c98723f2b69c3db30572f8bef365b1796f'
assert sha((src/'play.html').read_bytes())=='ed26c70f7fad3868d20ded2aaefa356b1f77a9a171381e82bed69f7ed4ec9b78'
assert sha((src/'README.md').read_bytes())=='b1d2bed3452ff0bf2e722b0e516c4e8a331d9076b50ed92441cc6e0509570d36'
assert sha((src/'fx.js').read_bytes())=='2d703f97bf5b6c49610ab17d8d88f7a03646e67d724553284a6758745a14abd9'
assert not (src/'FOOTSTEP-SOURCES.md').exists(),'Unexpected existing attribution doc: stop for review'
old=info(original);assert [old['sha1prefix'],old['bytes']]==['26091d15bc',32057385]
newplay=(R/'payload/play.html').read_bytes();assert sha(newplay)=='7a8a967f91ea53ffcaacc49c3cf77eb102dea4736e944ba8dffc579631e6900f'
append=(R/'bgm.append.js').read_bytes();assert sha(append)=='577e29042c4d0f86a0deb903d029e9727540a7b64379dd0acf1baa1511949691' and len(append)==176020
newbgm=original+append;assert len(newbgm)==32233405 and newbgm[:len(original)]==original and newbgm[len(original):]==append
j=json.loads(manifest);assert j['v']==155 and j['display']=='1.011' and len(j['core'])==692 and len(j['files'])==1299
pair=lambda k,v:json.dumps(k,separators=(',',':')).encode()+b':'+json.dumps(v,separators=(',',':')).encode()
def one(s,x,y):
 assert s.count(x)==1
 return s.replace(x,y,1)
m=one(manifest,b'"v":155',b'"v":156');m=one(m,b'"display":"1.011"',b'"display":"1.012"')
for k,b in [('play.html',newplay),('bgm.js',newbgm)]:
 q=info(b);m=one(m,pair(k,j['files'][k]),pair(k,[q['sha1prefix'],q['bytes']]))
k=json.loads(m);assert k['core']==j['core'] and list(k['files'])==list(j['files']) and {x for x in j['files']if j['files'][x]!=k['files'][x]}=={'play.html','bgm.js'}
readme=(R/'payload/README.md').read_bytes();assert sha(readme)=='be736062f9628323ee8d8cd55b9303f1a044bdbc4afb108deff2d727eac16479'
credit=(R/'FOOTSTEP-SOURCES.md').read_bytes();assert sha(credit)=='7604bf8e29a6f29be74bb6b36f9f0790f0dfa3b732b76e7fa17b7510d01ee839'
files={'play.html':newplay,'bgm.js':newbgm,'ver.json':m,'README.md':readme,'FOOTSTEP-SOURCES.md':credit}
out.mkdir(parents=True)
for n,b in files.items():(out/n).write_bytes(b)
print(json.dumps({'original_bgm':old,'all_original_bgm_bytes_preserved':True,'new_files':{n:info(b)for n,b in files.items()},'manifest_changed':['play.html','bgm.js'],'core_count':692,'manifest_count':1299},indent=2))
