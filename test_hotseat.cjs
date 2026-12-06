// Real Scratch VM, shared map, two independent human profiles.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function play(starter){
 let menuPoll,advancePoll;const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 try{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.002)},u);
 let setup=['5','8','Blaue Eule','1','4','7','8','Rote Gans','3','5','7',String(starter)],last='',err=null,words=[],profiles=[],cancel=false,pass=false,bad=false,lesson=0,questions=0,hold=false,pending=false;
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a='';
    if(setup.length)a=setup.shift();
    else if(q.includes('Du bist dran.')&&hold){pending=true;return}
    else if(q.includes('Dein Wort'))a=words.shift()??'0';
    else if(q.includes('Zug abgeben?'))a=pass?'1':'2';
    else if(q.includes('1 Start'))a=cancel?'2':'1';
    else if(q.includes('Deine Zahl')||q.includes('Wort, Zahl oder Ziffernfolge')){a=bad?'999999':String(get('Lösung'));questions++}
    else if(q.includes('Blockmagie: Lektion'))a=String(lesson);
    else if(q.includes('Lerne zuerst'))a='';
    else if(q.includes('Dein Profilcode steht'))profiles.push({side:num('Partei'),code:String(get('Profilcode'))});
    setTimeout(()=>rt.emit('ANSWER',a),5);
 }catch(e){err=e}});
 const wait=async(f,ms=20000)=>{let end=Date.now()+ms;while(Date.now()<end){if(err)throw err;if(f())return;await sleep(8)}throw Error('timeout '+phase()+' round '+get('Runde')+' side '+get('Partei')+' '+last)};
 const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
 const map=()=>phase()==='Karte'&&num('Auswahl')===0;
 let lastMenu='';
 menuPoll=driveMenus(rt,v,kind=>{lastMenu=kind;if(['Start','Held','Startpartei'].includes(kind))return setup.shift();if(kind==='Übergabe'){if(hold){pending=true;return null}return 1}if(kind==='Passen')return pass?1:2;if(kind==='Briefing')return cancel?2:1;throw Error('unexpected menu '+kind)},e=>{err=e});
 advancePoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible)rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}catch(e){err=e}},15);
 async function word(w){for(const l of w){const old=String(get('Eingabe'));await wait(()=>num('HainAktion')===0);await click('Biene '+l);await wait(()=>get('Eingabe')===old+l&&num('HainAktion')===0)}const old=num('Honig');await click('Biene Prüfen');await wait(()=>get('Eingabe')===''&&num('HainAktion')===0);assert(num('Honig')===old||num('Honig')===old+1)}
 async function collectProfiles(){await wait(()=>phase()==='Ende');for(const [side,label] of [[1,'Blau'],[2,'Rot']]){await click('Profil '+label);await wait(()=>num('ProfilSichtbar')===side);assert.equal(get('Profilcode'),get('Profil'+label));profiles.push({side,code:String(get('Profilcode'))})}}
 async function advance(dest,side,round,correct=true){
    bad=!correct;hold=true;pending=false;
    await click(get('Namen')[dest-1]);
    let end=Date.now()+30000;
    while(!pending&&phase()!=='Ende'&&Date.now()<end){
        if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){
            const sol=Number(get('Lösung')),before=num('LernVersuche');questions++;
            await click('Antwort '+(bad?sol%3+1:sol));
            await wait(()=>phase()!=='Auswahlfrage'||num('KlickAntwort')!==0||num('LernVersuche')>before,2000);
        }
        if(err)throw err;await sleep(5);
    }
    assert(pending||phase()==='Ende','turn never resolved: '+last);
    hold=false;if(pending){pending=false;await click('Menü 1');await wait(()=>map()||phase()==='Ende')}
    if(phase()!=='Ende'){
      assert.equal(num('Partei'),3-side);assert.equal(num('Runde'),round+(side!==starter?1:0));
      for(const [party,n,x,y] of [[1,'BOrt','BX','BY'],[2,'ROrt','RX','RY']]){
         assert.equal(Number(get('Besitz')[num(n)-1]),party);
         assert.equal(num(x),Number(get('X')[num(n)-1]));assert.equal(num(y),Number(get('Y')[num(n)-1]));
      }
    }
 }
 vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(map);
 assert.equal(num('Hotseat'),1);assert.equal(num('Partei'),starter);
 const origOwners=JSON.stringify(get('Besitz'));
 await click('HAIN');await wait(()=>phase()==='Hain');await word('KARTE');await word('KARTE');await click('Biene Zur Karte');await wait(()=>map()&&num('Honig')===1);
 assert.equal(num('XP'),1);assert.equal(get('Gefunden').length,1);assert.equal(num('Runde'),1);
 // A canceled attack changes neither location nor turn.
 cancel=true;const first=starter===1?5:4,loc=num(starter===1?'BOrt':'ROrt');await click(get('Namen')[first-1]);await wait(()=>map()&&lastMenu==='Briefing');cancel=false;
 assert.equal(num(starter===1?'BOrt':'ROrt'),loc);assert.equal(JSON.stringify(get('Besitz')),origOwners);
 await advance(first,starter,1,true);assert.equal(Number(get('Besitz')[first-1]),starter);assert.equal(num('XP'),0);assert.equal(num('Honig'),0);assert.equal(get('Gefunden').length,0);
 await click('HAIN');await wait(()=>phase()==='Hain');await word('KARTE');await click('Biene Zur Karte');await wait(()=>map()&&num('Honig')===1);assert.equal(num('XP'),1);
 // Other player retakes the same site, and gets independent XP credit.
 await advance(first,3-starter,1,true);assert.equal(Number(get('Besitz')[first-1]),3-starter);assert.equal(num('Honig'),1);assert.equal(get('Gefunden').length,1);assert.equal(num('XP'),31);
 // Starter fails; no ownership, progress or position changes.
 const before=JSON.stringify(get('Besitz'));await advance(first,starter,2,false);assert.equal(JSON.stringify(get('Besitz')),before);assert.equal(num('XP'),31);assert.equal(num('Honig'),1);
 // Pass is a real turn, confirmed and independent of capture.
 pass=true;await click('PASS');await wait(()=>map()&&num('Partei')===starter&&num('Runde')===3);pass=false;
 assert.equal(num('XP'),31);assert.equal(JSON.stringify(get('Besitz')),before);
 await advance(first,starter,3,true);assert.equal(num('XP'),31);
 // Opponent fails, starter keeps the field. End via two confirmed passes.
 await advance(first,3-starter,3,false);assert.equal(Number(get('Besitz')[first-1]),starter);
 pass=true;await click('PASS');await wait(()=>map()&&num('Partei')===3-starter);await click('PASS');await collectProfiles();
 assert.equal(num('Sieg'),starter);assert.equal(num('Runde'),5);assert.equal(profiles.length,2);
 assert.deepEqual(profiles.map(x=>x.side).sort(),[1,2]);assert(profiles.every(x=>/^HR1-31-/.test(x.code)));
 console.log('PASS Hotseat start',starter,'winner',num('Sieg'),'questions',questions,'profiles',JSON.stringify(profiles));
 }finally{clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit()}
}
(async()=>{await play(1);await play(2);console.log('PASS both start orders, actual answers, independent words/XP, attack, retreat, pass, two profiles')})().catch(e=>{console.error(e);process.exit(1)});
