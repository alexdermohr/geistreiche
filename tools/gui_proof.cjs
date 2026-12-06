// Real browser touch/audio acceptance for Geistreiche 2 preview.
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const output=process.env.GUI_EVIDENCE||path.join(__dirname,'..','gui-evidence');
const file=path.resolve(__dirname,'..','Geistreiche.sb3');
const uri='https://raw.githubusercontent.com/alexdermohr/geistreiche/local-test/Geistreiche.sb3';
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
  await page.addInitScript(()=>{
    window.__voiceProbe=[];
    const proto=globalThis.AudioBufferSourceNode?.prototype;
    if(proto){const start=proto.start;proto.start=function(...args){
      window.__voiceProbe.push({duration:this.buffer?.duration||0,state:this.context.state});
      return start.apply(this,args);
    }}
  });
  const errors=[];
  page.on('pageerror',e=>{errors.push(String(e));console.log('PAGE ERROR',String(e))});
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
      Runde:v=>v.Phase==='Karte', MAMA:v=>v.Wort==='MAMA',
      'Neues Wort':v=>v.Wortmeldung==='Neues Wort',
      MuffinVorrat:v=>v.Phase==='Muffins',
      GeistFrage:v=>v.Phase==='GeistProbe'&&!!v.GeistFrage,
      'Zähle die Muffins.':v=>v.Hinweis==='Zähle die Muffins.',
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
  const tap=async(x,y,delay=650)=>{let b=await box();await page.touchscreen.tap(b.x+b.width*x/480,b.y+b.height*y/360);await sleep(delay)};
  const tapSite=async(i)=>tap(...sitePoints[i]);
  const snap=async(name)=>{const b=await box();await page.screenshot({path:path.join(output,name+'.png'),clip:b});
    console.log('SCREEN',name,JSON.stringify(b),(await page.locator('body').innerText()).split('TurboWarp ist')[0].replace(/\n/g,' | ').slice(0,350))};
  await page.goto('https://turbowarp.org/?'+new URLSearchParams({project_url:uri}),{waitUntil:'domcontentloaded',timeout:60000});
  const flag=page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first();
  await flag.waitFor({state:'visible',timeout:60000});
  const full=page.locator('img[alt="Enter full screen mode"]').first();
  if(await full.count()&&await full.isVisible()){await full.click();await sleep(500)}
  await flag.click();await sleep(2500);await snap('01-start');
  await tap(322,250);await snap('02-laut-start');
  await tap(240,194);await snap('03-laut-korrektur');
  await tap(165,285);await tap(104,194);await tap(165,285);await tap(240,194);await tap(165,285);await tap(376,194);await tap(165,285);await tap(240,194);await tap(165,285);await tap(104,194);await tap(165,285);await tap(240,194);await tap(165,285);await snap('04-modus');
  await tap(322,205);await tap(158,250);await waitText('Runde');await snap('05-karte');await geometry("Karte",["Ort ", "Held ", "Zentrale ", "Blütenblatt ", "Schutzgeist ", "Geistmarker ", "Wortzeichen "]);
  await tap(351,344);assert.equal((await state()).Phase,'Blume');await snap('05a-buchstabenblume');await geometry("Blume",["Blütenblatt ", "Wortzeichen "]);await tap(414,340);await waitText('Runde');
  for(const [x,y] of [[240,180],[240,153],[240,180],[240,153]])await tap(x,y,250);
  await waitText('MAMA');await snap('06-wort');
  await tap(205,344);await waitText('Neues Wort');await snap('07-honig');
  await waitText('Runde');await tapSite(3);await snap('08-brief');
  await tap(164,255,1700);await snap('09-aufgabe');await geometry("Aufgabe",[]);
  await tap(400,315);await waitText('Zähle die Muffins.');await snap('10-tipp');await geometry("Aufgabe mit Tipp",[]);
  await tap(240,194);await snap('11-feedback');
  await tap(240,284);await snap('12-uebergabe');await geometry("Uebergabe",[]);await tap(240,265);await waitText('Runde');await snap('13-rot');
  // Reader 2 can reach Gansenpost through Wasserwerk. Test blocked native
  // default route and manual valid path using actual touch input.
  await tapSite(10);await tap(164,255,1700);await tap(240,194);await tap(240,284);await tap(240,265);await waitText('Runde');
  await tap(425,344);await tap(240,265);await waitText('Runde');
  await tapSite(8);await tap(164,255,1700);await snap('14-gans');await geometry("Gans",[]);
  await tap(402,163,1600);await waitText('Weg gesperrt!');await snap('15-programm-blockiert');await geometry("Gans mit Hinweis",[]);
  await tap(402,125);
  await tap(82,315);for(let i=0;i<4;i++)await tap(140,315);await tap(198,315);await snap('16-route');
  await tap(402,201);await snap('17-gans-erfolg');
  await tap(240,284);await tap(240,265);await waitText('Runde');
  // New game with reader 1: actual distribution and correction at the muffinbank.
  await flag.click();await sleep(1800);await tap(158,250);await tap(322,205);await tap(158,250);await waitText('Runde');
  await tapSite(3);await tap(164,255,1700);await waitText('MuffinVorrat');await snap('18-muffinbank');await geometry();
  await tap(104,193);await snap('18a-muffin-teilweise');await tap(240,325);await waitText('Noch nicht gleichmäßig verteilt.');await snap('18b-muffin-hinweis');await geometry();await tap(74,239);
  for(let i=0;i<4;i++){for(const x of [104,240,376])await tap(x,193,250)}
  assert((await state()).Hinweis!=='Noch nicht gleichmäßig verteilt.','stale correction');await snap('19-muffins-verteilt');await geometry();await tap(240,325);await snap('20-muffin-erfolg');
  await tap(240,284);await tap(240,265);await waitText('Runde');
  await tap(425,344);await tap(240,265);await waitText('Runde');
  await tap(50,344);await snap('21-geistschmiede');
  await tap(240,190,1300);await tap(239,330);await snap('21a-erster-code');await geometry("SchmiedeHallo",[]);await tap(232,330);await tap(390,330);await waitText('GeistFrage');await snap('22-einfaches-geisterraetsel');
  await waitText('Jetzt finde die richtige Zahl.');await snap('23-geistprobe');
  for(const x of [104,240,376])await tap(x,194);
  await waitText('Geschafft! Setze deinen Geist ein.');await snap('24-geist-getestet');await geometry("GeistProbe",[]);
  await tap(395,330);await snap('25-geistplatz');
  await tapSite(3);await waitText('Runde');await snap('26-schutzgeist-auf-karte');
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
  const speech=await page.evaluate(()=>window.__voiceProbe.filter(x=>x.duration>.4&&x.state==='running'));
  assert(speech.length>=5,'Expected multiple real speech-buffer starts: '+JSON.stringify(speech));
  console.log('PASS actual touch path and '+speech.length+' running audio buffer starts');
  assert.equal(errors.length,0,'Browser errors: '+JSON.stringify(errors));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
