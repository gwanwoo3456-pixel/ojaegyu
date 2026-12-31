"""Input exact v144 files in cwd, approved patch and append in a separate directory."""
import hashlib,json,pathlib,subprocess,sys
root=pathlib.Path(sys.argv[1]);stage=pathlib.Path(sys.argv[2])
p=root/'play.html';b=root/'bgm.js';v=root/'ver.json'
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(p.read_bytes())=='8d3fdeab1b3459a4678346ccce498c9d32c95b6816feca0c87af9466d7ad1dc0'
assert len(b.read_bytes())==31261785
assert subprocess.check_output(['git','hash-object',str(b)],text=True).strip()=='6481e5ed55e18ddf60f6bb2f667f7c18927d7ea8'
assert subprocess.check_output(['git','hash-object',str(v)],text=True).strip()=='1cd92102e20052f5407fdfa215dfb1cdf55841a1'
patch=stage/'mon-basic-audio-v144.diff'
assert sha(patch.read_bytes())=='c242716e27eb73b163e39b11bfcad695beebe17bebd1af2737de864fc844e830'
subprocess.run(['patch','-p1','-i',str(patch.resolve())],cwd=root,check=True)
assert sha(p.read_bytes())=='1aed5f9329a353fe6544772fb5cd73ddbabae08561983af7cbcc1d781d3fb044'
p.write_bytes(p.read_bytes().replace(b"'v144'",b"'v145'",1))
b.write_bytes(b.read_bytes()+b'\n'+(stage/'sfd-additions.js').read_bytes())
old=v.read_bytes();out=old.replace(b'"v":144',b'"v":145',1);data=json.loads(old)
for x in [p,b]:
 key=x.name;d=x.read_bytes();a=json.dumps(key).encode()+b':'+json.dumps(data['files'][key],separators=(',',':')).encode()
 z=json.dumps(key).encode()+b':'+json.dumps([hashlib.sha1(d).hexdigest()[:10],len(d)],separators=(',',':')).encode()
 assert out.count(a)==1;out=out.replace(a,z,1)
v.write_bytes(out)
expected={'play.html':'d13f83ba24ca21a5be71801eb8913a5856ed36f58040934cac8c85c0a3b78439','bgm.js':'34a9ecc27e337be89f676f0f155e43a419adb046a8af900841c193f3329ced89','ver.json':'097d4bb1f93adceeb8e07894342a7e6500745cd19153fa538dc3efc68b767794'}
for x,h in expected.items():assert sha((root/x).read_bytes())==h,(x,sha((root/x).read_bytes()))
print('exact v145 final verified')
