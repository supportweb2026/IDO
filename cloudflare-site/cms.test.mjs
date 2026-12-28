import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import worker from './cms-worker.mjs';
import {sqliteAdapter,staticAssets} from './cms-local.mjs';
import {renderPage,clone,validateState} from './cms-core.mjs';
import catalog from './cms-catalog.json' with {type:'json'};

test('Authentication, durable drafts, publication, rollback, uploads and input validation',async()=>{
 const db=sqliteAdapter(':memory:');const env={IDO_DB:db,ASSETS:staticAssets,LOCAL_DEV:true};
 async function req(path,method='GET',data,options={}){const headers={...(method==='GET'?{}:{Origin:'http://127.0.0.1:8792','Content-Type':'application/json','X-IDO-CSRF':token}),...options.headers};return worker.fetch(new Request('http://127.0.0.1:8792'+path,{method,headers,...(data?{body:typeof data==='string'?data:JSON.stringify(data)}:{})}),options.env||env)}
 let token='';
 const unauthorized=await worker.fetch(new Request('https://ido.ga/admin/api/state',{headers:{'Cf-Access-Authenticated-User-Email':'jimmy.rerambyha@ido.ga','Cf-Access-Jwt-Assertion':'forged.token.value'}}),{IDO_DB:db,ASSETS:staticAssets});assert.equal(unauthorized.status,401);
 const data=await(await req('/admin/api/state')).json();token=data.csrf;assert.equal(data.catalog.pages.length,9);assert.equal(data.revision,0);
 const state=clone(data.state),home=state.pages[0].sections[0],field=catalog.templates[home.template].fields.find(f=>f.value.includes('Des fondations solides'));
 assert.ok(field);const key=home.instance+':'+field.id;state.values[key]='Un titre modifié <script>alert(1)</script>';
 const ancien=await req('/sites-internet/');assert.equal(ancien.status,301);assert.equal(ancien.headers.get('location'),'/solutions/');
 const before=await(await req('/')).text();assert.ok(!before.includes('Un titre modifié'));
 assert.equal((await req('/admin/api/draft','PUT',{state,revision:0},{headers:{Origin:'https://example.org'}})).status,403);
 assert.equal((await req('/admin/api/draft','PUT',{state,revision:0},{headers:{'X-IDO-CSRF':'wrong'}})).status,403);
 let saved=await req('/admin/api/draft','PUT',{state,revision:0});assert.equal(saved.status,200);assert.equal((await saved.json()).revision,1);
 assert.equal((await req('/admin/api/draft','PUT',{state,revision:0})).status,409);
 const preview=await(await req('/admin/preview?page=/')).text();assert.ok(preview.includes('Un titre modifié &lt;script&gt;'));assert.ok(!preview.includes('<script>alert(1)</script>'));
 assert.ok(!(await(await req('/')).text()).includes('Un titre modifié'));
 assert.equal((await req('/admin/api/publish','POST',{revision:1})).status,200);assert.ok((await(await req('/')).text()).includes('Un titre modifié &lt;script&gt;'));
 const history=await(await req('/admin/api/history')).json();assert.equal(history.length,1);
 assert.equal((await req('/admin/api/restore','POST',{id:history[0].id,revision:1})).status,200);
 const restored=await(await req('/admin/api/state')).json();assert.equal(restored.revision,2);assert.equal(restored.state.values[key],undefined);assert.ok((await(await req('/')).text()).includes('Un titre modifié'));
 const invalid=clone(state),urlField=catalog.templates[home.template].fields.find(f=>f.type==='url');invalid.values[home.instance+':'+urlField.id]='javascript:alert(1)';assert.equal((await req('/admin/api/draft','PUT',{state:invalid,revision:2})).status,400);
 const svg=await req('/admin/api/media','POST','<svg onload="alert(1)"></svg>',{headers:{'Content-Type':'image/svg+xml','X-File-Name':'unsafe.svg'}});assert.equal(svg.status,400);
 const img=await fs.readFile(new URL('./dist/assets/photo-equipe.webp',import.meta.url));
 const uploaded=await worker.fetch(new Request('http://127.0.0.1:8792/admin/api/media',{method:'POST',headers:{Origin:'http://127.0.0.1:8792','X-IDO-CSRF':token,'Content-Type':'image/webp','X-File-Name':'illustration.webp'},body:img}),env);assert.equal(uploaded.status,201);const info=await uploaded.json();const returned=await req(info.url);assert.equal(returned.headers.get('content-type'),'image/webp');assert.deepEqual(Buffer.from(await returned.arrayBuffer()),img);
 const add=clone(restored.state);add.pages.push({id:'page-example',path:'/exemple/',name:'Exemple',title:'Exemple | IDO',description:'Une nouvelle page.',enabled:true,showInMenu:true,sections:[{template:'new-text',instance:'custom-example',visible:true}]});
 const valid=validateState(catalog,add);assert.ok(renderPage(catalog,valid,'/exemple/').includes('href="/exemple/"'));valid.pages.at(-1).enabled=false;assert.equal(renderPage(catalog,valid,'/exemple/'),null);
 valid.contact.phone1='+241 01 23 45 67';valid.contact.hours='Du lundi au samedi · 09h – 18h';const rendered=renderPage(catalog,valid,'/contact/');assert.ok(rendered.includes('tel:+24101234567'));valid.contact.email='bonjour@ido.ga';assert.ok(renderPage(catalog,valid,'/contact/').includes('mailto:bonjour@ido.ga'));assert.ok(!renderPage(catalog,valid,'/contact/').includes('contact@ido.ga'));assert.ok(rendered.includes('Du lundi au samedi'));
 // A signed Access token is required even when an attacker injects identity headers.
 const keys=await crypto.subtle.generateKey({name:'RSASSA-PKCS1-v1_5',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'},true,['sign','verify']);const jwk=await crypto.subtle.exportKey('jwk',keys.publicKey);jwk.kid='test-key';const originalFetch=globalThis.fetch;globalThis.fetch=async url=>{assert.equal(url,'https://ido-test.cloudflareaccess.com/cdn-cgi/access/certs');return Response.json({keys:[jwk]})};
 async function jwt(email,aud='test-audience',exp=Math.floor(Date.now()/1000)+60){const h=Buffer.from(JSON.stringify({alg:'RS256',kid:'test-key'})).toString('base64url'),p=Buffer.from(JSON.stringify({email,aud:[aud],iss:'https://ido-test.cloudflareaccess.com',exp})).toString('base64url');const s=await crypto.subtle.sign('RSASSA-PKCS1-v1_5',keys.privateKey,new TextEncoder().encode(h+'.'+p));return h+'.'+p+'.'+Buffer.from(s).toString('base64url')}
 const prod={IDO_DB:db,ASSETS:staticAssets,ACCESS_TEAM_DOMAIN:'ido-test.cloudflareaccess.com',ACCESS_AUD:'test-audience'};
 const auth=async t=>worker.fetch(new Request('https://ido.ga/admin/api/state',{headers:{'Cf-Access-Jwt-Assertion':t}}),prod);
 try{assert.equal((await auth(await jwt('jimmy.rerambyha@ido.ga'))).status,200);assert.equal((await auth(await jwt('someone@example.org'))).status,401);assert.equal((await auth(await jwt('jimmy.rerambyha@ido.ga','wrong'))).status,401);assert.equal((await auth(await jwt('jimmy.rerambyha@ido.ga','test-audience',1))).status,401)}finally{globalThis.fetch=originalFetch}
 db.close();
});

test('Un contenu enregistré avec l’ancienne mise en page est archivé puis remplacé, une seule fois',async()=>{
 const db=sqliteAdapter(':memory:');
 await db.exec("CREATE TABLE cms_documents (id TEXT PRIMARY KEY, body TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 0, updated TEXT NOT NULL, actor TEXT NOT NULL)");
 const old=JSON.stringify({values:{'home-0:f1':'Ancien titre'},pages:[{id:'p0',path:'/',name:'Accueil',title:'Ancien',description:'',enabled:true,sections:[{template:'home-7',instance:'home-7'}]}],theme:{accent:'#21b7e3',background:'#080e1b'},contact:catalog.default.contact});
 for(const id of ['draft','published'])await db.prepare('INSERT INTO cms_documents VALUES(?,?,3,?,?)').bind(id,old,'2026-10-21','Jimmy').run();
 for(let i=0;i<2;i++){
  const isolate=(await import('./cms-worker.mjs?isolate='+i)).default;
  const body=await(await isolate.fetch(new Request('https://ido.ga/'),{IDO_DB:db,ASSETS:staticAssets})).text();
  assert.ok(body.includes('Des fondations solides'));assert.ok(!body.includes('#080e1b'));
 }
 const rows=(await db.prepare('SELECT * FROM cms_documents').all()).results;assert.deepEqual(rows.map(r=>r.revision),[4,4]);
 const history=(await db.prepare('SELECT * FROM cms_history').all()).results;assert.equal(history.length,2);assert.ok(history[0].body.includes('Ancien titre'));
 // L'ancienne version réécrit son contenu pendant la bascule : la même instance s'en remet.
 const isolate=(await import('./cms-worker.mjs?isolate=1')).default,lire=async()=>(await isolate.fetch(new Request('https://ido.ga/contact/'),{IDO_DB:db,ASSETS:staticAssets})).text();
 await db.prepare('UPDATE cms_documents SET body=?').bind(old).run();assert.ok((await lire()).includes('contact@ido.ga'));
 // Une version plus récente du contenu n'est ni affichée à moitié, ni écrasée.
 const futur=JSON.stringify({...JSON.parse(old),catalog:catalog.version+1});await db.prepare('UPDATE cms_documents SET body=?').bind(futur).run();
 assert.ok((await lire()).includes('contact@ido.ga'));assert.equal((await db.prepare('SELECT body FROM cms_documents').first()).body,futur);
 db.close();
});
