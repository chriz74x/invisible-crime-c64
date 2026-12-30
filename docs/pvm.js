(() => {
 const pages=[
 'Base|A Cyan|B Greys|C Blue|D Greys|A Soft',
 'Dark blue|Blue cyan|Blue greys|Blue violet|Blue mix|Blue static',
 'Green|Green 2|Green blue|Green gold|Green grey|Dark green',
 'Lime|Green cyan|Soft green|Vivid green|Olive|Static',
 'Red|Orange|Pink|Red grey|Red yellow|Ruby',
 'Dark red|Copper|Soft red|Warm red|Coral|Static',
 'Amber|Gold|Ochre|Yellow|Honey|Soft gold',
 'Cyan|Turquoise|Marine|Ice|Aqua|Static',
 'Violet|Magenta|Purple|Lilac|Dark violet|Soft violet',
 'Grey|Steel|Silver|Copper|Olive|Cool mix'
 ];
 for(const viewer of document.querySelectorAll('.pv-panel')){
  const name=viewer.dataset.gallery,img=viewer.querySelector('img'),rows=viewer.querySelectorAll('.pv-label'),output=viewer.querySelector('output');
  let phase='a',page=1;
  function paint(){
   const src=name==='page'?name+page:name;
   const mode=viewer.querySelector('[data-mode="'+phase+'"]').textContent;
   img.src='pictures/pvm/'+src+phase+'.png';
   img.alt=viewer.querySelector('h4').textContent+' · '+mode+(output?' · page '+page:'');
   if(output){
    output.textContent='Page '+page+' / 10';
    const words=pages[page-1].split('|');
    rows.forEach((el,i)=>el.textContent=String(6*(page-1)+i+1).padStart(2,'0')+' '+words[i]);
   }
   for(const b of viewer.querySelectorAll('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===phase));
  }
  viewer.addEventListener('click',e=>{
   const b=e.target.closest('button');
   if(!b)return;
   if(b.dataset.mode)phase=b.dataset.mode;
   if(b.dataset.step)page=1+((page+Number(b.dataset.step)+9)%10);
   paint();
  });
  paint();
 }
})();
