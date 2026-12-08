// Real official Scratch editor import, sprite navigation and a native block edit.
// No VM writes: project loading, sprite selection, text edit and clicks use the GUI.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const JSZip=require('jszip');
const file=path.resolve(__dirname,'..','Geistreiche.sb3');
const output=process.env.GUI_EVIDENCE||path.join(__dirname,'..','gui-evidence','editor');
const labels=['01 Hallo','02 Bewegung','03 Tanz','04 Rechnen','05 Frage','06 Logik','07 Muster'];
(async()=>{
 const zip=await JSZip.loadAsync(fs.readFileSync(file));
 const project=JSON.parse(await zip.file('project.json').async('string'));
 fs.mkdirSync(output,{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,headless:true,
   args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  // Children use the German editor (cookie scratchlanguage=de). German block
  // labels are wider, so stack widths must also be audited in German.
  const lang=(process.argv.find(a=>a.startsWith('--lang='))||'--lang=en').slice(7);
  const context=await browser.newContext({viewport:{width:1280,height:900},locale:lang==='de'?'de-DE':'en-US',hasTouch:true});
  if(lang!=='en')await context.addCookies([{name:'scratchlanguage',value:lang,domain:'.scratch.mit.edu',path:'/'}]);
  const page=await context.newPage();
  console.log('EDITOR LANGUAGE',lang);
  page.on('dialog',d=>d.accept());
  page.on('pageerror',e=>console.log('PAGE ERROR',String(e)));
  await page.goto('https://scratch.mit.edu/projects/editor/',{waitUntil:'domcontentloaded',timeout:60000});
  if(lang==='en')await page.getByRole('button',{name:'File menu'}).click();
  else await page.locator('[class*="menu-bar_menu-bar-item"]').filter({hasText:/^\s*(Datei|File)\s*$/}).first().click();
  const loadItem=lang==='en'?page.getByText('Load from your computer',{exact:true})
    :page.locator('[class*="menu-bar_menu-bar-menu"] li, [class*="menu_menu-item"]').filter({hasText:/computer/i}).filter({hasNotText:/speichern|save/i}).first();
  if(lang!=='en')console.log('FILE MENU',JSON.stringify(await page.locator('[class*="menu_menu-item"]').allTextContents()));
  const [chooser]=await Promise.all([page.waitForEvent('filechooser'),loadItem.click()]);
  // Loading time depends heavily on the machine (software WebGL in CI
  // containers is slow); it is measured and reported, not hidden.
  const loadTimeout=Number(process.env.EDITOR_LOAD_TIMEOUT_MS||600000);
  const loadStart=Date.now();
  await chooser.setFiles(file);
  const tile=name=>page.locator('[class*="sprite-selector-item_sprite-name"]').and(page.getByText(name,{exact:true})).first();
  await tile('01 Hallo Blau').waitFor({state:'attached',timeout:loadTimeout});
  console.log('EDITOR LOAD MS',Date.now()-loadStart);
  const names=await page.evaluate(()=>[...document.querySelectorAll('[class*="sprite-selector-item_sprite-name"]')].map(e=>e.textContent));
  const workNames=['Blau','Rot'].flatMap(c=>['Mein Geist','Mein Schild','Mein Werk'].map(n=>n+' '+c));
  const heroNames=['08 Held Blau','08 Held Rot'],magicNames=['09 Schild Blau','09 Schild Rot','10 Stab Blau','10 Stab Rot'];
  const duelNames=['11 Duell Blau','11 Duell Rot'],gooseNames=['12 Gans Blau','12 Gans Rot'];
  const expected=[...workNames,...['Blau','Rot'].flatMap(c=>labels.map(n=>n+' '+c)),...heroNames,...magicNames,...duelNames,...gooseNames];
  console.log('SPRITE ORDER',JSON.stringify(names.slice(0,expected.length)));
  assert.deepEqual(names.slice(0,expected.length),expected);
  const learnerCount=expected.length;
  const worksOnly=process.argv.includes('--works-only'),transportOnly=process.argv.includes('--transport-only'),duelOnly=process.argv.includes('--duell-only'),gooseOnly=process.argv.includes('--goose-only'),learnerNames=transportOnly?[]:worksOnly?workNames:duelOnly?duelNames:gooseOnly?gooseNames:expected;
  const audited=[];
  const gooseRepairVisible=async(name,width,height)=>{
    if(!gooseNames.includes(name))return;
    const target=project.targets.find(t=>t.name===name);
    const [id]=Object.entries(target.blocks).find(([,b])=>b.opcode==='procedures_definition'&&target.blocks[b.inputs.custom_block[1]].mutation.proccode==='Antibalds Gansenroute');
    const bounds=await page.locator('.blocklyBlockCanvas [data-id="'+id+'"]').first().boundingBox();
    const viewport=await page.locator('.blocklySvg').first().boundingBox();
    console.log('GOOSE REPAIR EDITOR',name,width,height,JSON.stringify({bounds,viewport}));
    assert(bounds&&viewport&&bounds.x>=Math.max(0,viewport.x)-2&&bounds.y>=Math.max(0,viewport.y)-2&&bounds.x+bounds.width<=Math.min(width,viewport.x+viewport.width)+2&&bounds.y+bounds.height<=Math.min(height,viewport.y+viewport.height)+2,'Repair stack not directly visible: '+name);
  };
  const auditTarget=async target=>{
    const roots=Object.entries(target.blocks).filter(([,b])=>b.topLevel).map(([id,b])=>({
      id,name:b.opcode==='procedures_definition'?target.blocks[b.inputs.custom_block[1]].mutation.proccode:b.opcode
    }));
    if(!roots.length)return;
    await page.locator('.blocklyBlockCanvas [data-id="'+roots[0].id+'"]').first().waitFor({state:'attached',timeout:30000});
    const result=await page.evaluate(roots=>{
      const canvas=document.querySelector('.blocklyBlockCanvas');
      const boxes=roots.map(r=>{
        const el=canvas.querySelector('[data-id="'+r.id+'"]');
        if(!el)return {...r,missing:true};
        const b=el.getBoundingClientRect();
        return {...r,x:b.x,y:b.y,w:b.width,h:b.height};
      });
      const missing=boxes.filter(b=>b.missing||!b.w||!b.h).map(b=>b.name);
      const overlaps=[];
      for(let i=0;i<boxes.length;i++)for(let j=i+1;j<boxes.length;j++){
        const a=boxes[i],b=boxes[j];
        const w=Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x);
        const h=Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y);
        if(w>3&&h>3)overlaps.push({a:a.name,b:b.name,w:Math.round(w),h:Math.round(h)});
      }
      return {roots:boxes.length,missing,overlaps,extent:{
        width:Math.max(...boxes.map(b=>b.x+b.w))-Math.min(...boxes.map(b=>b.x)),
        height:Math.max(...boxes.map(b=>b.y+b.h))-Math.min(...boxes.map(b=>b.y))
      }};
    },roots);
    console.log('STACK GEOMETRY',target.name,JSON.stringify(result));
    assert.deepEqual(result.missing,[],target.name+' missing native scripts');
    assert.deepEqual(result.overlaps,[],target.name+' overlapping native scripts');
    if(duelNames.includes(target.name))assert(result.extent.width<2000,'Duel helper overly wide: '+target.name);
    audited.push(target.name);
  };
  if(!process.argv.includes('--heroes-only')&&!process.argv.includes('--author-only')){
  if(!duelOnly){// The click completes, but the German editor sometimes leaves a pending
  // navigation (seen in CI); waiting for it timed out after a finished click.
  await page.locator('[class*="stage-selector_stage-selector"]').first().click({noWaitAfter:true});
  await auditTarget(project.targets[0]);
  await page.screenshot({path:path.join(output,'stage-code.png')});}
  const selected=[];
  for(const name of learnerNames){
    const target=project.targets.find(t=>t.name===name);
    const root=Object.entries(target.blocks).find(([,b])=>b.opcode==='procedures_definition'&&b.x===24&&b.y===(workNames.includes(name)?132:24))[0];
    const start=Date.now();
    await tile(name).click({timeout:30000});
    const block=page.locator('.blocklyBlockCanvas [data-id="'+root+'"]').first();
    await block.waitFor({state:'visible',timeout:30000});
    await page.waitForTimeout(500);
    const bounds=await block.boundingBox();
    const viewport=await page.locator('.blocklySvg').first().boundingBox();
    console.log('EDITOR',name,JSON.stringify({elapsedMs:Date.now()-start,bounds,viewport}));
    if(!(bounds&&viewport&&bounds.x>=viewport.x-2&&bounds.y>=viewport.y-2&&bounds.x+bounds.width<=viewport.x+viewport.width+2&&bounds.y+bounds.height<=viewport.y+viewport.height+2)){await page.screenshot({path:path.join(output,'clipped-'+name.replaceAll(' ','-')+'.png')});throw Error('Main stack not in visible workspace: '+name)}
    await gooseRepairVisible(name,1280,900);
    await auditTarget(target);
    selected.push(name);
    if(name.endsWith('Blau'))await page.screenshot({path:path.join(output,name.replaceAll(' ','-')+'.png')});
  }
  const clipped=[],smallStageLessons=['04 Rechnen','06 Logik'];
  for(const [width,height] of [[1024,768],[820,1180]]){
    await page.setViewportSize({width,height});
    for(const name of learnerNames){
      const target=project.targets.find(t=>t.name===name);
      const root=Object.entries(target.blocks).find(([,b])=>b.opcode==='procedures_definition'&&b.x===24&&b.y===(workNames.includes(name)?132:24))[0];
      await tile(name).click({timeout:30000});
      const block=page.locator('.blocklyBlockCanvas [data-id="'+root+'"]').first();
      await block.waitFor({state:'visible',timeout:30000});
      await page.waitForTimeout(500);
      const bounds=await block.boundingBox(), viewport=await page.locator('.blocklySvg').first().boundingBox();
      console.log('SMALL EDITOR',width,height,name,JSON.stringify({bounds,viewport}),bounds&&viewport?'RIGHT MARGIN '+Math.round(viewport.x+viewport.width-bounds.x-bounds.width):'');
      const fits=(bounds,viewport)=>bounds&&viewport&&bounds.x>=viewport.x-2&&bounds.y>=viewport.y-2&&bounds.x+bounds.width<=viewport.x+viewport.width+2&&bounds.y+bounds.height<=viewport.y+viewport.height+2;
      if(!fits(bounds,viewport)){
        // Decision Alex, 8 Dec 2026: in German, "setze GeistA auf Zufallszahl
        // von … bis …" is too wide beside the large stage. The stage panel of
        // these two lessons tells children to switch to the small stage; the
        // stack must then fit completely. Every other stack must fit as is.
        if(lang==='de'&&smallStageLessons.some(l=>name.startsWith(l))){
          await page.getByRole('button',{name:/kleine Bühne|small stage/i}).first().click();
          await page.waitForTimeout(500);
          const b2=await block.boundingBox(),v2=await page.locator('.blocklySvg').first().boundingBox();
          console.log('SMALL STAGE',width,height,name,JSON.stringify({bounds:b2,viewport:v2}),b2&&v2?'RIGHT MARGIN '+Math.round(v2.x+v2.width-b2.x-b2.width):'');
          if(!fits(b2,v2))clipped.push(name+' '+width+'x'+height+' (kleine Bühne)');
          await page.getByRole('button',{name:/große Bühne|large stage/i}).first().click();
          await page.waitForTimeout(500);
        }else{
          clipped.push(name+' '+width+'x'+height);
          await page.screenshot({path:path.join(output,'clipped-'+lang+'-'+width+'-'+name.replaceAll(' ','-')+'.png')});
        }
      }
      await gooseRepairVisible(name,width,height);
    }
  }
  // Report every clipped stack before failing, not only the first one.
  assert.deepEqual(clipped,[],'Main stacks clipped ('+lang+'): '+clipped.join(', '));
  await page.setViewportSize({width:1280,height:900});
  const others=transportOnly?['Ort 5 Runenwerk','Ort 8 Gansenpost']:duelOnly||gooseOnly||worksOnly?[]:process.argv.includes('--all-targets')?names.slice(learnerCount):names.slice(learnerCount,learnerCount+2);
  for(const name of others){
    const target=project.targets.find(t=>t.name===name);
    await tile(name).click({timeout:30000});
    await auditTarget(target);
  }
  console.log('STACK AUDIT COUNT',audited.length);
  if(!duelOnly&&!transportOnly&&!worksOnly){await tile('01 Hallo Blau').click();
  const greeting=project.targets.find(t=>t.name==='01 Hallo Blau');
  const sayId=Object.entries(greeting.blocks).find(([,b])=>b.opcode==='looks_say'&&b.parent&&greeting.blocks[b.parent].opcode==='procedures_definition')[0];
  const sayBlock=page.locator('.blocklyBlockCanvas [data-id="'+sayId+'"]').first();
  await sayBlock.waitFor({state:'visible',timeout:30000});
  const field=sayBlock.locator('.blocklyEditableField').first();
  await field.click({timeout:30000});
  const input=page.locator('.blocklyHtmlInput').first();
  await input.fill('Moin, ich bin Fips!');
  await input.press('Enter');
  const vmValue=await page.evaluate(()=>{
    let vm;
    for(const canvas of document.querySelectorAll('canvas')){
      for(let el=canvas;el&&!vm;el=el.parentElement){
        const key=Object.keys(el).find(k=>k.startsWith('__reactFiber')||k.startsWith('__reactInternalInstance'));
        for(let f=el[key];f&&!vm;f=f.return){
          for(const props of [f.memoizedProps,f.pendingProps,f.stateNode?.props,f.stateNode?.state]){
            if(props?.vm?.runtime?.getTargetForStage){vm=props.vm;break}
          }
        }
      }
    }
    const t=vm?.runtime.targets.find(t=>t.getName()==='01 Hallo Blau');
    return t?Object.values(t.blocks._blocks).filter(b=>b.opcode==='text').map(b=>b.fields.TEXT.value):null;
  });
  assert(vmValue?.includes('Moin, ich bin Fips!'),'Native VM literal was not changed by editor UI');
  await page.screenshot({path:path.join(output,'edited-greeting.png')});}
  }
  if(process.argv.includes('--guided')||process.argv.includes('--heroes')||process.argv.includes('--heroes-only')||process.argv.includes('--magic')||process.argv.includes('--duellcode')||gooseOnly||process.argv.includes('--author')){
    // No project/VM mutation via automation: only real flag, stage taps,
    // sprite selection and Blockly field edits. VM reads observe the result.
    const sleep=ms=>new Promise(r=>setTimeout(r,ms));
    const observe=()=>page.evaluate(()=>{
      let vm=window.__editorProofVM;
      if(!vm){
        for(const canvas of document.querySelectorAll('canvas')){
          for(let el=canvas;el&&!vm;el=el.parentElement){
            const key=Object.keys(el).find(k=>k.startsWith('__reactFiber')||k.startsWith('__reactInternalInstance'));
            for(let f=el[key];f&&!vm;f=f.return){
              for(const p of [f.memoizedProps,f.pendingProps,f.stateNode?.props,f.stateNode?.state]){
                if(p?.vm?.runtime?.getTargetForStage){vm=p.vm;break}
              }
            }
          }
        }
        if(vm)window.__editorProofVM=vm;
      }
      const stage=vm?.runtime?.getTargetForStage();
      if(!stage)return null;
      return {vars:Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v.value])),
        targets:vm.runtime.targets.filter(t=>!t.isStage&&t.visible).map(t=>({name:t.getName()==='Geist Antworten'?'Geist Antwort '+Object.values(t.variables).find(v=>v.name==='Antwortnr')?.value:t.getName(),x:t.x,y:t.y,size:t.size,currentCostume:t.currentCostume,
          costumes:t.getCostumes().map(c=>({name:c.name,asset:c.assetId||c.md5||c.asset?.assetId}))}))};
    });
    const until=async(test,label)=>{
      let state;
      for(let i=0;i<200;i++){state=await observe();if(state&&test(state))return state;await sleep(100)}
      throw Error('Guided timeout '+label+' phase='+state?.vars.Phase+' action='+state?.vars.Aktion);
    };
    const phase=label=>until(s=>s.vars.Phase===label,label);
    const tap=async name=>{
      const state=await until(s=>s.targets.some(t=>t.name===name),'visible '+name);
      const t=state.targets.find(t=>t.name===name);
      const boxes=(await Promise.all((await page.locator('canvas').all()).map(c=>c.boundingBox()))).filter(x=>x&&x.width>=240&&x.height>=180&&Math.abs(x.width/x.height-4/3)<.03);
      assert(boxes.length,'No real Scratch stage canvas');
      const b=boxes.sort((a,b)=>b.width*b.height-a.width*a.height)[0];
      await page.touchscreen.tap(b.x+b.width*(240+t.x)/480,b.y+b.height*(180-t.y)/360);
      await sleep(250);
    };
    const change=async(name,opcode,oldValue,newValue,fieldName)=>{
      const target=project.targets.find(t=>t.name===name);
      const [id]=Object.entries(target.blocks).find(([,b])=>b.opcode===opcode&&(!fieldName||b.fields?.VARIABLE?.[0]===fieldName));
      await tile(name).click();
      const block=page.locator('.blocklyBlockCanvas [data-id="'+id+'"]').first();
      await block.waitFor({state:'visible',timeout:30000});
      const field=opcode==='looks_say'?block.locator('.blocklyEditableField').first():block.locator('.blocklyEditableField').filter({hasText:new RegExp('^'+oldValue+'$')}).first();
      await field.click({timeout:15000});
      const input=page.locator('.blocklyHtmlInput').first();
      await input.fill(String(newValue));await input.press('Enter');
    };
    await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click();
    await phase('Modus');await tap('Zwei Spieler');await phase('Karte');
    if(process.argv.includes('--author')){
      // Entirely native authoring from the blank work frame. No VM writes,
      // no test fixture replacing code or coordinates: real stage, paint,
      // block palette, drag/drop, editable field inputs and native save.
      await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
      await phase('Brief');await tap('Herausforderung beginnen');await phase('Muffins');
      for(let i=0;i<4;i++)for(let n=1;n<=3;n++){
        await tap('Korb '+n);
        await until(s=>Number(s.vars.Koerbe[n-1])===i+1,'muffin '+n);
      }
      await tap('Muffin prüfen');await phase('Feedback');await tap('Nächster Zug');await phase('Uebergabe');
      await tap('Übergabe');await phase('Karte');await tap('Passen');await phase('Uebergabe');await tap('Übergabe');await phase('Karte');
      await tap('Geistschmiede');await phase('Schmiede');await tap('Werk Geist');await phase('WerkGeist');
      const name='Mein Geist Blau',t=project.targets.find(t=>t.name===name);
      const [rootId,root]=Object.entries(t.blocks).find(([,b])=>b.opcode==='procedures_definition'&&b.x===24&&b.y===132);
      assert.equal(root.next,null);
      await tile(name).click();
      const native=()=>page.evaluate(name=>{
        const t=window.__editorProofVM.runtime.targets.find(t=>t.isOriginal&&t.getName()===name);
        const bs=t.blocks._blocks;
        return {asset:t.getCostumes()[t.currentCostume].assetId,blocks:JSON.parse(JSON.stringify(bs))};
      },name);
      const original=await native();
      assert.equal(original.blocks[rootId].next,null);
      await page.getByText('Costumes',{exact:true}).first().click();
      const brush=page.locator('[title="Brush"],[aria-label="Brush"],img[alt="Brush"]').filter({visible:true}).first();
      await brush.click({timeout:15000});
      const paint=page.locator('canvas[class*="paper-canvas"],[class*="paper-canvas"] canvas').first();
      const box=await paint.boundingBox({timeout:15000});assert(box&&box.width>100&&box.height>100);
      // A new shape, not a duplicated or modified supplied costume.
      await page.mouse.move(box.x+box.width*.46,box.y+box.height*.52);
      await page.mouse.down();
      for(const [x,y] of [[.46,.44],[.50,.40],[.54,.44],[.54,.52],[.52,.55],[.50,.52],[.48,.55],[.46,.52]])await page.mouse.move(box.x+box.width*x,box.y+box.height*y,{steps:4});
      await page.mouse.up();
      // Poll native asset identity (observation only).
      let painted;
      for(let i=0;i<100;i++){painted=await native();if(painted.asset&&painted.asset!==original.asset)break;await sleep(100)}
      assert(painted.asset&&painted.asset!==original.asset,'New native costume is drawn');
      await page.screenshot({path:path.join(output,'work-painted.png')});
      await page.getByText('Code',{exact:true}).first().click();
      const definition=page.locator('.blocklyBlockCanvas [data-id="'+rootId+'"]').first();
      await definition.waitFor({state:'visible',timeout:30000});
      await page.locator('#myBlocks.blocklyToolboxCategory').click();
      const flyout=page.locator('.blocklyFlyout .blocklyDraggable').filter({hasText:/Plus.*Lösung/}).first();
      await flyout.waitFor({state:'visible',timeout:15000});
      // Blockly scrolls to the selected category asynchronously; visible
      // SVG nodes may still be far outside the viewport. Wait for the
      // actual palette block to be inside the displayed flyout.
      let source;
      for(let i=0;i<60;i++){
        source=await flyout.boundingBox();
        if(source&&source.y>=100&&source.y+source.height<=890&&source.x>=0&&source.x+source.width<=1280)break;
        await sleep(100);
      }
      if(!source||source.y<100||source.y+source.height>890){
        // Native wheel input in the block palette, not a Blockly/VM write.
        await page.mouse.move(145,480);
        await page.mouse.wheel(0,source?source.y-250:4000);
        await sleep(600);
        source=await flyout.boundingBox();
      }
      assert(source&&source.y>=93&&source.y+source.height<=900,'Custom block must be in visible palette');
      const dest=await definition.boundingBox();
      console.log('WORK DRAG',JSON.stringify({source,dest,label:await flyout.textContent()}));
      assert(source&&dest);
      await page.mouse.move(source.x+12,source.y+source.height/2);
      await page.mouse.down();
      await page.mouse.move(dest.x+12,dest.y+dest.height+source.height/2-3,{steps:24});
      await sleep(350);await page.mouse.up();
      let authored;
      for(let i=0;i<100;i++){
        authored=await native();if(authored.blocks[rootId].next)break;await sleep(100);
      }
      const call=authored.blocks[authored.blocks[rootId].next];
      assert(call?.opcode==='procedures_call'&&call.mutation?.proccode==='Plus %s + %s Lösung %s','New native block snapped to empty work definition');
      const callLocator=page.locator('.blocklyBlockCanvas [data-id="'+call.id+'"]').first();
      const fields=callLocator.locator('.blocklyEditableField');
      console.log('WORK FIELDS',await fields.allTextContents());
      assert.equal(await fields.count(),3);
      for(const [i,value] of ['3','4','7'].entries()){
        await fields.nth(i).click({timeout:15000});
        const entry=page.locator('.blocklyHtmlInput').first();await entry.fill(value);await entry.press('Enter');
      }
      await page.screenshot({path:path.join(output,'work-authored-code.png')});
      await tap('Werk testen');await until(s=>Number(s.vars.WerkMeldung)===3&&s.vars.GeistFrage==='3 + 4 = ?','Native authored puzzle');
      await tap('Werk einsetzen');await phase('GeistPlatz');await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
      await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.GeistWerkAmOrt[2])===1&&Number(s.vars.GeistAAmOrt[2])===3&&Number(s.vars.GeistBAmOrt[2])===4,'Own drawn guard on the map');
      const clone=await page.evaluate(name=>{
        const t=window.__editorProofVM.runtime.targets.find(t=>!t.isOriginal&&t.getName()===name&&Number(Object.values(t.variables).find(v=>v.name==='Werkort')?.value)===3);
        return t&&{visible:t.visible,asset:t.getCostumes()[t.currentCostume].assetId};
      },name);
      assert(clone?.visible&&clone.asset===painted.asset,'Actual painted native clone stationed');
      await page.screenshot({path:path.join(output,'work-stationed.png')});
      // Native saving and reopening must preserve the personally authored
      // code and costume, not merely the generated template.
      await page.getByRole('button',{name:'File menu'}).click();
      const [download]=await Promise.all([page.waitForEvent('download',{timeout:120000}),page.getByText('Save to your computer',{exact:true}).click()]);
      const saved=path.join(output,'authored-work.sb3');await download.saveAs(saved);
      const sz=await JSZip.loadAsync(fs.readFileSync(saved)),raw=await sz.file('project.json').async('string');
      assert(Buffer.byteLength(raw)<5000000);
      const savedTarget=JSON.parse(raw).targets.find(t=>t.name===name);
      assert(savedTarget.costumes.some(c=>c.assetId===painted.asset));
      const savedRoot=savedTarget.blocks[rootId];assert(savedRoot?.next);
      assert.equal(savedTarget.blocks[savedRoot.next].mutation.proccode,'Plus %s + %s Lösung %s');
      await page.getByRole('button',{name:'File menu'}).click();
      const [reopen]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);
      await reopen.setFiles(saved);
      await page.locator('[class*="loader_background"]').waitFor({state:'hidden',timeout:loadTimeout});
      await tile(name).waitFor({state:'attached',timeout:loadTimeout});
      await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click({timeout:120000,noWaitAfter:true});
      await phase('Modus');await tap('Zwei Spieler');await phase('Karte');await tap('Geistschmiede');await phase('Schmiede');await tap('Werk Geist');await phase('WerkGeist');await tap('Werk testen');
      await until(s=>Number(s.vars.WerkMeldung)===3&&s.vars.GeistFrage==='3 + 4 = ?','Authored code works after native save and reopening');
      console.log('PASS actual Scratch creation: blank native costume drawn, new block built, own guard placed, saved and reopened',Buffer.byteLength(raw));
    }
    if(gooseOnly){
      await tap('08 Held Blau');await phase('Heldenwerkstatt');await tap('Heldenwerkstatt Ausrüstung');await phase('Ausruestung');
      await tap('Wegekunde üben');await phase('Gans');
      await tap('Gans Programm');await until(s=>Number(s.vars.GansFehler)===1&&Number(s.vars.LernCodeFertig)===1,'old route blocked');
      const target=project.targets.find(t=>t.name==='12 Gans Blau');
      const def=Object.values(target.blocks).find(b=>b.opcode==='procedures_definition'&&b.x===24&&b.y===24);
      const call=page.locator('.blocklyBlockCanvas [data-id="'+def.next+'"]').first();
      await tile(target.name).click();await call.waitFor({state:'visible',timeout:30000});
      await call.locator('.blocklyEditableField').filter({hasText:/^Osten$/}).first().click();
      const input=page.locator('.blocklyHtmlInput').first();
      await input.fill('Norden');await input.press('Enter');
      await tap('Gans Programm');await until(s=>Number(s.vars.GansX)===4&&Number(s.vars.GansY)===1&&Number(s.vars.LernCodeFertig)===1,'native route reaches goal');
      await tap('Gans prüfen');await phase('Ausruestung');
      await until(s=>Number(s.vars.Wegekunde[0])===1,'actual learned route');
      await page.screenshot({path:path.join(output,'goose-learned.png')});
      console.log('PASS official Scratch GUI: visible route, actual text parameter edit, movement and learned skill');
    }
    if(process.argv.includes('--heroes')||process.argv.includes('--heroes-only')){
      const before=await observe();
      await tap('Geistschmiede');await phase('Schmiede');await tap('Schmiede Beispiele');await phase('SchmiedeBeispiele');
      await tap('Heldenwerkstatt öffnen');await phase('Heldenwerkstatt');
      const hero='08 Held Blau';
      const current=s=>s.targets.find(t=>t.name===hero);
      await until(s=>current(s)?.size>100,'enlarged real map hero');
      await change(hero,'looks_say','Moin! Ich bin bereit!','Ich bin Fips, der Muffinritter!');
      await page.getByText('Costumes',{exact:true}).first().click();
      await page.getByText('Jubel',{exact:true}).filter({visible:true}).first().click({button:'right'});
      await page.getByText(/^duplicate$/i).first().click();
      const duplicated=await until(s=>current(s)?.costumes.length===3,'costume duplicate in native editor');
      const t=current(duplicated),newName=t.costumes[2].name;
      let nameInput;
      for(const field of await page.locator('input').all()){
        if(await field.isVisible()&&await field.inputValue().catch(()=>null)===newName){nameInput=field;break}
      }
      assert(nameInput,'No native costume name input for '+newName);
      await nameInput.fill('Mein Drachenmantel');await nameInput.press('Enter');
      const renamed=await until(s=>current(s)?.costumes[2]?.name==='Mein Drachenmantel','renamed native costume');
      const oldAsset=current(renamed).costumes[2].asset;
      // Use the real native paint editor. No VM writes.
      const brush=page.locator('[title="Brush"],[aria-label="Brush"],img[alt="Brush"]').filter({visible:true}).first();
      await brush.click({timeout:15000});
      const paint=page.locator('canvas[class*="paper-canvas"],[class*="paper-canvas"] canvas').first();
      const box=await paint.boundingBox({timeout:15000});
      assert(box&&box.width>100&&box.height>100,'Native paint canvas missing');
      await page.mouse.move(box.x+box.width*.50,box.y+box.height*.48);
      await page.mouse.down();await page.mouse.move(box.x+box.width*.55,box.y+box.height*.53,{steps:8});await page.mouse.up();
      await until(s=>current(s)?.costumes[2]?.asset&&current(s).costumes[2].asset!==oldAsset,'native paint asset changed');
      await page.screenshot({path:path.join(output,'hero-costume.png')});
      await page.getByText('Code',{exact:true}).first().click();
      // The selected costume after drawing depends on native editor selection.
      // Test at least once and continue until the authored costume is active.
      for(let i=0;i<3;i++){
        const previous=current(await observe()).currentCostume;
        await tap('Heldenwerkstatt testen');
        const next=await until(s=>current(s)?.currentCostume!==previous,'native next costume');
        if(current(next).costumes[current(next).currentCostume].name==='Mein Drachenmantel')break;
      }
      await until(s=>{const h=current(s);return h?.costumes[h.currentCostume]?.name==='Mein Drachenmantel'},'authored costume active');
      await page.screenshot({path:path.join(output,'hero-preview.png')});
      await tap('Heldenwerkstatt zurück');await phase('Karte');
      const after=await until(s=>{const h=current(s);return h?.size<=31&&h.costumes[h.currentCostume]?.name==='Mein Drachenmantel'},'authored costume on actual map hero');
      for(const key of ['Ort','Besitz','Zug','Runde','Spieler','Honige','GeistArtAmOrt'])assert.deepEqual(after.vars[key],before.vars[key],key+' changed in workshop');
      await page.screenshot({path:path.join(output,'hero-map.png')});
      // Save and reopen through the native editor's File menu.
      await page.getByRole('button',{name:'File menu'}).click();
      const [download]=await Promise.all([page.waitForEvent('download',{timeout:120000}),page.getByText('Save to your computer',{exact:true}).click()]);
      const saved=path.join(output,'authored-hero.sb3');
      await download.saveAs(saved);
      const savedZip=await JSZip.loadAsync(fs.readFileSync(saved));
      const savedProject=JSON.parse(await savedZip.file('project.json').async('string'));
      const savedHero=savedProject.targets.find(t=>t.name===hero);
      assert(savedHero.costumes.some(c=>c.name==='Mein Drachenmantel'&&c.assetId!==oldAsset));
      assert(Object.values(savedHero.blocks).some(b=>(b.opcode==='looks_say'||b.opcode==='text')&&JSON.stringify(b).includes('Ich bin Fips, der Muffinritter!')));
      await page.getByRole('button',{name:'File menu'}).click();
      const [reopen]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);
      await reopen.setFiles(saved);
      // Tiles can still belong to the previous project while Scratch imports
      // thousands of assets. Wait for the native loader, then the actual saved
      // hero in the newly loaded VM, not merely an already attached tile.
      await page.locator('[class*="loader_background"]').waitFor({state:'hidden',timeout:loadTimeout});
      await tile(hero).waitFor({state:'attached',timeout:loadTimeout});
      await page.waitForFunction(()=> {
        const h=window.__editorProofVM?.runtime?.targets.find(t=>t.getName()==='08 Held Blau');
        return h?.getCostumes().some(c=>c.name==='Mein Drachenmantel');
      },null,{timeout:120000});
      await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click({timeout:120000,noWaitAfter:true});
      await phase('Modus');await tap('Zwei Spieler');await phase('Karte');
      await until(s=>current(s)?.costumes.some(c=>c.name==='Mein Drachenmantel'),'authored costume after actual reload');
      console.log('PASS actual Scratch GUI: native hero text edit, costume duplication, rename, drawing, stage test, map and save/reopen');
    }
    if(process.argv.includes('--duellcode')){
      await change('11 Duell Blau','control_repeat',2,3);
      const edited=await page.evaluate(()=>{
        const t=window.__editorProofVM.runtime.targets.find(t=>t.getName()==='11 Duell Blau');
        const bs=t.blocks._blocks,n=Object.values(bs).find(b=>b.opcode==='control_repeat');
        return Number(Object.values(bs[n.inputs.TIMES.block].fields)[0].value);
      });
      assert.equal(edited,3);await page.screenshot({path:path.join(output,'duell-code-edited.png')});
      console.log('PASS actual Scratch GUI: native duel loop edited');
      const target=project.targets.find(t=>t.name==='11 Duell Blau');
      const [bowId]=Object.entries(target.blocks).find(([,b])=>b.opcode==='procedures_call'&&b.mutation?.proccode==='Runenbogen %s dann %s');
      const bowBlock=page.locator('.blocklyBlockCanvas [data-id="'+bowId+'"]').first();
      await bowBlock.waitFor({state:'visible',timeout:30000});
      const field=bowBlock.locator('.blocklyEditableField').filter({hasText:/^1$/}).first();
      await field.scrollIntoViewIfNeeded();await field.click({timeout:15000});
      const input=page.locator('.blocklyHtmlInput').first();
      await input.fill('2');await input.press('Enter');
      const params=await page.evaluate(()=>{
        const t=window.__editorProofVM.runtime.targets.find(t=>t.getName()==='11 Duell Blau');
        const bs=t.blocks._blocks,n=Object.values(bs).find(b=>b.opcode==='procedures_call'&&b.mutation?.proccode==='Runenbogen %s dann %s');
        return Object.values(n.inputs).map(i=>Number(Object.values(bs[i.block].fields)[0].value));
      });
      assert.deepEqual(params,[2,1]);await page.screenshot({path:path.join(output,'runenbogen-edited.png')});
      console.log('PASS actual Scratch GUI: native two-direction spell parameter edited');

    }
    if(process.argv.includes('--magic')){
      await tap('08 Held Blau');await phase('Heldenwerkstatt');
      await tap('Heldenwerkstatt Ausrüstung');await phase('Ausruestung');

      await tap('Schild lernen');await phase('ZauberSchule');await tap('Zauber prüfen');
      await until(s=>s.vars.ZauberMeldung==='Prüfe Gefahr 2','wrong shield threshold');
      await change('09 Schild Blau','operator_gt',2,1);await tap('Zauber prüfen');
      await until(s=>Number(s.vars.Schutzmagie[0])===1,'real edited shield');
      await page.screenshot({path:path.join(output,'magic-shield.png')});
      await tap('Zauber zurück');await phase('Ausruestung');
      await tap('Stab lernen');await phase('ZauberSchule');await tap('Zauber prüfen');
      await until(s=>s.vars.ZauberMeldung==='Prüfe die Folge ab 2','wrong repeat');
      await change('10 Stab Blau','control_repeat',2,3);await tap('Zauber prüfen');
      await until(s=>Number(s.vars.Runenmagie[0])===1,'real edited staff');
      await page.screenshot({path:path.join(output,'magic-staff.png')});
      await tap('Zauber zurück');await phase('Ausruestung');
      await tap('Ausrüstung zurück');await phase('Heldenwerkstatt');await tap('Heldenwerkstatt zurück');await phase('Karte');
      console.log('PASS actual Scratch GUI: shield threshold and staff loop edit, failed and successful tests, learned abilities');
    }
    if(process.argv.includes('--guided')){
    await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
    await phase('Brief');await tap('Herausforderung beginnen');await phase('Muffins');
    for(let i=0;i<4;i++)for(let n=1;n<=3;n++){
      await tap('Korb '+n);
      await until(s=>Number(s.vars.Koerbe[n-1])===i+1,'muffin '+n);
    }
    await tap('Muffin prüfen');await phase('Feedback');await tap('Nächster Zug');await phase('Uebergabe');
    await tap('Übergabe');await phase('Karte');await tap('Passen');await phase('Uebergabe');await tap('Übergabe');await phase('Karte');
    await tap('Geistschmiede');await phase('Schmiede');await tap('Schmiede Beispiele');await phase('SchmiedeBeispiele');
    await tap('Schmiede Code');await phase('SchmiedeHallo');await tap('01 Hallo Blau');await phase('SchmiedeHallo');
    await tap('Geist Bewegung');await phase('SchmiedeBewegung');await tap('02 Bewegung Blau');
    await until(s=>Number(s.vars.GeistUebung)===1&&Number(s.vars.GeistUebungOK)===0,'initial movement failure');
    await change('02 Bewegung Blau','motion_changexby',40,80);await tap('02 Bewegung Blau');
    await until(s=>Number(s.vars.GeistUebungOK)===1&&s.targets.some(t=>t.name==='Geist Tanz'),'edited movement success');
    await tap('Geist Tanz');await phase('SchmiedeTanz');await tap('03 Tanz Blau');
    await until(s=>Number(s.vars.GeistUebung)===1&&Number(s.vars.GeistUebungOK)===0,'initial dance failure');
    await change('03 Tanz Blau','control_repeat',3,5);await tap('03 Tanz Blau');
    await until(s=>Number(s.vars.GeistUebungOK)===1&&s.targets.some(t=>t.name==='Geist Rechnen'),'edited dance success');
    await tap('Geist Rechnen');await phase('SchmiedeCode');await tap('Geist erzeugen');
    await until(s=>s.vars.GeistMeldung==='Mission: Ändere GeistArt auf 2 (Mal).','initial arithmetic failure');
    await change('04 Rechnen Blau','data_setvariableto',1,2,'GeistArt');
    await tap('Geist erzeugen');const probe=await phase('GeistProbe');
    assert.equal(Number(probe.vars.GeistArt),2);
    const correct=Number(probe.vars.GeistRichtig);
    await tap('Geist Antwort '+(correct%3+1));await until(s=>Number(s.vars.GeistTestFalsch)===1,'wrong choices rejected');
    await tap('Geist Antwort '+correct);await until(s=>Number(s.vars.GeistTestRichtig)===1,'correct choice recognized');
    await tap('Geist stationieren');await phase('GeistPlatz');
    await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
    await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.GeistArtAmOrt[2])===2,'stationed authored multiplication guard');
    await page.screenshot({path:path.join(output,'guided-stationed.png')});
    console.log('PASS actual Scratch GUI: capture, greeting, failed/successful movement and dance, arithmetic edit and stationing');
    }
  }
  if(!process.argv.includes('--heroes-only'))console.log('PASS official Scratch import, '+learnerNames.length+' inspected learner sprites, no overlapping native script stacks in '+audited.length+' targets'+(duelOnly||transportOnly||worksOnly?'':', native text literal edited in GUI'));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
