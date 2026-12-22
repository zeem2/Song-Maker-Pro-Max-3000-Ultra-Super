// Song Maker Pro Max 3000 Ultra Super - offline support
const CACHE='songmaker-v13';
const CORE=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png',
  'assets/singer.glb','assets/johan-sprites.png','vendor/three.module.min.js','vendor/GLTFLoader.js','vendor/BufferGeometryUtils.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  // the AI model files are big and are stored by the app itself, so skip them here
  if(/\.(onnx|wasm)$/.test(u.pathname)||u.pathname.includes('/samples/'))return;
  if(r.mode==='navigate'){ // newest page when online, saved copy when offline
    e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(CACHE).then(c=>c.put('index.html',cp));return res}).catch(()=>caches.match('index.html')));return}
  const ok=u.origin===location.origin||u.hostname==='cdn.jsdelivr.net'||u.hostname==='fonts.googleapis.com'||u.hostname==='fonts.gstatic.com';
  if(!ok)return;
  e.respondWith(caches.match(r).then(hit=>hit||fetch(r).then(res=>{if(res.ok||res.type==='opaque'){const cp=res.clone();caches.open(CACHE).then(c=>c.put(r,cp))}return res})));
});
