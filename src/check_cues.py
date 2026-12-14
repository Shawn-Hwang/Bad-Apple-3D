"""Portable offline checks of all review guide links, frame clocks and controls."""
import json,re,subprocess
from pathlib import Path

page=Path('output/Review.html').read_text()
for link in re.findall(r'(?:href|src|poster)="([^"]+)"',page):
    assert (Path('output')/link).is_file(),link
script=page.split('<script>')[1].split('</script>')[0]
subprocess.run(['node','--check','-'],input=script,text=True,check=True)
data=json.loads(next(line for line in script.splitlines() if line.startswith('const guide='))[12:])
movies={movie for track in data['tracks'].values() for movie in track['files']}
assert len(movies)==5
reel_info=json.loads(Path('notes/proof.json').read_text())
assert len(reel_info)==32 and all(r['left']=='成片' and r['right']=='分色空间视角' for r in reel_info)
for link in [*movies,*data['details']]:
    assert (Path('output')/link).is_file(),link
assert data['tracks']['ZH']['cues']==json.loads(Path('notes/cues.json').read_text())

test=script[script.index('const guide='):script.index('const $=')]+r"""
const assert=require('node:assert/strict')
const v={currentTime:0}
const cues=guide.tracks.ZH.cues, reels=guide.tracks.ZH.chapters, cuts=guide.cuts
assert.equal(ids.length,reels.reduce((sum,r)=>sum+r[1]-r[0]+1,0))
assert.equal(cuts.length,42)
assert.equal(reels.length,32)
assert.equal(cues.length,4)
assert.equal(new Set(ids).size,ids.length)
for(const key of ['#','0','#proof-33','#5','#compare-5','#test','#de-1'])assert.equal(bookmark(key),null)
let covered=0,ticks=0,links=0
for(const locale of ['ZH','EN']){
 lang=locale
 const prefix=locale==='ZH'?'#':'#en-'
 for(let k=1;k<=32;k++){
  assert.deepEqual(bookmark(prefix+'proof-'+pad(k)),[2,k-1,lang]);links++
  const [a,b,name,note,offset]=track().chapters[k-1]
  assert.equal(ids[offset],a)
  assert.equal(ids[offset+b-a],b)
  assert.ok(name&&note)
  if(lang==='EN')assert.doesNotMatch(name+note,/\p{Script=Han}/u)
 }
 for(let k=1;k<=4;k++){
  assert.deepEqual(bookmark(prefix+k),[0,k-1,lang])
  assert.deepEqual(bookmark(prefix+'compare-'+k),[1,k-1,lang]);links+=2
 }
 for(mode=0;mode<3;mode++){
  for(let i=0;i<=maxIndex();i++){
   const d=mode===2?ids[i]:i+1
   seekIndex(i)
   assert.equal(frame(),d)
   assert.equal(index(),i)
   if(mode===2)assert.equal(nearest(d),i)
   assert.ok(cuts.find(c=>c[0]>=d))
   ticks++
  }
  for(let i=0;i<ranges().length;i++){
   selected=i
   const [a,b,label]=ranges()[i]
   assert.equal(available(i),true)
   assert.ok(a>=1&&b<=13146&&a<=b&&label)
   if(lang==='EN')assert.doesNotMatch(label,/\p{Script=Han}/u)
   seek(a);assert.equal(active(frame()),i)
   seek(b);assert.equal(active(frame()),i)
   covered++
  }
 }
}
process.stdout.write(JSON.stringify({frameTests:ticks,cueRanges:covered,shots:cuts.length,cues:cues.length,reels:reels.length,bookmarks:links,browser:false}))
"""
checks=json.loads(subprocess.check_output(['node','-'],input=test,text=True))
mock="""
const assert=require('node:assert/strict')
function node(){
 return {children:[],dataset:{},setAttribute(k,v){this[k]=String(v)},removeAttribute(k){delete this[k]},
  getBoundingClientRect:()=>({top:0,bottom:20,height:20}),contains:()=>false,matches:()=>false,
  replaceChildren(){this.children=[]},append(b){this.children.push(b)},
  addEventListener(){},pause(){this.paused=true;this.onpause()},play(){this.paused=false;this.onplay();return Promise.resolve()}}
}
const dom={},document={documentElement:node(),getElementById:id=>dom[id]??=node(),createElement:node},window=node()
const requestAnimationFrame=()=>{},location={hash:'#proof-09'}
Object.assign(document.getElementById('screen'),{readyState:1,currentTime:0,paused:true})
for(const id of ['mode','speed','language'])for(const rate of (id==='language'?[0,1]:[.25,.5,1])){
 const b=node();b.dataset.r=String(rate);document.getElementById(id).append(b)
}
"""
cases=r"""
function loaded(){if(pending)v.onloadedmetadata();draw()}
loaded()
assert.equal(mode,2);assert.equal(active(frame()),8);assert.equal(frame(),track().chapters[8][0])
let count=0,languageSwitches=0
for(const k of [0,1,2]){
 dom.mode.children[k].onclick();loaded()
 assert.equal(dom.shots.children.length,k===2?32:4)
 for(let i=0;i<ranges().length;i++){
  dom.shots.children[i].onclick();draw()
  assert.equal(active(frame()),i);assert.equal(dom.shots.children[i]['aria-pressed'],'true')
  assert.equal(frame(),ranges()[i][0])
  assert.equal(dom.detail.hidden,k===2)
  if(k!==2)assert.equal(dom.detail.href,guide.details[i])
  dom.next.onclick();draw();assert.equal(frame(),ranges()[i][0]+1)
  dom.speed.children[1].onclick()
  const d=frame()
  for(const l of [1,0]){
    dom.language.children[l].onclick();loaded();languageSwitches++
    assert.equal(frame(),d);assert.equal(active(frame()),i)
    assert.equal(v.playbackRate,.5)
    assert.equal(lang,l===1?'EN':'ZH')
    assert.equal(v.src,track().files[k])
    assert.equal(dom.filmLink.href,track().files[0])
    assert.equal(dom.compareLink.href,track().files[1])
    assert.equal(dom.proofLink.href,track().files[2])
    if(l===1)for(const id of ['scene','current','desc','listTitle','clock','play','back','next']){
      assert.doesNotMatch(dom[id].textContent,/\p{Script=Han}/u)
    }
  }
  if(k!==2){
    dom.mode.children[1-k].onclick();loaded()
    assert.equal(frame(),d);assert.equal(active(d),i)
    dom.mode.children[k].onclick();loaded()
    assert.equal(frame(),d);assert.equal(active(d),i)
  }
  dom.back.onclick();draw();assert.equal(frame(),ranges()[i][0])
  dom.loop.onclick();dom.play.onclick()
  dom.language.children[1].onclick();loaded();languageSwitches++
  assert.equal(loop,true);assert.equal(v.paused,false)
  const end=ranges()[i][1]
  if(nearest(end)<maxIndex()){seekIndex(nearest(end)+1);draw();assert.equal(frame(),ranges()[i][0])}
  dom.play.onclick();dom.loop.onclick()
  dom.language.children[0].onclick();loaded();languageSwitches++
  count++
 }
}
location.hash='#en-proof-31';jump();loaded();assert.equal(lang,'EN');assert.equal(frame(),track().chapters[30][0])
location.hash='#compare-4';jump();loaded();assert.equal(lang,'ZH');assert.equal(frame(),track().cues[3][0])
process.stdout.write(JSON.stringify({mockControls:count,languageSwitches}))
"""
checks.update(json.loads(subprocess.check_output(['node','-'],input=mock+'\n'+script+'\n'+cases,text=True)))
checks['movieFiles']=len(movies)
print(checks)
Path('review').mkdir(exist_ok=True)
Path('review/cues.json').write_text(json.dumps(checks,indent=2)+'\n')
