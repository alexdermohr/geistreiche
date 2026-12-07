// Real native Scratch VM smoke tests, not just JSON validation.
const fs=require('fs'),assert=require('assert/strict');
// Optional reproducible strategy experiment; not part of the ordinary CI suite.
const probe=process.argv.includes('strategy-probe')?{
  policy:process.env.BALANCE_POLICY||'adaptive',limit:Number(process.env.BALANCE_LIMIT||16),seed:Number(process.env.BALANCE_SEED||431),
  gear:process.env.BALANCE_GEAR||'none',guard:process.env.BALANCE_GUARD||'none'
}:null;
if(probe){
  assert.deepEqual(process.argv.slice(2),['strategy-probe'],'Run strategy-probe on its own');
  assert(['rush','expand','intercept','adaptive','defend','counter'].includes(probe.policy));
  assert([16,24,32].includes(probe.limit));
  assert(['none','boots','shield','staff','mixed'].includes(probe.gear));
  assert(['none','home','home-all','front'].includes(probe.guard));
  assert(Number.isInteger(probe.seed)&&probe.seed>=0&&probe.seed<=0xffffffff);
  let seed=probe.seed;Math.random=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296};
}
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod,Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ordinaryPlans=()=>Array.from({length:5**5},(_,i)=>Array.from({length:5},(_,j)=>1+Math.floor(i/5**j)%5));
const magicPlans=(all,offset)=>[...all,...all.flatMap(a=>a.flatMap((d,i)=>d<5?[[...a.slice(0,i),d+offset,...a.slice(i+1)]]:[]))];
const arenaMove=(p,d,shield=false)=>{const [dx,dy]=[[0,-1],[1,0],[0,1],[-1,0],[0,0]][d-1],x=(p-1)%5+dx,y=Math.floor((p-1)/5)+dy,q=5*y+x+1;return x>=0&&x<5&&y>=0&&y<3&&(shield||![2,14].includes(q))?q:p};
const bowPairs=[1,2,3,4].flatMap(a=>[1,2,3,4].filter(b=>Math.abs(a-b)!==2).map(b=>[a,b]));
const bowCode=(a,b)=>14+4*(a-1)+b-1;
const bowPlans=all=>all.flatMap(a=>a.flatMap((d,i)=>i>0&&d===5&&a[i-1]===5?bowPairs.map(([f,g])=>a.map((v,j)=>j===i?bowCode(f,g):v)):[]));
const arenaMovePlan=(p,d,previous)=>{if(d>=14){const a=1+Math.floor((d-14)/4),b=1+(d-14)%4;if(previous!==5||!bowPairs.some(([f,g])=>a===f&&b===g))return [p,0];const m=arenaMove(p,a),z=arenaMove(m,b);return [p,m!==p&&z!==m?z:0]}const staff=d>9,u=arenaMove(p,d>5?d-(staff?9:5):d,d>5&&!staff);return staff?[p,u]:[u,0]};
const arenaScore=(a,b)=>{let x=6,y=10,s=0,t=0;const runes=new Set([3,8,13]);for(let i=0;i<5;i++){const [u,z]=arenaMovePlan(x,a[i],a[i-1]),[v,w]=arenaMovePlan(y,b[i],b[i-1]);if(u!==v&&!(u===y&&v===x)){x=u;y=v}if(runes.delete(x))s++;if(runes.delete(y))t++;if(z!==w){if(runes.delete(z))s++;if(runes.delete(w))t++}}return s-t};
// Synthetic analytical opponent of the bot. This uses the documented route
// distribution, never the already locked hidden DuellPlanRot.
function publicDuelPlan(get){
  const role=Number(get('DuellAngreifer')),gear=Number(get('Ausgeruestet')[1]);
  const bank=get('DuellBotPläne').map(Number),magic=get('DuellMagiePläne').map(Number);
  const routes=(role===1?[0,4,5]:[0,6,7]).map(i=>bank.slice(i*5,i*5+5));
  const usable=(gear===2||gear===3)&&Number(get(gear===2?'Schutzmagie':'Runenmagie')[1])===1&&Number(get('Funken')[1])>=1;
  if(usable){const i=(gear-2)*2+role-1;routes.push(magic.slice(i*5,i*5+5))}
  const all=ordinaryPlans(),ownGear=Number(get('Ausgeruestet')[0]);
  const ownMagic=(ownGear===2||ownGear===3)&&Number(get(ownGear===2?'Schutzmagie':'Runenmagie')[0])===1&&Number(get('Funken')[0])>=1;
  let best=null,value=-Infinity;
  for(const plan of ownMagic?magicPlans(all,ownGear===2?5:9):all){
    const scores=routes.map(r=>arenaScore(plan,r));
    const v=100*scores.filter(x=>x>=(role===1?1:0)).length+scores.reduce((a,b)=>a+b,0)-(plan.some(d=>d>5)?0.1:0);
    if(v>value){best=plan;value=v}
  }
  return best;
}
// Development-only policies. Compare the public threat distance with the
// actual return route, including the native two-owned-edge travel rule.
// No advice or computed distance is exposed to the human player.
function defensiveTarget(get,legal,policy,trace){
  const [origin,enemy]=get('Ort').map(Number),owners=get('Besitz').map(Number);
  const dist=(a,b)=>Number(get('Kartendistanzen')[(a-1)*30+b-1]);
  const neighbors=n=>Array.from({length:30},(_,i)=>i+1).filter(k=>dist(n,k)===1);
  const equipped=get('Ausgeruestet').map(Number),wallet=get('Funken').map(Number),trained=get('Wegekunde').map(Number);
  const boots=side=>equipped[side-1]===1&&wallet[side-1]>=1&&trained[side-1]===1;
  // Conservative enemy lower bound, even if future captures enable more shortcuts.
  const enemyEdges=dist(enemy,1),enemyTurns=boots(2)&&enemyEdges>1?1+Math.ceil((enemyEdges-1)/2):enemyEdges;
  const returnTurns=n=>{
    const mine=owners.slice();mine[n-1]=1;
    const visited=new Set([n]),queue=[[n,0]];
    for(let i=0;i<queue.length;i++){
      const [u,d]=queue[i];if(u===1)return d;
      const direct=neighbors(u),reachable=[...direct];
      if(boots(1))for(const m of direct)if(mine[m-1]===1&&m!==enemy)
        for(const v of neighbors(m))if(mine[v-1]===1&&v!==enemy)reachable.push(v);
      for(const v of reachable)if(!visited.has(v)){visited.add(v);queue.push([v,d+1])}
    }
    return Infinity;
  };
  if(policy==='counter'&&legal.includes(enemy))return enemy;
  const candidates=[...legal,0]; // 0 is an actual Pass action, never a fake move.
  const value=n=>{
    const end=n||origin,back=returnTurns(end),risk=Math.max(0,back-Math.max(0,enemyTurns-1));
    const capture=n&&owners[n-1]!==1?1:0;
    const urgent=enemyTurns<=3||returnTurns(origin)>=enemyTurns-1;
    const repetition=trace.slice(-3).filter(t=>t.target===n).length;
    if(urgent){
      // At home, hold the castle if its capture is imminent. Counter policy
      // can instead engage an opponent directly above.
      if(enemyTurns<=2&&end===1)return 1000+(n?0:1);
      return -100*risk-12*back+6*capture-2*dist(end,enemy)-repetition;
    }
    return -100*risk+16*capture-3*dist(end,enemy)-2*back-(n?0:4)-repetition;
  };
  return candidates.sort((a,b)=>value(b)-value(a)||a-b)[0];
}
function strategyTarget(get,legal,policy,trace){
  if(['defend','counter'].includes(policy))return defensiveTarget(get,legal,policy,trace);
  if(legal.includes(2))return 2;
  const owner=n=>Number(get('Besitz')[n-1]),dist=(a,b)=>Number(get('Kartendistanzen')[(a-1)*30+b-1]),enemy=Number(get('Ort')[1]);
  const neutrals=Array.from({length:28},(_,j)=>j+3).filter(n=>owner(n)===0);
  const frontier=n=>neutrals.filter(k=>dist(n,k)===1).length;
  const nearest=n=>neutrals.length?Math.min(...neutrals.map(k=>dist(n,k))):dist(n,2);
  // Dijkstra over public graph, purely a test policy; occupied enemy site
  // is expensive but not forbidden. Defense takes priority near own castle.
  const approach=n=>{
    const d=Array(31).fill(Infinity),done=new Set();d[n]=0;
    for(let i=0;i<30;i++){
      const u=Array.from({length:30},(_,j)=>j+1).filter(j=>!done.has(j)).sort((a,b)=>d[a]-d[b])[0];
      if(u===2)return d[u];done.add(u);
      for(let v=1;v<=30;v++)if(dist(u,v)===1)d[v]=Math.min(d[v],d[u]+1+(v===enemy?8:0));
    }
    return d[2];
  };
  const value=n=>{
    if(policy==='rush')return -10*dist(n,2)+(owner(n)!==1?1:0);
    if(policy==='expand')return (owner(n)===0?100:owner(n)===2?10:0)-5*nearest(n)+frontier(n)-(enemy===n?20:0);
    if(policy==='intercept')return -10*dist(n,enemy)+(owner(n)!==1?1:0);
    if(dist(enemy,1)<=3)return -10*dist(n,enemy)+(owner(n)===1?2:0);
    return -10*approach(n)-(enemy===n?80:0)+(owner(n)!==1?2:0)-trace.slice(-3).filter(t=>t.target===n).length;
  };
  return legal.slice().sort((a,b)=>value(b)-value(a)||a-b)[0];
}
async function game(hotseat,school=false){
 const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 try{
  await vm.loadProject(fs.readFileSync(__dirname+'/Geistreiche.sb3'));
  // Real site costumes must fit the board and leave distinct tap areas.
  const sites=rt.targets.filter(t=>/^Ort \d+ /.test(t.getName()));
  assert.equal(sites.length,30);
  for(const a of sites){
    assert(Math.abs(a.x)+28<=240 && Math.abs(a.y)+23<=180,'Site outside stage: '+a.getName());
    for(const b of sites)if(a!==b)assert(Math.abs(a.x-b.x)>=56 || Math.abs(a.y-b.y)>=46,
      'Overlapping site hit areas: '+a.getName()+' / '+b.getName());
  }
  const stage=rt.getTargetForStage(),vars=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
  const get=n=>vars[n].value;
  assert(!vars.Leser&&!vars.Audio);
  for(const name of ['Burgwarnung','EigeneBurgwege','GegnerBurgwege','GegnerBurgFruehestens'])assert(!vars[name],'No automated strategic assessment: '+name);
  assert(!stage.getCostumes().some(c=>c.name==='Lage'));
  assert(!rt.targets.some(t=>/^(Burgwarnung|Eigene Burgwege|Gegner Burgwege|Gegner früheste Züge|Burggefahr erklärt|Lage zurück|Gegner Ausrüstung Lage)$/.test(t.getName())));
  for(const name of ['Audio','Ja','Noch nicht','Hören','Karte hören','Laut weiter'])assert(!rt.targets.some(t=>t.getName()===name));
  assert(rt.targets.every(t=>!t.sprite.sounds.length));
  const lessons=['01 Hallo','02 Bewegung','03 Tanz','04 Rechnen','05 Frage','06 Logik','07 Muster'];
  const expected=['1 · Begrüßen','2 · Bewegen','3 · Tanzen','4 · Rechnen','5 · Eigene Frage','6 · Logikgeist','7 · Tanzmuster'];
  for(const color of ['Blau','Rot']){
    for(const [i,name] of lessons.entries()){
      const target=rt.targets.find(x=>x.getName()===name+' '+color);
      assert(target,'Missing '+name+' '+color);
      const blocks=target.blocks._blocks;
      const defs=Object.values(blocks).filter(x=>x.opcode==='procedures_definition');
      const names=defs.map(d=>blocks[d.inputs.custom_block.block].mutation.proccode);
      assert.deepEqual(names,i===2?[expected[i],'Oben prüfen','Landung prüfen']:i===5?[expected[i],'Zahl finden','Antwort prüfen']:i<3?[expected[i]]:[expected[i],'Antwort prüfen']);
      assert.equal(defs[0].x,24);assert.equal(defs[0].y,24);
      assert(Object.keys(target.comments||{}).length>0,'Missing native lesson comment');
    }
  }
  assert.deepEqual(rt.targets.filter(t=>lessons.some(n=>t.getName().startsWith(n+' '))).map(t=>t.getName()),['Blau','Rot'].flatMap(c=>lessons.map(n=>n+' '+c)));
  assert(Object.values(stage.blocks._blocks).filter(x=>x.opcode==='procedures_definition').length>=10);
  // Every site have distinct, valid task IDs.
  const pools=get('Aufgabenpool').map(Number), offsets=get('Aufgabenoffset').map(Number), counts=get('Aufgabenzahl').map(Number);
  assert.equal(counts.length,30);assert.equal(offsets.length,30);
  let taskTotal=0;
  for(let slot=0;slot<30;slot++){
    const count=counts[slot], start=offsets[slot]-1, ids=pools.slice(start,start+count);
    assert(count >= 3,'Too few tasks at slot '+slot);
    assert.equal(new Set(ids).size,count);
    assert(ids.every(id=>id>=1&&id<=get('Loesung').length));
    assert.equal(start,slot===0?0:offsets[slot-1]-1+counts[slot-1]);
    taskTotal+=count;
  }
  assert.equal(pools.length,offsets[29]-1+counts[29]);
  assert(taskTotal>=90);
  const wait=async(f,ms=12000)=>{let end=Date.now()+ms;while(Date.now()<end){if(f())return;await sleep(10)}throw Error('timeout '+get('Phase')+' actor='+get('Spieler')+' click='+get('Klick')+' action='+get('Aktion'))};
  const adjacent=(a,b)=>get('KanteA').some((x,i)=>(Number(x)===a&&Number(get('KanteB')[i])===b)||(Number(x)===b&&Number(get('KanteB')[i])===a));
  const assertMap=()=>{
    const actor=Number(get('Spieler')),origin=Number(get('Ort')[actor-1]);
    assert.equal(Number(get('Startort')),origin);
    const boots=!Number(get('Schulmission'))&&(Number(get('Ausgeruestet')[actor-1])===1||([5,8].includes(origin)&&Number(get('Besitz')[origin-1])===actor))&&Number(get('Wegekunde')[actor-1])===1&&Number(get('Funken')[actor-1])>=1;
    const owned=n=>Number(get('Besitz')[n-1])===actor&&Number(get('Ort')[2-actor])!==n;
    get('Eltern').forEach((parent,i)=>{
      const n=i+1;let expected=adjacent(origin,n)?origin:0;
      if(!expected&&boots&&n!==origin&&owned(n))expected=Array.from({length:30},(_,j)=>j+1).find(m=>adjacent(origin,m)&&owned(m)&&adjacent(m,n))||0;
      assert.equal(Number(parent),expected,'Legal map parent '+n);
    });
  };
  const phase=async s=>{await wait(()=>get('Phase')===s);if(s==='Karte')assertMap()};
  const travelByTurn=new Map();
  const oldGlide=rt._primitives.motion_glidesecstoxy;
  rt._primitives.motion_glidesecstoxy=(args,u)=>{
    if(/^(08 Held |Antibald$)/.test(u.target.getName())&&get('Phase')==='Reise'){
      const side=Number(get('Spieler')),turn=Number(get('Zug')),origin=Number(get('Ort')[side-1]),route=get('Route').map(Number);
      assert([1,2].includes(route.length),'Journey has one or two edges');
      const forward=[origin,...route.slice().reverse()];
      for(let j=1;j<forward.length;j++)assert(adjacent(forward[j-1],forward[j]),'Journey crossed a non-neighbor edge');
      if(route.length===2){
        assert(Number(get('Ausgeruestet')[side-1])===1||([5,8].includes(origin)&&Number(get('Besitz')[origin-1])===side),'Two-edge travel requires equipped boots or owned station');assert.equal(Number(get('Wegekunde')[side-1]),1);
        assert(route.every(n=>Number(get('Besitz')[n-1])===side),'Boots may not skip enemy or neutral sites');
      }
      const prev=travelByTurn.get(turn);
      if(prev)assert.deepEqual(prev,[side,origin,...route],'Second movement in one turn');
      else travelByTurn.set(turn,[side,origin,...route]);
    }
    return oldGlide(args,u);
  };
  const click=async n=>{let t=rt.targets.find(t=>t.getName()===n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
  const dest=i=>rt.targets.find(t=>t.getName().startsWith('Ort '+i+' ')).getName();
  const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.025)},u);
  vm.setTurboMode(true);vm.start();vm.greenFlag();await phase('Modus');await click(school===true?'Schulmission':hotseat?'Zwei Spieler':'Einzelspieler');
  if(school===true){await phase('Schulstart');await click('Schule beginnen')}
  if(!hotseat){await phase('Gegnerwahl');await click(probe?'Gegner schwer':'Gegner leicht')}
  await phase('Karte');
  if(probe)vars.Rundenlimit.value=probe.limit;
  assert.equal(Number(get('Spieler')),1);
  // Solve the current native scene with its public inputs (test oracle only).
  const solveScene=async()=>{
    await wait(()=>['Aufgabe','Muffins','Gans','Logical'].includes(get('Phase')));
    if(get('Phase')==='Muffins'){
      const target=Number(get('MuffinSoll'));
      for(let basket=1;basket<=3;basket++)while(Number(get('Koerbe')[basket-1])>target){
        const old=Number(get('Koerbe')[basket-1]);await click('Korb minus '+basket);await wait(()=>Number(get('Koerbe')[basket-1])===old-1);
      }
      for(let basket=1;basket<=3;basket++)while(Number(get('Koerbe')[basket-1])<target){
        const old=Number(get('Koerbe')[basket-1]);await click('Korb '+basket);await wait(()=>Number(get('Koerbe')[basket-1])===old+1);
      }
      await click('Muffin prüfen');
    }else if(get('Phase')==='Gans'){
      const cursed=!Number(get('Hotseat'))&&Number(get('Besitz')[Number(get('Ziel'))-1])===2;
      const row=cursed?2:0;
      for(const [name,x,y] of [[cursed?'Süden':'Norden',0,row],['Osten',1,row],['Osten',2,row],['Osten',3,row],['Osten',4,row],[cursed?'Norden':'Süden',4,1]]){
        await click('Gans '+name);await wait(()=>Number(get('GansX'))===x&&Number(get('GansY'))===y);
      }
      await click('Gans prüfen');
    }else if(get('Phase')==='Logical'){
      const solutions=JSON.parse(require('node:child_process').execFileSync('python3',['-c',
        'import json;from logicals import PUZZLES,validate;from korrumpierung import REPAIR_LOGICALS;print(json.dumps([validate(p)[0] for p in PUZZLES+REPAIR_LOGICALS]))'],{cwd:__dirname,encoding:'utf8'}));
      const solution=solutions[Number(get('Aufgabe'))-(get('Loesung').length-solutions.length)-1];
      assert.equal(solution.length,Number(get('LogikN')));
      for(let k=0;k<solution.length;k++){
        const order=get('LogikReihe').map(Number);if(order[k]===solution[k])continue;
        const j=order.indexOf(solution[k])+1;
        await click('Logik Karte '+(k+1));await wait(()=>Number(get('LogikAuswahl'))===k+1);
        await click('Logik Karte '+j);await wait(()=>Number(get('LogikAuswahl'))===0&&Number(get('LogikReihe')[k])===solution[k]);
      }
      await click('Logik prüfen');
    }else await click('Antwort '+Number(get('Loesung')[Number(get('Aufgabe'))-1]));
    await wait(()=>['Ungeist','GeistDuell','Feedback'].includes(get('Phase')));
  };
  const solveSpirit=async()=>{
    if(get('Phase')==='Ungeist'){
      const art=Number(get('GeistArt'));
      await click(art===4?'Ungeist UND':art===1?'Ungeist Plus':'Ungeist Mal');
      await wait(()=>Number(get('UngeistOK'))===1);
      await click('Ungeist prüfen');
    }else if(get('Phase')==='GeistDuell')await click('Geist Antwort '+Number(get('GeistRichtig')));
    await phase('Feedback');
  };
  const begin=async(n)=>{await click(dest(n));await wait(()=>['Brief','DuellPlan'].includes(get('Phase')));if(get('Phase')==='DuellPlan'){assert(!hotseat);await planDuel(['adaptive','defend','counter'].includes(probe?.policy)?publicDuelPlan(get):[2,2,3,1,1]);await phase('DuellErgebnis');assert.equal(Number(get('DuellSieger')),1);await click('Duell weiter')}else await click('Herausforderung beginnen')};
  const refresh=async()=>{await click('Geistschmiede');await phase('Schmiede');await click('Schmiede zurück');await phase('Karte')};
  const actorRound=async(round)=>{await waitWithDuels(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Runde'))===round);assertMap()};
  const siteCostume=n=>rt.targets.find(t=>t.getName()===dest(n)).getCostumes()[rt.targets.find(t=>t.getName()===dest(n)).currentCostume].name;
  const guards=()=>rt.targets.filter(t=>t.getName()==='Wachen'&&!t.isOriginal);
  const guardIndex=t=>Number(Object.values(t.variables).find(v=>v.name==='Wachort')?.value);
  await wait(()=>guards().length===28);assert.deepEqual(guards().map(guardIndex).sort((a,b)=>a-b),Array.from({length:28},(_,i)=>i+3));
  const guardCostume=n=>{const t=guards().find(t=>guardIndex(t)===n);assert(t);return t.getCostumes()[t.currentCostume].name};
  const planDuel=async(commands)=>{
    const plan=Number(get('DuellPlaner'))===1?'DuellPlanBlau':'DuellPlanRot';
    for(let i=0;i<commands.length;i++){
      const d=commands[i];
      if(d>5){const staff=d>9;await click(staff?'Duell Stab':'Duell Schild');await wait(()=>Number(get('DuellZauberWahl'))===(staff?3:2));}
      await click('Duell Richtung '+(d>9?d-9:d>5?d-5:d));await wait(()=>get(plan).length===i+1);
      assert.equal(Number(get(plan)[i]),d);
    }
    await click('Duell planen');
  };
  const hotseatAttackerWins=async()=>{
    assert(hotseat);assert.equal(get('Phase'),'DuellPlan');
    const side=Number(get('DuellAngreifer'));
    await planDuel(side===1?[3,2,2,1,1]:[1,4,4,3,3]);
    await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');
    await planDuel([5]);await phase('DuellErgebnis');assert.equal(Number(get('DuellSieger')),side);
    await click('Duell weiter');
  };
  const duelOutcomes=[];
  const recordProbeDuel=()=>{
    if(probe)duelOutcomes.push({round:Number(get('Runde')),attacker:Number(get('DuellAngreifer')),winner:Number(get('DuellSieger')),target:Number(get('Ziel')),gear:get('Ausgeruestet').map(Number),cast:get('DuellMagieGenutzt').map(Number),points:[Number(get('DuellBlauPunkte')),Number(get('DuellRotPunkte'))]});
  };
  const waitWithDuels=async(predicate)=>{
    while(!predicate()){
      await wait(()=>predicate()||get('Phase')==='DuellPlan',25000);
      if(predicate())return;
      assert(!hotseat&&Number(get('DuellPlaner'))===1);
      await planDuel(['adaptive','defend','counter'].includes(probe?.policy)?publicDuelPlan(get):[2,2,3,1,1]);await phase('DuellErgebnis');recordProbeDuel();await click('Duell weiter');
    }
  };
  if(school==='public-gear'){
    const target=n=>rt.targets.find(t=>t.getName()===n);
    const costume=n=>target(n).getCostumes()[target(n).currentCostume].name;
    await wait(()=>target('Gegner Ausrüstung Karte').visible);
    assert.equal(costume('Gegner Ausrüstung Karte'),'Ohne Ausrüstung');
    vars.Ausgeruestet.value[1]=1;vars.Stiefel.value[1]=1;vars.Wegekunde.value[1]=0;vars.Funken.value[1]=3;
    await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),'Stiefel inaktiv');
    vars.Wegekunde.value[1]=1;
    await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),'Stiefel bereit');
    for(const [kind,skill,owned,label] of [[2,'Schutzmagie','Schild','Schild'],[3,'Runenmagie','Stab','Stab']]){
      vars.Ausgeruestet.value[1]=kind;vars[owned].value[1]=1;vars[skill].value[1]=0;
      await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),label+' inaktiv');
      vars[skill].value[1]=1;vars.Funken.value[1]=0;await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),label+' inaktiv');
      vars.Funken.value[1]=1;await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),label+' bereit');
    }
    const before=JSON.stringify([get('Ort'),get('Besitz'),get('Funken'),get('Zug'),get('Runde'),get('Spieler')]);
    await click('Gegner Ausrüstung Karte');await sleep(100);
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Funken'),get('Zug'),get('Runde'),get('Spieler')]),before);
    assert.equal(get('Phase'),'Karte');
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    await refresh();await click(dest(5));await phase('DuellPlan');
    await wait(()=>!target('Gegner Ausrüstung Karte').visible&&target('Gegner Ausrüstung Duell').visible);
    assert.equal(costume('Gegner Ausrüstung Duell'),'Stab bereit');
    assert.equal(get('DuellPlanBlau').length,0);assert.equal(get('DuellPlanRot').length,5);
    console.log('PASS public equipment readiness only, no strategic prediction, read-only HUD and private duel');return;
  }
  if(school==='public-gear-hotseat'){
    const target=n=>rt.targets.find(t=>t.getName()===n);
    const costume=n=>target(n).getCostumes()[target(n).currentCostume].name;
    vars.Ausgeruestet.value=[2,3];vars.Schild.value[0]=1;vars.Schutzmagie.value[0]=1;
    vars.Stab.value[1]=1;vars.Runenmagie.value[1]=1;vars.Funken.value=[3,3];
    await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),'Stab bereit');
    await click('Passen');await phase('Uebergabe');await wait(()=>!target('Gegner Ausrüstung Karte').visible);
    await click('Übergabe');await phase('Karte');await wait(()=>target('Gegner Ausrüstung Karte').visible);
    assert.equal(Number(get('Spieler')),2);assert.equal(costume('Gegner Ausrüstung Karte'),'Schild bereit');
    console.log('PASS mirrored hotseat public equipment');return;
  }
  if(school==='duel-balance'){
    // Independent exhaustive test oracle over native arena plan data.
    const all=ordinaryPlans();
    const flat=get('DuellBotPläne').map(Number),bank=Array.from({length:flat.length/5},(_,i)=>flat.slice(i*5,i*5+5));
    assert.equal(bank.length,8);
    const score=arenaScore;
    const max=(plans,indices,attacker)=>Math.max(...plans.map(a=>indices.filter(i=>score(a,bank[i])>=(attacker===1?1:0)).length));
    for(const offset of [0,5,9]){
      const plans=offset?magicPlans(all,offset):all;
      assert.equal(plans.length,offset?15625:3125);
      assert.equal(max(plans,[0,1,2,3,4,5,6,7],1),offset===9?6:5);assert.equal(max(plans,[0,1,2,3,4,5,6,7],2),7);
      assert.equal(max(plans,[0,4,5],1),offset===9?2:1);assert.equal(max(plans,[0,6,7],2),2);
      const magic=get('DuellMagiePläne').map(Number);
      assert.equal(magic.length,20);
      for(const [role,normal] of [[1,[0,4,5]],[2,[0,6,7]]])for(const kind of [0,1]){
        const index=kind*2+role-1,extra=magic.slice(index*5,index*5+5);
        assert.equal(extra.filter(d=>d>5).length,1);
        assert.equal(score([5,5,5,5,5],extra)<0,true,'Spell route collects a rune unopposed');
        const routes=[...normal.map(i=>bank[i]),extra];
        assert.equal(Math.max(...plans.map(a=>routes.filter(r=>score(a,r)>=(role===1?1:0)).length)),role===1?(offset===9?3:2):3);
      }
    }
    const bows=bowPlans(all);assert.equal(bows.length,6000);
    assert.equal(max(bows,[0,1,2,3,4,5,6,7],1),5);assert.equal(max(bows,[0,1,2,3,4,5,6,7],2),7);
    assert.equal(max(bows,[0,4,5],1),1);assert.equal(max(bows,[0,6,7],2),2);
    const extra=get('DuellMagiePläne').map(Number);
    for(const [role,normal] of [[1,[0,4,5]],[2,[0,6,7]]])for(const kind of [0,1]){
      const index=kind*2+role-1,routes=[...normal.map(i=>bank[i]),extra.slice(index*5,index*5+5)];
      assert.equal(Math.max(...bows.map(a=>routes.filter(r=>score(a,r)>=(role===1?1:0)).length)),role===1?2:3);
    }
    const example=[2,5,bowCode(2,1),3,2],opponent=bank[5];
    assert.equal(score(example,opponent),1);
    assert(!magicPlans(all,9).some(a=>a[0]===2&&a[3]===3&&a[4]===2&&score(a,opponent)>0));
    console.log('PASS 6000 charged bow routes, no increased worst-case coverage, situational alternative');
    // Verify the live native selection for each of the hard-role choices.
    const rnd=rt._primitives.operator_random;let pick=1;
    rt._primitives.operator_random=(a,u)=>Number(a.FROM)===1&&Number(a.TO)===3&&Number(get('DuellAktiv'))===1?pick:rnd(a,u);
    vars.GegnerStufe.value=3;
    for(let i=1;i<=3;i++){
      pick=i;vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
      // This case checks the ordinary bank; red cannot buy magic here.
      vars.Funken.value[1]=0;vars.Ausgeruestet.value[1]=0;
      vars.GegnerLetztesZiel.value=0;await refresh();
      await click(dest(5));await phase('DuellPlan');assert.deepEqual(get('DuellPlanRot').map(Number),bank[[0,4,5][i-1]]);
      const before=Number(get('Zug'));await planDuel(i===2?[2,2,1,3,2]:[5]);await phase('DuellErgebnis');
      if(i===2){
        assert.deepEqual(get('DuellPlanRot').map(Number),[4,4,3,4,4]);
        assert.equal(Number(get('DuellBlauPunkte')),1);assert.equal(Number(get('DuellRotPunkte')),1);
        assert.equal(Number(get('DuellSieger')),2,'Ordinary route ties, defender holds');
      }
      await click('Duell weiter');
      await wait(()=>get('Phase')==='DuellPlan'&&Number(get('Spieler'))===2||get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Zug'))>before,25000);
      if(get('Phase')==='DuellPlan'){
        assert.equal(Number(get('DuellAngreifer')),2);assert.deepEqual(get('DuellPlanRot').map(Number),bank[[0,6,7][i-1]]);
        await planDuel(['adaptive','defend','counter'].includes(probe?.policy)?publicDuelPlan(get):[2,2,3,1,1]);await phase('DuellErgebnis');await click('Duell weiter');
      }
      await wait(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1,25000);
    }
    console.log('PASS exhaustive arena: 3125 ordinary routes, 15625 each with shield/staff, normal and equipped hard worst-case bounds, native hard role-specific bot selection');return;
  }
    const editNumber=(name,opcode,input,oldValue,newValue)=>{
      const t=rt.targets.find(x=>x.getName()===name);assert(t);const blocks=t.blocks._blocks;
      const n=Object.values(blocks).find(x=>x.opcode===opcode);
      const field=Object.values(blocks[n.inputs[input].block].fields)[0];assert.equal(Number(field.value),oldValue);
      field.value=String(newValue);t.blocks.resetCache();
    };
  if(school==='duell-code'){
    assert(hotseat);vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    vars.Funken.value=[3,3];vars.Schild.value[0]=1;vars.Schutzmagie.value[0]=1;vars.Ausgeruestet.value[0]=2;await refresh();
    await click(dest(5));await phase('DuellPlan');
    const before=JSON.stringify([get('Ort'),get('Besitz'),get('Funken'),get('Zug'),get('Runde')]);
    await click('Duell Richtung 2');await wait(()=>get('DuellPlanBlau').length===1);
    const open=async()=>{await click('Duell Code');await phase('DuellCode')};
    const run=async()=>{await click('Duell Code übernehmen')};
    const failure=async(msg,old)=>{await wait(()=>get('Phase')==='DuellCode'&&get('DuellCodeMeldung')===msg&&get('DuellEntwurf').length===0);assert.deepEqual(get('DuellPlanBlau').map(Number),old);assert.equal(get('DuellPlanRot').length,0)};
    const t=rt.targets.find(x=>x.getName()==='11 Duell Blau'),blocks=t.blocks._blocks;
    const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Mein Duellprogramm');
    const loop=blocks[def.next],call=blocks[loop.inputs.SUBSTACK.block];
    const setRepeat=(n)=>{Object.values(blocks[loop.inputs.TIMES.block].fields)[0].value=String(n);t.blocks.resetCache()};
    const setCommand=(name,n)=>{
      const proto=Object.values(blocks).find(x=>x.opcode==='procedures_prototype'&&x.mutation.proccode===name);
      const old=Object.values(call.inputs)[0],id=JSON.parse(proto.mutation.argumentids)[0];
      call.inputs={[id]:old};call.mutation.proccode=name;call.mutation.argumentids=proto.mutation.argumentids;
      Object.values(blocks[old.block].fields)[0].value=String(n);t.blocks.resetCache();
    };
    await open();await run();await phase('DuellPlan');assert.deepEqual(get('DuellPlanBlau').map(Number),[5,5]);
    assert.equal(get('DuellEntwurf').length,0);assert.equal(get('DuellPlanRot').length,0);
    setRepeat(6);await open();await run();await failure('Bitte 1 bis 5 Befehle.',[5,5]);
    setRepeat(3);setCommand('Schritt %s',2);await run();await phase('DuellPlan');assert.deepEqual(get('DuellPlanBlau').map(Number),[2,2,2]);
    setRepeat(1);setCommand('Stab %s',2);await open();await run();await failure('Nur ein verfügbarer Zauber.',[2,2,2]);
    setRepeat(2);setCommand('Schild %s',2);await run();await failure('Nur ein verfügbarer Zauber.',[2,2,2]);
    setRepeat(1);setCommand('Schild %s',0);await run();await failure('Unbekannter Befehl.',[2,2,2]);
    setCommand('Schild %s',2);await run();await phase('DuellPlan');assert.deepEqual(get('DuellPlanBlau').map(Number),[7]);assert.equal(Number(get('DuellPlanZauber')),1);
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Funken'),get('Zug'),get('Runde')]),before);
    await open();loop.opcode='control_forever';t.blocks.resetCache();await run();await failure('Programm nicht beendet.',[7]);
    loop.opcode='control_repeat';t.blocks.resetCache();await click('Duell Code zurück');await phase('DuellPlan');
    assert.equal(Number(get('DuellPlanZauber')),1);
    await click('Duell planen');await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');
    assert.equal(Number(get('DuellPlaner')),2);await open();await run();await phase('DuellPlan');
    assert.deepEqual(get('DuellPlanBlau').map(Number),[7]);assert.deepEqual(get('DuellPlanRot').map(Number),[5,5]);
    assert.equal(get('DuellEntwurf').length,0);assert.equal(Number(get('DuellPlanZauber')),0);
    await click('Duell planen');await phase('DuellErgebnis');assert.equal(Number(get('Funken')[0]),2);assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,0]);
    console.log('PASS native authored duel programs: edited loops/directions, bounded failure, atomic plan replacement, private hotseat, legal paid magic');return;
  }
  if(['runenbogen','runenbogen-blocked'].includes(school)){
    const blocked=school==='runenbogen-blocked';
    assert(hotseat);vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    vars.Funken.value=[3,3];vars.Stab.value[0]=1;vars.Runenmagie.value[0]=1;vars.Ausgeruestet.value[0]=3;await refresh();
    await click(dest(5));await phase('DuellPlan');
    const t=rt.targets.find(x=>x.getName()==='11 Duell Blau'),blocks=t.blocks._blocks;
    const def=name=>Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode===name);
    const loop=blocks[def('Mein Duellprogramm').next],call=blocks[loop.inputs.SUBSTACK.block],form=blocks[def('Mein Runenbogen').next];
    const number=(node,key,value)=>{Object.values(blocks[node.inputs[key].block].fields)[0].value=String(value)};
    const formKeys=Object.keys(form.inputs);number(loop,'TIMES',1);number(call,Object.keys(call.inputs)[0],2);
    const cloneStep=(id,n,parent,next)=>{
      const c=JSON.parse(JSON.stringify(call)),key=Object.keys(c.inputs)[0],literal=JSON.parse(JSON.stringify(blocks[c.inputs[key].block]));
      c.id=id;c.parent=parent;c.next=next;c.inputs[key].block=id+'_n';c.inputs[key].shadow=id+'_n';
      literal.id=id+'_n';literal.parent=id;Object.values(literal.fields)[0].value=String(n);
      blocks[id]=c;blocks[literal.id]=literal;
    };
    const proto=blocks[def('Mein Runenbogen').inputs.custom_block.block];
    blocks['test_bow_call']={...JSON.parse(JSON.stringify(call)),id:'test_bow_call',parent:loop.id,next:'test_bow_step3',inputs:{},mutation:{...call.mutation,proccode:'Mein Runenbogen',argumentids:proto.mutation.argumentids}};
    loop.next='test_bow_call';cloneStep('test_bow_step3',3,'test_bow_call','test_bow_step2');cloneStep('test_bow_step2',2,'test_bow_step3',null);
    const setForm=(a,b)=>{number(form,formKeys[0],a);number(form,formKeys[1],b);t.blocks.resetCache()};
    const run=async()=>{await click('Duell Code übernehmen')};
    const failure=async(msg,old)=>{await wait(()=>get('Phase')==='DuellCode'&&get('DuellCodeMeldung')===msg&&get('DuellEntwurf').length===0);assert.deepEqual(get('DuellPlanBlau').map(Number),old);assert.equal(get('DuellPlanRot').length,0)};
    setForm(2,4);await click('Duell Code');await phase('DuellCode');await run();await failure('Unbekannter Befehl.',[]);
    setForm(2,1);vars.Runenmagie.value[0]=0;await run();await failure('Nur ein verfügbarer Zauber.',[]);
    vars.Runenmagie.value[0]=1;number(loop,'TIMES',2);t.blocks.resetCache();await run();await failure('Bitte 1 bis 5 Befehle.',[]);
    number(loop,'TIMES',1);setForm(2,2);await run();await phase('DuellPlan');assert.deepEqual(get('DuellPlanBlau').map(Number),[2,5,bowCode(2,2),3,2]);
    setForm(blocked?1:2,1);await click('Duell Code');await phase('DuellCode');await run();await phase('DuellPlan');assert.deepEqual(get('DuellPlanBlau').map(Number),[2,5,bowCode(blocked?1:2,1),3,2]);
    assert.deepEqual(get('Funken').map(Number),[3,3]);await click('Duell planen');await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');
    await planDuel([4,4,4,4,4]);await phase('DuellErgebnis');
    assert.equal(Number(get('DuellBlauPunkte'))-Number(get('DuellRotPunkte')),blocked?0:1);assert.equal(Number(get('DuellSieger')),blocked?2:1);
    assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,0]);assert.deepEqual(get('Funken').map(Number),[2,3]);
    console.log('PASS native authored bow: parameters change private plan, reverse/unlearned/overlong rejected, '+(blocked?'curse blocks the path and defender holds':'charge and cast win')+' with one paid spark');return;
  }
  if(school==='staff-benefit'){
    // Same native encounter and opponent route as the ordinary tie in duel-balance.
    // Purchase and actually edit/verify the learner's own Scratch loop.
    const rnd=rt._primitives.operator_random;
    rt._primitives.operator_random=(a,u)=>Number(a.FROM)===1&&Number(a.TO)===3&&Number(get('DuellAktiv'))===1?2:rnd(a,u);
    vars.GegnerStufe.value=3;vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    vars.Funken.value=[7,0];await refresh();
    await click('08 Held Blau');await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Ausruestung');
    await click('Ausrüstung Magie');await phase('AusruestungMagie');
    await click('Stab kaufen');await wait(()=>Number(get('Stab')[0])===1);
    assert.equal(Number(get('Funken')[0]),2);
    await click('Stab lernen');await phase('ZauberSchule');await click('Zauber prüfen');await wait(()=>get('ZauberMeldung').startsWith('Prüfe'));
    assert.equal(Number(get('Runenmagie')[0]),0);
    editNumber('10 Stab Blau','control_repeat','TIMES',2,3);
    await click('Zauber prüfen');await wait(()=>get('ZauberMeldung').startsWith('Gelernt'));
    assert.equal(Number(get('Runenmagie')[0]),1);
    await click('Zauber zurück');await phase('AusruestungMagie');await click('Magie zurück');await phase('Ausruestung');
    await click('Ausrüstung zurück');await phase('Heldenwerkstatt');await click('Heldenwerkstatt zurück');await phase('Karte');
    await click(dest(5));await phase('DuellPlan');
    assert.deepEqual(get('DuellPlanRot').map(Number),[4,4,3,4,4]);
    await planDuel([2,2,11,3,2]);await phase('DuellErgebnis');
    assert.equal(Number(get('DuellBlauPunkte')),2);assert.equal(Number(get('DuellRotPunkte')),0);
    assert.equal(Number(get('DuellSieger')),1);
    assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,0]);
    assert.equal(Number(get('Funken')[0]),1);assert.equal(Number(get('Besitz')[4]),2,'The duel does not capture the site');
    await click('Duell weiter');await solveScene();await solveSpirit();
    assert.equal(Number(get('Besitz')[4]),1);
    console.log('PASS native staff benefit: actual purchase and loop edit enable paid remote rune, ordinary tie becomes victory, capture still needs learning');return;
  }
  if(school==='magic'){
    const active=()=>Number(get('Spieler'));
    const equipment=async()=>{await click('08 Held '+(active()===1?'Blau':'Rot'));await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Ausruestung');await click('Ausrüstung Magie');await phase('AusruestungMagie')};
    const back=async()=>{await click('Magie zurück');await phase('Ausruestung');await click('Ausrüstung zurück');await phase('Heldenwerkstatt');await click('Heldenwerkstatt zurück');await phase('Karte')};
    const train=async(kind,color)=>{
      await click(kind+' lernen');await phase('ZauberSchule');await click('Zauber prüfen');await wait(()=>get('ZauberMeldung').startsWith('Prüfe'));
      assert.equal(Number(get(kind==='Schild'?'Schutzmagie':'Runenmagie')[active()-1]),0);
      if(kind==='Schild')editNumber('09 Schild '+color,'operator_gt','OPERAND2',2,1);
      else editNumber('10 Stab '+color,'control_repeat','TIMES',2,3);
      await click('Zauber prüfen');await wait(()=>get('ZauberMeldung').startsWith('Gelernt'));
      assert.equal(Number(get(kind==='Schild'?'Schutzmagie':'Runenmagie')[active()-1]),1);
      await click('Zauber zurück');await phase('AusruestungMagie');
    };
    const append=async(d,n)=>{await click('Duell Richtung '+d);const plan=Number(get('DuellPlaner'))===1?'DuellPlanBlau':'DuellPlanRot';await wait(()=>get(plan).length===n)};
    const handoff=async()=>{await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan')};
    const next=async()=>{await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    vars.Funken.value[0]=16;vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    await refresh();await equipment();
    await click('Schild kaufen');await wait(()=>Number(get('Schild')[0])===1);
    assert.equal(Number(get('Funken')[0]),11);assert.equal(Number(get('Ausgeruestet')[0]),2);
    await train('Schild','Blau');await click('Stab kaufen');await wait(()=>Number(get('Stab')[0])===1);await train('Stab','Blau');
    assert.equal(Number(get('Funken')[0]),6);assert.deepEqual(get('Ausgeruestet').map(Number),[3,0]);
    await click('Schild wechseln');await wait(()=>Number(get('Ausgeruestet')[0])===2);await back();
    await click(dest(5));await phase('DuellPlan');assert(rt.targets.find(t=>t.getName()==='Duell Schild').visible);assert(!rt.targets.find(t=>t.getName()==='Duell Stab').visible);
    await append(1,1);await click('Duell Schild');await wait(()=>Number(get('DuellZauberWahl'))===2);await append(2,2);
    assert.deepEqual(get('DuellPlanBlau').map(Number),[1,7]);assert(!rt.targets.find(t=>t.getName()==='Duell Schild').visible);
    await click('Duell löschen');await wait(()=>get('DuellPlanBlau').length===1);await click('Duell Schild');await wait(()=>Number(get('DuellZauberWahl'))===2);await append(2,2);
    for(const [i,d] of [2,3,3].entries())await append(d,i+3);
    assert.equal(Number(get('Funken')[0]),6,'No charge during planning');
    await click('Duell planen');await handoff();await planDuel([5]);await phase('DuellErgebnis');
    assert.deepEqual(get('DuellRunen').map(Number),[1,1,1]);assert.equal(Number(get('Funken')[0]),5);assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,0]);
    await click('Duell weiter');await solveScene();await solveSpirit();await next();
    // Red learns a staff too. Reposition only the starting scenario for the next duel.
    vars.Funken.value[1]=12;vars.Ort.value=[5,3];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[4]=1;vars.Besitz.value[2]=2;await refresh();await equipment();
    await click('Stab kaufen');await wait(()=>Number(get('Stab')[1])===1);await train('Stab','Rot');await back();
    await click(dest(5));await phase('DuellPlan');assert.equal(Number(get('DuellPlaner')),2);
    await append(4,1);await click('Duell Stab');await wait(()=>Number(get('DuellZauberWahl'))===3);await append(4,2);assert.deepEqual(get('DuellPlanRot').map(Number),[4,13]);
    await click('Duell planen');await handoff();await planDuel([5]);await phase('DuellErgebnis');
    assert.deepEqual(get('DuellOrt').map(Number),[6,9]);assert.deepEqual(get('DuellRunen').map(Number),[0,2,0]);assert.equal(Number(get('Funken')[1]),6);assert.equal(Number(get('DuellSieger')),2);
    await click('Duell weiter');await solveScene();await solveSpirit();await next();
    // Both can cast toward the same rune simultaneously: no color priority.
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;await refresh();await equipment();await click('Stab wechseln');await wait(()=>Number(get('Ausgeruestet')[0])===3);await back();
    await click(dest(5));await phase('DuellPlan');await append(2,1);await click('Duell Stab');await wait(()=>Number(get('DuellZauberWahl'))===3);await append(2,2);await click('Duell planen');await handoff();
    await append(4,1);await click('Duell Stab');await wait(()=>Number(get('DuellZauberWahl'))===3);await append(4,2);await click('Duell planen');await phase('DuellErgebnis');
    assert.deepEqual(get('DuellRunen').map(Number),[0,0,0]);assert.deepEqual(get('DuellOrt').map(Number),[7,9]);assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,1]);
    console.log('PASS magic: real edits for four-case shield and two-seed staff tests, single equipment slot, paid shield crossing, remote rune, simultaneous claims cancel');return;
  }
  if(['bot-magic-shield','bot-magic-staff','bot-magic-bad'].includes(school)){
    const staff=school==='bot-magic-staff',bad=school==='bot-magic-bad';
    const skill=staff?'Runenmagie':'Schutzmagie',gear=staff?'Stab':'Schild';
    const rnd=rt._primitives.operator_random;
    rt._primitives.operator_random=(a,u)=>{
      if(Number(a.FROM)===1&&Number(a.TO)===2)return staff?2:1;
      if(Number(a.FROM)===1&&Number(a.TO)===4&&Number(get('DuellAktiv'))===1)return 4;
      return rnd(a,u);
    };
    if(bad){
      const blocks=stage.blocks._blocks;
      const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Antibalds eigenes Zauberprogramm');
      const body=blocks[def.next],shieldIf=blocks[blocks[body.inputs.SUBSTACK.block].next];
      const cmp=blocks[shieldIf.inputs.CONDITION.block];
      assert.equal(cmp.opcode,'operator_gt');
      Object.values(blocks[cmp.inputs.OPERAND2.block].fields)[0].value='2';stage.blocks.resetCache();
    }
    vars.GegnerStufe.value=3;vars.Funken.value[1]=5;
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    await refresh();await click('Passen');await phase('DuellPlan');
    assert.equal(Number(get('Spieler')),2);assert.equal(Number(get('DuellAngreifer')),2);
    assert.deepEqual(get('DuellPlanBlau'),[]);
    assert.equal(Number(get(gear)[1]),1);
    assert.equal(Number(get(skill)[1]),bad?0:1);
    assert.equal(Number(get('Funken')[1]),3,'Same purchase price and income');
    assert.equal(Number(get(skill)[0]),0,'No human skill changed');
    assert.equal(Number(get('Ausgeruestet')[1]),staff?3:2);
    const plan=get('DuellPlanRot').map(Number);
    assert.equal(plan.filter(d=>d>5).length,bad?0:1);
    if(!bad)assert.deepEqual(plan,staff?[4,4,10,3,1]:[3,9,4,1,1]);
    await planDuel([5]);await phase('DuellErgebnis');
    assert.deepEqual(get('DuellPlanRot').map(Number),plan,'Plan locked before human input');
    assert.equal(Number(get('DuellMagieGenutzt')[1]),bad?0:1);
    assert.equal(Number(get('Funken')[1]),bad?3:2,'Exactly one paid cast, only if actually learned');
    if(!bad)assert(get('DuellRunen').map(Number).includes(2),'Magic route collects runes');
    console.log('PASS '+school+': native independent skill test, paid purchase and cast, private plan, failed skill cannot cast');return;
  }
  if(school==='duel'){
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;vars.Besitz.value[16]=2;
    vars.GeistArtAmOrt.value[4]=1;vars.GeistAAmOrt.value[4]=2;vars.GeistBAmOrt.value[4]=3;
    await refresh();await click(dest(5));await phase('DuellPlan');
    assert.equal(Number(get('DuellAngreifer')),1);assert.deepEqual(get('Ort').map(Number),[3,5]);assert.deepEqual(get('DuellOrt').map(Number),[6,10]);
    await click('Duell Richtung 1');await wait(()=>get('DuellPlanBlau').length===1);await click('Duell löschen');await wait(()=>get('DuellPlanBlau').length===0);
    await planDuel([3,2,2,1,1]);await phase('DuellUebergabe');
    assert(rt.targets.filter(t=>/^Duellbefehl /.test(t.getName())).every(t=>!t.visible));
    await click('Duell Übergabe');await phase('DuellPlan');assert.equal(Number(get('DuellPlaner')),2);
    assert.deepEqual(get('DuellPlanRot'),[]);
    await planDuel([5]);await phase('DuellErgebnis');
    assert.equal(Number(get('DuellSieger')),1);assert.deepEqual(get('DuellRunen').map(Number),[1,1,1]);assert.equal(Number(get('DuellBlauPunkte')),3);
    assert.deepEqual(get('Ort').map(Number),[3,5]);assert.equal(Number(get('Besitz')[4]),2);
    await click('Duell weiter');await solveScene();await phase('GeistDuell');
    assert.equal(Number(get('Ort')[1]),17);assert.equal(Number(get('Besitz')[4]),2);
    await solveSpirit();assert.equal(Number(get('Besitz')[4]),1);assert.deepEqual(get('Ort').map(Number),[5,17]);
    await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
    await click(dest(5));await phase('DuellPlan');assert.equal(Number(get('DuellAngreifer')),2);
    await planDuel([4,4]);await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');
    await planDuel([2,2]);await phase('DuellErgebnis');
    // Simultaneous center collision leaves both at their preceding fields.
    assert.deepEqual(get('DuellOrt').map(Number),[7,9]);assert.deepEqual(get('DuellRunen').map(Number),[0,0,0]);assert.equal(Number(get('DuellSieger')),1);
    await click('Duell weiter');await phase('Uebergabe');assert.deepEqual(get('Ort').map(Number),[5,17]);assert.equal(Number(get('Besitz')[4]),1);
    await click('Übergabe');await phase('Karte');
    console.log('PASS Hotseat duel: private planning, native simultaneous collision, three runes, defender tie, retreat and separate guard');return;
  }
  if(school==='duel-solo'){
    const originalRandom=rt._primitives.operator_random;
    rt._primitives.operator_random=(a,u)=>Number(a.FROM)===1?1:originalRandom(a,u);
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    await refresh();await click('Passen');await phase('DuellPlan');
    assert.equal(Number(get('Spieler')),2);assert.equal(Number(get('DuellPlaner')),1);assert.equal(Number(get('DuellAngreifer')),2);
    const botPlan=get('DuellPlanRot').slice();assert.equal(botPlan.length,5);assert.deepEqual(get('DuellPlanBlau'),[]);
    await planDuel([3,2,2,1,1]);await phase('DuellErgebnis');assert.deepEqual(get('DuellPlanRot'),botPlan);
    assert.equal(Number(get('DuellSieger')),1);assert.deepEqual(get('DuellRunen').map(Number),[2,0,1]);
    await click('Duell weiter');await actorRound(2);assert.deepEqual(get('Ort').map(Number),[3,5]);
    await click(dest(5));await phase('DuellPlan');assert.equal(Number(get('DuellAngreifer')),1);
    await planDuel(['adaptive','defend','counter'].includes(probe?.policy)?publicDuelPlan(get):[2,2,3,1,1]);await phase('DuellErgebnis');assert.equal(Number(get('DuellSieger')),1);
    await click('Duell weiter');await solveScene();await solveSpirit();
    assert.equal(Number(get('Besitz')[4]),1);assert.equal(Number(get('Ort')[1]),2);
    console.log('PASS Solo duel: Antibald attacks human, independent locked bot plan, defender tie, human counterattack and capture');return;
  }
  if(school==='economy-solo'){
    vars.GegnerStufe.value=2;vars.Funken.value[1]=4;
    vars.Besitz.value[8]=2;vars.Besitz.value[9]=2;
    await refresh();await click('Passen');await actorRound(2);
    assert.equal(Number(get('Stiefel')[1]),1);assert.equal(Number(get('Wegekunde')[1]),1);
    assert.equal(Number(get('Ausgeruestet')[1]),1);
    assert([2,3].includes(Number(get('Funken')[1])));
    assert.equal(Number(get('Stiefel')[0]),0);
    console.log('PASS Antibald: same paid equipment and native route skill');return;
  }
  if(hotseat&&school==='goose-timeout'){
    const before=JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Funken')]);
    await click('08 Held Blau');await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Ausruestung');
    await click('Wegekunde üben');await phase('Gans');
    const t=rt.targets.find(x=>x.getName()==='12 Gans Blau'),bs=t.blocks._blocks;
    const def=Object.values(bs).find(x=>x.opcode==='procedures_definition'&&bs[x.inputs.custom_block.block].mutation.proccode==='Meine Gansenroute');
    const first=bs[def.next],value=bs[Object.values(first.inputs)[0].block].fields.TEXT;
    value.value='Norden';t.blocks.resetCache();
    let tail=first;while(tail.next)tail=bs[tail.next];
    const id='test-goose-forever';
    t.blocks.createBlock({id,opcode:'control_forever',inputs:{},fields:{},next:null,parent:tail.id,topLevel:false,shadow:false});tail.next=id;t.blocks.resetCache();
    await click('Gans Programm');await wait(()=>Number(get('GansX'))===4&&Number(get('GansY'))===1);
    await wait(()=>get('GansMeldung')==='Programm gestoppt. Prüfe Schleifen.',12000);
    assert.equal(Number(get('GansFehler')),1);
    assert.equal(Number(get('Wegekunde')[0]),0);
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Funken')]),before);
    await wait(()=>!rt.threads.some(x=>x.target===t&&x.status!==4));
    await click('Gans prüfen');await wait(()=>get('GansMeldung').includes('noch nicht'));
    tail.next=null;delete bs[id];t.blocks.resetCache();
    await click('Gans Programm');await wait(()=>Number(get('GansX'))===4&&Number(get('GansY'))===1&&Number(get('LernCodeFertig'))===1);
    await click('Gans prüfen');await phase('Ausruestung');assert.equal(Number(get('Wegekunde')[0]),1);
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Funken')]),before);
    console.log('PASS native goose forever after reaching goal cannot learn skill; corrected code recovers without restart');return;
  }
  if(hotseat&&school==='transport'){
    const balance=()=>get('Funken').map(Number),parents=()=>get('Eltern').map(Number);
    const handoff=async()=>{await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    const train=async color=>{
      await click('08 Held '+color);await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Ausruestung');
      await click('Wegekunde üben');await phase('Gans');
      const target=rt.targets.find(t=>t.getName()==='12 Gans '+(Number(get('Spieler'))===1?'Blau':'Rot')),blocks=target.blocks._blocks;
      const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Meine Gansenroute');
      let id=def.next;for(const name of ['nach Norden','nach Osten','nach Osten','nach Osten','nach Osten','nach Süden']){assert(id);blocks[Object.values(blocks[id].inputs)[0].block].fields.TEXT.value=name.replace('nach ','');id=blocks[id].next}
      target.blocks.resetCache();await click('Gans Programm');await wait(()=>Number(get('GansX'))===4&&Number(get('GansY'))===1);
      await click('Gans prüfen');await phase('Ausruestung');await click('Ausrüstung zurück');await phase('Heldenwerkstatt');await click('Heldenwerkstatt zurück');await phase('Karte');
    };
    vars.Ort.value=[5,8];vars.Besitz.value=[1,2,...Array(28).fill(0)];
    for(const i of [3,5,19])vars.Besitz.value[i-1]=1;
    for(const i of [8,10,22])vars.Besitz.value[i-1]=2;
    vars.Funken.value=[5,5];vars.Ausgeruestet.value=[3,2];vars.Stab.value[0]=1;vars.Schild.value[1]=1;await refresh();
    assert.equal(parents()[0],0,'untrained station cannot travel');
    await train('Blau');assert.deepEqual(get('Wegekunde').map(Number),[1,0]);assert.equal(parents()[0],3);assert.equal(siteCostume(1),'1_2');
    vars.Besitz.value[18]=0;vars.Ort.value[1]=3;await refresh();assert.equal(parents()[0],0,'occupied intermediate blocks service');
    vars.Ort.value[1]=8;vars.Besitz.value[2]=0;await refresh();assert.equal(parents()[0],0,'neutral intermediate cannot be skipped');
    vars.Besitz.value[2]=1;vars.Besitz.value[4]=0;await refresh();assert.equal(parents()[0],0,'station must be owned');
    vars.Besitz.value[4]=1;vars.Funken.value[0]=0;await refresh();assert.equal(parents()[0],0,'station must be affordable');
    vars.Funken.value[0]=5;await refresh();assert.equal(parents()[0],3);
    await click(dest(1));await handoff();assert.equal(Number(get('Ort')[0]),1);assert.equal(balance()[0],4);assert.deepEqual(get('Ausgeruestet').map(Number),[3,2]);
    assert.equal(parents()[1],0,'red training independent');
    await train('Rot');assert.deepEqual(get('Wegekunde').map(Number),[1,1]);assert.equal(parents()[1],10);assert.equal(siteCostume(2),'2_2');
    const before=balance()[1];await click(dest(2));await handoff();assert.equal(Number(get('Ort')[1]),2);assert.equal(balance()[1],before-1);
    assert.deepEqual(get('Ausgeruestet').map(Number),[3,2]);assert.equal(parents()[4],0,'nonstation needs equipped boots');
    console.log('PASS local transport: actual independent native training, both colors, one paid own two-edge route without gear swap, neutral/occupied/unowned/unaffordable blocked');return;
  }
  if(hotseat&&school==='economy'){
    const balance=()=>get('Funken').map(Number);
    const equip=async()=>{await click('08 Held '+(Number(get('Spieler'))===1?'Blau':'Rot'));await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Ausruestung')};
    const back=async()=>{await click('Ausrüstung zurück');await phase('Heldenwerkstatt');await click('Heldenwerkstatt zurück');await phase('Karte')};
    const handoff=async()=>{await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    assert.deepEqual(balance(),[2,0]);await equip();
    await click('Stiefel kaufen');await wait(()=>get('WirtschaftMeldung').includes('brauchst'));assert.deepEqual(balance(),[2,0]);
    await click('Wegekunde üben');await phase('Gans');
    await click('Gans prüfen');await wait(()=>get('GansMeldung').includes('noch nicht'));assert.equal(Number(get('Wegekunde')[0]),0);
    const target=rt.targets.find(t=>t.getName()==='12 Gans '+(Number(get('Spieler'))===1?'Blau':'Rot'));
    const blocks=target.blocks._blocks;
    const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Meine Gansenroute');
    let id=def.next;for(const name of ['nach Norden','nach Osten','nach Osten','nach Osten','nach Osten','nach Süden']){assert(id);blocks[Object.values(blocks[id].inputs)[0].block].fields.TEXT.value=name.replace('nach ','');id=blocks[id].next}
    if(typeof target.blocks.resetCache==='function')target.blocks.resetCache();
    await click('Gans Programm');await wait(()=>Number(get('GansX'))===4&&Number(get('GansY'))===1);await click('Gans prüfen');await phase('Ausruestung');
    assert.deepEqual(get('Wegekunde').map(Number),[1,0]);assert.deepEqual(balance(),[2,0]);await back();await refresh();assert.deepEqual(balance(),[2,0]);
    await begin(3);await solveScene();await solveSpirit();assert.equal(Number(get('Besitz')[2]),1);assert.deepEqual(balance(),[2,0]);await click('Nächster Zug');await handoff();
    assert.deepEqual(balance(),[2,2]);await click('Passen');await handoff();assert.deepEqual(balance(),[5,2]);
    await equip();await click('Stiefel kaufen');await wait(()=>Number(get('Stiefel')[0])===1);assert.deepEqual(balance(),[1,2]);assert.equal(Number(get('Ausgeruestet')[0]),1);
    await click('Stiefel wechseln');await wait(()=>Number(get('Ausgeruestet')[0])===0);
    await click('Stiefel wechseln');await wait(()=>Number(get('Ausgeruestet')[0])===1);
    await back();await begin(5);await solveScene();await solveSpirit();await click('Nächster Zug');await handoff();
    assert.deepEqual(balance(),[1,4]);await click('Passen');await handoff();assert.deepEqual(balance(),[4,4]);
    assert.equal(Number(get('Eltern')[0]),3);assert.equal(siteCostume(1),'1_2');
    assert.equal(Number(get('Eltern')[10]),0,'No skipping neutral Windmühle');
    await click(dest(1));await handoff();assert.equal(Number(get('Ort')[0]),1);assert.deepEqual(balance(),[3,6]);
    vm.greenFlag();await phase('Modus');assert.deepEqual(balance(),[0,0]);assert.deepEqual(get('Wegekunde').map(Number),[0,0]);assert.deepEqual(get('Stiefel').map(Number),[0,0]);
    console.log('PASS economy: once per turn, independent wallets, native route skill, purchase, equipment, paid owned two-edge move, no neutral skip and reset');return;
  }
  if(school==='heldenwerkstatt'){
    const blue=rt.targets.find(t=>t.getName()==='08 Held Blau'),red=rt.targets.find(t=>t.getName()==='08 Held Rot'),bot=rt.targets.find(t=>t.getName()==='Antibald');
    assert(blue&&red&&bot);
    assert.deepEqual(rt.targets.filter(t=>t.isOriginal).slice(15,17).map(t=>t.getName()),['08 Held Blau','08 Held Rot']);
    const costume=t=>t.getCostumes()[t.currentCostume].name;
    await wait(()=>blue.visible&&(hotseat?red.visible&&!bot.visible:bot.visible&&!red.visible));
    const gameState=()=>JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde'),get('Spieler'),get('Honige'),get('GeistArtAmOrt')]);
    const before=gameState();
    // Headless scratch-vm deliberately skips setSize without a renderer.
    // Observe the actual native size blocks; the official editor checks the visible scale.
    let requestedSize=0;
    const originalSize=rt._primitives.looks_setsizeto;
    rt._primitives.looks_setsizeto=(args,u)=>{if(u.target===blue)requestedSize=Number(args.SIZE);return originalSize(args,u)};
    await click('Geistschmiede');await phase('Schmiede');await click('Heldenwerkstatt öffnen');await phase('Heldenwerkstatt');
    await wait(()=>blue.visible&&blue.x===-106&&requestedSize===180&&!red.visible&&!bot.visible);
    assert.equal(stage.getCostumes()[stage.currentCostume].name,'Heldenwerkstatt Blau');
    const editGreeting=(t,value)=>{
      const blocks=t.blocks._blocks;
      const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Mein Held');
      assert(def);assert.equal(def.x,24);assert.equal(def.y,24);
      const say=blocks[def.next];assert.equal(say.opcode,'looks_say');
      blocks[say.inputs.MESSAGE.block].fields.TEXT.value=value;t.blocks.resetCache();
    };
    editGreeting(blue,'Ich bin Fips, der Muffinritter!');
    // Custom costume names and extra costumes are deliberately not fixed by render.
    blue.getCostumes()[0].name='Meine Reise';
    blue.getCostumes()[1].name='Mein Jubel';
    blue.getCostumes().push({...blue.getCostumes()[1],name:'Mein Drachenmantel'});
    let heard='';
    const originalSay=rt._primitives.looks_say;
    rt._primitives.looks_say=(args,u)=>{if(u.target===blue&&args.MESSAGE)heard=args.MESSAGE;return originalSay(args,u)};
    await click('Heldenwerkstatt testen');await wait(()=>costume(blue)==='Mein Jubel'&&heard==='Ich bin Fips, der Muffinritter!');
    await click('08 Held Blau');await wait(()=>costume(blue)==='Mein Drachenmantel');
    assert.equal(gameState(),before);
    await click('Heldenwerkstatt zurück');await phase('Karte');await wait(()=>blue.visible&&requestedSize===31&&blue.x!==-106);
    assert.equal(gameState(),before);assert.equal(costume(blue),'Mein Drachenmantel');
    assert.equal(costume(red),'Reise');assert.equal(costume(bot),'Antibald');
    await click('08 Held Blau');await phase('Heldenwerkstatt');await click('Heldenwerkstatt zurück');await phase('Karte');
    assert.equal(costume(blue),'Mein Drachenmantel');assert.equal(gameState(),before);
    // A child's accidental forever loop must not block the central stage.
    await click('08 Held Blau');await phase('Heldenwerkstatt');
    const blocks=blue.blocks._blocks;
    const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Mein Held');
    const say=blocks[def.next],next=blocks[say.next],originalNext=say.next;
    const loopId='test-native-forever';
    blue.blocks.createBlock({id:loopId,opcode:'control_forever',inputs:{SUBSTACK:{name:'SUBSTACK',block:originalNext,shadow:null}},fields:{},next:null,parent:say.id,topLevel:false,shadow:false});
    say.next=loopId;next.parent=loopId;blue.blocks.resetCache();
    await click('Heldenwerkstatt testen');
    await wait(()=>rt.threads.some(t=>t.target===blue&&t.status!==4));
    await click('Heldenwerkstatt zurück');await phase('Karte');
    await wait(()=>!rt.threads.some(t=>t.target===blue&&t.status!==4));
    assert.equal(gameState(),before);
    say.next=originalNext;next.parent=say.id;delete blocks[loopId];blue.blocks.resetCache();
    // Restore the authored costume using the native costume selection API
    // (fixture only); the loop itself was executed and cancelled natively.
    blue.setCostume(2);
    if(hotseat){
      await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
      await click('08 Held Rot');await phase('Heldenwerkstatt');await wait(()=>red.visible&&!blue.visible);
      assert.equal(stage.getCostumes()[stage.currentCostume].name,'Heldenwerkstatt Rot');
      editGreeting(red,'Rot grüßt!');
      await click('Heldenwerkstatt testen');await wait(()=>costume(red)==='Jubel');
      await click('Heldenwerkstatt zurück');await phase('Karte');assert.equal(costume(red),'Jubel');
      await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
      assert.equal(costume(blue),'Mein Drachenmantel');assert.equal(costume(red),'Jubel');
      // Exercise travel and actual capture with the customised hero.
      await begin(3);await solveScene();await phase('Feedback');assert.equal(Number(get('Besitz')[2]),1);
      assert.equal(costume(blue),'Mein Drachenmantel');
      await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
      assert.equal(costume(red),'Jubel');
    }
    const saved=await vm.saveProjectSb3();
    const reloaded=new VM();reloaded.attachStorage(new Storage());
    try{
      await reloaded.loadProject(Buffer.isBuffer(saved)?saved:Buffer.from(await saved.arrayBuffer()));
      const t=reloaded.runtime.targets.find(t=>t.getName()==='08 Held Blau');
      assert(t.getCostumes().some(c=>c.name==='Mein Drachenmantel'));
      assert(Object.values(t.blocks._blocks).some(x=>x.opcode==='text'&&x.fields.TEXT.value==='Ich bin Fips, der Muffinritter!'));
    }finally{reloaded.quit()}
    rt._primitives.looks_say=originalSay;
    rt._primitives.looks_setsizeto=originalSize;
    vm.greenFlag();await phase('Modus');await click(hotseat?'Zwei Spieler':'Einzelspieler');
    if(!hotseat){await phase('Gegnerwahl');await click('Gegner leicht')}
    await phase('Karte');await wait(()=>blue.visible);
    assert.equal(costume(blue),'Mein Drachenmantel');
    console.log('PASS Heldenwerkstatt '+(hotseat?'Hotseat':'Solo')+': native code edit, custom costume, independent characters, map return, save/reload and reset');return;
  }
  if(!hotseat&&school==='repair-v2'){
    const n=27, origin=26;
    vars.Ort.value[0]=origin;vars.Besitz.value[origin-1]=1;vars.Besitz.value[n-1]=2;
    const ids=get('ReparaturPool').slice((n-3)*3,(n-2)*3).map(Number);
    vars.ReparaturAufgabe.value[n-1]=ids[1];vars.ReparaturNaechste.value[n-1]=2;
    const old=Number(get('Versuche')[n-1]);
    await refresh();await begin(n);await phase('Logical');assert.equal(Number(get('Aufgabe')),ids[1]);
    const initial=get('LogikReihe').map(Number);
    await click('Logik prüfen');await wait(()=>Number(get('LogikFehler'))>0);
    assert.equal(Number(get('Besitz')[n-1]),2);assert.equal(Number(get('ReparaturAufgabe')[n-1]),ids[1]);
    await click('Logik Tipp');await wait(()=>Number(get('Aktion'))===206&&Number(get('Klick'))===0);
    assert.deepEqual(get('LogikReihe').map(Number),initial);
    await solveScene();await phase('Feedback');assert.equal(get('WeltWandel'),'Begeistert');
    assert.equal(Number(get('Besitz')[n-1]),1);assert.equal(Number(get('Versuche')[n-1]),old);
    assert.equal(Number(get('ReparaturNaechste')[n-1]),2);
    // Next occupied variant fixture exercises the distinct free-tip UI.
    const round=Number(get('Runde'))+1;await click('Nächster Zug');await actorRound(round);
    vars.Ort.value[0]=origin;vars.Besitz.value[origin-1]=1;vars.Besitz.value[n-1]=2;
    vars.ReparaturAufgabe.value[n-1]=ids[2];vars.ReparaturNaechste.value[n-1]=0;
    await refresh();await begin(n);await phase('Aufgabe');assert.equal(Number(get('Aufgabe')),ids[2]);
    const honey=Number(get('Honig'));
    await click('Reparatur Tipp');await wait(()=>get('Hinweis')!=='');
    assert.equal(Number(get('Honig')),honey);
    await solveScene();await phase('Feedback');assert.equal(Number(get('Besitz')[n-1]),1);
    const nextRound=Number(get('Runde'))+1;await click('Nächster Zug');await actorRound(nextRound);
    vars.Ort.value[0]=1;vars.Besitz.value[0]=1;vars.Besitz.value[2]=2;
    vars.ReparaturAufgabe.value[2]=Number(get('ReparaturPool')[2]);
    await refresh();await begin(3);await phase('Muffins');
    assert.deepEqual(get('Koerbe').map(Number),[11,0,0]);
    await click('Muffin prüfen');await wait(()=>get('Hinweis')==='Je 3 in jede Box. Prüfe auch den Rest.');
    await click('Muffin Blume');await phase('Blume');await click('Zurück');await phase('Muffins');
    assert.deepEqual(get('Koerbe').map(Number),[11,0,0]);
    await solveScene();await phase('Feedback');assert.deepEqual(get('Koerbe').map(Number),[3,3,3]);
    assert.equal(Number(get('MuffinVorrat')),2);assert.equal(Number(get('Besitz')[2]),1);
    vm.greenFlag();await phase('Modus');await wait(()=>get('ReparaturNaechste').length===30&&get('ReparaturNaechste').every(x=>Number(x)===0));
    console.log('PASS new card and quiz restoration, free hint, independent rotation and reset');return;
  }
  if(!hotseat&&school==='repair-catalog'){
    const repairs=get('ReparaturAufgabe').map(Number);
    assert.deepEqual(repairs.slice(0,2),[0,0]);assert.equal(repairs.length,30);
    assert.equal(new Set(repairs.slice(2)).size,28);
    const repairPool=get('ReparaturPool').map(Number);
    assert.equal(repairPool.length,84);assert.equal(new Set(repairPool).size,84);
    for(let n=3;n<=30;n++){
      const ids=repairPool.slice((n-3)*3,(n-2)*3);
      assert.equal(ids[0],repairs[n-1]);
      assert.equal(get('LernArt')[ids[1]-1],'logical');
      assert.equal(get('LernArt')[ids[2]-1],n===3?'muffins':'quiz');
      assert(!pools.includes(ids[1])&&!pools.includes(ids[2]));
    }
    assert.equal(get('LernArt')[repairs[2]-1],'muffins');
    assert.equal(get('LernArt')[repairs[7]-1],'gansenroute');
    assert.equal(get('LernArt')[repairs[4]-1],'logical');
    for(let n=3;n<=30;n++){
      if([3,5,8].includes(n))continue; // dedicated native activity scenarios
      const origin=Array.from({length:30},(_,i)=>i+1).find(i=>adjacent(i,n));assert(origin);
      // Isolated fixture for each actual, legal repair encounter.
      // Keep unique turn IDs; extend only the test's round limit.
      vars.Rundenlimit.value=60;vars.Runde.value=1;vars.Ort.value=[origin,2];
      vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[origin-1]=1;vars.Besitz.value[n-1]=2;
      if(origin===2)vars.Besitz.value[1]=2; // origin can be a castle without changing it
      vars.ReparaturAufgabe.value[n-1]=repairs[n-1];
      await refresh();assert(siteCostume(n).endsWith('E'));
      const before=Number(get('Versuche')[n-1]);
      await begin(n);await phase('Aufgabe');
      assert.equal(Number(get('Aufgabe')),repairs[n-1]);
      await solveScene();await phase('Feedback');
      assert.equal(get('WeltWandel'),'Begeistert');assert.equal(Number(get('Besitz')[n-1]),1);
      assert.equal(Number(get('Versuche')[n-1]),before);
      // A real opponent turn follows; next fixture resets ownership only.
      const round=Number(get('Runde'))+1;await click('Nächster Zug');await actorRound(round);
    }
    console.log('PASS 25 authored restoration encounters, legal capture and independent visit rotation');return;
  }
  if(!hotseat&&['entgeisterung','mustergeist'].includes(school)){
    const pattern=school==='mustergeist',kind=pattern?5:4,costume='G'+kind;
    // A real opponent attack against a player-authored guardian. Only the
    // scenario's starting positions/ownership and chance outcomes are fixtures.
    for(const n of [9,10])vars.Besitz.value[n-1]=2;
    vars.Besitz.value[6]=1;vars.Besitz.value[21]=1;vars.Ort.value[0]=7;await refresh();
    await click('Geistschmiede');await phase('Schmiede');
    await click(pattern?'Geist Muster':'Geist Logik');await phase(pattern?'SchmiedeMuster':'SchmiedeLogik');
    if(pattern){
      const target=rt.targets.find(x=>x.getName()==='07 Muster Blau'),blocks=target.blocks._blocks;
      const literal=(name)=>{const set=Object.values(blocks).find(x=>x.opcode==='data_setvariableto'&&x.fields.VARIABLE.value===name);return blocks[set.inputs.VALUE.block].fields.NUM};
      literal('GeistA').value='4';literal('GeistB').value='2';target.blocks.resetCache();
      const loop=Object.values(blocks).find(x=>x.opcode==='control_repeat');
      const count=blocks[loop.inputs.TIMES.block].fields.NUM;
      count.value='2';target.blocks.resetCache();
      await click('Geist Muster erzeugen');await wait(()=>get('GeistMeldung')==='Aufgabe ungültig. Prüfe Zahlen und Regel.');
      assert.equal(get('Phase'),'SchmiedeMuster');
      count.value='3';target.blocks.resetCache();
    }
    await click(pattern?'Geist Muster erzeugen':'Geist Logik erzeugen');await phase('GeistProbe');
    if(pattern){assert.equal(get('GeistFrage'),'Tanz: 4, 6, 8, ?');assert.equal(Number(get('GeistSoll')),10)}
    const slot=Number(get('GeistRichtig'));await click('Geist Antwort '+(slot%3+1));await wait(()=>Number(get('GeistTestFalsch'))===1);
    await click('Geist Antwort '+slot);await wait(()=>Number(get('GeistTestRichtig'))===1);
    const a=Number(get('GeistA')),b=Number(get('GeistB'));
    if(pattern){
      const target=rt.targets.find(x=>x.getName()==='07 Muster Blau'),blocks=target.blocks._blocks;
      const output=Object.values(blocks).find(x=>x.opcode==='data_setvariableto'&&x.fields.VARIABLE.value==='GeistProgramOK'&&blocks[x.inputs.VALUE.block]?.fields?.NUM?.value==='0');
      assert(output);const n=blocks[output.inputs.VALUE.block].fields.NUM;n.value='1';target.blocks.resetCache();
      await click('Geist stationieren');await wait(()=>Number(get('GeistTestFalsch'))===0);assert.equal(get('Phase'),'GeistProbe');
      n.value='0';target.blocks.resetCache();await click('Geist Antwort '+(slot%3+1));await wait(()=>Number(get('GeistTestFalsch'))===1);
    }
    await click('Geist stationieren');await phase('GeistPlatz');await click(dest(22));await phase('Karte');
    assert.equal(guardCostume(22),costume);assert(!siteCostume(22).endsWith('E'));
    const rnd=rt._primitives.operator_random;
    let failGuard=true,failAll=false,calculations=0;
    const primitive=pattern?'operator_multiply':'operator_mod',mod=rt._primitives[primitive];
    rt._primitives[primitive]=(args,u)=>{if(get('Phase')==='GeistDuell'&&Number(get('Spieler'))===2)calculations++;return mod(args,u)};
    rt._primitives.operator_random=(args,u)=>{
      if(Number(get('DuellAktiv'))===1&&Number(args.FROM)===1&&[2,4].includes(Number(args.TO)))return 1;
      if(Number(get('Spieler'))===2){
        if(Number(args.FROM)===1&&Number(args.TO)===100)return failAll||(failGuard&&get('Phase')==='GeistDuell')?100:1;
        if(Number(args.FROM)===1&&Number(args.TO)===3&&get('Phase')==='GeistDuell'&&failGuard)return Number(get('GeistRichtig'))%3+1;
      }
      return rnd(args,u);
    };
    await click('Passen');await actorRound(2);
    assert.equal(Number(get('Besitz')[21]),1);assert.equal(Number(get('GeistArtAmOrt')[21]),kind);assert.equal(guardCostume(22),costume);
    failGuard=false;await click('Passen');await actorRound(3);
    assert(calculations>0,'Antibald computes the public rule');
    assert.equal(Number(get('Besitz')[21]),2);assert.equal(Number(get('GeistArtAmOrt')[21]),kind);
    assert.equal(Number(get('GeistAAmOrt')[21]),a);assert.equal(Number(get('GeistBAmOrt')[21]),b);
    assert.equal(guardCostume(22),'Ungeist');assert(siteCostume(22).endsWith('E'));
    const firstRepair=Number(get('ReparaturAufgabe')[21]);
    assert.equal(firstRepair,Number(get('ReparaturPool')[57]));
    assert.equal(Number(get('ReparaturNaechste')[21]),1);
    await begin(22);await solveScene();await phase('Ungeist');
    assert.equal(Number(get('UngeistWahl')),2);assert.equal(Number(get('UngeistIst')),pattern?a-3*b:3);assert.equal(Number(get('UngeistOK')),0);
    await click('Ungeist prüfen');await phase('Feedback');
    assert.equal(Number(get('Richtig')),0);assert.equal(Number(get('Besitz')[21]),2);assert.equal(Number(get('GeistArtAmOrt')[21]),kind);
    failAll=true;await click('Nächster Zug');await actorRound(4);
    await begin(22);await phase('Aufgabe');assert.equal(Number(get('Aufgabe')),firstRepair);
    assert.equal(Number(get('ReparaturNaechste')[21]),1);
    await solveScene();await phase('Ungeist');
    await click(pattern?'Ungeist Plus':'Ungeist UND');await wait(()=>Number(get('UngeistIst'))===(pattern?a+3*b:1)&&Number(get('UngeistOK'))===1);
    await click('Ungeist prüfen');await phase('Feedback');
    assert.equal(get('WeltWandel'),'Begeistert');assert.equal(Number(get('Besitz')[21]),1);
    assert.equal(Number(get('GeistArtAmOrt')[21]),kind);assert.equal(Number(get('GeistAAmOrt')[21]),a);assert.equal(Number(get('GeistBAmOrt')[21]),b);
    await click('Nächster Zug');await actorRound(5);assert(!siteCostume(22).endsWith('E'));assert.equal(guardCostume(22),costume);
    if(!pattern){
      vars.Ort.value=[7,2];vars.Besitz.value=[1,2,...Array(28).fill(0)];
      for(const n of [9,10])vars.Besitz.value[n-1]=2;
      vars.Besitz.value[6]=1;vars.Besitz.value[21]=1;vars.GegnerLetztesZiel.value=0;
      failAll=false;failGuard=false;await refresh();await click('Passen');await actorRound(6);
      assert.equal(Number(get('Besitz')[21]),2);assert.equal(Number(get('ReparaturAufgabe')[21]),Number(get('ReparaturPool')[58]));
      assert.equal(Number(get('ReparaturNaechste')[21]),2);
      await begin(22);await phase('Logical');await solveScene();await phase('Ungeist');
      await click('Ungeist UND');await wait(()=>Number(get('UngeistOK'))===1);await click('Ungeist prüfen');await phase('Feedback');
      assert.equal(Number(get('Besitz')[21]),1);
    }
    rt._primitives.operator_random=rnd;rt._primitives[primitive]=mod;
    if(pattern){
      vm.greenFlag();await phase('Modus');await wait(()=>guards().length===28);
      assert.deepEqual(guards().map(guardIndex).sort((a,b)=>a-b),Array.from({length:28},(_,i)=>i+3));
      assert(guards().every(t=>!t.visible),'Old guardians must not leak into restarted game');
    }
    console.log('PASS '+school+': real bot attack, failed attack preserves guard, corruption, failed repair, native operator test and restoration');return;
  }
  if(!hotseat&&['repair-muffin','repair-goose','repair-runes'].includes(school)){
    const n={'repair-muffin':3,'repair-goose':8,'repair-runes':5}[school];
    vars.Ort.value[0]=({3:1,8:10,5:3})[n];vars.Besitz.value[vars.Ort.value[0]-1]=1;vars.Besitz.value[n-1]=2;
    if(n===3){vars.GeistArtAmOrt.value[2]=2;vars.GeistAAmOrt.value[2]=2;vars.GeistBAmOrt.value[2]=2}
    await refresh();assert(siteCostume(n).endsWith('E'));
    await begin(n);
    if(n===3){
      await phase('Muffins');assert.deepEqual(get('Koerbe').map(Number),[12,0,0]);assert.equal(Number(get('MuffinVorrat')),0);
      await click('Muffin prüfen');await wait(()=>get('Hinweis')==='Noch nicht gleichmäßig verteilt.');
    }else if(n===8){
      await phase('Gans');await click('Gans Programm');await wait(()=>Number(get('GansFehler'))===1);
      // Correct the actual corrupted procedure in the native editor model.
      const goose=rt.targets.find(t=>t.getName()==='12 Gans '+(Number(get('Spieler'))===1?'Blau':'Rot'));
      const blocks=goose.blocks._blocks;
      const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Antibalds Gansenroute');
      assert(def);let id=def.next;
      for(const name of ['nach Süden','nach Osten','nach Osten','nach Osten','nach Osten','nach Norden']){
        assert(id);blocks[Object.values(blocks[id].inputs)[0].block].fields.TEXT.value=name.replace('nach ','');id=blocks[id].next;
      }
      goose.blocks.resetCache();await click('Gans Programm');await wait(()=>Number(get('GansX'))===4&&Number(get('GansY'))===1&&Number(get('GansFehler'))===0);
      await click('Gans prüfen');await phase('Feedback');
    }else await phase('Logical');
    if(n!==8){await solveScene();
      if(n===3){
        await phase('Ungeist');assert.equal(Number(get('UngeistWahl')),1);assert.equal(Number(get('UngeistIst')),5);
        assert.equal(Number(get('UngeistOK')),0,'2+2=2*2 must not make a faulty operator valid');
        await click('Ungeist Mal');await wait(()=>Number(get('UngeistIst'))===6&&Number(get('UngeistOK'))===1);
        await click('Ungeist prüfen');
      }
      await phase('Feedback');
    }
    assert.equal(get('WeltWandel'),'Begeistert');assert.equal(Number(get('Besitz')[n-1]),1);
    if(n===3)assert.equal(Number(get('GeistArtAmOrt')[2]),2);
    console.log('PASS restoration '+school);return;
  }
  if(!hotseat&&school==='opponent'){
    // All fixtures use real map edges and the actual native opponent script.
    // Override randomness only in this test, so every outcome is reproducible.
    const marker=rt.targets.find(t=>t.getName()==='Gegner-Ziel');
    const status=rt.targets.find(t=>t.getName()==='Gegner-Zugmeldung');
    assert(marker&&status);
    const publicSprite=n=>/^(Ort \d+ |08 Held (Blau|Rot)$|Antibald$|Heldenzeichen (Blau|Rot)$|Wachen$|Zentrale Buchstabiene$|Blütenblatt \d+$|Rundenanzeige$|Reiseanzeige$|Blauer Besitz$|Roter Besitz$|Gegner-Ziel$|Gegner-Zugmeldung$|Funkenziffer \d+$|Funkenzeichen$)/.test(n);
    const active=()=>Number(get('GegnerAnzeige'))>0;
    const board=()=>stage.sprite.costumes[stage.currentCostume].name;
    let phases=[],publicFrames=[],caseName='',wantSuccess=true,wantGuardSuccess=true,attemptedInput=false;
    const oldSet=rt._primitives.data_setvariableto;
    rt._primitives.data_setvariableto=(a,u)=>{
      const r=oldSet(a,u);
      if(active())assert.equal(Number(get('Klick')),0,'Input entered the bot turn');
      return r;
    };
    const oldShow=rt._primitives.looks_show;
    rt._primitives.looks_show=(a,u)=>{
      if(active()){
        const n=u.target.getName();
        assert.equal(board(),'Karte','Opponent changed the visible backdrop');
        assert(publicSprite(n),'Private sprite leaked: '+n+' / '+caseName);
        if(n==='Gegner-Zugmeldung'||n==='Gegner-Ziel')publicFrames.push([n,Number(get('GegnerAnzeige'))]);
      }
      return oldShow(a,u);
    };
    const oldBackdrop=rt._primitives.looks_switchbackdropto;
    rt._primitives.looks_switchbackdropto=(a,u)=>{
      const r=oldBackdrop(a,u);
      if(active())assert.equal(board(),'Karte','Opponent exposed a task or feedback backdrop');
      return r;
    };
    const oldRandom=rt._primitives.operator_random;
    rt._primitives.operator_random=(a,u)=>{
      if(active()){
        const lo=Number(a.FROM),hi=Number(a.TO);
        if(lo===1&&hi===100)return 100; // skip candidate override
        if(get('Phase')==='Logical')return hi; // leave a deterministic candidate unchanged
        if(lo===1&&hi===3&&get('Phase')==='Aufgabe'){
          const right=Number(get('Loesung')[Number(get('Aufgabe'))-1]);
          return wantSuccess?right:right%3+1;
        }
        if(lo===1&&hi===3&&get('Phase')==='GeistDuell'){
          const right=Number(get('GeistRichtig'));
          return wantGuardSuccess?right:right%3+1;
        }
      }
      return oldRandom(a,u);
    };
    const oldWait=rt._primitives.control_wait;
    const logicalSolutions=JSON.parse(require('node:child_process').execFileSync('python3',['-c',
      'import json;from logicals import PUZZLES,validate;from korrumpierung import REPAIR_LOGICALS;print(json.dumps([validate(p)[0] for p in PUZZLES+REPAIR_LOGICALS]))'],{cwd:__dirname,encoding:'utf8'}));
    rt._primitives.control_wait=(a,u)=>{
      if(active()){
        phases.push(get('Phase'));
        assert.equal(board(),'Karte');
        if(!attemptedInput){
          attemptedInput=true;
          for(const name of ['Passen','Antwort 1','Geist Antwort 1','Logik Karte 1','Blütenblatt 0','Karte Blume',dest(Number(get('Ort')[1]))]){
            const t=rt.targets.find(x=>x.getName()===name);assert(t,name);
            rt.startHats('event_whenthisspriteclicked',null,t);
          }
        }
        if(get('Phase')==='Logical'){
          const solution=logicalSolutions[Number(get('Aufgabe'))-(get('Loesung').length-logicalSolutions.length)-1];
          assert(solution); vars.LogikReihe.value=solution.slice();
          if(!wantSuccess)[vars.LogikReihe.value[0],vars.LogikReihe.value[1]]=[vars.LogikReihe.value[1],vars.LogikReihe.value[0]];
        }
      }
      return oldWait(a,u);
    };
    const run=async(name,{origin=2,target=9,owner=0,success=true,guard=false,guardSuccess=true,logical=false}={})=>{
      caseName=name;wantSuccess=success;wantGuardSuccess=guardSuccess;
      phases=[];publicFrames=[];attemptedInput=false;
      assert.equal(Number(get('GegnerAnzeige')),0);
      // Reset only the fixture state, never the opponent's strategy or native answer checker.
      vars.Ort.value=[1,origin];vars.Besitz.value=[1,2,...Array(28).fill(0)];
      for(let n=1;n<=30;n++)if(adjacent(origin,n))get('Besitz')[n-1]=2;
      get('Besitz')[origin-1]=2;get('Besitz')[target-1]=owner;
      for(const list of ['GeistArtAmOrt','GeistAAmOrt','GeistBAmOrt'])vars[list].value=Array(30).fill(0);
      if(guard){get('GeistArtAmOrt')[target-1]=1;get('GeistAAmOrt')[target-1]=2;get('GeistBAmOrt')[target-1]=3;}
      vars.GegnerLetztesZiel.value=0;
      const slot=30+target-1;
      get('Versuche')[slot]=0;
      if(logical){
        const offset=Number(get('Aufgabenoffset')[target-1])-1;
        const count=Number(get('Aufgabenzahl')[target-1]);
        const ids=get('Aufgabenpool').slice(offset,offset+count);
        const index=ids.findIndex(id=>Number(get('LogikAnzahl')[Number(id)-1])>0);
        assert(index>=0);get('Versuche')[slot]=index;
      }
      const before=Number(get('Zug'));
      await click('Passen');
      await wait(()=>Number(get('Zug'))===before+2&&Number(get('Spieler'))===1&&get('Phase')==='Karte'&&!status.visible&&!marker.visible,25000);
      assert.equal(Number(get('GegnerLetztesZiel')),target,name);
      assert.equal(board(),'Karte');
      const captured=owner!==2&&success&&(!guard||guardSuccess);
      const result=owner===2?6:captured?4:5;
      assert(publicFrames.some(([n,v])=>n==='Gegner-Zugmeldung'&&v===1),name+' missing turn notice');
      assert(publicFrames.some(([n,v])=>n==='Gegner-Ziel'&&v===(owner===2?2:3)),name+' missing visible target');
      assert(publicFrames.some(([n,v])=>n==='Gegner-Ziel'&&v===result),name+' missing visible outcome');
      assert(publicFrames.some(([n,v])=>n==='Gegner-Zugmeldung'&&v===result),name+' missing result notice');
      assert.equal(Number(get('Ort')[1]),owner===2||captured?target:origin);
      assert.equal(Number(get('Besitz')[target-1]),captured?2:owner);
      if(guard)assert.equal(Number(get('GeistArtAmOrt')[target-1]),1); // capture corrupts instead of deleting the original spirit
      assert(attemptedInput);
      if(logical)assert(phases.includes('Logical'));
      if(guard)assert(phases.includes('GeistDuell'));
      assert(!rt.targets.some(t=>t.visible&&/^Antwort \d+$|^Logik Karte |^Geist Antwort /.test(t.getName())));
      console.log('PASS private opponent '+name);
    };
    await run('owned movement',{owner:2});
    await run('neutral capture');
    await run('failed enemy attack',{owner:1,success:false});
    await run('guard repels attack',{owner:1,guard:true,guardSuccess:false});
    await run('guard overcome',{owner:1,guard:true});
    await run('logical capture',{origin:8,target:24,logical:true});
    await run('logical attack fails',{origin:8,target:24,logical:true,success:false});
    return;
  }
  if(hotseat&&school==='flower'){
    const letters=get('BlumenBuchstaben');assert.equal(letters.length,12);
    const keys=get('BlumenWoerter');assert(keys.length>=400);
    const enter=async(word)=>{for(const l of word){const idx=letters[Number(get('BlumenNr'))-1].indexOf(l);assert(idx>=0);const old=String(get('Wort'));await click('Blütenblatt '+idx);await wait(()=>get('Wort')===old+l)}};
    await click('Karte Blume');await phase('Blume');
    await enter('ENTE');await click('Wort prüfen');await wait(()=>get('Funde1').includes('ENTE')&&get('Wort')==='');
    assert.equal(Number(get('Honig')),1);
    await enter('ENTE');await click('Wort prüfen');await wait(()=>get('Wortmeldung')==='Schon gefunden'&&get('Wort')==='');assert.equal(Number(get('Honig')),1);
    await click('Blume nachher');await wait(()=>Number(get('BlumenNr'))===2);
    await enter('WALD');await click('Wort prüfen');await wait(()=>get('Funde1').includes('WALD')&&get('Wort')==='');assert.equal(Number(get('Honig')),2);
    await enter('WELT');await click('Wort prüfen');await wait(()=>get('Wortmeldung')==='Mitte fehlt');assert.equal(get('Wort'),'WELT');
    await click('Wort leeren');await wait(()=>get('Wort')==='');
    await click('Zurück');await phase('Karte');assert.equal(Number(get('BlumenNr')),2);
    await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
    assert.equal(Number(get('BlumenNr')),1);assert.deepEqual(get('Funde2'),[]);
    await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
    assert.equal(Number(get('BlumenNr')),2);assert.equal(Number(get('Honig')),2);
    console.log('PASS independent flower selection, new word, duplicates, required centre, editable input');return;
  }
  if(hotseat&&school==='forge-timeout'){
    vars.Besitz.value[2]=1;vars.Ort.value[0]=3;await refresh();
    const snapshot=()=>JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Funken'),get('GeistArtAmOrt')]);
    const baseline=snapshot();
    await click('Geistschmiede');await phase('Schmiede');
    for(const n of ['Schmiede Code','Schmiede weiter','Geist Logik','Geist Muster','Geist Frage direkt'])assert(rt.targets.find(t=>t.getName()===n).visible,n+' must be immediately available');
    await click('Schmiede Code');await phase('SchmiedeHallo');
    await click('Geist Rätselcode');await phase('SchmiedeCode');
    await click('Geist frei schmieden');await phase('SchmiedeCode');await wait(()=>Number(get('GeistMission'))===0&&!rt.targets.find(t=>t.getName()==='Geist frei schmieden').visible);
    const t=rt.targets.find(x=>x.getName()==='04 Rechnen Blau'),bs=t.blocks._blocks;
    const def=name=>Object.values(bs).find(x=>x.opcode==='procedures_definition'&&bs[x.inputs.custom_block.block].mutation.proccode===name);
    const hang=(d,id)=>{
      const old=d.next;assert(old);
      t.blocks.createBlock({id,opcode:'control_forever',inputs:{SUBSTACK:{name:'SUBSTACK',block:old,shadow:null}},fields:{},next:null,parent:d.id,topLevel:false,shadow:false});
      d.next=id;bs[old].parent=id;t.blocks.resetCache();
      return ()=>{d.next=old;bs[old].parent=d.id;delete bs[id];t.blocks.resetCache()};
    };
    const stopped=async()=>{await wait(()=>get('GeistMeldung')==='Programm gestoppt. Prüfe deine Schleifen.',12000);
      assert.equal(Number(get('GeistTestRichtig')),0);assert.equal(Number(get('GeistTestFalsch')),0);assert.equal(snapshot(),baseline);
      await wait(()=>!rt.threads.some(x=>x.target===t&&x.status!==4));};
    const main=Object.values(bs).find(x=>x.opcode==='procedures_definition'&&x.x===24&&x.y===24);
    let restore=hang(main,'test-hang-create');
    await click('Geist erzeugen');await stopped();assert.equal(get('Phase'),'SchmiedeCode');assert.equal(Number(get('GeistArt')),0);restore();
    await click('Geist erzeugen');await phase('GeistProbe');
    const correct=Number(get('GeistRichtig'));
    await click('Geist Antwort '+(correct%3+1));await wait(()=>Number(get('GeistTestFalsch'))===1);
    await click('Geist Antwort '+correct);await wait(()=>Number(get('GeistTestRichtig'))===1);
    restore=hang(def('Antwort prüfen'),'test-hang-check');
    await click('Geist stationieren');await stopped();assert.equal(get('Phase'),'GeistProbe');restore();
    await click('Geist Antwort '+(correct%3+1));await wait(()=>Number(get('GeistTestFalsch'))===1);
    await click('Geist Antwort '+correct);await wait(()=>Number(get('GeistTestRichtig'))===1);
    await click('Geist stationieren');await phase('GeistPlatz');await click(dest(3));await phase('Karte');
    assert.equal(Number(get('GeistArtAmOrt')[2]),1);assert.equal(Number(get('Zug')),1);
    console.log('PASS immediate forge entry, real nonterminating generator/checker stopped, no stale stationing, corrected native code recoverable without restart');return;
  }
  if(hotseat&&school==='guard'){
    const turn=async()=>{await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    const pass=async()=>{await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    const task=async(n)=>{
      await click(dest(n));await wait(()=>['Brief','DuellPlan'].includes(get('Phase')));
      if(get('Phase')==='DuellPlan')await hotseatAttackerWins();
      else await click('Herausforderung beginnen');
      await phase('Aufgabe');await click('Antwort '+Number(get('Loesung')[Number(get('Aufgabe'))-1]));
    };
    const capture=async(n)=>{await task(n);await phase('Feedback');assert.equal(Number(get('Besitz')[n-1]),Number(get('Spieler')));await turn()};
    for(const n of [19,9,5,7,17,15,13,14])await capture(n);
    const turnBefore=Number(get('Zug'));
    await click('Geistschmiede');await phase('Schmiede');
    await click('Schmiede Code');await phase('SchmiedeHallo');
    const greeting=rt.targets.find(x=>x.getName()==='01 Hallo Blau');
    const gblocks=greeting.blocks._blocks;
    const event=Object.values(gblocks).find(x=>x.opcode==='procedures_definition'&&x.x===24&&x.y===24);
    assert(event&&event.x===24&&event.y===24);
    const say=gblocks[event.next];assert.equal(say.opcode,'looks_say');
    const literal=gblocks[say.inputs.MESSAGE.block];assert(literal);literal.fields.TEXT.value='Moin, ich bin Fips!';
    if(typeof greeting.blocks.resetCache==='function')greeting.blocks.resetCache();
    let heard=false;
    const originalSay=rt._primitives.looks_say;
    rt._primitives.looks_say=(args,util)=>{if(args.MESSAGE==='Moin, ich bin Fips!')heard=true;return originalSay(args,util)};
    assert(greeting.visible,'Greeting must be directly testable in its own mission');
    await click('01 Hallo Blau');await wait(()=>heard);rt._primitives.looks_say=originalSay;
    await phase('SchmiedeHallo');
    await click('Geist Bewegung');await phase('SchmiedeBewegung');
    const move=rt.targets.find(x=>x.getName()==='02 Bewegung Blau');
    await click('02 Bewegung Blau');await wait(()=>Number(get('GeistUebung'))===1);assert.equal(move.x,-45);assert.equal(Number(get('GeistUebungOK')),0);
    assert(!rt.targets.find(x=>x.getName()==='Geist Tanz').visible,'Failed movement must not unlock guided next step');
    const mb=Object.values(move.blocks._blocks).find(x=>x.opcode==='motion_changexby');
    move.blocks._blocks[mb.inputs.DX.block].fields.NUM.value='80';move.blocks.resetCache();
    await click('02 Bewegung Blau');await wait(()=>move.x===-5&&Number(get('GeistUebungOK'))===1);
    await click('Geist Tanz');await phase('SchmiedeTanz');
    const dancer=rt.targets.find(x=>x.getName()==='03 Tanz Blau');
    const loop=Object.values(dancer.blocks._blocks).find(x=>x.opcode==='control_repeat');
    dancer.blocks._blocks[loop.inputs.TIMES.block].fields.NUM.value='5';dancer.blocks.resetCache();
    // Counting repetitions alone must not pass a broken dance.
    const steps=Object.values(dancer.blocks._blocks).filter(x=>x.opcode==='motion_changeyby');
    assert.equal(steps.length,2);
    for(const step of steps)dancer.blocks._blocks[step.inputs.DY.block].fields.NUM.value='0';
    dancer.blocks.resetCache();await click('03 Tanz Blau');await wait(()=>Number(get('GeistUebung'))===1);
    assert.equal(Number(get('GeistUebungOK')),0);
    assert(!rt.targets.find(x=>x.getName()==='Geist Rechnen').visible);
    for(const [i,step] of steps.entries())dancer.blocks._blocks[step.inputs.DY.block].fields.NUM.value=i===0?'25':'-25';
    dancer.blocks.resetCache();
    let hops=0;const oldMove=rt._primitives.motion_changeyby;
    rt._primitives.motion_changeyby=(args,u)=>{if(u.target===dancer&&Number(args.DY)>0)hops++;return oldMove(args,u)};
    await click('03 Tanz Blau');await wait(()=>Number(get('GeistUebungOK'))===1);assert.equal(Number(get('GeistUebung')),1);
    rt._primitives.motion_changeyby=oldMove;assert.equal(hops,5);
    await click('Geist Rechnen');await phase('SchmiedeCode');
    await click('Geist erzeugen');await wait(()=>get('GeistMeldung')==='Mission: Ändere GeistArt auf 2 (Mal).');assert.equal(get('Phase'),'SchmiedeCode');
    const t=rt.targets.find(x=>x.getName()==='04 Rechnen Blau'),blocks=t.blocks._blocks;
    const setArt=Object.values(blocks).find(x=>x.opcode==='data_setvariableto'&&x.fields.VARIABLE.value==='GeistArt');
    assert(setArt,'Native editable task block missing');setArt.inputs.VALUE={name:'VALUE',block:null,shadow:null};
    // A native variable-setting block is altered using Scratch VM's real
    // shadow-number block API, not a separate content interpreter.
    // The test changes the existing native numeric literal's field.
    const artBlock=Object.values(blocks).find(x=>x.opcode==='math_number'&&x.parent===setArt.id);
    // Scratch VM can normalize inline literals; restore a real math_number.
    const id=artBlock?.id||'test-native-geist-art';
    if(artBlock)artBlock.fields.NUM.value='2';
    else blocks[id]={id,opcode:'math_number',inputs:{},fields:{NUM:{name:'NUM',value:'2'}},next:null,parent:setArt.id,shadow:true,topLevel:false};
    setArt.inputs.VALUE={name:'VALUE',block:id,shadow:id};
    if(typeof t.blocks.resetCache==='function')t.blocks.resetCache();
    await click('Geist erzeugen');await phase('GeistProbe');assert.equal(Number(get('GeistArt')),2);
    const a=Number(get('GeistA')),b=Number(get('GeistB'));assert.equal(Number(get('GeistSoll')),a*b);
    const correct=Number(get('GeistRichtig'));await click('Geist Antwort '+(correct%3+1));await wait(()=>Number(get('GeistTestFalsch'))===1);
    assert.equal(Number(get('GeistTestRichtig')),0);
    await click('Geist Antwort '+correct);await wait(()=>Number(get('GeistTestRichtig'))===1);
    await click('Geist stationieren');await phase('GeistPlatz');
    await click(dest(14));await wait(()=>Number(get('Aktion'))===114&&get('GeistMeldung')==='Wähle eine eigene unbewachte Lernstätte.');assert.equal(Number(get('GeistArtAmOrt')[13]),0);
    await click(dest(13));await phase('Karte');assert.equal(Number(get('Zug')),turnBefore);assert.equal(Number(get('GeistArtAmOrt')[12]),2);
    await pass();
    await task(13);await phase('GeistDuell');assert.equal(Number(get('Besitz')[12]),1);assert.equal(Number(get('GeistSoll')),a*b);
    await click('Geist Antwort '+(Number(get('GeistRichtig'))%3+1));await phase('Feedback');
    assert.equal(Number(get('Besitz')[12]),1);assert.equal(Number(get('GeistArtAmOrt')[12]),2);await turn();
    // A real native logic template: change the two random bounds and parity.
    const logicTarget=rt.targets.find(x=>x.getName()==='06 Logik Blau'),logicBlocks=logicTarget.blocks._blocks;
    const logic=Object.values(logicBlocks).find(x=>x.opcode==='procedures_definition'&&logicBlocks[x.inputs.custom_block.block].mutation.proccode==='6 · Logikgeist');
    assert(logic);
    for(const [id,value] of [[logic.next,4],[logicBlocks[logic.next].next,2]]){
      const random=logicBlocks[logicBlocks[id].inputs.VALUE.block];
      assert.equal(random.opcode,'operator_random');
      for(const key of ['FROM','TO'])logicBlocks[random.inputs[key].block].fields.NUM.value=String(value);
    }
    logicTarget.blocks.resetCache();
    const openLogic=async()=>{
      await click('Geistschmiede');await phase('Schmiede');
      await click('Geist Logik');await phase('SchmiedeLogik');await click('Geist Logik erzeugen');await phase('GeistProbe');
      assert.equal(Number(get('GeistArt')),4);assert.equal(Number(get('GeistA')),4);assert.equal(Number(get('GeistB')),2);
      assert.equal(get('GeistFrage'),'Größer als 8 UND ungerade');
      assert.equal(Number(get('GeistSoll')),9);assert.equal(Number(get('GeistErwartet')),9);
      assert.deepEqual([1,2,3].map(i=>Number(get('GeistWahl'+i))).sort((a,b)=>a-b),[7,9,10]);
      const slot=Number(get('GeistRichtig'));
      await click('Geist Antwort '+(slot%3+1));await wait(()=>Number(get('GeistTestFalsch'))===1);
      await click('Geist Antwort '+slot);await wait(()=>Number(get('GeistTestRichtig'))===1);
    };
    await openLogic();await click('Geist stationieren');await phase('GeistPlatz');
    const occupiedGuard=guards().find(t=>guardIndex(t)===13);assert(occupiedGuard.visible);rt.startHats('event_whenthisspriteclicked',null,occupiedGuard);
    await wait(()=>Number(get('Aktion'))===113&&get('GeistMeldung')==='Wähle eine eigene unbewachte Lernstätte.');
    assert.equal(Number(get('GeistArtAmOrt')[12]),2);
    await click(dest(17));await phase('Karte');assert.equal(Number(get('GeistArtAmOrt')[16]),4);
    assert.equal(Number(get('GeistAAmOrt')[16]),4);assert.equal(Number(get('GeistBAmOrt')[16]),2);
    await openLogic();await click('Geist stationieren');await phase('GeistPlatz');await click(dest(5));await phase('Karte');
    await openLogic();await click('Geist stationieren');await phase('GeistPlatz');await click(dest(19));await phase('Karte');
    assert.equal(get('GeistArtAmOrt').filter(k=>Number(k)>0).length,4);
    await pass();
    await task(13);await phase('GeistDuell');await click('Geist Antwort '+Number(get('GeistRichtig')));await phase('Feedback');
    assert.equal(Number(get('Besitz')[12]),2);assert.equal(Number(get('GeistArtAmOrt')[12]),0);
    console.log('PASS persistent guardians, four active in same turn, native logic template');
    // Red now owns 13; author a different question with actual native text
    // blocks, test, station, then let blue recapture after both challenges.
    await turn();await pass();
    await click('Geistschmiede');await phase('Schmiede');
    await click('Schmiede Code');await phase('SchmiedeHallo');await click('Geist Rätselcode');await phase('SchmiedeCode');
    await click('Geist eigene Frage');await phase('SchmiedeText');
    const qt=rt.targets.find(x=>x.getName()==='05 Frage Rot'),qb=qt.blocks._blocks;
    for(const [name,value] of [['GeistTextfrage','Welche Farbe hat Schnee?'],['GeistTextloesung','Weiß']]){
      const set=Object.values(qb).find(x=>x.opcode==='data_setvariableto'&&x.fields.VARIABLE.value===name);
      qb[set.inputs.VALUE.block].fields.TEXT.value=value;
    }
    qt.blocks.resetCache();
    await click('Geist Frage erzeugen');await phase('GeistTextProbe');await wait(()=>Number(get('GeistTestFalsch'))===1);
    assert.equal(get('GeistTextfrage'),'Welche Farbe hat Schnee?');
    let asked=false;const onQuestion=question=>{if(question==='Welche Farbe hat Schnee?')asked=true};
    rt.on('QUESTION',onQuestion);
    await click('Geist Text testen');await wait(()=>asked);rt.emit('ANSWER','Weiß');
    await wait(()=>Number(get('GeistTestRichtig'))===1);rt.removeListener('QUESTION',onQuestion);
    await click('Geist stationieren');await phase('GeistPlatz');await click(dest(13));await phase('Karte');
    assert.equal(Number(get('GeistArtAmOrt')[12]),3);assert.equal(get('GeistFrageAmOrt')[12],'Welche Farbe hat Schnee?');
    await pass();
    // Blue was repelled to its nearest own site in the first encounter.
    // The failed guard attack did not undo that duel result.
    assert.equal(Number(get('Ort')[0]),17);
    await task(13);await phase('GeistTextDuell');assert.equal(Number(get('Besitz')[12]),2);
    asked=false;rt.on('QUESTION',onQuestion);await click('Geist Text antworten');await wait(()=>asked);rt.emit('ANSWER','Weiß');
    await phase('Feedback');assert.equal(Number(get('Besitz')[12]),1);assert.equal(Number(get('GeistArtAmOrt')[12]),0);
    rt.removeListener('QUESTION',onQuestion);
    console.log('PASS authored native text guardian, typed answer and real conquest');
    await turn();await task(13);await phase('Feedback');await turn();await pass();await task(17);await phase('GeistDuell');
    assert.equal(Number(get('GeistArt')),4);assert.equal(get('GeistFrage'),'Größer als 8 UND ungerade');
    assert.equal(Number(get('Besitz')[16]),1);assert.equal(Number(get('GeistA')),4);assert.equal(Number(get('GeistB')),2);
    await click('Geist Antwort '+Number(get('GeistRichtig')));await phase('Feedback');
    assert.equal(Number(get('Besitz')[16]),2);assert.equal(Number(get('GeistArtAmOrt')[16]),0);
    console.log('PASS logic guardian defended actual site, immutable parameters, capture');return;
  }
  if(hotseat&&school==='step'){
    const handoff=async()=>{await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    const pass=async()=>{await click('Passen');await handoff()};
    const capture=async n=>{
      const actor=Number(get('Spieler')),from=Number(get('Ort')[actor-1]);
      assert(adjacent(from,n));
      await click(dest(n));await phase('Brief');await click('Herausforderung beginnen');await phase('Aufgabe');
      assert.deepEqual(get('Route').map(Number),[n]);
      await click('Antwort '+Number(get('Loesung')[Number(get('Aufgabe'))-1]));await phase('Feedback');
      assert.equal(Number(get('Ort')[actor-1]),n);
      await click('Nächster Zug');await handoff();
    };
    await capture(19);await pass();await capture(5);await pass();
    // A formerly legal multi-edge transit through our own territory is now impossible.
    assert.equal(Number(get('Ort')[0]),5);
    const turn=Number(get('Zug'));
    await click(dest(1));await sleep(180);assert.equal(get('Phase'),'Karte');assert.equal(Number(get('Ort')[0]),5);
    assert.equal(Number(get('Zug')),turn);
    // Word/flower interaction never grants a second movement or uses a turn.
    await click('Karte Blume');await phase('Blume');await click('Zurück');await phase('Karte');assert.equal(Number(get('Zug')),turn);
    const first=rt.targets.find(t=>t.getName()===dest(19)),second=rt.targets.find(t=>t.getName()===dest(17));
    rt.startHats('event_whenthisspriteclicked',null,first);rt.startHats('event_whenthisspriteclicked',null,second);
    await handoff();assert.equal(Number(get('Ort')[0]),19);assert.equal(Number(get('Zug')),turn+1);
    await pass();
    await click(dest(1));await handoff();assert.equal(Number(get('Ort')[0]),1);await pass();
    const before=Number(get('Zug'));
    await click(dest(4));await phase('Brief');await click('Abbrechen');await phase('Karte');
    assert.equal(Number(get('Zug')),before);assert.equal(Number(get('Ort')[0]),1);
    await click(dest(4));await phase('Brief');await click('Herausforderung beginnen');await phase('Aufgabe');
    await click('Antwort '+(Number(get('Loesung')[Number(get('Aufgabe'))-1])%3+1));await phase('Feedback');
    assert.equal(Number(get('Ort')[0]),1);await click('Nächster Zug');await handoff();
    assert.equal(Number(get('Zug')),before+1);
    console.log('PASS exactly one neighboring edge per turn; owned moves, distant rejection, double-click, flower, cancellation and failure');return;
  }
  if(hotseat&&school==='logical'){
    // Set up the first logical rotation slot, then use only actual sprite clicks.
    const expected=pools.slice(offsets[3]-1,offsets[3]-1+counts[3]);
    const index=expected.findIndex(id=>Number(get('LogikAnzahl')[id-1])===4);
    assert(index>=0);get('Versuche')[3]=index;
    await click(dest(4));await phase('Brief');await click('Herausforderung beginnen');await phase('Logical');
    const beforeTurn=Number(get('Zug')), beforeOwner=Number(get('Besitz')[3]);
    const learned=Number(get('Aufgabe'))-1, taskCount=get('Loesung').length;
    assert.equal(Number(get('LernPruefungen')[learned]),0);
    const initial=get('LogikReihe').map(Number);assert.notDeepEqual(initial,[1,2,3,4]);
    await click('Logik prüfen');await wait(()=>Number(get('LogikFehler'))>0);
    assert.equal(get('Phase'),'Logical');assert.equal(Number(get('Zug')),beforeTurn);assert.equal(Number(get('Besitz')[3]),beforeOwner);
    await click('Logik Tipp');await wait(()=>Number(get('Aktion'))===206&&Number(get('Klick'))===0);
    assert.deepEqual(get('LogikReihe').map(Number),initial);
    await click('Logik Blume');await phase('Blume');await click('Zurück');await phase('Logical');
    assert.deepEqual(get('LogikReihe').map(Number),initial);
    for(let i=1;i<=4;i++){
      const order=get('LogikReihe').map(Number);
      if(order[i-1]===i)continue;
      const j=order.indexOf(i)+1;
      await click('Logik Karte '+i);await wait(()=>Number(get('LogikAuswahl'))===i);
      await click('Logik Karte '+j);await wait(()=>Number(get('LogikAuswahl'))===0&&Number(get('LogikReihe')[i-1])===i);
    }
    await click('Logik Tipp');await wait(()=>Number(get('LogikFehler'))===5);
    assert.equal(Number(get('Besitz')[3]),beforeOwner);
    await click('Logik prüfen');await phase('Feedback');assert.equal(Number(get('Besitz')[3]),1);
    assert.equal(Number(get('LernPruefungen')[learned]),2);
    assert.equal(Number(get('LernErfolge')[learned]),1);
    assert.equal(Number(get('LernHilfen')[learned]),1);
    assert.equal(Number(get('LernSelbst')[learned]),0);
    assert.equal(Number(get('LernPruefungen')[taskCount+learned]),0);
    console.log('PASS native logical swaps, violated clue, retry, flower state, conquest, and learning evidence');return;
  }
  if(hotseat&&school==='humor'){
    const ids=[];
    const libraryCount=counts[3];
    const expected=pools.slice(offsets[3]-1,offsets[3]-1+libraryCount);
    for(let i=0;i<=libraryCount;i++){
      await click(dest(4));await phase('Brief');await click('Herausforderung beginnen');
      await wait(()=>['Aufgabe','Logical'].includes(get('Phase')));
      const id=Number(get('Aufgabe'));ids.push(id);
      if(get('Phase')==='Logical')await click('Logik aufgeben');
      else await click('Antwort '+(Number(get('Loesung')[id-1])%3+1));await phase('Feedback');
      assert.equal(Number(get('Richtig')),0);
      await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
      await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
    }
    assert.deepEqual(ids,[...expected,expected[0]]);assert.equal(new Set(ids.slice(0,libraryCount)).size,libraryCount);
    assert.deepEqual([get('Option1')[ids[2]-1],get('Option2')[ids[2]-1],get('Option3')[ids[2]-1]],['Hunt','Hund','Hond']);
    assert.equal(Number(get('Versuche')[30+3]),0);
    console.log('PASS complete native library rotation with authored riddles and per-player cycle');return;
  }
  if(school===true){
    assert.equal(Number(get('Rundenlimit')),4);assert.equal(Number(get('Schulmission')),1);
    await wait(()=>rt.targets.find(t=>t.getName()==='Passen').visible);
    for(const n of ['Gegner Ausrüstung Karte','Gegner Ausrüstung Duell'])
      assert(!rt.targets.find(t=>t.getName()===n).visible,'No strategy overlay in school mode: '+n);
    // Deliberately fail the first task, then revisit the same site and check
    // the alternative ID. Complete exactly four actual expeditions.
    const seen=[];
    for(let turn=0;turn<4;turn++){
      assert.equal(Number(get('Runde')),turn+1);
      const available=get('Eltern').map((x,i)=>Number(x)>0&&Number(get('Besitz')[i])!==1&&i>=2?i+1:0).filter(Boolean);
      assert(available.length>0);
      const n=turn<2&&available.includes(4)?4:(available.find(n=>n!==3&&n!==8)||available[0]);
      await click(dest(n));await phase('Brief');await click('Herausforderung beginnen');await phase('Aufgabe');
      const id=Number(get('Aufgabe'));seen.push([n,id]);const correct=Number(get('Loesung')[id-1]);
      await click('Antwort '+(turn===0?correct%3+1:correct));await wait(()=>['Ungeist','GeistDuell','Feedback'].includes(get('Phase')));await solveSpirit();
      assert.equal(Number(get('Richtig')),turn===0?0:1);
      await click('Nächster Zug');await wait(()=>get('Phase')==='Ende'||(get('Phase')==='Karte'&&Number(get('Spieler'))===1),25000);
    }
    await phase('Ende');assert.equal(Number(get('Expeditionen')),4);assert.equal(Number(get('Zug')),8);
    assert.equal(seen[0][0],4);assert.equal(seen[1][0],4);assert.notEqual(seen[0][1],seen[1][1]);
    assert.deepEqual(get('Besitz').slice(0,2).map(Number),[1,2]);
    console.log('PASS school four expeditions, protected castles, per-player task variation');return;
  }
  // Neutral, common central flower; opening never changes strategic turn.
  assert.equal(get('Phase'),'Karte');assert.equal(get('Besitz').length,30);
  const indices=[1,2,3,4,0]; // KARTE
  for(const i of indices){let old=String(get('Wort'));await click('Blütenblatt '+i);await wait(()=>String(get('Wort')).length===old.length+1)}
  await click('Karte prüfen');await wait(()=>Number(get('Honig'))===1);
  await phase('Karte');assert.equal(Number(get('Spieler')),1);
  const owners=JSON.stringify(get('Besitz'));
  await click(dest(7));await sleep(150);assert.equal(get('Phase'),'Karte');assert.equal(JSON.stringify(get('Besitz')),owners);
  await click(dest(3));await phase('Brief');await click('Abbrechen');await phase('Karte');assert.equal(JSON.stringify(get('Besitz')),owners);
  await click(dest(3));await phase('Brief');await click('Herausforderung beginnen');await phase('Muffins');
  {
    await click('Muffin Tipp');await wait(()=>Number(get('Honige')[0])===0);
    await click('Korb plus 1');await wait(()=>Number(get('Koerbe')[0])===1);
    await click('Korb minus 1');await wait(()=>Number(get('Koerbe')[0])===0);
    await click('Muffin prüfen');await wait(()=>get('Hinweis')==='Noch nicht gleichmäßig verteilt.');
    assert.equal(get('Phase'),'Muffins');assert.equal(Number(get('Besitz')[2]),0);
    for(let i=1;i<=3;i++)for(let n=1;n<=4;n++){await click('Korb '+i);await wait(()=>Number(get('Koerbe')[i-1])===n)}
    assert.notEqual(get('Hinweis'),'Noch nicht gleichmäßig verteilt.');await click('Muffin Blume');await phase('Blume');await click('Zurück');await phase('Muffins');assert.deepEqual(get('Koerbe').map(Number),[4,4,4]);
    await click('Muffin prüfen');
  }
  await phase('Feedback');assert.equal(Number(get('Besitz')[2]),1);assert.equal(Number(get('Ort')[0]),3);
  await click('Nächster Zug');
  if(hotseat){await phase('Uebergabe');assert.equal(Number(get('Spieler')),2);await click('Übergabe');await phase('Karte');
   assert.equal(Number(get('Honige')[1]),0);await click(dest(9));await phase('Brief');await click('Herausforderung beginnen');await phase('Aufgabe');
   const wrong=Number(get('Loesung')[Number(get('Aufgabe'))-1])%3+1;
   await click('Antwort '+wrong);await phase('Feedback');assert.equal(Number(get('Besitz')[8]),0);assert.equal(Number(get('Ort')[1]),2);
   await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   assert.equal(Number(get('Spieler')),1);assert.equal(Number(get('Runde')),2);
   // Beginner workshop: no editor, no mandatory manual wrong answer.
   const before=Number(get('Zug'));
   await click('Geistschmiede');await phase('Schmiede');
   await click('Schmiede weiter');await phase('GeistProbe');await wait(()=>Number(get('GeistTestFalsch'))===1);
   assert.equal(Number(get('GeistTestRichtig')),0);
   assert.equal(Number(get('GeistArt')),1);assert(Number(get('GeistSoll'))<=6);
   await click('Geist Antwort '+Number(get('GeistRichtig')));await wait(()=>Number(get('GeistTestRichtig'))===1);
   await click('Geist stationieren');await phase('GeistPlatz');await click(dest(3));await phase('Karte');
   assert.equal(Number(get('GeistArtAmOrt')[2]),1);assert.equal(Number(get('Zug')),before);
   console.log('PASS beginner workshop: observe, answer, station without editor');
   // Player 1 passes; player 2 can take Wasserwerk then reach Gansenpost.
   await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   await click(dest(10));await phase('Brief');await click('Herausforderung beginnen');await phase('Aufgabe');
   await click('Antwort '+Number(get('Loesung')[Number(get('Aufgabe'))-1]));await phase('Feedback');await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   await click(dest(8));await phase('Brief');await click('Herausforderung beginnen');await phase('Gans');
   await click('Gans Programm');await wait(()=>Number(get('GansFehler'))===1);assert.equal(Number(get('GansX')),1);
   await click('Gans prüfen');await wait(()=>String(get('GansMeldung')).includes('noch nicht'));assert.equal(Number(get('Besitz')[7]),0);
   const target=rt.targets.find(t=>t.getName()==='12 Gans '+(Number(get('Spieler'))===1?'Blau':'Rot'));
   const blocks=target.blocks._blocks;
   const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Meine Gansenroute');
   assert(def,'Native editable Scratch procedure missing');
   const blueGoose=rt.targets.find(x=>x.getName()==='12 Gans Blau');
   const blueCode=JSON.stringify(blueGoose.blocks._blocks);
   assert.equal(target.getName(),'12 Gans Rot');

   let id=def.next;
   for(const name of ['nach Norden','nach Osten','nach Osten','nach Osten','nach Osten','nach Süden']){
      assert(id);blocks[Object.values(blocks[id].inputs)[0].block].fields.TEXT.value=name.replace('nach ','');id=blocks[id].next;
   }
   if(typeof target.blocks.resetCache==='function')target.blocks.resetCache();
   await click('Gans Programm');await wait(()=>Number(get('GansX'))===4&&Number(get('GansY'))===1);assert.equal(Number(get('GansFehler')),0);
   await click('Gans prüfen');await phase('Feedback');assert.equal(Number(get('Besitz')[7]),2);assert.equal(JSON.stringify(blueGoose.blocks._blocks),blueCode,'Red edit must not change blue route');
   await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   for(let turns=0;turns<32;turns++){await click('Passen');await wait(()=>['Uebergabe','Ende'].includes(get('Phase')));if(get('Phase')==='Ende')break;await click('Übergabe');await phase('Karte')}
   await phase('Ende');assert.equal(Number(get('Sieg')),2);
  } else {
    await waitWithDuels(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Runde'))===2);assert.equal(Number(get('Zug')),3);
    const trace=[],preparations=[];
    let placedHomeGuard=false;
    const prepareProbeGear=async()=>{
      if(!probe||probe.gear==='none')return;
      const origin=Number(get('Ort')[0]),enemy=Number(get('Ort')[1]);
      if(Number(get('Besitz')[origin-1])!==1)return;
      const distance=Number(get('Kartendistanzen')[(origin-1)*30+enemy-1]);
      const choice=probe.gear==='mixed'?(distance<=2?'shield':'boots'):probe.gear;
      const [kind,owned,skill,label,price]={
        boots:[1,'Stiefel','Wegekunde','Stiefel',4],shield:[2,'Schild','Schutzmagie','Schild',5],staff:[3,'Stab','Runenmagie','Stab',5]
      }[choice];
      const has=Number(get(owned)[0])===1,learned=Number(get(skill)[0])===1;
      if(has&&learned&&Number(get('Ausgeruestet')[0])===kind)return;
      const wallet=Number(get('Funken')[0]),turn=Number(get('Zug'));
      if(!has&&wallet<price+1)return;
      await click('08 Held Blau');await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Ausruestung');
      if(kind!==1){await click('Ausrüstung Magie');await phase('AusruestungMagie')}
      if(!has){await click(label+' kaufen');await wait(()=>Number(get(owned)[0])===1)}
      if(!learned){
        if(kind===1){
          await click('Wegekunde üben');await phase('Gans');
          const t=rt.targets.find(x=>x.getName()==='12 Gans '+(Number(get('Spieler'))===1?'Blau':'Rot')),blocks=t.blocks._blocks;
          const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Meine Gansenroute');
          let id=def.next;for(const name of ['nach Norden','nach Osten','nach Osten','nach Osten','nach Osten','nach Süden']){assert(id);blocks[Object.values(blocks[id].inputs)[0].block].fields.TEXT.value=name.replace('nach ','');id=blocks[id].next}
          t.blocks.resetCache();await click('Gans Programm');await wait(()=>Number(get('GansX'))===4&&Number(get('GansY'))===1&&Number(get('GansFehler'))===0);
          await click('Gans prüfen');await phase('Ausruestung');
        }else{
          await click(label+' lernen');await phase('ZauberSchule');await click('Zauber prüfen');await wait(()=>get('ZauberMeldung').startsWith('Prüfe'));
          if(kind===2)editNumber('09 Schild Blau','operator_gt','OPERAND2',2,1);
          else editNumber('10 Stab Blau','control_repeat','TIMES',2,3);
          await click('Zauber prüfen');await wait(()=>get('ZauberMeldung').startsWith('Gelernt'));
          await click('Zauber zurück');await phase('AusruestungMagie');
        }
        assert.equal(Number(get(skill)[0]),1);
      }
      if(Number(get('Ausgeruestet')[0])!==kind){await click(label+' wechseln');await wait(()=>Number(get('Ausgeruestet')[0])===kind)}
      if(kind!==1){await click('Magie zurück');await phase('Ausruestung')}
      await click('Ausrüstung zurück');await phase('Heldenwerkstatt');await click('Heldenwerkstatt zurück');await phase('Karte');
      assert.equal(Number(get('Funken')[0]),wallet-(has?0:price));assert.equal(Number(get('Zug')),turn);
      preparations.push({round:Number(get('Runde')),choice,bought:!has,learned:!learned});
    };
    const prepareProbeGuard=async()=>{
      if(!probe||probe.guard==='none'||(probe.guard==='home'&&placedHomeGuard))return;
      const enemy=Number(get('Ort')[1]);
      const near=Array.from({length:28},(_,j)=>j+3).filter(n=>Number(get('Besitz')[n-1])===1&&Number(get('GeistArtAmOrt')[n-1])===0&&(probe.guard==='front'?Number(get('Kartendistanzen')[(enemy-1)*30+n-1])<=3:adjacent(1,n)));
      if(!near.length)return;
      const dist=n=>Number(get('Kartendistanzen')[(enemy-1)*30+n-1]);
      const site=near.sort((a,b)=>dist(a)-dist(b)||a-b)[0],turn=Number(get('Zug')),wallet=Number(get('Funken')[0]);
      await click('Geistschmiede');await phase('Schmiede');
      await click('Schmiede weiter');await phase('GeistProbe');await wait(()=>Number(get('GeistTestFalsch'))===1);
      await click('Geist Antwort '+Number(get('GeistRichtig')));await wait(()=>Number(get('GeistTestRichtig'))===1);
      await click('Geist stationieren');await phase('GeistPlatz');await click(dest(site));await phase('Karte');
      assert.equal(Number(get('GeistArtAmOrt')[site-1]),1);
      assert.equal(Number(get('Zug')),turn);assert.equal(Number(get('Funken')[0]),wallet);
      placedHomeGuard=true;preparations.push({round:Number(get('Runde')),guard:site});
    };
    for(let i=0;i<(probe?probe.limit+1:16)&&get('Phase')!=='Ende';i++){
      if(probe){await prepareProbeGear();await prepareProbeGuard()}
      const legal=get('Eltern').map((parent,i)=>Number(parent)>0?i+1:0).filter(Boolean);
      assert(legal.length>0,'No legal target while game still active');
      const target=probe?strategyTarget(get,legal,probe.policy,trace):legal.includes(2)?2:legal.find(n=>Number(get('Besitz')[n-1])===0)||legal.find(n=>Number(get('Besitz')[n-1])===2)||legal[0];
      if(probe)trace.push({round:Number(get('Runde')),blue:Number(get('Blau')),red:Number(get('Rot')),target,owner:target?Number(get('Besitz')[target-1]):null,encounter:Number(get('Ort')[1])===target,wallet:get('Funken').map(Number),gear:get('Ausgeruestet').map(Number),positions:get('Ort').map(Number)});
      if(target===0){
        const before=Number(get('Zug'));await click('Passen');
        await waitWithDuels(()=>get('Phase')==='Ende'||(get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Zug'))>before));
        if(get('Phase')==='Karte')assertMap();
        continue;
      }
      const own=Number(get('Besitz')[target-1])===1;
      const before=Number(get('Zug'));
      const encounter=!Number(get('Schulmission'))&&Number(get('Ort')[1])===target;
      await click(dest(target));
      let won=true;
      if(encounter){
        await phase('DuellPlan');await planDuel(['adaptive','defend','counter'].includes(probe?.policy)?publicDuelPlan(get):[2,2,3,1,1]);await phase('DuellErgebnis');
        won=Number(get('DuellSieger'))===1;recordProbeDuel();await click('Duell weiter');
      }
      if(!own&&won){
        if(!encounter){await phase('Brief');await click('Herausforderung beginnen')}
        await solveScene();await solveSpirit();assert.equal(Number(get('Besitz')[target-1]),1);
        await click('Nächster Zug');
      }
      await waitWithDuels(()=>get('Phase')==='Ende'||(get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Zug'))>before));
      if(get('Phase')==='Karte')assertMap();
    }
    await phase('Ende');assert([1,2,3].includes(Number(get('Sieg'))));
    if(probe)console.log('BALANCE_RESULT '+JSON.stringify({...probe,gearPolicy:probe.gear,guardPolicy:probe.guard,winner:Number(get('Sieg')),round:Number(get('Runde')),blue:Number(get('Blau')),red:Number(get('Rot')),wallet:get('Funken').map(Number),positions:get('Ort').map(Number),owners:get('Besitz').map(Number),gear:get('Ausgeruestet').map(Number),ownedBoots:get('Stiefel').map(Number),ownedShield:get('Schild').map(Number),ownedStaff:get('Stab').map(Number),guards:get('GeistArtAmOrt').map(Number),preparations,duelOutcomes,trace}));
  }
  console.log('PASS',hotseat?'Hotseat complete including native route edit':'Solo complete');
 } finally {vm.stopAll();vm.quit()}
}
const scenarios={'strategy-probe':()=>game(false,'strategy-probe'),'public-gear':()=>game(false,'public-gear'),'public-gear-hotseat':()=>game(true,'public-gear-hotseat'),magic:()=>game(true,'magic'),'staff-benefit':()=>game(false,'staff-benefit'),'duell-code':()=>game(true,'duell-code'),'runenbogen':()=>game(true,'runenbogen'),'runenbogen-blocked':()=>game(true,'runenbogen-blocked'),'bot-magic-shield':()=>game(false,'bot-magic-shield'),'bot-magic-staff':()=>game(false,'bot-magic-staff'),'bot-magic-bad':()=>game(false,'bot-magic-bad'),'duel-balance':()=>game(false,'duel-balance'),duel:()=>game(true,'duel'),'duel-solo':()=>game(false,'duel-solo'),'goose-timeout':()=>game(true,'goose-timeout'),transport:()=>game(true,'transport'),economy:()=>game(true,'economy'),'economy-solo':()=>game(false,'economy-solo'),'heldenwerkstatt':()=>game(true,'heldenwerkstatt'),'heldenwerkstatt-solo':()=>game(false,'heldenwerkstatt'),'repair-catalog':()=>game(false,'repair-catalog'),'repair-v2':()=>game(false,'repair-v2'),opponent:()=>game(false,'opponent'),hotseat:()=>game(true),solo:()=>game(false),school:()=>game(false,true),'forge-timeout':()=>game(true,'forge-timeout'),guard:()=>game(true,'guard'),humor:()=>game(true,'humor'),step:()=>game(true,'step'),logical:()=>game(true,'logical'),flower:()=>game(true,'flower'),entgeisterung:()=>game(false,'entgeisterung'),mustergeist:()=>game(false,'mustergeist'),'repair-muffin':()=>game(false,'repair-muffin'),'repair-goose':()=>game(false,'repair-goose'),'repair-runes':()=>game(false,'repair-runes')};
(async()=>{for(const scenario of process.argv.length>2?process.argv.slice(2):Object.keys(scenarios).filter(x=>x!=='strategy-probe')){assert(scenarios[scenario],'Unknown scenario: '+scenario);await scenarios[scenario]()}})().catch(e=>{console.error(e);process.exit(1)});