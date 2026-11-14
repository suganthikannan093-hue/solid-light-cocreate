// v4 primary XR demo: full product flow in the IWER Quest 3 emulator with hand input.
// Narration windows are reserved only while LUMA (the in-app voice) is silent; LUMA's lines are logged in page time
// so render-xr-demo-v4.py can place every narration clip with >= 0.3 s of silence on each side.
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
const clips=Object.fromEntries(JSON.parse(readFileSync('docs/submission/xr-voice-timing-v4.json','utf8')).map(c=>[c.id,c]));
const device='hand-right',home={x:.2,y:1.35,z:-.3},headHome={x:0,y:1.6,z:0},events=[],anchors=[];
function cli(domain,action,input,extra=[]){
 const args=['@iwsdk/cli',domain,action];
 if(typeof input==='string'&&domain==='browser'&&action==='run')args.push(input,'--timeout','45000');
 else if(input)args.push('--input-json',JSON.stringify(input));
 args.push(...extra);
 const r=JSON.parse(execFileSync('npx',args,{encoding:'utf8',timeout:90000,maxBuffer:64*1024*1024}));
 if(!r.ok)throw Error(JSON.stringify(r));
 return r.data?.result;
}
const sleep=ms=>{if(ms>0)Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,Math.ceil(ms));};
function q(x,y,z,o){let dx=x-o.x,dy=y-o.y,dz=z-o.z;const l=Math.hypot(dx,dy,dz);dx/=l;dy/=l;dz/=l;const a=[dy,-dx,0,1-dz],n=Math.hypot(...a);return {x:a[0]/n,y:a[1]/n,z:0,w:a[3]/n};}
const P={replay:[.2,1.45,-1.62],help:[.18,1.02,-1.45],next:[-.78,1.02,-1.45],settings:[.82,1.02,-1.45],how:[1.19,1.02,-1.45],contrast:[-.26,1.37,-1.25]};
let offset=0; // page performance.now() minus Date.now()
let capStart=0; // page time of the first video frame
const t=()=>(Date.now()+offset-capStart)/1000; // capture-relative seconds
const mark=(id,extra={})=>{events.push({id,t:+t().toFixed(3),...extra});console.log(t().toFixed(2),id);};
function press(name,origin=home){cli('xr','set-transform',{device,position:origin,orientation:q(...P[name],origin)});cli('xr','select',{device,duration:.2});mark('press:'+name);}
function headTo(position,target,duration){cli('xr','animate-to',{device:'headset',position,orientation:target?q(...target,position):{x:0,y:0,z:0,w:1},duration});}
const boardPos=(u,v)=>({x:-.72+(u-.5)*1.28,y:1.45+(v-.5)*.64,z:-.3});
function loop(x0,x1,y1=.39,y0=.18){
 cli('xr','set-transform',{device,position:boardPos(x0,y0),orientation:{x:0,y:0,z:0,w:1}});
 cli('xr','set-select-value',{device,value:1,duration:.2});mark('pinch');
 for(const [u,v] of [[x1,y0],[x1,y1],[x0,y1],[x0,y0]])cli('xr','animate-to',{device,position:boardPos(u,v),duration:.7});
 mark('loop-closed');
}
function release(){cli('xr','set-select-value',{device,value:0,duration:.2});mark('release');}
// A narration window: the clip is anchored here and the scene is held until it can finish plus a margin.
function narrate(id,during=()=>{},tail=.45){const start=t()+.35;anchors.push({id,anchor:+start.toFixed(3)});mark('narrate:'+id);during();const end=start+clips[id].audioSeconds+tail;sleep((end-t())*1000);}
function calibrate(){const a=Date.now();const r=cli('browser','run','scripts/page-now.mjs');const b=Date.now();offset=r.now-(a+b)/2;return r;}
const started=Date.now();
if(cli('xr','status').sessionActive)cli('xr','exit');
console.log(JSON.stringify(cli('browser','run','scripts/prepare-level1.mjs')));
cli('browser','run','scripts/xr-voice-log.mjs');
try{cli('browser','run','scripts/wait-voice-cycle.mjs');}catch{} // LUMA's Level 1 onboarding line plays before capture
cli('xr','enter');cli('xr','set-input-mode',{mode:'hand'});
cli('xr','set-device-state',{state:{headset:{position:headHome,orientation:{x:0,y:0,z:0,w:1}}}});
cli('xr','set-transform',{device,position:home,orientation:q(-.72,1.45,-1.65,home)});
sleep(Math.max(0,11500-(Date.now()-started))); // let the automatic ghost example finish so Replay example is available
cli('browser','run','scripts/xr-voice-log.mjs');
const capture=cli('browser','run','scripts/xr-capture-start.mjs');
calibrate();capStart=cli('browser','run','scripts/page-now.mjs').captureStarted;calibrate();
const states={};
try{
 // 1. Hook over the gold example cursor (Replay example).
 narrate('n1-hook',()=>{press('replay');});
 // 2. Help replays LUMA's spoken onboarding line (LUMA speaks, narrator silent).
 press('help');states.help=cli('browser','run','scripts/wait-voice-cycle.mjs');mark('luma-done:'+states.help.cue);
 // 3. First Bridge: draw while narrating, release only after the narration ends.
 narrate('n3-draw',()=>loop(.02,.97),.3);release();
 states.level1=cli('browser','run','scripts/wait-level-complete-quiet.mjs');mark('luma-done:level1');if(states.level1.phase!=='level-complete')throw Error('Level 1 crossing missing');
 // 4. The solid, then Inspect Depth: lean and look right at LUMA's side-silhouette panel.
 narrate('n4-solid-depth',()=>{sleep(4800);mark('inspect-depth');headTo({x:.3,y:1.55,z:-.45},[1.2,1.5,-1.95],1.6);},.9);
 headTo(headHome,null,1.1);mark('head-home');
 // 5. How LUMA thinks: open, lean in to read, close.
 narrate('n6-how',()=>{press('how');headTo({x:0,y:1.45,z:-.55},[0,1.38,-1.22],1.2);mark('lean-how');},.6);
 headTo(headHome,null,1);press('how');
 // 6. Incomplete Span: LUMA introduces the chapter.
 press('next');states.chapter2=cli('browser','run','scripts/wait-voice-cycle.mjs');mark('luma-done:'+states.chapter2.cue);
 narrate('n7-chapter2',()=>loop(.02,.59),.3);release();
 states.short=cli('browser','run','scripts/wait-needs-user-quiet.mjs');mark('luma-done:needs-user');if(!states.short.failures.includes('DISCONNECTED_SPAN'))throw Error('Level 2 diagnosis missing');
 narrate('n8-repair',()=>loop(.02,.97),.3);release();
 states.level2=cli('browser','run','scripts/wait-level-complete-quiet.mjs');mark('luma-done:level2');if(states.level2.phase!=='level-complete')throw Error('Level 2 crossing missing');
 // 7. Settings menu: lean in, toggle High contrast on and off, close.
 const near={x:.12,y:1.3,z:-.78};
 narrate('n9-settings',()=>{press('settings');headTo({x:0,y:1.5,z:-.45},[0,1.4,-1.25],1.1);mark('lean-settings');press('contrast',near);sleep(1800);press('contrast',near);},.5);
 headTo(headHome,null,1);cli('xr','set-transform',{device,position:home,orientation:q(-.72,1.45,-1.65,home)});press('settings');
 // 8. Outro on the finished crossing.
 narrate('n10-outro',()=>{},1.4);
 const stop=cli('browser','run','scripts/xr-capture-stop-v4.mjs');
 writeFileSync('.tmp/xr-screencast-stop','1');
 const voice=[];let open=null;
 for(const e of stop.voiceLog){if(e.cue){open={cue:e.cue,start:(e.t-stop.started)/1000};}else if(open){voice.push({...open,end:(e.t-stop.started)/1000});open=null;}}
 const duration=stop.seconds;
 if(duration>=178)throw Error('XR capture exceeded three-minute budget: '+duration);
 writeFileSync('docs/submission/xr-demo-v4-timeline.json',JSON.stringify({pass:true,duration,capture,stop:{...stop,voiceLog:undefined},clockOffsetMs:offset,anchors,lumaVoice:voice.filter(v=>v.end>0),rawVoiceLog:stop.voiceLog.map(e=>({...e,t:(e.t-stop.started)/1000})),events,states,at:new Date().toISOString()},null,2));
 console.log(JSON.stringify({pass:true,duration,luma:voice.filter(v=>v.end>0),anchors}));
}catch(error){
 writeFileSync('docs/submission/xr-demo-v4-timeline.json',JSON.stringify({pass:false,error:String(error),events,anchors,states,at:new Date().toISOString()},null,2));
 throw error;
}
