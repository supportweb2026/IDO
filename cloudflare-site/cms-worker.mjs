import {clone,renderPage,validateState,escapeHtml} from './cms-core.mjs';
import catalog from './cms-catalog.json' with {type:'json'};

const OWNER='jimmy.rerambyha@ido.ga';
const ORIGIN='https://ido.ga';
const SCHEMA=`CREATE TABLE IF NOT EXISTS cms_documents (id TEXT PRIMARY KEY, body TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 0, updated TEXT NOT NULL, actor TEXT NOT NULL); CREATE TABLE IF NOT EXISTS cms_history (id TEXT PRIMARY KEY, body TEXT NOT NULL, revision INTEGER NOT NULL, created TEXT NOT NULL, actor TEXT NOT NULL, event TEXT NOT NULL); CREATE TABLE IF NOT EXISTS cms_media (id TEXT PRIMARY KEY, filename TEXT NOT NULL, mime TEXT NOT NULL, bytes BLOB NOT NULL, size INTEGER NOT NULL, created TEXT NOT NULL);`;
let initialized,jwksCache;
export function json(data,status=200){return Response.json(data,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}})}
function html(body,status=200,admin=false){return new Response(body,{status,headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':admin?'no-store':'no-cache','X-Content-Type-Options':'nosniff','Referrer-Policy':'strict-origin-when-cross-origin','Content-Security-Policy':"frame-ancestors 'self'; object-src 'none'; base-uri 'self'",'X-Robots-Tag':admin?'noindex, nofollow':'all'}})}
async function ensure(env){
 if(!env.IDO_DB)throw new Error('Le stockage de l’administration n’est pas encore connecté.');
 if(!initialized)initialized=(async()=>{
  await env.IDO_DB.exec(SCHEMA.replaceAll('; CREATE',';\nCREATE'));const body=JSON.stringify(catalog.default),now=new Date().toISOString();
  await env.IDO_DB.batch(['draft','published'].map(id=>env.IDO_DB.prepare('INSERT OR IGNORE INTO cms_documents (id,body,revision,updated,actor) VALUES (?,?,0,?,?)').bind(id,body,now,'Initialisation')));
  await migrate(env);
 })().catch(e=>{initialized=undefined;throw e});
 await initialized;
}
// Quand la mise en page change (catalog.version), les contenus enregistrés pour l'ancienne ne correspondent plus :
// on les archive dans l'historique, puis brouillon et version publiée repartent du nouveau contenu. Sans effet ensuite.
async function migrate(env){
 const stale="COALESCE(json_extract(body,'$.catalog'),1)<?",v=catalog.version,body=JSON.stringify(catalog.default),now=new Date().toISOString();
 await env.IDO_DB.batch([
  env.IDO_DB.prepare('INSERT INTO cms_history(id,body,revision,created,actor,event) SELECT lower(hex(randomblob(16))),body,revision,?,?,? FROM cms_documents WHERE '+stale).bind(now,'Mise à jour du site','Avant mise à jour',v),
  env.IDO_DB.prepare('UPDATE cms_documents SET body=?,revision=revision+1,updated=?,actor=? WHERE '+stale).bind(body,now,'Mise à jour du site',v)
 ]);
}
function decode(s){return Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0))}
async function identity(request,env){
 const host=new URL(request.url).hostname;
 if(env.LOCAL_DEV===true&&['127.0.0.1','localhost'].includes(host))return {email:OWNER,token:'local-development-only'};
 const team=env.ACCESS_TEAM_DOMAIN,aud=env.ACCESS_AUD;
 if(!team||!aud||!/^[a-z0-9-]+\.cloudflareaccess\.com$/.test(team))return null;
 const token=request.headers.get('Cf-Access-Jwt-Assertion');if(!token)return null;
 try{
  const parts=token.split('.');if(parts.length!==3)return null;
  const header=JSON.parse(new TextDecoder().decode(decode(parts[0]))),claims=JSON.parse(new TextDecoder().decode(decode(parts[1])));
  const now=Date.now()/1000;
  if(header.alg!=='RS256'||claims.iss!=='https://'+team||!Array.isArray(claims.aud)||!claims.aud.includes(aud)||!Number.isFinite(claims.exp)||claims.exp<now||claims.nbf>now+30||String(claims.email).toLowerCase()!==OWNER)return null;
  if(!jwksCache||jwksCache.until<Date.now()||jwksCache.team!==team){const r=await fetch('https://'+team+'/cdn-cgi/access/certs');if(!r.ok)return null;jwksCache={team,until:Date.now()+600000,keys:(await r.json()).keys}}
  const jwk=jwksCache.keys.find(k=>k.kid===header.kid);if(!jwk)return null;
  const key=await crypto.subtle.importKey('jwk',jwk,{name:'RSASSA-PKCS1-v1_5',hash:'SHA-256'},false,['verify']);
  const ok=await crypto.subtle.verify('RSASSA-PKCS1-v1_5',key,decode(parts[2]),new TextEncoder().encode(parts[0]+'.'+parts[1]));
  return ok?{email:OWNER,token}:null;
 }catch{return null}
}
async function csrf(user){return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode('IDO-CSRF:'+user.token)))).map(v=>v.toString(16).padStart(2,'0')).join('')}
async function bodyJson(request,max=900000){const raw=await request.text();if(raw.length>max)throw new Error('Le contenu est trop volumineux.');return JSON.parse(raw)}
async function read(env,id){
 const charger=async()=>{const row=await env.IDO_DB.prepare('SELECT body,revision,updated,actor FROM cms_documents WHERE id=?').bind(id).first();return {...row,state:JSON.parse(row.body)}};
 let doc=await charger();
 // Pendant un déploiement, l'ancienne version du site peut encore réécrire son propre contenu : on remigre.
 if((doc.state.catalog??1)<catalog.version){await migrate(env);doc=await charger()}
 // Contenu d'une version plus récente que ce code : ne pas l'afficher à moitié, ni y toucher.
 return doc.state.catalog===catalog.version?doc:{...doc,state:clone(catalog.default)};
}
async function api(request,env,user,path){
 await ensure(env);const method=request.method;
 if(!['GET','HEAD'].includes(method)){
  if(request.headers.get('Origin')!==new URL(request.url).origin||request.headers.get('X-IDO-CSRF')!==await csrf(user))return json({error:'La session a expiré. Rechargez l’administration.'},403);
 }
 if(path==='/admin/api/state'&&method==='GET'){
  const draft=await read(env,'draft'),published=await read(env,'published');
  return json({catalog,state:draft.state,revision:draft.revision,publishedRevision:published.revision,updated:draft.updated,actor:draft.actor,email:user.email,csrf:await csrf(user)});
 }
 if(path==='/admin/api/draft'&&method==='PUT'){
  const input=await bodyJson(request),state=validateState(catalog,input.state);const now=new Date().toISOString();
  if(!Number.isSafeInteger(input.revision))return json({error:'Révision invalide.'},400);
  const result=await env.IDO_DB.prepare('UPDATE cms_documents SET body=?,revision=revision+1,updated=?,actor=? WHERE id=\'draft\' AND revision=?').bind(JSON.stringify(state),now,user.email,input.revision).run();
  if(result.meta.changes!==1)return json({error:'Un autre onglet a modifié le brouillon. Rechargez avant de continuer.'},409);
  return json({revision:input.revision+1,updated:now});
 }
 if(path==='/admin/api/publish'&&method==='POST'){
  const input=await bodyJson(request);const draft=await read(env,'draft');
  if(draft.revision!==input.revision)return json({error:'Le brouillon a changé. Rechargez avant de publier.'},409);
  const now=new Date().toISOString(),id=crypto.randomUUID();
  const result=await env.IDO_DB.batch([
   env.IDO_DB.prepare("INSERT INTO cms_history(id,body,revision,created,actor,event) SELECT ?,body,revision,?,?,? FROM cms_documents WHERE id='published'").bind(id,now,user.email,'Avant publication'),
   env.IDO_DB.prepare("UPDATE cms_documents SET body=(SELECT body FROM cms_documents WHERE id='draft'),revision=revision+1,updated=?,actor=? WHERE id='published' AND EXISTS(SELECT 1 FROM cms_documents WHERE id='draft' AND revision=?)").bind(now,user.email,input.revision)
  ]);
  if(result[1].meta.changes!==1)return json({error:'Le brouillon a changé pendant la publication. Réessayez après rechargement.'},409);
  return json({published:true,updated:now});
 }
 if(path==='/admin/api/history'&&method==='GET')return json((await env.IDO_DB.prepare('SELECT id,revision,created,actor,event FROM cms_history ORDER BY created DESC LIMIT 50').all()).results);
 if(path==='/admin/api/restore'&&method==='POST'){
  const input=await bodyJson(request);const version=await env.IDO_DB.prepare('SELECT body FROM cms_history WHERE id=?').bind(String(input.id)).first();if(!version)return json({error:'Version introuvable.'},404);
  const state=validateState(catalog,JSON.parse(version.body));const now=new Date().toISOString();
  const result=await env.IDO_DB.prepare("UPDATE cms_documents SET body=?,revision=revision+1,updated=?,actor=? WHERE id='draft' AND revision=?").bind(JSON.stringify(state),now,user.email,input.revision).run();
  return result.meta.changes===1?json({restored:true}):json({error:'Le brouillon a changé. Rechargez l’administration.'},409);
 }
 if(path==='/admin/api/media'&&method==='GET')return json((await env.IDO_DB.prepare('SELECT id,filename AS name,mime,size,created FROM cms_media ORDER BY created DESC').all()).results.map(m=>({...m,url:'/media/'+m.id,type:m.mime==='application/pdf'?'document':'image'})));
 if(path==='/admin/api/media'&&method==='POST'){
  const size=Number(request.headers.get('Content-Length')||0);if(size>1100000)return json({error:'Le fichier doit peser moins de 1 Mo.'},413);
  const bytes=new Uint8Array(await request.arrayBuffer());if(bytes.length>1048576||bytes.length<12)return json({error:'Fichier trop volumineux ou invalide.'},400);
  const starts=(a)=>a.every((n,i)=>bytes[i]===n);const magic=new TextDecoder().decode(bytes.slice(0,12));
  const mime=starts([137,80,78,71,13,10,26,10])?'image/png':starts([255,216,255])?'image/jpeg':magic.startsWith('GIF87a')||magic.startsWith('GIF89a')?'image/gif':magic.startsWith('RIFF')&&magic.slice(8)==='WEBP'?'image/webp':magic.startsWith('%PDF-')?'application/pdf':null;
  if(!mime)return json({error:'Formats acceptés : JPEG, PNG, WebP, GIF et PDF.'},400);
  const name=(request.headers.get('X-File-Name')||'image').replace(/[^a-zA-Z0-9._ -]/g,'_').slice(0,120);const id=crypto.randomUUID(),now=new Date().toISOString();
  await env.IDO_DB.prepare('INSERT INTO cms_media(id,filename,mime,bytes,size,created) VALUES(?,?,?,?,?,?)').bind(id,name,mime,bytes.buffer,bytes.length,now).run();return json({id,name,mime,size:bytes.length,url:'/media/'+id,created:now,type:mime==='application/pdf'?'document':'image'},201);
 }
 return json({error:'Action introuvable.'},404);
}
export default {async fetch(request,env){
 const url=new URL(request.url),path=url.pathname;
 try{
  if(path==='/admin'||path.startsWith('/admin/')){
   const user=await identity(request,env);
   if(!user)return path.startsWith('/admin/api/')?json({error:'Connexion administrateur requise.'},401):html('<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Administration IDO</title><body style="font:18px system-ui;background:#080e1b;color:white;padding:8vw;max-width:800px"><img src="/assets/logo.svg" alt="IDO" width="110"><p style="color:#3ec0f0;font-size:12px;letter-spacing:.12em;margin-top:45px">IDO STUDIO</p><h1>Administration du site</h1><p style="line-height:1.8;color:#b3c4d9">'+(!env.ACCESS_TEAM_DOMAIN||!env.ACCESS_AUD?'Le dashboard est installé. Sa connexion sécurisée est en attente d’activation par le propriétaire du site.':'Connectez-vous à l’espace protégé pour administrer le site.')+'</p><p style="line-height:1.8;color:#91a6bf;font-size:14px">L’accès aux contenus et à leur modification est protégé.</p><a style="color:#3ec0f0" href="https://ido.ga/">Revenir au site ↗</a></body></html>',401,true);
   if(path.startsWith('/admin/api/'))return await api(request,env,user,path);
   if(path==='/admin/preview'){
    await ensure(env);const draft=await read(env,'draft');const page=renderPage(catalog,draft.state,url.searchParams.get('page')||'/',true);
    return html(page||'Page introuvable',page?200:404,true);
   }
   const target=new URL(request.url);if(path==='/admin'||path==='/admin/')target.pathname='/admin/index.html';
   const asset=await env.ASSETS.fetch(new Request(target,request));const response=new Response(asset.body,asset);response.headers.set('Cache-Control','no-store');response.headers.set('X-Robots-Tag','noindex, nofollow');response.headers.set('Content-Security-Policy',"frame-ancestors 'self'; object-src 'none'; base-uri 'self'");return response;
  }
  if(path.startsWith('/media/')){
   if(!env.IDO_DB||!/^\/media\/[0-9a-f-]{36}$/.test(path))return new Response('Introuvable',{status:404});
   const row=await env.IDO_DB.prepare('SELECT bytes,mime FROM cms_media WHERE id=?').bind(path.slice(7)).first();if(!row)return new Response('Introuvable',{status:404});
   const bytes=Array.isArray(row.bytes)?new Uint8Array(row.bytes):row.bytes;
   return new Response(bytes,{headers:{'Content-Type':row.mime,'Cache-Control':'public,max-age=31536000,immutable','X-Content-Type-Options':'nosniff','Content-Security-Policy':"sandbox; default-src 'none'"}});
  }
  if(path==='/_worker.js'||path.startsWith('/cms-'))return new Response('Introuvable',{status:404});
  if(request.method!=='GET'&&request.method!=='HEAD')return new Response('Méthode non autorisée',{status:405});
  if(path==='/sitemap.xml'){
   await ensure(env);const {state}=await read(env,'published');return new Response('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+state.pages.filter(p=>p.enabled).map(p=>'<url><loc>https://ido.ga'+escapeHtml(p.path)+'</loc></url>').join('')+'</urlset>',{headers:{'Content-Type':'application/xml','Cache-Control':'no-cache'}});
  }
  // Rubrique supprimée le 28/12/2026 : les anciens liens mènent aux expertises.
  if(path.startsWith('/sites-internet'))return new Response(null,{status:301,headers:{Location:'/solutions/','Cache-Control':'no-cache'}});
  if(path==='/'||/^\/[a-z0-9-]+\/$/.test(path)){
   let state=catalog.default;
   if(env.IDO_DB){await ensure(env);state=(await read(env,'published')).state}
   const page=renderPage(catalog,state,path,false);
   if(page){const response=html(request.method==='HEAD'?null:page);return response}
   const notFound=await env.ASSETS.fetch(new Request(new URL('/404.html',request.url),request));
   return new Response(notFound.body,{status:404,headers:notFound.headers});
  }
  return await env.ASSETS.fetch(request);
 }catch(e){
  if(path.startsWith('/admin/api/'))return json({error:e.message&&e.message.length<220?e.message:'Impossible de terminer cette action.'},400);
  if(path.startsWith('/admin/'))return html('<h1>Administration temporairement indisponible</h1><p>Réessayez dans quelques instants.</p>',503,true);
  // A storage outage must not take the public static site offline.
  return env.ASSETS.fetch(request);
 }
}};
