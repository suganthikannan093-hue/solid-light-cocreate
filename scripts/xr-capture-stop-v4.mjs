import {writeFile,mkdir} from 'node:fs/promises';
import path from 'node:path';
// Stops the canvas + WebAudio capture and returns LUMA's voice log, all in page time.
export default async function({frame,workspaceRoot}){
 const raw=path.join(workspaceRoot,'docs/submission/recordings/solid-light-xr-demo-v4-raw.webm');
 const audioPath=path.join(workspaceRoot,'.tmp/xr-demo-v4-game-audio.webm');
 await mkdir(path.join(workspaceRoot,'.tmp'),{recursive:true});
 const result=await frame.evaluate(()=>new Promise((resolve,reject)=>{
  const cap=window.__xrCapture;if(!cap){reject(Error('XR capture was not started'));return;}
  const stoppedAt=performance.now();
  cap.rec.onstop=()=>{const blob=new Blob(cap.chunks,{type:cap.mime||'video/webm'});const reader=new FileReader();reader.onload=()=>resolve({dataUrl:String(reader.result),started:cap.started,stoppedAt,seconds:(stoppedAt-cap.started)/1000,width:cap.width,height:cap.height,bytes:blob.size,voiceLog:window.__voiceLog||[]});reader.onerror=()=>reject(Error('XR capture read failed'));reader.readAsDataURL(blob);};
  cap.rec.stop();
 }));
 await writeFile(raw,Buffer.from(result.dataUrl.split(',')[1],'base64'));
 let audio='';
 try{audio=await frame.evaluate(()=>window.solidLight.stopAudioCapture());if(audio)await writeFile(audioPath,Buffer.from(audio.split(',')[1],'base64'));}catch{}
 delete result.dataUrl;
 return {...result,raw:'docs/submission/recordings/solid-light-xr-demo-v4-raw.webm',gameAudio:audio?'.tmp/xr-demo-v4-game-audio.webm':''};
}
