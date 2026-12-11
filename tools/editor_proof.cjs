// Real official Scratch editor import, sprite navigation and a native block edit.
// Native GUI interactions; castle and wordbridge proofs fixture only map positions and ownership.
const wordBridge=require('./wordbridge_test.cjs');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const JSZip=require('jszip');
const file=path.resolve(__dirname,'..','Geistreiche.sb3');
const output=process.env.GUI_EVIDENCE||path.join(__dirname,'..','gui-evidence','editor');
const labels=['01 Hallo','02 Bewegung','03 Tanz','04 Rechnen','05 Frage','06 Logik','07 Muster'];
(async()=>{
 const bytes=fs.readFileSync(file);
 const castleOnly=process.argv.includes('--burgsieg');
 if(castleOnly||process.argv.includes('--magie-ux'))console.log('SB3 SHA256',createHash('sha256').update(bytes).digest('hex'));
 const zip=await JSZip.loadAsync(bytes);
 const project=JSON.parse(await zip.file('project.json').async('string'));
 fs.mkdirSync(output,{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,headless:true,
   args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{
  if(castleOnly)console.log('CHROMIUM',browser.version());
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
  const workNames=['Blau','Rot'].flatMap(c=>['Mein Geist','Mein Schild','Mein Stab','Mein Werk'].map(n=>n+' '+c));
  const heroNames=['08 Held Blau','08 Held Rot'],magicNames=['09 Schild Blau','09 Schild Rot','10 Stab Blau','10 Stab Rot'];
  const duelNames=['11 Duell Blau','11 Duell Rot'],gooseNames=['12 Gans Blau','12 Gans Rot'];
  const expected=[...heroNames,...workNames,...['Blau','Rot'].flatMap(c=>labels.map(n=>n+' '+c)),...magicNames,...duelNames,...gooseNames];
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
    await page.locator('.blocklyBlockCanvas [data-id="'+roots[0].id+'"]').first().waitFor({state:'attached',timeout:target.isStage?120000:30000});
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
  if(!castleOnly&&!process.argv.includes('--heroes-only')&&!process.argv.includes('--author-only')&&!process.argv.includes('--onboarding')&&!process.argv.includes('--wordbridge')&&!process.argv.includes('--magie-ux')){
  if(!duelOnly){
  // The loaded sprite list does not guarantee that the large stage
  // workspace has finished rendering. Slow software WebGL in CI can
  // exceed the ordinary 30-second click limit during stage selection.
  // Keep the real click and verify every native root; never skip the audit.
  const stageSelectStart=Date.now();
  await page.locator('[class*="stage-selector_stage-selector"]').first().click({noWaitAfter:true,timeout:120000});
  await auditTarget(project.targets[0]);
  console.log('STAGE SELECTION AND AUDIT MS',Date.now()-stageSelectStart);
  await page.screenshot({path:path.join(output,'stage-code.png')});
  if(process.argv.includes('--stage-only')){console.log('PASS official editor: every stage script packed without overlaps');return;}}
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
  if(castleOnly||process.argv.includes('--guided')||process.argv.includes('--heroes')||process.argv.includes('--heroes-only')||process.argv.includes('--magic')||process.argv.includes('--duellcode')||gooseOnly||process.argv.includes('--author')||process.argv.includes('--onboarding')||process.argv.includes('--wordbridge')||process.argv.includes('--magie-ux')){
    // Except marked map position/ownership fixtures: only real flag, stage taps,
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
      return {scene:stage.getCostumes()[stage.currentCostume].name,vars:Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v.value])),
        targets:vm.runtime.targets.filter(t=>!t.isStage&&t.visible).map(t=>({name:t.getName()==='Burgrunen'?'Burgrune '+Object.values(t.variables).find(v=>v.name==='Runennummer')?.value:t.getName()==='Geist Antworten'?'Geist Antwort '+Object.values(t.variables).find(v=>v.name==='Antwortnr')?.value:t.getName()==='Blütenblätter'?'Blütenblatt '+Object.values(t.variables).find(v=>v.name==='Blattnr')?.value:t.getName()==='Wortduell Teile'?'Wortduell Teil '+Object.values(t.variables).find(v=>v.name==='Teilnr')?.value:t.getName(),x:t.x,y:t.y,size:t.size,currentCostume:t.currentCostume,speech:t.getCustomState('Scratch.looks')?.text||'',
          costumes:t.getCostumes().map(c=>({name:c.name,asset:c.assetId||c.md5||c.asset?.assetId}))}))};
    });
    const until=async(test,label)=>{
      let state;
      for(let i=0;i<200;i++){state=await observe();if(state&&test(state))return state;await sleep(100)}
      throw Error('Guided timeout '+label+' phase='+state?.vars.Phase+' action='+state?.vars.Aktion);
    };
    const phase=label=>until(s=>s.vars.Phase===label,label);
    const rawTap=async name=>{
      const state=await until(s=>s.targets.some(t=>t.name===name),'visible '+name);
      const t=state.targets.find(t=>t.name===name);
      const boxes=(await Promise.all((await page.locator('canvas').all()).map(c=>c.boundingBox()))).filter(x=>x&&x.width>=240&&x.height>=180&&Math.abs(x.width/x.height-4/3)<.03);
      assert(boxes.length,'No real Scratch stage canvas');
      const b=boxes.sort((a,b)=>b.width*b.height-a.width*a.height)[0];
      await page.touchscreen.tap(b.x+b.width*(240+t.x)/480,b.y+b.height*(180-t.y)/360);
      await sleep(250);
    };
    // The ordinary paths confirm the new native editing scenes through actual
    // stage taps. The authoring path really paints both heroes and edits jubel.
    let startPainted=false;
    const paintedHeroes=new Map(),jubelEdits=new Map();
    const heroState=(s,color)=>s.targets.find(t=>t.name==='08 Held '+color);
    // Read the actual Scratch renderer drawable, not only the selected
    // costume in the costume editor or an offstage original sprite.
    const renderedHero=async color=>page.evaluate(color=>{
      const rt=window.__editorProofVM.runtime,r=rt.renderer;
      const t=rt.targets.find(t=>t.isOriginal&&t.getName()==='08 Held '+color);
      const b=r.getBounds(t.drawableID),d=r._allDrawables[t.drawableID];
      return {asset:t.getCostumes()[t.currentCostume].assetId,x:t.x,y:t.y,size:t.size,
        visible:t.visible&&!!d?.getVisible(),bounds:{left:b.left,right:b.right,top:b.top,bottom:b.bottom},
        speech:t.getCustomState('Scratch.looks')?.text||''};
    },color);
    const assertRendered=async color=>{
      const h=await renderedHero(color),b=h.bounds;
      assert(h.visible&&b.right>b.left&&b.top>b.bottom,'Hero has a visible renderer drawable '+color);
      assert(b.left>=-241&&b.right<=241&&b.top<=181&&b.bottom>=-181,'Hero stays within the actual stage '+color);
      if(paintedHeroes.has(color))assert.equal(h.asset,paintedHeroes.get(color),'Actual rendered costume is the painted asset '+color);
      return h;
    };
    const gameMapEvidence=async label=>{
      const s=await until(s=>s.vars.Phase==='Karte'&&s.targets.some(t=>t.name==='Passen'),'real map '+label);
      for(const color of ['Blau',...(Number(s.vars.Hotseat)?['Rot']:[])]){
        const h=await assertRendered(color),side=color==='Blau'?0:1,site=Number(s.vars.Ort[side])-1;
        assert.equal(h.x,Number(s.vars.X[site])+(side===0?-19:19));
        assert.equal(h.y,Number(s.vars.Y[site])+14);
        assert.equal(h.size,31);
      }
      await page.screenshot({path:path.join(output,'live-map-'+label+'.png')});
      console.log('PASS actual map uses independently painted hero assets',label);
    };
    const paintStartHero=async color=>{
      const name='08 Held '+color;
      await tile(name).click({timeout:30000});
      await page.getByText(lang==='de'?'Kostüme':'Costumes',{exact:true}).first().click();
      const before=await until(s=>!!heroState(s,color)?.costumes.length,'native hero visible');
      const old=heroState(before,color),asset=old.costumes[old.currentCostume].asset;
      const brushLabel=lang==='de'?'Pinsel':'Brush';
      const brush=page.locator('[title="'+brushLabel+'"],[aria-label="'+brushLabel+'"],img[alt="'+brushLabel+'"]').filter({visible:true}).first();
      await brush.click({timeout:15000});
      const paint=page.locator('canvas[class*="paper-canvas"],[class*="paper-canvas"] canvas').first();
      const box=await paint.boundingBox({timeout:15000});assert(box&&box.width>100&&box.height>100);
      await page.mouse.move(box.x+box.width*.46,box.y+box.height*.48);
      await page.mouse.down();
      await page.mouse.move(box.x+box.width*.54,box.y+box.height*.54,{steps:10});
      await page.mouse.up();
      const changed=await until(s=>{const h=heroState(s,color);return h?.costumes[h.currentCostume]?.asset!==asset},'real native hero drawing '+color);
      const h=heroState(changed,color);
      paintedHeroes.set(color,h.costumes[h.currentCostume].asset);
      await page.screenshot({path:path.join(output,'start-hero-painted-'+color+'.png')});
      const codeTab=page.getByText(/^(Code|Skripte|Programmieren)$/).filter({visible:true}).first();
      await codeTab.click({timeout:15000});
    };
    const finishHeroStart=async()=>{
      const initial=await phase('Heldenstart'),sides=Number(initial.vars.Hotseat)?['Blau','Rot']:['Blau'];
      for(const [i,color] of sides.entries()){
        const state=await until(s=>s.vars.Phase==='Heldenstart'&&Number(s.vars.Spieler)===i+1&&s.targets.some(t=>t.name==='Heldenstart fertig')&&heroState(s,color),'initial hero '+color);
        assert.equal(Number(state.vars.Zug),1);assert.equal(Number(state.vars.Runde),1);
        assert(!state.targets.some(t=>t.name==='Passen'||t.name.startsWith('Ort ')));
        if(!startPainted&&(process.argv.includes('--author')||process.argv.includes('--onboarding')))await paintStartHero(color);
        await rawTap('Heldenstart fertig');
      }
      const map=await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.Spieler)===1&&s.targets.some(t=>t.name==='Passen'),'start map after hero creation');
      if(!startPainted){
        for(const [color,asset] of paintedHeroes){const h=heroState(map,color);assert.equal(h?.costumes[h.currentCostume].asset,asset,'painted hero appears on map '+color)}
        startPainted=true;
        if(paintedHeroes.size)await gameMapEvidence('initial');
      }
    };
    const editFirstJubel=async()=>{
      const first=await phase('Jubelwerkstatt'),color=Number(first.vars.Spieler)===1?'Blau':'Rot',name='08 Held '+color;
      await tile(name).click();
      const t=project.targets.find(x=>x.name===name);
      const def=Object.values(t.blocks).find(b=>b.opcode==='procedures_definition'&&t.blocks[b.inputs.custom_block[1]].mutation.proccode==='Mein Jubel');
      assert(def);
      const field=page.locator('.blocklyBlockCanvas [data-id="'+def.next+'"] .blocklyEditableField').first();
      await field.waitFor({state:'visible',timeout:30000});await field.click();
      const input=page.locator('.blocklyHtmlInput').first();
      const message=color+' jubelt!',delta=color==='Blau'?28:24;
      await input.fill(message);await input.press('Enter');
      // Change an actual motion-block input as well as the speech. Its
      // final position (delta minus the original 16) must remain visible.
      const hop=t.blocks[def.next].next;
      assert.equal(t.blocks[hop].opcode,'motion_changeyby');
      const hopField=page.locator('.blocklyBlockCanvas [data-id="'+hop+'"] .blocklyEditableField').first();
      await hopField.click({timeout:15000});
      await input.fill(String(delta));await input.press('Enter');
      await rawTap('Jubelwerkstatt testen');
      await until(s=>heroState(s,color)?.speech===message&&heroState(s,color)?.y===-6+delta-16,'native edited speech and motion executed');
      await assertRendered(color);
      await page.screenshot({path:path.join(output,'first-jubel-edited-'+color+'.png')});
      jubelEdits.set(color,{message,delta});
    };
    const tap=async name=>{
      if(name==='Nächster Zug'){
        const s=await until(s=>s.vars.Phase==='Feedback'&&s.targets.some(t=>t.name==='Nächster Zug'||t.name==='Jubel gestalten'),'capture feedback control');
        if(s.targets.some(t=>t.name==='Jubel gestalten')){
          await rawTap('Jubel gestalten');await phase('Jubelwerkstatt');
          const color=Number(s.vars.Spieler)===1?'Blau':'Rot';
          if(!jubelEdits.has(color)&&(process.argv.includes('--author')||process.argv.includes('--onboarding')))await editFirstJubel();
          await rawTap('Jubelwerkstatt fertig');return;
        }
      }
      await rawTap(name);
      if(name==='Zwei Spieler'||/^Gegner (leicht|normal|schwer|verhext)$/.test(name))await finishHeroStart();
    };
    const liveJubelEvidence=async color=>{
      const edit=jubelEdits.get(color);assert(edit,'No native jubel edit for '+color);
      const s=await until(s=>s.vars.Phase==='Feedback'&&Number(s.vars.Richtig)===1&&heroState(s,color)?.speech===edit.message&&heroState(s,color)?.y===42+edit.delta-16,'automatic edited jubel after a real capture '+color);
      assert(s.targets.some(t=>t.name==='Nächster Zug')&&!s.targets.some(t=>t.name==='Jubel gestalten'));
      const h=await assertRendered(color);assert.equal(h.size,100);
      assert.equal(h.speech,edit.message);
      await page.screenshot({path:path.join(output,'live-capture-jubel-'+color+'.png')});
      console.log('PASS automatic jubel on real conquest',color,JSON.stringify({asset:h.asset,message:h.speech,y:h.y,size:h.size}));
    };
    const captureQuiz=async site=>{
      await tap(project.targets.find(t=>t.name.startsWith('Ort '+site+' ')).name);
      const task=await phase('Aufgabe'),side=Number(task.vars.Spieler);
      await tap('Antwort '+Number(task.vars.Loesung[Number(task.vars.Aufgabe)-1]));
      await until(s=>s.vars.Phase==='Feedback'&&Number(s.vars.Besitz[site-1])===side&&Number(s.vars.Richtig)===1,'real quiz conquest '+site);
    };
    const handoff=async()=>{await phase('Uebergabe');await tap('Übergabe');await phase('Karte')};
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
    await phase('Modus');
    if(castleOnly){
      const cross=[0x00b,0x017,0x026,0x059,0x0ba,0x134,0x0c8,0x1d0,0x1a0];
      const position=async (blue,red,owned,side)=>{
        await page.evaluate(({blue,red,owned,side})=>{
          const stage=window.__editorProofVM.runtime.getTargetForStage();
          const vars=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
          vars.Ort.value=[blue,red];
          vars.Besitz.value[owned-1]=side;
        },{blue,red,owned,side});
        await tap('Geistschmiede');await phase('Schmiede');
        await tap('Schmiede zurück');await phase('Karte');
      };
      for(const [mode,side] of [['solo',1],['hotseat',1],['hotseat',2]]){
        await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click();
        await phase('Modus');
        if(mode==='solo'){
          await tap('Einzelspieler');await phase('Gegnerwahl');await tap('Gegner normal');
        }else await tap('Zwei Spieler');
        await phase('Karte');
        if(side===2){await tap('Passen');await handoff()}
        if(side===1)await position(9,4,9,1);
        else await position(9,4,4,2);
        const castle=3-side,label=mode+'-'+side;
        const name=project.targets.find(t=>t.name.startsWith('Ort '+castle+' ')).name;
        await tap(name);
        const sealed=await until(s=>s.vars.Phase==='Burgsiegel'&&s.targets.filter(t=>/^Burgrune /.test(t.name)).length===9,'all runes appear');
        assert.equal(sealed.scene,mode==='solo'?'Fluchwerk Krawallkamm':'Runensiegel '+sealed.vars.Namen[castle-1]);
        const start=Number(sealed.vars.BurgRunen),turn=sealed.vars.Zug;
        const untouched=s=>{
          assert.deepEqual(s.vars.Besitz,sealed.vars.Besitz);
          assert.deepEqual(s.vars.Ort,sealed.vars.Ort);
          assert.equal(s.vars.Zug,turn);
          assert.equal(Number(s.vars.Sieg),0);
        };
        assert(start>0);
        await page.screenshot({path:path.join(output,label+'-runensiegel.png')});
        await tap('Runensiegel Tipp');untouched(await until(s=>Number(s.vars.BurgTipp)===1,'optional hint'));
        await tap('Burgrune 1');
        untouched(await until(s=>Number(s.vars.BurgRunen)===(start^cross[0]),'real cross toggle'));
        await tap('Runensiegel Reset');
        untouched(await until(s=>Number(s.vars.BurgRunen)===start,'reset to same start'));
        const plan=Array.from({length:511},(_,i)=>i+1).find(mask=>cross.reduce((result,c,i)=>mask&(1<<i)?result^c:result,0)===start);
        assert(plan);
        let remaining=start;
        for(let i=0;i<9;i++){
          if(!(plan&(1<<i)))continue;
          untouched(await phase('Burgsiegel'));
          await tap('Burgrune '+(i+1));
          remaining^=cross[i];
          if(remaining)untouched(await until(s=>Number(s.vars.BurgRunen)===remaining,'partial seal'));
        }
        const victor=side===1?'08 Held Blau':'08 Held Rot';
        const end=await until(s=>s.vars.Phase==='Ende'&&s.targets.some(t=>t.name===victor),'real castle capture');
        assert.equal(Number(end.vars.BurgRunen),0);
        assert.equal(Number(end.vars.Besitz[castle-1]),side);
        assert.equal(Number(end.vars.Ort[side-1]),castle);
        assert.equal(Number(end.vars.Sieg),side);
        assert.equal(end.scene,mode==='solo'?'Ende Antibald 1':'Ende '+side);
        await page.screenshot({path:path.join(output,label+'-heldensieg.png')});
        console.log('PASS official Scratch touch castle capture',label,start,plan,end.scene);
      }
      return;
    }
    if(process.argv.includes('--magie-ux')){
      // Import the unchanged artifact. Only scenario positions/ownership of
      // the starting site and the pupil's already-written native code are
      // fixtures. Every game action is a real touchscreen interaction.
      const site=n=>project.targets.find(t=>t.name.startsWith('Ort '+n+' ')).name;
      const shot=async n=>page.screenshot({path:path.join(output,'magie-ux-'+n+'.png')});
      const snap=s=>JSON.stringify([s.vars.Ort,s.vars.Besitz,s.vars.Zug,s.vars.Runde,s.vars.Versuche]);
      const costume=(s,name)=>{const t=s.targets.find(x=>x.name===name);return t?.costumes[t.currentCostume]?.name};
      const frontier=async(owned)=>{
        await page.evaluate(owned=>{
          const stage=window.__editorProofVM.runtime.getTargetForStage();
          const vars=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
          vars.Ort.value=[owned,2];vars.Besitz.value[owned-1]=1;
        },owned);
        await rawTap('Geistschmiede');await phase('Schmiede');
        await rawTap('Schmiede zurück');await phase('Karte');
      };
      const start=async()=>{
        await tap('Einzelspieler');await phase('Gegnerwahl');await tap('Gegner verhext');
        await phase('Karte');
      };
      const fixtureStaff=()=>page.evaluate(()=>{
        const t=window.__editorProofVM.runtime.targets.find(t=>t.isOriginal&&t.getName()==='Mein Stab Blau');
        const bs=t.blocks._blocks;
        const def=n=>Object.values(bs).find(b=>b.opcode==='procedures_definition'&&bs[b.inputs.custom_block.block].mutation.proccode===n);
        let serial=0;
        const node=(opcode,fields={},inputs={},mutation,shadow=false)=>{
          const id='magic-ux-fixture-'+(++serial);
          const b={id,opcode,fields,inputs,next:null,parent:null,topLevel:false,shadow};
          if(mutation)b.mutation=mutation;
          t.blocks.createBlock(b);
          for(const i of Object.values(inputs))if(i.block)bs[i.block].parent=id;
          return id;
        };
        const field=(name,value)=>({[name]:{name,value:String(value)}});
        const input=(name,block,shadow=null)=>({name,block,shadow});
        const root=def('Mein Stab %s');
        if(root.next)throw Error('staff should start blank');
        const proto=bs[def('Rune %s').inputs.custom_block.block],argId=JSON.parse(proto.mutation.argumentids)[0];
        let last=root;
        for(const offset of [2,4,6]){
          const a=node('argument_reporter_string_number',field('VALUE','Start'));
          const n=node('math_number',field('NUM',offset),{},undefined,true);
          const add=node('operator_add',{}, {NUM1:input('NUM1',a),NUM2:input('NUM2',n,n)});
          const id=node('procedures_call',{}, {[argId]:input(argId,add)}, {tagName:'mutation',children:[],proccode:'Rune %s',argumentids:proto.mutation.argumentids,warp:proto.mutation.warp});
          last.next=id;bs[id].parent=last.id;last=bs[id];
        }
        t.blocks.resetCache();
      });
      const flash=async n=>{
        const s=await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.MagieMeldung)===3&&costume(s,'Zauberlicht am Ziel')==='Weg geöffnet'&&costume(s,'Kartenhinweis')==='MagieErfolg','visible live spell at destination');
        const f=s.targets.find(x=>x.name==='Zauberlicht am Ziel');
        assert.equal(f.x,Number(s.vars.X[n-1]));assert.equal(f.y,Number(s.vars.Y[n-1]));
        assert.equal(Number(s.vars.Besitz[n-1]),2,'access is not conquest');
        const rendered=await page.evaluate(()=>{
          const rt=window.__editorProofVM.runtime,t=rt.targets.find(x=>x.getName()==='Zauberlicht am Ziel');
          const bounds=rt.renderer.getBounds(t.drawableID);
          return {visible:t.visible&&!!rt.renderer._allDrawables[t.drawableID]?.getVisible(),width:bounds.right-bounds.left,height:bounds.top-bounds.bottom};
        });
        assert(rendered.visible&&rendered.width>0&&rendered.height>0,'actual renderer draws flash');
        await shot('03-live-spell-'+n);
      };
      await start();await frontier(17);
      const locked=await until(s=>costume(s,site(13))==='2_3E','purple lock on Nordwacht');
      const before=snap(locked);await shot('01-locked');
      await rawTap(site(13));await phase('MagieSchmiede');
      await rawTap('Magie Stab bauen');await phase('WerkStab');await shot('02-staff-recipe');
      await rawTap('Werk einsetzen');const bad=await until(s=>Number(s.vars.WerkMeldung)===15,'blank staff rejected');
      assert.equal(snap(bad),before);assert.equal(Number(bad.vars.Ausgeruestet[0]),0);
      await fixtureStaff();
      await rawTap('Werk testen');await until(s=>Number(s.vars.WerkMeldung)===14,'native staff test');
      await rawTap('Werk einsetzen');
      const ready=await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.Ausgeruestet[0])===3&&/^2_[12]E$/.test(costume(s,site(13)))&&costume(s,'Kartenhinweis')==='MagieBereit','map shows accessible cursed target');
      assert.equal(snap(ready),before);await shot('02b-ready');
      await rawTap(site(13));await flash(13);
      const task=await until(s=>s.vars.Phase==='Aufgabe'&&costume(s,'Reparaturauftrag')==='Befreien','repair task announces its purpose');
      assert.equal(Number(task.vars.Aufgabe),163);
      assert.equal(Number(task.vars.Besitz[12]),2);
      assert(!task.targets.some(t=>t.name==='Zauberlicht am Ziel'));
      assert.deepEqual(task.vars.Folge.map(Number),[15,17,19]);
      await shot('04-repair');
      await rawTap('Stab im Rätsel');
      const freed=await until(s=>s.vars.Phase==='Feedback'&&s.vars.WeltWandel==='Begeistert'&&Number(s.vars.Besitz[12])===1&&costume(s,'Weltwandel')==='VBegeistert','real capture and world feedback');
      assert.equal(Number(freed.vars.Ort[0]),13);assert.deepEqual(freed.vars.Folge.map(Number),[8,10,12]);
      await shot('05-begeistert');
      await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click();await phase('Modus');
      await start();await frontier(9);
      await rawTap(site(2));await phase('MagieSchmiede');
      await rawTap('Magie Stab bauen');await phase('WerkStab');
      await rawTap('Werk einsetzen');
      await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.Ausgeruestet[0])===3,'staff re-equipped');
      await rawTap(site(2));await flash(2);
      await until(s=>s.vars.Phase==='DuellPlan'&&s.targets.some(t=>t.name==='Duell Stab'),'cast button visible in castle duel');
      await shot('06-duel-rune-button');
      await rawTap('Duell Stab');await until(s=>Number(s.vars.DuellZauberWahl)===3&&costume(s,'Duell Zauberwahl')==='V3','choose rune direction');
      await shot('07-duel-direction');
      await rawTap('Duell Richtung 2');
      await until(s=>Number(s.vars.DuellPlanZauber)===1&&Number(s.vars.DuellZauberWahl)===0,'real direction adds a spell command');
      console.log('PASS official German editor: lock, blank staff rejected, native staff test and equip, accessible dark target, rendered live spell at destination, separate repair and actual Nordwacht conquest, castle access and rune-direction command');
      return;
    }
    if(process.argv.includes('--wordbridge')){
      const shot=async n=>page.screenshot({path:path.join(output,'wordbridge-'+n+'.png')});
      const site=n=>project.targets.find(t=>t.name.startsWith('Ort '+n+' ')).name;
      const snapshot=s=>JSON.stringify([s.vars.Ort,s.vars.Besitz,s.vars.Zug,s.vars.Runde,s.vars.Versuche]);
      await tap('Einzelspieler');await phase('Gegnerwahl');await tap('Gegner verhext');
      const map=await phase('Karte');const before=snapshot(map);
      await rawTap(site(4));const guide=await phase('MagieSchmiede');assert.equal(snapshot(guide),before);
      await shot('01-forge-choice');
      await rawTap('Magie Stab bauen');await phase('WerkStab');await shot('02-staff-recipe');
      await rawTap('Werk zurück');await phase('MagieSchmiede');
      await rawTap('Magie Schild bauen');await phase('WerkSchild');await shot('03-shield-recipe');
      await rawTap('Werk einsetzen');await until(s=>Number(s.vars.WerkMeldung)===5,'blank shield cannot equip');
      assert.equal(snapshot(await observe()),before);await shot('04-shield-feedback');
      await rawTap('Werk zurück');await phase('MagieSchmiede');await rawTap('Schmiede zurück');
      assert.equal(snapshot(await phase('Karte')),before);
      console.log('PASS official editor: cursed map touch, direct shield/staff choice, blank shield rejection and unchanged return');
      await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click();await phase('Modus');
      await tap('Einzelspieler');await phase('Gegnerwahl');await tap('Gegner leicht');await phase('Karte');
      // Position fixture only, identical to the native-VM world-duel scenario.
      // All subsequent legal/illegal picks, enemy moves, scoring and end are real GUI/native runtime.
      await page.evaluate(()=>{
        const v=Object.fromEntries(Object.values(window.__editorProofVM.runtime.getTargetForStage().variables).map(v=>[v.name,v]));
        v.Ort.value=[6,4];v.Besitz.value=[1,2,...Array(28).fill(0)];v.Besitz.value[5]=1;v.Besitz.value[3]=2;
      });
      await rawTap('Geistschmiede');await phase('Schmiede');await rawTap('Schmiede zurück');const encounter=await phase('Karte');
      await rawTap(site(4));await phase('WortDuell');
      const ready=await until(s=>s.targets.filter(t=>/^Wortduell Teil \d+$/.test(t.name)).length===15,'fifteen visible word tiles');
      assert(ready.scene.startsWith('Wortbrücke '));await shot('05-board');
      const tileName=i=>'Wortduell Teil '+i;
      await rawTap(tileName(1));await until(s=>Number(s.vars.WortWahl)===1,'first tile selected');
      await shot('06-selected');await rawTap(tileName(15));
      const bad=await until(s=>Number(s.vars.MiniMeldung)===3,'reject nonadjacent pair');
      assert.equal(Number(bad.vars.MiniZuege),0);assert.equal(Number(bad.vars.WortAngriff),0);assert.equal(Number(bad.vars.WortAbwehr),0);
      await shot('07-illegal');await rawTap(tileName(1));await until(s=>Number(s.vars.WortWahl)===0,'cancel selection');
      let n=0;
      for(;;){
        const s=await until(s=>Number(s.vars.MiniEnde)===1||Number(s.vars.MiniAmZug)===1,'human turn or end');
        if(Number(s.vars.MiniEnde))break;
        const z={a:Number(s.vars.DuellAngreifer),side:1,r:Number(s.vars.MiniRunde),...wordBridge.state(k=>s.vars[k])};
        const ms=wordBridge.legal(z);assert(ms.length);
        const m=ms.slice().sort((x,y)=>wordBridge.actionValue(z,y)-wordBridge.actionValue(z,x))[0];
        const [i,j]=wordBridge.edges[m-1];const exp=wordBridge.transition(z,m);
        await rawTap(tileName(i));await until(s=>Number(s.vars.WortWahl)===i,'first word half');
        await rawTap(tileName(j));
        await until(s=>Number(s.vars.WortAngriff)===exp.wa,'real blue ownership after pair');
        n++;assert(n<=7);await shot('08-turn-'+n);
      }
      const end=await observe();assert.equal(end.vars.Besitz.map(Number).join(','),encounter.vars.Besitz.map(Number).join(','));
      assert(Number(end.vars.MiniZuege)>=n);assert(Number(end.vars.WortAbwehr)>0,'Antibald made an actual word move');
      await shot('09-end');await rawTap('Ortskampf weiter');
      await until(s=>s.vars.Phase!=='WortDuell','native continuation');
      console.log('PASS official editor: real touch selection/rejection/cancel, '+n+' human word moves, Antibald reply and native result');
      return;
    }
    if(process.argv.includes('--onboarding')){
      const restart=async()=>{
        await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click();
        await until(s=>s.vars.Phase==='Modus'&&s.targets.some(t=>t.name==='Einzelspieler'),'fresh start');
      };
      const snapshot=async n=>page.screenshot({path:path.join(output,'onboarding-'+n+'.png')});
      const hint=async label=>until(s=>s.targets.some(t=>t.name==='Kartenhinweis'&&t.costumes[t.currentCostume]?.name===label),'map hint '+label);
      const marks=async()=>{
        const s=await hint('Weg'),origin=Number(s.vars.Startort),actor=Number(s.vars.Spieler);
        for(let i=1;i<=30;i++){
          const parent=Number(s.vars.Eltern[i-1]),owner=Number(s.vars.Besitz[i-1]);
          const reach=parent>0&&i!==origin?(parent===origin?1:2):0;
          const t=s.targets.find(t=>t.name.startsWith('Ort '+i+' '));
          assert.equal(t?.costumes[t.currentCostume]?.name,owner+'_'+reach);
        }
      };
      assert(!project.targets.some(t=>t.name==='Schulmission'));assert(!Object.values(project.targets[0].variables).some(v=>v[0]==='Schulmission'));
      await snapshot('01-start');
      await tap('Einzelspieler');await phase('Gegnerwahl');
      const story=await page.evaluate(()=>{
        const t=window.__editorProofVM.runtime.getTargetForStage(),c=t.getCostumes()[t.currentCostume];
        return [...new DOMParser().parseFromString(new TextDecoder().decode(c.asset.data),'image/svg+xml').querySelectorAll('text')].map(e=>e.textContent).join(' ');
      });
      assert(story.includes('stinkwütend')&&story.includes('wie groß drölf eigentlich ist')&&story.includes('Spur der Entgeisterung'));
      assert(!story.includes('wie groß Drölf'));
      await snapshot('02-antibald');
      await tap('Gegner leicht');await phase('Karte');await marks();await snapshot('03-map');
      // Touch a real petal and check that help takes the feedback slot.
      await tap('Blütenblatt 0');await hint('Blume');await snapshot('04-flower');
      await tap('Karte neu');await hint('Weg');
      const flowerWord=async word=>{
        for(const letter of word){
          const s=await phase('Karte'),i=s.vars.BlumenBuchstaben[Number(s.vars.BlumenNr)-1].indexOf(letter);
          assert(i>=0,letter);
          await rawTap('Blütenblatt '+i);
          await until(v=>v.vars.Wort===s.vars.Wort+letter,'actual letter '+letter);
        }
        await rawTap('Karte prüfen');
      };
      await flowerWord('KARTE');
      await until(s=>s.vars.Funde1.includes('KARTE')&&s.targets.some(t=>t.name==='Wortsammlung'&&t.costumes[t.currentCostume]?.name==='F1'),'one actual honey');
      await snapshot('04a-honey');
      await rawTap('Wortsammlung');await phase('Wortsammlung');
      await until(s=>s.vars['Gefundene Wörter'].includes('KARTE'),'actual filtered word list');
      await page.getByText('KARTE',{exact:true}).filter({visible:true}).first().waitFor({state:'visible',timeout:15000});
      await snapshot('04b-word-collection');
      await rawTap('Wortsammlung zurück');await phase('Karte');
      await flowerWord('KARTE');
      await until(s=>s.vars.Wortmeldung==='Schon gefunden'&&s.vars.Funde1.length===1,'duplicate gives no honey');
      await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
      await phase('Muffins');
      assert.equal((await observe()).vars.Funde1.length,1);
      await tap('Muffin Tipp');
      await until(s=>s.vars.Hinweis!==''&&Number(s.vars.LernHilfen[Number(s.vars.Aufgabe)-1])===1,'free hint without words');
      await snapshot('06a-free-hint');
      await snapshot('06-task');
      for(let i=0;i<4;i++)for(let n=1;n<=3;n++){
        await tap('Korb '+n);
        await until(s=>Number(s.vars.Koerbe[n-1])===i+1,'muffin '+n);
      }
      await tap('Muffin prüfen');
      await until(s=>s.vars.Phase==='Feedback'&&Number(s.vars.Besitz[2])===1,'first capture');
      await snapshot('07-captured');
      await tap('Nächster Zug');await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.Spieler)===1&&Number(s.vars.Runde)===2,'first opponent turn');
      await hint('Wache');
      await gameMapEvidence('solo-after-first-capture');
      await captureQuiz(5);await liveJubelEvidence('Blau');
      await tap('Nächster Zug');await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.Spieler)===1&&Number(s.vars.Runde)===3,'second opponent turn');
      await gameMapEvidence('solo-after-replayed-jubel');
      await restart();await tap('Zwei Spieler');await phase('Karte');await marks();
      assert.equal(Number((await observe()).vars.Hotseat),1);await snapshot('09-hotseat');
      const site=n=>project.targets.find(t=>t.name.startsWith('Ort '+n+' ')).name;
      const openBoots=async()=>{
        await tap('Geistschmiede');await phase('Schmiede');await tap('Werk Stiefel');await phase('WerkStiefel');
      };
      const leaveBoots=async()=>{
        await tap('Werk zurück');await phase('Schmiede');await tap('Schmiede zurück');await phase('Karte');
      };
      const gearIs=(s,label)=>s.targets.some(t=>t.name==='Eigene Ausrüstung'&&t.costumes[t.currentCostume]?.name===label);
      await openBoots();await tap('Stiefel anlegen');
      await until(s=>gearIs(s,'Stiefel')&&s.targets.some(t=>t.name==='Stiefel ablegen'),'actual blue boots');
      await snapshot('09a-boots');await leaveBoots();
      const beforeBootClick=await phase('Karte');
      await tap(site(11));
      const blockedBoot=await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.Aktion)===111,'blocked neutral intermediate');
      assert.deepEqual(blockedBoot.vars.Zug,beforeBootClick.vars.Zug);
      assert.deepEqual(blockedBoot.vars.Ort,beforeBootClick.vars.Ort);await hint('ZuWeit');
      await tap(site(3));await phase('Muffins');
      for(let i=0;i<4;i++)for(let n=1;n<=3;n++){
        await tap('Korb '+n);await until(s=>Number(s.vars.Koerbe[n-1])===i+1,'hotseat muffin '+n);
      }
      await tap('Muffin prüfen');await phase('Feedback');
      await until(s=>s.targets.some(t=>t.name==='Nächster Zug')&&s.targets.some(t=>t.name==='Jubel gestalten'),'optional first jubel');
      await rawTap('Nächster Zug');await handoff();assert.equal(Number((await observe()).vars.JubelBereit[0]),0);
      await openBoots();await tap('Stiefel anlegen');
      await until(s=>gearIs(s,'Stiefel')&&s.vars.Ausgeruestet.map(Number).join(',')==='4,4','actual red boots');
      await tap('Stiefel ablegen');await until(s=>gearIs(s,'Ohne Ausrüstung'),'red removes boots');
      await leaveBoots();await tap('Passen');await handoff();
      await captureQuiz(5);await tap('Nächster Zug');await handoff();
      await tap('Passen');await handoff();
      await tap(site(1));await handoff();
      await tap('Passen');await handoff();
      const bootMark=await until(s=>s.targets.some(t=>t.name===site(17)&&t.costumes[t.currentCostume]?.name==='0_2'),'multi-edge boot marker');
      assert.equal(Number(bootMark.vars.Ort[0]),1);await snapshot('09b-boots-map');
      await tap(site(17));
      const bootTask=await until(s=>['Aufgabe','Logical'].includes(s.vars.Phase),'task after three-edge boot route');
      assert.deepEqual(bootTask.vars.Route.map(Number),[17,5,3]);
      assert.deepEqual(bootTask.vars.Besitz,bootMark.vars.Besitz);
      await restart();await tap('Einzelspieler');await phase('Gegnerwahl');
      const menu=await until(s=>s.targets.filter(t=>/^Gegner (leicht|normal|schwer|verhext)$/.test(t.name)).length===4,'four real difficulty buttons');
      await snapshot('10-four-difficulties');
      await rawTap('Gegner verhext');
      await until(s=>s.vars.Phase==='Heldenstart'&&s.scene==='Heldenstart Verhext'&&s.targets.some(t=>t.name==='Heldenstart fertig'),'native hard-mode instructions');
      await snapshot('11-verhext-intro');await finishHeroStart();
      const cursed=await hint('MagieWerk');
      assert.equal(Number(cursed.vars.GegnerStufe),4);assert.equal(Number(cursed.vars.Rot),15);assert.equal(Number(cursed.vars.Blau),0);
      assert.deepEqual(cursed.vars.Besitz.slice(0,2).map(Number),[1,2]);
      assert.equal(cursed.vars.Besitz.slice(2).filter(n=>Number(n)===0).length,13);
      assert(cursed.targets.some(t=>t.name===site(4)&&t.costumes[t.currentCostume]?.name==='2_3E'));
      await snapshot('12-verhext-world');
      const beforeWard=JSON.stringify([cursed.vars.Ort,cursed.vars.Besitz,cursed.vars.Zug,cursed.vars.Versuche]);
      await tap(project.targets.find(t=>t.name.startsWith('Ort 4 ')).name);
      const blocked=await until(s=>s.vars.Phase==='MagieSchmiede'&&Number(s.vars.MagieMeldung)===1,'direct entry from first cursed route');
      assert.equal(JSON.stringify([blocked.vars.Ort,blocked.vars.Besitz,blocked.vars.Zug,blocked.vars.Versuche]),beforeWard);
      await snapshot('12a-verhext-guided-forge');
      await tap('Magie Stab bauen');await phase('WerkStab');await snapshot('12b-verhext-staff-recipe');
      await tap('Werk zurück');await phase('MagieSchmiede');
      await tap('Magie Schild bauen');await phase('WerkSchild');
      await until(s=>s.scene==='WerkSchild'&&s.targets.some(t=>t.name==='Werk-Hilfe 2'&&t.costumes[t.currentCostume]?.name==='V0'),'immediate shield recipe');
      await snapshot('13-verhext-shield-recipe');
      await tap('Werk einsetzen');await until(s=>Number(s.vars.WerkMeldung)===5&&s.targets.some(t=>t.name==='Werk-Rückmeldung'&&t.costumes[t.currentCostume]?.name==='V5:1'),'blank shield names the concrete first failed input');
      await snapshot('13-verhext-shield-feedback');
      await tap('Werk zurück');await phase('MagieSchmiede');await tap('Schmiede zurück');await phase('Karte');await hint('MagieWerk');
      assert.equal(Number((await observe()).vars.Zug),1);
      console.log('PASS actual Scratch GUI: solo, unchanged story, first map, flower hint, direct task, capture, Antibald turn, hotseat, Verhext briefing, red world and blank shield rejection');
      return;
    }
    await tap('Zwei Spieler');await phase('Karte');
    if(process.argv.includes('--author')){
      assert.equal(lang,'en','Authoring proof currently uses English editor controls');
      // Entirely native authoring from the blank work frame. No VM writes,
      // no test fixture replacing code or coordinates: real stage, paint,
      // block palette, drag/drop, editable field inputs and native save.
      await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
      await phase('Muffins');
      for(let i=0;i<4;i++)for(let n=1;n<=3;n++){
        await tap('Korb '+n);
        await until(s=>Number(s.vars.Koerbe[n-1])===i+1,'muffin '+n);
      }
      await tap('Muffin prüfen');await phase('Feedback');await tap('Nächster Zug');await handoff();
      await gameMapEvidence('hotseat-blue-first');
      // Red's first site and separate native edit. Both later conquests
      // occur naturally on the existing map, with no fixture writes.
      await captureQuiz(10);await tap('Nächster Zug');await handoff();
      await gameMapEvidence('hotseat-red-first');
      await captureQuiz(5);await liveJubelEvidence('Blau');await tap('Nächster Zug');await handoff();
      await gameMapEvidence('hotseat-blue-replayed');
      await tap(project.targets.find(t=>t.name.startsWith('Ort 8 ')).name);await phase('Gans');
      for(const [name,x,y] of [['Norden',0,0],['Osten',1,0],['Osten',2,0],['Osten',3,0],['Osten',4,0],['Süden',4,1]]){
        await tap('Gans '+name);
        await until(s=>Number(s.vars.GansX)===x&&Number(s.vars.GansY)===y,'actual red goose step '+x+','+y);
      }
      await tap('Gans prüfen');await until(s=>s.vars.Phase==='Feedback'&&Number(s.vars.Besitz[7])===2,'red second actual conquest');
      await liveJubelEvidence('Rot');await tap('Nächster Zug');await handoff();
      await gameMapEvidence('hotseat-red-replayed');
      await tap('Geistschmiede');await phase('Schmiede');await tap('Werk Geist');await phase('WerkGeist');
      await until(s=>s.scene==='WerkGeist'&&s.targets.some(t=>t.name==='Werk-Hilfe 1'&&t.costumes[t.currentCostume]?.name==='V0'),'immediate native Plus recipe');
      await page.screenshot({path:path.join(output,'work-first-recipe.png')});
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
      // Real mouse input with a hit-tested source and exact connector
      // alignment. Diagnose drag creation and connection separately.
      const bounds=()=>flyout.boundingBox();
      await sleep(900);
      for(let i=0;i<5;i++){
        const v=await bounds();assert(v);
        if(v.y>=140&&v.y+v.height<810)break;
        await page.mouse.move(150,450);await page.mouse.wheel(0,v.y-400);await sleep(600);
      }
      const hit=async(x,y)=>page.evaluate(({x,y})=>{
        const el=document.elementFromPoint(x,y);
        return el&&{outer:el.outerHTML.slice(0,350),group:el.closest('[data-id]')?.getAttribute('data-id'),class:el.getAttribute('class')};
      },{x,y});
      const source=await bounds(),d0=await definition.boundingBox();
      assert(source&&source.y>=93&&source.y+source.height<=890,'Custom block in visible palette');
      assert(d0&&d0.x>290&&d0.y>=93,'Native definition in workspace');
      // The flyout's SVG bounding box includes transparent margins and
      // its first 20px may be clipped by the current toolbox viewport.
      // Locate a real hit on this exact block, not a guessed coordinate.
      const flyoutId=await flyout.getAttribute('data-id');
      const pick=async()=>flyout.evaluate((el,id)=>{
        const r=el.getBoundingClientRect();
        for(const y of [.5,.3,.7,.2,.8])for(const x of [.1,.2,.4,.6,.8]){
          const sx=r.x+r.width*x,sy=r.y+r.height*y;
          if(document.elementFromPoint(sx,sy)?.closest('[data-id]')?.getAttribute('data-id')===id)return {sx,sy};
        }
        return null;
      },flyoutId);
      let sourcePoint=await pick();
      for(let i=0;i<4&&!sourcePoint;i++){
        const b=await bounds();assert(b);
        await page.mouse.move(150,450);await page.mouse.wheel(0,b.y+b.height/2-400);await sleep(600);
        sourcePoint=await pick();
      }
      if(!sourcePoint)await page.screenshot({path:path.join(output,'flyout-not-hittable.png')});
      assert(sourcePoint,'Actual flyout block must be hittable');
      assert.equal((await hit(sourcePoint.sx,sourcePoint.sy))?.group,flyoutId,'Actual flyout block hit');
      const rootBefore=await native();
      await page.screenshot({path:path.join(output,'before-drag.png')});
      // Put new block first into the workspace, away from the definition.
      // This separates failure to create a block from failure to snap.
      const {sx,sy}=sourcePoint;
      await page.mouse.move(sx,sy);await page.mouse.down();
      await page.mouse.move(sx+22,sy,{steps:5});await sleep(200);
      await page.mouse.move(550,360,{steps:20});await sleep(350);await page.mouse.up();await sleep(750);
      let authored=await native();
      let calls=Object.values(authored.blocks).filter(b=>b.opcode==='procedures_call'&&b.mutation?.proccode==='Plus %s + %s Lösung %s'&&!rootBefore.blocks[b.id]);
      await page.screenshot({path:path.join(output,'after-create.png')});
      assert.equal(calls.length,1,'Real flyout drag must create a native block');
      let call=calls[0];
      // Connect the actual new block using its native SVG top/bottom
      // connection geometry, observed via DOM. No VM or Blockly writes.
      const loc=page.locator('.blocklyBlockCanvas [data-id='+JSON.stringify(call.id)+']').first();
      let q=await loc.boundingBox();let d=await definition.boundingBox();
      assert(q&&d);
      assert.equal((await hit(q.x+20,q.y+18))?.group,call.id,'Actual new workspace block hit');
      for(const dy of [-3,2,-9,8]){
        if((await native()).blocks[rootId].next===call.id)break;
        q=await loc.boundingBox();d=await definition.boundingBox();
        await page.mouse.move(q.x+20,q.y+18);await page.mouse.down();
        await page.mouse.move(q.x+25,q.y+18,{steps:4});
        await page.mouse.move(d.x+20,d.y+d.height+18+dy,{steps:20});await sleep(350);await page.mouse.up();await sleep(600);
      }
      authored=await native();call=authored.blocks[authored.blocks[rootId].next];
      await page.screenshot({path:path.join(output,'after-snap.png')});
      assert(call?.opcode==='procedures_call'&&call.mutation?.proccode==='Plus %s + %s Lösung %s','New native block snapped to empty work definition');
      const callLocator=page.locator('.blocklyBlockCanvas [data-id='+JSON.stringify(call.id)+']').first();
      const fields=callLocator.locator('.blocklyEditableField');
      assert.equal(await fields.count(),3);
      for(const [i,value] of ['3','4','7'].entries()){
        // An empty text field has no visible text bounding box. Click the
        // actual surrounding Scratch input pill, which a person can see.
        const f=fields.nth(i);
        const info=await f.evaluate(e=>{
          const g=e.closest('g.blocklyShadow');const p=g?.querySelector('path.blocklyPath');
          const r=p?.getBoundingClientRect();
          return {r:r&&{x:r.x,y:r.y,w:r.width,h:r.height}};
        });
        assert(info.r?.w>10&&info.r?.h>10);
        const x=info.r.x+info.r.w/2,y=info.r.y+info.r.h/2;
        await page.mouse.click(x,y);
        const entry=page.locator('.blocklyHtmlInput').first();
        if(!(await entry.isVisible())){
          // Scratch sometimes attaches its editor to the shadow's text group
          // only after a double-click. Both paths are ordinary GUI input.
          await page.mouse.dblclick(x,y);await sleep(250);
        }
        await entry.waitFor({state:'visible',timeout:5000});
        await entry.fill(value);await entry.press('Enter');await sleep(200);
        const edited=await native();
        const c=edited.blocks[call.id],id=Object.keys(c.inputs)[i];
        assert(Object.values(edited.blocks[c.inputs[id].block].fields).some(f=>String(f.value)===value));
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
      await tap('Geistschmiede');await phase('Schmiede');await tap('Werk Geist');await phase('WerkGeist');
      await tap('Werk einsetzen');await phase('GeistPlatz');
      await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
      await until(s=>s.vars.Phase==='Karte'&&Number(s.vars.GeistWerkAmOrt[2])===1,'replace owned guard');
      const replaced=await page.evaluate(name=>window.__editorProofVM.runtime.targets.filter(t=>!t.isOriginal&&t.getName()===name&&Number(Object.values(t.variables).find(v=>v.name==='Werkort')?.value)===3).map(t=>({visible:t.visible,asset:t.getCostumes()[t.currentCostume].assetId})),name);
      assert.equal(replaced.length,1);assert(replaced[0].visible&&replaced[0].asset===painted.asset);
      await page.screenshot({path:path.join(output,'work-replaced.png')});
      // Native saving and reopening must preserve the personally authored
      // code and costume, not merely the generated template. Stop the
      // running game first, just as a learner can before saving.
      const stop=page.locator('img[class*="stop-all_stop-all"],img[title="Stop"],img[alt="Stop"]').first();
      await stop.click({timeout:15000});
      await sleep(350);
      await page.getByRole('button',{name:'File menu'}).click();
      let download;
      try{
        [download]=await Promise.all([page.waitForEvent('download',{timeout:180000}),page.getByText('Save to your computer',{exact:true}).click()]);
      }catch(e){
        await page.screenshot({path:path.join(output,'work-save-failed.png')});
        console.log('SAVE FAILURE UI',(await page.locator('body').innerText()).slice(0,2000));
        throw e;
      }
      const saved=path.join(output,'authored-work.sb3');await download.saveAs(saved);
      const sz=await JSZip.loadAsync(fs.readFileSync(saved)),raw=await sz.file('project.json').async('string');
      assert(Buffer.byteLength(raw)<5000000);
      const savedProject=JSON.parse(raw),savedTarget=savedProject.targets.find(t=>t.name===name),savedHeroes=[];
      for(const [color,edit] of jubelEdits){
        const h=savedProject.targets.find(t=>t.name==='08 Held '+color),c=h.costumes[h.currentCostume];
        assert.equal(c.assetId,paintedHeroes.get(color),'Selected painted hero in native saved SB3 '+color);
        assert(Object.values(h.blocks).some(b=>JSON.stringify(b).includes(edit.message)),'Edited jubel in native saved SB3 '+color);
        savedHeroes.push({color,index:h.currentCostume,name:c.name,svg:await sz.file(c.md5ext).async('string')});
      }
      assert(savedTarget.costumes.some(c=>c.assetId===painted.asset));
      const savedRoot=savedTarget.blocks[rootId];assert(savedRoot?.next);
      assert.equal(savedTarget.blocks[savedRoot.next].mutation.proccode,'Plus %s + %s Lösung %s');
      await page.getByRole('button',{name:'File menu'}).click();
      const [reopen]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);
      await reopen.setFiles(saved);
      await page.locator('[class*="loader_background"]').waitFor({state:'hidden',timeout:loadTimeout});
      await tile(name).waitFor({state:'attached',timeout:loadTimeout});
      await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click({timeout:120000,noWaitAfter:true});
      await phase('Modus');await tap('Zwei Spieler');await phase('Karte');
      // Scratch's SVG import rewrites self-closing paths as explicit tags,
      // changing MD5 even though every pixel is preserved. Require the same
      // selected costume and exact pixel equivalence, then bind the newly
      // imported asset to the renderer observation on the actual map.
      const reimported=await page.evaluate(async savedHeroes=>{
        const vm=window.__editorProofVM;
        const raster=async svg=>{
          const img=new Image(),url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}));
          try{
            img.src=url;await img.decode();
            const c=document.createElement('canvas');c.width=c.height=128;
            const ctx=c.getContext('2d',{willReadFrequently:true});ctx.drawImage(img,0,0,128,128);
            return {pixels:ctx.getImageData(0,0,128,128).data,w:img.naturalWidth,h:img.naturalHeight};
          }finally{URL.revokeObjectURL(url)}
        };
        return Promise.all(savedHeroes.map(async e=>{
          const t=vm.runtime.targets.find(t=>t.isOriginal&&t.getName()==='08 Held '+e.color),c=t.getCostumes()[t.currentCostume];
          const a=await raster(e.svg),b=await raster(new TextDecoder().decode(c.asset.data));
          let changed=0,painted=0;
          for(let i=0;i<a.pixels.length;i+=4){
            if(a.pixels[i+3])painted++;
            if([0,1,2,3].some(j=>a.pixels[i+j]!==b.pixels[i+j]))changed++;
          }
          return {color:e.color,asset:c.assetId,index:t.currentCostume,name:c.name,expectedIndex:e.index,expectedName:e.name,expectedSize:[a.w,a.h],actualSize:[b.w,b.h],changed,painted};
        }));
      },savedHeroes);
      for(const h of reimported){
        assert.equal(h.index,h.expectedIndex);assert.equal(h.name,h.expectedName);
        assert.deepEqual(h.actualSize,h.expectedSize);
        assert(h.painted>0,'Expected costume is not empty');
        assert.equal(h.changed,0,'Reimported painted hero differs in raster pixels '+h.color);
        paintedHeroes.set(h.color,h.asset);
        console.log('PASS native reimport pixel-identical costume',h.color,h.asset);
      }
      await gameMapEvidence('reopened-authored-project');
      // The reopened project must execute the previously edited program,
      // not merely contain its literals.
      await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
      await phase('Muffins');
      for(let i=0;i<4;i++)for(let n=1;n<=3;n++){
        await tap('Korb '+n);await until(s=>Number(s.vars.Koerbe[n-1])===i+1,'reopened muffin '+n);
      }
      await tap('Muffin prüfen');await phase('Feedback');
      await rawTap('Jubel gestalten');await phase('Jubelwerkstatt');await rawTap('Jubelwerkstatt testen');
      const blueEdit=jubelEdits.get('Blau');
      await until(s=>heroState(s,'Blau')?.speech===blueEdit.message&&heroState(s,'Blau')?.y===-6+blueEdit.delta-16,'saved native jubel executes after reimport');
      await assertRendered('Blau');await page.screenshot({path:path.join(output,'reopened-jubel-executed.png')});
      await rawTap('Jubelwerkstatt fertig');await handoff();await tap('Passen');await handoff();
      await gameMapEvidence('after-reopened-jubel');
      await tap('Geistschmiede');await phase('Schmiede');await tap('Werk Geist');await phase('WerkGeist');await tap('Werk testen');
      await until(s=>Number(s.vars.WerkMeldung)===3&&s.vars.GeistFrage==='3 + 4 = ?','Authored code works after native save and reopening');
      console.log('PASS actual Scratch creation: blank native costume drawn, new block built, own guard placed, saved and reopened',Buffer.byteLength(raw));
    }
    if(gooseOnly){
      await tap('08 Held Blau');await phase('Heldenwerkstatt');await tap('Heldenwerkstatt Ausrüstung');await phase('Schmiede');await tap('Schmiede Beispiele');await phase('SchmiedeBeispiele');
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
      await tap('Gans prüfen');await phase('SchmiedeBeispiele');
      await until(s=>s.vars.WerkstattMeldung==='Gans am Ziel!'&&Number(s.vars.WegeTraining)===0,'successful route');
      await page.screenshot({path:path.join(output,'goose-learned.png')});
      console.log('PASS official Scratch GUI: visible route, actual text parameter edit, movement and successful route');
      if(process.argv.includes('--goose-transfer')){
        // Only map placement is a fixture here. No program writes by VM:
        // the native test separately earns both captures and Antibald's.
        const stack=[];let id=def.next;
        while(id){stack.push(id);id=target.blocks[id].next}
        assert.equal(stack.length,6);
        const route=()=>page.evaluate(()=>{
          const t=window.__editorProofVM.runtime.targets.find(t=>t.isOriginal&&t.getName()==='12 Gans Blau'),bs=t.blocks._blocks;
          let n=Object.values(bs).find(x=>x.opcode==='procedures_definition'&&bs[x.inputs.custom_block.block].mutation.proccode==='Meine Gansenroute').next;
          const values=[];while(n){const x=bs[n];values.push(bs[Object.values(x.inputs)[0].block].fields.TEXT.value);n=x.next}
          return values;
        });
        const north=['Norden','Osten','Osten','Osten','Osten','Süden'],south=['Süden','Osten','Osten','Osten','Osten','Norden'];
        assert.deepEqual(await route(),north);
        await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click();await phase('Modus');await tap('Einzelspieler');await phase('Gegnerwahl');await tap('Gegner leicht');await phase('Karte');
        await page.evaluate(()=>{
          const s=window.__editorProofVM.runtime.getTargetForStage(),v=Object.fromEntries(Object.values(s.variables).map(v=>[v.name,v]));
          v.Ort.value=[10,22];v.Besitz.value=[1,2,...Array(28).fill(0)];v.Besitz.value[9]=1;v.Besitz.value[21]=2;v.Besitz.value[7]=2;v.ReparaturAufgabe.value[7]=8;
        });
        await tap('Geistschmiede');await phase('Schmiede');await tap('Schmiede zurück');await phase('Karte');
        await tap('Ort 8 Gansenpost');await phase('Gans');
        const before=await observe();
        await tap('Gans Programm');await until(s=>Number(s.vars.LernCodeFertig)===1&&Number(s.vars.GansFehler)===1&&Number(s.vars.GansX)===1&&Number(s.vars.GansY)===0,'same northern route meets additional rock');
        await tap('Gans prüfen');await until(s=>String(s.vars.GansMeldung).includes('noch nicht'),'failed route cannot capture');
        assert.equal(Number((await observe()).vars.Besitz[7]),2);assert.deepEqual(await route(),north);
        await page.screenshot({path:path.join(output,'k1-north-fails.png')});
        await tile(target.name).click();
        for(const [id,oldValue,newValue] of [[stack[0],'Norden','Süden'],[stack[5],'Süden','Norden']]){
          const block=page.locator('.blocklyBlockCanvas [data-id='+JSON.stringify(id)+']').first();
          await block.locator('.blocklyEditableField').filter({hasText:new RegExp('^'+oldValue+'$')}).first().click({timeout:15000});
          const field=page.locator('.blocklyHtmlInput').first();await field.fill(newValue);await field.press('Enter');
        }
        assert.deepEqual(await route(),south);
        await tap('Gans Programm');await until(s=>Number(s.vars.LernCodeFertig)===1&&Number(s.vars.GansFehler)===0&&Number(s.vars.GansX)===4&&Number(s.vars.GansY)===1,'same own definition corrected');
        assert.deepEqual((await observe()).vars.Besitz,before.vars.Besitz);
        await page.screenshot({path:path.join(output,'k1-south-works.png')});
        await tap('Gans prüfen');await phase('Feedback');
        assert.equal(Number((await observe()).vars.Besitz[7]),1);assert.equal((await observe()).vars.WeltWandel,'Begeistert');
        if(lang==='en'){
          await page.locator('img[class*="stop-all_stop-all"],img[title="Stop"],img[alt="Stop"]').first().click();await sleep(350);
          await page.getByRole('button',{name:'File menu'}).click();
          const [download]=await Promise.all([page.waitForEvent('download',{timeout:180000}),page.getByText('Save to your computer',{exact:true}).click()]);
          const saved=path.join(output,'personal-gansenroute.sb3');await download.saveAs(saved);
          const z=await JSZip.loadAsync(fs.readFileSync(saved)),raw=await z.file('project.json').async('string');
          assert(Buffer.byteLength(raw)<5000000);
          const savedT=JSON.parse(raw).targets.find(t=>t.name==='12 Gans Blau');
          const savedDef=Object.values(savedT.blocks).find(b=>b.opcode==='procedures_definition'&&savedT.blocks[b.inputs.custom_block[1]].mutation.proccode==='Meine Gansenroute');
          const values=[];let n=savedDef.next;while(n){const x=savedT.blocks[n],v=Object.values(x.inputs)[0][1];values.push(Array.isArray(v)?v[1]:savedT.blocks[v].fields.TEXT[0]);n=x.next}
          assert.deepEqual(values,south);
          await page.getByRole('button',{name:'File menu'}).click();
          const [chooser]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);await chooser.setFiles(saved);
          await page.locator('[class*="loader_background"]').waitFor({state:'hidden',timeout:loadTimeout});
          await tile('12 Gans Blau').waitFor({state:'attached',timeout:loadTimeout});
          await page.locator('img[class*="green-flag_green-flag"],img[title="Go"]').first().click({timeout:120000,noWaitAfter:true});
          await phase('Modus');await tap('Zwei Spieler');await phase('Karte');await tap('08 Held Blau');await phase('Heldenwerkstatt');await tap('Heldenwerkstatt Ausrüstung');await phase('Schmiede');await tap('Schmiede Beispiele');await phase('SchmiedeBeispiele');await tap('Wegekunde üben');await phase('Gans');
          assert.deepEqual(await route(),south);
          await tap('Gans Programm');await until(s=>Number(s.vars.LernCodeFertig)===1&&Number(s.vars.GansFehler)===0&&Number(s.vars.GansX)===4&&Number(s.vars.GansY)===1,'own repaired route after native reopening');
          await tap('Gans prüfen');await phase('SchmiedeBeispiele');
          console.log('PASS K1 native Scratch save/reopen; personal corrected route still executes',Buffer.byteLength(raw));
        }
        console.log('PASS K1 native GUI: own northern route works, same program hits new rock, actual two field edits, successful restored site');
      }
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
      for(const key of ['Ort','Besitz','Zug','Runde','Spieler','Funde1','Funde2','GeistArtAmOrt'])assert.deepEqual(after.vars[key],before.vars[key],key+' changed in workshop');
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
      await tap('Heldenwerkstatt Ausrüstung');await phase('Schmiede');await tap('Schmiede Beispiele');await phase('SchmiedeBeispiele');

      await tap('Schild lernen');await phase('ZauberBeispiel');await tap('Zauber prüfen');
      await until(s=>Number(s.vars.WerkMeldung)===5&&Number(s.vars.ZauberFehler)===3&&s.vars.ZauberMeldung==='Dein Schild bleibt aus.','wrong shield threshold');
      await change('09 Schild Blau','operator_gt',2,1);await tap('Zauber prüfen');
      await until(s=>Number(s.vars.WerkMeldung)===20&&Number(s.vars.Schutzmagie[0])===0,'real edited example without equipping');
      await page.screenshot({path:path.join(output,'magic-shield.png')});
      await tap('Zauber zurück');await phase('SchmiedeBeispiele');
      await tap('Stab lernen');await phase('ZauberBeispiel');await tap('Zauber prüfen');
      await until(s=>Number(s.vars.WerkMeldung)===15&&Number(s.vars.ZauberFehler)===2&&s.vars.ZauberMeldung==='Deine Runen: 2 statt 3.','wrong repeat');
      await change('10 Stab Blau','control_repeat',2,3);await tap('Zauber prüfen');
      await until(s=>Number(s.vars.WerkMeldung)===20&&Number(s.vars.Runenmagie[0])===0,'real edited example without equipping');
      await page.screenshot({path:path.join(output,'magic-staff.png')});
      await tap('Zauber zurück');await phase('SchmiedeBeispiele');
      await tap('Beispiele zurück');await phase('Schmiede');await tap('Schmiede zurück');await phase('Karte');
      console.log('PASS actual Scratch GUI: shield threshold and staff loop edit, failed and successful practice tests, no equipment authority');
    }
    if(process.argv.includes('--guided')){
    await tap(project.targets.find(t=>t.name.startsWith('Ort 3 ')).name);
    await phase('Muffins');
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
  if(!process.argv.includes('--heroes-only'))console.log('PASS official Scratch import, '+(process.argv.includes('--author-only')?0:learnerNames.length)+' inspected learner sprites, no overlapping native script stacks in '+audited.length+' targets'+(duelOnly||transportOnly||worksOnly?'':', native text literal edited in GUI'));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
