// Real native Scratch workshop -> actual code -> hotseat encounter and loss.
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
 const waitOp=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>waitOp({...a,DURATION:Math.min(Number(a.DURATION),.002)},u);
 return {vm,rt,v,get,num,set,phase,find};
}
async function blueprint(){
 const {vm,rt,get,num}=await open('Geistreiche_Geistschmiede.sb3');try{
 let answers=0,err=null;
 rt.on('QUESTION',q=>{if(q!=null){try{assert.equal(num('Geistlösung'),num('Geist A')*num('Geist B')+num('Zusatz'));answers++;setTimeout(()=>rt.emit('ANSWER',String(get('Geistlösung'))),5)}catch(e){err=e}}});
 vm.setTurboMode(true);vm.start();vm.greenFlag();await sleep(250);
 vm.postIOData('keyboard',{key:'b',isDown:true});await sleep(50);vm.postIOData('keyboard',{key:'b',isDown:false});
 const end=Date.now()+10000;while(!answers&&Date.now()<end){if(err)throw err;await sleep(10)}
 assert.equal(answers,1);const code=get('Geistcode');assert.equal(code,'WG1337292');
 console.log('PASS actual native Scratch code generated',code);return code;
 }finally{vm.stopAll();vm.quit()}
}
async function match(code){
 const {vm,rt,v,get,num,set,phase,find}=await open('Geistreiche.sb3');let menuPoll,advancePoll;try{
 let setup=['5','8','Blau','1','4','7','8','Rot','3','5','7','1'],last='',err=null,action=0,importCode='',bad=false,custom=[],pass=false,profile=0,invalid=0,hintState=null,hintUsed=false,hintChecked=false;
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a='';
    if(setup.length)a=setup.shift();
    else if(q.includes('Schutzgeist: 1 bauen'))a=String(action);
    else if(q.includes('WG1-Bauplan'))a=importCode;
    else if(q.includes('Name deines Schutzgeistes'))a='Muffinmeister';
    else if(q.includes('Gestalt: 1 Eule'))a='2';
    else if(q.includes('Ungültiger Bauplan'))invalid++;
    else if(q.includes('Zug abgeben?'))a='1';
    else if(q.includes('1 Start'))a='1';
    else if(q.includes('Deine Zahl')||q.includes('Wort, Zahl oder Ziffernfolge')){
      if(q.includes('Schutzgeistaufgabe')&&!hintUsed){hintUsed=true;hintState=[get('GeistFrage'),num('Lösung'),num('LernVersuche'),num('Runde')];setTimeout(()=>rt.emit('ANSWER','h'),6);return}
      if(q.includes('Schutzgeistaufgabe')){if(hintState){assert.equal(phase(),'Schutzgeistduell');assert.deepEqual([get('GeistFrage'),num('Lösung'),num('LernVersuche'),num('Runde')],hintState);const st=rt.getTargetForStage();assert.equal(st.getCostumes()[st.currentCostume].name,'Eigener Schutzgeist');hintState=null;hintChecked=true}assert.equal(num('GeistOp'),3);assert.equal(num('Lösung'),num('GeistA')*num('GeistB')+2);assert.equal(get('Geistname am Ort')[1],'Muffinmeister');custom.push({round:num('Runde'),a:num('GeistA'),b:num('GeistB'),correct:!bad})}
      a=bad?'999999':String(get('Lösung'));
    }else if(q.includes('Dein Profilcode steht'))profile++;
    setTimeout(()=>rt.emit('ANSWER',a),6);
 }catch(e){err=e}});
 const wait=async(f,ms=20000)=>{let end=Date.now()+ms;while(Date.now()<end){if(err)throw err;if(f())return;await sleep(8)}throw Error('timeout '+phase()+' round '+get('Runde')+' side '+get('Partei')+' '+last)};
 const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
 const map=()=>phase()==='Karte'&&num('Auswahl')===0;
 let lastNote='';menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held','Startpartei'].includes(kind))return setup.shift();if(['Übergabe','Passen','Briefing'].includes(kind))return 1;if(kind==='Geistschmiede')return action;if(kind==='Geistform')return 2;throw Error('unexpected menu '+kind)},e=>{err=e});
 advancePoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible){lastNote=String(get('DialogText'));if(lastNote.includes('Ungültiger Bauplan'))invalid++;rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}}catch(e){err=e}},15);
 async function advance(dest,side,round,correct=true){
   bad=!correct;await click(get('Namen')[dest-1]);
   const end=Date.now()+30000;
   while(!(map()&&num('Partei')!==side)&&phase()!=='Ende'&&Date.now()<end){
      if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){const sol=num('Lösung'),n=num('LernVersuche');await click('Antwort '+(bad?sol%3+1:sol));await wait(()=>phase()!=='Auswahlfrage'||num('KlickAntwort')!==0||num('LernVersuche')>n,2000)}
      if(err)throw err;await sleep(5);
   }
   assert(map()&&num('Partei')!==side||phase()==='Ende','attack unresolved '+last);
 }
 async function skip(side,round){await click('PASS');await wait(()=>map()&&num('Partei')!==side||phase()==='Ende');}
 vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(map);
 // Native Scratch blueprints must work without any prior in-game CODE lesson.
 assert.equal(num('BlockStufe'),0);
 await advance(2,1,1);assert.equal(Number(get('Besitz')[1]),1);
 await advance(4,2,1);assert.equal(num('Runde'),2);assert.equal(num('BlockStufe'),0);
 // Import rejects invalid data before installing a valid native-generated rule.
 action=2;importCode='WG1399292';await click('GEIST');await wait(()=>invalid===1&&map());assert.equal(num('GeistCode'),0);
 importCode=code;await click('GEIST');await wait(()=>map()&&get('GeistCode')===code);assert.equal(get('GeistName'),'Muffinmeister');assert.equal(num('BlockStufe'),0);
 action=3;await click('GEIST');await wait(()=>map()&&lastNote.includes('Wähle jetzt'));await click(get('Namen')[1]);await wait(()=>map()&&get('Geist am Ort')[1]===code);
 assert.equal(get('Geistname am Ort')[1],'Muffinmeister');assert.equal(Number(get('Geistform am Ort')[1]),2);assert.equal(num('Runde'),2);
 await skip(1,2);assert.equal(num('BlockStufe'),0);assert.equal(num('GeistCode'),0);
 await advance(3,2,2);assert.equal(num('Runde'),3);assert.equal(get('GeistCode'),code);
 await skip(1,3);
 await advance(2,2,3,false);assert.equal(Number(get('Besitz')[1]),1);assert.equal(get('Geist am Ort')[1],code);assert.equal(custom.length,2);assert(custom[0].a!==custom[1].a||custom[0].b!==custom[1].b);
 console.log('PASS real guardian challenge, wrong answer, distinct repair, failed capture');
 await skip(1,4);await advance(2,2,4,true);await wait(()=>phase()==='Ende',30000);assert.match(String(get('ProfilBlau')),/^HR[12]-/);assert.match(String(get('ProfilRot')),/^HR[12]-/);
 assert.equal(Number(get('Besitz')[1]),2);assert.equal(Number(get('Geist am Ort')[1]),0);assert.equal(Number(get('Geistname am Ort')[1]),0);
 assert.equal(custom.length,3);assert.equal(num('Sieg'),2);assert(hintChecked);console.log('PASS custom guardian hint returns to the same question without an extra attempt');
 console.log('PASS native blueprint import, own site station, opponent answers, real capture removes stationed guardian');
 }finally{clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit()}
}
async function offline(code){
 const {vm,rt,v,get,num,set,phase,find}=await open('Geistreiche.sb3');let menuPoll,advancePoll;try{
 let setup=['2','8','Solo','1','4','7'],err=null,last='',traces=[],seen='';
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a=setup.length?setup.shift():q.includes('1 Start')?'1':q.includes('Deine Zahl')||q.includes('Wort, Zahl oder Ziffernfolge')?'999999':'';
    setTimeout(()=>rt.emit('ANSWER',a),6);
 }catch(e){err=e}});
 const wait=async(f,ms=20000)=>{let end=Date.now()+ms;while(Date.now()<end){if(err)throw err;if(f())return;await sleep(8)}throw Error('timeout '+phase()+' '+last)};
 menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held'].includes(kind))return setup.shift();if(kind==='Briefing')return 1;throw Error('unexpected menu '+kind)},e=>{err=e});
 advancePoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible)rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}catch(e){err=e}},15);
 vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(()=>phase()==='Karte');
 // Midgame fixture: only legal enemy frontier is site 2, the custom guardian.
 const owners=Array(32).fill(1);owners[0]=2;owners.push(1,2);
 // The enemy castle is disconnected from the enemy hero's current territory by blue frontier.
 set('Besitz',owners);set('Schutz',[...Array(32).fill(1),0,0]);set('BOrt',3);set('BX',Number(get('X')[2]));set('BY',Number(get('Y')[2]));set('ROrt',1);set('RX',Number(get('X')[0]));set('RY',Number(get('Y')[0]));set('Blau',31);set('Rot',1);
 get('Geist am Ort')[1]=code;get('Geistname am Ort')[1]='Muffinmeister';get('Geistform am Ort')[1]=2;
 // Keep the remaining standard answers wrong to isolate the actual guardian.
 // Explicit fixture: force a wrong standard answer, not the verdict. The custom
 // guardian path remains real. This isolates player mechanics from enemy strength.
 const originalAnswerSet=rt._primitives.data_setvariableto;
 rt._primitives.data_setvariableto=(a,u)=>{if(phase()==='Gegnerprüfung'&&a.VARIABLE?.name==='AntwortText')return originalAnswerSet({...a,VALUE:'999999999'},u);return originalAnswerSet(a,u)};
 const op=rt._primitives.data_setvariableto;
 rt._primitives.data_setvariableto=(a,u)=>{const result=op(a,u);if(phase()==='Schutzgeistduell'&&String(get('Meldung')).startsWith('Brokkolbert antwortet: ')){
     const key=get('GeistA')+':'+get('GeistB');if(key!==seen){seen=key;traces.push([num('GeistAntwort'),num('Lösung'),num('GeistA'),num('GeistB')])}
 }return result};
 const t=find(get('Namen')[0]);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t);
 // Intentionally fail the player's attack to leave a valid AI turn.
 // Site 1 arithmetic answers are overridden by the answer listener only if needed;
 // instead force numeric wrong answers in this fixture through the answer event.
 // If player captures site 1, the enemy retreats to its castle. Avoid by changing
 // the player answer listener to wrong for this encounter below.
 await wait(()=>phase()==='Karte'&&num('Runde')===2,30000);
 assert(traces.length>=1,'real AI guardian answers missing');
 for(const [a,sol,x,y] of traces){assert.equal(a,x*y);assert.equal(sol,x*y+2)}
 assert.equal(Number(get('Besitz')[1]),1);
 console.log('PASS offline opponent computes actual answers from operands, overlooks extra addition');
 }finally{clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit()}
}
(async()=>{const code=await blueprint();await match(code);await offline(code)})().catch(e=>{console.error(e);process.exit(1)});
