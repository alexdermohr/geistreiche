// Real Scratch VM: malformed profiles must not change live state.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase');
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
 let queue=['3','HR1-350-2-3-111-0-000000-Brille-Stab-Stiefel-2','HR1-350-2-3-111-1-110101-Brille-Stab-Stiefel-2','HR1-3e2-2-3-111-0-110101-Brille-Stab-Stiefel-2','HR1-350-2-3-111-0-110101-Brille-Stab-Stiefel-2','2','Importgans','1'],bad=0,last='',error=null;
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a='';
    if(q.includes('ungültig oder unvollständig')){a=queue.shift();bad++;assert.equal(num('XP'),0);assert.equal(get('Beute').length,0);assert.equal(num('SkillMathe'),0)}
    else if(q.includes('1 = Schulmission')||q.includes('HR1-Profilcode')||q.includes('Dein Fantasyname')||q.includes('Gestalt:')||q.includes('Klasse:'))a=queue.shift();
    setTimeout(()=>rt.emit('ANSWER',a??''),8);
 }catch(e){error=e}});
 const wait=async(f,ms=20000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(15)}throw Error('timeout '+phase()+' '+last)};
 const menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held','ProfilHeld'].includes(kind))return queue.shift();throw Error('unexpected menu '+kind)},e=>{error=e});
 const advancePoll=setInterval(()=>{try{const t=rt.targets.find(t=>t.getName()==='Weiter');if(num('Weiter')===1&&t.visible)rt.startHats('event_whenthisspriteclicked',null,t)}catch(e){error=e}},15);
 vm.setTurboMode(true);vm.start();vm.greenFlag();
 await wait(()=>phase()==='Karte');assert.equal(bad,3);assert.equal(queue.length,0);
 assert.equal(num('Modus'),2);assert.equal(num('XP'),350);assert.equal(num('Stufe'),4);
 assert.equal(num('Klasse'),2);assert.equal(num('Gestalt'),3);assert.deepEqual(['SkillMathe','SkillSprache','SkillRoute'].map(num),[1,1,1]);assert.equal(num('Skill'),0);
 assert.deepEqual(get('Beute'),['Brille der Großbuchstaben','Zählstab der Zahldrachen','Stiefel der Gans','Laterne der Wissensspuren']);
 assert.deepEqual(['KopfSlot','HandSlot','FußSlot'].map(get),['Brille','Stab','Stiefel']);
 assert.equal(num('Honig'),0);assert.equal(num('Runde'),1);assert.equal(num('Blau'),0);assert.equal(num('Rot'),0);assert.equal(num('BOrt'),33);
 assert.equal(num('BlockStufe'),0);
 console.log('PASS HR1 compatibility');
 queue=['3','HR2-350-2-3-111-0-110101-Brille-Stab-Stiefel-2-6','HR2-350-2-3-111-0-110101-Brille-Stab-Stiefel-2-3','2','Blockprofil','1'];vm.greenFlag();await wait(()=>phase()==='Karte'&&String(get('Held'))==='Blockprofil');
 assert.equal(bad,4);assert.equal(num('BlockStufe'),3);assert.equal(num('XP'),350);assert.equal(num('Runde'),1);console.log('PASS HR2 rejects out of range; imports learned stage');
 queue=['3','0','8','Neugans','1','4','7'];vm.greenFlag();await wait(()=>phase()==='Karte'&&String(get('Held'))==='Neugans');
 assert.equal(num('XP'),0);assert.equal(num('Stufe'),1);assert.deepEqual(['SkillMathe','SkillSprache','SkillRoute'].map(num),[0,0,0]);assert.equal(get('Beute').length,0);
 assert.deepEqual(['KopfSlot','HandSlot','FußSlot'].map(get),['leer','leer','leer']);assert.equal(num('ProfilGeladen'),0);assert.equal(num('BlockStufe'),0);
 console.log('PASS cancel profile import and green-flag restart reset all live profile state');
 clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
