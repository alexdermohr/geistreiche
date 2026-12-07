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
  const page=await browser.newPage({viewport:{width:1280,height:900},locale:'en-US',hasTouch:true});
  page.on('dialog',d=>d.accept());
  page.on('pageerror',e=>console.log('PAGE ERROR',String(e)));
  await page.goto('https://scratch.mit.edu/projects/editor/',{waitUntil:'domcontentloaded',timeout:60000});
  await page.getByRole('button',{name:'File menu'}).click();
  const [chooser]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);
  await chooser.setFiles(file);
  const tile=name=>page.locator('[class*="sprite-selector-item_sprite-name"]').and(page.getByText(name,{exact:true})).first();
  await tile('01 Hallo Blau').waitFor({state:'attached',timeout:120000});
  const names=await page.evaluate(()=>[...document.querySelectorAll('[class*="sprite-selector-item_sprite-name"]')].map(e=>e.textContent));
  console.log('SPRITE ORDER',JSON.stringify(names.slice(0,2*labels.length+1)));
  assert.deepEqual(names.slice(0,2*labels.length),['Blau','Rot'].flatMap(c=>labels.map(n=>n+' '+c)));
  const audited=[];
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
    audited.push(target.name);
  };
  await page.locator('[class*="stage-selector_stage-selector"]').first().click();
  await auditTarget(project.targets[0]);
  await page.screenshot({path:path.join(output,'stage-code.png')});
  const selected=[];
  for(const name of names.slice(0,2*labels.length)){
    const target=project.targets.find(t=>t.name===name);
    const root=Object.entries(target.blocks).find(([,b])=>b.opcode==='procedures_definition'&&b.x===24&&b.y===24)[0];
    const start=Date.now();
    await tile(name).click({timeout:30000});
    const block=page.locator('.blocklyBlockCanvas [data-id="'+root+'"]').first();
    await block.waitFor({state:'visible',timeout:30000});
    const bounds=await block.boundingBox();
    const viewport=await page.locator('.blocklySvg').first().boundingBox();
    console.log('EDITOR',name,JSON.stringify({elapsedMs:Date.now()-start,bounds,viewport}));
    assert(bounds&&viewport&&bounds.x>=viewport.x-2&&bounds.y>=viewport.y-2&&bounds.x+bounds.width<=viewport.x+viewport.width+2&&bounds.y+bounds.height<=viewport.y+viewport.height+2,'Main stack not in visible workspace: '+name);
    await auditTarget(target);
    selected.push(name);
    if(name.endsWith('Blau'))await page.screenshot({path:path.join(output,name.replaceAll(' ','-')+'.png')});
  }
  for(const [width,height] of [[1024,768],[820,1180]]){
    await page.setViewportSize({width,height});
    for(const name of names.slice(0,2*labels.length)){
      const target=project.targets.find(t=>t.name===name);
      const root=Object.entries(target.blocks).find(([,b])=>b.opcode==='procedures_definition'&&b.x===24&&b.y===24)[0];
      await tile(name).click({timeout:30000});
      const block=page.locator('.blocklyBlockCanvas [data-id="'+root+'"]').first();
      await block.waitFor({state:'visible',timeout:30000});
      const bounds=await block.boundingBox(), viewport=await page.locator('.blocklySvg').first().boundingBox();
      console.log('SMALL EDITOR',width,height,name,JSON.stringify({bounds,viewport}));
      assert(bounds&&viewport&&bounds.x>=viewport.x-2&&bounds.y>=viewport.y-2&&bounds.x+bounds.width<=viewport.x+viewport.width+2&&bounds.y+bounds.height<=viewport.y+viewport.height+2,'Main stack clipped: '+name+' '+width+'x'+height);
    }
  }
  await page.setViewportSize({width:1280,height:900});
  const others=process.argv.includes('--all-targets')?names.slice(2*labels.length):names.slice(2*labels.length,2*labels.length+2);
  for(const name of others){
    const target=project.targets.find(t=>t.name===name);
    await tile(name).click({timeout:30000});
    await auditTarget(target);
  }
  console.log('STACK AUDIT COUNT',audited.length);
  await tile('01 Hallo Blau').click();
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
  await page.screenshot({path:path.join(output,'edited-greeting.png')});
  if(process.argv.includes('--guided')){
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
        targets:vm.runtime.targets.filter(t=>!t.isStage&&t.visible).map(t=>({name:t.getName(),x:t.x,y:t.y}))};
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
      const field=block.locator('.blocklyEditableField').filter({hasText:new RegExp('^'+oldValue+'$')}).first();
      await field.click({timeout:15000});
      const input=page.locator('.blocklyHtmlInput').first();
      await input.fill(String(newValue));await input.press('Enter');
    };
    await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click();
    await phase('Modus');await tap('Zwei Spieler');await phase('Karte');
    await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
    await phase('Brief');await tap('Herausforderung beginnen');await phase('Muffins');
    for(let i=0;i<4;i++)for(let n=1;n<=3;n++){
      await tap('Korb '+n);
      await until(s=>Number(s.vars.Koerbe[n-1])===i+1,'muffin '+n);
    }
    await tap('Muffin prüfen');await phase('Feedback');await tap('Nächster Zug');await phase('Uebergabe');
    await tap('Übergabe');await phase('Karte');await tap('Passen');await phase('Uebergabe');await tap('Übergabe');await phase('Karte');
    await tap('Geistschmiede');await phase('Schmiede');await tap('01 Hallo Blau');await until(s=>Number(s.vars.GeistErweckt)===1,'awaken');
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
  console.log('PASS official Scratch import, 14 editable sprites, no overlapping native script stacks in '+audited.length+' targets, native text literal edited in GUI');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});