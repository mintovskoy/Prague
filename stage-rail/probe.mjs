import {spawn} from "node:child_process";
import {mkdirSync, writeFileSync, readFileSync} from "node:fs";
import {join, dirname} from "node:path";
import {fileURLToPath} from "node:url";
import {createHash} from "node:crypto";
import {setTimeout as sleep} from "node:timers/promises";
const root=dirname(dirname(fileURLToPath(import.meta.url)));
if(!readFileSync(join(root,"config","sources.json"), "utf8").includes("162.0.1")) throw Error("Unexpected test directory");
const browser=join(root,"obj","dist","prague-rail","prague.exe");
const hash=createHash("sha256").update(readFileSync(browser)).digest('hex');
if(JSON.parse(readFileSync(join(root,"logs","verified-rail.json"),"utf8")).sha256["prague.exe"]!==hash) throw Error("Run package audit before smoke test");
const requested=process.argv[2] || "default";
if (!["default","ru","en-US"].includes(requested)) throw Error("Invalid locale");
const smoke=process.argv[3];
if (smoke&&!/^qa-smoke-[a-zA-Z0-9_-]+$/.test(smoke)) throw Error("Invalid run");
const run=join(root,"stage-rail",smoke||("qa-browser-"+Date.now()+"-"+requested));
// Privileged internal pages need the Mozilla test opt-in only for this offline ephemeral process on an OS-allocated loopback port. No user profile, external tabs or persisted preference.
const env={...Object.fromEntries(Object.entries(process.env).filter(([key])=>/^(SystemRoot|SystemDrive|windir|programfiles.*|path|pathext|comspec|number_of_processors|processor_.*|public|os|username|computername)$/i.test(key))),MOZ_REMOTE_ALLOW_SYSTEM_ACCESS:"1",MOZ_CRASHREPORTER_DISABLE:"1",MOZ_NO_REMOTE:"1",MOZ_HEADLESS:"1"};
for(const [key,folder] of Object.entries({APPDATA:"roaming",LOCALAPPDATA:"local",TMP:"temp",TEMP:"temp",USERPROFILE:"home",HOME:"home"})){
 env[key]=join(run,folder); mkdirSync(env[key],{recursive:true});
}
for (const folder of ["Desktop","Downloads","Documents"]) mkdirSync(join(env.USERPROFILE,folder),{recursive:true});
const profile=join(run,"profile");
if(!smoke){
  mkdirSync(profile);
  writeFileSync(join(profile,"prefs.js"),readFileSync(join(root,"stage-rail","first-run.prefs")));
}
// Match a normal startup: WebDriver normally switches off the built-in new-tab app.
writeFileSync(join(profile,"user.js"),'user_pref("remote.prefs.recommended", false);\nuser_pref("browser.newtabpage.activity-stream.testing.shouldInitializeFeeds", true);\n'+(requested==="default"?"":'user_pref("intl.locale.requested", "' +requested+ '");\n'));
console.log("Offline isolated test:",run);
const proc=spawn(browser,['--new-instance','-profile',profile,'--headless','--offline','--remote-debugging-port','0','about:newtab'],{env,cwd:run,windowsHide:true,stdio:['ignore','pipe','pipe']});
let log='';for(const pipe of [proc.stdout,proc.stderr])pipe.on('data',b=>log+=b.toString());
let serial=0,ws;const pending=new Map();
function call(method,params={}){const id=++serial;return new Promise((resolve,reject)=>{
 const timer=setTimeout(()=>{pending.delete(id);reject(Error('Timeout: '+method))},12000);
 pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params}));
})}
try{
 let port;
 for(let i=0;i<90&&!port;i++){
  await sleep(150);
  if(proc.exitCode!==null)throw Error("Early exit "+proc.exitCode);
  const match=log.match(/WebDriver BiDi listening on ws:\/\/(?:127.0.0.1|localhost):(\d+)/i);
  if(match)port=match[1];
 }
 if(!port) throw Error("No BiDi endpoint");
 ws=new WebSocket("ws://127.0.0.1:"+port+"/session");
 await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
 ws.onmessage=(e)=>{const r=JSON.parse(e.data); const p=pending.get(r.id);if(!p)return;
  clearTimeout(p.timer);pending.delete(r.id);if(r.error)p.reject(Error(r.error+': '+r.message));else p.resolve(r.result)};
 const session=await call("session.new",{capabilities:{alwaysMatch:{}}});
 console.log('Spawned',browser,'PID',proc.pid,'session window',session.capabilities.browserName,session.capabilities.browserVersion);
 await sleep(1600); const {contexts}=await call("browsingContext.getTree",{maxDepth:0});
 console.log(contexts.map(c=>c.url));


 const chrome=(await call('browsingContext.getTree',{maxDepth:0,'moz:scope':'chrome'})).contexts.find(c=>c.url==='chrome://browser/content/browser.xhtml');
 if (!chrome) throw Error("Missing chrome");
 const cc=chrome.context;
 async function ev(expr){
  const r=await call("script.evaluate",{target:{context:cc},expression:expr,awaitPromise:true});
  if(r.type==="exception") throw Error(r.exceptionDetails.text);
  return r.result.value;
 }
 async function capture(name){
  const png=Buffer.from((await call("browsingContext.captureScreenshot",{context:cc})).data,"base64");
  writeFileSync(join(run,name+".png"),png);
 }
 const status=JSON.parse(await ev('JSON.stringify({exe:Services.dirsvc.get("XREExeF",Ci.nsIFile).path,profile:Services.dirsvc.get("ProfD",Ci.nsIFile).path,inline:SidebarController.sidebarContainer.parentNode.id,open:SidebarController.currentID})'));
 console.log("Actual running Rail",JSON.stringify(status));
 if(status.exe.toLowerCase()!==browser.toLowerCase()||status.profile.toLowerCase()!==profile.toLowerCase()||status.inline!=="TabsToolbar"||status.open)throw Error("Unexpected launch target");
 if(smoke){
   await capture("smoke");
   writeFileSync(join(run,"verified-launch.json"),JSON.stringify(status,null,2)+"\n");
   console.log("SMOKE PASSED",run);
 } else {
   const {runChecks}=await import("./suite.mjs");
   const pointerClick=async ([x,y])=>call("input.performActions",{context:cc,actions:[{
     type:"pointer",id:"rail-mouse",parameters:{pointerType:"mouse"},actions:[
       {type:"pointerMove",origin:"viewport",x:Math.round(x),y:Math.round(y),duration:0},
       {type:"pointerDown",button:0},{type:"pointerUp",button:0}
     ]
   }]});
   await runChecks({ev,capture,sleep,requested,pointerClick});
 }
}finally{
 if(ws&&ws.readyState===1){try{await Promise.race([call('browser.close'),sleep(1100)]);}catch{}ws.close()}
 for(const p of pending.values())clearTimeout(p.timer);
 if(proc.exitCode===null)await Promise.race([new Promise(r=>proc.once('exit',r)),sleep(2500)]);
 if(proc.exitCode===null)proc.kill();
 writeFileSync(join(run,"browser.log"),log);
}