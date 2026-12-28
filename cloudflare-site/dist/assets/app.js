// Interactions du site IDO.
const racine=new URL('.',document.currentScript.src);
const toggle=document.querySelector('.menu-toggle');
const nav=document.querySelector('#nav');
toggle?.addEventListener('click',()=>{const expanded=toggle.getAttribute('aria-expanded')==='true';toggle.setAttribute('aria-expanded',String(!expanded));nav.classList.toggle('open',!expanded)});
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&nav.classList.contains('open')){nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');toggle.focus()}});

// Dans l'aperçu de l'administration, les textes doivent rester modifiables : on ne les découpe pas.
const edition=!!document.querySelector('script[src*="bridge.js"]');
const calme=matchMedia('(prefers-reduced-motion:reduce)').matches;
const borne=(x,a,b)=>Math.min(1,Math.max(0,(x-a)/(b-a)));
function decouper(element,parLettre){
 const texte=element.textContent,vue=document.createElement('span'),lecture=document.createElement('span');
 vue.ariaHidden='true';lecture.className='lu';lecture.textContent=texte;const pieces=[];
 for(const mot of texte.split(/([ \n]+)/)){
  if(!mot.trim()){vue.append(mot);continue}
  const m=document.createElement('span');m.style.display='inline-block';
  if(parLettre)for(const c of mot){const l=document.createElement('span');l.className='l';l.textContent=c;m.append(l);pieces.push(l)}
  else{m.className='m';m.textContent=mot;pieces.push(m)}
  vue.append(m);
 }
 element.replaceChildren(lecture,vue);return pieces;
}

// Accueil : la scène et les textes avancent avec le défilement.
const hero=document.querySelector('.hero');
if(hero&&!calme){
 const [a,c]=['.hero-a','.hero-c'].map(s=>hero.querySelector(s)),canvas=hero.querySelector('canvas');
 const lettres=edition?null:decouper(c,true);
 let scene,cible=0,p=0,image=0;
 const ecrire=(l,t)=>{const n=Math.round(t*l.length);l.forEach((e,i)=>{e.className=i>=n?'l':t<1&&i>n-3?'l neuf':'l vu'})};
 const poser=()=>{
  hero.style.setProperty('--p',p.toFixed(3));
  const montrer=(e,o)=>{e.style.opacity=o;e.style.visibility=o>0?'visible':'hidden'};
  montrer(a,1-borne(p,.05,.14));a.style.transform=`translateY(${-borne(p,0,.16)*60}px)`;
  montrer(c,borne(p,.46,.48));
  if(lettres)ecrire(lettres,borne(p,.47,.82));
  scene?.peindre(p);
 };
 const tour=()=>{image=0;p+=(cible-p)*.16;if(Math.abs(cible-p)<.0006)p=cible;poser();if(p!==cible)image=requestAnimationFrame(tour)};
 const suivre=()=>{const r=hero.getBoundingClientRect(),course=r.height-innerHeight;if(r.height<1)return;cible=borne(-r.top,0,course);if(cible!==p&&!image)image=requestAnimationFrame(tour)};
 addEventListener('scroll',suivre,{passive:true});addEventListener('resize',suivre);suivre();poser();
 // Le volume 3D ne se charge qu'une fois la page affichée ; sinon l'image fixe suffit.
 const charger=()=>import(new URL('scene.js',racine)).then(m=>{scene=m.creerScene(canvas,{accent:getComputedStyle(document.documentElement).getPropertyValue('--bleu').trim()});scene.peindre(p);canvas.classList.add('pret')}).catch(()=>canvas.remove());
 if(!navigator.connection?.saveData){const plus=()=>(window.requestIdleCallback||setTimeout)(charger);document.readyState==='complete'?plus():addEventListener('load',plus)}
}

// Textes suivis d'un visuel fixe.
document.querySelectorAll('.suivi').forEach(s=>{
 const items=[...s.querySelectorAll('.suivi-textes li')];s.classList.add('anime');
 const activer=i=>{s.dataset.etape=i;items.forEach((e,k)=>e.classList.toggle('actif',k===i))};activer(0);
 const ecouter=()=>{const y=innerHeight*(innerWidth>860?.5:.78);let i=0;items.forEach((e,k)=>{if(e.getBoundingClientRect().top<y)i=k});if(String(i)!==s.dataset.etape)activer(i)};
 addEventListener('scroll',ecouter,{passive:true});ecouter();
});

// Vitrine : les logos pilotent la piste, la piste met les logos à jour.
document.querySelectorAll('.vitrine').forEach(v=>{
 const piste=v.querySelector('.piste'),fiches=[...piste.children],onglets=[...v.querySelectorAll('.onglets button')];let actif=0;
 const aller=i=>{actif=Math.min(fiches.length-1,Math.max(0,i));piste.scrollTo({left:fiches[actif].offsetLeft-fiches[0].offsetLeft,behavior:calme?'auto':'smooth'});marquer()};
 const marquer=()=>onglets.forEach((o,i)=>o.setAttribute('aria-pressed',i===actif));
 onglets.forEach((o,i)=>o.addEventListener('click',()=>aller(i)));marquer();
 let fin;piste.addEventListener('scroll',()=>{clearTimeout(fin);fin=setTimeout(()=>{const x=piste.scrollLeft;if(x+piste.clientWidth>piste.scrollWidth-4){if(actif<fiches.length-2)actif=fiches.length-1}else actif=fiches.reduce((m,f,i)=>Math.abs(f.offsetLeft-fiches[0].offsetLeft-x)<Math.abs(fiches[m].offsetLeft-fiches[0].offsetLeft-x)?i:m,0);marquer()},120)},{passive:true});
 const f=document.createElement('div');f.className='fleches';
 for(const [nom,pas,d] of [['Produit précédent',-1,'M10 2 4 8l6 6'],['Produit suivant',1,'m6 2 6 6-6 6']]){const o=document.createElement('button');o.type='button';o.ariaLabel=nom;o.innerHTML=`<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="${d}"/></svg>`;o.addEventListener('click',()=>aller(actif+pas));f.append(o)}
 v.append(f);
});

// Titres et exigences : le texte s'éclaire quand il arrive à l'écran.
if(!calme&&!edition&&'IntersectionObserver' in window){
 const vue=new IntersectionObserver(l=>l.forEach(e=>{if(e.isIntersecting){e.target.classList.remove('attente');vue.unobserve(e.target)}}),{rootMargin:'0px 0px -22% 0px'});
 document.querySelectorAll('.titre').forEach(t=>{t.classList.add('attente');vue.observe(t)});
 document.querySelectorAll('.exigence').forEach(e=>{const mots=decouper(e,false),lire=()=>{const r=e.getBoundingClientRect(),n=borne(innerHeight*.88-r.top,0,innerHeight*.5+r.height*.4)*mots.length;mots.forEach((m,i)=>m.classList.toggle('vu',i<n))};addEventListener('scroll',lire,{passive:true});lire()});
}

const form=document.querySelector('#contact-form');
if(form){
 const requested=new URLSearchParams(location.search).get('offre');
 if(requested){const option=[...form.elements.service.options].find(o=>o.value.toLowerCase()===requested.toLowerCase());if(option)form.elements.service.value=option.value;}
 form.addEventListener('submit',event=>{
  event.preventDefault(); if(!form.reportValidity())return;
  const data=new FormData(form);
  const objet=`${data.get('service')}${data.get('company').trim()?' : '+data.get('company').trim():''}`;
  const texte=`Bonjour,\n\nJe suis ${data.get('name').trim()}${data.get('company').trim()?', '+data.get('company').trim():''}.\nJe souhaite vous parler de : ${data.get('service')}.\n\n${data.get('message').trim()}`;
  const adresse=JSON.parse(document.querySelector('#ido-site-config')?.textContent||'{}').email||'contact@ido.ga',etat=document.querySelector('#form-status'),copier=document.querySelector('#copier');
  copier.hidden=false;copier.onclick=()=>navigator.clipboard.writeText(texte).then(()=>{etat.textContent=`Message copié. Collez-le dans un e-mail adressé à ${adresse}.`},()=>{etat.textContent=`La copie n’a pas fonctionné. Écrivez-nous directement à ${adresse}.`});
  etat.textContent=`Votre messagerie s’ouvre avec le message prêt à envoyer. Si rien ne s’ouvre, copiez-le et envoyez-le à ${adresse}.`;
  location.href='mailto:'+adresse+'?subject='+encodeURIComponent(objet)+'&body='+encodeURIComponent(texte.replace(/\n/g,'\r\n'));
 });
}
