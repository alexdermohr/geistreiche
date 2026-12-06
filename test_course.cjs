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
 let error=null,last=[],setup=['4','8','Testgans','3','6','7'],menu=['8','0'],work=['6','7','2','42'],pending=false,hold=true,profile=false;
 const origWait=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>origWait({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
 const answer=q=>{
   if(q==null)return;
   try{
     let a='';
     if(setup.length)a=setup.shift();
     else if(q.includes('Kopf:'))a=menu.shift();
     else if(q.includes('Erste ganze')||q.includes('Zweite ganze')||q.includes('Rechenart:')||q.includes('Deine Aufgabe:'))a=work.shift();
     else if(q.includes('1 Start'))a='1';
     else if(q.includes('Lies die Karte.')&&hold){pending=true;return}
     else if(q.includes('Deine Zahl')||q.includes('Wähle 1, 2 oder 3.')||q.includes('Wort, Zahl oder Ziffernfolge'))a=String(get('Lösung'));
     last.push([String(q),a]);if(last.length>10)last.shift();console.log('Q',phase(),String(q).slice(0,100),'=>',a);
     setTimeout(()=>rt.emit('ANSWER',a??''),8);
   }catch(e){error=e}
 };
 rt.on('QUESTION',answer);
 const menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held','ProfilHeld'].includes(kind))return setup.shift();if(kind==='Rucksack')return menu.shift();if(kind==='Rechenart')return work.shift();if(kind==='Briefing')return 1;throw Error('unexpected menu '+kind)},e=>{error=e});
 vm.setTurboMode(true);vm.start();vm.greenFlag();
 const clickPoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible){if(hold&&phase()==='Aufgabe'&&stage.getCostumes()[stage.currentCostume].name.startsWith('Parcours '))pending=true;else click('Weiter');}if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){click('Antwort '+Number(get('Lösung')));}}catch(e){error=e}},20);
 const wait=async(f,ms=20000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(15)}throw Error('timeout '+phase()+' round '+get('Runde')+' '+JSON.stringify(last))};
 await wait(()=>phase()==='Karte'&&find('BEUTE').visible);
 click('BEUTE');await wait(()=>phase()==='Karte'&&work.length===0&&menu.length===0);
 assert.equal(num('XP'),0);assert.equal(num('Runde'),1);console.log('PASS own generated arithmetic in workshop, no turn');
 // Final-round fixture: test the actual movement and profile code, not a second game engine.
 set('Besitz',[...Array(32).fill(0),1,2]);set('Schutz',Array(34).fill(0));get('Besitz')[19]=1;get('Schutz')[19]=1;set('BOrt',20);set('BX',Number(get('X')[19]));set('BY',Number(get('Y')[19]));set('ROrt',34);set('RX',Number(get('X')[33]));set('RY',Number(get('Y')[33]));set('Blau',1);set('Rot',0);set('Runde',4);
 const dest=28;await wait(()=>find(get('Namen')[dest-1]).visible);
 click(get('Namen')[dest-1]);await wait(()=>pending);
 assert.equal(phase(),'Aufgabe');assert.equal(num('Schritte'),0);await sleep(250);assert.equal(num('Schritte'),0);assert.equal(num('Runde'),4);
 hold=false;click('Weiter');await wait(()=>phase()==='Parcours'&&find('Paketgans').visible);
 const grid=get('Raster');assert.equal(grid.length,35);
 const pathToGoal=()=>{const q=[[1,1,[]]],seen=new Set(['1,1']);while(q.length){const [x,y,p]=q.shift();if(x===7&&y===5)return p;for(const [nx,ny] of [[x+1,y],[x-1,y],[x,y+1],[x,y-1]]){const k=nx+','+ny;if(nx<1||nx>7||ny<1||ny>5||seen.has(k)||grid[(ny-1)*7+nx-1]==='#')continue;seen.add(k);q.push([nx,ny,[...p,[nx,ny]]])}}throw Error('unsolvable maze')};
 function mouse(x,y,down){vm.postIOData('mouse',{x:72+48*(x-1)+24,y:86+40*(y-1)+20,canvasWidth:480,canvasHeight:360,isDown:down})}
 // A diagonal click is not a legal step, even if the destination tile is open.
 mouse(2,2,true);await sleep(150);mouse(2,2,false);assert.equal(num('PX'),1);assert.equal(num('PY'),1);assert.equal(num('Schritte'),0);
 const route=pathToGoal();
 assert(route.length<=num('Schrittlimit'));
 for(const [x,y] of route){mouse(x,y,true);await wait(()=>num('PX')===x&&num('PY')===y,3000);mouse(x,y,false);await sleep(30)}
 await wait(()=>phase()==='Ende'&&find('Profilcode anzeigen').visible,30000);
 assert.equal(num('ProfilSichtbar'),0);click('Profilcode anzeigen');await wait(()=>num('ProfilSichtbar')===1);assert(String(get('Profilcode')).startsWith('HR1-'));click('Profilcode anzeigen');await wait(()=>num('ProfilSichtbar')===0);
 assert.equal(Number(get('Besitz')[dest-1]),1);assert.equal(num('Runde'),5);assert.equal(num('XP'),20);assert.equal(num('LernRichtig'),2);assert(num('Rot')<=1);assert(num('GegnerVersuche')>=2);
 assert.match(get('Profilcode'),/^HR1-20-3-3-000-0-000100-leer-leer-Stiefel-1$/);
 console.log('PASS maze movement, illegal diagonal rejected, no timer, guardian reward, final profile',get('Profilcode'));
 clearInterval(menuPoll);clearInterval(clickPoll);vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
