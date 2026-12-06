// Targeted mid-game fixtures exercise the *actual* Scratch scripts, not a second rule engine.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),set=(n,x)=>{v[n].value=x},phase=()=>get('Phase');
 const find=n=>rt.targets.find(t=>t.getName()===n);
 const click=n=>{const t=find(n);assert(t,n);rt.startHats('event_whenthisspriteclicked',null,t)};
 let error=null,last=[],setup=['2','8','Eulbert','1','5','7'],brief=['1'],wrongAll=false,hold=false,pending=null,mode='setup',attempts=0,used=[],inventory=[];
 const origWait=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>origWait({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
 // For reproducible guardian attack, enemy's standard answers are deliberately wrong in this fixture.
 // Explicit fixture: force a wrong standard answer, not the verdict. The custom
 // guardian path remains real. This isolates player mechanics from enemy strength.
 const originalAnswerSet=rt._primitives.data_setvariableto;
 rt._primitives.data_setvariableto=(a,u)=>{if(phase()==='Gegnerprüfung'&&a.VARIABLE?.name==='AntwortText')return originalAnswerSet({...a,VALUE:'999999999'},u);return originalAnswerSet(a,u)};
 const answer=q=>{
   if(q==null)return;
   try{
     let a='';
     if(setup.length)a=setup.shift();
     else if(q.includes('1 Start')){if(hold){pending=q;return}a=brief.shift()??'1'}
     else if(q.includes('Schutzgeist bei')&&q.includes('verstärken?'))a='1';
     else if(q.includes('Deine Zahl')||q.includes('Wähle 1, 2 oder 3.')||q.includes('Wort, Zahl oder Ziffernfolge')){attempts++;used.push(String(get('AufgabenKey')));const solution=String(get('Lösung'));a=wrongAll?(q.includes('Wähle 1, 2')?(solution==='1'?'2':'1'):'999999'):solution}
     else if(q.includes('Kopf:')||q.includes('Skill:'))a=inventory.shift()??'0';
     last.push([String(q),a]);if(last.length>10)last.shift();console.log('Q',phase(),String(q).slice(0,100),'=>',a);
     setTimeout(()=>rt.emit('ANSWER',a??''),8);
   }catch(e){error=e}
 };
 rt.on('QUESTION',answer);
 const menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held','ProfilHeld'].includes(kind))return setup.shift();if(kind==='Briefing'){if(hold){pending=kind;return null}return brief.shift()??'1'}if(kind==='SchutzgeistHonig')return 1;if(['Rucksack','Fertigkeit'].includes(kind))return inventory.shift()??'0';throw Error('unexpected menu '+kind)},e=>{error=e});
 vm.setTurboMode(true);vm.start();vm.greenFlag();
 const clickPoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible)click('Weiter');if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){attempts++;used.push(String(get('AufgabenKey')));const solution=Number(get('Lösung'));click('Antwort '+(wrongAll?(solution===1?2:1):solution));}}catch(e){error=e}},20);
 const wait=async(f,ms=20000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(15)}throw Error('timeout '+phase()+' round '+get('Runde')+' '+JSON.stringify(last))};
 await wait(()=>phase()==='Karte'&&find('KARTE').visible);
 // 4 and 5 are neighboring sites over the northern bridge. Occupied fixtures are
 // intentionally injected to cover the late-game state without a lengthy full campaign.
 set('Besitz',[...Array(32).fill(1),1,2]);get('Besitz')[4]=2;get('Besitz')[5]=2;
 set('Schutz',[...Array(32).fill(1),0,0]);get('Schutz')[4]=2;
 set('BOrt',4);set('BX',Number(get('X')[3]));set('BY',Number(get('Y')[3]));set('ROrt',6);set('RX',Number(get('X')[5]));set('RY',Number(get('Y')[5]));set('Blau',30);set('Rot',2);set('Runde',5);
 set('Honig',3);set('XP',95);set('Stufe',1);set('Beute',['Brille der Großbuchstaben','Zählstab der Zahldrachen']);
 // First select an owned site and verify that defense no longer costs honey. No turn.
 click(get('Namen')[3]);await sleep(100);await wait(()=>phase()==='Karte'&&num('Auswahl')===0);
 assert.equal(Number(get('Schutz')[3]),1);assert.equal(num('Runde'),5);
 // Attack the reinforced enemy site. Briefing must not advance until answered.
 await wait(()=>find(get('Namen')[4]).visible);hold=true;click(get('Namen')[4]);await wait(()=>pending!==null);
 const oldpos=num('ROrt'),oldBlue=num('BOrt'),oldown=JSON.stringify(get('Besitz'));await sleep(350);
 assert.equal(num('Runde'),5);assert.equal(num('BOrt'),oldBlue);assert.equal(num('ROrt'),oldpos);assert.equal(JSON.stringify(get('Besitz')),oldown);
 hold=false;pending=null;click('Menü 1');await wait(()=>phase()==='Karte'&&num('Runde')===6,35000);
 assert.equal(Number(get('Besitz')[4]),1);assert.equal(Number(get('Schutz')[4]),1);assert.equal(attempts,5);assert.equal(new Set(used).size,5);assert.equal(num('XP'),125);assert.equal(num('Stufe'),2);assert.equal(num('Skill'),1);assert.equal(num('Rot'),1);assert.equal(num('BOrt'),5);assert.equal(num('ROrt'),6);
 console.log('PASS reinforced guardian: five different tasks, captured, no reading-time turn, enemy failed, XP level');
 // Inventory menu allocates skill, equips real artifact.
 inventory=['1','7','2','0'];click('BEUTE');await wait(()=>phase()==='Karte'&&num('SkillSprache')===1);
 assert.equal(num('Skill'),0);assert.equal(get('KopfSlot'),'Brille');assert.equal(num('Runde'),6);
 console.log('PASS inventory equipment and skill allocation without turn');
 // Next attack fails all answers; repair remains free, no new guard/owner.
 attempts=0;used=[];wrongAll=true;brief=['1'];const beforeXP=num('XP');
 await wait(()=>find(get('Namen')[5]).visible);click(get('Namen')[5]);await wait(()=>phase()==='Karte'&&num('Runde')===7,35000);
 assert.equal(num('Honig'),3);assert.equal(Number(get('Besitz')[5]),2);assert.equal(num('XP'),beforeXP);
 assert.equal(attempts,5);assert.equal(new Set(used).size,5);assert.equal(num('BOrt'),5);assert.equal(num('ROrt'),6);
 assert.equal(num('BX'),Number(get('X')[4]));assert.equal(num('BY'),Number(get('Y')[4]));
 // An owned reachable site can be visited without consuming a challenge turn.
 click(get('Namen')[3]);await wait(()=>phase()==='Karte'&&num('BOrt')===4);assert.equal(num('Runde'),7);assert.equal(num('XP'),beforeXP);console.log('PASS owned-site travel, no turn, no XP');
 console.log('PASS failed guardian attack + free repair + enemy response; no ownership/XP farming');
 clearInterval(menuPoll);clearInterval(clickPoll);vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
