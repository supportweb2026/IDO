// Local, ephemeral handoff. Only its one-way token digest is written to disk.
import http from 'node:http';
import crypto from 'node:crypto';
import fs from 'node:fs/promises';
const token=crypto.randomBytes(32).toString('hex');
await fs.writeFile(new URL('./cms-bootstrap.json',import.meta.url),JSON.stringify({hash:crypto.createHash('sha256').update(token).digest('hex'),expires:Date.now()+48*3600000}));
http.createServer((req,res)=>{if(req.url!=='/setup'){res.writeHead(404);res.end();return}res.writeHead(302,{'Location':'https://ido.ga/admin/setup#token='+token,'Cache-Control':'no-store','Referrer-Policy':'no-referrer'});res.end()}).listen(8793,'127.0.0.1',()=>console.log('Lien local privé de configuration prêt sur le port 8793.'));
