'use strict';
const passages={};
const byId=id=>document.getElementById(id);
const search=byId('search'),topic=byId('topic'),role=byId('role'),jump=byId('jump'),expand=byId('expand');
const list=sel=>Array.from(document.querySelectorAll(sel));
const days=list('.day'),families=list('.family'),cards=list('details');
const norm=s=>s.toLowerCase().replace(/[^a-z0-9]/g,'');
const rows=cards.map(card=>{
 const summary=card.querySelector('summary'),status=summary.querySelector('span').textContent;
 summary.dataset.kind=status;
 const names=[summary.querySelector('strong').textContent,card.querySelector('code')?.textContent||''].map(norm);
 const terms=new Set(card.querySelector('.copy p:not(.base)').textContent.toLowerCase().match(/[a-z][a-z0-9]{2,}/g)||[]);
 return {card,status,names,terms,family:card.closest('.family').querySelector('h3').textContent};
});
let visible=[];
function update(){
 const all=visible.length>0&&visible.every(c=>c.open);
 expand.textContent=all?'Collapse all':'Expand all';
 expand.disabled=!visible.length;
}
function filter(){
 const q=norm(search.value);
 visible=[];
 for(const {card,status,names,terms,family} of rows){
  card.hidden=!!((topic.value&&topic.value!==family)||(role.value&&role.value!==status)||(q&&!names.some(s=>s.includes(q))&&!terms.has(q)));
  if(!card.hidden) visible.push(card);
 }
 families.forEach(f=>f.hidden=!f.querySelector('details:not([hidden])'));
 jump.length=1;
 for(const day of days){
  day.hidden=!day.querySelector('.family:not([hidden])');
  if(!day.hidden)jump.add(new Option(day.querySelector('time').textContent,day.id));
 }
 jump.selectedIndex=0;
 jump.disabled=!visible.length;
 byId('none').hidden=!!visible.length;
 document.querySelector('output').textContent=visible.length+' of '+cards.length+' entries';
 update();
}
function reset(){
 search.value=topic.value=role.value='';
 filter();
}
function reveal(){
 const target=byId(location.hash.slice(1));
 if(!target||!target.matches('details,.day'))return;
 if(target.hidden)reset();
 if(target.matches('details'))target.open=true;
 target.scrollIntoView({block:'start'});
}
search.addEventListener('input',filter);
for(const el of [topic,role])el.addEventListener('change',filter);
byId('reset').onclick=()=>{reset();search.focus()};
jump.onchange=()=>{if(jump.value)byId(jump.value).scrollIntoView();jump.selectedIndex=0};
expand.onclick=()=>{
 const open=visible.some(c=>!c.open);
 visible.forEach(c=>c.open=open);
 update();
};
let pending=false;
byId('timeline').addEventListener('toggle',()=>{
 if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;update()})}
},true);
window.addEventListener('hashchange',reveal);
document.querySelector('.filters').hidden=false;
filter();
reveal();
