export const clone=x=>JSON.parse(JSON.stringify(x));
export const escapeHtml=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function safeUrl(value,image=false){
 const s=String(value||'').trim();
 if(/[\u0000-\u0020\u007f\\]/.test(s)||s.startsWith('//'))return false;
 if(s.startsWith('/')||(!image&&s.startsWith('#')))return true;
 try{const u=new URL(s);return ['https:',...(!image?['mailto:','tel:']:[])].includes(u.protocol)}catch{return false}
}
export function templateFields(catalog,section){return catalog.templates[section.template]?.fields||[]}
export function fieldValue(catalog,state,instance,field){return Object.hasOwn(state.values,instance+':'+field.id)?state.values[instance+':'+field.id]:field.value}
export function renderBlock(catalog,state,template,instance){
 const t=catalog.templates[template];if(!t)return '';
 const fields=Object.fromEntries(t.fields.map(f=>[f.id,f]));
 return t.html.replace(/\{\{(key:)?(f\d+)\}\}/g,(_,key,id)=>{
  if(key)return escapeHtml(instance+':'+id);
  const f=fields[id];let value=fieldValue(catalog,state,instance,f);
  if(state.contact.hours!==catalog.default.contact.hours){
   if(['Lun. – ven. · 08h00 – 17h30','Lundi au vendredi'].includes(value.trim()))value=state.contact.hours;
   else if(value.trim()==='08h00 à 17h30')value='';
  }
  if((f.type==='url'||f.type==='image')&&!safeUrl(value,f.type==='image'))value=f.value;
  return escapeHtml(value);
 });
}
export function renderPage(catalog,state,path,preview=false){
 const page=state.pages.find(p=>p.path===path&&p.enabled);if(!page)return null;
 const source=catalog.pages.find(p=>p.id===page.id)||catalog.pages[0];
 const sections=page.sections.filter(s=>s.visible!==false).map(s=>'<div data-ido-section="'+escapeHtml(s.instance)+'" style="display:contents">'+renderBlock(catalog,state,s.template,s.instance)+'</div>').join('');
 let doc=source.shell.replace('{{HEADER}}',renderBlock(catalog,state,'header','header')).replace('{{FOOTER}}',renderBlock(catalog,state,'footer','footer')).replace('{{MAIN_CONTENT}}',sections).replaceAll('{{PAGE_TITLE}}',escapeHtml(page.title)).replaceAll('{{PAGE_DESCRIPTION}}',escapeHtml(page.description)).replaceAll('{{PAGE_CANONICAL}}','https://ido.ga'+escapeHtml(path));
 const extraLinks=state.pages.filter(p=>p.enabled&&p.showInMenu).map(p=>'<a href="'+escapeHtml(p.path)+'">'+escapeHtml(p.name)+'</a>').join('');
 if(extraLinks)doc=doc.replace('</nav>',extraLinks+'</nav>');
 doc=doc.replace(/<a ([^>]*?)href="([^"]+)"([^>]*)>/g,(all,before,href,after)=>all.replace(/ aria-current(?:="[^"]*")?/g,'').replace(/>$/,href===path?' aria-current="page">':'>'));
 const c=state.contact;const phone1=c.phone1.replace(/\D/g,''),phone2=c.phone2.replace(/\D/g,'');
 // Shared contact changes apply to all occurrences, including structured data.
 doc=doc.replaceAll('+241 77 97 02 55',escapeHtml(c.phone1)).replaceAll('+241 66 53 96 98',escapeHtml(c.phone2)).replaceAll('tel:+24177970255','tel:+'+phone1).replaceAll('tel:+24166539698','tel:+'+phone2).replaceAll('+24177970255','+'+phone1).replaceAll('Quartier Louis, Libreville',escapeHtml(c.address));
 const config=JSON.stringify({whatsapp:phone1}).replace(/</g,'\\u003c');
 const style='<style>:root{--ido-accent:'+state.theme.accent+';--ido-background:'+state.theme.background+'}body{background:var(--ido-background)}.primary{background:var(--ido-accent)}em,.text-link{color:var(--ido-accent)}[data-ido-field]{white-space:pre-line}.cms-photo{width:100%;height:auto;border-radius:8px}</style>';
 doc=doc.replace('</head>',style+'<script id="ido-site-config" type="application/json">'+config+'</script>'+(preview?'<script src="/admin/assets/bridge.js" defer></script>':'')+'</head>');
 if(preview)doc=doc.replace('name="robots"','name="previous-robots"').replace('</head>','<meta name="robots" content="noindex,nofollow"></head>');
 return doc;
}
export function validateState(catalog,input){
 const bad=m=>{throw new Error(m)};
 if(!input||!Array.isArray(input.pages)||!input.values||typeof input.values!=='object'||Array.isArray(input.values))bad('Format du contenu invalide.');
 if(input.pages.length<1||input.pages.length>40)bad('Le site doit contenir entre 1 et 40 pages.');
 const state={values:{},pages:[],theme:{},contact:{},revision:0};const allowed=new Map();
 for(const tid of ['header','footer'])for(const f of catalog.templates[tid].fields)allowed.set(tid+':'+f.id,f);
 const paths=new Set(),instances=new Set();
 for(const p of input.pages){
  if(typeof p.id!=='string'||!/^[a-zA-Z0-9-]{1,80}$/.test(p.id))bad('Identifiant de page invalide.');
  if(typeof p.path!=='string'||!(p.path==='/'||/^\/[a-z0-9-]{1,70}\/$/.test(p.path))||/^\/(admin|api|assets|media|404|cdn-cgi)\//.test(p.path)||paths.has(p.path))bad('Adresse de page invalide ou déjà utilisée.');
  paths.add(p.path);
  for(const key of ['name','title','description'])if(typeof p[key]!=='string'||p[key].length>1000)bad('Titre ou description trop long.');
  if(!Array.isArray(p.sections)||p.sections.length>45)bad('Trop de sections.');
  const sections=[];
  for(const s of p.sections){
   if(!catalog.templates[s.template]||['header','footer'].includes(s.template)||typeof s.instance!=='string'||!/^[a-zA-Z0-9-]{1,100}$/.test(s.instance)||instances.has(s.instance))bad('Section invalide.');
   instances.add(s.instance);sections.push({template:s.template,instance:s.instance,visible:s.visible!==false});
   for(const f of catalog.templates[s.template].fields)allowed.set(s.instance+':'+f.id,f);
  }
  state.pages.push({id:p.id,path:p.path,name:p.name.trim()||'Nouvelle page',title:p.title,description:p.description,enabled:p.enabled!==false,showInMenu:p.showInMenu===true,sections});
 }
 if(!state.pages.some(p=>p.path==='/'&&p.enabled))bad('La page d’accueil doit rester active.');
 if(Object.keys(input.values).length>6000)bad('Trop de champs.');
 for(const [k,v]of Object.entries(input.values)){
  const f=allowed.get(k);if(!f)continue;
  if(typeof v!=='string'||v.length>20000)bad('Un texte est trop long.');
  if(['url','image'].includes(f.type)&&!safeUrl(v,f.type==='image'))bad('Un lien ou une adresse d’image n’est pas valide. Utilisez une adresse https ou un chemin du site.');
  if(v!==f.value)state.values[k]=v;
 }
 for(const key of ['accent','background']){if(!/^#[a-fA-F0-9]{6}$/.test(input.theme?.[key]||''))bad('Couleur invalide.');state.theme[key]=input.theme[key]}
 for(const key of ['phone1','phone2','address','hours']){const v=input.contact?.[key];if(typeof v!=='string'||v.length>250||!v.trim())bad('Coordonnées invalides.');state.contact[key]=v.trim()}
 for(const key of ['phone1','phone2'])if(!/^\+?[\d ()-]{7,35}$/.test(state.contact[key]))bad('Numéro de téléphone invalide.');
 if(JSON.stringify(state).length>800000)bad('Le contenu dépasse la taille autorisée.');
 return state;
}
