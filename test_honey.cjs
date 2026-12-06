// Earn honey through real letter-click hats, then unlock and reopen task hints.
const {driveMenus}=require('./menu_driver.cjs');
const assert=require('node:assert/strict'),fs=require('node:fs');
const VMmod=require('scratch-vm'),StorageMod=require('scratch-storage');
const vm=new (VMmod.default||VMmod)();
vm.attachStorage(new (StorageMod.ScratchStorage||StorageMod.default||StorageMod)());
const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync('Geistreiche.sb3'));
 const st=rt.getTargetForStage(),v=Object.fromEntries(Object.values(st.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 let error=null,pending=false,initial=null,returned=false,choices=[1,1,2,3,3,0],honeyTrace=[],answerCount=0;
 const wait=async(f,ms=20000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(12)}throw Error('timeout '+phase()+' '+get('MenüArt')+' '+JSON.stringify(honeyTrace))};
 const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
 const snap=()=>JSON.stringify(['AufgabenKey','Lösung','A','B','C','D','LernVersuche','Runde','Besitz','Besuch','FragenBenutzt'].map(get));
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
 const menu=driveMenus(rt,v,kind=>{
   if(kind==='Start'||kind==='Briefing')return 1;
   if(kind==='Aufgabenhilfe'){
     assert.equal(snap(),initial);honeyTrace.push([num('Honig'),num('TippStufe')]);
     assert(choices.length);return choices.shift();
   }throw Error('unexpected '+kind);
 },e=>error=e);
 const adv=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter')?.visible)rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}catch(e){error=e}},15);
 rt.on('QUESTION',q=>{if(q==null)return;try{
   if(!q.includes('Deine Zahl')&&!q.includes('Wort, Zahl'))return;
   if(!pending){pending=true;initial=snap();rt.emit('ANSWER','h');return}
   if(!returned){assert.equal(snap(),initial);assert.equal(num('Honig'),0);assert.equal(num('TippStufe'),3);returned=true;rt.emit('ANSWER',String(get('Lösung')));return}
   answerCount++;assert.equal(num('TippStufe'),0);
 }catch(e){error=e}});
 vm.setTurboMode(true);vm.start();vm.greenFlag();
 await wait(()=>phase()==='Karte');const strategic=JSON.stringify(['XP','Runde','Besitz','BOrt','ROrt','LernVersuche'].map(get));
 await click('HAIN');await wait(()=>phase()==='Hain');
 for(const [w,h,duplicate] of [['KARTE',1,false],['SEE',2,false],['ENTE',3,false],['NETT',3,false],['KARTE',3,true]]){
   for(const l of w){await wait(()=>num('HainAktion')===0);let before=get('Eingabe');await click('Biene '+l);await wait(()=>get('Eingabe')===before+l&&num('HainAktion')===0)}
   await click('Biene Prüfen');await wait(()=>get('Eingabe')===''&&num('HainAktion')===0);assert.equal(num('Honig'),h);if(duplicate)assert.equal(get('Meldung'),'Schon gefunden.');
 }
 assert.equal(get('Gefunden').length,4);assert.equal(JSON.stringify(['XP','Runde','Besitz','BOrt','ROrt','LernVersuche'].map(get)),strategic);
 await click('Biene Zur Karte');await wait(()=>phase()==='Karte'&&num('Auswahl')===0);
 await click(get('Namen')[4]);await wait(()=>returned&&answerCount>=1);
 assert.deepEqual(honeyTrace,[[3,0],[2,1],[2,1],[1,2],[0,3],[0,3]]);
 console.log('PASS honey cap, unique words, no XP or turn, three distinct paid hints, free repeat, unchanged task, reset on new task');
 clearInterval(menu);clearInterval(adv);vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
