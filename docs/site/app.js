(function runSite(){
  "use strict";
  const $=selector=>document.querySelector(selector), all=selector=>Array.from(document.querySelectorAll(selector));
  const {chapters,versions,prompts,docs}=window.PROJECT_DATA;
  const settings=window.PROJECT_CONFIG;
  const privateView=document.documentElement.dataset.edit==='studio';
  const media=new URL("media/",document.currentScript.src);
  const url=name=>new URL(name,media).href;
  const params=new URLSearchParams(location.search);
  const saved=(key)=>{try{return localStorage.getItem(key)}catch{return null}};
  let lang=params.get('lang')||saved('ba3d-language')||(!privateView&&!navigator.language.startsWith("zh")?"en":"zh");
  if(lang!=="en")lang="zh";
  const txt=(zh,en)=>lang==="zh"?zh:en;
  const pad=n=>String(n).padStart(2,'0');
  const clock=t=>pad(Math.floor(t/60))+':'+pad(Math.floor(t%60));
  const icon=name=>`<svg aria-hidden="true"><use href="#i-${name}"/></svg>`;
  function button(text,onclick){
    const el=document.createElement("button");
    el.textContent=text;el.onclick=onclick;
    return el;
  }
  function focusSelected(list){
    const el=list.querySelector(".active");
    if(!el)return;
    const a=el.getBoundingClientRect(), b=list.getBoundingClientRect();
    if(a.top<b.top||a.bottom>b.bottom)list.scrollTop+=a.top-b.top;
    if(a.left<b.left||a.right>b.right)list.scrollLeft+=a.left-b.left;
  }
  function selected(el,yes){
    el.classList.toggle("active",yes);
    el.setAttribute("aria-pressed",yes);
  }
  function setText(el,text){el.textContent=text}
  let timer;
  function toast(text){
    clearTimeout(timer);
    setText($("#toast"),text);
    $("#toast").classList.add("show");
    timer=setTimeout(()=>$("#toast").classList.remove("show"),2300);
  }
  function setMenu(show){
    $("#menu").setAttribute("aria-expanded",show);
    $("#menu").innerHTML=icon(show?"close":"menu");
    $("#nav").classList.toggle("open",show);
  }
  $("#menu").onclick=()=>setMenu(!$("#nav").classList.contains("open"));
  document.addEventListener("click",e=>{if(!e.target.closest("#menu"))setMenu(false)});
  document.addEventListener("keydown",e=>{if(e.key==="Escape")setMenu(false)});
  const anchors=all("nav a");
  function markNav(){
    let current=anchors[0];
    for(const el of anchors)if($(el.hash).getBoundingClientRect().top<110)current=el;
    if($("#download").getBoundingClientRect().top<window.innerHeight*.6)current=null;
    anchors.forEach(el=>el.classList.toggle("active",el===current));
  }
  window.addEventListener("scroll",markNav,{passive:true});
  markNav();

  // Frame numbers refer to the 60 fps Blender master.
  const frames=[565,1105,2243,3203,4963,6083,6883,7363,9763,11043,12575,12979];
  const strip=$("#stills");
  for(const d of frames){
    const t=(d-1)/60;
    const b=button("",()=>showFilm('film',t));
    b.innerHTML=`<img alt="" width="720" height="540" src="${url('still/'+d+'.webp')}"><time>${clock(t)}</time>${icon('play')}`;
    strip.append(b);
  }
  function scrollButtons(){
    $(".scroll.prev").disabled=strip.scrollLeft<2;
    $(".scroll.next").disabled=strip.scrollLeft+strip.clientWidth>=strip.scrollWidth-2;
  }
  for(const s of [-1,1])$(s<0?".scroll.prev":".scroll.next").onclick=()=>{
    strip.scrollBy({left:s*strip.clientWidth*.75,behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth"});
  };
  strip.onscroll=scrollButtons;
  new ResizeObserver(scrollButtons).observe(strip);
  scrollButtons();

  const study=$("#study"),scenes=$("#scenes");
  const start=c=>Math.ceil(c.offset/2)/30+.001;
  let chapter=0;
  const linkToShot=$("#shot");
  linkToShot.onclick=()=>showFilm('film',(chapters[chapter].first-1)/60);
  function chapterText(){
    scenes.selectedIndex=chapter;
    const item=chapters[chapter];
    const shotTime=clock((item.first-1)/60);
    linkToShot.innerHTML=icon("play")+txt("正片 ","Film ")+shotTime;
    linkToShot.title=txt("在正片中观看这一镜头","Watch this shot in the film");
    setText($("#caption"),item.note[lang]);
    all("#highlights button").forEach(b=>selected(b,Number(b.dataset.index)===chapter));
  }
  function playChapter(i){
    chapter=(i+chapters.length)%chapters.length;
    chapterText();
    study.currentTime=start(chapters[chapter]);
    study.play().catch(()=>{study.controls=true});
  }
  function chapterMenu(){
    scenes.replaceChildren(...chapters.map((c,i)=>new Option(`${pad(i+1)} / 32    ${c.title[lang]}`,i)));
    $("#highlights").replaceChildren(...[3,5,8,9,23,30].map(i=>{
      const b=button(chapters[i].title[lang],()=>playChapter(i));
      b.dataset.index=i;
      return b;
    }));
    chapterText();
  }
  study.controls=false;
  study.addEventListener("play",()=>{$("#studyPlay").hidden=true;study.controls=true});
  function matchChapter(){
    const newIndex=chapters.findLastIndex(c=>start(c)<=study.currentTime+.003);
    if(newIndex>=0&&newIndex!==chapter){chapter=newIndex;chapterText()}
  }
  study.ontimeupdate=matchChapter;
  study.onseeked=matchChapter;
  study.onerror=()=>{study.controls=true;$("#studyPlay").hidden=true;setText($("#caption"),txt("请使用支持 VP9 的浏览器观看。","Use a browser with VP9 playback support."))};
  $("#studyPlay").onclick=()=>playChapter(chapter);
  scenes.onchange=()=>playChapter(Number(scenes.value));
  $("#prev").onclick=()=>playChapter(chapter-1);
  $("#next").onclick=()=>playChapter(chapter+1);

  let version=Math.max(0,versions.findIndex(item=>item.version===params.get('version')));
  function showVersion(i,reset=true){
    version=i;
    const item=versions[i];
    for(const [field,key] of [["before","a"],["after","b"]]){
      const img=$("#"+field);
      img.src=url('evolution/'+item[key]);
      img.alt=item[field]+" · "+item.title[lang];
      setText($("#"+field+"Tag"),item[field]);
    }
    setText($("#when"),`${clock(item.time)}   /   ${item.before} → ${item.after}`);
    setText($("#changeTitle"),item.title[lang]);
    setText($("#changeNote"),item.note[lang]);
    all("#versions button").forEach((b,k)=>selected(b,k===i));
    if(reset)$("#slider").value=50;
    updateSplit();
  }
  function updateSplit(){
    const n=$("#slider").value;
    $("#split").style.setProperty("--cut",n+"%");
    $("#slider").setAttribute("aria-valuetext",`${versions[version].before} ${n}% · ${versions[version].after} ${100-n}%`);
  }
  $("#slider").oninput=updateSplit;
  $("#versions").replaceChildren(...versions.map((v,i)=>button(v.version,()=>showVersion(i))));
  $("#jump").onclick=()=>showFilm("film",versions[version].time);
  $("#related").onclick=()=>{
    $("#search").value="";
    const arr=prompts.filter(p=>p.version===versions[version].version);
    promptID=(version===4?arr.at(-1):arr[0]).id;
    drawArchive(); 
  };

  let promptID=prompts.find(p=>p.id===params.get('prompt'))?.id||prompts[0].id;
  const list=$("#promptList");
  function showPrompt(id){
    const p=prompts.find(p=>p.id===id);
    promptID=id;
    $("#copy").disabled=!p;
    $("#copy").hidden=!p;
    setText($("#paperID"),p?`${p.version}  /  ${txt("提示词","PROMPT")} ${p.id.slice(1)}`:"0 / 21");
    setText($("#promptTitle"),p?p.title[lang]:txt("未找到相符的提示词","No prompts found"));
    setText($("#promptBody"),p?p.body[lang]:txt("试试版本号、时间码或其他关键词。","Try another version, timecode or keyword."));
    $("#paperText").scrollTop=0;
    all("#promptList button").forEach(b=>selected(b,b.dataset.pid===id));
    focusSelected(list);
  }
  function drawArchive(){
    const q=$("#search").value.trim().toLowerCase();
    const matches=prompts.filter(p=>[p.id,p.version,p.title.zh,p.title.en,p.body.zh,p.body.en].join(" ").toLowerCase().includes(q));
    list.replaceChildren(...matches.map(p=>{
      const b=button(p.title[lang],()=>showPrompt(p.id));
      b.dataset.pid=p.id;
      const tag=document.createElement("span");
      tag.textContent=p.version;
      b.prepend(tag);
      return b;
    }));
    setText($("#resultCount"),`${pad(matches.length)} / 21`);
    showPrompt(matches.some(p=>p.id===promptID)?promptID:matches[0]?.id);
  }
  $("#search").oninput=drawArchive;
  $("#copy").onclick=async()=>{
    const text=$("#promptBody").textContent;
    try{await navigator.clipboard.writeText(text)}
    catch{
      const sel=window.getSelection();
      sel.selectAllChildren($("#promptBody"));
      if(!document.execCommand("copy")){
        toast(txt("文本已选中，请按 Ctrl / ⌘ + C","Text selected. Press Ctrl / ⌘ + C."));return;
      }
      sel.removeAllRanges();
    }
    toast(txt("已复制提示词","Prompt copied"));
  };
  const owner=location.hostname.match(/^([a-z\d-]+)\.github\.io$/i)?.[1];
  const slug=settings.repository || (owner?owner+'/'+location.pathname.split('/')[1]:"");
  const repo=/^[\w.-]+\/[\w.-]+$/.test(slug)?'https://github.com/'+slug:'';
  const release=repo+'/releases/download/'+encodeURIComponent(settings.release)+'/';
  const sourceRoot=new URL(privateView?"Bad-Apple-3D/":"../",location.href);
  const filePath=rel=>new URL(rel,sourceRoot).href;

  function downloads(){
    const box=$("#downloads");
    box.replaceChildren();
    const local=privateView;
    function row(label,filename,href,download=false){
      const link=document.createElement("a");
      link.className="row";link.href=href;
      if(download)link.setAttribute("download","");
      else if(href.startsWith("https:")){link.target="_blank";link.rel="noopener noreferrer"}
      link.innerHTML='<div><b></b><span></span></div>'+icon(download?"download":"out");
      setText(link.querySelector("b"),label);
      setText(link.querySelector("span"),filename);
      box.append(link);
    }
    $("#repo").hidden=!repo;
    if(repo)$("#repo").href=repo;
    if(local||repo){
      setText($("#downloadNote"),txt("只想查看动画和机位，可以直接打开总工程。完整包还包含分镜、脚本和制作资料。两个版本都不含音乐。","Open the master to explore the animation and cameras. The complete package also includes shot files, scripts and production notes. Both are silent."));
      const folder=local?"releases/":release;
      const zip="Bad-Apple-3D-v8.0.zip";
      const master="Bad_Apple_Master.blend";
      row(txt("完整工程","Complete project"),zip,folder+zip,true);
      row(txt("Blender 总工程","Blender master"),master,folder+master,true);
      row(txt("源码与提示词","Source & prompts"),local?"Bad-Apple-3D-source-v8.0.zip":"GitHub · "+settings.release,local?"Bad-Apple-3D-source-v8.0.zip":repo+"/archive/refs/tags/"+encodeURIComponent(settings.release)+".zip",true);
      row(txt("文件校验值","Checksums"),"SHA256SUMS.txt",folder+"SHA256SUMS.txt",true);
    }else{
      setText($("#downloadNote"),txt("这是离线项目页。完整工程包中的 project 文件夹含有 Blender 总工程。源码包只包含代码、制作资料和网页预览。","Offline edition. The full release includes the Blender master in the project folder. The source edition contains the code, production notes and web previews."));
      for(const [label,key,n] of [[txt("编辑与渲染","Edit & render"),"render","RENDER"],[txt("制作手记","Production notes"),"history","HISTORY"],[txt("工程范围","Scope"),"scope","SCOPE"]]){
        const el=button("",()=>readGuide(key));el.className="row";el.style.width="100%";el.style.textAlign="left";
        el.innerHTML=`<div><b>${label}</b><span>docs/${n}.md</span></div>`+icon("out");
        box.append(el);
      }
    }
    setText($("#download h2"),local||repo?txt("下载工程","Open in Blender"):txt("工程资料","Project files"));
    setText($('.utilities a span'),local||repo?txt("下载工程","Downloads"):txt("工程资料","Project files"));
  }
  const guide=$("#guide"),cinema=$("#cinema");
  function readGuide(key){
    study.pause();
    const article=$("#doc");
    article.innerHTML=docs[key][lang];
    for(const a of all("#doc a")){
      const path=a.getAttribute("href");
      const name=path.split('/').pop();
      const docKey={HISTORY:"history",RENDER:"render",SCOPE:"scope",CHECKS:"checks"}[name.split('.')[0]];
      if(docKey){
        a.href="#";
        a.onclick=e=>{
          e.preventDefault();
          if(name.includes("zh-CN")!==(lang==="zh")&&["history","render"].includes(docKey)&&docKey===key) switchLang();
          readGuide(docKey);
        };
      }else if(path.includes('prompts/')){
        a.href="#prompts";
        a.onclick=()=>{
          guide.close();
          $("#search").value="";
          const v=path.match(/(v[\d.]+)\.md/)?.[1];
          promptID=path.split('#')[1]||prompts.find(p=>p.version===v)?.id||'p01';
          drawArchive();
        };
      }else if(name.startsWith("README")){
        a.href="#top";a.onclick=()=>guide.close();
      }else if(!/^(https?:|#)/.test(path)){
        const rel=new URL(path,"https://example.org/docs/").pathname.slice(1);
        if(repo||location.protocol==="file:"){
          a.href=repo?repo+"/blob/HEAD/"+rel:filePath(rel);
          a.target="_blank";a.rel="noopener";
        }else{
          const span=document.createElement("span");span.textContent=a.textContent;span.title=rel;a.replaceWith(span);
        }
      }
    }
    if(!guide.open)guide.showModal();
    guide.scrollTop=0;
  }
  all("[data-doc]").forEach(b=>b.onclick=()=>readGuide(b.dataset.doc));
  for(const dialog of [guide,cinema]){
    dialog.querySelector(".dismiss").onclick=()=>dialog.close();
    dialog.addEventListener("click",e=>{
      const r=dialog.getBoundingClientRect();
      if(e.target===dialog&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))dialog.close();
    });
  }


  const screen=$("#screen"),quality=$("#quality");
  const audio=window.createLocalAudio(chapters);
  const options=$("#watchOptions"),inlineOptions=$("#inlineOptions");
  let detachInline=null,detachPlayer=null;
  let reference="", referenceName="";
  function cleanScreen(){
    detachPlayer?.();
    detachPlayer=null;
    options.replaceChildren();
    options.hidden=true;
    all("#screen video").forEach(v=>{v.onended=v.onerror=v.onloadedmetadata=v.ontimeupdate=null;
      v.pause();v.removeAttribute("src");v.load()});
    screen.replaceChildren();
    quality.replaceChildren();
  }
  cinema.addEventListener('close',()=>{
    if(cinema.open)return;
    cleanScreen();
    if(reference){URL.revokeObjectURL(reference);reference="";referenceName=""}
  });
  function syncPair(time){
    if(!reference){
      screen.innerHTML='<div class="choose"><h3></h3><p></p><input type="file" accept="video/*"></div>';
      setText($("#screen h3"),txt("选择你本机的原片","Select the original on your device"));
      setText($("#screen p"),txt("选择原版视频，与 v8 同步并排播放。视频只在你的浏览器中打开，不会上传。","Choose your copy of the original to watch it next to v8 in sync. Your file stays in your browser."));
      const input=$("#screen input");
      input.onchange=()=>{
        const file=input.files[0];
        if(file){reference=URL.createObjectURL(file);referenceName=file.name;syncPair(time)}
      };
      setText(quality,txt("此页面不分发原片。","No original footage is distributed with this page."));
      return;
    }
    screen.innerHTML=`<div class="sync"><div>${txt("原片","Original")}<video playsinline id="ref"></video></div><div>v8<video playsinline muted id="v8"></video></div></div>
      <div id="simulate"><button aria-label="${txt('播放或暂停','Play or pause')}">${icon("play")}</button><input type="range" aria-label="Time" min="0" max="219.1" value="0" step=".033"><time>00:00</time></div>`;
    const ref=$("#ref"),film=$("#v8"),bar=$("#simulate input"),toggle=$("#simulate button"),stamp=$("#simulate time");
    if(lang==="zh"){
      ref.muted=true;
      detachPlayer=audio.attach(ref,"compare",options);
    }
    ref.src=reference;film.src=url("film.webm");
    const limit=()=>Math.min(ref.duration||219.1,film.duration||219.1);
    const sync=t=>{
      ref.currentTime=film.currentTime=Math.min(t,limit());bar.value=ref.currentTime;
    };
    function pause(){ref.pause();film.pause();toggle.innerHTML=icon("play")}
    function play(){
      if(ref.currentTime>=limit()-.06)sync(0);
      Promise.all([ref.play(),film.play()]).then(()=>toggle.innerHTML="Ⅱ").catch(pause);
    }
    ref.onloadedmetadata=()=>{bar.max=limit();sync(time)};
    ref.ontimeupdate=()=>{
      bar.value=ref.currentTime;setText(stamp,clock(ref.currentTime));
      if(ref.currentTime>=limit())pause();
      if(Math.abs(ref.currentTime-film.currentTime)>.075&&!film.seeking)film.currentTime=ref.currentTime;
    };
    ref.onerror=()=>{
      quality.replaceChildren(button(txt("无法解码。点击更换原片。","Unable to decode. Choose another file."),()=>{
        cleanScreen();URL.revokeObjectURL(reference);reference="";syncPair(0);
      }));
    };
    toggle.onclick=()=>ref.paused?play():pause();
    bar.oninput=()=>sync(Number(bar.value));
    ref.onended=film.onended=pause;
    quality.replaceChildren(button(txt("更换原片","Change original")+"  ·  "+referenceName,()=>{
      cleanScreen();URL.revokeObjectURL(reference);reference="";syncPair(0);
    }));
  }
  // No Bilibili player, scripts or previews. Only the visitor can open this link.
  function watchLink(holder,type,time=0){
    const part=settings.bilibili?.[type];
    if(!/^BV[A-Za-z0-9]{10}$/.test(part?.bvid)||!Number.isInteger(part.p)||part.p<1)return;
    const link=document.createElement("a");
    const seconds=Math.max(0,Math.floor(time));
    link.href=`https://www.bilibili.com/video/${part.bvid}/?p=${part.p}${seconds?'&t='+seconds:''}`;
    link.className="watchBili";
    link.target="_blank";
    link.rel="noopener noreferrer";
    link.textContent="在 B 站观看 ↗";
    link.title=["","P1 完整复刻","P2 三板对照","P3 三维验证"][part.p]||"哔哩哔哩";
    holder.append(link);
  }
  function setupInlineOptions(){
    detachInline?.();
    detachInline=null;
    inlineOptions.replaceChildren();
    inlineOptions.hidden=lang!=="zh";
    if(!inlineOptions.hidden){
      watchLink(inlineOptions,"study");
      detachInline=audio.attach(study,"study",inlineOptions);
    }
  }
  function externalVideo(type, time) {
    if(lang!=="en")return null;
    const seconds=Math.max(0,Math.floor(time));
    const clip=settings.youtube?.[type]?.[lang];
    if(!/^[-\w]{11}$/.test(clip||""))return null;
    return {
      platform:"YouTube",
      src:`https://www.youtube-nocookie.com/embed/${clip}?start=${seconds}&autoplay=1&playsinline=1`,
      href:`https://www.youtube.com/watch?v=${clip}${seconds?'&t='+seconds+'s':''}`,
      label:txt("在 YouTube 观看 ↗","Watch on YouTube ↗")
    };
  }
  function embedVideo(clip, type, time, title) {
    const player=document.createElement("iframe");
    player.title=`Bad Apple!! in 3D · ${title} · ${clip.platform}`;
    player.referrerPolicy="strict-origin-when-cross-origin";
    player.allow="autoplay; encrypted-media; picture-in-picture; fullscreen";
    player.allowFullscreen=true;
    player.src=clip.src;
    screen.append(player);
    const a=document.createElement("a");
    a.href=clip.href;
    a.target="_blank";a.rel="noopener";a.textContent=clip.label;
    const backup=type==="compare"?txt("本地原片对照","Compare a local file"):txt("静音备用版","Silent preview");
    quality.append(a,"　·　",button(backup,()=>showFilm(type,time,true)));
  }
  function showFilm(type,time=0,forceWeb=false){
    study.pause();
    cleanScreen();
    cinema.dataset.film=type;
    if(!cinema.open)cinema.showModal();
    const tab=cinema.querySelector('[data-film="'+type+'"]');
    tab.focus({preventScroll:true});
    all("#tabs button").forEach(b=>selected(b,b.dataset.film===type));
    const original=privateView&&!forceWeb;
    cinema.dataset.start=String(time);
    options.hidden=lang!=="zh";
    if(lang==="zh")watchLink(options,type,time);
    const clip=!original&&!forceWeb&&location.protocol!=="file:"&&externalVideo(type,time);
    if(clip){
      embedVideo(clip,type,time,tab.textContent);
      return;
    }
    if(!original&&type==="compare"){syncPair(time);return}
    const name={film:"Bad_Apple_3D_v8",compare:"Compare_v8_"+lang.toUpperCase(),study:"3D_Verification_v8_"+lang.toUpperCase()}[type];
    const player=document.createElement("video");
    player.controls=true;player.playsInline=true;
    player.src=original?"../v8/output/"+name+".mp4":url(type+".webm");
    if(type==="film")player.poster=url("still/565.webp");
    if(type==="study")player.poster=url("still/camera.webp");
    if(time>0)player.currentTime=time+(original&&type==="film"?.033:0);
    if(!original){
      player.muted=true;
      if(lang==="zh")detachPlayer=audio.attach(player,type,options);
    }
    screen.append(player);
    const label=original?txt("本机成片   ·   60 FPS   ·   含音乐","Studio export   ·   60 FPS   ·   With music"):txt("","Web edition   ·   30 FPS   ·   Silent");
    setText(quality,label);
    if(original)quality.append("　·　",button(txt("切换到网页版","Web edition"),()=>showFilm(type,player.currentTime,true)));
    player.onerror=()=>{
      if(original){showFilm(type,time,true);return}
      const a=document.createElement("a");
      a.href=player.src;a.download="";a.textContent=txt("浏览器无法播放 VP9，请下载查看。","VP9 playback unavailable. Download the video instead.");
      quality.replaceChildren(a);
    };
    player.play().catch(()=>{});
  }
  all("button[data-film]").forEach(b=>b.onclick=()=>{
    const current=cinema.dataset.film;
    const target=b.dataset.film;
    if(cinema.open&&target===current)return;
    const sameClock=cinema.open&&target!=="study"&&current!=="study";
    // Cross-origin players do not expose the current playhead to the page.
    // Preserve the requested cue when switching between the two full-length films.
    const cue=$("#screen video")?.currentTime??Number(cinema.dataset.start||0);
    showFilm(target,sameClock?cue:0);
  });

  function translate(){
    document.documentElement.lang=txt("zh-CN","en");
    document.title="Bad Apple!! in 3D — "+txt("三维动画重制","A Blender fan animation");
    for(const node of all("[data-en]")){
      if(!node.hasAttribute("data-zh"))node.dataset.zh=node.innerHTML;
      node.innerHTML=node.dataset[lang];
    }
    const art=$(".art img");
    if(!art.dataset.zh)art.dataset.zh=art.alt;
    art.alt=txt(art.dataset.zh,art.dataset.alt);
    $("#lang span").textContent=txt("EN","中文");
    $("#lang").setAttribute("aria-label",txt("Switch to English","切换到中文"));
    $("#search").placeholder=txt("搜索版本或关键词","Search versions or keywords");
    const controls=[
      ["#nav","主导航","Navigation"],["#menu","菜单","Menu"],["#studyPlay","播放双机位","Play the camera studies"],
      ["#scenes","选择镜头","Select a shot"],["#prev","上一镜头","Previous shot"],["#next","下一镜头","Next shot"],
      [".scroll.prev","向前浏览","Earlier frames"],[".scroll.next","向后浏览","Later frames"],
      [".filmstrip","从此处开始播放","Play from a frame"],["#slider","拖动对照两个版本","Slide to compare versions"],
      ["#search","搜索提示词","Search prompts"],[".dismiss","关闭","Close"],["#cinema","影片","Films"],["#guide","项目文档","Project guides"]
    ];
    for(const [sel,zh,en] of controls)all(sel).forEach(el=>el.setAttribute('aria-label',txt(zh,en)));
    all("#stills button").forEach(el=>el.setAttribute('aria-label',txt("播放 ","Play from ")+el.textContent));
    chapterMenu();showVersion(version,false);drawArchive();downloads();setupInlineOptions();
  }
  function switchLang(){
    lang=lang==="zh"?"en":"zh";
    try{localStorage.setItem('ba3d-language',lang)}catch{}
    translate();
    if(params.has("lang")){
      const current=new URL(location.href);
      current.searchParams.set("lang",lang);
      history.replaceState(null,"",current);
    }
  }
  $("#lang").onclick=switchLang;
  translate();
  const cue=Number(params.get("shot"));
  if(Number.isInteger(cue)&&cue>=1&&cue<=chapters.length){
    chapter=cue-1;
    chapterText();
    study.preload="metadata";
    study.currentTime=start(chapters[chapter]);
    study.addEventListener('loadeddata',()=>study.removeAttribute('poster'),{once:true});
  }
})();
