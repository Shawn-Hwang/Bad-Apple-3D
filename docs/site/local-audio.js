// Optional soundtrack for the Chinese web player. No network or persistent storage.
(function(){
  "use strict";
  const lead=1455/44100;
  function reelEdits(chapters){
    // src/proof.py uses the original 60 Hz cut points, even on the 30 Hz preview.
    const spans=[];
    for(const {first, last, offset} of chapters){
      const shift=first-1-offset;
      const end=(offset+last-first+1)/60;
      if(spans.at(-1)?.shift===shift)spans.at(-1).end=end;
      else spans.push({start:offset/60,end,shift});
    }
    return spans.map(({start,end,shift},i)=>({
      start:start-(i?0.05:0),end:end+(i<spans.length-1?0.05:0),
      shift:shift/60+lead,fadeIn:i?0.1:0.05,fadeOut:i<spans.length-1?0.1:0.32
    }));
  }

  // Schedule the remaining portions of the take, with the same 100 ms crossfades
  // as the production edit. A seek into a fade starts at its actual gain.
  function schedule(ctx,output,buffer,edits,position,rate){
    const sources=[];
    const now=ctx.currentTime;
    const at=t=>now+(t-position)/rate;
    for(const cut of edits){
      const {start,end,shift,fadeIn,fadeOut}=cut;
      const left=Math.max(start,position);
      const right=Math.min(end,buffer.duration-shift);
      if(right<=left)continue;
      const source=ctx.createBufferSource();
      source.buffer=buffer;
      source.playbackRate.value=rate;
      const mix=ctx.createGain();
      source.connect(mix).connect(output);
      const envelope=t=>Math.min(1,(t-start)/fadeIn,(end-t)/fadeOut);
      mix.gain.setValueAtTime(envelope(left),at(left));
      for(const time of [start+fadeIn,end-fadeOut]){
        if(time>left&&time<right)mix.gain.linearRampToValueAtTime(1,at(time));
      }
      mix.gain.linearRampToValueAtTime(envelope(right),at(right));
      source.start(at(left),left+shift,right-left);
      sources.push(source);
    }
    return {
      time:()=>position+(ctx.currentTime-now)*rate,
      stop:()=>sources.forEach(source=>{source.stop();source.disconnect()})
    };
  }

  window.createLocalAudio=function(chapters){
    const cuts=reelEdits(chapters);
    const panels=new Set();
    let ctx,output,buffer,active,scheduled,loading=false,name="",error="",volume=.8;
    function stop(){
      scheduled?.stop();
      scheduled=null;
    }
    function sync(){
      stop();
      if(!buffer||!active)return;
      const {video,type}=active;
      if(video.paused||video.ended||video.seeking||video.readyState<2)return;
      const reel=type==="study";
      const preEdited=reel&&Math.abs(buffer.duration-cuts.at(-1).end)<1;
      const edits=reel&&!preEdited?cuts:[{
        start:0,end:video.duration,shift:type==="film" ? .033 : 0,fadeIn:.008,fadeOut:.03
      }];
      if(ctx.state==="suspended")ctx.resume().catch(()=>{});
      scheduled=schedule(ctx,output,buffer,edits,video.currentTime,video.playbackRate);
    }
    function clear(){
      stop();
      buffer=null;
      name=error="";
      if(ctx)ctx.close().catch(()=>{});
      ctx=output=null;
      refresh();
    }
    async function choose(file){
      if(!file||loading)return;
      loading=true;
      error="";
      refresh();
      try{
        if(!ctx){
          ctx=new AudioContext();
          output=ctx.createGain();
          output.gain.value=volume;
          output.connect(ctx.destination);
        }
        await ctx.resume();
        const decoded=await ctx.decodeAudioData(await file.arrayBuffer());
        buffer=decoded;
        name=file.name;
        sync();
      }catch{
        error="音频读取失败，请尝试 MP3 或 WAV。";
      }finally{
        loading=false;
        refresh();
      }
    }
    function refresh(){
      for(const panel of panels){
        panel.pick.textContent=loading?"正在读取…":buffer?"更换音频":"添加本地音频";
        panel.pick.disabled=panel.remove.disabled=loading;
        panel.remove.hidden=panel.slider.hidden=!buffer;
        panel.slider.value=volume;
        panel.status.textContent=error||(buffer?"本地音频":"默认静音");
        panel.status.title=name;
      }
    }
    function attach(video,type,holder){
      const group=document.createElement("div");
      group.className="soundtrack";
      group.innerHTML='<span role="status"></span><input type="file" accept="audio/*,.m4a,.ogg,.flac" hidden><button type="button" class="selectTrack" title="选择与正片对齐的完整音轨，仅在此设备播放">添加本地音频</button><input type="range" min="0" max="1" step=".01" aria-label="本地音量" hidden><button type="button" class="removeTrack" hidden>移除音频</button>';
      const file=group.querySelector('[type=file]');
      const panel={video,type,status:group.querySelector("span"),pick:group.querySelector(".selectTrack"),
        remove:group.querySelector(".removeTrack"),slider:group.querySelector('[type=range]')};
      panel.pick.onclick=()=>file.click();
      file.onchange=()=>{choose(file.files[0]);file.value=""};
      panel.remove.onclick=clear;
      panel.slider.oninput=()=>{
        volume=Number(panel.slider.value);
        if(output)output.gain.setTargetAtTime(volume,ctx.currentTime,.01);
        for(const p of panels)p.slider.value=volume;
      };
      holder.prepend(group);
      panels.add(panel);
      refresh();
      const events=new AbortController();
      function on(kind,action){video.addEventListener(kind,action,{signal:events.signal})}
      function deactivate(){if(active===panel){active=null;stop()}}
      on("playing",()=>{active=panel;sync()});
      for(const event of ["pause","waiting","seeking","ended","emptied","error"])on(event,deactivate);
      on("ratechange",()=>{if(active===panel)sync()});
      on("timeupdate",()=>{
        if(active===panel&&scheduled&&Math.abs(video.currentTime-scheduled.time())>.09)sync();
      });
      if(!video.paused&&video.readyState>=3){active=panel;sync()}
      return ()=>{
        deactivate();
        events.abort();
        panels.delete(panel);
        group.remove();
      };
    }
    return {attach,clear};
  };
})();
