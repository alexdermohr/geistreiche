const wordBridge=require("./tools/wordbridge_test.cjs");
// Real native Scratch VM smoke tests, not just JSON validation.
const fs=require('fs'),assert=require('assert/strict');
const execFile=require('node:util').promisify(require('node:child_process').execFile);
const pythonJson=async(source,...args)=>JSON.parse((await execFile('python3',['-c',source,...args],{cwd:__dirname,encoding:'utf8'})).stdout);
const logicalSolutions=taskCount=>pythonJson(
  'import json,sys;from logicals import PUZZLES,REPLACEMENTS,validate;from korrumpierung import REPAIR_LOGICALS;ps=PUZZLES+REPAIR_LOGICALS;start=int(sys.argv[1])-len(ps)+1;print(json.dumps({**{start+i:validate(p)[0] for i,p in enumerate(ps)},**{k:validate(p)[0] for k,p in REPLACEMENTS.items()}}))',
  String(taskCount));
// Clone groups share one sprite; each member is identified by its local number.
const MEMBER_GROUPS=[[/^Burgrune (\d+)$/,'Burgrunen','Runennummer',0],[/^Logik Karte (\d+)$/,'Logik Karten','Kartennr',0],[/^Duellbefehl (\d+)$/,'Duellbefehle','Schritt',0],
  [/^Duellrückblick Blau (\d+)$/,'Duellrückblick','Feld',0],[/^Duellrückblick Rot (\d+)$/,'Duellrückblick','Feld',5],[/^Wortzeichen (\d+)$/,'Wortzeichen','Zeichen',0],[/^Muffinportion (\d+)$/,'Muffinportionen','Portionsnr',0],[/^Muffinduell Korbbesitz (\d+)$/,'Muffinduell Korbbesitz','Korbnr',0],
  [/^Geist Antwort (\d+)$/,'Geist Antworten','Antwortnr',0],[/^Ungeist Testzahl (\d+)$/,'Ungeist Testzahlen','Testzahlnr',0],[/^Blütenblatt ([1-6])$/,'Blütenblätter','Blattnr',0],
  [/^Gansenduell Feld (\d+)$/,'Gansenduell Felder','Feldnr',0],[/^Gansenduell Gans (\d+)$/,'Gansenduell Gänse','Gansnr',0],[/^Gansenduell Brief (\d+)$/,'Gansenduell Briefe','Briefnr',0],
  [/^Mengen Behälter (\d+)$/,'Mengen Behälter','Behälternr',0],[/^Zahlenduell Tafel (\d+)$/,'Zahlenduell Tafeln','Tafelnr',0],
  [/^Wortduell Teil (\d+)$/,'Wortduell Teile','Teilnr',0],[/^Naturduell Feld (\d+)$/,'Naturduell Felder','Beetnr',0]];
const memberNumber=(t,local)=>Number(Object.values(t.variables).find(v=>v.name===local)?.value);
const findTarget=(rt,n)=>{
  for(const [re,sprite,local,off] of MEMBER_GROUPS){const m=re.exec(n);
    if(m)return rt.targets.find(t=>t.sprite.name===sprite&&memberNumber(t,local)===Number(m[1])+off)}
  return rt.targets.find(t=>t.getName()===n);
};
// Optional reproducible strategy experiment; not part of the ordinary CI suite.
const probe=process.argv.includes('strategy-probe')?{
  policy:process.env.BALANCE_POLICY||'adaptive',limit:Number(process.env.BALANCE_LIMIT||16),seed:Number(process.env.BALANCE_SEED||431),
  level:Number(process.env.BALANCE_LEVEL||3),
  gear:process.env.BALANCE_GEAR||'none',guard:process.env.BALANCE_GUARD||'none'
}:null;
if(probe){
  assert.deepEqual(process.argv.slice(2),['strategy-probe'],'Run strategy-probe on its own');
  assert(['rush','expand','intercept','adaptive','defend','counter'].includes(probe.policy));
  assert([16,24,32].includes(probe.limit));
  assert([1,2,3,4].includes(probe.level));
  assert(['none','shield','staff','mixed'].includes(probe.gear));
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
// Curses of the current public arena; synchronised from the native list before each oracle use.
let arenaCurses=[2,14];
const syncArena=get=>{arenaCurses=get('DuellFluchFeld').map(Number).filter(Boolean)};
const arenaMove=(p,d,shield=false)=>{const [dx,dy]=[[0,-1],[1,0],[0,1],[-1,0],[0,0]][d-1],x=(p-1)%5+dx,y=Math.floor((p-1)/5)+dy,q=5*y+x+1;return x>=0&&x<5&&y>=0&&y<3&&(shield||!arenaCurses.includes(q))?q:p};
const bowPairs=[1,2,3,4].flatMap(a=>[1,2,3,4].filter(b=>Math.abs(a-b)!==2).map(b=>[a,b]));
const bowCode=(a,b)=>14+4*(a-1)+b-1;
const bowPlans=all=>all.flatMap(a=>a.flatMap((d,i)=>i>0&&d===5&&a[i-1]===5?bowPairs.map(([f,g])=>a.map((v,j)=>j===i?bowCode(f,g):v)):[]));
const arenaMovePlan=(p,d,previous)=>{if(d>=14){const a=1+Math.floor((d-14)/4),b=1+(d-14)%4;if(previous!==5||!bowPairs.some(([f,g])=>a===f&&b===g))return [p,0];const m=arenaMove(p,a),z=arenaMove(m,b);return [p,m!==p&&z!==m?z:0]}const staff=d>9,u=arenaMove(p,d>5?d-(staff?9:5):d,d>5&&!staff);return staff?[p,u]:[u,0]};
const arenaScore=(a,b)=>{let x=6,y=10,s=0,t=0;const runes=new Set([3,8,13]);for(let i=0;i<5;i++){const [u,z]=arenaMovePlan(x,a[i],a[i-1]),[v,w]=arenaMovePlan(y,b[i],b[i-1]);if(u!==v&&!(u===y&&v===x)){x=u;y=v}if(runes.delete(x))s++;if(runes.delete(y))t++;if(z!==w){if(runes.delete(z))s++;if(runes.delete(w))t++}}return s-t};
// Antibald's public route distribution for the current arena, role and level
// (native lists DuellBank*), never the already locked hidden DuellPlanRot.
function publicBotRoutes(get){
  const role=Number(get('DuellAngreifer')),level=Math.min(3,Number(get('GegnerStufe')));
  const gear=Number(get('Ausgeruestet')[1]);
  const usable=level===3&&(gear===2||gear===3)&&Number(get(gear===2?'Schutzmagie':'Runenmagie')[1])===1;
  // Nine public banks; 6-9 are the hard banks with Antibald's own learned spell.
  const key=(usable?5+(role-1)*2+gear-1:level===1?1:level===2?1+role:3+role);
  const bank=get('DuellBank').map(Number),start=Number(get('DuellBankStart')[key-1]),n=Number(get('DuellBankAnzahl')[key-1]);
  return Array.from({length:n},(_,i)=>({plan:bank.slice(start-1+5*i,start+4+5*i),weight:1/n}));
}
// Synthetic analytical opponent of the bot (strategy probe only).
function publicDuelPlan(get){
  syncArena(get);
  const role=Number(get('DuellAngreifer')),routes=publicBotRoutes(get);
  const all=ordinaryPlans(),ownGear=Number(get('Ausgeruestet')[0]);
  const ownMagic=(ownGear===2||ownGear===3)&&Number(get(ownGear===2?'Schutzmagie':'Runenmagie')[0])===1;
  let best=null,value=-Infinity;
  for(const plan of ownMagic?magicPlans(all,ownGear===2?5:9):all){
    const scores=routes.map(r=>[arenaScore(plan,r.plan),r.weight]);
    const v=100*scores.filter(([x])=>x>=(role===1?1:0)).reduce((a,[,w])=>a+w,0)+scores.reduce((a,[x,w])=>a+x*w,0)-(plan.some(d=>d>5)?0.01:0);
    if(v>value){best=plan;value=v}
  }
  return best;
}
// Functional tests only: steer deterministically against the actual locked
// bot plan. Never used by the strategy probe or by anything in the game.
function beatPlan(get){
  syncArena(get);
  const role=Number(get('DuellAngreifer')),bot=get('DuellPlanRot').map(Number);
  const plan=ordinaryPlans().find(a=>arenaScore(a,bot)>=(role===1?1:0));
  assert(plan,'An ordinary answer to the locked bot route exists');
  return plan;
}
// Independent public-state oracle for the stochastic Muffin-Duell.
// Signed physical slots: positive=offered, negative=reserve, zero=gone.
const MUFFIN_PORTIONS=[1,2,3,4,4,6];
const muffinMoves=(rest,por)=>{const m=[];for(let i=0;i<3;i++)for(const p of [...new Set(por.filter(x=>x>0))].sort((a,b)=>a-b))if(p<=rest[i])m.push([i,p]);return m};
const muffinApply=(rest,por,[i,p],slot)=>{const r=rest.slice(),v=por.slice();r[i]-=p;v[slot===undefined?v.indexOf(p):slot]=0;return [r,v,r[i]===0?1:0]};
const muffinPrune=(rest,por)=>por.map(x=>Math.abs(x)>Math.max(...rest)?0:x);
const muffinRefills=(rest,por)=>{
  const v=muffinPrune(rest,por),ids=v.map((x,j)=>x<0?j:-1).filter(j=>j>=0);
  if(v.filter(x=>x>0).length>=2||!ids.length)return [[v,1]];
  return ids.flatMap(j=>{const p=v.slice();p[j]=-p[j];return muffinRefills(rest,p).map(([q,w])=>[q,w/ids.length])});
};
const muffinLastRefill=(rest,por)=>{
  const v=muffinPrune(rest,por);
  while(v.filter(x=>x>0).length<2&&v.some(x=>x<0)){const j=v.findLastIndex(x=>x<0);v[j]=-v[j]}
  return v;
};
const muffinKey=(rest,por,diff,att)=>'M'+rest.slice().sort((a,b)=>a-b).join('')+
  [1,2,3,4,6].map(p=>por.filter(x=>x===p).length+3*por.filter(x=>x===-p).length).join('')+(diff+3)+Number(att);
const muffinMemo=new Map();
const muffinScore=(rest,por,diff,att,m)=>{
  const [r,v,pt]=muffinApply(rest,por,m);
  return muffinRefills(r,v).reduce((a,[q,w])=>a+w*muffinValue(r,q,diff+(att?pt:-pt),!att),0)
};
const muffinValue=(rest,por,diff,att)=>{
  const k=muffinKey(rest,por,diff,att);if(muffinMemo.has(k))return muffinMemo.get(k);
  const ms=muffinMoves(rest,por);
  const v=ms.length?(att?Math.max:Math.min)(...ms.map(m=>muffinScore(rest,por,diff,att,m))):Number(diff>0);
  muffinMemo.set(k,v);return v;
};
const muffinBest=(rest,por,diff,att)=>{
  let best=null,value=att?-Infinity:Infinity;
  for(const m of muffinMoves(rest,por)){const x=muffinScore(rest,por,diff,att,m);if(att?x>value:x<value){value=x;best=m}}
  return best;
};
// Independent public flight oracle: enumerate paths on the 5x3 board.
const GANS_ROCKS=[[0,0],[4,2]],GANS_LETTERS=[[1,0],[3,2],[2,1]];
const GANS_DIRS=[[0,-1],[1,0],[0,1],[-1,0]],GANS_HOME=[[0,1],[4,1]];
const gansEq=(a,b)=>a[0]===b[0]&&a[1]===b[1];
const gansField=([x,y])=>1+x+5*y;
const gansCoord=n=>[(n-1)%5,Math.floor((n-1)/5)];
const gansFree=(side,[x,y])=>x>=0&&x<5&&y>=0&&y<3&&!GANS_ROCKS.some(p=>gansEq(p,[x,y]))&&!gansEq(GANS_HOME[2-side],[x,y]);
const gansStep=(pos,d)=>[pos[0]+d[0],pos[1]+d[1]];
const gansMoves=(pos,side,wind)=>{
  const out=[gansField(pos[side-1])];
  for(const d of GANS_DIRS){
    let t=pos[side-1];
    for(let i=0;i<wind;i++){
      t=gansStep(t,d);
      if(!gansFree(side,t)||gansEq(t,pos[2-side]))break;
      out.push(gansField(t));
    }
  }
  return out;
};
const gansApply=(pos,letters,side,wind,n)=>{
  assert(gansMoves(pos,side,wind).includes(n),'oracle legal field '+n);
  const p=pos.map(q=>q.slice()),l=letters.slice(),goal=gansCoord(n);
  const d=[Math.sign(goal[0]-p[side-1][0]),Math.sign(goal[1]-p[side-1][1])];
  while(!gansEq(p[side-1],goal)){
    const t=p[side-1]=gansStep(p[side-1],d);
    if(!l.includes(side)){const j=GANS_LETTERS.findIndex((q,k)=>l[k]===0&&gansEq(q,t));if(j>=0)l[j]=side}
    const c=l.indexOf(side);if(c>=0&&gansEq(t,GANS_HOME[side-1]))l[c]=side+2;
  }
  return [p,l];
};
const gansDist=(side,from,goals)=>{const seen=new Set([from.join()]);let front=[from];for(let d=0;front.length;d++){if(front.some(c=>goals.some(g=>gansEq(g,c))))return d;const next=[];for(const c of front)for(const delta of GANS_DIRS){const t=gansStep(c,delta);if(gansFree(side,t)&&!seen.has(t.join())){seen.add(t.join());next.push(t)}}front=next}return 99};
const gansPts=(letters,side)=>letters.filter(x=>x===side+2).length;
const gansDone=letters=>Math.max(gansPts(letters,1),gansPts(letters,2))>=2;
const gansValueSide=(pos,letters,side)=>20*gansPts(letters,side)+(letters.includes(side)?10-gansDist(side,pos[side-1],[GANS_HOME[side-1]]):letters.includes(0)?-gansDist(side,pos[side-1],GANS_LETTERS.filter((_,k)=>letters[k]===0)):0);
const gansGreedy=(wind,pos,letters,side)=>{
  let best=gansField(pos[side-1]),value=-Infinity;
  for(const n of gansMoves(pos,side,wind)){
    const [p,l]=gansApply(pos,letters,side,wind,n),v=gansValueSide(p,l,side)-gansValueSide(p,l,3-side);
    if(v>value){best=n;value=v}
  }
  return best;
};
// Exact wind-tail winner counts, independently using the JS flight oracle.
// Only the test reads this solver; no generated policy is exposed to humans.
const gansMemo=new Map();
const gansWin=letters=>Number(gansPts(letters,1)>gansPts(letters,2));
const gansOptScore=(pos,letters,side,r,w,n)=>{
  const [p,l]=gansApply(pos,letters,side,w,n);
  if(side===1)return gansOpt(p,l,2,r,w);
  if(r===1)return gansWin(l);
  return gansOpt(p,l,1,r-1,2)+gansOpt(p,l,1,r-1,3);
};
const gansOpt=(pos,letters,side,r,w)=>{
  if(gansDone(letters))return gansWin(letters)*2**(r-1);
  const key=pos.flat().join('')+letters.join('')+'|'+side+r+w;
  if(gansMemo.has(key))return gansMemo.get(key);
  const values=gansMoves(pos,side,w).map(n=>gansOptScore(pos,letters,side,r,w,n));
  const value=(side===1?Math.max:Math.min)(...values);gansMemo.set(key,value);return value;
};
const gansMirror=(pos,letters)=>[[[4-pos[1][0],2-pos[1][1]],[4-pos[0][0],2-pos[0][1]]],[letters[1],letters[0],letters[2]].map(n=>[0,2,1,4,3][n])];
// Development-only policies. Compare the public threat distance with the
// actual return route, including the native two-owned-edge travel rule.
// No advice or computed distance is exposed to the human player.
function defensiveTarget(get,legal,policy,trace){
  const [origin,enemy]=get('Ort').map(Number),owners=get('Besitz').map(Number);
  const dist=(a,b)=>Number(get('Kartendistanzen')[(a-1)*30+b-1]);
  const neighbors=n=>Array.from({length:30},(_,i)=>i+1).filter(k=>dist(n,k)===1);
  // Every side can use two uncontested owned edges; future captures can
  // open shortcuts, so this is a conservative lower bound.
  const enemyEdges=dist(enemy,1),enemyTurns=1+Math.ceil((enemyEdges-1)/2);
  const returnTurns=n=>{
    const mine=owners.slice();mine[n-1]=1;
    const visited=new Set([n]),queue=[[n,0]];
    for(let i=0;i<queue.length;i++){
      const [u,d]=queue[i];if(u===1)return d;
      const direct=neighbors(u),reachable=[...direct];
      for(const m of direct)if(mine[m-1]===1&&m!==enemy)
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
// Independent, exhaustive oracle for the cross rule. Gameplay itself
// never calls this solver.
const castleCrosses=[0x00b,0x017,0x026,0x059,0x0ba,0x134,0x0c8,0x1d0,0x1a0];
const castleSolutions=new Map();
for(let mask=0;mask<512;mask++){
  const steps=castleCrosses.flatMap((_,i)=>mask&(1<<i)?[i+1]:[]);
  const state=steps.reduce((n,i)=>n^castleCrosses[i-1],0);
  assert(!castleSolutions.has(state));
  castleSolutions.set(state,steps);
}
async function game(hotseat,school=false){
 const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 try{
  await vm.loadProject(fs.readFileSync(process.env.GEISTREICHE_SB3||__dirname+'/Geistreiche.sb3'));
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
  const siteDuelPhases=['MuffinDuell','GansenDuell','ZahlenDuell','WortDuell','NaturDuell'];
  const worldKinds=[1,1,2,5,4,5,4,3,6,2,4,2,3,4,4,4,5,2,5,3,5,6,3,3,5,5,2,3,6,2];
  assert.deepEqual(get('DuellOrtArt').map(Number),worldKinds,'Production routing covers all 30 sites');
  // These existing focused tests exercise the Bann rule implementation and
  // its magic/guard integration using the original artificial front map.
  // Never apply this fixture in a production-routing test or a campaign.
  const bannRuleFixture=['public-gear','magic','staff-benefit','duell-code','runenbogen','runenbogen-blocked',
    'bot-magic-shield','bot-magic-staff','bot-magic-bad','duel-balance','duel','duel-solo','arena',
    'own-works','own-works-more','guard'].includes(school);
  if(bannRuleFixture)vars.DuellOrtArt.value=worldKinds.map((k,i)=>i===2?2:i===7?3:1);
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
    const original=n=>rt.targets.find(t=>t.isOriginal&&t.getName()===n);
    const def=(t,name)=>Object.values(t.blocks._blocks).find(b=>b.opcode==='procedures_definition'&&t.blocks._blocks[b.inputs.custom_block.block].mutation.proccode===name);
    let serial=0;
    const node=(t,opcode,fields={},inputs={},mutation,shadow=false)=>{
      const id='authored-test-'+(++serial),b={id,opcode,fields,inputs,next:null,parent:null,topLevel:false,shadow};
      if(mutation)b.mutation=mutation;
      t.blocks.createBlock(b);
      for(const i of Object.values(inputs))if(i.block)t.blocks._blocks[i.block].parent=id;
      return id;
    };
    const field=(name,value)=>({[name]:{name,value:String(value)}});
    const number=(t,n)=>node(t,'math_number',field('NUM',n),{},undefined,true);
    const input=(name,block,shadow=null)=>({name,block,shadow});
    const text=(t,v)=>node(t,'text',field('TEXT',v),{},undefined,true);
    const call=(t,name,children)=>{
      const proto=t.blocks._blocks[def(t,name).inputs.custom_block.block],ids=JSON.parse(proto.mutation.argumentids);
      return node(t,'procedures_call',{},Object.fromEntries(ids.map((id,i)=>[id,input(id,children[i],null)])),
        {tagName:'mutation',children:[],proccode:name,argumentids:proto.mutation.argumentids,warp:proto.mutation.warp});
    };
    const attach=(t,root,ids)=>{
      assert(!root.next,'Work starts empty');
      let last=root;
      for(const id of ids){const n=t.blocks._blocks[id];last.next=id;n.parent=last.id;last=n}
      t.blocks.resetCache();
    };
  const wait=async(f,ms=12000)=>{let end=Date.now()+ms;while(Date.now()<end){if(f())return;await sleep(10)}throw Error('timeout '+get('Phase')+' actor='+get('Spieler')+' click='+get('Klick')+' action='+get('Aktion'))};
  const adjacent=(a,b)=>get('KanteA').some((x,i)=>(Number(x)===a&&Number(get('KanteB')[i])===b)||(Number(x)===b&&Number(get('KanteB')[i])===a));
  const movement=side=>{
    const [origin,enemy]=[Number(get('Ort')[side-1]),Number(get('Ort')[2-side])];
    const owners=get('Besitz').map(Number),gear=Number(get('Ausgeruestet')[side-1]);
    const free=n=>owners[n-1]===side&&n!==enemy;
    const needsWard=n=>Number(get('GegnerStufe'))===4&&side===1&&!Number(get('Hotseat'))&&owners[n-1]===2;
    const ward=n=>needsWard(n)&&
      ((gear===2&&Number(get('EigenerSchild')[0])===1&&Number(get('Schutzmagie')[0])===1)||
       (gear===3&&Number(get('EigenerStab')[0])===1&&Number(get('Runenmagie')[0])===1));
    const budget=gear===4?4:2;
    const cost=route=>route.reduce((sum,n)=>sum+(free(n)?1:2),0);
    const valid=route=>route.at(-1)!==origin&&route.slice(0,-1).every(n=>n!==enemy)&&
      ((route.slice(0,-1).every(free)&&cost(route)<=budget)||(route.length===2&&ward(route.at(-1))));
    return {origin,enemy,free,needsWard,ward,budget,valid};
  };
  const assertMap=()=>{
    const actor=Number(get('Spieler')),{origin,enemy,free,needsWard,ward,budget,valid}=movement(actor);
    assert.equal(Number(get('Startort')),origin);
    const parents=get('Eltern').map(Number);
    // Enumerate independent bounded routes and check the native parent chains.
    const lengths=Array(31).fill(Infinity);
    const visit=(path,rest)=>{
      for(let n=1;n<=30;n++){
        if(path.includes(n)||!adjacent(path.at(-1),n))continue;
        const remaining=rest-(free(n)?1:2);
        if(remaining>=0){
          lengths[n]=Math.min(lengths[n],path.length);
          if(free(n)&&remaining>0)visit([...path,n],remaining);
        }
      }
    };
    visit([origin],budget);
    for(let n=1;n<=30;n++)if(ward(n)){
      for(let m=1;m<=30;m++)if(m!==enemy&&adjacent(origin,m)&&adjacent(m,n))
        lengths[n]=Math.min(lengths[n],2);
    }
    parents.forEach((parent,i)=>{
      const n=i+1,len=lengths[n];
      if(!Number.isFinite(len)){
        assert.equal(parent,0,'Unreachable map site '+n);return;
      }
      if(needsWard(n)&&!ward(n)){
        assert(parent<0,'Locked map site '+n);return;
      }
      assert.equal(parent>0,Number.isFinite(len),'Reachable map site '+n);
      if(!parent)return;
      const route=[n];
      for(let at=parent;at!==origin;at=parents[at-1]){
        assert(at>0&&!route.includes(at),'Broken or cyclic parent chain at '+n);
        route.unshift(at);
      }
      assert.equal(route.length,len,'Shortest legal path to '+n);
      assert([origin,...route].slice(0,-1).every((m,j)=>adjacent(m,route[j])));
      assert(valid(route),'Budget or intermediate-site violation at '+n);
    });
  };
  const phase=async s=>{await wait(()=>get('Phase')===s);if(s==='Karte')assertMap()};
  const travelByTurn=new Map();
  const oldGlide=rt._primitives.motion_glidesecstoxy;
  rt._primitives.motion_glidesecstoxy=(args,u)=>{
    if(/^(08 Held |Antibald$)/.test(u.target.getName())&&get('Phase')==='Reise'){
      const side=Number(get('Spieler')),turn=Number(get('Zug')),origin=Number(get('Ort')[side-1]),route=get('Route').map(Number);
      assert(route.length>0&&route.length<=4,'Journey has up to four edges');
      const forward=[origin,...route.slice().reverse()];
      for(let j=1;j<forward.length;j++)assert(adjacent(forward[j-1],forward[j]),'Journey crossed a non-neighbor edge');
      assert(movement(side).valid(forward.slice(1)),'Journey must fit costs and intermediate-site rules');
      const prev=travelByTurn.get(turn);
      if(prev)assert.deepEqual(prev,[side,origin,...route],'Second movement in one turn');
      else travelByTurn.set(turn,[side,origin,...route]);
    }
    return oldGlide(args,u);
  };
  const rawClick=async n=>{let t=findTarget(rt,n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
  const startHero=async()=>{
    for(const side of Number(get('Hotseat'))?[1,2]:[1]){
      await wait(()=>get('Phase')==='Heldenstart'&&Number(get('Spieler'))===side&&findTarget(rt,'Heldenstart fertig').visible);
      const color=side===1?'Blau':'Rot',hero=findTarget(rt,'08 Held '+color);
      assert.equal(Number(get('Zug')),1);assert.equal(Number(get('Runde')),1);
      assert.equal(stage.getCostumes()[stage.currentCostume].name,Number(get('GegnerStufe'))===4?'Heldenstart Verhext':'Heldenstart '+color);
      assert(hero.visible&&!findTarget(rt,'Antibald').visible&&!findTarget(rt,'08 Held '+(side===1?'Rot':'Blau')).visible);
      assert(!findTarget(rt,'Passen').visible&&!findTarget(rt,'Ort 3 Muffinbank').visible);
      if(school==='held-start-jubel'){
        // A selected custom native costume, not a second map sprite.
        hero.getCostumes().push({...hero.getCostumes()[0],name:'Mein Held '+color});
        hero.setCostume(hero.getCostumes().length-1);
      }
      await rawClick('Heldenstart fertig');
    }
    await phase('Karte');assert.equal(Number(get('Spieler')),1);
  };
  const needsCheer=()=>get('Phase')==='Feedback'&&Number(get('Richtig'))===1&&Number(get('Ziel'))>2&&Number(get('JubelBereit')[Number(get('Spieler'))-1])===0;
  // Existing game regressions acknowledge the new mandatory editing scenes
  // through actual native clicks. The dedicated scenario below edits/tests them.
  const click=async n=>{
    if(n==='Nächster Zug'&&needsCheer()){
      await rawClick('Jubel gestalten');await phase('Jubelwerkstatt');await rawClick('Jubelwerkstatt fertig');return;
    }
    await rawClick(n);
    if(n==='Zwei Spieler'||/^Gegner (leicht|normal|schwer|verhext)$/.test(n)){
      await phase('Heldenstart');await startHero();
    }
  };
  const dest=i=>rt.targets.find(t=>t.getName().startsWith('Ort '+i+' ')).getName();
  const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.025)},u);
  // The VM caches opcode functions when the first block executes. Observe
  // the existing hero sizing primitive BEFORE the new first hero preview.
  const heroSizes=new Map(),originalHeroSize=rt._primitives.looks_setsizeto;
  if(school==='heldenwerkstatt')rt._primitives.looks_setsizeto=(args,u)=>{
    if(u.target.getName().startsWith('08 Held '))heroSizes.set(u.target.getName(),Number(args.SIZE));
    return originalHeroSize(args,u);
  };
  let botRuneGuess=1,botRuneRoll=100;
  if(school==='burgsieg-solo'){
    const random=rt._primitives.operator_random;
    rt._primitives.operator_random=(args,u)=>{
      if(get('Phase')==='Burgsiegel'&&Number(get('Spieler'))===2&&Number(args.FROM)===1){
        if(Number(args.TO)===3)return botRuneGuess;
        if(Number(args.TO)===100)return botRuneRoll;
      }
      return random(args,u);
    };
  }
  vm.setTurboMode(true);vm.start();vm.greenFlag();await phase('Modus');await click(hotseat?'Zwei Spieler':'Einzelspieler');
  if(!hotseat){await phase('Gegnerwahl');await click(probe?['Gegner leicht','Gegner normal','Gegner schwer','Gegner verhext'][probe.level-1]:school==='verhext'?'Gegner verhext':'Gegner leicht')}
  await phase('Karte');
  assert.equal(Number(get('Spieler')),1);
  const runeState=()=>Number(get('BurgRunen'));
  const checkCastleBefore=(castle,side)=>{
    assert.equal(Number(get('Besitz')[castle-1]),3-side);
    assert.equal(Number(get('Sieg')),0);
    assert.notEqual(Number(get('Ort')[side-1]),castle);
  };
  const solveCastle=async(castle,side)=>{
    await phase('Burgsiegel');
    const steps=castleSolutions.get(runeState());assert(steps?.length>0);
    for(const n of steps){
      checkCastleBefore(castle,side);
      const next=runeState()^castleCrosses[n-1];
      await click('Burgrune '+n);
      await wait(()=>runeState()===next);
    }
    await phase('Burgbruch');
    checkCastleBefore(castle,side);
    await phase('Ende');
    assert.equal(runeState(),0);
    assert.equal(Number(get('Besitz')[castle-1]),side);
    assert.equal(Number(get('Ort')[side-1]),castle);
    assert.equal(Number(get('Sieg')),side);
    await wait(()=>findTarget(rt,side===1?'08 Held Blau':hotseat?'08 Held Rot':'Antibald').visible);
  };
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
      const cursed=Number(get('Aufgabe'))===60||(!Number(get('Hotseat'))&&Number(get('Besitz')[Number(get('Ziel'))-1])===2);
      const row=cursed?2:0;
      for(const [name,x,y] of [[cursed?'Süden':'Norden',0,row],['Osten',1,row],['Osten',2,row],['Osten',3,row],['Osten',4,row],[cursed?'Norden':'Süden',4,1]]){
        await click('Gans '+name);await wait(()=>Number(get('GansX'))===x&&Number(get('GansY'))===y);
      }
      await click('Gans prüfen');
    }else if(get('Phase')==='Logical'){
      const solutions=await logicalSolutions(get('Loesung').length);
      const solution=solutions[Number(get('Aufgabe'))];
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
  if(school==='erklaerbaer'){
    // Explainer bear: native speech bubble, opened and turned by taps, closed after
    // the last page or a scene change; no game state changes, not shown to Antibald.
    const bear=findTarget(rt,'Erklärbär'),bubble=()=>String(bear.getCustomState('Scratch.looks')?.text??'');
    const rows=bear.lookupVariableByNameAndType('Erklärbär Texte','list').value;
    const pages=k=>{const i=rows.indexOf('#'+k);assert(i>=0,k);const out=[];for(let j=i+1;j<rows.length&&!rows[j].startsWith('#');j++)out.push(rows[j]);return out};
    const snapshot=()=>JSON.stringify(Object.values(stage.variables).map(v=>[v.name,v.value]));
    // Outside the start screen a bubble would swallow taps on what lies below:
    // the bear only hops on a scene change and speaks when tapped.
    assert(bear.visible);await sleep(100);assert.equal(bubble(),'','No automatic bubble on the map');
    await wait(()=>bear.x===-108&&bear.y===-133);
    const before=snapshot();
    rt.startHats('event_whenthisspriteclicked',null,bear);await wait(()=>bubble().startsWith(pages('Karte')[0]));
    const n=pages('Karte').length;assert(n>1&&bubble().endsWith('(1 von '+n+')'));
    for(let i=2;i<=n;i++){rt.startHats('event_whenthisspriteclicked',null,bear);await wait(()=>bubble().startsWith(pages('Karte')[i-1]))}
    rt.startHats('event_whenthisspriteclicked',null,bear);await wait(()=>bubble()==='');
    assert.equal(snapshot(),before,'Erklärbär changes no game state');
    await click('Geistschmiede');await phase('Schmiede');await sleep(100);assert.equal(bubble(),'');
    rt.startHats('event_whenthisspriteclicked',null,bear);await wait(()=>bubble().startsWith(pages('Schmiede')[0]));
    await click('Schmiede zurück');await phase('Karte');await sleep(100);
    assert(bear.visible);assert.equal(bubble(),'','Leaving a scene closes its bubble');
    rt.startHats('event_whenthisspriteclicked',null,bear);await wait(()=>bubble().startsWith(pages('Karte')[0]));
    await click('Passen');
    let botSeen=false,botHidden=false;
    await wait(()=>{if(Number(get('Spieler'))===2){botSeen=true;botHidden||=!bear.visible}
      return botSeen&&Number(get('Spieler'))===1&&get('Phase')==='Karte'},30000);
    assert(botHidden,'Bear hidden in Antibald\'s turn');
    await wait(()=>bear.visible);
    vm.greenFlag();await phase('Modus');await wait(()=>bear.visible&&bubble().startsWith(pages('Modus')[0]));
    console.log('PASS Erklärbär: greeting on the start screen only, no blocking bubble, tap opens, page turning, closing, quiet revisit, no game state, hidden during Antibald');return;
  }
  if(school==='held-start-jubel'){
    assert(hotseat);
    const blue=findTarget(rt,'08 Held Blau'),red=findTarget(rt,'08 Held Rot');
    const costume=t=>t.getCostumes()[t.currentCostume].name;
    assert.equal(costume(blue),'Mein Held Blau');assert.equal(costume(red),'Mein Held Rot');
    const said=[],say=rt._primitives.looks_say;
    rt._primitives.looks_say=(a,u)=>{if(a.MESSAGE&&[blue,red].includes(u.target))said.push([u.target.getName(),String(a.MESSAGE)]);return say(a,u)};
    const next=async()=>{await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    const editCheer=(hero,message,changeCostume=false)=>{
      const bs=hero.blocks._blocks;
      const d=Object.values(bs).find(x=>x.opcode==='procedures_definition'&&bs[x.inputs.custom_block.block].mutation.proccode==='Mein Jubel');
      assert(d);const first=bs[d.next];assert.equal(first.opcode,'looks_say');
      bs[first.inputs.MESSAGE.block].fields.TEXT.value=message;
      if(changeCostume){
        const id='native-cheer-costume-'+hero.id;
        hero.blocks.createBlock({id,opcode:'looks_nextcostume',inputs:{},fields:{},next:first.next,parent:first.id,topLevel:false,shadow:false});
        if(first.next)bs[first.next].parent=id;first.next=id;
      }
      hero.blocks.resetCache();return d;
    };
    const capture=async n=>{await click(dest(n));await solveScene();await solveSpirit();assert.equal(Number(get('Richtig')),1);assert.equal(Number(get('Besitz')[n-1]),Number(get('Spieler')))};
    // A real failed attack must not unlock or demand a celebration.
    await click(dest(4));await phase('Aufgabe');
    await click('Antwort '+(Number(get('Loesung')[Number(get('Aufgabe'))-1])%3+1));await phase('Feedback');
    await wait(()=>findTarget(rt,'Nächster Zug').visible);
    assert(!findTarget(rt,'Jubel gestalten').visible);assert.deepEqual(get('JubelBereit').map(Number),[0,0]);
    await click('Nächster Zug');await next();
    // Red gets its own first-success workshop; no effect on blue's state.
    await capture(9);await rawClick('Jubel gestalten');await phase('Jubelwerkstatt');
    assert.equal(Number(get('Spieler')),2);assert.equal(Number(get('Zug')),2);
    assert.equal(stage.getCostumes()[stage.currentCostume].name,'Jubelwerkstatt Rot');
    await wait(()=>red.visible&&!blue.visible);editCheer(red,'Rot hat es geschafft!',true);
    await rawClick('Jubelwerkstatt testen');await wait(()=>said.some(x=>x[0]==='08 Held Rot'&&x[1]==='Rot hat es geschafft!'));
    await wait(()=>costume(red)==='Reise'&&!rt.threads.some(t=>t.target===red&&rt.isActiveThread(t)));
    await rawClick('Jubelwerkstatt fertig');await next();assert.deepEqual(get('JubelBereit').map(Number),[0,1]);assert.equal(costume(red),'Mein Held Rot');
    // Blue's first actual conquest and its independently edited jubel.
    await capture(3);await rawClick('Jubel gestalten');await phase('Jubelwerkstatt');
    assert.equal(Number(get('Spieler')),1);assert.equal(Number(get('Zug')),3);
    await wait(()=>blue.visible&&!red.visible);
    const d=editCheer(blue,'Blauer Muffinjubel!',true);
    await rawClick('Jubelwerkstatt testen');await wait(()=>said.some(x=>x[0]==='08 Held Blau'&&x[1]==='Blauer Muffinjubel!'));
    await wait(()=>costume(blue)==='Reise'&&!rt.threads.some(t=>t.target===blue&&rt.isActiveThread(t)));
    // A nonterminating native jubel cannot trap the turn transition.
    const bs=blue.blocks._blocks,original=d.next,loop='native-cheer-forever';
    blue.blocks.createBlock({id:loop,opcode:'control_forever',inputs:{SUBSTACK:{name:'SUBSTACK',block:original,shadow:null}},fields:{},next:null,parent:d.id,topLevel:false,shadow:false});
    d.next=loop;bs[original].parent=loop;blue.blocks.resetCache();
    await rawClick('Jubelwerkstatt testen');await wait(()=>Number(get('Klick'))===0&&rt.threads.some(t=>t.target===blue&&rt.isActiveThread(t)&&t.stack.includes(loop)));
    await rawClick('Jubelwerkstatt fertig');await next();await wait(()=>!rt.threads.some(t=>t.target===blue&&t.status!==4));
    d.next=original;bs[original].parent=d.id;delete bs[loop];blue.blocks.resetCache();
    assert.deepEqual(get('JubelBereit').map(Number),[1,1]);assert.equal(costume(blue),'Mein Held Blau');
    await click('Passen');await next();
    const before=said.filter(x=>x[0]==='08 Held Blau'&&x[1]==='Blauer Muffinjubel!').length;
    await capture(5);
    await wait(()=>said.filter(x=>x[0]==='08 Held Blau'&&x[1]==='Blauer Muffinjubel!').length>before);
    await wait(()=>blue.visible&&costume(blue)==='Reise');
    assert.equal(get('Phase'),'Feedback');
    await wait(()=>findTarget(rt,'Nächster Zug').visible);assert(!findTarget(rt,'Jubel gestalten').visible);
    await click('Nächster Zug');await next();assert.equal(costume(blue),'Mein Held Blau');
    assert.equal(costume(red),'Mein Held Rot');assert.deepEqual(get('JubelBereit').map(Number),[1,1]);
    const saved=await vm.saveProjectSb3(),reloaded=new VM();reloaded.attachStorage(new Storage());
    try{await reloaded.loadProject(Buffer.isBuffer(saved)?saved:Buffer.from(await saved.arrayBuffer()));
      for(const [color,message] of [['Blau','Blauer Muffinjubel!'],['Rot','Rot hat es geschafft!']]){
        const t=findTarget(reloaded.runtime,'08 Held '+color);
        assert(t.getCostumes().some(c=>c.name==='Mein Held '+color));
        assert(Object.values(t.blocks._blocks).some(x=>x.opcode==='text'&&x.fields.TEXT.value===message));
      }
    }finally{reloaded.quit()}
    vm.greenFlag();await phase('Modus');assert.deepEqual(get('JubelBereit').map(Number),[0,0]);
    rt._primitives.looks_say=say;
    console.log('PASS native hero setup both colours, first conquest-only jubel, failure exclusion, per-player authored celebration, repeat playback, cancellation, costume and save/reopen');return;
  }
  // At Sonnenhain with sunny seed and the first easy reply, blue's 5,4,6 form a connected row; red takes 7,2, then passes.
  const begin=async(n)=>{await click(dest(n));await wait(()=>['Aufgabe','Muffins','Gans','Logical','DuellPlan',...siteDuelPhases].includes(get('Phase')));if(siteDuelPhases.includes(get('Phase'))){const repairNature=['entgeisterung','mustergeist'].includes(school)&&n===22;await playSiteDuel(repairNature?z=>{assert.equal(z.k,'NaturDuell');assert.equal(z.seed,1);return [0,6,4,5][z.r]}:undefined);assert.equal(Number(get('DuellSieger')),Number(get('DuellAngreifer')),'Tested capture must win its encounter')}else if(get('Phase')==='DuellPlan'){assert(!hotseat);await planDuel(['adaptive','defend','counter'].includes(probe?.policy)?publicDuelPlan(get):beatPlan(get));await phase('DuellErgebnis');assert.equal(Number(get('DuellSieger')),1);await click('Duell weiter')}};
  const refresh=async()=>{await click('Geistschmiede');await phase('Schmiede');await click('Schmiede zurück');await phase('Karte')};
  const actorRound=async(round)=>{await waitWithDuels(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Runde'))===round);assertMap()};
  const returnFromWork=async()=>{await click('Werk zurück');await phase('Schmiede');await click('Schmiede zurück');await phase('Karte')};
  const authorGear=(kind,color='Blau')=>{
    const t=original((kind===2?'Mein Schild ':'Mein Stab ')+color),d=def(t,kind===2?'Mein Schild %s':'Mein Stab %s');
    assert(!d.next,'New gear starts with an empty definition');
    const nums=[];
    if(kind===2){
      const arg=node(t,'argument_reporter_string_number',field('VALUE','Gefahr')),n=number(t,1);nums.push(n);
      const cmp=node(t,'operator_gt',{}, {OPERAND1:input('OPERAND1',arg),OPERAND2:input('OPERAND2',n,n)});
      attach(t,d,[call(t,'Schütze wenn %b',[cmp])]);
    }else{
      const rune=offset=>{const arg=node(t,'argument_reporter_string_number',field('VALUE','Start')),n=number(t,offset);nums.push(n);
        return call(t,'Rune %s',[node(t,'operator_add',{}, {NUM1:input('NUM1',arg),NUM2:input('NUM2',n,n)})])};
      attach(t,d,[2,4,6].map(rune));
    }
    return {t,nums,edit:(i,n)=>{t.blocks._blocks[nums[i]].fields.NUM.value=String(n);t.blocks.resetCache()}};
  };
  const equipOwnGear=async(kind)=>{
    const turn=Number(get('Zug'));
    await click('Geistschmiede');await phase('Schmiede');await click(kind===2?'Werk Gegenstand':'Werk Stab');await phase(kind===2?'WerkSchild':'WerkStab');
    await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===(kind===2?6:16));
    assert.equal(Number(get(kind===2?'EigenerSchild':'EigenerStab')[0]),1);
    assert.equal(Number(get('Ausgeruestet')[0]),kind);
    await returnFromWork();assert.equal(Number(get('Zug')),turn);
  };
  const openBoots=async()=>{
    await click('Geistschmiede');await phase('Schmiede');
    await click('Werk Stiefel');await phase('WerkStiefel');
  };
  const putOnBoots=async()=>{
    await openBoots();await click('Stiefel anlegen');
    await wait(()=>Number(get('WerkMeldung'))===23);await returnFromWork();
  };
  if(school==='verhext'){
    const initial=get('Besitz').map(Number);
    assert.equal(Number(get('GegnerStufe')),4);assert.equal(Number(get('Blau')),0);assert.equal(Number(get('Rot')),15);
    assert.equal(initial.slice(2).filter(n=>n===0).length,13);
    assert.deepEqual(initial.map((v,i)=>v===1?i+1:0).filter(Boolean),[1]);
    assert.deepEqual(initial.map((v,i)=>v===2&&i>1?i+1:0).filter(Boolean),[4,8,11,12,13,14,15,16,18,21,24,25,28,29,30]);
    const mapHint=()=>findTarget(rt,'Kartenhinweis').getCostumes()[findTarget(rt,'Kartenhinweis').currentCostume].name;
    await wait(()=>mapHint()==='MagieWerk');
    await wait(()=>findTarget(rt,dest(4)).getCostumes()[findTarget(rt,dest(4)).currentCostume].name==='2_3E');
    const beforeFirst=JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Versuche')]);
    await click(dest(4));await phase('MagieSchmiede');
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Versuche')]),beforeFirst);
    await click('Schmiede zurück');await phase('Karte');
    // Neutral sites still use their actual task, without a magic requirement.
    await click(dest(3));await phase('Muffins');await solveScene();await solveSpirit();
    assert.equal(Number(get('Besitz')[2]),1);
    // Reset the match, not its programs; isolate the frontier as a fixture.
    vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Einzelspieler');await phase('Gegnerwahl');await click('Gegner verhext');await phase('Karte');
    vars.Ort.value=[17,2];vars.Besitz.value[16]=1;await refresh();
    const snapshot=()=>JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde'),get('Versuche'),get('Expeditionen')]);
    const unchanged=snapshot();
    await click(dest(13));await phase('MagieSchmiede');
    assert.equal(snapshot(),unchanged);
    await click('Magie Stab bauen');await phase('WerkStab');await click('Werk zurück');await phase('MagieSchmiede');
    await click('Magie Schild bauen');await phase('WerkSchild');
    await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===5);
    assert.deepEqual(get('Ausgeruestet').map(Number),[0,0]);assert.equal(snapshot(),unchanged);
    const shield=authorGear(2);await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===9);
    await click('Werk einsetzen');await phase('Karte');assert.equal(Number(get('Ausgeruestet')[0]),2);assert.equal(snapshot(),unchanged);
    assert.equal(Number(get('Eltern')[13]),13,'Code expands ward reach via adjacent red intermediate');
    vars.Ort.value[1]=13;await refresh();
    assert.equal(Number(get('Eltern')[13]),0,'Even a valid spell cannot pass an opponent on the intermediate site');
    vars.Ort.value[1]=2;await refresh();assert.equal(snapshot(),unchanged);
    await wait(()=>mapHint()==='MagieBereit');
    // Stale verified equipment is not enough: run the current native program.
    shield.edit(0,2);await click(dest(13));await wait(()=>get('Phase')==='Karte'&&Number(get('MagieMeldung'))===2&&Number(get('WerkArt'))===0);
    assert.equal(snapshot(),unchanged);assert.equal(Number(get('ZauberEingabe')),2);assert.equal(Number(get('ZauberAntwort')),0);
    await wait(()=>mapHint()==='MagieFehler');
    shield.edit(0,1);await click(dest(14));await phase('Aufgabe');
    assert.deepEqual(travelByTurn.get(1),[1,17,14,13]);
    assert.equal(Number(get('ZauberEingabe')),2);assert.equal(Number(get('ZauberAntwort')),1);
    await solveScene();await solveSpirit();assert.equal(Number(get('Besitz')[13]),1);
    vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Einzelspieler');await phase('Gegnerwahl');await click('Gegner verhext');await phase('Karte');
    vars.Ort.value=[17,2];vars.Besitz.value[16]=1;await refresh();await equipOwnGear(2);
    await click(dest(13));await phase('Aufgabe');
    assert.equal(Number(get('ZauberEingabe')),2);assert.equal(Number(get('ZauberAntwort')),1);
    await solveScene();await solveSpirit();assert.equal(Number(get('Besitz')[12]),1);
    vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Einzelspieler');await phase('Gegnerwahl');await click('Gegner verhext');await phase('Karte');
    // Test a genuinely different live input for the enemy castle before any duel.
    vars.Ort.value=[9,2];vars.Besitz.value[8]=1;await refresh();
    const staff=authorGear(3);await equipOwnGear(3);
    const castleBefore=snapshot();
    staff.edit(2,7);await click(dest(2));await wait(()=>Number(get('MagieMeldung'))===2&&Number(get('WerkArt'))===0);
    assert.equal(get('Phase'),'Karte');assert.equal(snapshot(),castleBefore);assert.deepEqual(get('Folge').map(Number),[4,6,9]);
    staff.edit(2,6);await click(dest(2));await phase('DuellPlan');
    assert.equal(Number(get('ZauberEingabe')),2);assert.deepEqual(get('Folge').map(Number),[4,6,8]);
    assert.equal(Number(get('Besitz')[1]),2,'Breaking the ward does not win the encounter or castle');
    vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Einzelspieler');await phase('Gegnerwahl');await click('Gegner verhext');await phase('Karte');
    vars.Ort.value=[17,2];vars.Besitz.value[16]=1;await refresh();
    await equipOwnGear(3);await click(dest(13));await phase('Aufgabe');
    assert.equal(Number(get('Aufgabe')),163);assert.equal(Number(get('ZauberEingabe')),13);
    assert.deepEqual(get('Folge').map(Number),[15,17,19]);
    assert.equal(Number(get('Besitz')[12]),2,'Ward is not the task answer');
    // Reuse the same program in the actual +2 watch-change task, with no
    // extra training screen or answer selection.
    staff.edit(2,7);await click('Stab im Rätsel');await wait(()=>get('Hinweis')==='Mein Stab: Erzeuge drei Runen ab Start, jeweils +2.');
    assert.equal(get('Phase'),'Aufgabe');assert.equal(Number(get('Besitz')[12]),2);
    staff.edit(2,6);await click('Stab im Rätsel');await phase('Feedback');
    assert.deepEqual(get('Folge').map(Number),[8,10,12]);assert.equal(Number(get('Besitz')[12]),1);assert.equal(Number(get('Ort')[0]),13);
    // Even the best neutral-only distribution cannot unlock a castle.
    vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Einzelspieler');await phase('Gegnerwahl');await click('Gegner verhext');await phase('Karte');
    vars.Besitz.value=get('Besitz').map((v,i)=>i>1&&Number(v)===0?1:v);vars.Ort.value=[9,2];await refresh();
    assert.equal(Number(get('Blau')),13);assert.equal(Number(get('Rot')),15);
    const noCode=snapshot();
    await click(dest(2));await phase('MagieSchmiede');
    assert.equal(snapshot(),noCode);await click('Schmiede zurück');await phase('Karte');
    await click('Geistschmiede');await phase('Schmiede');await click('Werk Stiefel');await phase('WerkStiefel');
    await click('Stiefel anlegen');await wait(()=>Number(get('Ausgeruestet')[0])===4);await returnFromWork();
    await click(dest(2));await phase('MagieSchmiede');assert.equal(snapshot(),noCode);
    console.log('PASS Verhext: 0:15 start, 13 neutral sites, neutral capture, absent/empty/stale shield blocked, stale staff blocked before castle duel, live input 13, native task reuse, boots cannot unlock castle');return;
  }
  if(school==='staff-transfer'){
    // A compatible ordinary +2/every-second task is not a mandatory gear
    // check, even in a normal game. The child still chooses the second change.
    vars.Ort.value=[17,2];vars.Besitz.value[16]=1;await refresh();
    const off=Number(get('Aufgabenoffset')[12])-1,count=Number(get('Aufgabenzahl')[12]);
    const idx=get('Aufgabenpool').slice(off,off+count).map(Number).indexOf(21);assert(idx>=0);
    vars.Versuche.value[12]=idx;await click(dest(13));await phase('Aufgabe');assert.equal(Number(get('Aufgabe')),21);
    await click('Stab im Rätsel');await wait(()=>get('Hinweis')==='Mein Stab: Erzeuge drei Runen ab Start, jeweils +2.');
    assert.equal(Number(get('Besitz')[12]),0);
    authorGear(3);await click('Stab im Rätsel');
    await wait(()=>get('Hinweis')==='Dein Stab: 10, 12, 14. Bei welchem zweiten Wechsel blinkt die Lampe?');
    assert.deepEqual(get('Folge').map(Number),[10,12,14]);assert.equal(get('Phase'),'Aufgabe');
    assert.equal(Number(get('Ausgeruestet')[0]),0);
    await click('Antwort '+Number(get('Loesung')[20]));await phase('Feedback');assert.equal(Number(get('Besitz')[12]),1);
    console.log('PASS normal transfer: live +2 sequence supports every second watch change, no gear lock or duplicate answer');return;
  }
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
  const muffinState=()=>[get('MuffinDuellRest').map(Number),get('MuffinDuellPortionen').map(Number)];
  // The native routine updates the display last; wait for it before reading the turn.
  const muffinSettled=()=>wait(()=>{const a=Number(get('OrtsduellAnzeige')),solo=Number(get('Hotseat'))===0?4:0;
    return Number(get('MuffinDuellEnde'))===1?a===2+Number(get('DuellSieger'))+solo:a===Number(get('MuffinDuellAmZug'))+solo});
  const muffinUsed=()=>Number(get('MuffinDuellZuege'));
  const muffinDiff=()=> (Number(get('DuellBlauPunkte'))-Number(get('DuellRotPunkte')))*(Number(get('DuellAngreifer'))===1?1:-1);
  const muffinIsAttacker=()=>Number(get('MuffinDuellAmZug'))===Number(get('DuellAngreifer'));
  const muffinInvariant=()=>{
    const [r,p]=muffinState(),a=p.filter(x=>x>0),v=p.filter(x=>x<0);
    assert(a.length<=2);assert(v.length===0||a.length===2);
    assert(p.every(x=>Math.abs(x)<=Math.max(...r)));
    assert(muffinUsed()<=6);
    return [r,p];
  };
  // Taps one portion (first slot of that value unless a slot is given) and one basket.
  const muffinTap=async([i,p],slot)=>{
    const j=slot||get('MuffinDuellPortionen').map(Number).indexOf(p)+1;assert(j>0,'portion available');
    const used=muffinUsed();
    if(Number(get('MuffinDuellWahl'))!==j){await click('Muffinportion '+j);await wait(()=>Number(get('MuffinDuellWahl'))===j)}
    await click((Number(get('MengenBild'))===1?'Korb ':'Mengen Behälter ')+(i+1));await wait(()=>muffinUsed()>used);await muffinSettled();
  };
  // Plays the human side(s) until the Muffin-Duell is over; returns Antibald's observed moves.
  const playMuffin=async(choose)=>{
    const botMoves=[];
    while(true){
      await wait(()=>get('Phase')==='MuffinDuell'&&(Number(get('MuffinDuellEnde'))===1||Number(get('Hotseat'))===1||Number(get('MuffinDuellAmZug'))===1));await muffinSettled();
      if(Number(get('MuffinDuellEnde'))===1)break;
      const [rest,por]=muffinInvariant();await muffinTap(choose?choose(rest,por):muffinBest(rest,por,muffinDiff(),muffinIsAttacker()));
    }
    const [rest,por]=muffinState();assert.equal(muffinMoves(rest,por).length,0,'Duel ends only without legal move');
    const blue=Number(get('DuellBlauPunkte')),red=Number(get('DuellRotPunkte')),att=Number(get('DuellAngreifer'));
    assert.equal(blue,get('MuffinDuellBesitz').filter(x=>Number(x)===1).length);
    assert.equal(red,get('MuffinDuellBesitz').filter(x=>Number(x)===2).length);
    assert.equal(Number(get('DuellSieger')),blue>red?1:red>blue?2:3-att,'More baskets win, tie goes to the defender');
    return botMoves;
  };
  const gansState=()=>{const p=get('GansDuellPos').map(Number);return [Number(get('GansDuellWind')),[[p[0],p[1]],[p[2],p[3]]],get('GansDuellBriefe').map(Number)]};
  const gansSnapshot=()=>JSON.stringify([gansState(),get('GansDuellAmZug'),get('GansDuellRest'),get('DuellBlauPunkte'),get('DuellRotPunkte')]);
  const gansSettled=()=>wait(()=>{const a=Number(get('OrtsduellAnzeige')),solo=Number(get('Hotseat'))===0?4:0;
    return Number(get('GansDuellEnde'))===1?a===2+Number(get('DuellSieger'))+solo:a===Number(get('GansDuellAmZug'))+solo});
  const gansTap=async(n,waitButton=false)=>{
    const [wind,pos,letters]=gansState(),side=Number(get('GansDuellAmZug')),rest=Number(get('GansDuellRest'));
    assert(gansMoves(pos,side,wind).includes(n),'legal public flight');
    if(waitButton)assert.equal(n,gansField(pos[side-1]));
    await click(waitButton?'Gansenduell warten':'Gansenduell Feld '+n);
    await wait(()=>Number(get('GansDuellRest'))<rest);await gansSettled();
    // In solo the bot may already have replied. The dedicated solo test below
    // verifies both transitions using its exact settled post-state.
    if(Number(get('Hotseat'))===1){
      assert.equal(Number(get('GansDuellRest')),rest-1);
      const [p,l]=gansApply(pos,letters,side,wind,n),[,pos2,letters2]=gansState();
      assert.deepEqual([pos2,letters2],[p,l]);
      const distance=Math.abs(p[side-1][0]-pos[side-1][0])+Math.abs(p[side-1][1]-pos[side-1][1]);
      assert.equal(Number(get('GansDuellLetzter')),side*10+distance);
      assert.equal(Number(get('GansDuellAmZug')),3-side);
      if(side===Number(get('DuellAngreifer'))||Number(get('GansDuellEnde'))===1)assert.equal(Number(get('GansDuellWind')),wind);
    }
  };
  const gansBlocked=async fields=>{
    const [wind,pos]=gansState(),side=Number(get('GansDuellAmZug')),legal=gansMoves(pos,side,wind);
    for(const n of fields){
      assert(!legal.includes(n),'test field must be illegal');
      const before=gansSnapshot();vars.GansDuellMeldung.value='';
      await click('Gansenduell Feld '+n);await wait(()=>get('GansDuellMeldung')==='Dort kann die Gans nicht hin.');
      assert.equal(gansSnapshot(),before,'blocked flight changes nothing, even on an earlier intermediate field');
    }
    vars.GansDuellMeldung.value='';
  };
  const gansCheckEnd=()=>{
    const [,,letters]=gansState(),blue=Number(get('DuellBlauPunkte')),red=Number(get('DuellRotPunkte')),att=Number(get('DuellAngreifer'));
    assert(Number(get('GansDuellRest'))===0||gansDone(letters),'End at 14 actions or two deliveries');
    assert.equal(blue,gansPts(letters,1));assert.equal(red,gansPts(letters,2));
    assert.equal(Number(get('DuellSieger')),blue>red?1:red>blue?2:3-att,'More letters win; defender tie');
  };
  const playGans=async(choose)=>{
    while(true){
      await wait(()=>get('Phase')==='GansenDuell'&&(Number(get('GansDuellEnde'))===1||Number(get('Hotseat'))===1||Number(get('GansDuellAmZug'))===1));await gansSettled();
      if(Number(get('GansDuellEnde'))===1)break;
      const [wind,pos,letters]=gansState(),side=Number(get('GansDuellAmZug'));
      await gansTap((choose||gansGreedy)(wind,pos,letters,side));
    }
    gansCheckEnd();
  };
  const bit=(m,i)=>!!(m&(1<<(i-1)));
  const numberMove=(x,i)=>{const y=[0,x+1,x-1,x+3,x*2,x%2===0?x/2:0][i];return Number.isInteger(y)&&y>=1&&y<=30&&y!==x?y:null};
  const miniPublic=()=>{
    const k=get('Phase'),a=Number(get('DuellAngreifer')),side=Number(get('MiniAmZug')),r=Number(get('MiniRunde'));
    const points=[Number(get('DuellBlauPunkte')),Number(get('DuellRotPunkte'))];
    const z={k,a,side,r,points,used:Number(get('MiniZuege'))};
    if(k==='ZahlenDuell')Object.assign(z,{x:Number(get('ZahlWert')),t:Number(get('ZahlRest')),goals:[Number(get('ZahlZielBlau')),Number(get('ZahlZielRot'))],layout:Number(get('ZahlLage'))});
    if(k==='WortDuell')Object.assign(z,wordBridge.state(get));
    if(k==='NaturDuell')Object.assign(z,{terrain:Number(get('NaturSonne')),seed:Number(get('NaturSaat')),masks:[Number(get('NaturBlau')),Number(get('NaturRot'))],layout:Number(get('DuellVariante'))});
    return z;
  };
  const wordLegal=wordBridge.legal;
  const natureLegal=z=>{
    const a=Array.from({length:9},(_,i)=>i+1).filter(i=>Number(bit(z.terrain,i))===z.seed&&!bit(z.masks[0]|z.masks[1],i));
    return a.length?a:[10];
  };
  const miniLegal=z=>z.k==='ZahlenDuell'?Array.from({length:5},(_,i)=>i+1).filter(i=>numberMove(z.x,i)!==null):
    z.k==='WortDuell'?wordLegal(z):natureLegal(z);
  const gardenScore=m=>{let s=0;for(let i=1;i<=9;i++)if(bit(m,i)){s++;for(let j=i+1;j<=9;j++)if(bit(m,j)&&Math.abs(Math.floor((i-1)/3)-Math.floor((j-1)/3))+Math.abs((i-1)%3-(j-1)%3)===1)s++}return s};
  const miniExpected=(z,m)=>{
    assert(miniLegal(z).includes(m),'Independent legal action');
    if(z.k==='WortDuell')return wordBridge.transition(z,m);
    const points=z.points.slice(),other=3-z.side;
    let winner=0,x=z.x,t=z.t,l=z.l,q=z.q,masks=z.masks?.slice(),r=z.r,next=other,reset=false,ended=false;
    if(z.k==='ZahlenDuell'){
      x=numberMove(x,m);t--;
      if(x===z.goals[z.side-1])winner=z.side;
      else if(t===0){const d=z.goals.map(g=>Math.abs(x-g));winner=d[0]===d[1]?3-z.a:d[0]<d[1]?1:2}
    }else{
      if(m<10)masks[z.side-1]|=1<<(m-1);
      points[z.side-1]=gardenScore(masks[z.side-1]);
      if(other===z.a){r--;ended=r===0}
    }
    if(winner){points[winner-1]++;r--;ended=r===0||points.some(x=>x>=2);reset=!ended;next=ended?z.side:z.a}
    return {points,x,t,l,q,masks,r,next,reset,ended};
  };
  const miniSettled=()=>wait(()=>{
    const a=Number(get('OrtsduellAnzeige')),solo=hotseat?0:4;
    return Number(get('MiniEnde'))===1?a===2+Number(get('DuellSieger'))+solo:
      ![6,7].includes(Number(get('MiniMeldung')))&&a===Number(get('MiniAmZug'))+solo;
  });
  const miniTap=async(z,m)=>{
    if(z.k==='ZahlenDuell')await click('Zahlenzug '+m);
    else if(z.k==='WortDuell'){
      const [l,r]=wordBridge.edges[m-1];
      await click('Wortduell Teil '+l);await wait(()=>Number(get('WortWahl'))===l);
      await click('Wortduell Teil '+r);
    }else await click(m===10?'Natur passen':'Naturduell Feld '+m);
  };
  const assertMiniTransition=(z,m)=>{
    const exp=miniExpected(z,m),after=miniPublic();
    assert.equal(after.used,z.used+1);
    assert.deepEqual(after.points,exp.points);assert.equal(after.r,exp.r);
    assert.equal(Number(get('MiniEnde')),Number(exp.ended));
    if(!exp.ended)assert.equal(after.side,exp.next);
    if(z.k==='ZahlenDuell'&&!exp.reset){assert.equal(after.x,exp.x);assert.equal(after.t,exp.t)}
    if(z.k==='WortDuell'){assert.equal(after.wa,exp.wa);assert.equal(after.wd,exp.wd)}
    if(z.k==='NaturDuell'){
      assert.deepEqual(after.masks,exp.masks);
      if(z.side===z.a||exp.ended)assert.equal(after.seed,z.seed);
    }
    if(exp.reset){
      assert.equal(after.side,z.a);
      if(z.k==='ZahlenDuell')assert.equal(after.t,4);
    }
  };
  const checkMini=async(z,m)=>{
    await miniTap(z,m);
    await wait(()=>Number(get('MiniZuege'))>z.used);await miniSettled();
    if(hotseat)assertMiniTransition(z,m);
  };
  const playMini=async(choose)=>{
    while(!Number(get('MiniEnde'))){
      await wait(()=>Number(get('MiniEnde'))===1||hotseat||Number(get('MiniAmZug'))===1);
      await miniSettled();if(Number(get('MiniEnde')))break;
      assert(hotseat||Number(get('MiniAmZug'))===1);
      const z=miniPublic(),legal=miniLegal(z);assert(legal.length);
      const value=m=>{
        if(z.k==='ZahlenDuell')return -Math.abs(numberMove(z.x,m)-z.goals[z.side-1]);
        if(z.k==='NaturDuell')return m===10?0:gardenScore(z.masks[z.side-1]|1<<(m-1));
        return 0;
      };
      const m=choose?choose(z):legal.slice().sort((a,b)=>value(b)-value(a)||a-b)[0];
      assert(legal.includes(m));await checkMini(z,m);
      assert(Number(get('MiniZuege'))<=12);
    }
    const p=[Number(get('DuellBlauPunkte')),Number(get('DuellRotPunkte'))];
    assert.equal(Number(get('DuellSieger')),p[0]===p[1]?3-Number(get('DuellAngreifer')):p[0]>p[1]?1:2);
  };
  // Plays whichever site-bound duel is open and continues after it.
  const playSiteDuel=async(choose)=>{
    const kind=get('Phase');
    if(kind==='MuffinDuell')await playMuffin();else if(kind==='GansenDuell')await playGans();else await playMini(choose);
    recordProbeDuel();await click(kind==='MuffinDuell'?'Muffinduell weiter':kind==='GansenDuell'?'Gansenduell weiter':'Ortskampf weiter');await wait(()=>get('Phase')!==kind);
  };
  const hotseatAttackerWins=async()=>{
    assert(hotseat);assert.equal(get('Phase'),'DuellPlan');
    const side=Number(get('DuellAngreifer'));
    // The attacker's route must fit this site's public arena; the defender waits.
    syncArena(get);const wait5=[5,5,5,5,5];
    await planDuel(side===1?ordinaryPlans().find(a=>arenaScore(a,wait5)>0):ordinaryPlans().find(r=>arenaScore(wait5,r)<0));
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
      await wait(()=>predicate()||['DuellPlan',...siteDuelPhases].includes(get('Phase')),25000);
      if(predicate())return;
      assert(!hotseat&&Number(get('DuellPlaner'))===1);
      if(siteDuelPhases.includes(get('Phase'))){await playSiteDuel();continue}
      await planDuel(probe?publicDuelPlan(get):beatPlan(get));await phase('DuellErgebnis');recordProbeDuel();await click('Duell weiter');
    }
  };
  const handover=async()=>{await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
  if(school==='burgsieg'){
    for(const side of [1,2]){
      if(side===2){
        vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Zwei Spieler');
        await click('Passen');await handover();
      }
      const castle=3-side,start=side===1?9:4;
      vars.Ort.value=side===1?[start,castle]:[castle,start];
      vars.Besitz.value[start-1]=side;
      // The eventual winner trails in sites. A duel with the defender at
      // home must lead to the separate seal before ownership changes.
      for(const n of [6,14,25])vars.Besitz.value[n-1]=castle;
      await refresh();
      if(side===1){authorGear(2);await equipOwnGear(2);await putOnBoots();}
      await click(dest(castle));await phase('DuellPlan');
      if(side===1){
        assert.deepEqual(get('Ausgeruestet').map(Number),[4,0]);
        assert.equal(Number(get('Schutzmagie')[0]),1);
        assert(!findTarget(rt,'Duell Schild').visible&&!findTarget(rt,'Duell Stab').visible);
      }
      assert.equal(Number(get('Besitz')[castle-1]),castle);
      await hotseatAttackerWins();await phase('Burgsiegel');
      assert.equal(stage.getCostumes()[stage.currentCostume].name,'Runensiegel '+get('Namen')[castle-1]);
      const initial=runeState(),turn=Number(get('Zug')),owners=get('Besitz').slice(),positions=get('Ort').slice();
      assert([2,3].includes(castleSolutions.get(initial).length));
      await click('Runensiegel Tipp');await wait(()=>Number(get('BurgTipp'))===1);
      assert.equal(runeState(),initial);
      // Exercise every native click from the same start, then invert it
      // again. No single exploratory click can solve a Hotseat pattern.
      for(let n=1;n<=9;n++){
        const expected=initial^castleCrosses[n-1];
        await click('Burgrune '+n);await wait(()=>runeState()===expected);
        await wait(()=>findTarget(rt,'Burgrune '+n).getCostumes()[findTarget(rt,'Burgrune '+n).currentCostume].name
          ==='Rune '+Number(Boolean(expected&(1<<(n-1))))+'1');
        checkCastleBefore(castle,side);
        if(n===1){
          await click('Runensiegel Tipp');await wait(()=>Number(get('BurgTipp'))===2);
          assert.equal(runeState(),expected);
          await click('Runensiegel Reset');
        }else await click('Burgrune '+n);
        await wait(()=>runeState()===initial);
      }
      assert.equal(Number(get('Zug')),turn);assert.deepEqual(get('Besitz'),owners);assert.deepEqual(get('Ort'),positions);
      await solveCastle(castle,side);
      assert.equal(stage.getCostumes()[stage.currentCostume].name,'Ende '+side);
      console.log('PASS actual Bann duel, runes, castle possession and win',side);
    }
    return;
  }
  if(school==='burgsieg-solo'){
    const start=async level=>{
      vm.greenFlag();travelByTurn.clear();await phase('Modus');
      assert.equal(runeState(),0);assert.equal(Number(get('BurgTipp')),0);
      assert(!rt.targets.some(t=>t.visible&&t.getName()==='Burgrunen'));
      await click('Einzelspieler');await phase('Gegnerwahl');
      await click(['Gegner leicht','Gegner normal','Gegner schwer','Gegner verhext'][level-1]);
    };
    for(let level=1;level<=4;level++){
      await start(level);
      vars.Ort.value=[9,4];vars.Besitz.value[8]=1;await refresh();
      const rotations=get('Versuche').slice();
      if(level===4){
        const before=JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde'),get('Versuche')]);
        await click(dest(2));await phase('MagieSchmiede');
        assert.equal(Number(get('MagieMeldung')),1);checkCastleBefore(2,1);
        assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde'),get('Versuche')]),before);
        await click('Magie Schild bauen');await phase('WerkSchild');
        await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===5);
        assert.equal(Number(get('Ausgeruestet')[0]),0);checkCastleBefore(2,1);
        const shield=authorGear(2);
        await click('Werk einsetzen');await phase('Karte');
        assert.equal(Number(get('Ausgeruestet')[0]),2);checkCastleBefore(2,1);
        assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde'),get('Versuche')]),before);
        // Danger 3 must run through the current native program.
        shield.edit(0,3);await click(dest(2));await wait(()=>Number(get('MagieMeldung'))===2&&Number(get('WerkArt'))===0);
        assert.equal(get('Phase'),'Karte');checkCastleBefore(2,1);
        shield.edit(0,1);
      }
      await click(dest(2));await phase('Burgsiegel');
      if(level===4){assert.equal(Number(get('ZauberEingabe')),3);assert.equal(Number(get('ZauberAntwort')),1)}
      assert.equal(stage.getCostumes()[stage.currentCostume].name,'Fluchwerk Krawallkamm');
      assert([level,level+1].includes(castleSolutions.get(runeState()).length));
      assert.deepEqual(get('Versuche'),rotations);
      await solveCastle(2,1);
      assert.equal(stage.getCostumes()[stage.currentCostume].name,'Ende Antibald 1');
      // Bot uses its real turn and shared native seal. First miss the
      // difficulty roll by one, then verify a successful roll.
      for(const win of [false,true]){
        await start(level);
        vars.Ort.value=[3,4];vars.Besitz.value[3]=2;await refresh();
        botRuneGuess=2;botRuneRoll=Math.min(3,level)*30-Number(win);
        await click('Passen');await phase('Burgsiegel');
        checkCastleBefore(1,2);
        assert([level,level+1].includes(castleSolutions.get(Number(get('BurgStart'))).length));
        if(win){
          await phase('Ende');
          assert.equal(Number(get('Sieg')),2);assert.equal(runeState(),0);
          assert.equal(Number(get('Besitz')[0]),2);assert.equal(Number(get('Ort')[1]),1);
        }else{
          await wait(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1);
          assert.equal(Number(get('Zug')),3);assert.equal(Number(get('Ort')[1]),4);
          checkCastleBefore(1,2);assert.equal(castleSolutions.get(runeState()).length,1);
        }
      }
      console.log('PASS Solo seal: human and opponent, success and failed bot budget, stage',level);
    }
    await start(2);
    vars.Ort.value=[3,4];vars.Besitz.value[3]=2;await refresh();
    botRuneGuess=2;botRuneRoll=100;
    for(let attempt=0;attempt<4;attempt++){
      assert.equal(Number(get('Versuche')[30]),attempt);
      if(attempt===3)botRuneRoll=1; // even this favorable roll cannot help on the fourth
      const turn=Number(get('Zug'));
      await click('Passen');await phase('Burgsiegel');
      await wait(()=>get('Phase')==='Karte'&&Number(get('Zug'))===turn+2);
      checkCastleBefore(1,2);
    }
    assert.equal(Number(get('Versuche')[30]),0);
    await start(2);vars.Ort.value=[9,4];vars.Besitz.value[8]=1;await refresh();
    await click(dest(2));await phase('Burgsiegel');
    const changed=runeState()^castleCrosses[0];
    await click('Burgrune 1');await wait(()=>runeState()===changed);
    await click('Runensiegel Rückzug');await phase('Feedback');
    checkCastleBefore(2,1);assert.equal(Number(get('Ort')[0]),9);assert.equal(Number(get('Zug')),1);
    // Keep the following bot turn away from the blue castle for this case.
    vars.Ort.value[1]=2;
    await click('Nächster Zug');await waitWithDuels(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Zug'))===3);
    await start(2);
    console.log('PASS castle retreat, end of turn and restart');
    return;
  }
  if(school==='world-duels'){
    assert(hotseat&&!bannRuleFixture);
    const before=JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Spieler'),[get('Funde1'),get('Funde2')]]);
    await click('Kampfarten öffnen');await phase('Kampfarten');await click('Kampfarten zurück');await phase('Karte');
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Spieler'),[get('Funde1'),get('Funde2')]]),before);
    const expected=['','DuellPlan','MuffinDuell','GansenDuell','ZahlenDuell','WortDuell','NaturDuell'];
    for(let n=1;n<=30;n++){
      const actor=n===1?2:n===2?1:(n%2?1:2);
      const origin=Array.from({length:30},(_,i)=>i+1).find(i=>i!==3-actor&&adjacent(i,n));
      assert(origin);
      vars.Spieler.value=actor;
      vars.Ort.value=actor===1?[origin,n]:[n,origin];
      vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[n-1]=3-actor;vars.Besitz.value[origin-1]=actor;
      await refresh();
      const owners=get('Besitz').slice(),kind=worldKinds[n-1],variant=Number(get('DuellOrtVariante')[n-1]);
      await click(dest(n));await phase(expected[kind]);
      assert.equal(Number(get('DuellArt')),kind);assert.equal(Number(get('DuellVariante')),variant);
      assert.equal(Number(get('DuellAngreifer')),actor);assert.deepEqual(get('Besitz'),owners);
      if(kind===1){
        // True castle route: legacy combat is reachable without a fixture.
        await planDuel([5]);await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');await planDuel([5]);await phase('DuellErgebnis');
        assert.equal(Number(get('DuellSieger')),3-actor);
      }else if(kind===2){await muffinSettled();assert.equal(Number(get('MengenBild')),variant===1?1:variant<5?2:3);await playMuffin()}
      else if(kind===3){await gansSettled();assert.equal(Number(get('GansSpiegel')),(variant-1)%2);await playGans()}
      else {
        await miniSettled();
        if(kind===4){
          const z=miniPublic(),bad=[1,2,3,4,5].find(i=>!miniLegal(z).includes(i));
          if(bad){await click('Zahlenzug '+bad);await wait(()=>Number(get('MiniMeldung'))===1);assert.deepEqual(miniPublic(),z)}
        }
        if(kind===5){const z=miniPublic();await click('Wortduell Teil 1');await wait(()=>Number(get('WortWahl'))===1);await click('Wortduell Teil 15');await wait(()=>Number(get('MiniMeldung'))===3);assert.deepEqual(miniPublic(),z);await click('Wortduell Teil 1');await wait(()=>Number(get('WortWahl'))===0)}
        if(kind===6){const z=miniPublic(),bad=Array.from({length:9},(_,i)=>i+1).find(i=>!miniLegal(z).includes(i));await click('Naturduell Feld '+bad);await wait(()=>Number(get('MiniMeldung'))===5);assert.deepEqual(miniPublic(),z)}
        await playMini();
      }
      assert.deepEqual(get('Besitz'),owners,'No capture by any duel alone');
      const won=Number(get('DuellSieger'))===actor;
      await click(kind===1?'Duell weiter':kind===2?'Muffinduell weiter':kind===3?'Gansenduell weiter':'Ortskampf weiter');
      if(won){
        await wait(()=>['Aufgabe','Muffins','Gans','Logical'].includes(get('Phase')));
        assert.equal(Number(get('Ziel')),n);assert.deepEqual(get('Besitz'),owners);
        const off=Number(get('Aufgabenoffset')[n-1])-1,cnt=Number(get('Aufgabenzahl')[n-1]);
        assert(get('Aufgabenpool').slice(off,off+cnt).map(Number).includes(Number(get('Aufgabe'))));
        await solveScene();await solveSpirit();
        assert.equal(Number(get('Besitz')[n-1]),actor);
      }else await phase('Uebergabe');
      // Reset through the actual native green flag rather than rewrite the
      // stage's duel/round state. No prior board may survive a new encounter.
      vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Zwei Spieler');await phase('Karte');
      assert.deepEqual(get('DuellOrtArt').map(Number),worldKinds);
      console.log('PASS production site',n,expected[kind],'both colours via alternating fixtures');
    }
    console.log('PASS world routing and complete actual native games at all 30 locations');return;
  }
  if(school==='world-duels-solo'){
    assert(!hotseat&&!bannRuleFixture);
    const memo=new Map();
    const cache=(key,compute)=>{if(!memo.has(key))memo.set(key,compute());return memo.get(key)};
    const numValue=(x,goals,t,side,a)=>{
      if(!t){const d=goals.map(v=>Math.abs(x-v));return Number(d[a-1]<d[2-a])}
      return cache('z|'+[x,...goals,t,side,a].join(','),()=>{
        const values=Array.from({length:5},(_,i)=>numberMove(x,i+1)).filter(v=>v!==null).map(v=>v===goals[side-1]?Number(side===a):numValue(v,goals,t-1,3-side,a));
        return (side===a?Math.max:Math.min)(...values);
      })
    };
    const gardenValue=z=>cache('n|'+[z.terrain,z.seed,...z.masks,z.r,z.side,z.a].join(','),()=>{
      const values=natureLegal(z).map(m=>gardenAction(z,m));return (z.side===z.a?Math.max:Math.min)(...values)
    });
    const gardenAction=(z,m)=>{
      const masks=z.masks.slice();if(m<10)masks[z.side-1]|=1<<(m-1);
      const next={...z,masks,side:3-z.side};
      if(next.side!==z.a)return gardenValue(next);
      if(z.r===1)return Number(gardenScore(masks[z.a-1])>gardenScore(masks[2-z.a]));
      return (gardenValue({...next,r:z.r-1,seed:0})+gardenValue({...next,r:z.r-1,seed:1}))/2;
    };
    const policies=z=>{
      const ms=miniLegal(z);
      const easy=ms.map(m=>z.k==='ZahlenDuell'?-Math.abs(numberMove(z.x,m)-z.goals[z.side-1]):z.k==='WortDuell'?wordBridge.runesInEdge(m):
        Number([1,3,7,9].includes(m)));
      const hard=ms.map(m=>{
        let v;
        if(z.k==='ZahlenDuell'){const y=numberMove(z.x,m);v=y===z.goals[z.side-1]?Number(z.side===z.a):numValue(y,z.goals,z.t-1,3-z.side,z.a)}
        else if(z.k==='WortDuell')v=wordBridge.actionValue(z,m);
        else v=gardenAction(z,m);
        return (z.side===z.a?1:-1)*v;
      });
      return [ms.filter((m,i)=>easy[i]===Math.max(...easy)),ms.filter((m,i)=>hard[i]===Math.max(...hard))];
    };
    // Observe both real transitions separately, slowing only the bot's
    // animation delay in this test (no rule or randomness change).
    rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.abs(Number(a.DURATION)-.7)<1e-8&&siteDuelPhases.includes(get('Phase'))?.3:Math.min(Number(a.DURATION),.025)},u);
    let observed=0;
    for(const [target,origin] of [[5,17],[6,26],[9,2]])for(const level of [1,2,3])for(const attacker of [1,2]){
      vars.GegnerStufe.value=level;
      vars.Ort.value=attacker===1?[origin,target]:[target,origin];
      vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[target-1]=3-attacker;vars.Besitz.value[origin-1]=attacker;
      vars.GegnerLetztesZiel.value=0;
      await refresh();
      await click(attacker===1?dest(target):'Passen');
      await phase({5:'ZahlenDuell',6:'WortDuell',9:'NaturDuell'}[target]);await miniSettled();
      assert.equal(Number(get('DuellAngreifer')),attacker);
      assert.equal(Number(get('Ziel')),target);
      const owners=get('Besitz').slice();
      while(!Number(get('MiniEnde'))){
        const z=miniPublic(),ps=policies(z);
        if(z.side===1)await miniTap(z,ps[0][0]);
        await wait(()=>Number(get('MiniZuege'))>z.used);await miniSettled();
        const move=Number(get('MiniLetzter'));assert(miniLegal(z).includes(move));
        if(z.side===2){
          const hard=Number(get('MiniSchwer'));assert([0,1].includes(hard));
          if(level===1)assert.equal(hard,0);if(level===3)assert.equal(hard,1);
          const row=[...String(get('MiniKandidaten'))].map(c=>parseInt(c,36)).sort((a,b)=>a-b);
          assert.deepEqual(row,ps[hard].slice().sort((a,b)=>a-b),'Public bot policy matches independent rules');
          assert(row.includes(move));
          let index;
          if(z.k==='ZahlenDuell')index=(z.layout-1)*120+(z.t-1)*30+z.x;
          else if(z.k==='WortDuell')index=get('WortBankSchlüssel').map(Number).indexOf(wordBridge.key(z))+1;
          else{const [a,d]=z.a===1?z.masks:z.masks.slice().reverse();
            const k=(((((z.layout-1)*512+a)*512+d)*3+z.r-1)*2+z.seed)*2+Number(z.side!==z.a);
            index=get('NaturBankSchlüssel').map(Number).indexOf(k)+1}
          if(z.k!=='WortDuell')assert(index>0);assert.equal(Number(get('MiniBankIndex')),index);
          observed++;
        }
        assertMiniTransition(z,move);
      }
      const points=[Number(get('DuellBlauPunkte')),Number(get('DuellRotPunkte'))];
      assert.equal(Number(get('DuellSieger')),points[0]===points[1]?3-attacker:points[0]>points[1]?1:2);
      assert.deepEqual(get('Besitz'),owners);assert.deepEqual(get('DuellMagieGenutzt').map(Number),[0,0]);
      const won=Number(get('DuellSieger'))===1;
      await click('Ortskampf weiter');await wait(()=>!siteDuelPhases.includes(get('Phase')));
      if(attacker===1&&won){
        await solveScene();await solveSpirit();assert.equal(Number(get('Besitz')[target-1]),1);
      }
      vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Einzelspieler');await phase('Gegnerwahl');await click('Gegner leicht');await phase('Karte');
      console.log('PASS native solo policy',target,level,attacker);
    }
    assert(observed>30);
    console.log('PASS new world duels solo: all three mechanics, all three levels, both roles, '+observed+' actual public bot decisions and transitions');return;
  }
  if(school==='public-gear'){
    const target=n=>findTarget(rt,n);
    const costume=n=>target(n).getCostumes()[target(n).currentCostume].name;
    await wait(()=>target('Gegner Ausrüstung Karte').visible);
    assert.equal(costume('Gegner Ausrüstung Karte'),'Ohne Ausrüstung');
    for(const [kind,skill,label] of [[2,'Schutzmagie','Schild'],[3,'Runenmagie','Stab']]){
      vars.Ausgeruestet.value[1]=kind;vars[skill].value[1]=0;
      await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),label+' inaktiv');
      vars[skill].value[1]=1;await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),label+' bereit');
    }
    const before=JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde'),get('Spieler')]);
    await click('Gegner Ausrüstung Karte');await sleep(100);
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde'),get('Spieler')]),before);
    assert.equal(get('Phase'),'Karte');
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    await refresh();await click(dest(5));await phase('DuellPlan');
    await wait(()=>!target('Gegner Ausrüstung Karte').visible&&target('Gegner Ausrüstung Duell').visible);
    assert.equal(costume('Gegner Ausrüstung Duell'),'Stab bereit');
    assert.equal(get('DuellPlanBlau').length,0);assert.equal(get('DuellPlanRot').length,5);
    console.log('PASS public equipment readiness only, no strategic prediction, read-only HUD and private duel');return;
  }
  if(school==='public-gear-hotseat'){
    const target=n=>findTarget(rt,n);
    const costume=n=>target(n).getCostumes()[target(n).currentCostume].name;
    vars.Ausgeruestet.value=[2,3];vars.Schutzmagie.value[0]=1;
    vars.Runenmagie.value[1]=1;
    await refresh();assert.equal(costume('Gegner Ausrüstung Karte'),'Stab bereit');
    await click('Passen');await phase('Uebergabe');await wait(()=>!target('Gegner Ausrüstung Karte').visible);
    await click('Übergabe');await phase('Karte');await wait(()=>target('Gegner Ausrüstung Karte').visible);
    assert.equal(Number(get('Spieler')),2);assert.equal(costume('Gegner Ausrüstung Karte'),'Schild bereit');
    console.log('PASS mirrored hotseat public equipment');return;
  }
  if(school==='duel-balance'){
    // Independent exhaustive test oracle over the native public arena and bank lists.
    const all=ordinaryPlans(),bank=get('DuellBank').map(Number),starts=get('DuellBankStart').map(Number),counts=get('DuellBankAnzahl').map(Number);
    assert.equal(counts.length,9);
    const routes=key=>Array.from({length:counts[key-1]},(_,i)=>bank.slice(starts[key-1]-1+5*i,starts[key-1]+4+5*i));
    const cover=(plans,rs,role)=>Math.max(...plans.map(p=>rs.filter(r=>arenaScore(p,r)>=(role===1?1:0)).length))/rs.length;
    const report=[];
    {
      syncArena(get);
      assert(arenaCurses.every(c=>arenaCurses.includes(16-c))&&!arenaCurses.some(c=>[3,6,8,10,13].includes(c)),'Point-symmetric public arena');
      const k=0,easy=routes(k+1),nd=routes(k+2),na=routes(k+3),hd=routes(k+4),ha=routes(k+5);
      for(const r of [...easy,...nd,...na,...hd,...ha])assert(r.length===5&&r.every(d=>d>=1&&d<=5));
      const v={easyA:cover(all,easy,1),easyD:cover(all,easy,2),normalA:cover(all,nd,1),normalD:cover(all,na,2),hardA:cover(all,hd,1),hardD:cover(all,ha,2)};
      // Leicht is learnable; Normal and Schwer have no universal route.
      assert.equal(v.easyA,1);assert.equal(v.easyD,1);
      assert(v.normalA<=0.56&&v.normalD<=0.8,'Normal: '+JSON.stringify(v));
      assert(v.hardA<=0.45&&v.hardD<=0.75,'Schwer: '+JSON.stringify(v));
      assert(v.hardA<=v.normalA&&v.hardD<=v.normalD);
      // Learned magic never makes a human route worse and is optional.
      const staffA=cover(magicPlans(all,9),hd,1),shieldA=cover(magicPlans(all,5),hd,1);
      assert(staffA>=v.hardA&&shieldA>=v.hardA&&staffA<1&&shieldA<1);
      // Antibald's own magic: equilibrium banks with at most one spell per route.
      // A public spell bank must never be easier to exploit than the ordinary hard bank.
      const spellCover=[];
      for(const [i,kind,role,base] of [[6,2,1,hd],[7,3,1,hd],[8,2,2,ha],[9,3,2,ha]]){
        const extra=routes(k+i);
        for(const r of extra){assert(r.filter(d=>d>5).length<=1);assert(r.every(d=>d<=5||(kind===2?d<=9:d>=10&&d<=13)))}
        const c=cover(all,extra,role);spellCover.push(c);
        assert(c<=cover(all,base,role)+1e-9,'Spell bank more exploitable: bank '+i);
      }
      report.push([v.hardA,v.hardD,v.normalA,v.normalD,staffA,shieldA,...spellCover].map(x=>x.toFixed(2)).join('/'));
    }
    console.log('Arena coverage hardA/hardD/normalA/normalD/staffA/shieldA/botSpell(D2,D3,A2,A3): '+report.join('; '));
    // Verify the live native selection for hard defence at the classic site 5.
    const rnd=rt._primitives.operator_random;let pick=1;
    rt._primitives.operator_random=(a,u)=>Number(a.FROM)===1&&Number(a.TO)===counts[3]&&Number(get('DuellAktiv'))===1?pick:rnd(a,u);
    vars.GegnerStufe.value=3;
    pick=counts[3];vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    vars.Ausgeruestet.value[1]=0;vars.GegnerLetztesZiel.value=0;await refresh();
    await click(dest(5));await phase('DuellPlan');
    assert.deepEqual(get('DuellPlanRot').map(Number),routes(4)[pick-1]);
    await planDuel(beatPlan(get));await phase('DuellErgebnis');assert.equal(Number(get('DuellSieger')),1);
    // Both locked plans are public in the result review.
    for(const [color,plan] of [['Blau','DuellPlanBlau'],['Rot','DuellPlanRot']])for(let i=1;i<=5;i++){
      const t=findTarget(rt,'Duellrückblick '+color+' '+i);
      assert(t.visible);assert.equal(t.getCostumes()[t.currentCostume].name,'V'+String(get(plan)[i-1]??''));
    }
    console.log('PASS public arena: point-symmetric layout, exhaustive 3125-route coverage per level and role, no universal route on normal/hard, optional magic, bot spell banks not more exploitable, native hard bank selection');return;
  }
    const editNumber=(name,opcode,input,oldValue,newValue)=>{
      const t=rt.targets.find(x=>x.getName()===name);assert(t);const blocks=t.blocks._blocks;
      const n=Object.values(blocks).find(x=>x.opcode===opcode);
      const field=Object.values(blocks[n.inputs[input].block].fields)[0];assert.equal(Number(field.value),oldValue);
      field.value=String(newValue);t.blocks.resetCache();
    };
  if(school==='duell-code'){
    assert(hotseat);vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    vars.Schutzmagie.value[0]=1;vars.Ausgeruestet.value[0]=2;await refresh();
    await click(dest(5));await phase('DuellPlan');
    const before=JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde')]);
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
    setRepeat(3);setCommand('Schritt %s','rechts');await run();await phase('DuellPlan');assert.deepEqual(get('DuellPlanBlau').map(Number),[2,2,2]);
    setCommand('Schritt %s','seitwärts');await open();await run();await failure('Unbekannter Befehl.',[2,2,2]);await click('Duell Code zurück');await phase('DuellPlan');
    setRepeat(1);setCommand('Stab %s',2);await open();await run();await failure('Nur ein verfügbarer Zauber.',[2,2,2]);
    setRepeat(2);setCommand('Schild %s',2);await run();await failure('Nur ein verfügbarer Zauber.',[2,2,2]);
    setRepeat(1);setCommand('Schild %s',0);await run();await failure('Unbekannter Befehl.',[2,2,2]);
    setCommand('Schild %s',2);await run();await phase('DuellPlan');assert.deepEqual(get('DuellPlanBlau').map(Number),[7]);assert.equal(Number(get('DuellPlanZauber')),1);
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde')]),before);
    await open();loop.opcode='control_forever';t.blocks.resetCache();await run();await failure('Programm nicht beendet.',[7]);
    loop.opcode='control_repeat';t.blocks.resetCache();await click('Duell Code zurück');await phase('DuellPlan');
    assert.equal(Number(get('DuellPlanZauber')),1);
    await click('Duell planen');await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');
    assert.equal(Number(get('DuellPlaner')),2);await open();await run();await phase('DuellPlan');
    assert.deepEqual(get('DuellPlanBlau').map(Number),[7]);assert.deepEqual(get('DuellPlanRot').map(Number),[5,5]);
    assert.equal(get('DuellEntwurf').length,0);assert.equal(Number(get('DuellPlanZauber')),0);
    await click('Duell planen');await phase('DuellErgebnis');assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,0]);
    console.log('PASS native authored duel programs: edited loops/directions, bounded failure, atomic plan replacement, private hotseat, legal once-per-duel magic');return;
  }
  if(['runenbogen','runenbogen-blocked'].includes(school)){
    const blocked=school==='runenbogen-blocked';
    assert(hotseat);vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    vars.Runenmagie.value[0]=1;vars.Ausgeruestet.value[0]=3;await refresh();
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
    await click('Duell planen');await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');
    await planDuel([4,4,4,4,4]);await phase('DuellErgebnis');
    assert.equal(Number(get('DuellBlauPunkte'))-Number(get('DuellRotPunkte')),blocked?0:1);assert.equal(Number(get('DuellSieger')),blocked?2:1);
    assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,0]);
    console.log('PASS native authored bow: parameters change private plan, reverse/unlearned/overlong rejected, '+(blocked?'curse blocks the path and defender holds':'charge and cast win')+' with one spell');return;
  }
  if(school==='staff-benefit'){
    // Same native encounter and opponent route as the ordinary tie in duel-balance.
    // Actually edit/verify the learner's own Scratch loop.
    const rnd=rt._primitives.operator_random;
    rt._primitives.operator_random=(a,u)=>Number(a.FROM)===1&&Number(a.TO)===Number(get('DuellBankAnzahl')[3])&&Number(get('DuellAktiv'))===1?6:rnd(a,u);
    vars.GegnerStufe.value=3;vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    await refresh();
    const gear=authorGear(3);
    await click('08 Held Blau');await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Schmiede');
    await click('Werk Stab');await phase('WerkStab');gear.edit(2,7);
    await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===15);
    assert.equal(Number(get('Runenmagie')[0]),0);
    gear.edit(2,6);await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===16);
    assert.equal(Number(get('EigenerStab')[0]),1);assert.equal(Number(get('Runenmagie')[0]),1);
    await returnFromWork();
    await click(dest(5));await phase('DuellPlan');
    // Sixth public hard-defence route in the classic arena. The ordinary
    // plan [1,2,2,1,3] does not win against it; one staff cast does.
    assert.deepEqual(get('DuellPlanRot').map(Number),[1,4,4,3,3]);
    syncArena(get);assert(arenaScore([1,2,2,1,3],[1,4,4,3,3])<1);
    await planDuel([10,2,2,1,3]);await phase('DuellErgebnis');
    assert.equal(Number(get('DuellBlauPunkte')),2);assert.equal(Number(get('DuellRotPunkte')),1);
    assert.equal(Number(get('DuellSieger')),1);
    assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,0]);
    assert.equal(Number(get('Besitz')[4]),2,'The duel does not capture the site');
    await click('Duell weiter');await solveScene();await solveSpirit();
    assert.equal(Number(get('Besitz')[4]),1);
    console.log('PASS native staff benefit: actual native staff edit enables remote rune, ordinary plan does not win but the staff cast does, capture still needs learning');return;
  }
  if(school==='magic'){
    const active=()=>Number(get('Spieler'));
    const equipment=async()=>{await click('08 Held '+(active()===1?'Blau':'Rot'));await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Schmiede')};
    const back=async()=>{await click('Schmiede zurück');await phase('Karte')};
    const openGear=async(kind)=>{await click(kind==='Schild'?'Werk Gegenstand':'Werk Stab');await phase(kind==='Schild'?'WerkSchild':'WerkStab')};
    const useGear=async(kind)=>{await openGear(kind);await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===(kind==='Schild'?6:16));await click('Werk zurück');await phase('Schmiede')};
    const train=async(kind,color)=>{
      await openGear(kind);await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===(kind==='Schild'?5:15));
      const skill=kind==='Schild'?'Schutzmagie':'Runenmagie';
      assert.equal(Number(get(skill)[active()-1]),0);
      const gear=authorGear(kind==='Schild'?2:3,color);gear.edit(kind==='Schild'?0:2,kind==='Schild'?2:7);
      await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===(kind==='Schild'?5:15)&&get('ZauberMeldung')===(kind==='Schild'?'Dein Schild bleibt aus.':'Deine Runen: 4, 6, 9'));
      assert.equal(Number(get('ZauberFehler')),kind==='Schild'?3:2);
      gear.edit(kind==='Schild'?0:2,kind==='Schild'?1:6);
      await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===(kind==='Schild'?9:14));
      assert.equal(Number(get(skill)[active()-1]),0,'Testing is not equipping');
      await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===(kind==='Schild'?6:16));
      assert.equal(Number(get(skill)[active()-1]),1);
      await click('Werk zurück');await phase('Schmiede');
    };
    const append=async(d,n)=>{await click('Duell Richtung '+d);const plan=Number(get('DuellPlaner'))===1?'DuellPlanBlau':'DuellPlanRot';await wait(()=>get(plan).length===n)};
    const handoff=async()=>{await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan')};
    const next=async()=>{await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;
    await refresh();await equipment();

    assert.equal(Number(get('Ausgeruestet')[0]),0);
    await train('Schild','Blau');await train('Stab','Blau');
    assert.deepEqual(get('Ausgeruestet').map(Number),[3,0]);
    await useGear('Schild');assert.equal(Number(get('Ausgeruestet')[0]),2);
    // Example editing must neither grant nor revoke a real owned item.
    const snapshot=()=>JSON.stringify([get('EigenerSchild'),get('EigenerStab'),get('Schutzmagie'),get('Runenmagie'),get('Ausgeruestet'),get('Zug')]);
    const ownedBefore=snapshot();
    await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
    for(const [kind,color,opcode,input,oldValue,newValue,code] of [['Schild','Blau','operator_gt','OPERAND2',2,1,5],['Stab','Blau','control_repeat','TIMES',2,3,15]]){
      await click(kind+' lernen');await phase('ZauberBeispiel');await click('Zauber prüfen');await wait(()=>Number(get('WerkMeldung'))===code);
      assert.equal(snapshot(),ownedBefore);
      editNumber((kind==='Schild'?'09 Schild ':'10 Stab ')+color,opcode,input,oldValue,newValue);
      await click('Zauber prüfen');await wait(()=>Number(get('WerkMeldung'))===20);
      assert.equal(snapshot(),ownedBefore);
      await click('Zauber zurück');await phase('SchmiedeBeispiele');
    }
    await click('Beispiele zurück');await phase('Schmiede');
    await openGear('Schild');await click('Werk ablegen');await wait(()=>Number(get('WerkMeldung'))===21);
    assert.equal(Number(get('Ausgeruestet')[0]),0);
    assert.equal(Number(get('EigenerSchild')[0]),1);
    await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===6);await click('Werk zurück');await phase('Schmiede');await back();
    await click(dest(5));await phase('DuellPlan');assert(rt.targets.find(t=>t.getName()==='Duell Schild').visible);assert(!rt.targets.find(t=>t.getName()==='Duell Stab').visible);
    await append(1,1);await click('Duell Schild');await wait(()=>Number(get('DuellZauberWahl'))===2);await append(2,2);
    assert.deepEqual(get('DuellPlanBlau').map(Number),[1,7]);assert(!rt.targets.find(t=>t.getName()==='Duell Schild').visible);
    await click('Duell löschen');await wait(()=>get('DuellPlanBlau').length===1);await click('Duell Schild');await wait(()=>Number(get('DuellZauberWahl'))===2);await append(2,2);
    for(const [i,d] of [2,3,3].entries())await append(d,i+3);

    await click('Duell planen');await handoff();await planDuel([5]);await phase('DuellErgebnis');
    assert.deepEqual(get('DuellRunen').map(Number),[1,1,1]);assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,0]);
    await click('Duell weiter');await solveScene();await solveSpirit();await next();
    // Red learns a staff too. Reposition only the starting scenario for the next duel.
    vars.Ort.value=[5,3];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[4]=1;vars.Besitz.value[2]=2;await refresh();await equipment();
    await train('Stab','Rot');await back();
    await click(dest(5));await phase('DuellPlan');assert.equal(Number(get('DuellPlaner')),2);
    await append(4,1);await click('Duell Stab');await wait(()=>Number(get('DuellZauberWahl'))===3);await append(4,2);assert.deepEqual(get('DuellPlanRot').map(Number),[4,13]);
    await click('Duell planen');await handoff();await planDuel([5]);await phase('DuellErgebnis');
    assert.deepEqual(get('DuellOrt').map(Number),[6,9]);assert.deepEqual(get('DuellRunen').map(Number),[0,2,0]);assert.equal(Number(get('DuellSieger')),2);
    await click('Duell weiter');await solveScene();await solveSpirit();await next();
    // Both can cast toward the same rune simultaneously: no color priority.
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;await refresh();await equipment();await useGear('Stab');await back();
    await click(dest(5));await phase('DuellPlan');await append(2,1);await click('Duell Stab');await wait(()=>Number(get('DuellZauberWahl'))===3);await append(2,2);await click('Duell planen');await handoff();
    await append(4,1);await click('Duell Stab');await wait(()=>Number(get('DuellZauberWahl'))===3);await append(4,2);await click('Duell planen');await phase('DuellErgebnis');
    assert.deepEqual(get('DuellRunen').map(Number),[0,0,0]);assert.deepEqual(get('DuellOrt').map(Number),[7,9]);assert.deepEqual(get('DuellMagieGenutzt').map(Number),[1,1]);
    console.log('PASS one forge: native own shield/staff, first failed output, example never changes equipment, unequip/re-equip, single slot, shield crossing, remote rune, simultaneous claims cancel');return;
  }
  if(['bot-magic-shield','bot-magic-staff','bot-magic-bad'].includes(school)){
    const staff=school==='bot-magic-staff',bad=school==='bot-magic-bad';
    const skill=staff?'Runenmagie':'Schutzmagie',gear=staff?'Stab':'Schild';
    const rnd=rt._primitives.operator_random;
    // Antibald attacks: hard bank 8 (shield) or 9 (staff) of the current arena; pick its first spell route.
    const spellKey=()=>8+(staff?1:0);
    const spellRoutes=()=>{const k=spellKey(),st=Number(get('DuellBankStart')[k-1]),n=Number(get('DuellBankAnzahl')[k-1]),bank=get('DuellBank').map(Number);return Array.from({length:n},(_,i)=>bank.slice(st-1+5*i,st+4+5*i))};
    const spellCount=()=>bad?-1:spellRoutes().length;
    // Where no shield mixture beats the ordinary hard bank, bank 8 is that ordinary bank.
    const hasSpell=()=>spellRoutes().some(r=>r.some(d=>d>5));
    const spellPick=()=>hasSpell()?spellRoutes().findIndex(r=>r.some(d=>d>5))+1:1;
    rt._primitives.operator_random=(a,u)=>{
      if(Number(a.FROM)===1&&Number(a.TO)===2)return staff?2:1;
      if(Number(a.FROM)===1&&Number(get('DuellAktiv'))===1&&Number(a.TO)===spellCount())return spellPick();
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
    vars.GegnerStufe.value=3;
    // Antibald attacks the classic front arena at site 5; site 3 (Muffinbank) has its own Muffin-Duell.
    vars.Ort.value=[5,17];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[4]=1;vars.Besitz.value[16]=2;
    await refresh();await click('Passen');await phase('DuellPlan');
    assert.equal(Number(get('Spieler')),2);assert.equal(Number(get('DuellAngreifer')),2);
    assert.deepEqual(get('DuellPlanBlau'),[]);
    assert.equal(Number(get(skill)[1]),bad?0:1);

    assert.equal(Number(get(skill)[0]),0,'No human skill changed');
    assert.equal(Number(get('Ausgeruestet')[1]),bad?0:staff?3:2);
    const plan=get('DuellPlanRot').map(Number);
    const casts=!bad&&hasSpell();
    if(staff)assert(casts,'Every staff bank contains spell routes');
    assert.equal(plan.filter(d=>d>5).length,casts?1:0);
    if(!bad)assert.deepEqual(plan,spellRoutes()[spellPick()-1]);
    await planDuel([5]);await phase('DuellErgebnis');
    assert.deepEqual(get('DuellPlanRot').map(Number),plan,'Plan locked before human input');
    assert.equal(Number(get('DuellMagieGenutzt')[1]),casts?1:0);

    if(casts)assert(get('DuellRunen').map(Number).includes(2),'Magic route collects runes');
    console.log('PASS '+school+': native independent skill test, learned spell and cast, private plan, failed skill cannot cast');return;
  }
  if(school==='duel'){
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;vars.Besitz.value[16]=2;
    vars.GeistArtAmOrt.value[4]=1;vars.GeistAAmOrt.value[4]=2;vars.GeistBAmOrt.value[4]=3;
    await refresh();await click(dest(5));await phase('DuellPlan');
    assert.equal(Number(get('DuellAngreifer')),1);assert.deepEqual(get('Ort').map(Number),[3,5]);assert.deepEqual(get('DuellOrt').map(Number),[6,10]);
    await click('Duell Richtung 1');await wait(()=>get('DuellPlanBlau').length===1);await click('Duell löschen');await wait(()=>get('DuellPlanBlau').length===0);
    await planDuel([3,2,2,1,1]);await phase('DuellUebergabe');
    assert(rt.targets.filter(t=>t.sprite.name==='Duellbefehle').length===5&&rt.targets.filter(t=>t.sprite.name==='Duellbefehle').every(t=>!t.visible));
    await click('Duell Übergabe');await phase('DuellPlan');assert.equal(Number(get('DuellPlaner')),2);
    assert.deepEqual(get('DuellPlanRot'),[]);
    await planDuel([5]);await phase('DuellErgebnis');
    assert.equal(Number(get('DuellSieger')),1);assert.deepEqual(get('DuellRunen').map(Number),[1,1,1]);assert.equal(Number(get('DuellBlauPunkte')),3);
    assert.deepEqual(get('Ort').map(Number),[3,5]);assert.equal(Number(get('Besitz')[4]),2);
    await click('Duell weiter');await solveScene();await phase('GeistDuell');
    // Site 17 is owned but only one way off: the loser falls back at least three ways.
    assert.equal(Number(get('Ort')[1]),2);assert.equal(Number(get('Besitz')[4]),2);
    await solveSpirit();assert.equal(Number(get('Besitz')[4]),1);assert.deepEqual(get('Ort').map(Number),[5,2]);
    await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
    vars.Ort.value=[5,17];await refresh();
    await click(dest(5));await phase('DuellPlan');assert.equal(Number(get('DuellAngreifer')),2);
    await planDuel([4,4]);await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');
    await planDuel([2,2]);await phase('DuellErgebnis');
    // Simultaneous center collision leaves both at their preceding fields.
    assert.deepEqual(get('DuellOrt').map(Number),[7,9]);assert.deepEqual(get('DuellRunen').map(Number),[0,0,0]);assert.equal(Number(get('DuellSieger')),1);
    await click('Duell weiter');await phase('Uebergabe');assert.deepEqual(get('Ort').map(Number),[5,2],'Beaten attacker falls back, too');assert.equal(Number(get('Besitz')[4]),1);
    await click('Übergabe');await phase('Karte');
    // Beaten at 11, own site 4 lies nearer to the enemy castle (8 < 9 ways):
    // Blue falls back to the own castle instead of being carried forward.
    await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');assert.equal(Number(get('Spieler')),2);
    vars.Ort.value=[11,3];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[3]=1;vars.Besitz.value[10]=1;await refresh();
    await click(dest(11));await phase('DuellPlan');await hotseatAttackerWins();
    await wait(()=>get('Phase')!=='DuellErgebnis');
    const ways=(p,q)=>Number(get('Kartendistanzen')[(p-1)*30+q-1]),fled=Number(get('Ort')[0]);
    assert.equal(fled,1,'Never carried towards the enemy castle');assert(ways(2,fled)>=ways(2,11)&&ways(2,4)<ways(2,11));
    console.log('PASS Hotseat duel: private planning, native simultaneous collision, three runes, defender tie, retreat and separate guard');return;
  }
  if(school==='arena'){
    // The one public castle arena has curses on cells 2 and 14.
    vars.Ort.value=[4,6];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[3]=1;vars.Besitz.value[5]=2;
    await refresh();await click(dest(6));await phase('DuellPlan');
    assert.deepEqual(get('DuellFluchFeld').map(Number),[2,14]);
    const target=n=>findTarget(rt,n);
    assert(target('Duellfluch 1').visible&&target('Duellfluch 2').visible);
    assert.deepEqual([target('Duellfluch 1').x,target('Duellfluch 1').y],[-64,45]);
    assert.deepEqual([target('Duellfluch 2').x,target('Duellfluch 2').y],[64,-57]);
    // Blue's second step hits the curse on cell 2, Red's second step the one on cell 14.
    await planDuel([1,2,2,3,2]);await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');
    await planDuel([3,4,4,4,4]);await phase('DuellErgebnis');
    syncArena(get);const score=arenaScore([1,2,2,3,2],[3,4,4,4,4]);
    assert.equal(Number(get('DuellBlauPunkte'))-Number(get('DuellRotPunkte')),score);
    assert.equal(Number(get('DuellSieger')),score>0?1:2);
    arenaCurses=[];assert.notEqual(arenaScore([1,2,2,3,2],[3,4,4,4,4]),score,'The curses change the outcome');syncArena(get);
    assert(['Duellrückblick Blau 1','Duellrückblick Rot 5'].every(n=>target(n).visible));
    assert(!target('Duellfluch 1').visible||get('Phase')==='DuellErgebnis');
    await click('Duell weiter');
    await wait(()=>!['DuellErgebnis','DuellPlan'].includes(get('Phase')),25000);
    assert(!target('Duellfluch 1').visible&&!target('Duellrückblick Blau 1').visible);
    console.log('PASS public arena: native curse list, curse sprites, changed outcome, both plans reviewed after locking');return;
  }
  if(school==='muffin-duel'||school==='muffin-duel-solo'){
    // Force only this fixture's public layout and physical draw indices.
    // Taking the last reserve item lets us check the exact native transitions.
    const rnd=rt._primitives.operator_random;let forced=0;
    rt._primitives.operator_random=(a,u)=>forced&&Number(get('DuellAktiv'))===1&&Number(a.FROM)===1?
      (Number(a.TO)===36?forced:Number(a.TO)):rnd(a,u);
    const layoutData=get('MuffinDuellLagen').map(Number);
    const restOf=l=>layoutData.slice((l-1)*3,l*3).map(f=>10-f);
    const target=n=>findTarget(rt,n);
    const setup=(blue,red,owners)=>{vars.Ort.value=[blue,red];vars.Besitz.value=[1,2,...Array(28).fill(0)];for(const [n,o] of owners)vars.Besitz.value[n-1]=o};
    const initial=l=>[restOf(l),muffinLastRefill(restOf(l),MUFFIN_PORTIONS.map(n=>-n))];
    if(school==='muffin-duel'){
      assert(hotseat);forced=1;setup(1,3,[]);await refresh();
      await click(dest(3));await phase('MuffinDuell');await muffinSettled();
      assert.equal(Number(get('DuellAngreifer')),1);assert.equal(Number(get('MuffinDuellAmZug')),1);
      assert.equal(Number(get('MuffinDuellLage')),1);assert.deepEqual(muffinInvariant(),initial(1));
      assert(!target('Duellrune 1').visible&&!target('Duell planen').visible,'No rune arena at the Muffinbank');
      const snapshot=()=>JSON.stringify([muffinState(),get('MuffinDuellBesitz'),get('MuffinDuellAmZug'),get('DuellBlauPunkte'),get('DuellRotPunkte'),muffinUsed()]);
      const before=snapshot();
      await click('Korb 1');await wait(()=>get('MuffinDuellMeldung')==='Wähle zuerst eine Portion.');assert.equal(snapshot(),before);
      await click('Muffinportion 1');await sleep(100);assert.equal(Number(get('MuffinDuellWahl')),0,'Reserve token cannot be selected');
      await click('Muffinportion 6');await wait(()=>Number(get('MuffinDuellWahl'))===6);
      await click('Korb 3');await wait(()=>get('MuffinDuellMeldung')==='Diese Portion passt nicht in diesen Korb.');
      assert.equal(snapshot(),before,'Overfill rejected without penalty');
      await muffinTap([1,6],6);
      assert.deepEqual(muffinInvariant(),[[9,0,2],[-1,-2,-3,4,4,0]]);
      assert.equal(Number(get('MuffinDuellLetzter')),26);
      assert.equal(Number(get('MuffinDuellAmZug')),2);
      assert.equal(Number(get('DuellBlauPunkte')),1);
      // Selecting the second 4 leaves the other 4 offered; no hidden order.
      await muffinTap([0,4],5);
      assert.deepEqual(muffinInvariant(),[[5,0,2],[-1,-2,3,4,0,0]]);
      assert.equal(Number(get('MuffinDuellAmZug')),1);
      for(const m of [[0,3],[0,2],[2,1]])await muffinTap(m);
      await playMuffin();assert.equal(Number(get('DuellBlauPunkte')),Number(get('DuellRotPunkte')));assert.equal(Number(get('DuellSieger')),2);
      assert.equal(Number(get('OrtsduellAnzeige')),4);
      await click('Muffinduell weiter');await phase('Uebergabe');
      assert.deepEqual(get('Ort').map(Number),[1,3],'Beaten attacker without another own site falls back to the castle');assert.equal(Number(get('Besitz')[2]),0);
      await click('Übergabe');await phase('Karte');assert.equal(Number(get('Spieler')),2);
      forced=2;setup(3,11,[]);vars.Spieler.value=2;await refresh();
      await click(dest(3));await phase('MuffinDuell');await muffinSettled();
      assert.equal(Number(get('DuellAngreifer')),2);assert.equal(Number(get('MuffinDuellAmZug')),2);
      assert.deepEqual(muffinInvariant(),initial(2));assert.equal(muffinUsed(),0,'New duel resets move count');
      for(const m of [[0,4],[0,4],[2,3],[2,1],[1,2]])await muffinTap(m);
      await playMuffin();assert.equal(Number(get('DuellSieger')),2);
      await click('Muffinduell weiter');await phase('Muffins');
      assert.deepEqual(get('Ort').map(Number),[1,11],'Defender retreats; regular task still follows');
      assert.equal(Number(get('Besitz')[2]),0,'No capture by duel alone');
      console.log('PASS Muffin-Duell hotseat: reserve visibility and rejection, no penalty, duplicate offer retained, random refill, tie, both colours, reset, retreat, normal site task');return;
    }
    vars.GegnerStufe.value=3;
    const bank=()=>({keys:get('MuffinBankSchlüssel').map(Number),rows:get('MuffinBankVerweis').map(i=>String(get('MuffinBankZug')[Number(i)-1])),codes:get('MuffinBankCodes').map(Number)});
    const B=bank();let botMoves=0;
    const checkBot=(rest,por,diff,att)=>{
      const key=muffinKey(rest,por,diff,att),k=B.keys.indexOf(Number(key.slice(1)));assert(k>=0,'Public state in bank: '+key);
      assert.equal(Number(get('MuffinDuellSchlüssel')),Number(key.slice(1)),'Native key uses exactly public state');
      assert.equal(Number(get('MuffinDuellIndex')),k+1,'No fallback for reachable public states');
      const index=k*3+2,candidates=[...B.rows[index]].map(c=>B.codes[parseInt(c,36)]);
      const code=Number(get('MuffinDuellLetzter')),i=Math.floor(code/10)-1,p=code%10;
      assert(muffinMoves(rest,por).some(([j,n])=>j===i&&n===p));
      assert(candidates.includes(rest[i]*10+p),'Antibald picked hard-bank move');
      assert(Math.abs(muffinScore(rest,por,diff,att,[i,p])-muffinValue(rest,por,diff,att))<1e-8,'Independent expectiminimax confirms hard move');
      const [r,v]=muffinApply(rest,por,[i,p]);assert.deepEqual(muffinInvariant(),[r,muffinLastRefill(r,v)]);
      botMoves++;
    };
    for(const [lage,botAttacks] of [[1,true],[8,true],[17,false],[36,false]]){
      forced=lage;
      if(botAttacks){setup(3,11,[[3,1],[11,2]]);await refresh();await click('Passen');await wait(()=>get('Phase')==='MuffinDuell'&&muffinUsed()===1&&Number(get('OrtsduellAnzeige'))===5);
        assert.equal(Number(get('DuellAngreifer')),2);checkBot(...initial(lage),0,true);
      }else{setup(1,3,[]);await refresh();await click(dest(3));await phase('MuffinDuell');await muffinSettled();
        assert.equal(Number(get('DuellAngreifer')),1);assert.deepEqual(muffinInvariant(),initial(lage));
      }
      assert.equal(Number(get('MuffinDuellLage')),lage);
      while(Number(get('MuffinDuellEnde'))===0){
        assert.equal(Number(get('MuffinDuellAmZug')),1);
        const [rest,por]=muffinInvariant(),diff=muffinDiff(),att=muffinIsAttacker(),m=muffinBest(rest,por,diff,att);
        const [r,v,pt]=muffinApply(rest,por,m),q=muffinLastRefill(r,v),used=muffinUsed();
        await muffinTap(m);
        if(muffinMoves(r,q).length){
          await wait(()=>muffinUsed()===used+2);await muffinSettled();
          checkBot(r,q,diff+pt*(att?1:-1),!att);
        }else assert.equal(muffinUsed(),used+1);
      }
      await playMuffin();const win=Number(get('DuellSieger'));
      await click('Muffinduell weiter');await wait(()=>get('Phase')!=='MuffinDuell');
      if(!botAttacks&&win===1){await wait(()=>['Muffins','Aufgabe'].includes(get('Phase')));await solveScene();await solveSpirit();await click('Nächster Zug')}
      await waitWithDuels(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1);
    }
    assert(botMoves>=6);
    console.log('PASS Muffin-Duell solo: both roles, permuted layouts, public key, independent expectiminimax, legal refill, no hidden future, result and continuation');return;
  }
  if(school==='gans-duel'||school==='gans-duel-solo'){
    const rnd=rt._primitives.operator_random;
    let winds=[3,2,3,2,3,2,3],draws=[];
    rt._primitives.operator_random=(a,u)=>{
      if(Number(a.FROM)===2&&Number(a.TO)===3&&Number(get('DuellAktiv'))===1&&Number(get('Ziel'))===8){
        const w=winds[draws.length%winds.length];draws.push(w);return w;
      }
      return rnd(a,u);
    };
    const target=n=>findTarget(rt,n),costume=n=>target(n).getCostumes()[target(n).currentCostume].name;
    const setup=(blue,red,owners)=>{vars.Ort.value=[blue,red];vars.Besitz.value=[1,2,...Array(28).fill(0)];for(const [n,o] of owners)vars.Besitz.value[n-1]=o};
    const start=[[[0,1],[4,1]],[0,0,0]];
    const passing=async()=>{const [,p]=gansState(),side=Number(get('GansDuellAmZug'));await gansTap(gansField(p[side-1]),true)};
    if(school==='gans-duel'){
      assert(hotseat);setup(10,8,[]);await refresh();
      await click(dest(8));await phase('GansenDuell');await gansSettled();
      assert.equal(Number(get('DuellAngreifer')),1);assert.equal(Number(get('GansDuellAmZug')),1);
      assert.deepEqual(gansState(),[3,...start]);assert.equal(Number(get('GansDuellRest')),14);
      await wait(()=>target('Gansenduell Gans 2').visible&&target('Gansenduell Brief 3').visible&&target('Gansenduell Feld 15').visible);
      assert(!target('Duellrune 1').visible&&!target('Duell planen').visible&&!target('12 Gans Blau').visible);
      assert.equal(Number(get('GansDuellRunden')),7);
      await gansBlocked([1,2,10]); // rock, diagonal, opposing station
      await gansTap(9);assert.deepEqual(gansState(),[3,[[3,1],[4,1]],[0,0,1]]);
      await wait(()=>costume('Gansenduell Brief 3')==='Brief klein');
      await gansBlocked([8,7]); // crossing the blue goose must reject the entire flight
      assert.equal(draws.length,1);await passing();
      assert.equal(Number(get('GansDuellWind')),2);assert.equal(draws.length,2);
      await gansBlocked([6]); // now three fields would exceed shared wind 2
      await gansTap(7);await passing();
      await gansTap(6);assert.deepEqual(gansState()[2],[0,0,3]);await passing();
      await gansTap(7);await passing();
      await gansTap(2);assert.deepEqual(gansState()[2],[1,0,3]);await passing();
      await gansTap(7);await passing();
      await gansTap(6);await gansSettled();gansCheckEnd();
      assert.equal(Number(get('GansDuellEnde')),1);assert.equal(Number(get('GansDuellRest')),1);
      assert.equal(Number(get('DuellSieger')),1);assert.equal(draws.length,7);
      await wait(()=>target('Gansenduell weiter').visible&&!target('Gansenduell Feld 1').visible);
      await click('Gansenduell weiter');await phase('Gans');
      assert.equal(Number(get('Ort')[0]),10);assert.notEqual(Number(get('Ort')[1]),8);assert.equal(Number(get('Besitz')[7]),0);
      await click('Gans aufgeben');await phase('Feedback');await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
      draws=[];setup(8,10,[]);assert.equal(Number(get('Spieler')),2);await refresh();
      await click(dest(8));await phase('GansenDuell');await gansSettled();
      assert.equal(Number(get('DuellAngreifer')),2);assert.deepEqual(gansState(),[3,...start]);
      await gansTap(7);assert.deepEqual(gansState()[2],[0,0,2]);
      while(Number(get('GansDuellEnde'))===0)await passing();
      await gansSettled();gansCheckEnd();assert.equal(Number(get('DuellSieger')),1);
      assert.equal(Number(get('GansDuellRest')),0);assert.equal(draws.length,7);
      console.log('PASS Gansenpost-Wind hotseat: shared wind, entire flight validation, pickup en route, delivery, early majority, mirror, wait/tie and regular task');return;
    }
    const keys=get('GansBankSchlüssel').map(Number),rows=get('GansBankVerweis').map(i=>String(get('GansBankZug')[Number(i)-1]).padEnd(40,'0'));
    assert.equal(keys.length,6238);assert(rows.every(r=>r.length===40));
    assert.equal(gansOpt(...start,1,7,2),16);assert.equal(gansOpt(...start,1,7,3),48);
    let botMoves=0;
    const checkBot=(wind,pos,letters,rest,att,level)=>{
      const actual=Number(get('GansDuellZielFeld')),r=Math.ceil(rest/2),side=att===1?2:1;
      const [p,l]=att===1?[pos,letters]:gansMirror(pos,letters),n=att===1?actual:16-actual;
      const key='G'+p.flat().join('')+l.join('');
      const packed=l.reduce((n,k)=>5*n+k,(p[0][0]+5*p[0][1])*15+p[1][0]+5*p[1][1]);
      const idx=keys.indexOf(packed);assert(idx>=0,'public key '+key);
      assert.equal(Number(get('GansDuellIndex')),idx+1);assert.equal(get('GansDuellSchlüssel'),key);
      const row=rows[idx],off=((side-1)*2+wind-2)*3,mask=parseInt(row.slice(off,off+3),36);
      const hard=parseInt(row[12+((r-1)*2+wind-2)*2+side-1],36);
      assert(gansMoves(pos,2,wind).includes(actual),'bot target legal');
      if(level===1)assert(mask&(1<<(n-1)),'light mask');
      if(level===2)assert(n===hard||(mask&(1<<(n-1))),'normal mixes only the two public policies');
      if(level===3){assert.equal(n,hard);assert.equal(gansOptScore(p,l,side,r,wind,n),gansOpt(p,l,side,r,wind),'independent exact wind-tail optimum')}
      const expected=gansApply(pos,letters,2,wind,actual),[,pos2,letters2]=gansState();
      assert.deepEqual([pos2,letters2],expected);
      botMoves++;
    };
    for(const [level,human] of [[1,true],[2,false],[2,true],[3,false],[3,true],[1,false]]){
      vars.GegnerStufe.value=level;draws=[];winds=human?[3,2,3,2,3,2,3]:[2,3,2,3,2,3,2];
      if(human){
        setup(10,8,[[10,1],[8,2]]);await refresh();await click(dest(8));await phase('GansenDuell');await gansSettled();
        assert.equal(Number(get('DuellAngreifer')),1);assert.deepEqual(gansState(),[winds[0],...start]);
      }else{
        setup(8,10,[[8,1],[10,2],[30,2]]);await refresh();await click('Passen');
        await wait(()=>get('Phase')==='GansenDuell'&&Number(get('GansDuellRest'))===13);await gansSettled();
        assert.equal(Number(get('DuellAngreifer')),2);checkBot(winds[0],...start,14,2,level);
      }
      while(Number(get('GansDuellEnde'))===0){
        assert.equal(Number(get('GansDuellAmZug')),1);
        const [wind,pos,letters]=gansState(),rest=Number(get('GansDuellRest')),att=Number(get('DuellAngreifer'));
        const n=gansGreedy(wind,pos,letters,1),[p,l]=gansApply(pos,letters,1,wind,n),before=draws.length;
        await click('Gansenduell Feld '+n);
        if(gansDone(l)||rest===1){
          await wait(()=>Number(get('GansDuellEnde'))===1&&Number(get('GansDuellRest'))===rest-1);await gansSettled();
          assert.deepEqual(gansState().slice(1),[p,l]);
        }else{
          const nextWind=att===2?winds[before%winds.length]:wind;
          await wait(()=>Number(get('GansDuellRest'))===rest-2);await gansSettled();
          checkBot(nextWind,p,l,rest-1,att,level);
        }
      }
      gansCheckEnd();const win=Number(get('DuellSieger'));
      const repair=Number(get('ReparaturAufgabe')[7]);
      await click('Gansenduell weiter');await wait(()=>get('Phase')!=='GansenDuell');
      if(human&&win===1){
        // The current repair rotation, not the duel kind, decides the
        // actual next task. The duel itself never transfers ownership.
        const scene=Number(get('LogikAnzahl')[repair-1])>0?'Logical':repair===8?'Gans':'Aufgabe';
        await phase(scene);assert.equal(Number(get('Ziel')),8);
        assert.equal(Number(get('Aufgabe')),repair);
        assert.equal(Number(get('Besitz')[7]),2);
        // Complete the genuine learning challenge using the shared solver.
        await solveScene();await solveSpirit();
        assert.equal(Number(get('Besitz')[7]),1);
        await click('Nächster Zug');
      }
      await waitWithDuels(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1);
    }
    assert(botMoves>=24);
    console.log('PASS Gansenpost-Wind solo: both roles and all three difficulties, shared draw, canonical bank key, exact hard decisions, every flight and continuation');return;
  }
  if(school==='duel-solo'){
    const originalRandom=rt._primitives.operator_random;
    rt._primitives.operator_random=(a,u)=>Number(a.FROM)===1?1:originalRandom(a,u);
    // Antibald attacks the classic front arena at site 5; site 3 (Muffinbank) has its own Muffin-Duell.
    vars.Ort.value=[5,17];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[4]=1;vars.Besitz.value[16]=2;
    await refresh();await click('Passen');await phase('DuellPlan');
    assert.equal(Number(get('Spieler')),2);assert.equal(Number(get('DuellPlaner')),1);assert.equal(Number(get('DuellAngreifer')),2);
    const botPlan=get('DuellPlanRot').slice();assert.equal(botPlan.length,5);assert.deepEqual(get('DuellPlanBlau'),[]);
    // First public attack route for the chosen level in the classic arena (castle-adjacent front).
    assert.deepEqual(botPlan.map(Number),publicBotRoutes(get)[0].plan);
    const answer=beatPlan(get);await planDuel(answer);await phase('DuellErgebnis');assert.deepEqual(get('DuellPlanRot'),botPlan);
    assert.equal(Number(get('DuellSieger')),1);assert(arenaScore(answer,botPlan.map(Number))>=0);
    await click('Duell weiter');await actorRound(2);assert.deepEqual(get('Ort').map(Number),[5,2],'Beaten Antibald falls back');
    vars.Ort.value=[5,17];await refresh();
    await click(dest(17));await phase('DuellPlan');assert.equal(Number(get('DuellAngreifer')),1);
    await planDuel(['adaptive','defend','counter'].includes(probe?.policy)?publicDuelPlan(get):beatPlan(get));await phase('DuellErgebnis');assert.equal(Number(get('DuellSieger')),1);
    await click('Duell weiter');await solveScene();await solveSpirit();
    assert.equal(Number(get('Besitz')[16]),1);assert.equal(Number(get('Ort')[1]),2);
    console.log('PASS Solo duel: Antibald attacks human, independent locked bot plan, defender tie, human counterattack and capture');return;
  }
  if(school==='movement-solo'){
    vars.GegnerStufe.value=2;vars.Ort.value=[1,17];
    for(const i of [3,5,13,17,20])vars.Besitz.value[i-1]=2;
    await refresh();await click('Passen');await actorRound(2);
    assert.equal(Number(get('Ort')[1]),3,'Antibald uses the same free two-owned-edge route');
    assert.deepEqual(travelByTurn.get(2),[2,17,3,5]);
    assert.deepEqual(get('Ausgeruestet').map(Number),[0,0]);
    for(const blocked of [false,true]){
      vm.greenFlag();travelByTurn.clear();await phase('Modus');await click('Einzelspieler');
      await phase('Gegnerwahl');await click('Gegner schwer');
      vars.Ort.value=[1,20];vars.Besitz.value[19]=2;vars.Besitz.value[16]=2;
      if(!blocked)vars.Besitz.value[4]=2;
      await refresh();await click('Passen');await actorRound(2);
      assert.equal(Number(get('Ausgeruestet')[1]),4);
      await wait(()=>findTarget(rt,'Gegner Ausrüstung Karte').getCostumes()[findTarget(rt,'Gegner Ausrüstung Karte').currentCostume].name==='Stiefel');
      if(blocked)assert.notEqual(Number(get('GegnerLetztesZiel')),3);
      else assert.deepEqual(travelByTurn.get(2),[2,20,3,5,17],'Antibald uses the newly available three-edge route to a neutral task');
      assert.deepEqual(get('Besitz').slice(0,2).map(Number),[1,2]);
    }
    console.log('PASS Antibald: normal and boot budgets, neutral task at end, blocked neutral intermediate and visible gear');return;
  }
  if(hotseat&&school==='goose-timeout'){
    const before=JSON.stringify([get('Ort'),get('Besitz'),get('Zug')]);
    await click('08 Held Blau');await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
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
    assert(!Object.hasOwn(vars,'Wegekunde')&&!Object.hasOwn(vars,'WegeStand'));
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug')]),before);
    await wait(()=>!rt.threads.some(x=>x.target===t&&x.status!==4));
    await click('Gans prüfen');await wait(()=>get('GansMeldung').includes('noch nicht'));
    tail.next=null;delete bs[id];t.blocks.resetCache();
    await click('Gans Programm');await wait(()=>Number(get('GansX'))===4&&Number(get('GansY'))===1&&Number(get('LernCodeFertig'))===1);
    await click('Gans prüfen');await phase('SchmiedeBeispiele');await wait(()=>get('WerkstattMeldung')==='Gans am Ziel!'&&Number(get('WegeTraining'))===0);
    assert.equal(JSON.stringify([get('Ort'),get('Besitz'),get('Zug')]),before);
    console.log('PASS native goose forever after reaching goal cannot pass route check; corrected code recovers without restart');return;
  }
  if(hotseat&&school==='transport'){
    const parents=()=>get('Eltern').map(Number);
    const handoff=async()=>{await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    // Non-stations as well as former stations, no equipment or training needed.
    vars.Ort.value=[5,8];vars.Besitz.value=[1,2,...Array(28).fill(0)];
    for(const i of [3,5,19])vars.Besitz.value[i-1]=1;
    for(const i of [8,10,22])vars.Besitz.value[i-1]=2;
    await refresh();assert.equal(parents()[0],3);assert.equal(siteCostume(1),'1_2');
    assert(!Object.hasOwn(vars,'Wegekunde')&&!Object.hasOwn(vars,'WegeStand'));
    vars.Besitz.value[18]=0;vars.Ort.value[1]=3;await refresh();assert.equal(parents()[0],0,'occupied intermediate blocks service');
    vars.Ort.value[1]=8;vars.Besitz.value[2]=0;await refresh();assert.equal(parents()[0],0,'neutral intermediate cannot be skipped');
    vars.Besitz.value[2]=2;await refresh();assert.equal(parents()[0],0,'enemy intermediate cannot be skipped');
    vars.Besitz.value[2]=1;vars.Besitz.value[0]=0;await refresh();assert.equal(parents()[0],0,'neutral destination costs full movement');
    vars.Besitz.value[0]=2;await refresh();assert.equal(parents()[0],0,'enemy destination costs full movement');
    vars.Besitz.value[0]=1;vars.Ort.value[1]=1;await refresh();assert.equal(parents()[0],0,'occupied destination cannot be reached with two half moves');
    vars.Ort.value[1]=8;await refresh();assert.equal(parents()[0],3);
    await click(dest(1));await handoff();assert.equal(Number(get('Ort')[0]),1);assert.deepEqual(travelByTurn.get(1),[1,5,1,3]);
    assert.equal(parents()[1],10);assert.equal(siteCostume(2),'2_2');
    await click(dest(2));await handoff();assert.equal(Number(get('Ort')[1]),2);assert.deepEqual(travelByTurn.get(2),[2,8,2,10]);
    assert.equal(parents()[4],3,'two-edge move also starts at ordinary castle');
    assert.deepEqual(get('Ausgeruestet').map(Number),[0,0]);
    console.log('PASS territorial movement: both colors, ordinary start, two own free edges, neutral/enemy/occupied intermediate and destination blocked');return;
  }
  if(hotseat&&school==='movement-progress'){
    for(const name of ['Funken','WirtschaftsZug','Stiefel','Schild','Stab'])assert(!Object.hasOwn(vars,name),'obsolete economy variable '+name);
    assert(!rt.targets.some(t=>/Funken| kaufen$/.test(t.getName())));
    const handoff=async()=>{await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    assert.equal(Number(get('Eltern')[4]),0,'No two-edge travel across neutral sites');
    await begin(3);await solveScene();await solveSpirit();assert.equal(Number(get('Besitz')[2]),1);await click('Nächster Zug');await handoff();
    await click('Passen');await handoff();
    await begin(5);await solveScene();await solveSpirit();await click('Nächster Zug');await handoff();
    await click('Passen');await handoff();
    assert.equal(Number(get('Eltern')[0]),3);assert.equal(siteCostume(1),'1_2');
    await click(dest(1));await handoff();assert.equal(Number(get('Ort')[0]),1);
    vm.greenFlag();await phase('Modus');assert(!Object.hasOwn(vars,'Wegekunde')&&!Object.hasOwn(vars,'WegeStand'));assert.deepEqual(get('Ausgeruestet').map(Number),[0,0]);
    console.log('PASS real captures expand free movement, no economy variables or purchase targets, clean reset');return;
  }
  if(school==='boots'){
    const parents=()=>get('Eltern').map(Number);
    const position=()=>JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Versuche')]);
    const costume=n=>{const t=findTarget(rt,n);return t.getCostumes()[t.currentCostume].name};
    vars.Besitz.value=[1,2,...Array(28).fill(0)];
    for(const n of [3,5,13,17])vars.Besitz.value[n-1]=1;
    await refresh();
    assert.equal(parents()[12],0);assert.equal(parents()[10],0);
    assert.equal(siteCostume(3),'1_1');assert.equal(siteCostume(5),'1_2');
    authorGear(2);await equipOwnGear(2);
    const before=position();
    await putOnBoots();assert.equal(position(),before);
    assert.deepEqual(get('Ausgeruestet').map(Number),[4,0]);
    assert.equal(Number(get('Schutzmagie')[0]),1);
    assert.equal(costume('Eigene Ausrüstung'),'Stiefel');
    assert.equal(parents()[12],17);assert.equal(siteCostume(13),'1_2');
    assert.equal(parents()[10],3);assert.equal(siteCostume(11),'0_2');
    vars.Besitz.value[12]=2;await refresh();
    assert.equal(parents()[12],0,'Three half points plus an enemy endpoint exceed the budget');
    vars.Besitz.value[12]=1;
    for(const owner of [0,2,1]){
      vars.Besitz.value[4]=owner;vars.Ort.value[1]=owner===1?5:2;
      await refresh();assert.equal(parents()[16],0,'An intermediate is neutral, foreign or occupied');
      assert.equal(parents()[4],3,'That same site is still reachable as an endpoint');
    }
    vars.Ort.value[1]=17;await refresh();
    assert.equal(parents()[16],5,'An occupied own endpoint costs one after two half-point edges');
    assert.equal(parents()[12],0,'The occupied site cannot lead to another step');
    const blocked=position();
    await click(dest(13));await wait(()=>Number(get('Aktion'))===113);await sleep(50);
    assert.equal(get('Phase'),'Karte');assert.equal(position(),blocked);
    // An editable live change after highlighting cannot leave stale click legality.
    vars.Ort.value[1]=2;await refresh();assert.equal(siteCostume(13),'1_2');
    vars.Besitz.value[4]=0;
    await click(dest(13));await wait(()=>Number(get('Klick'))===0&&parents()[12]===0);
    assert.equal(Number(get('Zug')),1);assert.deepEqual(get('Ort').map(Number),[1,2]);
    vars.Besitz.value[4]=1;await refresh();
    const allOwned=get('Besitz').map(Number);
    await click(dest(13));await handover();
    assert.deepEqual(travelByTurn.get(1),[1,1,13,17,5,3]);
    assert.equal(Number(get('Ort')[0]),13);assert.deepEqual(get('Besitz').map(Number),allOwned);
    assert.equal(costume('Gegner Ausrüstung Karte'),'Stiefel');
    const redBefore=position();
    await click('08 Held Rot');await phase('Heldenwerkstatt');await click('Heldenwerkstatt Ausrüstung');await phase('Schmiede');
    await click('Werk Stiefel');await phase('WerkStiefel');await click('Stiefel anlegen');
    await wait(()=>Number(get('WerkMeldung'))===23);
    assert.deepEqual(get('Ausgeruestet').map(Number),[4,4]);
    await click('Stiefel ablegen');await wait(()=>Number(get('WerkMeldung'))===21);await returnFromWork();
    assert.deepEqual(get('Ausgeruestet').map(Number),[4,0]);assert.equal(position(),redBefore);
    await click('Passen');await handover();
    vars.Ort.value[0]=4;await refresh();
    await openBoots();await click('Stiefel ablegen');await wait(()=>Number(get('WerkMeldung'))===22);
    assert.equal(Number(get('Ausgeruestet')[0]),4);await returnFromWork();
    vars.Ort.value[0]=1;await refresh();
    // Switch back to a checked shield, then back to the boots.
    await equipOwnGear(2);assert.equal(parents()[12],0);await putOnBoots();
    vars.Besitz.value[16]=2;vars.GeistArtAmOrt.value[16]=1;vars.GeistAAmOrt.value[16]=3;vars.GeistBAmOrt.value[16]=4;
    await refresh();assert.equal(parents()[16],5);
    await begin(17);
    assert.deepEqual(travelByTurn.get(3),[1,1,17,5,3]);
    assert.deepEqual(get('Ort').map(Number),[1,2]);assert.equal(Number(get('Besitz')[16]),2);
    await solveScene();await phase('GeistDuell');
    assert.equal(Number(get('Besitz')[16]),2,'The target keeps its guard after the task until it is beaten');
    await solveSpirit();
    assert.equal(Number(get('Besitz')[16]),1);assert.equal(Number(get('Ort')[0]),17);
    assert.deepEqual(get('Besitz').map(Number),allOwned);
    assert(get('Versuche').every((v,i)=>i===16||Number(v)===0),'Only the endpoint rotates a task');
    console.log('PASS boots: both colors, own and opposing HUD, slot switch, removal, cost boundary, four edges, stale and illegal clicks, guarded endpoint only');return;
  }
  if(school==='heldenwerkstatt'){
    const blue=rt.targets.find(t=>t.getName()==='08 Held Blau'),red=rt.targets.find(t=>t.getName()==='08 Held Rot'),bot=rt.targets.find(t=>t.getName()==='Antibald');
    assert(blue&&red&&bot);
    assert.deepEqual(rt.targets.filter(t=>t.isOriginal).slice(1,3).map(t=>t.getName()),['08 Held Blau','08 Held Rot']);
    const costume=t=>t.getCostumes()[t.currentCostume].name;
    await wait(()=>blue.visible&&(hotseat?red.visible&&!bot.visible:bot.visible&&!red.visible));
    const gameState=()=>JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Runde'),get('Spieler'),[get('Funde1'),get('Funde2')],get('GeistArtAmOrt')]);
    const before=gameState();
    // Headless scratch-vm deliberately skips setSize without a renderer.
    // Observe the actual native size blocks; the official editor checks the visible scale.
    const requestedSize=()=>heroSizes.get(blue.getName());
    await click('Geistschmiede');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');await click('Heldenwerkstatt öffnen');await phase('Heldenwerkstatt');
    await wait(()=>blue.visible&&blue.x===-106&&requestedSize()===180&&!red.visible&&!bot.visible);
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
    await click('Heldenwerkstatt zurück');await phase('Karte');await wait(()=>blue.visible&&requestedSize()===31&&blue.x!==-106);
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
    rt._primitives.looks_setsizeto=originalHeroSize;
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
    assert.equal(get('Hinweis'),get('LogikHilfe')[Number(get('Aufgabe'))-1]);
    assert.ok(get('Hinweis').length>15);
    assert.deepEqual(get('LogikReihe').map(Number),initial);
    await solveScene();await phase('Feedback');assert.equal(get('WeltWandel'),'Begeistert');
    assert.equal(Number(get('Besitz')[n-1]),1);assert.equal(Number(get('Versuche')[n-1]),old);
    assert.equal(Number(get('ReparaturNaechste')[n-1]),2);
    // Next occupied variant fixture exercises the distinct free-tip UI.
    const round=Number(get('Runde'))+1;await click('Nächster Zug');await actorRound(round);
    vars.Ort.value[0]=origin;vars.Besitz.value[origin-1]=1;vars.Besitz.value[n-1]=2;
    vars.ReparaturAufgabe.value[n-1]=ids[2];vars.ReparaturNaechste.value[n-1]=0;
    await refresh();await begin(n);await phase('Aufgabe');assert.equal(Number(get('Aufgabe')),ids[2]);
    const finds=JSON.stringify([get('Funde1'),get('Funde2')]);
    await click('Tipp');await wait(()=>get('Hinweis')!=='');
    assert.equal(JSON.stringify([get('Funde1'),get('Funde2')]),finds);
    await solveScene();await phase('Feedback');assert.equal(Number(get('Besitz')[n-1]),1);
    const nextRound=Number(get('Runde'))+1;await click('Nächster Zug');await actorRound(nextRound);
    vars.Ort.value[0]=1;vars.Besitz.value[0]=1;vars.Besitz.value[2]=2;
    vars.ReparaturAufgabe.value[2]=Number(get('ReparaturPool')[2]);
    await refresh();await begin(3);await phase('Muffins');
    assert.deepEqual(get('Koerbe').map(Number),[11,0,0]);
    await click('Muffin prüfen');await wait(()=>get('Hinweis')==='Zähle je drei Muffins pro Korb. Was bleibt übrig?');
    await click('Muffin Blume');await phase('Blume');await click('Zurück');await phase('Muffins');
    assert.deepEqual(get('Koerbe').map(Number),[11,0,0]);
    await solveScene();await phase('Feedback');assert.deepEqual(get('Koerbe').map(Number),[3,3,3]);
    assert.equal(Number(get('MuffinVorrat')),2);assert.equal(Number(get('Besitz')[2]),1);
    vm.greenFlag();await phase('Modus');await wait(()=>get('ReparaturNaechste').length===30&&get('ReparaturNaechste').every(x=>Number(x)===0));
    console.log('PASS new card and quiz restoration, free hint, independent rotation and reset');return;
  }
  if(!hotseat&&['repair-catalog','repair-card-catalog'].includes(school)){
    const cardMode=school==='repair-card-catalog';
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
      if(!cardMode&&[3,5,8].includes(n))continue; // dedicated native activity scenarios
      const origin=Array.from({length:30},(_,i)=>i+1).find(i=>adjacent(i,n));assert(origin);
      // Isolated fixture for each actual, legal repair encounter.
      // Keep unique turn IDs; extend only the test's round limit.
      vars.Runde.value=1;vars.Ort.value=[origin,2];
      vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[origin-1]=1;vars.Besitz.value[n-1]=2;
      if(origin===2)vars.Besitz.value[1]=2; // origin can be a castle without changing it
      const task=cardMode?repairPool[(n-3)*3+1]:repairs[n-1];
      vars.ReparaturAufgabe.value[n-1]=task;
      await refresh();assert(siteCostume(n).endsWith('E'));
      const before=Number(get('Versuche')[n-1]);
      await begin(n);await phase(cardMode?'Logical':'Aufgabe');
      assert.equal(Number(get('Aufgabe')),task);
      if(cardMode){
        await click('Logik prüfen');await wait(()=>Number(get('LogikFehler'))>0);
        assert.equal(Number(get('Besitz')[n-1]),2);
      }
      await solveScene();await phase('Feedback');
      assert.equal(get('WeltWandel'),'Begeistert');assert.equal(Number(get('Besitz')[n-1]),1);
      assert.equal(Number(get('Versuche')[n-1]),before);
      // A real opponent turn follows; next fixture resets ownership only.
      const round=Number(get('Runde'))+1;await click('Nächster Zug');await actorRound(round);
    }
    console.log(cardMode?'PASS all 28 native repair-card encounters, failed attempt and correction':'PASS 25 authored restoration encounters, legal capture and independent visit rotation');return;
  }
  if(!hotseat&&['entgeisterung','mustergeist'].includes(school)){
    const pattern=school==='mustergeist',kind=pattern?5:4,costume='G'+kind;
    // A real opponent attack against a player-authored guardian. Only the
    // scenario's starting positions/ownership and chance outcomes are fixtures.
    for(const n of [9,10])vars.Besitz.value[n-1]=2;
    vars.Besitz.value[6]=1;vars.Besitz.value[21]=1;vars.Ort.value[0]=7;await refresh();
    await click('Geistschmiede');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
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
      if(Number(get('DuellAktiv'))===1&&Number(get('DuellArt'))===6&&Number(get('Ziel'))===22&&Number(get('DuellAngreifer'))===1){
        if(Number(args.FROM)===0&&Number(args.TO)===1)return 1; // public sunny seed
        if(Number(args.FROM)===1)return 1; // first legal easy policy choice
      }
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
  if(!hotseat&&school==='goose-transfer'){
    const t=rt.targets.find(x=>x.getName()==='12 Gans Blau'),bs=t.blocks._blocks;
    const def=name=>Object.values(bs).find(x=>x.opcode==='procedures_definition'&&bs[x.inputs.custom_block.block].mutation.proccode===name);
    const fields=name=>{
      const r=[];let id=def(name).next;
      while(id){const b=bs[id];r.push(bs[Object.values(b.inputs)[0].block].fields.TEXT);id=b.next}
      return r;
    };
    const route=fields('Meine Gansenroute'),reference=fields('Antibalds Gansenroute');
    assert.equal(route.length,6);assert.equal(reference.length,6);
    const red=rt.targets.find(x=>x.getName()==='12 Gans Rot'),redBefore=JSON.stringify(red.blocks._blocks);
    const refBefore=reference.map(f=>f.value);
    const edit=(a,z)=>{route[0].value=a;route[5].value=z;t.blocks.resetCache()};
    const board=()=>stage.getCostumes()[stage.currentCostume].name;
    const owners=()=>get('Besitz').slice();
    const snapshot=()=>JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Spieler')]);
    const run=async(x,y,error)=>{
      await click('Gans Programm');await wait(()=>Number(get('LernCodeFertig'))===1&&Number(get('GansX'))===x&&Number(get('GansY'))===y&&Number(get('GansFehler'))===error);
      assert.equal(Number(get('LernCodeAbbruch')),0);
    };
    // The setup only selects legal starting positions. First actual
    // ownership change is earned by the child's own executed program.
    vars.Ort.value=[10,22];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[9]=1;vars.Besitz.value[21]=2;
    await refresh();await begin(8);await phase('Gans');assert.equal(board(),'Gans Blau');
    const before=snapshot();await run(1,1,1);assert.equal(snapshot(),before);
    await click('Gans prüfen');await wait(()=>String(get('GansMeldung')).includes('noch nicht'));assert.equal(snapshot(),before);
    // Free guidance must not consume honey or a strategic turn.
    const honey=JSON.stringify([get('Funde1'),get('Funde2')]);await click('Gans Tipp');await wait(()=>get('Hinweis')==='Weiche aus. Plane bis zum Ziel.'&&get('GansMeldung')==='');assert.equal(JSON.stringify([get('Funde1'),get('Funde2')]),honey);assert.equal(Number(get('GansFehler')),1);assert.equal(snapshot(),before);
    edit('Norden','Süden');await run(4,1,0);assert.equal(Number(get('GansSchritte')),6);assert.equal(snapshot(),before);
    await click('Gans prüfen');await phase('Feedback');assert.equal(Number(get('Besitz')[7]),1);
    const learned=route.map(f=>f.value);
    // A real Antibald turn captures the just-restored site. Move Blue's
    // fixture position off the site so this checks the actual repair path
    // without depending on a random wind-duel outcome.
    vars.Ort.value=[10,22];vars.GegnerLetztesZiel.value=0;
    const rng=rt._primitives.operator_random;
    rt._primitives.operator_random=(a,u)=>Number(a.FROM)===1&&Number(a.TO)===100?1:rng(a,u);
    await click('Nächster Zug');await actorRound(2);
    assert.equal(Number(get('Besitz')[7]),2);assert.equal(Number(get('Ort')[1]),8);
    assert.equal(Number(get('ReparaturAufgabe')[7]),8);
    assert.deepEqual(route.map(f=>f.value),learned);
    // Arrange the heroes adjacent, without altering the curse or its task.
    // The actual recapture now requires the existing native repair board.
    vars.Ort.value[1]=22;await refresh();
    const rotation=Number(get('ReparaturNaechste')[7]),repair=Number(get('ReparaturAufgabe')[7]);
    await begin(8);await phase('Gans');assert.equal(board(),'Gans Reparatur Blau');
    const cursed=snapshot();
    // Deliberately break the unused reference: execution must use the
    // personal northern route, failing at the new rock rather than the
    // first reference instruction.
    reference[0].value='Westen';t.blocks.resetCache();
    await run(1,0,1);assert.equal(snapshot(),cursed);assert.deepEqual(route.map(f=>f.value),learned);
    await click('Gans prüfen');await wait(()=>String(get('GansMeldung')).includes('noch nicht'));assert.equal(snapshot(),cursed);
    assert.equal(Number(get('ReparaturNaechste')[7]),rotation);assert.equal(Number(get('ReparaturAufgabe')[7]),repair);
    await click('Gans Tipp');await wait(()=>get('Hinweis')==='Welche Reihe führt am Felsen vorbei?'&&get('GansMeldung')==='');assert.equal(Number(get('GansFehler')),1);assert.equal(JSON.stringify([get('Funde1'),get('Funde2')]),honey);
    edit('Süden','Norden');await run(4,1,0);assert.equal(Number(get('GansSchritte')),6);assert.equal(snapshot(),cursed);
    await click('Gans prüfen');await phase('Feedback');
    assert.equal(Number(get('Besitz')[7]),1);assert.equal(get('WeltWandel'),'Begeistert');
    assert.equal(Number(get('ReparaturNaechste')[7]),rotation);
    assert.deepEqual(route.map(f=>f.value),['Süden','Osten','Osten','Osten','Osten','Norden']);
    assert.equal(reference[0].value,'Westen');assert.deepEqual(reference.slice(1).map(f=>f.value),refBefore.slice(1));
    assert.equal(JSON.stringify(red.blocks._blocks),redBefore);
    rt._primitives.operator_random=rng;
    // New game clears only game state, not the personal native program.
    vm.greenFlag();await phase('Modus');assert.deepEqual(route.map(f=>f.value),['Süden','Osten','Osten','Osten','Osten','Norden']);
    assert.equal(JSON.stringify(red.blocks._blocks),redBefore);
    console.log('PASS K1: own north route captures ordinary Gansenpost; actual Antibald capture; same code fails at new rock; own south route restores; free help, no failed capture, stable repair rotation, reference unused, personal code survives restart and other colour unchanged');return;
  }
  if(!hotseat&&['repair-muffin','repair-goose','repair-runes'].includes(school)){
    const n={'repair-muffin':3,'repair-goose':8,'repair-runes':5}[school];
    vars.Ort.value[0]=({3:1,8:10,5:3})[n];vars.Besitz.value[vars.Ort.value[0]-1]=1;vars.Besitz.value[n-1]=2;
    if(n===3){vars.GeistArtAmOrt.value[2]=2;vars.GeistAAmOrt.value[2]=2;vars.GeistBAmOrt.value[2]=2}
    await refresh();assert(siteCostume(n).endsWith('E'));
    await begin(n);
    if(n===3){
      await phase('Muffins');assert.deepEqual(get('Koerbe').map(Number),[12,0,0]);assert.equal(Number(get('MuffinVorrat')),0);
      await click('Muffin prüfen');await wait(()=>get('Hinweis')==='Alle Körbe gleich voll? Ist der Vorrat leer?');
    }else if(n===8){
      await phase('Gans');await click('Gans Programm');await wait(()=>Number(get('GansFehler'))===1);
      // Correct the child's own route in the native editor model.
      const goose=rt.targets.find(t=>t.getName()==='12 Gans '+(Number(get('Spieler'))===1?'Blau':'Rot'));
      const blocks=goose.blocks._blocks;
      const def=Object.values(blocks).find(x=>x.opcode==='procedures_definition'&&blocks[x.inputs.custom_block.block].mutation.proccode==='Meine Gansenroute');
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
    const publicSprite=n=>/^(Ort \d+ |08 Held (Blau|Rot)$|Antibald$|Heldenzeichen (Blau|Rot)$|Wachen$|Zentrale Buchstabiene$|Blütenblatt 0$|Blütenblätter$|Rundenanzeige$|Reiseanzeige$|Blauer Besitz$|Roter Besitz$|Gegner-Ziel$|Gegner-Zugmeldung$)/.test(n);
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
    const solutions=await logicalSolutions(get('Loesung').length);
    rt._primitives.control_wait=(a,u)=>{
      if(active()){
        phases.push(get('Phase'));
        assert.equal(board(),'Karte');
        if(!attemptedInput){
          attemptedInput=true;
          for(const name of ['Passen','Antwort 1','Geist Antwort 1','Logik Karte 1','Blütenblatt 0','Karte Blüte wechseln','Karte neu','Karte löschen','Karte prüfen',dest(Number(get('Ort')[1]))]){
            const t=findTarget(rt,name);assert(t,name);
            rt.startHats('event_whenthisspriteclicked',null,t);
          }
        }
        if(get('Phase')==='Logical'){
          const solution=solutions[Number(get('Aufgabe'))];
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
      assert(!rt.targets.some(t=>t.visible&&/^Antwort \d+$|^Logik Karten$|^Geist Antworten$/.test(t.getName())));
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
    const before=JSON.stringify([get('Zug'),get('Ort'),get('Besitz')]);
    await phase('Karte');
    for(const name of ['Karte Blüte wechseln','Karte neu','Karte löschen','Karte prüfen']){const t=rt.targets.find(t=>t.getName()===name);assert(t,name);await wait(()=>t.visible)}
    for(const name of ['Karte Blume'])assert(!rt.targets.some(t=>t.getName()===name),name);
    await enter('ENTE');await click('Karte prüfen');await wait(()=>get('Funde1').includes('ENTE')&&get('Wort')==='');
    assert.equal(get('Funde1').length,1);
    await wait(()=>findTarget(rt,'Wortsammlung').getCostumes()[findTarget(rt,'Wortsammlung').currentCostume].name==='F1');
    await enter('ENTE');await click('Karte prüfen');await wait(()=>get('Wortmeldung')==='Schon gefunden'&&get('Wort')==='');assert.equal(get('Funde1').length,1);
    await enter('EN');await click('Karte Blüte wechseln');await wait(()=>Number(get('BlumenNr'))===2&&get('Wort')==='');
    assert.equal(Number(get('Blumenwahl')[0]),2);
    await enter('WALD');await click('Karte prüfen');await wait(()=>get('Funde1').includes('WALD')&&get('Wort')==='');assert.equal(get('Funde1').length,2);
    await enter('WA');await click('Wortsammlung');await phase('Wortsammlung');assert.deepEqual(get('Gefundene Wörter'),['WALD']);assert.equal(get('Wort'),'WA');
    await click('Wortsammlung zurück');await phase('Karte');assert.equal(get('Wort'),'WA');await click('Karte neu');await wait(()=>get('Wort')==='');
    await enter('WELT');await click('Karte prüfen');await wait(()=>get('Wortmeldung')==='Mittlerer Buchstabe fehlt');assert.equal(get('Wort'),'WELT');
    await click('Karte löschen');await wait(()=>get('Wort')==='WEL'&&get('Wortmeldung')==='');
    await click('Karte neu');await wait(()=>get('Wort')===''&&get('Wortmeldung')==='');
    await phase('Karte');assert.equal(Number(get('BlumenNr')),2);assert.equal(JSON.stringify([get('Zug'),get('Ort'),get('Besitz')]),before);
    await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
    assert.equal(Number(get('BlumenNr')),1);assert.deepEqual(get('Funde2'),[]);
    await click('Wortsammlung');await phase('Wortsammlung');assert.deepEqual(get('Gefundene Wörter'),[]);await click('Wortsammlung zurück');await phase('Karte');
    await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
    assert.equal(Number(get('BlumenNr')),2);assert.equal(get('Funde1').length,2);
    console.log('PASS independent flower selection, new word, duplicates, required centre, editable input');return;
  }
  if(['own-works','own-works-more','own-works-solo','own-works-wind'].includes(school)){
    const spoken=[];
    const say=rt._primitives.looks_say;
    rt._primitives.looks_say=(a,u)=>{if(u.target.getName().startsWith('Mein '))spoken.push([u.target.getName(),String(a.MESSAGE)]);return say(a,u)};
    const open=async(kind)=>{await click('Geistschmiede');await phase('Schmiede');await click(kind);};
    const owned=()=>JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('Spieler'),[get('Funde1'),get('Funde2')]]);
    const returnMap=async()=>{await click('Werk zurück');await phase('Schmiede');await click('Schmiede zurück');await phase('Karte')};
    const next=async()=>{await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    const pass=async()=>{await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte')};
    const workNames=['Blau','Rot'].flatMap(c=>['Mein Geist','Mein Schild','Mein Stab','Mein Werk'].map(n=>n+' '+c));
    assert.deepEqual(rt.targets.filter(t=>t.isOriginal).slice(3,11).map(t=>t.getName()),workNames);
    for(const n of workNames){const t=original(n);assert.equal(t.getCostumes().length,1);assert(t.getCostumes()[0].name.startsWith('Leer'));const d=Object.values(t.blocks._blocks).find(x=>x.opcode==='procedures_definition');assert.equal(d.next,null)}
    if(school==='own-works-wind'){
      assert(hotseat);
      // Map setup is the only injected game state. Create the guarding
      // puzzle and shield via actual new native code and ordinary controls.
      vars.Ort.value=[8,10];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[7]=1;vars.Besitz.value[9]=2;
      await refresh();
      const before=owned(),ghost=original('Mein Geist Blau'),gd=def(ghost,'Mein Geist');
      const plus=node(ghost,'operator_add',{}, {NUM1:input('NUM1',number(ghost,3)),NUM2:input('NUM2',number(ghost,4))});
      attach(ghost,gd,[call(ghost,'Plus %s + %s Lösung %s',[number(ghost,3),number(ghost,4),plus])]);
      ghost.getCostumes().push({...original('08 Held Blau').getCostumes()[0],name:'Mein Windwächter'});ghost.currentCostume=1;
      await open('Werk Geist');await phase('WerkGeist');await click('Werk einsetzen');await phase('GeistPlatz');await click(dest(8));await phase('Karte');
      const guard=()=>rt.targets.find(t=>!t.isOriginal&&t.getName()==='Mein Geist Blau'&&memberNumber(t,'Werkort')===8);
      await wait(()=>guard()?.visible);
      assert.equal(Number(get('GeistWerkAmOrt')[7]),1);assert.equal(Number(get('GeistArtAmOrt')[7]),1);
      const shield=original('Mein Schild Blau'),sd=def(shield,'Mein Schild %s');
      const danger=node(shield,'argument_reporter_string_number',field('VALUE','Gefahr'));
      const condition=node(shield,'operator_gt',{}, {OPERAND1:input('OPERAND1',danger),OPERAND2:input('OPERAND2',number(shield,1))});
      attach(shield,sd,[call(shield,'Schütze wenn %b',[condition])]);
      await open('Werk Gegenstand');await phase('WerkSchild');await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===6);await returnMap();
      assert.equal(owned(),before);
      assert.deepEqual(get('Ausgeruestet').map(Number),[2,0]);
      await pass();assert.equal(Number(get('Spieler')),2);
      await click(dest(8));await phase('GansenDuell');await gansSettled();
      assert.equal(Number(get('DuellAngreifer')),2);
      assert(!guard()?.visible&&!shield.visible,'Crafted guard and gear stay outside the wind board');
      for(const field of [8,10,9,14,9,10]){
        assert.equal(Number(get('GansDuellAmZug')),2);
        await gansTap(field);
        if(Number(get('GansDuellEnde'))===1)break;
        const [,pos]=gansState();await gansTap(gansField(pos[0]),true);
      }
      gansCheckEnd();assert.equal(Number(get('DuellSieger')),2);
      assert.equal(Number(get('DuellRotPunkte')),2);
      assert.deepEqual(get('DuellMagieGenutzt').map(Number),[0,0]);
      assert.deepEqual(get('Ausgeruestet').map(Number),[2,0]);
      assert.equal(Number(get('Besitz')[7]),1);
      await click('Gansenduell weiter');await solveScene();await phase('GeistDuell');
      assert.equal(get('GeistFrage'),'3 + 4 = ?');assert.equal(Number(get('Besitz')[7]),1);
      await click('Geist Antwort '+Number(get('GeistRichtig')));await phase('Feedback');
      assert.equal(Number(get('Besitz')[7]),2);assert.equal(Number(get('GeistWerkAmOrt')[7]),0);
      await next();await wait(()=>!guard());
      assert.deepEqual(get('EigenerSchild').map(Number),[1,0]);
      console.log('PASS integrated forge and wind: crafted guard and shield, actual red flight victory, no equipment cast, separate site challenge and authored puzzle before ownership, correct clone lifecycle');return;
    }
    if(school==='own-works-solo'){
      assert(!hotseat);
      await open('Werk Geist');await phase('WerkGeist');
      for(const wanted of [4,8,0]){await click('Geist Ideen');await wait(()=>Number(get('WerkHilfe'))===wanted)}
      const t=original('Mein Geist Blau');
      attach(t,def(t,'Mein Geist'),[call(t,'Frage %s Antwort %s',[text(t,'Wer quakt?'),text(t,'Frosch')])]);
      await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===13);
      assert.equal(get('Phase'),'WerkGeist');assert.equal(Number(get('GeistTestRichtig')),0);
      assert(get('GeistArtAmOrt').every(x=>Number(x)===0));
      console.log('PASS own works solo: public ideas only, arbitrary authored text guards rejected');return;
    }
    if(school==='own-works-more'){
      assert(hotseat);
      vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];for(const n of [3,4,7])vars.Besitz.value[n-1]=1;vars.Besitz.value[4]=2;
      await refresh();
      const t=original('Mein Geist Blau'),d=def(t,'Mein Geist');
      const disconnect=(target,definition)=>{
        if(definition.next){const old=target.blocks._blocks[definition.next];old.parent=null;old.topLevel=true;definition.next=null;target.blocks.resetCache()}
      };
      t.getCostumes().push({...original('08 Held Blau').getCostumes()[0],name:'Mein selbst gezeichneter Geist'});t.currentCostume=1;
      const specs=[
        {site:3,type:4,idea:4,proc:'Logik > %s und %s Lösung %s',values:[8,'gerade',10],wrong:[8,'gerade',9],params:[4,1],prompt:'Größer als 8 UND gerade',answer:10},
        {site:4,type:5,idea:8,proc:'Muster %s Schritt %s Lösung %s',values:[2,3,11],wrong:[2,3,10],params:[2,3],prompt:'Tanz: 2, 5, 8, ?',answer:11},
        {site:7,type:3,idea:12,proc:'Frage %s Antwort %s',values:['Wer quakt?','Frosch'],wrong:['?','Frosch'],params:[0,0],prompt:'Wer quakt?',answer:'Frosch'}
      ];
      const authored=(spec,values)=>{disconnect(t,d);attach(t,d,[call(t,spec.proc,values.map(v=>typeof v==='number'?number(t,v):text(t,v)))])};
      for(const spec of specs){
        await open('Werk Geist');await phase('WerkGeist');
        for(let i=4;i<=spec.idea;i+=4){await click('Geist Ideen');await wait(()=>Number(get('WerkHilfe'))===i)}
        await click('Werk Hilfe');await wait(()=>Number(get('WerkHilfe'))===spec.idea+1);
        authored(spec,spec.wrong);await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===2);
        assert.equal(get('Phase'),'WerkGeist');assert.equal(Number(get('GeistArtAmOrt')[spec.site-1]),0);
        authored(spec,spec.values);await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===(spec.type===3?19:3));
        assert.equal(Number(get('GeistArt')),spec.type);
        if(spec.type!==3){assert.equal(get('GeistFrage'),spec.prompt);assert.equal(Number(get('GeistSoll')),spec.answer)}
        else {assert.equal(get('GeistTextfrage'),spec.prompt);await click('Werk einsetzen');await wait(()=>Number(get('Aktion'))===336&&Number(get('WerkMeldung'))===19&&Number(get('LernCodeFertig'))===1);assert.equal(get('Phase'),'WerkGeist');assert.equal(Number(get('GeistArtAmOrt')[spec.site-1]),0);await returnMap();continue;}
         await click('Werk einsetzen');await phase('GeistPlatz');await click(dest(spec.site));await phase('Karte');
        assert.equal(Number(get('GeistArtAmOrt')[spec.site-1]),spec.type);assert.equal(Number(get('GeistWerkAmOrt')[spec.site-1]),1);
        assert.deepEqual([Number(get('GeistAAmOrt')[spec.site-1]),Number(get('GeistBAmOrt')[spec.site-1])],spec.params);
        await wait(()=>rt.targets.some(x=>!x.isOriginal&&x.getName()===t.getName()&&memberNumber(x,'Werkort')===spec.site&&x.visible));
      }
      assert.equal(Number(get('GeistArtAmOrt')[6]),0);
      // Own staff: actually construct expressions relative to the native
      // parameter Start. A prior skill bit must not authorize stale code.
      await open('Werk Stab');await phase('WerkStab');await click('Werk einsetzen');
      await wait(()=>Number(get('WerkMeldung'))===15&&Number(get('ZauberFehler'))===2);
      assert.equal(Number(get('Runenmagie')[0]),0);
      const staff=original('Mein Stab Blau'),sd=def(staff,'Mein Stab %s'),sb=staff.blocks._blocks,nums=[];
      // A hard-coded sample passes Start 2 but fails Start 4.
      attach(staff,sd,[4,6,8].map(n=>call(staff,'Rune %s',[number(staff,n)])));
      await click('Werk testen');await wait(()=>Number(get('ZauberEingabe'))===6&&Number(get('ZauberFehler'))===4&&Number(get('WerkMeldung'))===15);
      assert.equal(Number(get('Runenmagie')[0]),0);
      assert.equal(get('ZauberMeldung'),'Deine Runen: 4, 6, 8');
      const rune=(offset)=>{
        const arg=node(staff,'argument_reporter_string_number',field('VALUE','Start'));
        const n=number(staff,offset);nums.push(n);
        const plus=node(staff,'operator_add',{}, {NUM1:input('NUM1',arg),NUM2:input('NUM2',n,n)});
        return call(staff,'Rune %s',[plus]);
      };
      disconnect(staff,sd);attach(staff,sd,[2,4,7].map(rune));
      await click('Werk testen');await wait(()=>Number(get('ZauberEingabe'))===6&&Number(get('ZauberFehler'))===2&&Number(get('WerkMeldung'))===15);
      assert.equal(Number(get('Folge')[2]),11);
      sb[nums[2]].fields.NUM.value='6';staff.blocks.resetCache();
      await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===14);
      assert.deepEqual(get('Folge').map(Number),[6,8,10]);
      assert.equal(get('ZauberMeldung'),'');
      assert.equal(Number(get('Runenmagie')[0]),0);
      await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===16);
      assert.deepEqual(get('EigenerStab').map(Number),[1,0]);assert.deepEqual(get('Ausgeruestet').map(Number),[3,0]);
      staff.getCostumes().push({...original('08 Held Blau').getCostumes()[0],name:'Mein Zauberstab'});staff.currentCostume=1;
      await returnMap();
      const cast=async(bow,good)=>{
        vars.Ort.value=[3,5];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;await refresh();
        sb[nums[2]].fields.NUM.value=good?'6':'7';staff.blocks.resetCache();
        await click(dest(5));await phase('DuellPlan');
        if(bow){
          const dt=original('11 Duell Blau'),dd=def(dt,'Mein Duellprogramm');
          disconnect(dt,dd);
          attach(dt,dd,[call(dt,'Runenbogen %s dann %s',[text(dt,'rechts'),text(dt,'rechts')])]);
          await click('Duell Code');await phase('DuellCode');await click('Duell Code übernehmen');await phase('DuellPlan');
          assert.deepEqual(get('DuellPlanBlau').map(Number),[5,bowCode(2,2)]);
          await click('Duell planen');
        }else await planDuel([2,11]);
        await phase('DuellUebergabe');await click('Duell Übergabe');await phase('DuellPlan');await planDuel([5]);await phase('DuellErgebnis');
        const start=bow?6:7;
        assert.equal(Number(get('ZauberEingabe')),start);
        assert.deepEqual(get('Folge').map(Number),[start+2,start+4,start+(good?6:7)]);
        assert.equal(Number(get('DuellMagieGenutzt')[0]),1);
        assert.equal(Number(get('DuellBlauPunkte')),good?1:0,'Live authored staff controls direct and bow effect');
        assert.equal(Number(get('DuellSieger')),good?1:2);
        assert.equal(Number(get('Besitz')[4]),2);
        await click('Duell weiter');
        if(good){await solveScene();await solveSpirit();await next()}
        else {await phase('Uebergabe');await click('Übergabe');await phase('Karte')}
        assert.equal(Number(get('Spieler')),2);
        await pass();
      };
      await cast(false,false);await cast(false,true);await cast(true,false);await cast(true,true);
      // The two snapshots remain independent of later edits to the one
      // creator sprite. Challenge each from an adjacent map fixture.
      await pass();assert.equal(Number(get('Spieler')),2);
      for(const spec of specs){
        const edge=get('KanteA').map(Number).map((a,i)=>[a,Number(get('KanteB')[i])]).find(e=>e.includes(spec.site)&&!e.includes(5));
        assert(edge);
        vars.Ort.value=[5,edge[0]===spec.site?edge[1]:edge[0]];await refresh();
        await click(dest(spec.site));await solveScene();
                 if(spec.type!==3){await phase('GeistDuell');assert.equal(get('GeistFrage'),spec.prompt);await click('Geist Antwort '+Number(get('GeistRichtig')))}
await phase('Feedback');assert.equal(Number(get('Besitz')[spec.site-1]),2);assert.equal(Number(get('GeistWerkAmOrt')[spec.site-1]),0);
        await next();await pass();
      }
      console.log('PASS unified forge: native logic/pattern guards and free text practice, independent snapshots and real captures, own live staff direct/bow rejected and restored, no additional lesson gate');return;
    }
    vars.Ort.value=[3,5];vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[2]=1;vars.Besitz.value[4]=2;vars.Besitz.value[3]=1;await refresh();
    const before=owned();
    await open('Werk Geist');await phase('WerkGeist');await wait(()=>original('Mein Geist Blau').visible);
    assert(!original('Mein Geist Rot').visible);
    await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===2);
    assert.equal(get('Phase'),'WerkGeist');assert.equal(owned(),before);
    await click('Werk Hilfe');await wait(()=>Number(get('WerkHilfe'))===1);
    const ghost=original('Mein Geist Blau'),gd=def(ghost,'Mein Geist'),bs=ghost.blocks._blocks;
    const a=number(ghost,3),b=number(ghost,4),plus=number(ghost,8),y=number(ghost,0);
    const sum=node(ghost,'operator_add',{}, {NUM1:input('NUM1',plus,plus),NUM2:input('NUM2',y,y)});
    const msg=text(ghost,'Ich bin mein eigener Geist!');
    const hello=node(ghost,'looks_say',{}, {MESSAGE:input('MESSAGE',msg,msg)});
    const puzzle=call(ghost,'Plus %s + %s Lösung %s',[a,b,sum]);
    attach(ghost,gd,[hello,puzzle]);
    // Create a different visible costume in this VM fixture; the separate
    // official editor test draws an entirely new costume through the GUI.
    ghost.getCostumes().push({...original('08 Held Blau').getCostumes()[0],name:'Mein selbst gestalteter Geist'});
    ghost.currentCostume=1;
    await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===2&&Number(get('GeistErwartet'))===8);
    assert.equal(get('Phase'),'WerkGeist');assert.equal(owned(),before);
    bs[plus].fields.NUM.value='3';bs[y].fields.NUM.value='4';ghost.blocks.resetCache();
    await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===3);
    assert.equal(get('GeistFrage'),'3 + 4 = ?');assert.equal(Number(get('GeistSoll')),7);assert.equal(Number(get('GeistErwartet')),7);
    assert(spoken.some(x=>x[1]==='Ich bin mein eigener Geist!'));
    // Insert after actual successful run. No separate exercise gate.
    await click('Werk einsetzen');await phase('GeistPlatz');await click(dest(3));await phase('Karte');
    assert.equal(Number(get('GeistWerkAmOrt')[2]),1);assert.equal(Number(get('GeistArtAmOrt')[2]),1);assert.equal(Number(get('GeistAAmOrt')[2]),3);assert.equal(Number(get('GeistBAmOrt')[2]),4);
    const ownGuard=()=>rt.targets.find(t=>!t.isOriginal&&t.getName()==='Mein Geist Blau'&&memberNumber(t,'Werkort')===3);
    await wait(()=>ownGuard()?.visible);
    assert.equal(ownGuard().getCostumes()[ownGuard().currentCostume].name,'Mein selbst gestalteter Geist');
    assert.equal(guardCostume(3),'Eigen');assert.equal(owned(),before);
    // Edits to the work must not rewrite earlier validated puzzles.
    bs[a].fields.NUM.value='5';bs[plus].fields.NUM.value='5';ghost.blocks.resetCache();
    await open('Werk Geist');await phase('WerkGeist');await click('Werk einsetzen');await phase('GeistPlatz');await click(dest(4));await phase('Karte');
    assert.equal(Number(get('GeistAAmOrt')[2]),3);assert.equal(Number(get('GeistAAmOrt')[3]),5);
     bs[a].fields.NUM.value='6';bs[plus].fields.NUM.value='6';ghost.blocks.resetCache();
     ghost.getCostumes().push({...original('08 Held Blau').getCostumes()[0],name:'Mein verbesserter Geist'});ghost.currentCostume=2;
     await open('Werk Geist');await phase('WerkGeist');await click('Werk einsetzen');await phase('GeistPlatz');await click(dest(4));await phase('Karte');
     assert.equal(Number(get('GeistAAmOrt')[2]),3);assert.equal(Number(get('GeistAAmOrt')[3]),6);
     const updated=()=>rt.targets.filter(t=>!t.isOriginal&&t.getName()==='Mein Geist Blau'&&memberNumber(t,'Werkort')===4);
     await wait(()=>updated().length===1&&updated()[0].visible);
     assert.equal(updated()[0].getCostumes()[updated()[0].currentCostume].name,'Mein verbesserter Geist');
     assert.equal(owned(),before);
    // Timeout on an actual newly assembled forever loop cannot produce a
    // successful test, and the same empty-body frame can be edited again.
    const old=gd.next,loop=node(ghost,'control_forever');gd.next=loop;bs[loop].parent=gd.id;ghost.blocks.resetCache();
    await open('Werk Geist');await phase('WerkGeist');await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===4);
    gd.next=old;delete bs[loop];ghost.blocks.resetCache();
    assert.equal(Number(get('GeistTestRichtig')),0);assert.equal(owned(),before);await returnMap();
    // A genuinely authored conditional rule produces a real equipped shield.
    await open('Werk Gegenstand');await phase('WerkSchild');await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===5);
    assert.equal(Number(get('Schutzmagie')[0]),0);
    const shield=original('Mein Schild Blau'),sd=def(shield,'Mein Schild %s'),sb=shield.blocks._blocks;
    const danger=node(shield,'argument_reporter_string_number',field('VALUE','Gefahr'));
    const threshold=number(shield,2);
    const condition=node(shield,'operator_gt',{}, {OPERAND1:input('OPERAND1',danger,null),OPERAND2:input('OPERAND2',threshold,threshold)});
    attach(shield,sd,[call(shield,'Schütze wenn %b',[condition])]);
    await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===5&&Number(get('ZauberFehler'))===3);
    assert.equal(Number(get('EigenerSchild')[0]),0);
    // A rule that wrongly protects at danger 1 passes the old single test.
    sb[threshold].fields.NUM.value='0';shield.blocks.resetCache();
    await click('Werk testen');await wait(()=>Number(get('ZauberEingabe'))===4&&Number(get('WerkMeldung'))===5&&Number(get('ZauberFehler'))===2);
    assert.equal(Number(get('Schutzmagie')[0]),0);
    assert.equal(get('ZauberMeldung'),'Dein Schild schützt.');
    sb[threshold].fields.NUM.value='1';shield.blocks.resetCache();
    await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===9);
    assert.equal(Number(get('Schutzmagie')[0]),0);
    assert.equal(get('ZauberMeldung'),'');
    await click('Werk einsetzen');await wait(()=>Number(get('WerkMeldung'))===6);
    assert.deepEqual(get('EigenerSchild').map(Number),[1,0]);assert.deepEqual(get('Ausgeruestet').map(Number),[2,0]);
    await returnMap();
    // Free native work, not a skill. It appears next to the hero and runs
    // the very same child-written program on an actual map click.
    await open('Werk Frei');await phase('WerkFrei');
    const free=original('Mein Werk Blau'),fd=def(free,'Mein Werk'),ft=text(free,'Mein freies Werk lebt!');
    attach(free,fd,[node(free,'looks_say',{}, {MESSAGE:input('MESSAGE',ft,ft)})]);
    await click('Werk testen');await wait(()=>Number(get('WerkMeldung'))===1);assert(spoken.some(x=>x[1]==='Mein freies Werk lebt!'));
    free.getCostumes().push({...original('08 Held Blau').getCostumes()[0],name:'Mein Begleiter'});free.currentCostume=1;
    await click('Werk einsetzen');await phase('Karte');await wait(()=>free.visible);
    assert.deepEqual(get('EigenesWerk').map(Number),[1,0]);
    const count=spoken.length;await click('Mein Werk Blau');await wait(()=>spoken.length>count);
    assert.equal(owned(),before);
    // Stronger end-to-end proof than a primitive-hook observation: a
    // valid crafted shield is edited AFTER equipping. The same actual
    // arena route must fail, then succeed after correcting the live code.
    const cast=async()=>{
      await click(dest(5));await phase('DuellPlan');
      await planDuel([1,7,2,3,3]);await phase('DuellUebergabe');
      await click('Duell Übergabe');await phase('DuellPlan');await planDuel([5]);await phase('DuellErgebnis');
      assert.equal(Number(get('ZauberEingabe')),2);
      assert.equal(Number(get('LernCodeFertig')),1);
      assert.equal(Number(get('DuellMagieGenutzt')[0]),1);
    };
    const duelStart=get('Ort').map(Number);
    sb[threshold].fields.NUM.value='2';shield.blocks.resetCache();
    await cast();
    assert.equal(Number(get('ZauberAntwort')),0);
    assert.deepEqual(get('DuellRunen').map(Number),[0,0,0],'Edited live rule cannot cross the curse with old equipment permission');
    assert.equal(Number(get('DuellSieger')),2);
    await click('Duell weiter');await phase('Uebergabe');await click('Übergabe');await phase('Karte');await pass();
    // The beaten attacker fell back; same start for the second attempt.
    vars.Ort.value=[...duelStart];await refresh();
    sb[threshold].fields.NUM.value='1';shield.blocks.resetCache();
    await cast();
    assert.equal(Number(get('ZauberAntwort')),1);
    assert.deepEqual(get('DuellRunen').map(Number),[1,1,1],'Corrected live rule crosses the curse');
    await click('Duell weiter');await solveScene();await solveSpirit();await next();
    // Red gets its own, still-empty frame. The old blue ghost snapshot is
    // genuinely challenged on capture and cleared together with its clone.
    assert.equal(Number(get('Spieler')),2);
    vars.Ort.value=[1,5];vars.Besitz.value[4]=2;await refresh();
    await open('Werk Geist');await phase('WerkGeist');
    assert.equal(def(original('Mein Geist Rot'),'Mein Geist').next,null);await returnMap();
    await click(dest(3));await solveScene();await phase('GeistDuell');
    assert.equal(get('GeistFrage'),'3 + 4 = ?');await click('Geist Antwort '+Number(get('GeistRichtig')));await phase('Feedback');
    assert.equal(Number(get('Besitz')[2]),2);assert.equal(Number(get('GeistWerkAmOrt')[2]),0);
    await wait(()=>!ownGuard());
    console.log('PASS own works: blank native code, actual new blocks, validation and timeout, authored guard clone and immutable puzzle, live shield rule, free companion, independent colours and capture');return;
  }
  if(hotseat&&school==='forge-timeout'){
    vars.Besitz.value[2]=1;vars.Ort.value[0]=3;await refresh();
    const snapshot=()=>JSON.stringify([get('Ort'),get('Besitz'),get('Zug'),get('GeistArtAmOrt')]);
    const baseline=snapshot();
    await click('Geistschmiede');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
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
      await click(dest(n));await wait(()=>['Aufgabe','Muffins','Gans','Logical','DuellPlan'].includes(get('Phase')));
      if(get('Phase')==='DuellPlan')await hotseatAttackerWins();
      await solveScene();
    };
    const capture=async(n)=>{await task(n);await phase('Feedback');assert.equal(Number(get('Besitz')[n-1]),Number(get('Spieler')));await turn()};
    for(const n of [19,9,5,7,17,15,13,14])await capture(n);
    const turnBefore=Number(get('Zug'));
    await click('Geistschmiede');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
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
    await click(dest(14));await wait(()=>Number(get('Aktion'))===114&&get('GeistMeldung')==='Wähle deinen Ort. Dein Geist bleibt dort.');assert.equal(Number(get('GeistArtAmOrt')[13]),0);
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
      await click('Geistschmiede');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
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
    await phase('Karte');assert.equal(Number(get('GeistArtAmOrt')[12]),4);
     await openLogic();await click('Geist stationieren');await phase('GeistPlatz');await click(dest(17));await phase('Karte');assert.equal(Number(get('GeistArtAmOrt')[16]),4);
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
    await click('Geistschmiede');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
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
         assert.equal(Number(get('GeistArtAmOrt')[12]),0);
     assert(!rt.targets.find(x=>x.getName()==='Geist stationieren').visible);
     await click('Zur Werkstatt');await phase('SchmiedeBeispiele');await click('Beispiele zurück');await phase('Schmiede');await click('Schmiede zurück');await phase('Karte');
     await pass();
     // Own site 17 is too close to the lost duel at 13; Blue fell back to 19.
     {const d=(a,b)=>Number(get('Kartendistanzen')[(a-1)*30+b-1]);assert(d(13,17)<3&&d(13,19)>=3);}
     assert.equal(Number(get('Ort')[0]),19);vars.Ort.value[0]=17;await refresh();
     await task(13);await phase('Feedback');assert.equal(Number(get('Besitz')[12]),1);assert.equal(Number(get('GeistArtAmOrt')[12]),0);
     console.log('PASS native text exercise, typed answer and no blocking guard');
    // Beaten Red fell back as well; return it next to 13 for the logic guard.
    await turn();vars.Ort.value[1]=14;await refresh();await task(13);await phase('Feedback');await turn();await pass();await task(17);await phase('GeistDuell');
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
      await click(dest(n));await phase('Aufgabe');
      assert.deepEqual(get('Route').map(Number),[n]);
      await click('Antwort '+Number(get('Loesung')[Number(get('Aufgabe'))-1]));await phase('Feedback');
      assert.equal(Number(get('Ort')[actor-1]),n);
      await click('Nächster Zug');await handoff();
    };
    await capture(19);await pass();await capture(5);await pass();
    // Two owned free edges are legal; a two-edge path through neutral territory is not.
    assert.equal(Number(get('Ort')[0]),5);
    const turn=Number(get('Zug'));
    assert.equal(Number(get('Eltern')[0]),19);assert.equal(Number(get('Eltern')[10]),0);
    await click(dest(11));await sleep(180);assert.equal(get('Phase'),'Karte');assert.equal(Number(get('Ort')[0]),5);
    assert.equal(Number(get('Zug')),turn);
    // Word/flower interaction never grants a second movement or uses a turn.
    const nextFlower=Number(get('BlumenNr'))%12+1;
    await click('Karte Blüte wechseln');await wait(()=>Number(get('BlumenNr'))===nextFlower);await phase('Karte');assert.equal(Number(get('Zug')),turn);
    const first=rt.targets.find(t=>t.getName()===dest(19)),second=rt.targets.find(t=>t.getName()===dest(17));
    rt.startHats('event_whenthisspriteclicked',null,first);rt.startHats('event_whenthisspriteclicked',null,second);
    await handoff();assert.equal(Number(get('Ort')[0]),19);assert.equal(Number(get('Zug')),turn+1);
    await pass();
    await click(dest(1));await handoff();assert.equal(Number(get('Ort')[0]),1);await pass();
    const before=Number(get('Zug'));
    await click(dest(4));await phase('Aufgabe');
    await click('Antwort '+(Number(get('Loesung')[Number(get('Aufgabe'))-1])%3+1));await phase('Feedback');
    assert.equal(Number(get('Ort')[0]),1);await click('Nächster Zug');await handoff();
    assert.equal(Number(get('Zug')),before+1);
    console.log('PASS one destination per turn; legal owned transit, distant rejection, double-click, flower and failure');return;
  }
  if(hotseat&&school==='logical'){
    // Set up the first logical rotation slot, then use only actual sprite clicks.
    const expected=pools.slice(offsets[3]-1,offsets[3]-1+counts[3]);
    const index=expected.findIndex(id=>Number(get('LogikAnzahl')[id-1])===4);
    assert(index>=0);get('Versuche')[3]=index;
    await click(dest(4));await phase('Logical');
    const beforeTurn=Number(get('Zug')), beforeOwner=Number(get('Besitz')[3]);
    const learned=Number(get('Aufgabe'))-1, taskCount=get('Loesung').length;
    assert.equal(Number(get('LernPruefungen')[learned]),0);
    const initial=get('LogikReihe').map(Number);assert.notDeepEqual(initial,[1,2,3,4]);
    await click('Logik prüfen');await wait(()=>Number(get('LogikFehler'))>0);
    assert.equal(get('Phase'),'Logical');assert.equal(Number(get('Zug')),beforeTurn);assert.equal(Number(get('Besitz')[3]),beforeOwner);
    await click('Logik Tipp');await wait(()=>Number(get('Aktion'))===206&&Number(get('Klick'))===0);
    assert.equal(get('Hinweis'),get('LogikHilfe')[Number(get('Aufgabe'))-1]);
    assert.ok(get('Hinweis').length>15);
    assert.deepEqual(get('LogikReihe').map(Number),initial);
    await click('Logik Blume');await phase('Blume');await click('Zurück');await phase('Logical');
    assert.deepEqual(get('LogikReihe').map(Number),initial);
    for(let i=1;i<=4;i++){
      const order=get('LogikReihe').map(Number);
      if(order[i-1]===i)continue;
      const j=order.indexOf(i)+1;
      await click('Logik Karte '+i);await wait(()=>Number(get('LogikAuswahl'))===i);
      await click('Logik Karte '+j);await wait(()=>Number(get('LogikAuswahl'))===0&&Number(get('LogikReihe')[i-1])===i);
      assert.equal(get('Hinweis'),get('LogikHilfe')[Number(get('Aufgabe'))-1]);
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
  if(hotseat&&school==='interactive-adventure'){
    const ids=await pythonJson('import json;from logicals import REPLACEMENTS;print(json.dumps(list(REPLACEMENTS)))');
    const run=async(task,side)=>{
      const idx=pools.indexOf(task),site=offsets.findIndex((o,i)=>idx>=o-1&&idx<o-1+counts[i])+1;
      assert(site>2);
      const enemy=3-side;
      const origin=Array.from({length:30},(_,i)=>i+1).find(n=>n!==enemy&&adjacent(n,site));
      assert(origin);
      vars.Besitz.value=[1,2,...Array(28).fill(0)];vars.Besitz.value[origin-1]=side;
      vars.Ort.value=side===1?[origin,2]:[1,origin];
      vars.Spieler.value=side;vars.Versuche.value[(side-1)*30+site-1]=idx-offsets[site-1]+1;
      await refresh();await begin(site);
      const phaseName=task===65?'Muffins':task===60?'Gans':'Logical';
      await phase(phaseName);assert.equal(Number(get('Aufgabe')),task);
      const learned=(side-1)*get('Loesung').length+task-1;
      const old=Number(get('LernPruefungen')[learned]);
      if(phaseName==='Logical'){
        const cards=get('LogikReihe').map(Number);
        assert.equal(new Set(cards).size,Number(get('LogikN')));
        for(let i=1;i<=cards.length;i++){
          const card=findTarget(rt,'Logik Karte '+i);
          await wait(()=>card.visible);
          const name='K'+get('LogikKarten')[(task-1)*4+cards[i-1]-1];
          assert.equal(card.getCostumes()[card.currentCostume].name,name);
        }
        await click('Logik prüfen');await wait(()=>Number(get('LogikFehler'))>0&&Number(get('LernPruefungen')[learned])===old+1);
        assert.equal(Number(get('Besitz')[site-1]),0);
      }else if(phaseName==='Muffins'){
        assert.equal(Number(get('MuffinVorrat')),10);
        for(let i=1;i<=3;i++)for(let j=1;j<=2;j++){
          await click('Korb '+i);await wait(()=>Number(get('Koerbe')[i-1])===j);
        }
        await click('Muffin prüfen');await wait(()=>Number(get('LernPruefungen')[learned])===old+1);
        assert.equal(get('Phase'),'Muffins');assert.equal(Number(get('MuffinVorrat')),4);
        await click('Muffin Blume');await phase('Blume');await click('Zurück');await phase('Muffins');
        await wait(()=>stage.getCostumes()[stage.currentCostume].name==='Muffins Teilen');
      }else{
        await wait(()=>stage.getCostumes()[stage.currentCostume].name==='Gans Reparatur '+(side===1?'Blau':'Rot'));
        await click('Gans Norden');await wait(()=>Number(get('GansY'))===0);
        await click('Gans Osten');await wait(()=>Number(get('GansX'))===1);
        await click('Gans Osten');await wait(()=>Number(get('GansFehler'))===1);
        assert.equal(Number(get('GansX')),1);
        await click('Gans prüfen');await wait(()=>Number(get('LernPruefungen')[learned])===old+1);
        await click('Gans Neustart');await wait(()=>Number(get('GansX'))===0&&Number(get('GansY'))===1&&Number(get('GansFehler'))===0);
      }
      await solveScene();await phase('Feedback');
      assert.equal(Number(get('Besitz')[site-1]),side);
      assert.equal(Number(get('LernPruefungen')[learned]),old+2);
      assert.equal(Number(get('LernErfolge')[learned]),1);
      if(task===65)assert.equal(Number(get('MuffinVorrat')),1);
      await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
      console.log('PASS adventure task',task,'site',site,'side',side);
    };
    for(const [i,task] of [...ids.filter(x=>x!==61&&x!==64),65,60].entries())await run(task,i%2+1);
    console.log('PASS interactive adventure all 28 non-castle replacements, failure then valid solution');return;
  }
  if(hotseat&&school==='humor'){
    const ids=[],scenes=[];
    const libraryCount=counts[3];
    const expected=pools.slice(offsets[3]-1,offsets[3]-1+libraryCount);
    const stage=rt.getTargetForStage();const scene=()=>stage.getCostumes()[stage.currentCostume].name;
    // First wrong answer: hint, same task next visit. Second: resolution, then rotation.
    // Logicals rotate after giving up. A task failed before resolves immediately.
    const firstRounds=()=>scenes[0]==='Logical'?1:2;
    for(let guard=0;guard<libraryCount*2+2;guard++){
      if(new Set(ids).size===libraryCount&&ids.filter(x=>x===expected[0]).length>firstRounds())break;
      await click(dest(4));
      await wait(()=>['Aufgabe','Logical'].includes(get('Phase')));
      const id=Number(get('Aufgabe'));ids.push(id);
      if(get('Phase')==='Logical'){await click('Logik aufgeben');await phase('Feedback');scenes.push('Logical');}
      else{
        if(ids.slice(0,-1).includes(id)){
          // A retried failed task: its hint is free, it was already shown.
          const honey=JSON.stringify([get('Funde1'),get('Funde2')]);await click('Tipp');await wait(()=>get('Hinweis')===get('Tipp')[id-1]);
          assert.equal(JSON.stringify([get('Funde1'),get('Funde2')]),honey);
        }
        await click('Antwort '+(Number(get('Loesung')[id-1])%3+1));await phase('Feedback');scenes.push(scene());
        // Generic feedback backdrop; the task-specific text is the native speech bubble.
        const speaker=findTarget(rt,'Rückmeldung'),bubble=()=>speaker.getCustomState('Scratch.looks')?.text;
        const said={Falsch:'Tipp: '+get('Tipp')[id-1],Aufloesung:get('Aufloesungstext')[id-1]}[scene()];
        if(said){await wait(()=>speaker.visible&&bubble()===said);assert(said.length>8)}}
      assert.equal(Number(get('Richtig')),0);
      await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
      await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
    }
    const want=[],wantScenes=[];
    for(const id of expected){
      if(scenes[ids.indexOf(id)]==='Logical'){want.push(id);wantScenes.push('Logical');}
      else{want.push(id,id);wantScenes.push('Falsch','Aufloesung');}
    }
    want.push(expected[0]);wantScenes.push(wantScenes[0]==='Logical'?'Logical':'Aufloesung');
    assert.deepEqual(ids,want);assert.deepEqual(scenes,wantScenes);
    assert.deepEqual(expected.map(id=>[get('Option1')[id-1],get('Option2')[id-1],get('Option3')[id-1]].sort()).filter(o=>o.includes('Biene')),[['Biene','Bihne','Bine']]);
    console.log('PASS complete native library rotation with authored riddles and per-player cycle');return;
  }
  // Neutral, common central flower; opening never changes strategic turn.
  assert.equal(get('Phase'),'Karte');assert.equal(get('Besitz').length,30);
  const indices=[1,2,3,4,0]; // KARTE
  for(const i of indices){let old=String(get('Wort'));await click('Blütenblatt '+i);await wait(()=>String(get('Wort')).length===old.length+1)}
  await click('Karte prüfen');await wait(()=>get('Funde1').length===1);
  await phase('Karte');assert.equal(Number(get('Spieler')),1);
  const owners=JSON.stringify(get('Besitz'));
  await click(dest(7));await sleep(150);assert.equal(get('Phase'),'Karte');assert.equal(JSON.stringify(get('Besitz')),owners);
  await click(dest(3));await phase('Muffins');
  {
    await click('Muffin Tipp');await wait(()=>get('Hinweis')!=='');assert.equal(get('Funde1').length,1);
    await click('Korb plus 1');await wait(()=>Number(get('Koerbe')[0])===1);
    await click('Korb minus 1');await wait(()=>Number(get('Koerbe')[0])===0);
    await click('Muffin prüfen');await wait(()=>get('Hinweis')==='Alle Körbe gleich voll? Ist der Vorrat leer?');
    assert.equal(get('Phase'),'Muffins');assert.equal(Number(get('Besitz')[2]),0);
    for(let i=1;i<=3;i++)for(let n=1;n<=4;n++){await click('Korb '+i);await wait(()=>Number(get('Koerbe')[i-1])===n)}
    assert.notEqual(get('Hinweis'),'Alle Körbe gleich voll? Ist der Vorrat leer?');await click('Muffin Blume');await phase('Blume');await click('Zurück');await phase('Muffins');assert.deepEqual(get('Koerbe').map(Number),[4,4,4]);
    await click('Muffin prüfen');
  }
  await phase('Feedback');assert.equal(Number(get('Besitz')[2]),1);assert.equal(Number(get('Ort')[0]),3);
  await click('Nächster Zug');
  if(hotseat){await phase('Uebergabe');assert.equal(Number(get('Spieler')),2);await click('Übergabe');await phase('Karte');
   assert.equal(get('Funde2').length,0);await click(dest(9));await phase('Aufgabe');
   const wrong=Number(get('Loesung')[Number(get('Aufgabe'))-1])%3+1;
   await click('Antwort '+wrong);await phase('Feedback');assert.equal(Number(get('Besitz')[8]),0);assert.equal(Number(get('Ort')[1]),2);
   await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   assert.equal(Number(get('Spieler')),1);assert.equal(Number(get('Runde')),2);
   // Beginner workshop: no editor, no mandatory manual wrong answer.
   const before=Number(get('Zug'));
   await click('Geistschmiede');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
   await click('Schmiede weiter');await phase('GeistProbe');await wait(()=>Number(get('GeistTestFalsch'))===1);
   assert.equal(Number(get('GeistTestRichtig')),0);
   assert.equal(Number(get('GeistArt')),1);assert(Number(get('GeistSoll'))<=6);
   await click('Geist Antwort '+Number(get('GeistRichtig')));await wait(()=>Number(get('GeistTestRichtig'))===1);
   await click('Geist stationieren');await phase('GeistPlatz');await click(dest(3));await phase('Karte');
   assert.equal(Number(get('GeistArtAmOrt')[2]),1);assert.equal(Number(get('Zug')),before);
   console.log('PASS beginner workshop: observe, answer, station without editor');
   // Player 1 passes; player 2 can take Wasserwerk then reach Gansenpost.
   await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   await click(dest(10));await phase('Aufgabe');
   await click('Antwort '+Number(get('Loesung')[Number(get('Aufgabe'))-1]));await phase('Feedback');await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   await click('Passen');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   await click(dest(8));await phase('Gans');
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
   assert.equal(Number(get('Sieg')),0);
  } else {
    await waitWithDuels(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Runde'))===2);assert.equal(Number(get('Zug')),3);
    const trace=[],preparations=[];
    let placedHomeGuard=false;
    const prepareProbeGear=async()=>{
      if(!probe||probe.gear==='none')return;
      const origin=Number(get('Ort')[0]),enemy=Number(get('Ort')[1]);
      if(Number(get('Besitz')[origin-1])!==1)return;
      const distance=Number(get('Kartendistanzen')[(origin-1)*30+enemy-1]);
      const choice=probe.gear==='mixed'?(distance<=2?'shield':'staff'):probe.gear;
      const [kind,skill,label]=choice==='shield'?[2,'Schutzmagie','Schild']:[3,'Runenmagie','Stab'];
      const learned=Number(get(skill)[0])===1;
      if(!Number(get(kind===2?'EigenerSchild':'EigenerStab')[0]))authorGear(kind);
      if(Number(get('Ausgeruestet')[0])!==kind)await equipOwnGear(kind);
      preparations.push({round:Number(get('Runde')),choice,learned:!learned});
    };
    const prepareProbeGuard=async()=>{
      if(!probe||probe.guard==='none'||(probe.guard==='home'&&placedHomeGuard))return;
      const enemy=Number(get('Ort')[1]);
      const near=Array.from({length:28},(_,j)=>j+3).filter(n=>Number(get('Besitz')[n-1])===1&&Number(get('GeistArtAmOrt')[n-1])===0&&(probe.guard==='front'?Number(get('Kartendistanzen')[(enemy-1)*30+n-1])<=3:adjacent(1,n)));
      if(!near.length)return;
      const dist=n=>Number(get('Kartendistanzen')[(enemy-1)*30+n-1]);
      const site=near.sort((a,b)=>dist(a)-dist(b)||a-b)[0],turn=Number(get('Zug'));
      await click('Geistschmiede');await phase('Schmiede');await click('Schmiede Beispiele');await phase('SchmiedeBeispiele');
      await click('Schmiede weiter');await phase('GeistProbe');await wait(()=>Number(get('GeistTestFalsch'))===1);
      await click('Geist Antwort '+Number(get('GeistRichtig')));await wait(()=>Number(get('GeistTestRichtig'))===1);
      await click('Geist stationieren');await phase('GeistPlatz');await click(dest(site));await phase('Karte');
      assert.equal(Number(get('GeistArtAmOrt')[site-1]),1);
      assert.equal(Number(get('Zug')),turn);
      placedHomeGuard=true;preparations.push({round:Number(get('Runde')),guard:site});
    };
    const observedRounds=probe?.limit??16;
    for(let i=Number(get('Runde'));i<=observedRounds&&get('Phase')!=='Ende';i++){
      if(probe){await prepareProbeGear();await prepareProbeGuard()}
      let legal=get('Eltern').map((parent,i)=>Number(parent)>0?i+1:0).filter(Boolean);
      if(probe?.level===4)legal=legal.filter(n=>Number(get('Besitz')[n-1])!==2||movement(1).ward(n));
      const target=probe?(legal.length?strategyTarget(get,legal,probe.policy,trace):0):legal.includes(2)?2:legal.find(n=>Number(get('Besitz')[n-1])===0)||legal.find(n=>Number(get('Besitz')[n-1])===2)||legal[0];
      if(probe)trace.push({round:Number(get('Runde')),blue:Number(get('Blau')),red:Number(get('Rot')),target,owner:target?Number(get('Besitz')[target-1]):null,encounter:Number(get('Ort')[1])===target,gear:get('Ausgeruestet').map(Number),positions:get('Ort').map(Number)});
      if(target===0){
        const before=Number(get('Zug'));await click('Passen');
        await waitWithDuels(()=>get('Phase')==='Ende'||(get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Zug'))>before));
        if(get('Phase')==='Karte')assertMap();
        continue;
      }
      const own=Number(get('Besitz')[target-1])===1;
      const before=Number(get('Zug'));
      const encounter=Number(get('Ort')[1])===target;
      await click(dest(target));
      let won=true;
      if(encounter){
        // Every probe policy plans honestly against the public bank, never against the locked plan.
        await wait(()=>['DuellPlan',...siteDuelPhases].includes(get('Phase')));
        if(siteDuelPhases.includes(get('Phase'))){await playSiteDuel();won=Number(get('DuellSieger'))===1}
        else{await planDuel(probe?publicDuelPlan(get):beatPlan(get));await phase('DuellErgebnis');
        won=Number(get('DuellSieger'))===1;recordProbeDuel();await click('Duell weiter');}
      }
      if(!own&&won){
        if(target===2)await solveCastle(2,1);
        else{
          await solveScene();await solveSpirit();assert.equal(Number(get('Besitz')[target-1]),1);
          await click('Nächster Zug');
        }
      }
      await waitWithDuels(()=>get('Phase')==='Ende'||(get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Zug'))>before));
      if(get('Phase')==='Karte')assertMap();
    }
    if(get('Phase')==='Ende'){
      const winner=Number(get('Sieg'));assert([1,2].includes(winner));
      assert.equal(Number(get('Besitz')[2-winner]),winner);
    }else{
      assert.equal(get('Phase'),'Karte');assert.equal(Number(get('Runde')),observedRounds+1);
      assert.equal(Number(get('Sieg')),0);
    }
    if(probe)console.log('BALANCE_RESULT '+JSON.stringify({...probe,gearPolicy:probe.gear,guardPolicy:probe.guard,winner:Number(get('Sieg')),round:Number(get('Runde')),blue:Number(get('Blau')),red:Number(get('Rot')),positions:get('Ort').map(Number),owners:get('Besitz').map(Number),gear:get('Ausgeruestet').map(Number),learnedShield:get('Schutzmagie').map(Number),learnedStaff:get('Runenmagie').map(Number),guards:get('GeistArtAmOrt').map(Number),preparations,duelOutcomes,trace}));
  }
  console.log('PASS',hotseat?'Hotseat complete including native route edit':'Solo complete');
 } finally {vm.stopAll();vm.quit()}
}
// Verify both game modes continue through the native turn dispatcher.
async function entryAndEnd(){
  const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
  try{
    await vm.loadProject(fs.readFileSync(process.env.GEISTREICHE_SB3||__dirname+'/Geistreiche.sb3'));
    const stage=rt.getTargetForStage(),vars=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
    const get=n=>vars[n].value;
    const scene=()=>stage.getCostumes()[stage.currentCostume].name;
    const wait=async(f)=>{const end=Date.now()+15000;while(Date.now()<end){if(f())return;await sleep(10)}throw Error('start/end timeout '+get('Phase')+' / '+scene())};
    const phase=async(p,c=p)=>wait(()=>get('Phase')===p&&scene()===c);
    const click=async n=>{const t=findTarget(rt,n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
    const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.025)},u);
    vm.setTurboMode(true);vm.start();
    assert(!vars.Rundenlimit);
    const start=async(mode,level=1)=>{
      vm.greenFlag();await phase('Modus');
      assert(!vars.Schulmission);assert(!findTarget(rt,'Schulmission'));assert.equal(Number(get('Hotseat')),0);
      assert.deepEqual(get('Ausgeruestet').map(Number),[0,0]);
      const hot=mode==='hotseat';
      await click(hot?'Zwei Spieler':'Einzelspieler');
      if(!hot){
        await phase('Gegnerwahl');
        await click(['Gegner leicht','Gegner normal','Gegner schwer','Gegner verhext'][level-1]);
      }
      for(const side of hot?[1,2]:[1]){
        const color=side===1?'Blau':'Rot';
        await phase('Heldenstart','Heldenstart '+(level===4?'Verhext':color));
        await wait(()=>findTarget(rt,'Heldenstart fertig').visible);
        assert.equal(Number(get('Spieler')),side);assert.equal(Number(get('Zug')),1);
        assert(findTarget(rt,'08 Held '+color).visible&&!findTarget(rt,'Passen').visible);
        await click('Heldenstart fertig');
      }
      await phase('Karte');await wait(()=>findTarget(rt,'Passen').visible);
      assert.equal(Number(get('Hotseat')),Number(hot));
      if(!hot)assert.equal(Number(get('GegnerStufe')),level);
      assert.deepEqual(get('Besitz').slice(0,2).map(Number),[1,2]);
    };
    const displayedRound=()=>rt.targets.filter(t=>t.getName()==='Rundenziffern'&&t.visible)
      .sort((a,b)=>memberNumber(a,'Zifferstelle')-memberNumber(b,'Zifferstelle'))
      .map(t=>t.getCostumes()[t.currentCostume].name.slice(1)).join('');
    await start('hotseat');
    const before=get('Besitz').map(Number);
    for(let turn=1;turn<=66;turn++){
      await click('Passen');await phase('Uebergabe');
      await click('Übergabe');await phase('Karte');
      assert.equal(Number(get('Zug')),turn+1);
      assert.equal(Number(get('Sieg')),0);
      assert.deepEqual(get('Besitz').map(Number),before);
      if(turn%2===0){
        const round=turn/2+1;
        assert.equal(Number(get('Runde')),round);
        await wait(()=>displayedRound()===String(round));
      }
    }
    console.log('PASS 66 actual Hotseat turns and exact native round display through round 34');
    for(const level of [1,2,3,4]){
      await start('solo',level);
      vars.Zug.value=63;vars.Runde.value=32;
      await click('Passen');
      await wait(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Runde'))===33);
      assert.equal(Number(get('Zug')),65);assert.equal(Number(get('Sieg')),0);
      await wait(()=>displayedRound()==='33');
      assert.deepEqual(get('Besitz').slice(0,2).map(Number),[1,2]);
      console.log('PASS Solo level',level,'continues after round 32');
    }
    vm.greenFlag();await phase('Modus');
    assert.equal(Number(get('Runde')),1);assert.equal(Number(get('Sieg')),0);
  }finally{vm.stopAll();vm.quit()}
}
const scenarios={'erklaerbaer':()=>game(false,'erklaerbaer'),'burgsieg-solo':()=>game(false,'burgsieg-solo'),'burgsieg':()=>game(true,'burgsieg'),'boots':()=>game(true,'boots'),'verhext':()=>game(false,'verhext'),'staff-transfer':()=>game(true,'staff-transfer'),'held-start-jubel':()=>game(true,'held-start-jubel'),'interactive-adventure':()=>game(true,'interactive-adventure'),'goose-transfer':()=>game(false,'goose-transfer'),'start-end':entryAndEnd,'world-duels-solo':()=>game(false,'world-duels-solo'),'world-duels':()=>game(true,'world-duels'),'own-works-wind':()=>game(true,'own-works-wind'),'own-works-more':()=>game(true,'own-works-more'),'own-works-solo':()=>game(false,'own-works-solo'),'own-works':()=>game(true,'own-works'),'strategy-probe':()=>game(false,'strategy-probe'),'public-gear':()=>game(false,'public-gear'),'public-gear-hotseat':()=>game(true,'public-gear-hotseat'),magic:()=>game(true,'magic'),'staff-benefit':()=>game(false,'staff-benefit'),'duell-code':()=>game(true,'duell-code'),'runenbogen':()=>game(true,'runenbogen'),'runenbogen-blocked':()=>game(true,'runenbogen-blocked'),'bot-magic-shield':()=>game(false,'bot-magic-shield'),'bot-magic-staff':()=>game(false,'bot-magic-staff'),'bot-magic-bad':()=>game(false,'bot-magic-bad'),'duel-balance':()=>game(false,'duel-balance'),duel:()=>game(true,'duel'),'duel-solo':()=>game(false,'duel-solo'),'muffin-duel':()=>game(true,'muffin-duel'),'muffin-duel-solo':()=>game(false,'muffin-duel-solo'),'gans-duel':()=>game(true,'gans-duel'),'gans-duel-solo':()=>game(false,'gans-duel-solo'),arena:()=>game(true,'arena'),'goose-timeout':()=>game(true,'goose-timeout'),transport:()=>game(true,'transport'),'movement-progress':()=>game(true,'movement-progress'),'movement-solo':()=>game(false,'movement-solo'),'heldenwerkstatt':()=>game(true,'heldenwerkstatt'),'heldenwerkstatt-solo':()=>game(false,'heldenwerkstatt'),'repair-catalog':()=>game(false,'repair-catalog'),'repair-card-catalog':()=>game(false,'repair-card-catalog'),'repair-v2':()=>game(false,'repair-v2'),opponent:()=>game(false,'opponent'),hotseat:()=>game(true),solo:()=>game(false),'forge-timeout':()=>game(true,'forge-timeout'),guard:()=>game(true,'guard'),humor:()=>game(true,'humor'),step:()=>game(true,'step'),logical:()=>game(true,'logical'),flower:()=>game(true,'flower'),entgeisterung:()=>game(false,'entgeisterung'),mustergeist:()=>game(false,'mustergeist'),'repair-muffin':()=>game(false,'repair-muffin'),'repair-goose':()=>game(false,'repair-goose'),'repair-runes':()=>game(false,'repair-runes')};
(async()=>{for(const scenario of process.argv.length>2?process.argv.slice(2):Object.keys(scenarios).filter(x=>x!=='strategy-probe')){assert(scenarios[scenario],'Unknown scenario: '+scenario);await scenarios[scenario]()}})().catch(e=>{console.error(e);process.exit(1)});
