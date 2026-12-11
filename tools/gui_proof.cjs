const wordBridge=require("./wordbridge_test.cjs");
// Real browser touch acceptance for Geistreiche 2 preview.
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const output=process.env.GUI_EVIDENCE||path.join(__dirname,'..','gui-evidence');
const file=path.resolve(process.env.GEISTREICHE_SB3||path.join(__dirname,'..','Geistreiche.sb3'));
const uri='https://raw.githubusercontent.com/alexdermohr/geistreiche/local-test/Geistreiche.sb3';
const flowerEditor=process.argv.includes('--flower-editor');
const interactiveEditor=process.argv.includes('--interactive-editor');
const repairEditor=process.argv.includes('--repair-editor');
// Site taps follow the built project's authoritative coordinates.
const sitePoints=JSON.parse(require('node:child_process').execFileSync('python3',['-c',
 'import json,sys,zipfile; p=json.loads(zipfile.ZipFile(sys.argv[1]).read("project.json")); print(json.dumps({int(t["name"].split()[1]):[240+t["x"],180-t["y"]] for t in p["targets"] if t["name"].startswith("Ort ")}))',
 file],{encoding:'utf8'}));

const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 fs.mkdirSync(output,{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,headless:true,args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  const context=await browser.newContext({viewport:{width:980,height:740},deviceScaleFactor:1,hasTouch:true,locale:'de-DE'});
  const page=await context.newPage();
  const errors=[];
  // TurboWarp loads its own addon translations lazily from turbowarp.org. A
  // timeout of exactly that chunk is an external network fault, not a game
  // error; it is reported but not counted. Every other page error counts.
  const external=e=>/^ChunkLoadError: Loading chunk \d+ failed\.\n\(timeout: https:\/\/turbowarp\.org\/js\/[^)]*addon-l10n-[\w.-]+\.js\)$/.test(e);
  page.on('pageerror',e=>{const text=String(e);if(external(text)){console.log('EXTERNAL PAGE ERROR (not counted)',text);return}errors.push(text);console.log('PAGE ERROR',text)});
  await page.route(uri,r=>r.fulfill({path:file,contentType:'application/octet-stream',headers:{'Access-Control-Allow-Origin':'*'}}));
  const box=async()=>{
   for(let i=0;i<120;i++){
    const boxes=(await Promise.all((await page.locator('canvas').all()).map(x=>x.boundingBox()))).filter(x=>x&&x.width>=240&&x.height>=180&&Math.abs(x.width/x.height-4/3)<.03);
    if(boxes.length)return boxes.sort((a,b)=>b.width*b.height-a.width*a.height)[0];
    await sleep(200);
   }
   throw Error('No stage canvas');
  };
  // Observe the actual Scratch VM read-only; all game input is touch.
  const state=()=>page.evaluate(()=>{
    let vm=window.__geistreicheVM;
    if(!vm){
      for(const canvas of document.querySelectorAll('canvas')){
        for(let el=canvas;el&&!vm;el=el.parentElement){
          const key=Object.keys(el).find(k=>k.startsWith('__reactFiber')||k.startsWith('__reactInternalInstance'));
          for(let f=el[key];f&&!vm;f=f.return){
            for(const p of [f.memoizedProps,f.pendingProps,f.stateNode?.props,f.stateNode?.state]){
              if(p?.vm?.runtime?.getTargetForStage){vm=p.vm;break;}
            }
          }
        }
      }
      if(vm)window.__geistreicheVM=vm;
    }
    const stage=vm?.runtime?.getTargetForStage();
    return stage?Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v.value])):null;
  });
  const waitText=async(s,ms=12000)=>{
    const tests={
      Runde:v=>v.Phase==='Karte', KARTE:v=>v.Wort==='KARTE',
      'Neues Wort':v=>v.Wortmeldung==='Neues Wort',
      MuffinVorrat:v=>v.Phase==='Muffins',
      GeistFrage:v=>v.Phase==='GeistProbe'&&!!v.GeistFrage,
      'Weg gesperrt!':v=>v.GansMeldung==='Weg gesperrt!',
      'Noch nicht gleichmäßig verteilt.':v=>v.Hinweis==='Noch nicht gleichmäßig verteilt.'
    };
    const test=tests[s]||((v)=>v.GeistMeldung===s);
    const end=Date.now()+ms;let v;
    while(Date.now()<end){v=await state();if(v&&test(v)){await sleep(250);return}await sleep(100)}
    throw Error('Expected GUI state '+s+' '+JSON.stringify(v));
  };
  const geometry=async(scene="Muffins",exclude=[])=>{
    const bounds=await page.evaluate((exclude)=>{
      const vm=window.__geistreicheVM;
      return vm.runtime.targets.filter(t=>!t.isStage&&t.visible&&!exclude.some(prefix=>t.getName().startsWith(prefix))).map(t=>{
        const b=vm.runtime.renderer.getBounds(t.drawableID);
        return {name:t.getName(),left:b.left,right:b.right,top:b.top,bottom:b.bottom};
      });
    },exclude);
    for(const a of bounds)assert(a.left>=-240&&a.right<=240&&a.top<=180&&a.bottom>=-180,'Offstage '+JSON.stringify(a));
    for(let i=0;i<bounds.length;i++)for(let j=i+1;j<bounds.length;j++){
      const a=bounds[i],b=bounds[j];
      assert(Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.top,b.top)-Math.max(a.bottom,b.bottom)<=1,
        scene+' overlap '+JSON.stringify([a,b]));
    }
    console.log('LAYOUT GEOMETRY',scene,JSON.stringify(bounds));
  };
  const rawTap=async(x,y,delay=650)=>{let b=await box();await page.touchscreen.tap(b.x+b.width*x/480,b.y+b.height*y/360);await sleep(delay)};
  // Legacy play-path previews acknowledge the native editing steps by real
  // touches. The editor authoring proof separately performs actual edits.
  const tap=async(x,y,delay=650)=>{
    await rawTap(x,y,delay);
    for(let i=0;i<3;i++){
      const v=await state();
      if(!['Heldenstart','Jubelwerkstatt'].includes(v?.Phase))return;
      const phase=v.Phase,side=v.Spieler;
      await rawTap(240,330);
      for(let j=0;j<100;j++){
        const next=await state();if(next?.Phase!==phase||next?.Spieler!==side)break;
        await sleep(100);
      }
    }
    assert(!['Heldenstart','Jubelwerkstatt'].includes((await state())?.Phase),'Editing acknowledgement did not advance');
  };
  const tapSite=async(i)=>tap(...sitePoints[i]);
  const snap=async(name)=>{const b=await box();await page.screenshot({path:path.join(output,name+'.png'),clip:b});
    console.log('SCREEN',name,JSON.stringify(b),(await page.locator('body').first().innerText()).split('TurboWarp ist')[0].replace(/\n/g,' | ').slice(0,350))};
  if(flowerEditor||interactiveEditor||repairEditor){
    page.on('dialog',d=>d.accept());
    await page.goto('https://scratch.mit.edu/projects/editor/',{waitUntil:'domcontentloaded',timeout:60000});
    await page.getByRole('button',{name:'File menu'}).click();
    const [chooser]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);
    await chooser.setFiles(file);
    await page.getByText('01 Hallo Blau',{exact:true}).first().waitFor({state:'attached',timeout:600000});
  }else await page.goto('https://turbowarp.org/?'+new URLSearchParams({project_url:uri}),{waitUntil:'domcontentloaded',timeout:60000});
  const flag=page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first();
  await flag.waitFor({state:'visible',timeout:60000});
  const full=page.locator('img[alt="Enter full screen mode"]').first();
  if(!flowerEditor&&!interactiveEditor&&!(process.argv.includes('--entgeisterung')||process.argv.includes('--strategie'))&&await full.count()&&await full.isVisible()){await full.click();await sleep(500)}
  // Every mode waits for the loaded project; clicking the flag while the
  // player is still decoding costumes blocks the page.
  for(let i=0;i<600;i++){if(await state())break;await sleep(200)}
  assert(await state(),'VM not loaded');
  if((process.argv.includes('--entgeisterung')||process.argv.includes('--strategie'))){
    // Dismiss external TurboWarp's startup/load-project modal if present.
    // Never force game clicks through an overlay.
    await page.keyboard.press('Escape');
    const close=page.locator('[class*="modal_close-button"],[class*="close-button_close-button"],[aria-label="Close"],[aria-label="Schließen"]').filter({visible:true});
    for(let i=0;i<3;i++){if(!(await close.count()))break;await close.first().click({timeout:3000});await sleep(250)}
    const overlay=page.locator('[class*="stage_green-flag-overlay-wrapper"]').filter({visible:true}).first();
    if(await overlay.count()){
      // The visible stage flag is the actual player-mode start control. On a
      // busy software renderer the tap can time out; then the equally real
      // green-flag button of the player starts the project.
      try{await overlay.tap({timeout:20000})}catch(e){console.log('Stage flag tap timed out; using the green-flag button');await flag.click({timeout:20000})}
      await overlay.waitFor({state:'hidden',timeout:10000});
    }else{
      await flag.click({timeout:10000});
    }
    const b=await box();
    console.log('STAGE INPUT',await page.evaluate(({x,y})=>{const el=document.elementFromPoint(x,y);return el?.outerHTML.slice(0,600)},{x:b.x+b.width*158/480,y:b.y+b.height*205/360}));
  }else await flag.click();
  await sleep(2500);await snap('01-start');
  if(interactiveEditor){
    const until=async(test)=>{for(let i=0;i<200;i++){const v=await state();if(v&&test(v))return v;await sleep(100)}throw Error('state timeout '+JSON.stringify(Object.fromEntries(Object.entries(await state()||{}).filter(([k,v])=>!Array.isArray(v)))))};
    const target=async(name)=>{
      for(let i=0;i<100;i++){
        const pos=await page.evaluate(name=>{
          const m=/^Logik Karte (\d+)$/.exec(name);
          const t=window.__geistreicheVM.runtime.targets.find(t=>m?t.getName()==='Logik Karten'&&Number(Object.values(t.variables).find(v=>v.name==='Kartennr')?.value)===Number(m[1]):t.getName()===name);
          return t&&t.visible?[240+t.x,180-t.y]:null;
        },name);
        if(pos){await tap(...pos);return}
        await sleep(100);
      }
      throw Error('missing visible target '+name);
    };
    const start=async(site,task,scene)=>{
      await flag.click();await until(v=>v.Phase==='Modus');
      await target('Zwei Spieler');await until(v=>v.Phase==='Karte');
      // Only map location and visit rotation are fixture inputs. All puzzle
      // cards, allocations, route moves, failures and successes use real touch.
      await page.evaluate(({site,task})=>{
        const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
        const adjacent=(a,b)=>v.KanteA.value.some((x,i)=>(Number(x)===a&&Number(v.KanteB.value[i])===b)||(Number(x)===b&&Number(v.KanteB.value[i])===a));
        const origin=Array.from({length:30},(_,i)=>i+1).find(n=>n!==2&&adjacent(n,site));
        const off=Number(v.Aufgabenoffset.value[site-1])-1,cnt=Number(v.Aufgabenzahl.value[site-1]);
        const index=v.Aufgabenpool.value.slice(off,off+cnt).map(Number).indexOf(task);
        if(!origin||index<0)throw Error('invalid fixture');
        v.Ort.value=[origin,2];v.Besitz.value=[1,2,...Array(28).fill(0)];v.Besitz.value[origin-1]=1;v.Versuche.value[site-1]=index;
      },{site,task});
      await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
      await tapSite(site);
      const v=await until(v=>v.Phase===scene);assert.equal(Number(v.Aufgabe),task);
      await snap('I'+task+'-start');return v;
    };
    for(const [site,task,solution] of [[4,67,[1,2,3]],[12,125,[1,2,3,4]]]){
      const init=await start(site,task,'Logical');await geometry('Karten '+task);
      assert.notDeepEqual(init.LogikReihe.map(Number),solution);
      await target('Logik prüfen');await until(v=>Number(v.LogikFehler)>0);
      assert.equal(Number((await state()).Besitz[site-1]),0);await snap('I'+task+'-fehler');
      for(let i=0;i<solution.length;i++){
        const current=(await state()).LogikReihe.map(Number);
        if(current[i]===solution[i])continue;
        const j=current.indexOf(solution[i]);
        await target('Logik Karte '+(i+1));await until(v=>Number(v.LogikAuswahl)===i+1);
        await geometry('Karte ausgewählt '+task);await snap('I'+task+'-auswahl');
        await target('Logik Karte '+(j+1));await until(v=>Number(v.LogikAuswahl)===0&&Number(v.LogikReihe[i])===solution[i]);
      }
      await target('Logik prüfen');await until(v=>v.Phase==='Feedback');
      assert.equal(Number((await state()).Besitz[site-1]),1);await snap('I'+task+'-erfolg');
    }
    const init=await start(3,65,'Muffins');assert.equal(Number(init.MuffinVorrat),10);
    for(let i=1;i<=3;i++)for(let j=1;j<=2;j++){await target('Korb '+i);await until(v=>Number(v.Koerbe[i-1])===j)}
    await target('Muffin prüfen');await until(v=>v.Hinweis==='Verteile möglichst viele gleichmäßig.');
    await snap('I65-fehler');
    await target('Muffin Blume');await until(v=>v.Phase==='Blume');
    await target('Zurück');await until(v=>v.Phase==='Muffins');
    await page.waitForFunction(()=>{const stage=window.__geistreicheVM.runtime.getTargetForStage();return stage.getCostumes()[stage.currentCostume].name==='Muffins Teilen'});
    assert.deepEqual((await state()).Koerbe.map(Number),[2,2,2]);assert.equal(Number((await state()).MuffinVorrat),4);
    await snap('I65-rueckkehr');
    for(let i=1;i<=3;i++){await target('Korb '+i);await until(v=>Number(v.Koerbe[i-1])===3)}
    assert.equal(Number((await state()).MuffinVorrat),1);
    await target('Muffin prüfen');await until(v=>v.Phase==='Feedback');assert.equal(Number((await state()).Besitz[2]),1);await snap('I65-erfolg');
    await start(8,60,'Gans');
    await target('Gans Norden');await until(v=>Number(v.GansY)===0);
    await target('Gans Osten');await until(v=>Number(v.GansX)===1);
    await target('Gans Osten');await until(v=>Number(v.GansFehler)===1);await snap('I60-felsen');
    await target('Gans Neustart');await until(v=>Number(v.GansX)===0&&Number(v.GansY)===1);
    await target('Gans Süden');await until(v=>Number(v.GansY)===2);
    for(let i=1;i<=4;i++){await target('Gans Osten');await until(v=>Number(v.GansX)===i)}
    await target('Gans Norden');await until(v=>Number(v.GansY)===1);
    await target('Gans prüfen');await until(v=>v.Phase==='Feedback');assert.equal(Number((await state()).Besitz[7]),1);await snap('I60-erfolg');
    assert.deepEqual(errors,[]);console.log('PASS official Scratch editor touch: two new card tasks, rest distribution, detour and failures');return;
  }

  if((process.argv.includes('--entgeisterung')||process.argv.includes('--strategie'))){
    const pattern=process.argv.includes('--mustergeist');
    const until=async(test)=>{for(let i=0;i<150;i++){const v=await state();if(v&&test(v))return v;await sleep(100)}throw Error('state timeout '+JSON.stringify(Object.fromEntries(Object.entries(await state()||{}).filter(([k,v])=>!Array.isArray(v)))))};
    const target=async(name)=>{
      for(let i=0;i<100;i++){
        const pos=await page.evaluate(name=>{
          // Clone groups share one sprite name; members are identified by their local number.
          const groups=[[/^Geist Antwort (\d+)$/,'Geist Antworten','Antwortnr'],[/^Ungeist Testzahl (\d+)$/,'Ungeist Testzahlen','Testzahlnr'],[/^Blütenblatt ([1-6])$/,'Blütenblätter','Blattnr'],[/^Mengen Behälter (\d+)$/,'Mengen Behälter','Behälternr'],[/^Muffinportion (\d+)$/,'Muffinportionen','Portionsnr'],[/^Gansenduell Feld (\d+)$/,'Gansenduell Felder','Feldnr'],[/^Wortduell Teil (\d+)$/,'Wortduell Teile','Teilnr'],[/^Naturduell Feld (\d+)$/,'Naturduell Felder','Beetnr']];
          const g=groups.find(([re])=>re.test(name));
          const t=window.__geistreicheVM?.runtime.targets.find(t=>g?t.getName()===g[1]&&Number(Object.values(t.variables).find(v=>v.name===g[2])?.value)===Number(g[0].exec(name)[1]):t.getName()===name);
          return t&&t.visible?[240+t.x,180-t.y]:null;
        },name);
        if(pos){await tap(...pos);return}
        await sleep(100);
      }
      throw Error('missing visible target '+name);
    };
    if(process.argv.includes('--strategie')){
      if(process.argv.includes('--ortsduelle')){
        // Only the neighboring heroes and ownership are set up by the
        // fixture. Every action, invalid tap, finish and restart is GUI input.
        const bit=(m,i)=>!!(Number(m)&1<<(i-1));
        const score=m=>{let s=0;for(let i=1;i<=9;i++)if(bit(m,i)){s++;for(let j=i+1;j<=9;j++)if(bit(m,j)&&Math.abs(Math.floor((i-1)/3)-Math.floor((j-1)/3))+Math.abs((i-1)%3-(j-1)%3)===1)s++}return s};
        const wordState=v=>({a:Number(v.DuellAngreifer),side:Number(v.MiniAmZug),r:Number(v.MiniRunde),...wordBridge.state(k=>v[k])});
        const number=(x,i)=>[0,x+1,x-1,x+3,x*2,x%2===0?x/2:0][i];
        const legalNumber=(x,i)=>Number.isInteger(number(x,i))&&number(x,i)>=1&&number(x,i)<=30&&number(x,i)!==x;
        const nature=v=>Array.from({length:9},(_,i)=>i+1).filter(i=>Number(bit(v.NaturSonne,i))===Number(v.NaturSaat)&&!bit(Number(v.NaturBlau)|Number(v.NaturRot),i));
        const unchanged=(a,b,keys)=>assert.deepEqual(keys.map(k=>b[k]),keys.map(k=>a[k]));
        const start=async(site,origin,kind,variant)=>{
          await target('Zwei Spieler');await until(v=>v.Phase==='Karte');
          if(site===5){
            const before=await state();
            await target('Kampfarten öffnen');await until(v=>v.Phase==='Kampfarten');
            await geometry('Kartenlegende');await snap('O00-kampfarten');
            await target('Kampfarten zurück');await until(v=>v.Phase==='Karte');
            unchanged(before,await state(),['Ort','Besitz','Zug','Runde','Spieler','Funde1','Funde2']);
            await snap('O01-karte');
          }
          await page.evaluate(({site,origin})=>{
            const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
            v.Ort.value=[origin,site];v.Besitz.value=[1,2,...Array(28).fill(0)];v.Besitz.value[origin-1]=1;v.Besitz.value[site-1]=2;
          },{site,origin});
          await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
          await tapSite(site);const v=await until(v=>v.Phase===kind);
          assert.equal(Number(v.DuellVariante),variant);
          assert.equal(Number(v.DuellAngreifer),1);
          return v.Besitz.slice();
        };
        const restart=async()=>{await flag.click();await until(v=>v.Phase==='Modus')};
        for(const [site,origin,kind,variant] of [
          [5,17,'ZahlenDuell',1],[4,6,'WortDuell',1],[9,7,'NaturDuell',1],
          [27,23,'MuffinDuell',3],[10,8,'MuffinDuell',5],
          [13,12,'GansenDuell',6],[2,9,'DuellPlan',2]
        ]){
          const only=process.argv.find(x=>x.startsWith('--sites='));if(only&&!only.slice(8).split(',').map(Number).includes(site))continue;
          const owners=await start(site,origin,kind,variant);
          // Word selection deliberately frames the chosen tile. Wind field
          // overlays are intentional; validate their separate tap geometry.
          const exclude=kind==='WortDuell'?[]:kind==='GansenDuell'?['Gansenduell Gänse','Gansenduell Briefe','Gansenduell Felder']:kind==='DuellPlan'?['08 Held ','Antibald','Duellrune ']:[];
          await geometry('Ortsduell '+site+' '+kind,exclude);await snap('O'+site+'-start');
          const startTime=Date.now();
          if(kind==='DuellPlan'){
            await target('Duell Richtung 5');await target('Duell planen');
            await until(v=>v.Phase==='DuellUebergabe');await target('Duell Übergabe');
            await until(v=>v.Phase==='DuellPlan');await target('Duell Richtung 5');await target('Duell planen');
            await until(v=>v.Phase==='DuellErgebnis');
            assert.equal(Number((await state()).DuellSieger),2);
          }else if(kind==='MuffinDuell'){
            let v=await state(),bad=0;const theme=Number(v.MengenBild);
            assert(theme>1);
            await target('Mengen Behälter 1');await until(v=>v.MuffinDuellMeldung==='Wähle zuerst eine Portion.');
            while(Number((v=await state()).MuffinDuellEnde)===0){
              const rest=v.MuffinDuellRest.map(Number),slots=v.MuffinDuellPortionen.map(Number);
              const legal=[];for(let i=0;i<3;i++)for(let j=0;j<6;j++)if(slots[j]>0&&slots[j]<=rest[i])legal.push([i,j]);
              assert(legal.length);
              const [i,j]=legal.find(([i,j])=>rest[i]===slots[j])||legal[0];
              await target('Muffinportion '+(j+1));await until(v=>Number(v.MuffinDuellWahl)===j+1);
              await target('Mengen Behälter '+(i+1));
              const q=await until(q=>Number(q.MuffinDuellZuege)===Number(v.MuffinDuellZuege)+1);
              assert.equal(Number(q.MuffinDuellRest[i]),rest[i]-slots[j]);assert.equal(Number(q.MuffinDuellPortionen[j]),0);
              assert.equal(Number(q.MuffinDuellAmZug),3-Number(v.MuffinDuellAmZug));
              await geometry('Mengen Zug '+q.MuffinDuellZuege);
            }
          }else if(kind==='GansenDuell'){
            const coords=await page.evaluate(()=>{
              return window.__geistreicheVM.runtime.targets.filter(t=>t.visible&&t.getName()==='Gansenduell Felder').map(t=>[Number(Object.values(t.variables).find(v=>v.name==='Feldnr').value),t.x,t.y]);
            });
            assert.equal(coords.length,15);
            assert.equal(new Set(coords.map(x=>x.slice(1).join(','))).size,15);
            assert.equal(Number((await state()).GansSpiegel),1);
            assert(coords.find(x=>x[0]===1)[2]<coords.find(x=>x[0]===11)[2]);
            // Same genuine transport route as the previously tested board,
            // but now mapped through the mirrored native cell clones.
            const rock=[[0,0],[4,2]],letters=[[1,0],[3,2],[2,1]],home=[[0,1],[4,1]];
            const eq=(a,b)=>a[0]===b[0]&&a[1]===b[1],field=([x,y])=>1+x+5*y,coord=n=>[(n-1)%5,Math.floor((n-1)/5)];
            const pos=v=>[v.GansDuellPos.slice(0,2).map(Number),v.GansDuellPos.slice(2,4).map(Number)];
            const apply=(v,n)=>{
              const p=pos(v),l=v.GansDuellBriefe.map(Number),side=Number(v.GansDuellAmZug),q=coord(n),start=p[side-1];
              const dx=q[0]-start[0],dy=q[1]-start[1],distance=Math.abs(dx)+Math.abs(dy);
              if((dx&&dy)||distance>Number(v.GansDuellWind))return null;
              for(let i=0;i<distance;i++){
                const t=[p[side-1][0]+Math.sign(dx),p[side-1][1]+Math.sign(dy)];
                if(rock.some(r=>eq(r,t))||eq(t,p[2-side])||eq(t,home[2-side]))return null;
                p[side-1]=t;
                if(!l.includes(side)){const j=letters.findIndex((a,k)=>l[k]===0&&eq(a,t));if(j>=0)l[j]=side}
                if(eq(t,home[side-1])&&l.includes(side))l[l.indexOf(side)]=side+2;
              }
              return {p,l};
            };
            const v0=await state();await target('Gansenduell Feld 1');await until(v=>v.GansDuellMeldung==='Dort kann die Gans nicht hin.');
            unchanged(v0,await state(),['GansDuellPos','GansDuellBriefe','GansDuellRest','GansDuellAmZug','GansDuellWind']);
            let v;
            while(Number((v=await state()).GansDuellEnde)===0){
              const p=pos(v),l=v.GansDuellBriefe.map(Number),wind=Number(v.GansDuellWind),side=Number(v.GansDuellAmZug);
              let n=side===2?field(p[1]):l.includes(1)?(p[0][1]===0?field([p[0][0],1]):field([Math.max(0,p[0][0]-wind),1])):l[2]===0?field([wind,1]):p[0][0]===0?7:2;
              const exp=apply(v,n);assert(exp);
              await target(n===field(p[side-1])?'Gansenduell warten':'Gansenduell Feld '+n);
              const q=await until(q=>Number(q.GansDuellRest)===Number(v.GansDuellRest)-1);
              assert.deepEqual(pos(q),exp.p);assert.deepEqual(q.GansDuellBriefe.map(Number),exp.l);
              if(side===1||Number(q.GansDuellEnde))assert.equal(Number(q.GansDuellWind),wind);
            }
            assert.equal(Number((await state()).DuellBlauPunkte),2);
          }else{
            let v=await state();
            if(kind==='WortDuell'){
              await target('Wortduell Teil 1');await until(v=>Number(v.WortWahl)===1);
              await target('Wortduell Teil 15');await until(v=>Number(v.MiniMeldung)===3);
              unchanged(v,await state(),['MiniAmZug','MiniZuege','WortAngriff','WortAbwehr','MiniRunde']);
              await target('Wortduell Teil 1');await until(v=>Number(v.WortWahl)===0);
            }
            if(kind==='NaturDuell'){
              const bad=Array.from({length:9},(_,i)=>i+1).find(i=>!nature(v).includes(i));assert(bad);
              await target('Naturduell Feld '+bad);await until(v=>Number(v.MiniMeldung)===5);
              unchanged(v,await state(),['MiniAmZug','MiniZuege','NaturBlau','NaturRot','MiniRunde','NaturSaat']);
            }
            let checkedBad=false;
            while(!Number((v=await state()).MiniEnde)){
              const side=Number(v.MiniAmZug),a=Number(v.DuellAngreifer),n=Number(v.MiniZuege),r=Number(v.MiniRunde);
              const p=[Number(v.DuellBlauPunkte),Number(v.DuellRotPunkte)];
              let winner=0,x,t,l,q,masks,seed,ended=false,reset=false,move,wordResult;
              if(kind==='ZahlenDuell'){
                x=Number(v.ZahlWert);const goals=[Number(v.ZahlZielBlau),Number(v.ZahlZielRot)];
                const all=[1,2,3,4,5],legal=all.filter(i=>legalNumber(x,i)),bad=all.find(i=>!legal.includes(i));assert(legal.length);
                if(bad&&!checkedBad){
                  await target('Zahlenzug '+bad);await until(v=>Number(v.MiniMeldung)===1);
                  unchanged(v,await state(),['ZahlWert','ZahlRest','MiniAmZug','MiniZuege','MiniRunde']);
                  checkedBad=true;
                }
                move=legal.find(i=>number(x,i)===goals[side-1])||legal[0];
                x=number(x,move);t=Number(v.ZahlRest)-1;
                if(x===goals[side-1])winner=side;
                else if(!t){const d=goals.map(y=>Math.abs(x-y));winner=d[0]===d[1]?3-a:d[0]<d[1]?1:2}
                await target('Zahlenzug '+move);
              }else if(kind==='WortDuell'){
                const z=wordState(v);move=wordBridge.legal(z)[0];assert(move);
                const [i,j]=wordBridge.edges[move-1];wordResult=wordBridge.transition(z,move);
                l=wordResult.wa;q=wordResult.wd;p.splice(0,2,...wordResult.points);
                await target('Wortduell Teil '+i);await until(v=>Number(v.WortWahl)===i);
                await geometry('Wortwahl',[]);
                await target('Wortduell Teil '+j);
              }else{
                move=nature(v)[0]||10;masks=[Number(v.NaturBlau),Number(v.NaturRot)];seed=Number(v.NaturSaat);
                if(move<10)masks[side-1]|=1<<(move-1);
                p[side-1]=score(masks[side-1]);
                await target(move===10?'Natur passen':'Naturduell Feld '+move);
              }
              let er=r,next=3-side;
              if(wordResult){ended=wordResult.ended;next=wordResult.next}
              else if(winner){p[winner-1]++;er--;ended=!er||p.some(x=>x>=2);reset=!ended;next=ended?side:a}
              else if(kind==='NaturDuell'&&next===a){er--;ended=!er}
              const after=await until(q=>Number(q.MiniZuege)===n+1);
              assert.deepEqual([Number(after.DuellBlauPunkte),Number(after.DuellRotPunkte)],p);
              assert.equal(Number(after.MiniRunde),er);assert.equal(Number(after.MiniEnde),Number(ended));
              if(!ended)assert.equal(Number(after.MiniAmZug),next);
              if(kind==='ZahlenDuell'&&!reset)assert.deepEqual([Number(after.ZahlWert),Number(after.ZahlRest)],[x,t]);
              if(kind==='WortDuell'&&!reset)assert.deepEqual([Number(after.WortAngriff),Number(after.WortAbwehr)],[l,q]);
              if(kind==='NaturDuell'){assert.deepEqual([Number(after.NaturBlau),Number(after.NaturRot)],masks);if(side===a||ended)assert.equal(Number(after.NaturSaat),seed)}
              await geometry(kind+' Zug '+after.MiniZuege,exclude);
              assert(Number(after.MiniZuege)<=12);
            }
          }
          const end=await state();
          assert.deepEqual(end.Besitz,owners,'Duels do not capture sites');
          assert.equal(Number(end.DuellSieger),Number(end.DuellBlauPunkte)>Number(end.DuellRotPunkte)?1:2);
          await snap('O'+site+'-ende');
          await target(kind==='DuellPlan'?'Duell weiter':kind==='MuffinDuell'?'Muffinduell weiter':kind==='GansenDuell'?'Gansenduell weiter':'Ortskampf weiter');
          const continued=await until(v=>!['DuellErgebnis','DuellPlan','MuffinDuell','GansenDuell','ZahlenDuell','WortDuell','NaturDuell'].includes(v.Phase));
          assert.deepEqual(continued.Besitz,owners);
          console.log('PASS actual touch world',site,kind,'elapsedMs',Date.now()-startTime);
          await restart();
        }
        assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));
        console.log('PASS actual world touch: public legend and seven boards, all six combat principles; ore, water, mirrored transport, legal and invalid actions, points and continuation');return;
      }

      if(process.argv.includes('--schmiede')){
        await target('Zwei Spieler');await until(v=>v.Phase==='Karte');
        const base=await state();
        const unchanged=v=>assert.deepEqual([v.Ort,v.Besitz,v.Zug,v.Runde,v.Spieler,v.Funde1,v.Funde2],[base.Ort,base.Besitz,base.Zug,base.Runde,base.Spieler,base.Funde1,base.Funde2]);
        await target('Geistschmiede');await until(v=>v.Phase==='Schmiede');
        await geometry('Neue Schmiede');await snap('W01-drei-werke');
        for(const [button,phase,kind,error] of [['Werk Geist','WerkGeist',1,2],['Werk Gegenstand','WerkSchild',2,5],['Werk Stab','WerkStab',4,15],['Werk Frei','WerkFrei',3,0]]){
          await target(button);await until(v=>v.Phase===phase&&Number(v.WerkArt)===kind);
          // The blank artwork is deliberately invisible. The actual controls,
          // hint card and feedback are all visible and geometrically audited.
          const exclude=['Mein Geist ','Mein Schild ','Mein Stab ','Mein Werk '];
          await geometry(phase,exclude);await snap('W0'+(kind+1)+'-'+phase);
          for(let i=1;i<=4;i++){
            await target('Werk Hilfe');await until(v=>Number(v.WerkHilfe)===i%4);
            await geometry(phase+' Hilfe '+(i%4),exclude);
          }
          if(kind===1){
            for(const idea of [4,8,12,0]){
              await target('Geist Ideen');await until(v=>Number(v.WerkHilfe)===idea);
              await geometry(phase+' Idee '+idea,exclude);
              for(let i=1;i<=4;i++){await target('Werk Hilfe');await until(v=>Number(v.WerkHilfe)===idea+i%4);await geometry(phase+' Hilfe '+(idea+i%4),exclude)}
            }
          }
          await target('Werk testen');await until(v=>Number(v.WerkMeldung)>0);await geometry(phase+' Test',exclude);
          if(error){await target('Werk einsetzen');const rejected=await until(v=>Number(v.WerkMeldung)===error);unchanged(rejected);assert.equal(rejected.Phase,phase);}
          await target('Werk zurück');await until(v=>v.Phase==='Schmiede');
        }
        await target('Schmiede Beispiele');await until(v=>v.Phase==='SchmiedeBeispiele');
        await geometry('Freiwillige Beispiele',['01 Hallo ']);await target('Beispiele zurück');await until(v=>v.Phase==='Schmiede');
        await target('Schmiede zurück');const end=await until(v=>v.Phase==='Karte');unchanged(end);
        assert.equal(errors.length,0);
        console.log('PASS real touch: four direct work entries, four ghost recipes with four help levels each, tests, invalid guard/shield/staff rejection, optional examples and free return to map');return;
      }

      if(process.argv.includes('--gansenduell')){
        await target('Zwei Spieler');await until(v=>v.Phase==='Karte');
        // Fixture establishes only the adjacent heroes. Every flight is an
        // actual touchscreen tap on a native clone, including invalid paths.
        await page.evaluate(()=>{
          const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
          v.Ort.value=[10,8];v.Besitz.value=[1,2,...Array(28).fill(0)];
        });
        await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
        await tapSite(8);await until(v=>v.Phase==='GansenDuell');
        const started=Date.now(),rock=[[0,0],[4,2]],letters=[[1,0],[3,2],[2,1]],home=[[0,1],[4,1]];
        const eq=(a,b)=>a[0]===b[0]&&a[1]===b[1],field=([x,y])=>1+x+5*y,coord=n=>[(n-1)%5,Math.floor((n-1)/5)];
        const pos=v=>[v.GansDuellPos.slice(0,2).map(Number),v.GansDuellPos.slice(2,4).map(Number)];
        const cell=async n=>{
          for(let i=0;i<100;i++){
            const t=await page.evaluate(n=>{
              const t=window.__geistreicheVM.runtime.targets.find(t=>t.getName()==='Gansenduell Felder'&&Number(Object.values(t.variables).find(v=>v.name==='Feldnr')?.value)===n);
              return t?.visible?[240+t.x,180-t.y]:null;
            },n);
            if(t){await tap(...t,350);return}
            await sleep(100);
          }
          throw Error('Missing visible flight target '+n);
        };
        const apply=(v,n)=>{
          const p=pos(v),l=v.GansDuellBriefe.map(Number),side=Number(v.GansDuellAmZug),q=coord(n),start=p[side-1];
          const dx=q[0]-start[0],dy=q[1]-start[1],distance=Math.abs(dx)+Math.abs(dy);
          if((dx&&dy)||distance>Number(v.GansDuellWind))return null;
          for(let i=0;i<distance;i++){
            const t=[p[side-1][0]+Math.sign(dx),p[side-1][1]+Math.sign(dy)];
            if(rock.some(r=>eq(r,t))||eq(t,p[2-side])||eq(t,home[2-side]))return null;
            p[side-1]=t;
            if(!l.includes(side)){const j=letters.findIndex((a,k)=>l[k]===0&&eq(a,t));if(j>=0)l[j]=side}
            if(eq(t,home[side-1])&&l.includes(side))l[l.indexOf(side)]=side+2;
          }
          return {p,l,distance};
        };
        const boardGeometry=async()=>{
          await geometry('Wind-Duell controls',['Gansenduell Gänse','Gansenduell Briefe','Gansenduell Felder']);
          const pieces=await page.evaluate(()=>{
            return window.__geistreicheVM.runtime.targets.filter(t=>t.visible&&['Gansenduell Gänse','Gansenduell Briefe','Gansenduell Felder'].includes(t.getName())).map(t=>{
              const b=window.__geistreicheVM.runtime.renderer.getBounds(t.drawableID);
              return {name:t.getName(),left:b.left,right:b.right,top:b.top,bottom:b.bottom}
            })
          });
          const ended=Number((await state()).GansDuellEnde)===1;
          const cells=pieces.filter(t=>t.name==='Gansenduell Felder');
          assert.equal(cells.length,ended?0:15);
          assert.equal(pieces.length-cells.length,5,'2 geese and 3 letters remain visible');
          assert(pieces.every(b=>b.left>=-160&&b.right<=160&&b.top<=60&&b.bottom>=-85),'Pieces stay inside board');
          for(let i=0;i<cells.length;i++)for(let j=i+1;j<cells.length;j++){
            const a=cells[i],b=cells[j];
            assert(Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.top,b.top)-Math.max(a.bottom,b.bottom)<=1,'Cell tap areas overlap');
          }
        };
        const snapshot=v=>JSON.stringify([v.GansDuellPos,v.GansDuellBriefe,v.GansDuellWind,v.GansDuellRest,v.GansDuellAmZug,v.DuellBlauPunkte,v.DuellRotPunkte]);
        const reject=async n=>{
          const before=await state();assert.equal(apply(before,n),null,'fixture illegal');
          await cell(n);const after=await until(v=>v.GansDuellMeldung==='Dort kann die Gans nicht hin.');
          assert.equal(snapshot(after),snapshot(before),'Illegal flight changes no public state');
        };
        let moves=0;
        const fly=async(n,waitButton=false)=>{
          const before=await state(),exp=apply(before,n),side=Number(before.GansDuellAmZug);
          assert(exp,'expected legal flight '+n);
          if(waitButton){assert.equal(exp.distance,0);await target('Gansenduell warten')}else await cell(n);
          const after=await until(v=>Number(v.GansDuellRest)===Number(before.GansDuellRest)-1);
          assert.deepEqual(pos(after),exp.p);assert.deepEqual(after.GansDuellBriefe.map(Number),exp.l);
          assert.equal(Number(after.GansDuellAmZug),3-side);assert.equal(Number(after.GansDuellLetzter),side*10+exp.distance);
          if(side===1||Number(after.GansDuellEnde)===1)assert.equal(Number(after.GansDuellWind),Number(before.GansDuellWind));
          else assert([2,3].includes(Number(after.GansDuellWind)));
          moves++;assert(moves<=14);
          return after;
        };
        await boardGeometry();await snap('GW01-wind');
        await reject(1);await reject(2);await reject(10);
        let v=await state();const initial=Number(v.GansDuellWind);
        v=await fly(initial===3?9:8);assert.equal(Number(v.GansDuellBriefe[2]),1);
        await reject(field(pos(v)[0])); // red cannot land on or cross the other goose
        await boardGeometry();await snap('GW02-brief-unterwegs');
        await fly(10,true);
        // Blue delivers the middle letter and the left letter; red deliberately
        // waits in this acceptance fixture. Every movement is through GUI.
        while(Number((v=await state()).GansDuellEnde)===0){
          const side=Number(v.GansDuellAmZug),p=pos(v),l=v.GansDuellBriefe.map(Number),wind=Number(v.GansDuellWind);
          if(side===2){await fly(field(p[1]),true);continue}
          let n;
          if(l.includes(1)){
            // Both letters return via row 1 and then the left station.
            n=p[0][1]===0?field([p[0][0],1]):field([Math.max(0,p[0][0]-wind),1]);
          }else{
            n=p[0][0]===0?7:2;
          }
          await fly(n);
        }
        await boardGeometry();await snap('GW03-ergebnis');v=await state();
        assert.equal(Number(v.DuellBlauPunkte),2);assert.equal(Number(v.DuellSieger),1);
        await target('Gansenduell weiter');await until(v=>v.Phase==='Gans');assert.equal(Number((await state()).Besitz[7]),0);
        assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));
        console.log('PASS actual touch: Wind-Duell',JSON.stringify({initial,moves,elapsedMs:Date.now()-started}));
        return;
      }

      if(process.argv.includes('--muffinduell')){
        await target('Zwei Spieler');await until(v=>v.Phase==='Karte');
        // Map fixture only. All duel choices are real stage touchscreen taps.
        await page.evaluate(()=>{
          const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
          v.Ort.value=[1,3];v.Besitz.value=[1,2,...Array(28).fill(0)];
        });
        await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
        await tapSite(3);await until(v=>v.Phase==='MuffinDuell'&&Number(v.MuffinDuellAngebot)===2);
        const portion=async slot=>{
          for(let i=0;i<100;i++){
            const pos=await page.evaluate(slot=>{
              const t=window.__geistreicheVM.runtime.targets.find(t=>t.getName()==='Muffinportionen'&&Number(Object.values(t.variables).find(v=>v.name==='Portionsnr')?.value)===slot);
              return t?.visible?[240+t.x,180-t.y]:null;
            },slot);
            if(pos){await tap(...pos);return}
            await sleep(100);
          }
          throw Error('Missing visible portion '+slot);
        };
        const before=await state();
        assert.equal(before.MuffinDuellPortionen.filter(x=>Number(x)>0).length,2);
        await geometry('Muffinduell Angebot');await snap('M01-angebot');
        await target('Korb 1');await until(v=>v.MuffinDuellMeldung==='Wähle zuerst eine Portion.');
        const reserve=before.MuffinDuellPortionen.findIndex(x=>Number(x)<0);
        if(reserve>=0){await portion(reserve+1);assert.equal(Number((await state()).MuffinDuellWahl),0)}
        assert.deepEqual((await state()).MuffinDuellRest,before.MuffinDuellRest);
        while(true){
          const v=await state();if(Number(v.MuffinDuellEnde)===1)break;
          const rest=v.MuffinDuellRest.map(Number),slots=v.MuffinDuellPortionen.map(Number);
          const legal=[];for(let i=0;i<3;i++)for(let j=0;j<6;j++)if(slots[j]>0&&slots[j]<=rest[i])legal.push([i,j]);
          assert(legal.length);
          const [i,j]=legal.find(([i,j])=>rest[i]===slots[j])||legal[0];
          const n=Number(v.MuffinDuellZuege),side=Number(v.MuffinDuellAmZug);
          await portion(j+1);await until(v=>Number(v.MuffinDuellWahl)===j+1);
          await target('Korb '+(i+1));const after=await until(v=>Number(v.MuffinDuellZuege)===n+1);
          assert.equal(Number(after.MuffinDuellRest[i]),rest[i]-slots[j]);
          assert.equal(Number(after.MuffinDuellAmZug),3-side);
          assert.equal(Number(after.MuffinDuellPortionen[j]),0);
          const a=after.MuffinDuellPortionen.map(Number);
          assert(a.filter(x=>x>0).length<=2&&a.every(x=>Math.abs(x)<=Math.max(...after.MuffinDuellRest.map(Number))));
          assert(n<6);
          await geometry('Muffinduell Zug '+(n+1));
          if(n===0)await snap('M02-nachschub');
        }
        await snap('M03-ergebnis');const result=await state();
        assert.equal(Number(result.DuellSieger),Number(result.DuellBlauPunkte)>Number(result.DuellRotPunkte)?1:2);
        await target('Muffinduell weiter');await until(v=>v.Phase!=='MuffinDuell');
        assert.equal(Number((await state()).Besitz[2]),0);
        assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));
        console.log('PASS actual touch: public offer, nonclickable reserve, native refill, bounded turns, end and continuation');return;
      }
      if(process.argv.includes('--goose-repair')){
        await target('Einzelspieler');await until(v=>v.Phase==='Gegnerwahl');await target('Gegner leicht');await until(v=>v.Phase==='Karte');
        // Fixture establishes only the already-entgeisterte map position.
        await page.evaluate(()=>{
          const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
          v.Ort.value[0]=10;v.Besitz.value[9]=1;v.Besitz.value[7]=2;
        });
        await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
        await tapSite(8);await until(v=>v.Phase==='Gans');
        const scene=()=>page.evaluate(()=>{
          const t=window.__geistreicheVM.runtime.getTargetForStage();
          return t.getCostumes()[t.currentCostume].name;
        });
        assert.equal(await scene(),'Gans Reparatur Blau');
        await snap('gans-reparatur');await geometry('Gans Reparatur');
        await target('Gans Blume');await until(v=>v.Phase==='Blume');await target('Zurück');await until(v=>v.Phase==='Gans');
        assert.equal(await scene(),'Gans Reparatur Blau','correct altered board restored after flower');
        await target('Gans Programm');await until(v=>Number(v.GansFehler)===1&&Number(v.LernCodeFertig)===1);
        assert.equal(Number((await state()).GansX),1);assert.equal(Number((await state()).GansY),1);
        await snap('gans-eigener-weg-blockiert');await geometry('Gans eigener Weg blockiert');
        const blocked=await state();
        await target('Gans Tipp');await until(v=>v.GansMeldung===''&&v.Hinweis==='Oben ist gesperrt. Plane um den neuen Felsen.');
        assert.equal(Number((await state()).GansFehler),1);assert.deepEqual((await state()).Funde1,blocked.Funde1);assert.deepEqual((await state()).Funde2,blocked.Funde2);
        await geometry('Gans kostenlose Hilfe');await snap('gans-kostenlose-hilfe');
        await target('Gans prüfen');await until(v=>String(v.GansMeldung).includes('noch nicht'));assert.equal(Number((await state()).Besitz[7]),2);
        await target('Gans Neustart');await until(v=>Number(v.GansX)===0&&Number(v.GansY)===1);
        await target('Gans Süden');for(let i=0;i<4;i++)await target('Gans Osten');await target('Gans Norden');
        await until(v=>Number(v.GansX)===4&&Number(v.GansY)===1&&Number(v.GansFehler)===0);
        await snap('gans-suedweg');await geometry('Gans Ziel');
        await target('Gans prüfen');await until(v=>v.Phase==='Feedback');
        assert.equal(Number((await state()).Besitz[7]),1);
        assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));
        console.log('PASS actual touch: changed visible obstacle board, preserved after flower, personal default route fails, manual south restores Gansenpost');return;
      }
      if(process.argv.includes('--transport')){
        await target('Zwei Spieler');await until(v=>v.Phase==='Karte');
        await page.evaluate(()=>{
          const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
          v.Ort.value=[5,8];v.Besitz.value=[1,2,...Array(28).fill(0)];
          for(const i of [3,5,19])v.Besitz.value[i-1]=1;
          for(const i of [8,10,22])v.Besitz.value[i-1]=2;
          v.Ausgeruestet.value=[3,0];v.Runenmagie.value=[1,0];
        });
        await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte'&&Number(v.Eltern[0])===3);
        await geometry('Reisestation',["Ort ","08 Held ","Antibald","Heldenzeichen ","Zentrale ","Blüten","Schutzgeist ","Geistmarker ","Wortzeichen"]);await snap('T01-reisestation');
        await target('08 Held Blau');await until(v=>v.Phase==='Heldenwerkstatt');
        await target('Heldenwerkstatt Ausrüstung');await until(v=>v.Phase==='Schmiede');await geometry('Ausrüstung');await snap('T02-ausruestung');
        await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
        const before=await state();await tapSite(1);const after=await until(v=>v.Phase==='Uebergabe');
        assert.equal(Number(after.Ort[0]),1);assert.equal(Number(after.Zug),Number(before.Zug)+1);assert.equal(Number(after.Ausgeruestet[0]),3);
        await target('Übergabe');await until(v=>v.Phase==='Karte');await snap('T03-ankunft');
        assert.equal(errors.length,0);console.log('PASS actual touch: territorial travel with magic equipped');return;
      }
      if(process.argv.includes('--duellcode')){
        await target('Zwei Spieler');await until(v=>v.Phase==='Karte');
        await page.evaluate(()=>{
          const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
          v.Ort.value=[3,5];v.Besitz.value=[1,2,...Array(28).fill(0)];v.Besitz.value[2]=1;v.Besitz.value[4]=2;
          // Isolate the historical Bann/magic scenario; production world routes are checked separately.
          v.DuellOrtArt.value[4]=1;
        });
        await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
        await tapSite(5);await until(v=>v.Phase==='DuellPlan');
        await geometry('Duell mit Codeoption',["08 Held ","Antibald","Duellrune "]);await snap('D01-codeoption');
        await target('Duell Richtung 2');await until(v=>v.DuellPlanBlau.length===1);
        await target('Duell Code');await until(v=>v.Phase==='DuellCode');await geometry('Duell Code');await snap('D02-code');
        await target('Duell Code übernehmen');await until(v=>v.Phase==='DuellPlan');
        assert.deepEqual((await state()).DuellPlanBlau.map(Number),[5,5]);
        await target('Duell planen');await until(v=>v.Phase==='DuellUebergabe');await target('Duell Übergabe');await until(v=>v.Phase==='DuellPlan');
        await target('Duell Code');await until(v=>v.Phase==='DuellCode');await snap('D03-code-rot');
        await target('Duell Code übernehmen');await until(v=>v.Phase==='DuellPlan');
        const s=await state();assert.deepEqual(s.DuellPlanBlau.map(Number),[5,5]);assert.deepEqual(s.DuellPlanRot.map(Number),[5,5]);assert.equal(s.DuellEntwurf.length,0);
        assert.equal(errors.length,0);console.log('PASS actual touch: optional native code plan and private hotseat');return;
      }
      if(process.argv.includes('--gegnerausruestung')){
        await target('Einzelspieler');await until(v=>v.Phase==='Gegnerwahl');await target('Gegner schwer');await until(v=>v.Phase==='Karte');
        await page.evaluate(()=>{
          const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
          v.Ort.value=[3,5];v.Besitz.value=[1,2,...Array(28).fill(0)];v.Besitz.value[2]=1;v.Besitz.value[4]=2;
          // Isolate the historical Bann/magic scenario; production world routes are checked separately.
          v.DuellOrtArt.value[4]=1;
          v.Ausgeruestet.value[1]=2;v.Schutzmagie.value[1]=1;
        });
        await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
        await geometry('Öffentliche Ausrüstung auf Karte',["Ort ","08 Held ","Antibald","Heldenzeichen ","Zentrale ","Blüten","Schutzgeist ","Geistmarker ","Wortzeichen"]);
        const ready=async name=>page.evaluate(name=>{const t=window.__geistreicheVM.runtime.targets.find(t=>t.getName()===name);return t.visible&&t.getCostumes()[t.currentCostume].name},name);
        assert.equal(await ready('Gegner Ausrüstung Karte'),'Schild bereit');await snap('G01-karte');
        const before=await state();
        await target('Gegner Ausrüstung Karte');const after=await state();
        assert.equal(after.Phase,'Karte');
        for(const k of ['Ort','Besitz','Zug','Runde'])assert.deepEqual(after[k],before[k]);
        await tapSite(5);await until(v=>v.Phase==='DuellPlan');await geometry('Gegnerische Ausrüstung im Duell',["08 Held ","Antibald","Duellrune "]);await snap('G02-duell');
        assert.equal(await ready('Gegner Ausrüstung Duell'),'Schild bereit');assert.equal(errors.length,0);
        const facts=await state();assert.equal(facts.DuellPlanBlau.length,0);assert.equal(facts.DuellPlanRot.length,5);
        assert(!Object.hasOwn(facts,'Burgwarnung'));
        console.log('PASS actual touch: public equipment only, no strategic evaluation, private plan');return;
      }
      await target('Zwei Spieler');await until(v=>v.Phase==='Karte');
      await geometry('Strategiekarte',["Ort ","08 Held ","Antibald","Heldenzeichen ","Zentrale ","Blüten","Schutzgeist ","Geistmarker ","Wortzeichen"]);
      await target('08 Held Blau');await until(v=>v.Phase==='Heldenwerkstatt');
      await target('Heldenwerkstatt Ausrüstung');await until(v=>v.Phase==='Schmiede');await snap('S01-ausruestung');await geometry('Ausrüstung');

      await target('Schmiede Beispiele');await until(v=>v.Phase==='SchmiedeBeispiele');await target('Schild lernen');await until(v=>v.Phase==='ZauberBeispiel');await target('Zauber prüfen');await until(v=>Number(v.WerkMeldung)===5&&Number(v.ZauberFehler)===3);await geometry('Schutzregel');await snap('S00-schutzregel');
      await target('Zauber zurück');await until(v=>v.Phase==='SchmiedeBeispiele');
      await target('Stab lernen');await until(v=>v.Phase==='ZauberBeispiel');await target('Zauber prüfen');await until(v=>Number(v.WerkMeldung)===15&&Number(v.ZauberFehler)===2);await geometry('Runenfolge');
      await target('Zauber zurück');await until(v=>v.Phase==='SchmiedeBeispiele');

      await target('Wegekunde üben');await until(v=>v.Phase==='Gans');await snap('S02-wegekunde');await geometry('Wegkunde');
      await target('Gans Norden');for(let i=0;i<4;i++)await target('Gans Osten');await target('Gans Süden');
      await target('Gans prüfen');await until(v=>v.Phase==='SchmiedeBeispiele'&&v.WerkstattMeldung==='Gans am Ziel!'&&Number(v.WegeTraining)===0);
      await target('Beispiele zurück');await until(v=>v.Phase==='Schmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
      assert(!Object.hasOwn(await state(),'Funken'));
      // Scenario fixture: two neighbouring heroes, an owned route.
      await page.evaluate(()=>{
        const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
        v.Ort.value=[3,5];v.Besitz.value=[1,2,...Array(28).fill(0)];v.Besitz.value[2]=1;v.Besitz.value[4]=2;
          // Isolate the historical Bann/magic scenario; production world routes are checked separately.
          v.DuellOrtArt.value[4]=1;
      });
      await target('Geistschmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
      await target('08 Held Blau');await target('Heldenwerkstatt Ausrüstung');await until(v=>v.Phase==='Schmiede');
      if(process.argv.includes('--magie')){
        // Only the already separately editor-tested learned skill
        // are fixtures; actual equipment selection and duel are touch interactions.
        await page.evaluate(()=>{const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));v.Schutzmagie.value[0]=1});
        await page.evaluate(()=>{const v=Object.fromEntries(Object.values(window.__geistreicheVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));v.Ausgeruestet.value[0]=2});await geometry('Ausrüstungs- und Duellfixture');

      }
      await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
      await tapSite(5);await until(v=>v.Phase==='DuellPlan');await snap('S03-duell');await geometry('Duellplan',["08 Held ","Antibald","Duell Rune "]);
      if(process.argv.includes('--magie')){
        await target('Duell Richtung 1');await target('Duell Schild');await until(v=>Number(v.DuellZauberWahl)===2);await geometry('Schild planen',["08 Held ","Antibald","Duellrune "]);
        await target('Duell Richtung 2');await until(v=>Number(v.DuellPlanBlau[1])===7);for(const i of [2,3,3])await target('Duell Richtung '+i);
      }else for(const i of [2,2,3,1,1])await target('Duell Richtung '+i);
      await target('Duell planen');await until(v=>v.Phase==='DuellUebergabe');await geometry('Duellübergabe');await snap('S04-verdeckt');
      await target('Duell Übergabe');await until(v=>v.Phase==='DuellPlan'&&Number(v.DuellPlaner)===2);
      for(const i of [5,5,5,5,5])await target('Duell Richtung '+i);
      await target('Duell planen');await until(v=>v.Phase==='DuellErgebnis');await snap('S05-duellergebnis');
      assert.equal(Number((await state()).DuellSieger),1);
      if(process.argv.includes('--magie')){assert.deepEqual((await state()).DuellRunen.map(Number),[1,1,1]);assert.deepEqual((await state()).DuellMagieGenutzt.map(Number),[1,0])}
      await target('Duell weiter');await until(v=>['Aufgabe','Gans','Muffins','Logik','Reparatur'].includes(v.Phase));
      assert.equal(Number((await state()).Besitz[4]),2,'Duell darf Stätte nicht direkt erobern');
      assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));
      console.log('PASS actual touch: free learned equipment, route practice, private duel and capture separation');return;
    }
    await tap(158,205);await until(v=>v.Phase==='Gegnerwahl');await target('Gegner leicht');await until(v=>v.Phase==='Karte');
    // Set only the starting scenario; all subsequent interactions are actual touch.
    await page.evaluate(pattern=>{
      const stage=window.__geistreicheVM.runtime.getTargetForStage();
      const v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
      v.Besitz.value[2]=1;v.Besitz.value[6]=1;v.Besitz.value[21]=2;v.Ort.value[0]=7;
      v.GeistArtAmOrt.value[21]=pattern?5:4;v.GeistAAmOrt.value[21]=4;v.GeistBAmOrt.value[21]=2;
    },pattern);
    await target('Geistschmiede');await until(v=>v.Phase==='Schmiede');await target('Schmiede zurück');await until(v=>v.Phase==='Karte');
    await snap('E01-entgeisterte-karte');
    if(!repairEditor){
    await target('Geistschmiede');await until(v=>v.Phase==='Schmiede');
    await geometry('Schmiede',[]);await target('Schmiede Beispiele');await until(v=>v.Phase==='SchmiedeBeispiele');await target(pattern?'Geist Muster':'Geist Logik');await until(v=>v.Phase===(pattern?'SchmiedeMuster':'SchmiedeLogik'));await snap('E02-werkstatt');await geometry(pattern?'SchmiedeMuster':'SchmiedeLogik',[]);
    await target(pattern?'Geist Muster erzeugen':'Geist Logik erzeugen');const probe=await until(v=>v.Phase==='GeistProbe');
    const correct=Number(probe.GeistRichtig);
    await target('Geist Antwort '+(correct%3+1));await until(v=>Number(v.GeistTestFalsch)===1);
    await target('Geist Antwort '+correct);await until(v=>Number(v.GeistTestRichtig)===1);await snap('E03-logikgeist');await geometry('GeistProbe',[]);
    await target('Geist stationieren');await until(v=>v.Phase==='GeistPlatz');await tapSite(3);await until(v=>v.Phase==='Karte');
    }
    await tapSite(22);const task=await until(v=>v.Phase==='Aufgabe');await snap('E04-entgeisterte-staette');await target('Antwort '+Number(task.Loesung[Number(task.Aufgabe)-1]));
    await until(v=>v.Phase==='Ungeist'&&Number(v.UngeistIst)===(pattern?-2:3));await snap('E05-ungeist-fehler');await geometry('Ungeist fehlerhaft',[]);
    await target(pattern?'Ungeist Plus':'Ungeist UND');await until(v=>Number(v.UngeistIst)===(pattern?10:1)&&Number(v.UngeistOK)===1);await snap('E06-ungeist-reparatur');await geometry('Ungeist korrigiert',[]);
    await target('Ungeist prüfen');await until(v=>v.Phase==='Feedback'&&v.WeltWandel==='Begeistert');await snap('E07-begeistert');await geometry('Begeistert',[]);
    const final=await state();assert.equal(Number(final.Besitz[21]),1);assert.equal(Number(final.Ort[0]),22);assert.equal(Number(final.GeistArtAmOrt[21]),pattern?5:4);assert.equal(Number(final.GeistAAmOrt[21]),4);
    console.log('PASS actual '+(repairEditor?'official Scratch editor':'browser')+' touch: '+(pattern?'pattern':'logic')+' cursed site, native operator repair, restoration; map fixture only, final owner/position '+JSON.stringify([final.Besitz[21],final.Ort[0]]));
    assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));return;
  }

  await tap(322,205);await waitText('Runde');await snap('05-karte');await geometry("Karte",["Ort ", "08 Held ", "Antibald", "Heldenzeichen ", "Zentrale ", "Blüten", "Schutzgeist ", "Geistmarker ", "Wortzeichen"]);
  const beforeFlower=await state();
  await tap(240,153);await tap(263,167);assert.equal((await state()).Wort,'KA');
  await tap(flowerEditor?213:224,237);assert.equal((await state()).Wort,'K');
  await tap(flowerEditor?215:226,123);assert.equal((await state()).Wort,'');
  for(const [x,y] of [[240,153],[263,167],[263,193],[240,207],[240,180]])await tap(x,y,250);
  await waitText('KARTE');await snap('06-wort');
  await tap(flowerEditor?267:256,237);await waitText('Neues Wort');await snap('07-honig');
  await tap(flowerEditor?273:262,123);const afterFlower=await state();assert.equal(Number(afterFlower.BlumenNr),Number(beforeFlower.BlumenNr)%12+1);
  assert.equal(afterFlower.Phase,'Karte');assert.equal(afterFlower.Zug,beforeFlower.Zug);assert.deepEqual(afterFlower.Ort,beforeFlower.Ort);assert.deepEqual(afterFlower.Besitz,beforeFlower.Besitz);assert.equal(afterFlower.Funde1.length,1);await snap('07a-bluetenwechsel');
  if(flowerEditor){console.log('PASS official Scratch editor: all four compact flower touch targets, including their faint margins');assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));return;}
  await waitText('Runde');await tapSite(3);await snap('08-brief');
  await tap(164,255,1700);await waitText('MuffinVorrat');await snap('09-aufgabe');await geometry();
  await tap(79,326);assert.equal((await state()).Phase,'Blume');await snap('09a-buchstabenblume');await geometry('Blume',['Blüten','Wortzeichen']);await tap(414,330);await waitText('MuffinVorrat');
  await tap(400,325);await snap('10-tipp');
  for(let i=0;i<4;i++){for(const x of [104,240,376])await tap(x,193,250)}
  await tap(240,325);await snap('11-feedback');
  await tap(240,284);await snap('12-uebergabe');await geometry("Uebergabe",[]);await tap(240,265);await waitText('Runde');await snap('13-rot');
  // Player 2 can reach Gansenpost through Wasserwerk. Test blocked native
  // default route and manual valid path using actual touch input.
  await tapSite(10);await tap(164,255,1700);await tap(240,194);await tap(240,284);await tap(240,265);await waitText('Runde');
  await tap(425,344);await tap(240,265);await waitText('Runde');
  await tapSite(8);await tap(164,255,1700);await snap('14-gans');await geometry("Gans",[]);
  await tap(402,163,1600);await waitText('Weg gesperrt!');await snap('15-programm-blockiert');await geometry("Gans mit Hinweis",[]);
  await tap(402,125);
  await tap(82,315);for(let i=0;i<4;i++)await tap(140,315);await tap(198,315);await snap('16-route');
  await tap(402,201);await snap('17-gans-erfolg');
  await tap(240,284);await tap(240,265);await waitText('Runde');
  // New game: actual distribution and correction at the muffinbank.
  await flag.click();await sleep(1800);await tap(322,205);await waitText('Runde');
  await tapSite(3);await tap(164,255,1700);await waitText('MuffinVorrat');await snap('18-muffinbank');await geometry();
  await tap(104,193);await snap('18a-muffin-teilweise');await tap(240,325);await waitText('Noch nicht gleichmäßig verteilt.');await snap('18b-muffin-hinweis');await geometry();await tap(74,239);
  for(let i=0;i<4;i++){for(const x of [104,240,376])await tap(x,193,250)}
  assert((await state()).Hinweis!=='Noch nicht gleichmäßig verteilt.','stale correction');await snap('19-muffins-verteilt');await geometry();await tap(240,325);await snap('20-muffin-erfolg');
  await tap(240,284);await tap(240,265);await waitText('Runde');
  await tap(425,344);await tap(240,265);await waitText('Runde');
  await tap(50,344);await snap('21-geistschmiede');await tap(402,330);assert.equal((await state()).Phase,'SchmiedeBeispiele');
  await tap(240,190,1300);await tap(239,330);await snap('21a-erster-code');await geometry("SchmiedeHallo",[]);await tap(102,192);await tap(78,330);await tap(390,330);await waitText('GeistFrage');await snap('22-einfaches-geisterraetsel');
  await waitText('Jetzt finde die richtige Zahl.');await snap('23-geistprobe');
  for(const x of [104,240,376])await tap(x,194);
  await waitText('Geschafft! Setze deinen Geist ein.');await snap('24-geist-getestet');await geometry("GeistProbe",[]);
  await tap(78,330);await tap(78,330);await tap(78,330);await waitText('Runde');
  await tap(50,344);await tap(402,330);assert.equal((await state()).Phase,'SchmiedeBeispiele');await tap(240,190,1300);await snap('24a-geistwahl');await geometry("Schmiede",[]);
  await tap(240,292);assert.equal((await state()).Phase,'SchmiedeLogik');await snap('24b-logikwerkstatt');await geometry("SchmiedeLogik",[]);
  await tap(378,330);await waitText('GeistFrage');await snap('24c-logikprobe');await geometry("GeistProbe",[]);
  const correct=Number((await state()).GeistRichtig);
  await tap([104,240,376][correct%3],194);await waitText('Falsche Antwort erkannt.');
  await tap([104,240,376][correct-1],194);await waitText('Geschafft! Setze deinen Geist ein.');
  await tap(395,330);await snap('25-geistplatz');
  await tapSite(3);await waitText('Runde');assert.equal(Number((await state()).GeistArtAmOrt[2]),4);await snap('26-schutzgeist-auf-karte');
  const worst=await page.evaluate(()=>{
    const vm=window.__geistreicheVM,stage=vm.runtime.getTargetForStage();
    const tasks=stage.getCostumes().map((c,i)=>({c,i})).filter(({c})=>/^Aufgabe \d+$/.test(c.name))
      .map(({c,i})=>({index:i,id:Number(c.name.split(' ')[1]),length:(new DOMParser().parseFromString(new TextDecoder().decode(c.asset.data),'image/svg+xml').documentElement.textContent||'').length}));
    const longest=tasks.sort((a,b)=>b.length-a.length)[0];
    const vars=Object.values(stage.variables);
    const set=(name,value)=>{vars.find(v=>v.name===name).value=value};
    const hint=vars.find(v=>v.name==='Tipp').value.slice().sort((a,b)=>b.length-a.length)[0];
    set('Phase','Aufgabe');set('Aufgabe',longest.id);set('Hinweis',hint);
    stage.setCostume(longest.index);vm.runtime.startHats('event_whenbroadcastreceived',{BROADCAST_OPTION:'render'});
    return {longest,hint};
  });
  await sleep(600);await snap('27-laengste-aufgabe-hinweis');await geometry("Längste Aufgabe",[]);console.log('STRESS FIXTURE',JSON.stringify(worst));
  await page.evaluate(()=>{
    const vm=window.__geistreicheVM,stage=vm.runtime.getTargetForStage(),vars=Object.values(stage.variables);
    vars.find(v=>v.name==='Phase').value='Muffins';
    stage.setCostume(stage.getCostumes().findIndex(c=>c.name==='Muffins'));
    vm.runtime.startHats('event_whenbroadcastreceived',{BROADCAST_OPTION:'render'});
  });
  await sleep(600);await snap('28-muffinbank-langer-hinweis');await geometry();
  console.log('PASS actual touch path');
  assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
