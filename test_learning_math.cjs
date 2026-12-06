// Independent arithmetic reference, actual native generator/checker; deterministic sampled coverage.
const fs=require('node:fs'),assert=require('node:assert/strict');
const M=require('scratch-vm'),S=require('scratch-storage'),VM=M.default||M,Storage=S.ScratchStorage||S.default||S;
const vm=new VM();vm.attachStorage(new Storage());const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(process.argv[2]));const rt=vm.runtime,stage=rt.getTargetForStage(),c=rt.targets.find(t=>t.getName()==='Spielregie');
 const v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v])),set=(n,x)=>{v[n].value=x},get=n=>v[n].value,num=n=>Number(get(n));
 const proc=name=>{const p=Object.values(c.blocks._blocks).find(b=>b.opcode==='procedures_prototype'&&b.mutation?.proccode===name);assert(p,name);return c.blocks.getBlock(p.parent).next};
 const generate=proc('Erzeuge eine Standardaufgabe'),check=proc('Prüfe eine Standardantwort');
 const run=async start=>{const t=rt._pushThread(start,c,{stackClick:true});for(let i=0;i<200&&rt.threads.includes(t);i++)await sleep(5);assert(!rt.threads.includes(t),'native routine timeout')};
 let seed=349701;rt._primitives.operator_random=a=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Number(a.FROM)+Math.floor((seed/4294967296)*(Number(a.TO)-Number(a.FROM)+1))};
 vm.setTurboMode(true);vm.start();
 const branches=new Set(),visuals=new Set();let count=0;
 for(let f=1;f<=5;f++)for(const h of [0,1]){
  const expectedBranches=f===3?3:2,expectedVisual=f>=3?12:0,localBranches=new Set(),localVisual=new Set();
  for(let i=0;i<240&&(localBranches.size<expectedBranches||localVisual.size<expectedVisual||i<10);i++){
   set('Art',f);set('Schutzgeist',v.Lernprofil?1-h:h);if(v.Lernprofil)set('Lernprofil',h?3:1);set('FragenBenutzt',[]);set('Phase','Aufgabe');
   await run(generate);
   if(v.Aufgabenstufe)assert.equal(num('Aufgabenstufe'),h);
   const k=num('AltFrage'),a=num('A'),b=num('B'),c=num('C'),d=num('D'),scene=get('AufgabenBild');let result;
   if(f===1){const n=1000*a+100*b+10*c;result=k===1?(h?n:b):(h?n+300:1000*Math.floor((n+500)/1000))}
   if(f===2)result=k===1?(h?a*b-c:a*b):(h?b+c:b);
   if(f===3)result=k===1?(h?100*a+b:100*a):k===2?(h?1000-(100*a+10*b):60*a):(h?a:2*a+b);
   if(f===4)result=k===1?(h?a*b:2*(a+b)):(a*b-(h?4:0));
   if(f===5)result=k===1?(h?2*a+b:b):(a+c+(h?b:0));
   assert(Number.isFinite(result));assert.equal(num('Lösung'),result,JSON.stringify({f,h,k,a,b,c,d,scene}));
   if(scene!=='Rechnen'){assert.equal(stage.getCostumes()[stage.currentCostume].name,scene);localVisual.add(scene);visuals.add(scene)}
   localBranches.add(k);branches.add([f,h,k].join(':'));
   set('AntwortText',String(result));await run(check);assert.equal(num('AntwortOK'),1);
   set('AntwortText',String(result+1));await run(check);assert.equal(num('AntwortOK'),0);count++;
  }
  assert.equal(localBranches.size,expectedBranches,JSON.stringify({f,h,localBranches:[...localBranches]}));assert.equal(localVisual.size,expectedVisual,JSON.stringify({f,h,localVisual:[...localVisual]}));console.log('PASS family',f,'tier',h,'branches',localBranches.size,'visuals',localVisual.size);
 }
 assert.equal(branches.size,22);assert.equal(visuals.size,72);console.log('PASS',count,'independently computed native math cases,',branches.size,'template branches,',visuals.size,'visuals;',2*count,'checks');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>vm.quit());
