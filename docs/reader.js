'use strict';
const rate=985248/19656;
const stopOthers=new Set();
function make(parent,tag,text=''){
 const e=document.createElement(tag);e.textContent=text;parent.append(e);return e
}
function pairPlayer(id,clip){
 const el=document.getElementById(id),bar=make(el,'div');bar.className='bar';
 const n=clip.pair[0].pics.length;
 let pos=clip.focus,timer=0,base,then,detail=!!clip.startDetail,speed=0,ready=false;
 const speeds=[1,.5,.25,.1],labels=['1×','½×','¼×','⅒×'];
 function button(text,action,hint){
  const b=make(bar,'button',text);b.onclick=action;b.title=hint||text;return b
 }
 function pause(){clearInterval(timer);timer=0;play.textContent='Play'}
 function jump(i){pause();pos=(i+n)%n;draw()}
 function reset(){then=performance.now();base=pos}
 function start(){
  if(timer)return pause();
  stopOthers.forEach(stop=>stop());reset();play.textContent='Pause';
  timer=setInterval(()=>{
   const i=(base+Math.floor((performance.now()-then)*rate*speeds[speed]/1000))%n;
   if(pos!==i){pos=i;draw()}
  },10)
 }
 const play=button('Play',start,'Play or pause both pictures');
 stopOthers.add(pause);
 button('−1',()=>jump(pos-1),'Previous frame');
 button('+1',()=>jump(pos+1),'Next frame');
 button('Key frame',()=>jump(clip.focus));
 for(const [i,text] of clip.other)button(text,()=>jump(i));
 const slow=button('Speed 1×',()=>{speed=(speed+1)%4;slow.textContent='Speed '+labels[speed];reset()},'Cycle playback speed');
 const slider=make(bar,'input');slider.type='range';slider.min=0;slider.max=n-1;slider.setAttribute('aria-label','Relative frame');slider.oninput=()=>jump(+slider.value);
 const counter=make(bar,'output');
 const crop=button(detail?'Full picture':'Detail',()=>{detail=!detail;crop.textContent=detail?'Full picture':'Detail';draw()});
 const enlarge=trigger=>openView(trigger,boards.map(b=>b.canvas),bar);
 const zoom=button('Zoom',()=>enlarge(boards[0].canvas),'Enlarge comparison');
 zoom.className='enlarge';
 const promises=[];
 const boards=Array.from(el.querySelectorAll('.viewport'),(box,k)=>{
  const frames=clip.pair[k].pics.map(url=>{let im=new Image();im.src=url;promises.push(im.decode());return im});
  const canvas=document.createElement('canvas');canvas.setAttribute('aria-label',clip.pair[k].name);
  enableView(canvas,()=>enlarge(canvas));
  return {box,frames,canvas}
 });
 function draw(){
  if(!ready)return;
  slider.value=pos;counter.textContent=(pos+1)+' / '+n;
  const [x,y,w,h]=detail?clip.region:[0,0,384,272];
  for(const {box,canvas,frames} of boards){
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
   canvas.style.width=w*(detail?2:1)+'px';
   const ctx=canvas.getContext('2d');ctx.imageSmoothingEnabled=false;ctx.drawImage(frames[pos],x,y,w,h,0,0,w,h);
  }
  if(bar.parentElement===viewer)refreshView()
 }
 for(const e of bar.children)e.disabled=true;
 Promise.all(promises).then(()=>{
  for(const {box,canvas} of boards)box.replaceChildren(canvas);
  for(const e of bar.children)e.disabled=false;ready=true;draw()
 }).catch(()=>{bar.textContent='The sequence could not load. The key frame is shown above.'});
}

const observers=new IntersectionObserver(entries=>{
 for(const entry of entries){
  if(!entry.isIntersecting)continue;
  const f=entry.target;
  observers.unobserve(f);
  pairPlayer(f.id,passages[f.id]);
 }
},{rootMargin:'480px 0px'});
for(const id of Object.keys(passages))observers.observe(document.getElementById(id));
document.addEventListener('visibilitychange',()=>stopOthers.forEach(stop=>stop()));
// The modal uses separate surfaces so that the reading layout stays in place.
const viewer=make(document.body,'dialog');
viewer.className='viewer';
viewer.setAttribute('aria-label','Image viewer');
const tools=make(viewer,'div'),stage=make(viewer,'div');
tools.className='tools';stage.className='stage';
let views=[],factor=0,dx=0,dy=0,drag,restore;
function fit(){
 dx=dy=0;factor=0;layoutViews()
}
function layoutViews(){
 if(!viewer.open)return;
 for(const {surface,picture,source} of views){
  const w=source.naturalWidth||source.width,h=source.naturalHeight||source.height;
  if(!w||!h)continue;
  const sw=surface.clientWidth,sh=surface.clientHeight;
  const available=Math.min(sw/w,sh/h);
  const ratio=factor||(available>=1?Math.floor(available):available);
  const width=w*ratio,height=h*ratio;
  const limitX=Math.max(0,(width-sw)/2),limitY=Math.max(0,(height-sh)/2);
  dx=Math.min(limitX,Math.max(-limitX,dx));dy=Math.min(limitY,Math.max(-limitY,dy));
  picture.style.width=width+'px';picture.style.height=height+'px';
  picture.style.left=Math.round((sw-width)/2+dx)+'px';
  picture.style.top=Math.round((sh-height)/2+dy)+'px';
  picture.classList.toggle('movable',!!(limitX||limitY));
 }
 for(const b of tools.querySelectorAll('[data-scale]'))b.setAttribute('aria-pressed',String(+b.dataset.scale===factor))
}
for(const n of [0,1,2,3,4,8]){
 const b=make(tools,'button',n?n+'×':'Fit');
 b.dataset.scale=n;b.onclick=()=>{dx=dy=0;factor=n;layoutViews()}
}
const dismiss=make(tools,'button','×');
dismiss.setAttribute('aria-label','Close');dismiss.onclick=()=>viewer.close();
viewer.onclick=e=>{if(!e.target.closest('button,input,canvas,img,.bar,.tools,h4'))viewer.close()};
viewer.onclose=()=>{
 restore();views=[];stage.replaceChildren();drag=null;
};
new ResizeObserver(layoutViews).observe(stage);
function refreshView(){
 for(const {source,picture} of views){
  if(source.tagName!=='CANVAS')continue;
  if(picture.width!==source.width||picture.height!==source.height){
   picture.width=source.width;picture.height=source.height;fit()
  }
  picture.getContext('2d').drawImage(source,0,0)
 }
}
function openView(trigger,sources,bar){
 if(viewer.open)return;
 const x=scrollX,y=scrollY,root=document.documentElement;
 const gutter=innerWidth-root.clientWidth;
 root.style.paddingRight=gutter+'px';root.classList.add('viewing');
 const parent=bar?.parentElement;
 if(bar){
  parent.style.height=parent.offsetHeight+'px';
  bar.querySelector('.enlarge').hidden=true;viewer.append(bar)
 }
 restore=()=>{
  if(bar){bar.querySelector('button[hidden]').hidden=false;parent.append(bar);parent.style.height=''}
  root.classList.remove('viewing');root.style.paddingRight='';
  trigger.focus({preventScroll:true});window.scrollTo(x,y)
 };
 views=sources.map(source=>{
  const pane=make(stage,'div');pane.className='pane';
  const label=source.alt||source.getAttribute('aria-label');
  const title=make(pane,'h4',bar?label:'');
  if(!bar)title.style.margin='0';
  const surface=make(pane,'div');surface.className='surface';
  const picture=make(surface,source.tagName.toLowerCase());
  if(!bar){picture.alt=label;picture.onload=layoutViews;picture.src=source.src}
  else picture.setAttribute('aria-label',label);
  picture.draggable=false;
  picture.onpointerdown=e=>{
   if(!picture.classList.contains('movable'))return;
   picture.setPointerCapture(e.pointerId);drag={id:e.pointerId,x:e.clientX-dx,y:e.clientY-dy}
  };
  picture.onpointermove=e=>{
   if(drag?.id!==e.pointerId)return;
   dx=e.clientX-drag.x;dy=e.clientY-drag.y;layoutViews()
  };
  picture.onlostpointercapture=()=>drag=null;
  return {source,picture,surface}
 });
 viewer.showModal();refreshView();fit()
}
function enableView(item,open){
 item.tabIndex=0;item.setAttribute('role','button');item.setAttribute('aria-haspopup','dialog');
 item.title='Enlarge';item.onclick=open;
 item.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open()}}
}
for(const im of document.querySelectorAll('.single img'))enableView(im,()=>openView(im,[im]));
const side=document.querySelector('aside'),toc=document.getElementById('contents');
for(const a of document.querySelectorAll('a[href="#contents"]'))a.addEventListener('click',()=>toc.open=true);
const nav=Array.from(document.querySelectorAll('nav div')).map(box=>({
 box,items:Array.from(box.querySelectorAll('a'),a=>[a,document.querySelector(a.hash)])
}));
let previous,group;
function mark(){
 const chapter=nav.filter(n=>n.items[0][1].getBoundingClientRect().top<=110).pop();
 const link=chapter?.items.filter(t=>t[1].getBoundingClientRect().top<=110).pop()?.[0];
 if(link===previous)return;
 if(previous){previous.classList.remove('active');previous.removeAttribute('aria-current')}
 if(group)group.classList.remove('current');
 previous=link;group=chapter?.box;
 if(!link)return;
 group.classList.add('current');link.classList.add('active');link.setAttribute('aria-current','location');
 if(innerWidth>1030){
  const rect=link.getBoundingClientRect();
  if(rect.bottom>side.clientHeight-30||rect.top<60)side.scrollTop+=rect.top-side.clientHeight*.38;
 }
}
addEventListener('scroll',mark,{passive:true});addEventListener('resize',mark);addEventListener('load',mark);mark();
