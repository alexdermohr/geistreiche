// Legitimate full campaigns in both directions. Opponent intentionally passes.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function play(attacker){
 let menuPoll,advancePoll;const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 try{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.002)},u);
 let setup=['6','8','Blau','1','4','7','8','Rot','3','5','7',String(attacker)],last='',err=null,profiles=[],siege=[],turns=0;
 const castle=attacker===1?34:33;
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a='';
    if(setup.length)a=setup.shift();
    else if(q.includes('Zug abgeben?')||q.includes('1 Start'))a='1';
    else if(q.includes('Deine Zahl')||q.includes('Wort, Zahl oder Ziffernfolge')){a=String(get('Lösung'));if(num('Besuch')===castle)siege.push(num('Art'))}
    else if(q.includes('Dein Profilcode steht'))profiles.push({side:num('Partei'),code:String(get('Profilcode'))});
    setTimeout(()=>rt.emit('ANSWER',a),5);
 }catch(e){err=e}});
 const wait=async(f,ms=20000)=>{let end=Date.now()+ms;while(Date.now()<end){if(err)throw err;if(f())return;await sleep(5)}throw Error('timeout '+phase()+' round '+get('Runde')+' side '+get('Partei')+' '+last)};
 const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
 const map=()=>phase()==='Karte'&&num('Auswahl')===0;
 menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held','Startpartei'].includes(kind))return setup.shift();if(['Übergabe','Passen','Briefing'].includes(kind))return 1;throw Error('unexpected menu '+kind)},e=>{err=e});
 advancePoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible)rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}catch(e){err=e}},15);
 vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(map);
 while(num('Sieg')===0&&turns<48){
    await wait(()=>map()||num('Sieg')>0);if(num('Sieg')>0)break;
    const side=num('Partei'),before=num('Runde');turns++;
    if(side!==attacker){await click('PASS');await wait(()=>map()&&num('Partei')!==side||num('Sieg')>0);continue}
    const owners=get('Besitz').map(Number),loc=num(side===1?'BOrt':'ROrt'),q=[loc],seen=new Set(q),candidates=[];
    const fields=new Set(owners.map((o,i)=>o===side?Number(get('FachID')[i]):0).filter(x=>x>=1&&x<=4));
    const eligible=before>=9&&num(side===1?'Blau':'Rot')>=6&&fields.size>=3;
    while(q.length){const i=q.shift();for(let j=1;j<=5;j++){const k=Number(get('N'+j)[i-1]);if(!k||seen.has(k))continue;seen.add(k);if(owners[k-1]===side){q.push(k);continue}if(k<=32||k===castle&&eligible)candidates.push(k)}}
    const dist=k=>Math.abs(Number(get('X')[k-1])-Number(get('X')[castle-1]))+Math.abs(Number(get('Y')[k-1])-Number(get('Y')[castle-1]));
    function score(k){if(k===castle)return 10000;let x=fields.has(Number(get('FachID')[k-1]))?0:20;if(Number(get('Typ')[k-1])===16)x-=100;return x-dist(k)*.7}
    candidates.sort((a,b)=>score(b)-score(a)||a-b);assert(candidates.length);
    const dest=candidates[0];await click(get('Namen')[dest-1]);
    let end=Date.now()+30000;
    while(!(map()&&num('Partei')!==side)&&num('Sieg')===0&&Date.now()<end){
        if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){
            if(num('Besuch')===castle)siege.push(num('Art'));const n=num('LernVersuche');await click('Antwort '+num('Lösung'));await wait(()=>phase()!=='Auswahlfrage'||num('KlickAntwort')!==0||num('LernVersuche')>n,2000)
        }
        if(phase()==='Parcours'){
            const x=num('PX'),y=num('PY'),grid=get('Raster'),todo=[[x,y,[]]],s=new Set([x+','+y]);let route;
            while(todo.length){const [xx,yy,p]=todo.shift();if(xx===7&&yy===5){route=p;break}for(const [nx,ny] of [[xx+1,yy],[xx-1,yy],[xx,yy+1],[xx,yy-1]]){const key=nx+','+ny;if(nx<1||nx>7||ny<1||ny>5||s.has(key)||grid[(ny-1)*7+nx-1]==='#')continue;s.add(key);todo.push([nx,ny,[...p,[nx,ny]]])}}
            assert(route);
            for(const [nx,ny] of route){vm.postIOData('mouse',{x:72+48*(nx-1)+24,y:86+40*(ny-1)+20,canvasWidth:480,canvasHeight:360,isDown:true});await wait(()=>num('PX')===nx&&num('PY')===ny,3000);vm.postIOData('mouse',{x:0,y:0,canvasWidth:480,canvasHeight:360,isDown:false});await sleep(5)}
        }
        if(err)throw err;await sleep(5);
    }
    assert(map()&&num('Partei')!==side||num('Sieg')>0,'unresolved '+last);
    assert.equal(Number(get('Besitz')[dest-1]),side);console.log('campaign',attacker,before,dest,get('Namen')[dest-1]);
 }
 await wait(()=>phase()==='Ende',30000);for(const [side,label] of [[1,'Blau'],[2,'Rot']]){await click('Profil '+label);await wait(()=>num('ProfilSichtbar')===side);assert.equal(get('Profilcode'),get('Profil'+label));profiles.push({side,code:String(get('Profilcode'))})}assert.equal(num('Sieg'),attacker);assert.equal(Number(get('Besitz')[castle-1]),attacker);
 assert(new Set(siege).size>=4);assert(profiles.find(x=>x.side===attacker).code.match(/^HR1-[1-9]/));assert(profiles.find(x=>x.side===3-attacker).code.match(/^HR1-0-/));
 console.log('PASS full Hotseat campaign',attacker,'siege round',num('Runde'),'subjects',JSON.stringify(siege),'profiles',JSON.stringify(profiles));
 }finally{clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit()}
}
(async()=>{await play(Number(process.argv[2]||1))})().catch(e=>{console.error(e);process.exit(1)});
