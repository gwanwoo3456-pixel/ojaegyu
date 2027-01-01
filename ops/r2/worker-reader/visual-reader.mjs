// New WebP visuals only; existing 1.014 Pages asset paths remain unchanged.
// No browser credentials, no public bucket, no default remote activation.
const VISUAL=/^(?:hd[12]\/[A-Za-z0-9_-]+\.webp|ui\/[A-Za-z0-9_/-]+\.webp|ot\/[A-Za-z0-9_-]+\.webp|vn\/[A-Za-z0-9_-]+\.webp|rowboat\/[A-Za-z0-9_-]+\.webp)$/;
const HEX=/^[a-f0-9]{64}$/;
const legal=p=>typeof p==='string'&&VISUAL.test(p)&&!p.split('/').some(s=>!s||s==='.'||s==='..');
const hex=a=>Array.from(new Uint8Array(a),x=>x.toString(16).padStart(2,'0')).join('');
const gameBase='https://gwanwoo3456-pixel.github.io/ojaegyu/';
export const disabledVisualRelease=Object.freeze({readerOrigin:null,entries:Object.freeze([])});
async function decode(url,signal){
 await new Promise((resolve,reject)=>{
  if(signal.aborted){reject(new Error('aborted'));return}
  const img=new Image();let done=false;
  const finish=ok=>{if(done)return;done=true;signal.removeEventListener('abort',abort);img.onload=img.onerror=null;if(!ok){img.src='';reject(new Error('decode failed'))}else resolve()};
  const abort=()=>finish(false);signal.addEventListener('abort',abort,{once:true});
  img.onload=()=>{if(!img.naturalWidth||!img.naturalHeight){finish(false);return}if(img.decode)img.decode().then(()=>finish(true),()=>finish(false));else finish(true)};
  img.onerror=()=>finish(false);img.src=url
 })
}
async function bodyExact(res,expected,signal){
 const n=res.headers.get('Content-Length');if(n!==null&&n!==String(expected))throw new Error('bad length');
 if(!res.body)throw new Error('missing body');
 const rd=res.body.getReader();let pos=0;const out=new Uint8Array(expected);
 try{while(true){if(signal.aborted)throw new Error('aborted');const {done,value}=await rd.read();if(done)break;if(!value||pos+value.byteLength>expected)throw new Error('oversize');out.set(value,pos);pos+=value.byteLength}if(pos!==expected)throw new Error('short body');return out}
 finally{try{await rd.cancel()}catch(_){}}
}
function abortable(p,signal){return new Promise((resolve,reject)=>{if(signal.aborted){reject(new Error('aborted'));return}const abort=()=>reject(new Error('aborted'));signal.addEventListener('abort',abort,{once:true});Promise.resolve(p).then(resolve,reject).finally(()=>signal.removeEventListener('abort',abort))})}
export function createVisualReader(config=disabledVisualRelease,deps={}){
 const fetcher=deps.fetch||globalThis.fetch?.bind(globalThis),crypto_=deps.crypto||globalThis.crypto,make=deps.createObjectURL||(typeof URL.createObjectURL==='function'?URL.createObjectURL.bind(URL):null),revoke=deps.revokeObjectURL||(typeof URL.revokeObjectURL==='function'?URL.revokeObjectURL.bind(URL):null),decoder=deps.decode||decode;
 const entries=new Map();let origin=null,leased=0;const waiting=[];
 const pump=()=>{while(leased<4&&waiting.length){const w=waiting.shift();w.signal.removeEventListener('abort',w.abort);if(w.signal.aborted){w.reject(new Error('aborted'));continue}leased++;let released=false;w.resolve(()=>{if(!released){released=true;leased--;pump()}})}};
 const lease=signal=>new Promise((resolve,reject)=>{if(signal.aborted){reject(new Error('aborted'));return}const w={signal,resolve,reject,abort:()=>{const i=waiting.indexOf(w);if(i>=0)waiting.splice(i,1);reject(new Error('aborted'))}};signal.addEventListener('abort',w.abort,{once:true});waiting.push(w);pump()});
 if(config.readerOrigin){const x=new URL(config.readerOrigin);if(x.protocol!=='https:'||x.username||x.password||x.pathname!=='/'||x.search||x.hash)throw new Error('invalid reader origin');origin=x.origin}
 for(const e of config.entries||[]){if(!legal(e.logical)||!HEX.test(e.sha256)||!Number.isSafeInteger(e.bytes)||e.bytes<=0||e.bytes>32*1024*1024||e.object!=='assets/'+e.sha256+'/'+e.logical||e.contentType!=='image/webp'||entries.has(e.logical))throw new Error('invalid visual manifest');entries.set(e.logical,Object.freeze({...e}))}
 if(entries.size&&!origin)throw new Error('reader disabled');
 const fallbackPath=p=>{if(!legal(p))throw new Error('invalid fallback');const u=new URL(p,gameBase);if(!u.href.startsWith(gameBase))throw new Error('fallback outside game');return p};
 async function loadSet(requests,{timeoutMs=7000,signal:externalSignal}={}){
  if(!Array.isArray(requests)||!requests.length||requests.length>64||!Number.isFinite(timeoutMs)||timeoutMs<1||timeoutMs>15000)throw new Error('invalid visual set');
  const wanted=new Map();
  for(const q of requests){if(!q||!legal(q.logical)||wanted.has(q.logical))throw new Error('invalid or repeated logical asset');wanted.set(q.logical,fallbackPath(q.fallback))}
  const fallback=()=>({mode:'fallback',urls:Object.fromEntries(wanted),dispose(){}});
  // Atomic fallback. Existing game-original URLs are never substituted implicitly.
  if(externalSignal?.aborted||!origin||!fetcher||!crypto_?.subtle||!make||!revoke||typeof AbortController==='undefined'||typeof Blob==='undefined'||[...wanted.keys()].some(k=>!entries.has(k)))return fallback();
  const controller=new AbortController(),signal=controller.signal,created=new Map(),list=[...wanted.keys()];let cursor=0,failed=false;
  const timer=setTimeout(()=>controller.abort(),timeoutMs),cancel=()=>controller.abort();if(externalSignal)externalSignal.addEventListener('abort',cancel,{once:true});
  const dispose=()=>{for(const u of created.values())revoke(u);created.clear()};
  async function worker(){
   while(!failed&&!signal.aborted){
    const i=cursor++;if(i>=list.length)return;const k=list[i],e=entries.get(k);
    try{
     const release=await lease(signal);
     // A cancelled caller can fall back immediately; its underlying network task
     // retains the shared lease until actually settled. Never exceed four fetches
     // across overlapping set requests, including a slow adapter that ignores abort.
     const task=(async()=>{
      const res=await fetcher(origin+'/'+e.object,{method:'GET',credentials:'omit',mode:'cors',redirect:'error',signal});
      if(signal.aborted){try{await res.body?.cancel()}catch(_){}throw new Error('aborted')}
      if(res.status!==200||res.headers.get('Content-Type')?.split(';')[0].trim().toLowerCase()!=='image/webp'){try{await res.body?.cancel()}catch(_){}throw new Error('reader response')}
      const b=await bodyExact(res,e.bytes,signal);
      if(signal.aborted||hex(await crypto_.subtle.digest('SHA-256',b))!==e.sha256)throw new Error('digest mismatch');
      if(signal.aborted)throw new Error('aborted');
      const u=make(new Blob([b],{type:'image/webp'}));created.set(k,u);
      await decoder(u,signal)
     })();
     task.finally(release).catch(()=>{});
     await abortable(task,signal)
    }catch(_){failed=true;controller.abort();return}
   }
  }
  try{await Promise.all(Array.from({length:Math.min(4,list.length)},worker));if(failed||signal.aborted||created.size!==wanted.size){dispose();return fallback()}return {mode:'remote',urls:Object.fromEntries(created),dispose}}
  finally{clearTimeout(timer);if(externalSignal)externalSignal.removeEventListener('abort',cancel)}
 }
 return Object.freeze({loadSet})
}
