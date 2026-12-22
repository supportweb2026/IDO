const toggle=document.querySelector('.menu-toggle');
const nav=document.querySelector('#nav');
toggle?.addEventListener('click',()=>{const expanded=toggle.getAttribute('aria-expanded')==='true';toggle.setAttribute('aria-expanded',String(!expanded));nav.classList.toggle('open',!expanded)});
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&nav.classList.contains('open')){nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');toggle.focus()}});
const form=document.querySelector('#contact-form');
if(form){
 const requested=new URLSearchParams(location.search).get('offre');
 if(requested){const option=[...form.elements.service.options].find(o=>o.value.toLowerCase()===requested.toLowerCase());if(option)form.elements.service.value=option.value;}
 form.addEventListener('submit',event=>{
  event.preventDefault(); if(!form.reportValidity())return;
  const data=new FormData(form);
  const text=`Bonjour IDO,\n\nJe suis ${data.get('name').trim()}${data.get('company').trim()?' — '+data.get('company').trim():''}.\nJe souhaite vous parler de : ${data.get('service')}.\n\n${data.get('message').trim()}`;
  const config=JSON.parse(document.querySelector('#ido-site-config')?.textContent||'{}');
  const number=String(config.whatsapp||'24177970255').replace(/\D/g,'');
  const url='https://wa.me/'+number+'?text='+encodeURIComponent(text);
  const fallback=document.querySelector('#whatsapp-fallback');fallback.href=url;fallback.hidden=false;
  window.open(url,'_blank','noopener,noreferrer');
  document.querySelector('#form-status').textContent='Votre message est prêt. Confirmez son envoi dans WhatsApp. Si l’onglet ne s’ouvre pas, utilisez le lien ci-dessous.';
 });
}
