// Real official Scratch editor import, sprite navigation and a native block edit.
// No VM writes: project loading, sprite selection, text edit and clicks use the GUI.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const JSZip=require('jszip');
const file=path.resolve(__dirname,'..','Geistreiche.sb3');
const output=process.env.GUI_EVIDENCE||path.join(__dirname,'..','gui-evidence','editor');
const labels=['01 Hallo','02 Bewegung','03 Tanz','04 Rechnen','05 Frage','06 Logik'];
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
  console.log('SPRITE ORDER',JSON.stringify(names.slice(0,13)));
  assert.deepEqual(names.slice(0,12),['Blau','Rot'].flatMap(c=>labels.map(n=>n+' '+c)));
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
  for(const name of names.slice(0,12)){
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
  const others=process.argv.includes('--all-targets')?names.slice(12):names.slice(12,14);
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
  console.log('PASS official Scratch import, 12 editable sprites, no overlapping native script stacks in '+audited.length+' targets, native text literal edited in GUI');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});