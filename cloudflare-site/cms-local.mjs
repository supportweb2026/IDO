import http from 'node:http';
import {DatabaseSync} from 'node:sqlite';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import worker from './cms-worker.mjs';

const root=path.dirname(fileURLToPath(import.meta.url)),assets=path.join(root,'dist');
export function sqliteAdapter(filename){
 const db=new DatabaseSync(filename);
 const wrap=(sql,args=[])=>({bind(...values){return wrap(sql,values)},async first(){return db.prepare(sql).get(...args)||null},async all(){return {results:db.prepare(sql).all(...args)}},async run(){const r=db.prepare(sql).run(...args.map(v=>v instanceof ArrayBuffer?new Uint8Array(v):v));return {success:true,meta:{changes:Number(r.changes)}}}});
 return {prepare:wrap,async exec(sql){db.exec(sql);return {count:1}},async batch(statements){db.exec('BEGIN');try{const result=[];for(const s of statements)result.push(await s.run());db.exec('COMMIT');return result}catch(e){db.exec('ROLLBACK');throw e}},close(){db.close()}};
}
const mime={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.mjs':'text/javascript','.svg':'image/svg+xml','.json':'application/json','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png','.pdf':'application/pdf','.xml':'application/xml','.txt':'text/plain'};
export const staticAssets={async fetch(request){
 const url=new URL(request.url);let relative=decodeURIComponent(url.pathname);if(relative.endsWith('/'))relative+='index.html';
 const target=path.resolve(assets,'.'+relative);if(!target.startsWith(assets+path.sep)||path.basename(target)==='_worker.js')return new Response('Introuvable',{status:404});
 try{return new Response(await fs.readFile(target),{headers:{'Content-Type':mime[path.extname(target)]||'application/octet-stream'}})}catch{return new Response('Introuvable',{status:404})}
}};
if(process.argv[1]===fileURLToPath(import.meta.url)){
 const env={IDO_DB:sqliteAdapter(path.join(root,'research','cms-local.sqlite')),ASSETS:staticAssets,LOCAL_DEV:true};
 const server=http.createServer(async(req,res)=>{try{const url='http://127.0.0.1:8792'+req.url;const buffers=[];for await(const part of req)buffers.push(part);const body=Buffer.concat(buffers);const request=new Request(url,{method:req.method,headers:req.headers,...(!['GET','HEAD'].includes(req.method)?{body,duplex:'half'}:{})});const response=await worker.fetch(request,env);res.writeHead(response.status,Object.fromEntries(response.headers));res.end(Buffer.from(await response.arrayBuffer()))}catch(e){res.writeHead(500);res.end(e.message)}});
 server.listen(8792,'127.0.0.1',()=>console.log('IDO Studio local : http://127.0.0.1:8792/admin/ — authentification de développement limitée à cette adresse locale.'));
}
