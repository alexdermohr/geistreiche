// Experimental strategy policies on the actual native Scratch VM.
// No replacement game engine, no writes to game variables. Test answers sample
// a success probability, then use the solution only as an input oracle.
// Usage: node test_balance.cjs [policyA] [policyB] [seed] [startingSide] [short|long] [accuracyA] [accuracyB]
// Policies are test agents, not character classes or models of children.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM||'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE||'scratch-storage');
const VM=VMmod.default||VMmod,Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296}}
const POLICIES={
  conqueror:{enemy:14,bridge:12,subject:3,neutral:0,defense:0,words:0,extra:false,p:.8},
  fortress:{enemy:2,bridge:14,subject:4,neutral:8,defense:1,words:3,extra:false,p:.8},
  letters:{enemy:3,bridge:3,subject:4,neutral:8,defense:0,words:3,extra:true,p:.8},
  scholar:{enemy:3,bridge:3,subject:12,neutral:8,defense:0,words:0,extra:false,p:.9},
  allrounder:{enemy:8,bridge:8,subject:8,neutral:6,defense:0,words:2,extra:true,p:.8},
  novice:{enemy:8,bridge:8,subject:8,neutral:6,defense:0,words:2,extra:true,p:.6}
};
// Geistschmied is intentionally not approximated by a free fabricated guardian.
// Its workshop/transfer path has separate native tests; a competing policy
// needs to complete that path through actual UI before claiming a comparison.
async function play(a,b,seed,starter,long,pA,pB){
 const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 let mp,ap,err=null;
 try{
  await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
  const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(x=>[x.name,x]));
  const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
  const policy=[null,{...POLICIES[a],p:pA??POLICIES[a]?.p},{...POLICIES[b],p:pB??POLICIES[b]?.p}],answerRng=[null,rng(seed^0x7f4a),rng(seed^0x1f93)],gameRng=rng(seed);
  assert(POLICIES[a]&&POLICIES[b]&&[policy[1].p,policy[2].p].every(x=>Number.isFinite(x)&&x>=0&&x<=1));assert([1,2].includes(starter));
  const randomOp=rt._primitives.operator_random;
  rt._primitives.operator_random=(args,util)=>{const prev=Math.random;try{Math.random=gameRng;return randomOp(args,util)}finally{Math.random=prev}};
  const waitOp=rt._primitives.control_wait;
  rt._primitives.control_wait=(args,u)=>waitOp({...args,DURATION:Math.min(Number(args.DURATION),.002)},u);
  const setup=[long?6:5,7,7,starter],turns=[],spending=[0,0,0],wordCount=[0,0,0],answers=[0,0,0];
  let last='',menuKind='',buyExtra=false,boost=false;
  const correct=()=>{const side=num('Partei');answers[side]++;return answerRng[side]()<policy[side].p};
  rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let ans='';
    if(q.includes('Deine Zahl')||q.includes('Wort, Zahl oder Ziffernfolge')||q.includes('Wähle 1, 2 oder 3.')){
      const sol=String(get('Lösung'));ans=correct()?sol:(q.includes('Wähle 1, 2')?String(Number(sol)%3+1):(sol==='999999999'?'999999998':'999999999'));
    }else if(q.includes('Fantasyname'))ans=num('Partei')===1?'Blau':'Rot';
    else throw Error('unhandled question '+q);
    setTimeout(()=>rt.emit('ANSWER',ans),5);
  }catch(e){err=e}});
  const wait=async(f,ms=20000)=>{const end=Date.now()+ms;while(Date.now()<end){if(err)throw err;if(f())return;await sleep(5)}throw Error('timeout '+phase()+' round '+get('Runde')+' side '+get('Partei')+' '+menuKind+' '+last)};
  const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
  const map=()=>phase()==='Karte'&&num('Auswahl')===0;
  mp=driveMenus(rt,v,(kind,allowed)=>{menuKind=kind;
    if(['Start','Held','Startpartei'].includes(kind))return setup.shift();
    if(['Übergabe','Passen'].includes(kind))return 1;
    if(kind==='Briefing'){if(buyExtra&&allowed.includes('4')){buyExtra=false;spending[num('Partei')]+=2;return 4}return 1}
    if(kind==='SchutzgeistHonig'){if(boost){boost=false;spending[num('Partei')]+=3;return 1}return 2}
    if(kind==='SchutzgeistCode')return 2;
    throw Error('unexpected menu '+kind);
  },e=>{err=e});
  ap=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible)rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}catch(e){err=e}},10);
  // Capture the active player's counters at the actual turn boundary,
  // before the existing hotseat controller swaps their private state.
  const snapshot=()=>Object.fromEntries(['XP','Honig','Stufe','Skill','SkillMathe','SkillSprache','SkillRoute','KopfSlot','HandSlot','FußSlot','LernVersuche','LernRichtig','Korrekturen','AnzahlWörter'].map(n=>[n,get(n)]));
  let endStats=null;
  const setOp=rt._primitives.data_setvariableto;
  rt._primitives.data_setvariableto=(args,u)=>{const r=setOp(args,u);if(args.VARIABLE?.name==='Phase'&&phase()==='Gegenzug')endStats=snapshot();return r};
  function neighbors(i){return Array.from({length:5},(_,k)=>Number(get('N'+(k+1))[i-1])).filter(Boolean)}
  function frontier(side,owners){
    const loc=num(side===1?'BOrt':'ROrt'),seen=new Set([loc]),todo=[[loc,0]],out=[];
    const fields=new Set(owners.map((o,i)=>o===side?Number(get('FachID')[i]):0).filter(x=>x>=1&&x<=4));
    const eligible=num('Runde')>=9&&owners.slice(0,32).filter(x=>x===side).length>=6&&fields.size>=3;
    while(todo.length){const [i,d]=todo.shift();for(const k of neighbors(i)){if(seen.has(k))continue;seen.add(k);
      if(owners[k-1]===side)todo.push([k,d+1]);else if(k<=32||eligible&&k===(side===1?34:33))out.push([k,d+1]);}}
    return {out,fields};
  }
  async function word(w){
    for(const l of w){const old=String(get('Eingabe'));await click('Biene '+l);await wait(()=>get('Eingabe')===old+l&&num('HainAktion')===0)}
    const h=num('Honig');await click('Biene Prüfen');await wait(()=>get('Eingabe')===''&&num('HainAktion')===0);
    assert.equal(num('Honig'),Math.min(3,h+1));wordCount[num('Partei')]++;
  }
  async function gather(n){
    if(!n)return;await click('HAIN');await wait(()=>phase()==='Hain'&&num('HainAktion')===0);
    const letters=String(get('Blütenzeichen')),found=new Set(get('Gefunden').map(x=>String(x).toUpperCase()));
    const available=get('Wortliste').map(x=>String(x).toUpperCase()).filter(w=>!found.has(w)&&w.includes(letters[0])&&[...w].every(l=>letters.includes(l)));
    for(const w of [...new Set(available)].sort((x,y)=>x.length-y.length||x.localeCompare(y)).slice(0,n))await word(w);
    await click('Biene Zur Karte');await wait(map);
  }
  async function course(){
    const x=num('PX'),y=num('PY'),grid=get('Raster'),todo=[[x,y,[]]],seen=new Set([x+','+y]);let route;
    while(todo.length){const [xx,yy,p]=todo.shift();if(xx===7&&yy===5){route=p;break}
      for(const [nx,ny] of [[xx+1,yy],[xx-1,yy],[xx,yy+1],[xx,yy-1]]){const key=nx+','+ny;if(nx<1||nx>7||ny<1||ny>5||seen.has(key)||grid[(ny-1)*7+nx-1]==='#')continue;seen.add(key);todo.push([nx,ny,[...p,[nx,ny]]])}}
    assert(route);
    // Spatial task is solved with BFS (not calibrated to the answer probability).
    for(const [nx,ny] of route){if(phase()!=='Parcours')break;vm.postIOData('mouse',{x:72+48*(nx-1)+24,y:86+40*(ny-1)+20,canvasWidth:480,canvasHeight:360,isDown:true});await wait(()=>num('PX')===nx&&num('PY')===ny||phase()!=='Parcours',3000);vm.postIOData('mouse',{x:0,y:0,canvasWidth:480,canvasHeight:360,isDown:false});await sleep(5)}
  }
  vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(map);
  const initialOwners=get('Besitz').map(Number),history=[null,new Set(),new Set()];
  initialOwners.forEach((side,i)=>{if(side>0)history[side].add(i+1)});
  const started=Date.now();
  while(num('Sieg')===0){
    await wait(()=>map()||num('Sieg')>0);if(num('Sieg')>0)break;
    const side=num('Partei'),p=policy[side],round=num('Runde'),before=get('Besitz').map(Number),initial=snapshot();
    endStats=null;let fortified=null;const turnStarted=Date.now();
    await gather(p.words);
    if(p.defense&&num('Honig')>=3&&num('HonigGenutzt')===0){
      const sites=before.map((o,i)=>i+1).filter(i=>i<=32&&before[i-1]===side&&Number(get('Schutz')[i-1])===1&&neighbors(i).some(k=>before[k-1]===3-side)&&Number(get('Eltern')[i-1])>0);
      if(sites.length){fortified=sites[0];boost=true;await click(get('Namen')[fortified-1]);await wait(()=>map()&&Number(get('Schutz')[fortified-1])===2)}
    }
    const {out,fields}=frontier(side,before);
    const score=([i,d])=>{if(i>32)return 10000;const f=Number(get('FachID')[i-1]);return -3*d+(before[i-1]===0?p.neutral:p.enemy)+(fields.has(f)||f>4?0:p.subject)+([4,5,20,21].includes(i)?p.bridge:0)-8*(Number(get('Schutz')[i-1])===2)-3*(Number(get('Typ')[i-1])===16)};
    out.sort((x,y)=>score(y)-score(x)||(side===1?x[0]-y[0]:y[0]-x[0]));
    let dest=out.length?out[0][0]:null;
    buyExtra=p.extra;
    if(dest===null)await click('PASS');else await click(get('Namen')[dest-1]);
    const deadline=Date.now()+60000;
    while(!(map()&&num('Partei')!==side)&&num('Sieg')===0&&Date.now()<deadline){
      if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){
        const n=num('LernVersuche'),sol=num('Lösung');await click('Antwort '+(correct()?sol:sol%3+1));
        await wait(()=>phase()!=='Auswahlfrage'||num('KlickAntwort')!==0||num('LernVersuche')>n,3000)
      }
      if(phase()==='Parcours')await course();
      if(err)throw err;await sleep(5);
    }
    assert(map()&&num('Partei')!==side||num('Sieg')>0,'unresolved turn');
    const after=get('Besitz').map(Number);
    assert(after.every(x=>[0,1,2].includes(x)));
    if(num('Sieg')===0){for(const [party,loc] of [[1,'BOrt'],[2,'ROrt']])assert.equal(after[num(loc)-1],party);assert.equal(num('Runde'),round+(side!==starter?1:0))}
    const captured=dest!==null&&before[dest-1]!==side&&after[dest-1]===side;
    const rec={round,side,dest,fortified,captured,hostileCapture:captured&&before[dest-1]===3-side,recaptured:captured&&history[side].has(dest),vmElapsedMs:Date.now()-turnStarted,blue:after.slice(0,32).filter(x=>x===1).length,red:after.slice(0,32).filter(x=>x===2).length,before:initial,after:endStats||snapshot()};
    if(captured)history[side].add(dest);turns.push(rec);console.log(JSON.stringify({turn:rec}));
    assert(turns.length<=48);
  }
  await wait(()=>phase()==='Ende');
  console.log(JSON.stringify({result:{a,b,seed,starter,long,accuracy:[policy[1].p,policy[2].p],vmElapsedMs:Date.now()-started,winner:num('Sieg'),round:num('Runde'),turns:turns.length,captures:turns.filter(t=>t.captured).length,hostileCaptures:turns.filter(t=>t.hostileCapture).length,recaptures:turns.filter(t=>t.recaptured).length,distinctTargets:new Set(turns.map(t=>t.dest).filter(Boolean)).size,fortifications:turns.filter(t=>t.fortified!==null).length,spending,wordCount,answers,blue:num('Blau'),red:num('Rot')}}));
 }finally{clearInterval(mp);clearInterval(ap);vm.stopAll();vm.quit()}
}
const [a='conqueror',b='allrounder',seed='1',starter='1',mode='short',pA,pB]=process.argv.slice(2);
play(a,b,Number(seed),Number(starter),mode==='long',pA===undefined?undefined:Number(pA),pB===undefined?undefined:Number(pB)).catch(e=>{console.error(e);process.exit(1)});