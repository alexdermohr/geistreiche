// Real native Scratch VM. All commands are placed using sprite click events.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),set=(n,x)=>{v[n].value=x},phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 let setup=['2','8','Blockgans','3','6','7'],lesson=5,last='',error=null,blocked=0,questions=0,profile=false,edits=[];
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a='';
    if(setup.length)a=setup.shift();
    else if(q.includes('Blockmagie: Lektion'))a=String(lesson);
    else if(q.includes('Lerne zuerst'))blocked++;
    else if(q.includes('Welche Zeile?')||q.includes('1 löschen, 2 nach oben'))a=edits.shift();
    else if(/^1 .*2 /.test(q)&&!q.includes('Start'))a='1';
    else if(q.includes('5 Blockduell'))a='5';
    else if(q.includes('kostenlos (Blockmagie)'))a='1';
    else if(q.includes('Deine Zahl')||q.includes('Wort, Zahl oder Ziffernfolge')){a=String(get('Lösung'));questions++}
    else if(q.includes('Dein Profilcode steht'))profile=true;
    setTimeout(()=>rt.emit('ANSWER',a),6);
 }catch(e){error=e}});
 const wait=async(f,ms=12000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(12)}throw Error('timeout '+phase()+' '+last+' lesson='+get('BlockLektion')+' probe='+get('BlockProbe')+' '+get('BlockStatus')+' action='+get('BlockAktion'))};
 const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
 const editor=()=>phase()==='Blockwerkbank'&&num('BlockAktion')===0;
 async function open(n){lesson=n;await click('CODE');if(n===5&&num('BlockStufe')===0){await wait(()=>blocked===1&&num('MenüAktiv')===1);assert(!find('Menü 5').visible);rt.startHats('event_whenthisspriteclicked',null,find('Menü 5'));await sleep(100);assert.equal(num('MenüWahl'),-1);await click('Menü 0');await wait(()=>phase()==='Karte');return}await wait(editor)}
 async function add(slots){for(const slot of slots){const len=get('Dein Programm').length;await click('Blockpalette '+slot);await wait(()=>editor()&&get('Dein Programm').length===len+1)}}
 async function clear(){await click('Block Leeren');await wait(()=>editor()&&get('Dein Programm').length===0)}
 async function test(ok,step=false){await click(step?'Block Einzelschritt':'Block Test / Weiter');
    if(step){await wait(()=>phase()==='Blocklauf');let count=0;while(phase()!=='BlockErgebnis'&&count++<20){const pc=num('BlockPC'),t=num('BlockTest');await wait(()=>phase()==='BlockErgebnis'||phase()==='Blocklauf'&&num('BlockAktion')===0);if(phase()==='BlockErgebnis')break;await click('Block Test / Weiter');await wait(()=>phase()==='BlockErgebnis'||num('BlockPC')!==pc||num('BlockTest')!==t)}}
    await wait(()=>phase()==='BlockErgebnis'&&num('BlockAktion')===0);assert.equal(num('BlockErfolg'),ok?1:0,get('BlockStatus'));await click('Block Test / Weiter');
 }
 const menuPoll=driveMenus(rt,v,(kind,allowed)=>{if(['Start','Held','ProfilHeld'].includes(kind))return setup.shift();if(kind==='Zauberbuch'){if(!allowed.includes(String(lesson))){blocked++;return null}return lesson}if(kind.startsWith('Vorhersage '))return 1;if(['BlockZeile','BlockEdit'].includes(kind))return edits.shift();if(kind==='Briefing')return allowed.includes('5')?5:1;if(kind==='SchutzgeistCode')return 1;throw Error('unexpected menu '+kind)},e=>{error=e});
 const advancePoll=setInterval(()=>{try{const t=find('Weiter');if(num('Weiter')===1&&t.visible)rt.startHats('event_whenthisspriteclicked',null,t)}catch(e){error=e}},15);
 vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(()=>phase()==='Karte');
 const original=JSON.stringify(get('Besitz')),pos=num('BOrt');
 await open(5);assert.equal(num('BlockStufe'),0);
 await open(1);await add([1,2,2]);await test(false);await wait(editor);edits=['1','3'];await click('Block Ändern');await wait(()=>editor()&&get('Dein Programm')[0]==='Ändere x um 30');edits=['2','3'];await click('Block Ändern');await wait(()=>editor()&&get('Dein Programm')[2]==='Sage „Hallo!“');await test(true,true);await wait(()=>editor()&&num('BlockProbe')===2);await add([3,1]);await test(true);await wait(()=>phase()==='Karte'&&num('BlockStufe')===1);
 console.log('PASS events, sequence, wrong order, step execution and transfer');
 await open(2);await add([1,3]);await test(false);await wait(editor);assert.equal(num('BlockFehler'),1);await clear();await add([1,1,1,3,3]);await test(true);await wait(()=>editor()&&num('BlockProbe')===2);await add([3,3,2,2,2]);await test(true);await wait(()=>phase()==='Karte'&&num('BlockStufe')===2);
 console.log('PASS actual movement, wall collision, two different valid routes');
 await open(3);await add([2]);await test(false);await wait(editor);await clear();await add([2,4]);await test(true);await wait(()=>editor()&&num('BlockProbe')===2);await add([3,4]);await test(true);await wait(()=>phase()==='Karte'&&num('BlockStufe')===3);
 console.log('PASS missing loop body rejected, repeat 3 and repeat 4');
 await open(4);await add([2]);await test(false);await wait(editor);await clear();await add([1,2,3]);await test(true);await wait(()=>editor()&&num('BlockProbe')===2);await add([1,3,2]);await test(true);await wait(()=>phase()==='Karte'&&num('BlockStufe')===4);
 console.log('PASS both switch values tested; inverse transfer');
 await open(5);await add([1,4,2]);await test(true);await wait(()=>editor()&&num('BlockProbe')===2);await add([1,5,2]);await test(true);await wait(()=>phase()==='Karte'&&num('BlockStufe')===5);
 assert.equal(JSON.stringify(get('Besitz')),original);assert.equal(num('BOrt'),pos);assert.equal(num('Runde'),1);assert.equal(num('XP'),0);assert.equal(num('Honig'),0);assert.equal(num('LernVersuche'),0);
 console.log('PASS all five lessons sequentially; no XP, ownership, movement or opponent turn');
 await open(6);await add([1,2,3,4,5,6]);await test(true);await wait(()=>phase()==='Karte'&&num('BlockAbschluss')===1);assert.equal(num('Runde'),1);assert.equal(num('XP'),0);console.log('PASS combined guardian exam: loop, variable and both conditions');
 // The first accessible arithmetic site has a loop task. Normal encounter still owns the transaction.
 const dest=2;assert.equal(Number(get('Typ')[dest-1]),2);
 await click(get('Namen')[dest-1]);await wait(editor);assert.equal(num('BlockLektion'),3);
 assert.equal(num('BlockProbe'),3);await add([1,4]);await test(true);
 await wait(()=>phase()==='Karte'&&num('Runde')===2,30000);
 assert.equal(Number(get('Besitz')[dest-1]),1);assert.equal(num('Blau'),1);assert(num('Rot')<=1);assert(num('GegnerVersuche')>=3);assert.equal(num('XP'),30);assert.equal(num('LernRichtig'),3);
 console.log('PASS optional block duel, remaining subject tasks, exactly one ordinary capture and enemy turn');
 await click(get('Namen')[dest-1]);await wait(()=>phase()==='Karte'&&num('BlockSchutzgeistbonus')===1);assert.equal(Number(get('Schutz')[dest-1]),2);assert.equal(num('Honig'),0);assert.equal(num('HonigGenutzt'),1);assert.equal(num('Runde'),2);console.log('PASS free guard uses existing tactical limit, no extra turn');
 // A final-round fixture at the northern bridge tests a guarded programming encounter and actual profile export.
 get('Besitz')[9]=1;get('Schutz')[9]=1;get('Besitz')[8]=2;get('Schutz')[8]=1;set('BOrt',10);set('BX',Number(get('X')[9]));set('BY',Number(get('Y')[9]));set('ROrt',9);set('RX',Number(get('X')[8]));set('RY',Number(get('Y')[8]));set('Runde',24);set('HonigGenutzt',0);
 await click(get('Namen')[8]);await wait(editor);assert.equal(num('BlockLektion'),5);assert.equal(num('BlockProbe'),4);
 await add([1,2]);await test(false);await wait(editor);await click('Block Zurück');await wait(()=>editor()&&num('BlockProbe')===3);await add([1,4,2,3,2]);await test(true);await wait(()=>phase()==='Ende'&&find('Profilcode anzeigen').visible,30000);await click('Profilcode anzeigen');await wait(()=>num('ProfilSichtbar')===1);
 const code=get('Profilcode');assert.match(code,/^HR2-.*-5$/);assert.equal(Number(get('Besitz')[8]),1);console.log('PASS guarded transfer, failed attempt, new repair and HR2 export',code);
 setup=['3',code,'2','Transfergans','1'];vm.greenFlag();await wait(()=>phase()==='Karte'&&get('Held')==='Transfergans');assert.equal(num('BlockStufe'),5);assert.equal(num('BlockAbschluss'),0);assert.equal(num('BlockSchutzgeistbonus'),0);assert.equal(num('Runde'),1);console.log('PASS actual exported profile reimport, new map bonus reset');
 clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
