// Isolated browser test only. No game page, save, credentials, writes or new R2 objects.
// Offline fixture self-test uses exact local source bytes; live mode strictly two approved URLs.
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import crypto from 'node:crypto';import{spawn}from'node:child_process';import{fileURLToPath}from'node:url';
const R=path.dirname(fileURLToPath(import.meta.url)),mode=process.argv[2];if(!['--live','--offline-fixture'].includes(mode))throw Error('explicit test mode required');
const LOCAL=mode==='--offline-fixture',BASE='https://gwanwoo3456-pixel.github.io/ojaegyu/',ORIGIN=new URL(BASE).origin,LOGICAL='ui/action149/choice-ochre.webp',FALLBACK=BASE+LOGICAL,SHA='49b072434d97d44158586f5e720f5454b0cc8944fd3c7cc9391d142ea58d55e1',SIZE=23690,READER='https://ojaegyu-visual-reader.gwanwoo3456.workers.dev',OBJECT='assets/'+SHA+'/'+LOGICAL,LIVE=READER+'/'+OBJECT,FIXTURE=BASE+'__r2_cdp_qa__.html',MODULE=BASE+'__r2_cdp_client__.mjs';
const source=fs.readFileSync(path.join(R,'visual-reader.mjs'));const digest=b=>crypto.createHash('sha256').update(b).digest('hex');if(digest(source)!=='46597348a353739da289c42c39ca18aa61695a8fbc2c40079bf868825c6bb6fe')throw Error('client hash');
const blob=LOCAL?fs.readFileSync(path.join(R,'fixture-choice.webp')):null;if(LOCAL&&(digest(blob)!==SHA||blob.length!==SIZE))throw Error('fixture source hash');
const report={local_mock:LOCAL,actual_game_started:false,remote_changed:false,results:[],requests:[],errors:[],pass:false};let phase='setup',browser,ws;
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'ojaegyu-cdp-only-'));const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
 const chrome=process.env.CHROME_BIN||'/usr/bin/google-chrome';
 browser=spawn(chrome,['--headless','--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--disable-component-update','--disable-default-apps','--no-first-run','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
 const portFile=path.join(profile,'DevToolsActivePort');for(let i=0;i<80&&!fs.existsSync(portFile);i++)await sleep(100);if(!fs.existsSync(portFile))throw Error('local Chrome debugger unavailable');
 const[port,suffix]=fs.readFileSync(portFile,'utf8').trim().split('\n');ws=new WebSocket('ws://127.0.0.1:'+port+suffix);await new Promise((res,rej)=>{ws.addEventListener('open',res,{once:true});ws.addEventListener('error',rej,{once:true})});
 let id=0,sessionId,waiters=new Map();
 const send=(method,params={},sid)=>new Promise((resolve,reject)=>{const idx=++id;const timer=setTimeout(()=>{waiters.delete(idx);reject(Error('CDP '+method+' timeout'))},12000);waiters.set(idx,{resolve,reject,timer});ws.send(JSON.stringify({id:idx,method,params,...(sid?{sessionId:sid}:{})}))});
 function headers(h,n){for(const[k,v]of Object.entries(h||{}))if(k.toLowerCase()===n.toLowerCase())return String(v);return null}
 ws.addEventListener('message',ev=>{const a=JSON.parse(ev.data);if(a.id){const q=waiters.get(a.id);if(q){clearTimeout(q.timer);waiters.delete(a.id);a.error?q.reject(Error('CDP command failed')):q.resolve(a.result)}}else if(a.method==='Fetch.requestPaused'){
  (async()=>{const p=a.params,req=p.request,u=req.url,fulfill=(body,contentType,additional=[])=>send('Fetch.fulfillRequest',{requestId:p.requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:contentType},...additional],body:Buffer.from(body).toString('base64')},a.sessionId),fail=()=>send('Fetch.failRequest',{requestId:p.requestId,errorReason:'Failed'},a.sessionId);
   if(u===FIXTURE)return fulfill('<!doctype html><link rel="icon" href="data:,"><main></main>','text/html; charset=utf-8');
   if(u===MODULE)return fulfill(source,'application/javascript; charset=utf-8');
   if(u===LIVE||u===FALLBACK){
    const credential=!!(headers(req.headers,'authorization')||headers(req.headers,'cookie'));report.requests.push({phase,url:u,method:req.method,origin:headers(req.headers,'origin'),credential});
    if(req.method!=='GET'||credential){report.errors.push('unsafe_request');return fail()}
    if(u===LIVE&&phase==='forced_failure')return fail();
    if(LOCAL)return fulfill(blob,'image/webp',u===LIVE?[{name:'Access-Control-Allow-Origin',value:ORIGIN},{name:'Content-Length',value:String(SIZE)}]:[]);
    return send('Fetch.continueRequest',{requestId:p.requestId},a.sessionId);
   }
   if(u.startsWith('data:')||u.startsWith('blob:'))return send('Fetch.continueRequest',{requestId:p.requestId},a.sessionId);
   report.errors.push('unexpected_url_blocked');return fail();
  })().catch(()=>report.errors.push('CDP_intercept_error'));
 }else if(a.method==='Network.responseReceived'&&(a.params.response.url===LIVE||a.params.response.url===FALLBACK))report.requests.push({phase,response:a.params.response.url,status:a.params.response.status});
 else if(a.method==='Runtime.exceptionThrown')report.errors.push('unexpected_js_exception');
 });
 const target=await send('Target.createTarget',{url:'about:blank'});sessionId=(await send('Target.attachToTarget',{targetId:target.targetId,flatten:true})).sessionId;
 const c=(m,p={})=>send(m,p,sessionId);
 await c('Page.enable');await c('Runtime.enable');await c('Network.enable');await c('Network.setCacheDisabled',{cacheDisabled:true});await c('Network.setBypassServiceWorker',{bypass:true});await c('Fetch.enable',{patterns:[{urlPattern:'*',requestStage:'Request'}]});
 await c('Page.navigate',{url:FIXTURE});for(let i=0;i<40;i++){const r=await c('Runtime.evaluate',{expression:'document.readyState+":"+location.origin',returnByValue:true});if(r.result?.value==='complete:'+ORIGIN)break;if(i===39)throw Error('fixture navigation failed');await sleep(100)}
 const expression='(async()=>{const{createVisualReader,disabledVisualRelease}=await import('+JSON.stringify(MODULE)+');window.qa=async(disabled)=>{const q=createVisualReader(disabled?disabledVisualRelease:'+JSON.stringify({readerOrigin:READER,entries:[{logical:LOGICAL,object:OBJECT,sha256:SHA,bytes:SIZE,contentType:'image/webp'}]})+');const z=await q.loadSet([{logical:'+JSON.stringify(LOGICAL)+',fallback:'+JSON.stringify(LOGICAL)+'}],{timeoutMs:7000});const u=z.urls['+JSON.stringify(LOGICAL)+'],im=new Image();im.src=u;try{await im.decode();const res=await fetch(u,{credentials:"omit",redirect:"error"});if(!res.ok)throw Error("image_read");const b=await res.arrayBuffer(),sha=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");return {mode:z.mode,bytes:b.byteLength,sha,w:im.naturalWidth,h:im.naturalHeight,blob:im.src.startsWith("blob:"),secure:isSecureContext,origin:location.origin}}finally{z.dispose()}};return true})()';
 const ready=await c('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(ready.exceptionDetails||ready.result?.value!==true)throw Error('fixture JS setup failed');
 async function test(p,disabled,expected){phase=p;const r=await c('Runtime.evaluate',{expression:'window.qa('+disabled+')',awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(p+' browser image read/decode failed');const x=r.result.value;report.results.push({phase,...x});if(x.mode!==expected||x.blob!==(expected==='remote')||x.sha!==SHA||x.bytes!==SIZE||x.w!==194||x.h!==110||!x.secure||x.origin!==ORIGIN)throw Error(p+' verification mismatch')}
 await test('actual_live',false,'remote');
 if(!report.requests.some(x=>x.phase==='actual_live'&&x.url===LIVE&&x.origin===ORIGIN&&!x.credential)||!report.requests.some(x=>x.phase==='actual_live'&&x.response===LIVE&&x.status===200))throw Error('live origin/status not proven');
 await test('forced_failure',false,'fallback');
 if(!report.requests.some(x=>x.phase==='forced_failure'&&x.response===FALLBACK&&x.status===200))throw Error('fallback not proven');
 await test('disabled',true,'fallback');if(report.requests.some(x=>x.phase==='disabled'&&x.url===LIVE))throw Error('disabled remote request');
 if(report.errors.length)throw Error('fixture errors');report.pass=true;
}catch(e){report.stop=String(e?.message||'unknown').slice(0,160)}
finally{ws?.close();if(browser){browser.kill('SIGTERM');await new Promise(r=>{browser.once('exit',r);setTimeout(r,1000)})}try{fs.rmSync(profile,{recursive:true,force:true})}catch{}fs.writeFileSync(path.join(R,LOCAL?'cdp-offline-result.json':'cdp-live-result.json'),JSON.stringify(report,null,2))}
console.log(JSON.stringify(report,null,2));if(!report.pass)process.exitCode=1;
