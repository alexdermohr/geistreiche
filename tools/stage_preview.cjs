// Lokale Bühnenvorschau ohne Scratch-Webseite: scratch-vm und scratch-render
// aus node_modules in Chromium, Schritte aus einer JSON-Datei, Bilder als PNG.
// Gedacht für Cloud-Sitzungen, in denen scratch.mit.edu/turbowarp.org gesperrt
// sind. Es ist eine Layoutvorschau (Bühne und Sprechblasen), keine Editor-Abnahme.
//   node tools/stage_preview.cjs schritte.json ausgabeordner
// Schritte: {"flag":1} {"click":"Figur"} {"phase":"Karte"} {"set":{"Phase":"Blume"}}
//           {"backdrop":"Blume"} {"render":1} {"wait":500} {"eval":"js"} {"shot":"name"}
const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const root=path.join(__dirname,'..'),nm=path.join(root,'node_modules');
const sb3=process.env.GEISTREICHE_SB3||path.join(root,'Geistreiche.sb3');
const [stepsFile,out]=process.argv.slice(2);
if(!stepsFile||!out){console.error('node tools/stage_preview.cjs schritte.json ausgabeordner');process.exit(2)}
const steps=JSON.parse(fs.readFileSync(stepsFile,'utf8'));fs.mkdirSync(out,{recursive:true});
const page=`<!doctype html><body style="margin:0"><canvas id="c" width="960" height="720" style="width:480px;height:360px"></canvas>
<script src="/nm/scratch-vm/dist/web/scratch-vm.js"></script><script src="/nm/scratch-render/dist/web/scratch-render.js"></script>
<script src="/nm/scratch-storage/dist/web/scratch-storage.js"></script><script>
window.boot=async()=>{const vm=new VirtualMachine(),S=ScratchStorage.ScratchStorage||ScratchStorage.default||ScratchStorage;
vm.attachStorage(new S());const r=new ScratchRender(document.getElementById('c'));r.setLayerGroupOrdering(['background','video','pen','sprite']);
vm.attachRenderer(r);await vm.loadProject(await (await fetch('/sb3')).arrayBuffer());window.vm=vm;vm.start();
const rt=vm.runtime,st=rt.getTargetForStage();window.V=n=>Object.values(st.variables).find(v=>v.name===n);
window.T=n=>rt.targets.find(t=>t.isOriginal&&t.getName()===n);window.sleep=ms=>new Promise(r=>setTimeout(r,ms));
window.until=async(f,ms=20000)=>{const t0=Date.now();while(!f()){if(Date.now()-t0>ms)throw new Error('timeout');await sleep(50)}}};
</script></body>`;
const server=http.createServer((q,s)=>{
  const f=q.url==='/sb3'?sb3:q.url.startsWith('/nm/')?path.join(nm,path.normalize(q.url.slice(4))):null;
  if(q.url==='/'){s.writeHead(200,{'content-type':'text/html'});return s.end(page)}
  if(!f||!f.startsWith(nm)&&f!==sb3||!fs.existsSync(f)){s.writeHead(404);return s.end()}
  s.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':'application/octet-stream'});fs.createReadStream(f).pipe(s);
}).listen(0,'127.0.0.1',async()=>{
  const browser=await chromium.launch({args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  let failed=false;
  try{
    const p=await browser.newPage({viewport:{width:480,height:360}});
    await p.goto(`http://127.0.0.1:${server.address().port}/`);await p.evaluate(()=>boot());
    for(const s of steps){
      try{
        if(s.flag)await p.evaluate(async()=>{vm.greenFlag();await sleep(1500)});
        if(s.click)await p.evaluate(async n=>{const t=T(n);if(!t)throw new Error('Figur fehlt: '+n);await until(()=>t.visible);vm.runtime.startHats('event_whenthisspriteclicked',null,t);await sleep(400)},s.click);
        if(s.phase)await p.evaluate(async n=>until(()=>V('Phase').value===n),s.phase);
        if(s.set)await p.evaluate(o=>{for(const [k,v] of Object.entries(o))V(k).value=v},s.set);
        if(s.backdrop)await p.evaluate(n=>{const st=vm.runtime.getTargetForStage();st.setCostume(st.getCostumeIndexByName(n))},s.backdrop);
        if(s.render)await p.evaluate(async()=>{vm.runtime.startHats('event_whenbroadcastreceived',{BROADCAST_OPTION:'render'});await sleep(600)});
        if(s.wait)await p.waitForTimeout(s.wait);
        if(s.eval)console.log(JSON.stringify(await p.evaluate(s.eval)));
        if(s.shot)await p.screenshot({path:path.join(out,s.shot+'.png')});
      }catch(e){failed=true;console.error('Schritt fehlgeschlagen',JSON.stringify(s),e.message)}
    }
  }finally{await browser.close();server.close()}
  process.exit(failed?1:0);
});
