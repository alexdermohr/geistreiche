// Real native Scratch export and hotseat challenge; fixture for attained lesson/territory.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function open(file){
 const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 await vm.loadProject(fs.readFileSync(path.join(__dirname,file)));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),set=(n,x)=>{v[n].value=x},phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.002)},u);
 return {vm,rt,v,get,num,set,phase,find};
}
async function native(){
 const {vm,rt,get,num}=await open('Geistreiche_Geistschmiede.sb3');try{
 let count=0,error=null;
 rt.on('QUESTION',q=>{if(q!=null)try{assert(get('Frage '+num('Quiznummer')));if(q)assert.equal(q,get('Frage '+num('Quiznummer')));count++;setTimeout(()=>rt.emit('ANSWER',get('Lösung '+num('Quiznummer'))),5)}catch(e){error=e}});
 vm.setTurboMode(true);vm.start();vm.greenFlag();await sleep(250);
 vm.postIOData('keyboard',{key:'q',isDown:true});await sleep(60);vm.postIOData('keyboard',{key:'q',isDown:false});
 const end=Date.now()+10000;while(!count&&Date.now()<end){if(error)throw error;await sleep(10)}
 assert.equal(count,1);const code=get('Geistcode');assert.equal(code.split('|').length,10);assert(code.startsWith('WQ1|9|'));
 console.log('PASS native WQ1 export and generated quiz');return code;
 }finally{vm.stopAll();vm.quit()}
}
async function game(code){
 const {vm,rt,v,get,num,set,phase,find}=await open('Geistreiche.sb3');let menuPoll,advancePoll;try{
 let setup=['6','8','Blau','1','4','7','8','Rot','3','5','7','1'],last='',error=null,mode=2,input='',review=true,reviewCount=0,invalid=0,bad=false,tries=[],place=false;
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a='';
    if(setup.length)a=setup.shift();
    else if(q.includes('Schutzgeist: 1 bauen'))a=String(mode);
    else if(q.includes('WG1-Bauplan'))a=input;
    else if(q.includes('fachlich korrekt/eindeutig')){a=review?'1':'2';reviewCount++}
    else if(q.includes('Name deines Schutzgeistes'))a='Froschprofessor';
    else if(q.includes('Gestalt: 1 Eule'))a='3';
    else if(q.includes('Ungültiger Bauplan'))invalid++;
    else if(q.includes('Zug abgeben?')||q.includes('1 Start'))a='1';
    else if(q.includes('Schutzgeistaufgabe')){assert.equal(num('GeistQuiz'),1);tries.push({q:get('GeistFrage'),a:get('Lösung')});a=bad?'999999':String(get('Lösung'))}
    else if(q.includes('Deine Zahl')||q.includes('Wort, Zahl oder Ziffernfolge'))a=bad?'999999':String(get('Lösung'));
    setTimeout(()=>rt.emit('ANSWER',a),6);
 }catch(e){error=e}});
 const wait=async(f,ms=20000)=>{let end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(8)}throw Error('timeout '+phase()+' round '+get('Runde')+' side '+get('Partei')+' '+last)};
 const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
 const map=()=>phase()==='Karte'&&num('Auswahl')===0;
 let lastNote='';menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held','Startpartei'].includes(kind))return setup.shift();if(['Übergabe','Passen','Briefing'].includes(kind))return 1;if(kind==='Geistschmiede')return mode;if(kind==='Geistform')return 3;if(kind==='QuizPrüfen'){reviewCount++;return review?1:2}throw Error('unexpected menu '+kind)},e=>{error=e});
 advancePoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible){lastNote=String(get('DialogText'));if(lastNote.includes('Ungültiger Bauplan'))invalid++;rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}}catch(e){error=e}},15);
 async function skip(side){await click('PASS');await wait(()=>map()&&num('Partei')!==side)}
 async function attack(correct){bad=!correct;await click(get('Namen')[16]);const end=Date.now()+30000;
   while(!(map()&&num('Partei')===1)&&Date.now()<end){
      if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){const sol=num('Lösung'),n=num('LernVersuche');await click('Antwort '+(bad?sol%3+1:sol));await wait(()=>phase()!=='Auswahlfrage'||num('KlickAntwort')!==0||num('LernVersuche')>n,2000)}
      if(error)throw error;await sleep(5)
   }
   assert(map()&&num('Partei')===1,'attack unresolved '+last)
 }
 vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(map);
 // Explicit fixture: Blue owns nature site 17, Red owns adjacent site 18.
 assert.equal(num('BlockStufe'),0);get('Besitz')[16]=1;get('Schutz')[16]=1;get('Besitz')[17]=2;get('Schutz')[17]=1;set('BOrt',17);set('BX',Number(get('X')[16]));set('BY',Number(get('Y')[16]));set('ROrt',18);set('RX',Number(get('X')[17]));set('RY',Number(get('Y')[17]));
 input='WQ1|9|Gleiche Frage?|a|Gleiche Frage?|b|Dritte?|c|Vierte?|d';await click('GEIST');await wait(()=>invalid===1&&map());assert.equal(num('GeistCode'),0);
 input=code;review=false;await click('GEIST');await wait(()=>invalid===2&&map());assert.equal(num('GeistCode'),0);assert.equal(reviewCount,1);
 review=true;await click('GEIST');await wait(()=>map()&&get('GeistCode')===code);assert.equal(reviewCount,5);assert.equal(num('BlockStufe'),0);
 mode=3;await click('GEIST');await wait(()=>map()&&lastNote.includes('Wähle jetzt'));await click(get('Namen')[17]);await wait(()=>map()&&lastNote.includes('Keine eigene'));assert.equal(Number(get('Geist am Ort')[17]),0);
 await click('GEIST');await wait(()=>map()&&lastNote.includes('Wähle jetzt'));await click(get('Namen')[16]);await wait(()=>map()&&get('Geist am Ort')[16]===code);
 await skip(1);assert.equal(num('GeistCode'),0);
 // Three repairs from existing Sachunterricht artifact? use 2 extra via skill/fixture not necessary.
 await attack(false);assert.equal(Number(get('Besitz')[16]),1);assert.equal(tries.length,2);assert.notEqual(tries[0].q,tries[1].q);
 assert.equal(get('GeistCode'),code);
 await skip(1);await attack(true);assert.equal(Number(get('Besitz')[16]),2);assert.equal(Number(get('Geist am Ort')[16]),0);
 for(const {q,a} of tries){const fields=code.split('|');assert.equal(fields[fields.indexOf(q)+1],a)}
 console.log('PASS WQ1 validation, explicit review/veto, ownership restriction, actual quiz and distinct repair, capture and removal');
 }finally{clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit()}
}
(async()=>{await game(await native())})().catch(e=>{console.error(e);process.exit(1)});
