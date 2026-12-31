from pathlib import Path
import hashlib,json,sys
D=Path(__file__).parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else D.parent/'martial-v145-release'
out=Path(sys.argv[2]) if len(sys.argv)>2 else D
sha=lambda x:hashlib.sha256(x).hexdigest()
def repl(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a))
 return s.replace(a,b,1)
p=(src/'play.html').read_bytes();assert sha(p)=='d13f83ba24ca21a5be71801eb8913a5856ed36f58040934cac8c85c0a3b78439'
p=repl(p,b"d.textContent='v145';d.style",b"d.dataset.displayVersion='1.001';d.textContent=d.dataset.displayVersion;d.style")
p=repl(p,b"const d=[...t.children].find(e=>/^v\\d+/.test(e.textContent)&&e.textContent.length<40);if(d){const v=d.textContent.match(/^v\\d+/)[0]+",b"const d=t.querySelector('[data-display-version]');if(d){const v=d.dataset.displayVersion+")
(out/'play.html').write_bytes(p)
i=(D/'original-index.html').read_bytes()
assert hashlib.sha1(b'blob '+str(len(i)).encode()+b'\0'+i).hexdigest()=='5fb3befba56c3c0e51ae920fc2990b5075ed21ee'
i=repl(i,b"const key=(p,f)=>B+'f/'+p+'?h='+f[0];",b"const key=(p,f)=>B+'f/'+p+'?h='+f[0];\nconst releaseLabel=m=>typeof m.display==='string'&&/^\\d+\\.\\d{3}$/.test(m.display)?m.display:'v'+m.v;")
i=repl(i,"'새 판(v'+m.v+')을 받는 중…'".encode(),"'새 판('+releaseLabel(m)+')을 받는 중…'".encode())
(out/'index.html').write_bytes(i)
v=(src/'ver.json').read_bytes();assert sha(v)=='097d4bb1f93adceeb8e07894342a7e6500745cd19153fa538dc3efc68b767794'
v=repl(v,b'"v":145,',b'"v":145,"display":"1.001",')
j=json.loads((src/'ver.json').read_bytes());old=j['files']['play.html'];new=[hashlib.sha1(p).hexdigest()[:10],len(p)]
v=repl(v,b'"play.html":'+json.dumps(old,separators=(',',':')).encode(),b'"play.html":'+json.dumps(new,separators=(',',':')).encode())
(out/'ver.json').write_bytes(v)
b=(src/'bgm.js').read_bytes();assert sha(b)=='34a9ecc27e337be89f676f0f155e43a419adb046a8af900841c193f3329ced89';(out/'bgm.js').write_bytes(b)
r=(D/'original-README.md').read_bytes();assert hashlib.sha1(b'blob '+str(len(r)).encode()+b'\0'+r).hexdigest()=='25bfd167ccf37776a696816b473a349a4e583a79'
r=repl(r,b'v142',b'1.001');(out/'README.md').write_bytes(r)
n=json.loads(v);assert j['v']==n['v']==145 and j['core']==n['core'] and n['display']=='1.001'
assert [k for k in j['files'] if j['files'][k]!=n['files'][k]]==['play.html']
for f in ['play.html','index.html','ver.json','bgm.js','README.md']:
 x=(out/f).read_bytes();print(f,len(x),sha(x))
