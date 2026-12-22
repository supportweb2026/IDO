(()=>{
 const origin=new URL(document.baseURI).origin;
 const outline=document.createElement('style');outline.textContent='[data-ido-field]:hover{outline:2px solid #23b8e7!important;outline-offset:4px;cursor:pointer}[data-ido-field][contenteditable=true]{outline:2px solid #23b8e7!important;background:#1faed422;min-width:15px}';document.head.append(outline);
 document.addEventListener('click',e=>{
  const item=e.target.closest('[data-ido-field]');const link=e.target.closest('a');
  if(link||item)e.preventDefault();
  if(item)parent.postMessage({type:'ido-select',key:item.dataset.idoField},origin);
  else if(link)parent.postMessage({type:'ido-select',key:link.dataset.idoLink},origin);
 },true);
 document.addEventListener('dblclick',e=>{const item=e.target.closest('ido-text[data-ido-field]');if(!item)return;e.preventDefault();item.contentEditable='true';item.focus();item.addEventListener('blur',()=>{item.contentEditable='false';parent.postMessage({type:'ido-edit',key:item.dataset.idoField,value:item.textContent},origin)},{once:true})});
 document.addEventListener('submit',e=>e.preventDefault(),true);
 addEventListener('message',e=>{if(e.source!==parent||e.origin!==origin||e.data?.type!=='ido-highlight')return;const item=[...document.querySelectorAll('[data-ido-field],[data-ido-link]')].find(n=>n.dataset.idoField===e.data.key||n.dataset.idoLink===e.data.key);if(item){item.scrollIntoView({behavior:'smooth',block:'center'});item.animate([{outline:'3px solid #23b8e7'},{outline:'3px solid transparent'}],{duration:1800})}});
})();
