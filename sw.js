// 받아 둔 파일을 내주는 문지기. 새 판 확인과 내려받기는 index.html이 한다
const C='ojaegyu',B=new URL('./',self.location).href;
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
const man=async c=>{const r=await c.match(B+'__man');return r?r.json():null};
self.addEventListener('fetch',e=>{
  const q=e.request,u=q.url.split(/[?#]/)[0];
  if(q.method!=='GET'||!u.startsWith(B))return;
  const p=decodeURIComponent(u.slice(B.length));
  // 내려받기(?h=)는 문지기를 거치지 않는다: 아이폰은 문지기를 중간에 재워 큰 파일이 멈춘다
  if(p==='ver.json'||p==='sw.js'||q.url.includes('?h='))return;
  if(p===''||p==='index.html'){e.respondWith((async()=>{const c=await caches.open(C);
    const net=fetch(B,{cache:'no-cache'}).then(async r=>{if(r.ok)await c.put(B+'__home',r.clone());return r});net.catch(()=>{});
    const old=await c.match(B+'__home');if(!old)return net;
    return Promise.race([net.then(r=>r.ok?r:old).catch(()=>old),new Promise(s=>setTimeout(()=>s(old),4000))]).then(r=>r===old?old.clone():r)})());return}
  e.respondWith((async()=>{const c=await caches.open(C),m=await man(c),f=m&&m.files[p];
    if(!f)return fetch(q);
    const k=B+'f/'+p+'?h='+f[0],h=await c.match(k);if(h)return h;
    const r=await fetch(B+p+'?h='+f[0]);if(r.ok){const x=r.clone();e.waitUntil(c.put(k,x).catch(()=>{}))}return r})());
});
