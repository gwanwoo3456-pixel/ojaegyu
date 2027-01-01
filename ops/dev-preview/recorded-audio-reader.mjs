// Local proposal: one shared instance per game page; no receipt means OFF.
// No audio payload embedded, no old Pages fallback, no network when disabled.
const HEX=/^[a-f0-9]{64}$/;
const LOGICAL=/^(?:ship-sfx|magic-foley|environment-foley|monster-sfx)\/[A-Za-z0-9_-]+\.wav$/;
const ORIGIN='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev';
const MAX_FILE=8*1024*1024, DEFAULT_CACHE=32*1024*1024;
export const disabledRecordedAudio=Object.freeze({enabled:false,readerOrigin:null,entries:Object.freeze([])});
const hex=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('');
const legal=e=>e&&LOGICAL.test(e.logical)&&HEX.test(e.sha256)&&Number.isSafeInteger(e.bytes)&&e.bytes>44&&e.bytes<=MAX_FILE&&e.object==='assets/'+e.sha256+'/'+e.logical&&e.contentType==='audio/wav';
async function exactBody(res,n,signal){const header=res.headers.get('Content-Length');if(header!==null&&header!==String(n))throw Error('length');if(!res.body)throw Error('body');const rd=res.body.getReader(),b=new Uint8Array(n);let pos=0;try{while(true){if(signal.aborted)throw Error('aborted');const q=await rd.read();if(q.done)break;if(!q.value||pos+q.value.byteLength>n)throw Error('oversize');b.set(q.value,pos);pos+=q.value.byteLength}if(pos!==n)throw Error('short');return b}finally{try{await rd.cancel()}catch(_){}}}
function riff(b){return b.length>=44&&b[0]===82&&b[1]===73&&b[2]===70&&b[3]===70&&b[8]===87&&b[9]===65&&b[10]===86&&b[11]===69}
function decode(ctx,raw){return new Promise((resolve,reject)=>{try{const p=ctx.decodeAudioData(raw,resolve,reject);if(p?.then)p.then(resolve,reject)}catch(e){reject(e)}})}
export function createRecordedAudioReader(config=disabledRecordedAudio,deps={}){
 const enabled=config.enabled===true,origin=config.readerOrigin,entries=new Map();
 if(enabled&&origin!==ORIGIN)throw Error('invalid reader origin');if(!enabled&&origin&&origin!==ORIGIN)throw Error('invalid reader origin');
 for(const e of config.entries||[]){if(!legal(e)||entries.has(e.logical))throw Error('invalid audio manifest');entries.set(e.logical,Object.freeze({...e}))}
 if(enabled&&(!entries.size||typeof config.getContext!=='function'||typeof config.can!=='function'||typeof config.legacyReady!=='function'||typeof config.legacyPending!=='function'))throw Error('enabled without receipt entries/required gates');
 const fetcher=deps.fetch||globalThis.fetch?.bind(globalThis),crypt=deps.crypto||globalThis.crypto,clock=deps.now||(()=>performance.now());
 const getContext=typeof config.getContext==='function'?config.getContext:()=>null;
 const permit=typeof config.can==='function'?config.can:()=>false;
 // Optional adapter: existing approved class/stock readiness/pending. No new preloads while old stock not ready.
 const legacyReady=typeof config.legacyReady==='function'?config.legacyReady:()=>true;
 const legacyPending=typeof config.legacyPending==='function'?config.legacyPending:()=>0;
 const budget=config.cacheBytes??DEFAULT_CACHE;if(!Number.isSafeInteger(budget)||budget<MAX_FILE||budget>128*1024*1024)throw Error('cache budget');
 let ctx=null,epoch=0,active=0,seq=0,cacheUsed=0;const queue=[],jobs=new Map(),cache=new Map(),retry=new Map();
 const countLegacy=()=>{try{return Math.max(0,Math.min(2,Number(legacyPending())||0))}catch(_){return 2}};
 const doc=deps.document||globalThis.document;
 const allowed=()=>{try{return enabled&&!!fetcher&&!!crypt?.subtle&&!doc?.hidden&&!!permit()&&getContext()?.state==='running'}catch(_){return false}};
 const readyOld=()=>{try{return !!legacyReady()}catch(_){return false}};
 function removeQueued(j){const i=queue.indexOf(j);if(i>=0)queue.splice(i,1)}
 function resolve(j,value){if(j.resolved)return;j.resolved=true;clearTimeout(j.timer);j.resolve(value)}
 function detach(j){if(jobs.get(j.key)===j)jobs.delete(j.key)}
 function cancel(j){j.controller.abort();removeQueued(j);detach(j);resolve(j,null)}
 function cancelPending(){for(const j of [...jobs.values()])cancel(j)}
 function clear(){epoch++;cancelPending();cache.clear();retry.clear();cacheUsed=0;ctx=getContext()}
 function sync(){const c=getContext();if(c!==ctx)clear()}
 function still(j){return !j.controller.signal.aborted&&j.epoch===epoch&&j.ctx===getContext()&&allowed()}
 function evict(n){while(cacheUsed+n>budget&&cache.size){const k=cache.keys().next().value,q=cache.get(k);cache.delete(k);cacheUsed-=q.bytes}}
 function peek(k){sync();if(!allowed()||!entries.has(k))return null;const q=cache.get(k);if(!q)return null;cache.delete(k);cache.set(k,q);return q.buffer}
 async function perform(j){const e=entries.get(j.key),signal=j.controller.signal;try{if(!still(j)||!readyOld())return null;
  const res=await fetcher(origin+'/'+e.object,{method:'GET',credentials:'omit',mode:'cors',redirect:'error',signal});
  if(!still(j)||res.status!==200||res.headers.get('Content-Type')?.split(';')[0].trim().toLowerCase()!=='audio/wav'||res.headers.get('X-Asset-SHA256')!==e.sha256){try{await res.body?.cancel()}catch(_){}throw Error('response')}
  const bytes=await exactBody(res,e.bytes,signal);if(!still(j)||!riff(bytes)||hex(await crypt.subtle.digest('SHA-256',bytes))!==e.sha256)throw Error('digest/format');if(!still(j))return null;
  const b=await decode(j.ctx,bytes.buffer);if(!still(j)||!b||!Number.isSafeInteger(b.length)||b.length<=0||!Number.isSafeInteger(b.numberOfChannels)||b.numberOfChannels<1||b.numberOfChannels>2||!Number.isFinite(b.sampleRate)||b.sampleRate<8000||b.sampleRate>192000)throw Error('decode');
  const n=b.length*b.numberOfChannels*4;if(!Number.isSafeInteger(n)||n>budget)throw Error('decoded budget');evict(n);cache.set(j.key,{buffer:b,bytes:n});cacheUsed+=n;retry.delete(j.key);return b
 }catch(_){if(still(j))retry.set(j.key,clock()+2000);return null}}
 function pump(){sync();if(!allowed()){cancelPending();return}if(!readyOld())return;
  queue.sort((a,b)=>a.priority-b.priority||a.seq-b.seq);
  while(active<2-countLegacy()&&queue.length){const j=queue.shift();if(!still(j)){cancel(j);continue}active++;
   // The lease covers actual fetch, digest and decoding. Caller timeout and abort can return null immediately;
   // an uncooperative fetch/decode retains this lease until it settles, never exceeding two new leases.
   perform(j).then(v=>resolve(j,v),()=>resolve(j,null)).finally(()=>{detach(j);active--;pump()})}
 }
 const waitCaller=(j,signal)=>{if(signal?.aborted)return Promise.resolve(null);j.waiters++;return new Promise(resolve=>{let done=false;const finish=v=>{if(done)return;done=true;signal?.removeEventListener('abort',abort);j.waiters--;resolve(v)},abort=()=>{finish(null);if(!j.waiters&&!j.resolved)cancel(j)};signal?.addEventListener('abort',abort,{once:true});j.promise.then(finish,()=>finish(null))})};
 function load(key,{signal,priority=1,timeoutMs=7000}={}){
  sync();if(!allowed()||!entries.has(key)||signal?.aborted||!Number.isFinite(priority)||!Number.isFinite(timeoutMs)||timeoutMs<1||timeoutMs>15000)return Promise.resolve(null);
  const b=peek(key);if(b)return Promise.resolve(b);if((retry.get(key)||0)>clock())return Promise.resolve(null);
  let j=jobs.get(key);if(j){j.priority=Math.min(j.priority,priority);pump();return waitCaller(j,signal)}
  if(queue.length>=64)return Promise.resolve(null);const controller=new AbortController();let resolveJob;const promise=new Promise(r=>resolveJob=r);j={key,controller,ctx,epoch,priority,seq:seq++,resolve:resolveJob,promise,resolved:false,timer:null,waiters:0};j.timer=setTimeout(()=>cancel(j),timeoutMs);jobs.set(key,j);queue.push(j);pump();return waitCaller(j,signal)
 }
 // Adapter should call tick on existing audio scheduler and cancelPending immediately on hidden/mute/title/room teardown.
 // Clear on AudioContext replacement. Retain warmed buffers (never replay stale queued events). Existing old sfWarm
 // must subtract pending() to obtain a combined global cap with old stock; without that adapter, cap is new-only.
 return Object.freeze({load,peek,tick:pump,cancelPending,clear,pending:()=>active,stats:()=>({active,queued:queue.length,ready:cache.size,cacheBytes:cacheUsed,enabled})})
}
