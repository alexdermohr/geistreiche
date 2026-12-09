// Visual preview of the feedback scenes in the official Scratch editor.
// This is a layout preview, not an acceptance test: after loading via the GUI
// it sets Phase/Aufgabe/backdrop directly in the VM and sends "render", then
// screenshots the stage for a short, a long and a tip text.
const fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const file=path.resolve(__dirname,'..','Geistreiche.sb3');
const output=process.env.GUI_EVIDENCE||path.join(__dirname,'..','gui-evidence','feedback');
const cases=[['Richtig',25],['Falsch',90],['Aufloesung',44],['Aufloesung',25]];
(async()=>{
  fs.mkdirSync(output,{recursive:true});
  const browser=await chromium.launch({headless:true,args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:900},locale:'en-US',deviceScaleFactor:2});
    page.on('dialog',d=>d.accept());
    await page.goto('https://scratch.mit.edu/projects/editor/',{waitUntil:'domcontentloaded',timeout:60000});
    await page.getByRole('button',{name:'File menu'}).click();
    const [chooser]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);
    await chooser.setFiles(file);
    await page.locator('[class*="sprite-selector-item_sprite-name"]').and(page.getByText('01 Hallo Blau',{exact:true})).first().waitFor({state:'attached',timeout:600000});
    for(const [scene,task] of cases){
      await page.evaluate(([scene,task])=>{
        let vm;
        for(const canvas of document.querySelectorAll('canvas'))for(let el=canvas;el&&!vm;el=el.parentElement){
          const key=Object.keys(el).find(k=>k.startsWith('__reactFiber'));
          for(let f=el[key];f&&!vm;f=f.return)for(const p of [f.memoizedProps,f.stateNode?.props])if(p?.vm?.runtime?.getTargetForStage){vm=p.vm;break}
        }
        const stage=vm.runtime.getTargetForStage();
        const set=(n,v)=>{Object.values(stage.variables).find(x=>x.name===n).value=v};
        set('Phase','Feedback');set('Aufgabe',task);set('GegnerAnzeige',0);set('WeltWandel','');set('GeistFrage','');
        stage.setCostume(stage.getCostumeIndexByName(scene));
        vm.runtime.startHats('event_whenbroadcastreceived',{BROADCAST_OPTION:'render'});
      },[scene,task]);
      await page.waitForTimeout(1500);
      const canvas=(await page.locator('canvas').all())[0];
      const png=await canvas.screenshot({path:path.join(output,`${scene}-${task}.png`)});
      // Artifact storage may be unreachable for reviewers; the log carries the image too.
      if(process.env.PREVIEW_BASE64)console.log('PNG64',`${scene}-${task}`,png.toString('base64'));
      console.log('PREVIEW',scene,task);
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
