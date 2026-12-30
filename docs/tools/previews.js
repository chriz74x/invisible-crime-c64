const size=new ResizeObserver(entries=>{
 for(const {target,contentRect} of entries)if(target.firstChild)target.firstChild.style.transform='scale('+contentRect.width/1200+')'
});
const near=new IntersectionObserver(entries=>{
 for(const {target,isIntersecting} of entries){
  if(!isIntersecting){size.unobserve(target);target.replaceChildren();continue}
  const frame=document.createElement('iframe');
  frame.tabIndex=-1;frame.title='Tool preview';frame.sandbox='allow-scripts';frame.src=target.dataset.src;
  target.replaceChildren(frame);size.observe(target)
 }
},{rootMargin:'140px'});
document.querySelectorAll('.preview').forEach(p=>near.observe(p));
