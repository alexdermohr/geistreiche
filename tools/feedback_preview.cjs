// Visual preview of the feedback scenes in the official Scratch editor.
// This is a layout preview, not an acceptance test: after loading via the GUI
// it sets Phase/Aufgabe/backdrop directly in the VM and sends "render", then
// screenshots the stage for a short, a long and a tip text.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const file=path.resolve(__dirname,'..','Geistreiche.sb3');
const output=process.env.GUI_EVIDENCE||path.join(__dirname,'..','gui-evidence','feedback');
const readBackdropText=async page=>page.evaluate(()=>{
  const vm=window.__feedbackPreviewVM,stage=vm.runtime.getTargetForStage();
  const c=stage.getCostumes()[stage.currentCostume];
  const xml=new TextDecoder().decode(c.asset.data);
  const el=document.importNode(new DOMParser().parseFromString(xml,'image/svg+xml').documentElement,true);
  el.style.position='absolute';el.style.left='-10000px';el.style.top='0';el.style.visibility='hidden';
  document.body.appendChild(el);
  try{
    return [...el.querySelectorAll(':scope > text')].map(t=>{
      const b=t.getBBox();return {text:t.textContent,left:b.x-240,right:b.x+b.width-240,top:180-b.y,bottom:180-b.y-b.height};
    });
  }finally{el.remove()}
});
const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.top,b.top)-Math.max(a.bottom,b.bottom)>1;
const cases=[['Richtig',44,0],['Richtig',44,1],['Falsch',90,0],['Aufloesung',44,0],['Aufloesung',25,0]];
(async()=>{
  fs.mkdirSync(output,{recursive:true});
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,headless:true,args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:900},locale:'en-US',deviceScaleFactor:2});
    page.on('dialog',d=>d.accept());
    await page.goto('https://scratch.mit.edu/projects/editor/',{waitUntil:'domcontentloaded',timeout:60000});
    await page.getByRole('button',{name:'File menu'}).click();
    const [chooser]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);
    await chooser.setFiles(file);
    await page.locator('[class*="sprite-selector-item_sprite-name"]').and(page.getByText('01 Hallo Blau',{exact:true})).first().waitFor({state:'attached',timeout:600000});
    for(const [scene,task,jubel] of cases){
      await page.evaluate(([scene,task,jubel])=>{
        let vm;
        for(const canvas of document.querySelectorAll('canvas'))for(let el=canvas;el&&!vm;el=el.parentElement){
          const key=Object.keys(el).find(k=>k.startsWith('__reactFiber'));
          for(let f=el[key];f&&!vm;f=f.return)for(const p of [f.memoizedProps,f.stateNode?.props])if(p?.vm?.runtime?.getTargetForStage){vm=p.vm;break}
        }
        window.__feedbackPreviewVM=vm;
        const stage=vm.runtime.getTargetForStage();
        const set=(n,v)=>{Object.values(stage.variables).find(x=>x.name===n).value=v};
        set('Phase','Feedback');set('Aufgabe',task);set('GegnerAnzeige',0);set('WeltWandel','Begeistert');set('GeistFrage','');
        set('Spieler',1);set('Ziel',3);set('Richtig',Number(scene==='Richtig'));set('JubelBereit',[jubel,0]);
        const index=stage.getCostumeIndexByName(scene);
        if(index<0)throw new Error('Missing backdrop '+scene);
        stage.setCostume(index);
        vm.runtime.startHats('event_whenbroadcastreceived',{BROADCAST_OPTION:'render'});
      },[scene,task,jubel]);
      await page.waitForTimeout(1500);
      const evidence=await page.evaluate(([scene,task])=>{
        const vm=window.__feedbackPreviewVM, stage=vm.runtime.getTargetForStage();
        const get=n=>Object.values(stage.variables).find(v=>v.name===n).value;
        const speaker=vm.runtime.targets.find(t=>t.getName()==='Rückmeldung');
        const world=vm.runtime.targets.find(t=>t.getName()==='Weltwandel');
        const button=vm.runtime.targets.find(t=>['Nächster Zug','Jubel gestalten'].includes(t.getName())&&t.visible);
        const hero=vm.runtime.targets.find(t=>t.getName()==='08 Held Blau');
        const bubble=speaker.getCustomState('Scratch.looks');
        const rect=id=>{const b=vm.runtime.renderer.getBounds(id);return {left:b.left,right:b.right,top:b.top,bottom:b.bottom}};
        const expected=(scene==='Falsch'?'Tipp: ':'')+get({Richtig:'Erklaerung',Falsch:'Tipp',Aufloesung:'Aufloesungstext'}[scene])[task-1];
        return {visible:speaker.visible,text:bubble?.text,expected,bubble:bubble?.drawableId!=null?rect(bubble.drawableId):null,
          world:world.visible?rect(world.drawableID):null,button:button?rect(button.drawableID):null,buttonName:button?.getName(),hero:hero.visible?rect(hero.drawableID):null};
      },[scene,task]);
      assert(evidence.visible&&evidence.bubble,'Feedback bubble missing '+JSON.stringify(evidence));
      assert.equal(evidence.text,evidence.expected);
      assert.equal(evidence.buttonName,scene==='Richtig'&&!jubel?'Jubel gestalten':'Nächster Zug');
      assert.equal(!!evidence.hero,scene==='Richtig'&&jubel===1);
      const b=evidence.bubble;
      assert(b.left>=-241&&b.right<=241&&b.top<=181&&b.bottom>=-181,'Bubble outside stage '+JSON.stringify(evidence));
      for(const other of [evidence.world,evidence.button,evidence.hero].filter(Boolean)){
        assert(Math.min(b.right,other.right)-Math.max(b.left,other.left)<=1||
          Math.min(b.top,other.top)-Math.max(b.bottom,other.bottom)<=1,'Bubble overlaps message or button '+JSON.stringify(evidence));
      }
      for(const row of await readBackdropText(page)){
        assert(!overlap(b,row),'Bubble covers backdrop text '+JSON.stringify([scene,task,b,row]));
      }
      console.log('VISIBLE FEEDBACK',scene,task,JSON.stringify(evidence));
      const canvas=(await page.locator('canvas').all())[0];
      const png=await canvas.screenshot({path:path.join(output,`${scene}-${task}-${jubel}.png`)});
      // Artifact storage may be unreachable for reviewers; the log carries the image too.
      if(process.env.PREVIEW_BASE64)console.log('PNG64',`${scene}-${task}`,png.toString('base64'));
      console.log('PREVIEW',scene,task);
    }
    // Force the opaque workshop feedback that previously hid instructions.
    for(const scene of ['Modus','Gegnerwahl','Schmiede','Schmiede Schule','WerkStiefel','SchmiedeBeispiele','Ende Antibald 1','Ende Antibald 2','Ende Antibald 3','Ende 1','Ende 2','SchmiedeCode','SchmiedeCodeFrei','SchmiedeLogik','SchmiedeMuster']){
      await page.evaluate(scene=>{
        const vm=window.__feedbackPreviewVM,stage=vm.runtime.getTargetForStage();
        const set=(n,v)=>{Object.values(stage.variables).find(x=>x.name===n).value=v};
        set('Schulmission',Number(scene==='Schmiede Schule'||scene==='Ende Antibald 3'));
        set('Phase',scene==='SchmiedeCodeFrei'?'SchmiedeCode':scene==='Schmiede Schule'?'Schmiede':scene.startsWith('Ende')?'Ende':scene);
        set('GeistMeldung','Programm gestoppt. Prüfe deine Schleifen.');
        const index=stage.getCostumeIndexByName(scene);
        if(index<0)throw new Error('Missing backdrop '+scene);
        stage.setCostume(index);
        vm.runtime.startHats('event_whenbroadcastreceived',{BROADCAST_OPTION:'render'});
      },scene);
      await page.waitForTimeout(600);
      const rows=await readBackdropText(page);
      assert(rows.length>0,'Missing backdrop text '+scene);
      const boxes=await page.evaluate(()=>{
        const vm=window.__feedbackPreviewVM;
        return vm.runtime.targets.filter(t=>t.visible&&!t.isStage&&(
          t.getName()==='Geist-Code-Rückmeldung'||t.getName().startsWith('Gegner ')||
          ['Einzelspieler','Zwei Spieler','Schulmission','Werk Geist','Werk Gegenstand','Werk Stab','Werk Frei','Werk Stiefel','Stiefel anlegen','Stiefel ablegen','Werk zurück','Eigene Ausrüstung','Schmiede zurück','Schmiede Beispiele','Schild lernen','Stab lernen','Wegekunde üben','Heldenwerkstatt öffnen','Beispiele zurück','Schmiede weiter','Geist Logik','Geist Muster','Schmiede Code','Geist Frage direkt','Endergebnis Blau','Endergebnis Rot'].includes(t.getName())
        )).map(t=>{
          const b=vm.runtime.renderer.getBounds(t.drawableID);
          return {name:t.getName(),left:b.left,right:b.right,top:b.top,bottom:b.bottom};
        });
      });
      assert(boxes.length>0,'Expected visible controls '+scene);
      for(const row of rows){
        assert(row.left>=-239&&row.right<=239&&row.top<=179&&row.bottom>=-179,'Clipped backdrop text '+JSON.stringify([scene,row]));
        for(const box of boxes)assert(!overlap(row,box),'Text covered '+JSON.stringify([scene,row,box]));
      }
      const canvas=(await page.locator('canvas').all())[0];
      await canvas.screenshot({path:path.join(output,`${scene}.png`)});
      console.log('VISIBLE BACKDROP',scene,rows.length,JSON.stringify(boxes));
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
