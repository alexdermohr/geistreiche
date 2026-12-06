// Real Scratch VM; only animation delays are shortened and RNG seeded.
// No injected ownership, location or forced enemy outcomes.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function play(mode,seed,accuracy=1){
 const initialSeed=seed;let responseSeed=(seed^0xafface11)>>>0;
 function correct(){responseSeed=(Math.imul(responseSeed,1664525)+1013904223)>>>0;return responseSeed/4294967296<accuracy}
 let advancePoll,menuPoll;const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 try{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 const click=n=>{const t=find(n);assert(t,n);rt.startHats('event_whenthisspriteclicked',null,t)};
 function rng(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 const rand=rt._primitives.operator_random;
 rt._primitives.operator_random=(a,u)=>{const lo=Number(a.FROM),hi=Number(a.TO);return Number.isInteger(lo)&&Number.isInteger(hi)&&lo<=hi?lo+Math.floor(rng()*(hi-lo+1)):rand(a,u)};
 const waitOp=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>waitOp({...a,DURATION:Math.min(Number(a.DURATION),.002)},u);
 let setup=[mode===1?'4':'2','8','Prüfgans','3','6','7'],last='',questions=0,enters=0,turns=0,profile=false,error=null,choices=0,visual=0,firstConflict=null,typedHintDone=false,choiceHintDone=false,hintPending=null,hints=0;
 const encountered=new Map(),siegeSubjects=[],trace=[];
 function observeQuestion(){
   questions++;
   if(num('Besuch')===34)siegeSubjects.push(num('Art'));
   const key=String(get('AufgabenKey'));
   if(key.startsWith('F')){
      const tier=num('Aufgabenstufe'),tag=num('Art')+':'+tier;
      let seen=encountered.get(tag)||new Set();
      assert(!seen.has(key)||seen.size===8,'question repeated before family tier exhausted: '+tag+' '+key);
      seen.add(key);encountered.set(tag,seen);
   }
   const art=String(get('AufgabenBild'));
   if(num('Art')>=3&&num('Art')<=5&&art.startsWith('V'+num('Art')+'-')){
      visual++;const a=num('A'),b=num('B'),c=num('C'),hard=num('Aufgabenstufe')>0;
      const solution=num('Art')===3?(hard?a:2*a+b):num('Art')===4?a*b-(hard?4:0):a+c+(hard?b:0);
      assert.equal(num('Lösung'),solution,'visual solution');
   }
 }
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a='';
    if(setup.length)a=setup.shift();
    else if(q.includes('1 Start'))a='1';
    else if(q.includes('Deine Zahl')||q.includes('Wort, Zahl oder Ziffernfolge')){
        if(!typedHintDone){v.Honig.value=1;typedHintDone=true;hintPending={key:String(get('AufgabenKey')),round:num('Runde'),attempts:num('LernVersuche')};a='h'}
        else{observeQuestion();a=correct()?String(get('Lösung')):'999999'}
    }
    else enters++;
    setTimeout(()=>rt.emit('ANSWER',a),2);
 }catch(e){error=e}});
 menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held','ProfilHeld'].includes(kind))return setup.shift();if(kind==='Briefing')return 1;if(kind==='Aufgabenhilfe')return hintPending?1:0;throw Error('unexpected menu '+kind)},e=>{error=e});
 advancePoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible){if(stage.getCostumes()[stage.currentCostume].name==='Tipp'){assert(hintPending);assert.equal(String(get('AufgabenKey')),hintPending.key);assert.equal(num('Runde'),hintPending.round);assert.equal(num('LernVersuche'),hintPending.attempts);assert(String(get('DialogText')).includes(String(get('Hinweis'))));hints++;hintPending=null}enters++;click('Weiter')}}catch(e){error=e}},10);
 vm.setTurboMode(true);vm.start();vm.greenFlag();
 const wait=async(f,ms=20000)=>{let end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(5)}throw Error('timeout '+phase()+' round '+get('Runde')+' '+last)};
 await wait(()=>phase()==='Karte');
 while(phase()!=='Ende'&&turns<(mode===1?4:24)){
    await wait(()=>phase()==='Karte'&&num('Auswahl')===0);
    const owners=get('Besitz').map(Number),loc=num('BOrt'),q=[loc],seen=new Set(q),candidates=[];
    assert.equal(owners[loc-1],1,'blue standing on own site');assert.equal(owners[num('ROrt')-1],2,'red standing on own site');
    for(const [side,x,y] of [['BOrt','BX','BY'],['ROrt','RX','RY']]){assert.equal(num(x),Number(get('X')[num(side)-1]));assert.equal(num(y),Number(get('Y')[num(side)-1]))}
    const fields=new Set(owners.map((o,i)=>o===1?Number(get('FachID')[i]):0).filter(x=>x>=1&&x<=4));
    const siege=num('Runde')>=9&&num('Blau')>=6&&fields.size>=3;
    while(q.length){const i=q.shift();for(let j=1;j<=5;j++){const k=Number(get('N'+j)[i-1]);if(!k||seen.has(k))continue;seen.add(k);if(owners[k-1]===1){q.push(k);continue}if(k<=32||k===34&&siege)candidates.push(k)}}
    assert(candidates.length,'legal target');
    const dist=k=>Math.abs(Number(get('X')[k-1])-Number(get('X')[33]))+Math.abs(Number(get('Y')[k-1])-Number(get('Y')[33]));
    function score(k){if(k===34)return 1000;let x=owners[k-1]===2?24:12;if(!fields.has(Number(get('FachID')[k-1]))&&Number(get('FachID')[k-1])<=4)x+=8;if(mode===1&&Number(get('Typ')[k-1])<=5)x+=10;return x-dist(k)*.35}
    candidates.sort((a,b)=>score(b)-score(a)||a-b);
    const dest=candidates[0],name=get('Namen')[dest-1],before=num('Runde');
    if(owners[dest-1]===2&&firstConflict===null)firstConflict=before;
    await wait(()=>find(name).visible);click(name);turns++;
    while(phase()!=='Ende'&&!(phase()==='Karte'&&num('Runde')>before)){
        if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){
            if(!choiceHintDone){
                choiceHintDone=true;v.Honig.value=1;await wait(()=>find('Tipp').visible);hintPending={key:String(get('AufgabenKey')),round:num('Runde'),attempts:num('LernVersuche')};click('Tipp');
                await wait(()=>hintPending===null&&phase()==='Auswahlfrage'&&num('KlickAntwort')===0);continue;
            }
            observeQuestion();const solution=Number(get('Lösung')),answer=correct()?solution:solution%3+1,answeredBefore=num('LernVersuche'),keyBefore=String(get('AufgabenKey'));assert(answer>=1&&answer<=3);
            choices++;
            if(choices%2===0){vm.postIOData('keyboard',{key:String(answer),isDown:true});await sleep(25);vm.postIOData('keyboard',{key:String(answer),isDown:false})}
            else click('Antwort '+answer);
            await wait(()=>phase()!=='Auswahlfrage'||num('KlickAntwort')!==0||num('LernVersuche')>answeredBefore||String(get('AufgabenKey'))!==keyBefore,2000);
        }
        if(phase()==='Parcours'){
            const x=num('PX'),y=num('PY'),grid=get('Raster'),todo=[[x,y,[]]],s=new Set([x+','+y]);let route;
            while(todo.length){const [xx,yy,p]=todo.shift();if(xx===7&&yy===5){route=p;break}for(const [nx,ny] of [[xx+1,yy],[xx-1,yy],[xx,yy+1],[xx,yy-1]]){const key=nx+','+ny;if(nx<1||nx>7||ny<1||ny>5||s.has(key)||grid[(ny-1)*7+nx-1]==='#')continue;s.add(key);todo.push([nx,ny,[...p,[nx,ny]]])}}
            assert(route,'maze solvable');
            if(!correct()){vm.postIOData('keyboard',{key:' ',isDown:true});await wait(()=>phase()!=='Parcours');vm.postIOData('keyboard',{key:' ',isDown:false});continue}
            for(const [nx,ny] of route){vm.postIOData('mouse',{x:72+48*(nx-1)+24,y:86+40*(ny-1)+20,canvasWidth:480,canvasHeight:360,isDown:true});await wait(()=>num('PX')===nx&&num('PY')===ny,3000);vm.postIOData('mouse',{x:0,y:0,canvasWidth:480,canvasHeight:360,isDown:false});await sleep(5)}
        }
        if(error)throw error;await sleep(5);
    }
    if(phase()!=='Ende'){assert.equal(Number(get('Besitz')[num('BOrt')-1]),1);assert.equal(Number(get('Besitz')[num('ROrt')-1]),2)}
    const result={round:before,dest,name,blue:num('Blau'),red:num('Rot'),xp:num('XP'),enemy:num('ROrt'),phase:phase()};trace.push(result);console.log(JSON.stringify({mode,...result}));
 }
 await wait(()=>phase()==='Ende'&&find('Profilcode anzeigen').visible,30000);
 assert.equal(num('ProfilSichtbar'),0);click('Profilcode anzeigen');await wait(()=>num('ProfilSichtbar')===1);assert(String(get('Profilcode')).startsWith('HR1-'));click('Profilcode anzeigen');await wait(()=>num('ProfilSichtbar')===0);
 assert.equal(phase(),'Ende');assert(num('Sieg')>=1&&num('Sieg')<=3);
 if(mode===1){assert.equal(turns,4);if(accuracy===1&&initialSeed===123456)assert.equal(num('Sieg'),1,'normal school mission must be winnable');assert.equal(firstConflict,1)}
 if(siegeSubjects.length){assert(new Set(siegeSubjects).size>=4,'siege covers four fields')}
 const result={mode,seed:initialSeed,accuracy,turns,sieg:num('Sieg'),questions,choices,visual,enters,hints,firstConflict,blue:num('Blau'),red:num('Rot'),xp:num('XP'),siegeSubjects,profile:get('Profilcode')};
 console.log('RESULT',JSON.stringify(result));return result;
 }finally{clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit()}
}
(async()=>{if(process.argv.length>2){const [mode,seed,accuracy]=process.argv.slice(2).map(Number);assert([1,2].includes(mode)&&accuracy>=0&&accuracy<=1);await play(mode,seed,accuracy);console.log('PASS variable accuracy and ownership invariants')}else{const school=await play(1,123456);const campaign=await play(2,123456);assert(school.visual+campaign.visual>0);assert(campaign.choices>1);assert(school.hints+campaign.hints>=3);console.log('PASS normal school + campaign, real UI events and visual tasks')}})().catch(e=>{console.error(e);process.exit(1)});
