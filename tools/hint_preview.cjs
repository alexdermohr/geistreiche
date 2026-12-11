// Load the canonical SB3 in the official Scratch editor. Preview every
// reachable task-specific hint via the actual native render broadcast.
// Gameplay click paths are independently tested by test_vm.cjs.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const arg=(name)=>{const i=process.argv.indexOf(name);return i<0?undefined:process.argv[i+1]};
const {chromium}=require(arg('--playwright')||process.env.PLAYWRIGHT_MODULE||'playwright');
const file=path.resolve(__dirname,'..','Geistreiche.sb3');
const out=arg('--output')||process.env.GUI_EVIDENCE||path.join(__dirname,'..','gui-evidence','hints');
(async()=>{
  fs.mkdirSync(out,{recursive:true});
  const browser=await chromium.launch({executablePath:arg('--chromium')||process.env.CHROMIUM||undefined,
    headless:true,args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:900},locale:'de-DE',deviceScaleFactor:1});
    await page.context().addCookies([{name:'scratchlanguage',value:'de',domain:'.scratch.mit.edu',path:'/'}]);
    page.on('dialog',d=>d.accept());
    await page.goto('https://scratch.mit.edu/projects/editor/',{waitUntil:'domcontentloaded',timeout:60000});
    const menu=page.getByRole('button',{name:/Datei|File menu/i}).first();
    await menu.click();
    const [chooser]=await Promise.all([page.waitForEvent('filechooser'),page.getByText(/^(Hochladen von deinem Computer|Von deinem Computer laden|Load from your computer)$/i).first().click()]);
    await chooser.setFiles(file);
    await page.locator('[class*="sprite-selector-item_sprite-name"]').and(page.getByText('01 Hallo Blau',{exact:true})).first().waitFor({state:'attached',timeout:600000});
    console.log('HINT EDITOR IMPORT OK');
    const result=await page.evaluate(async()=>{
      let vm;
      for(const canvas of document.querySelectorAll('canvas'))for(let el=canvas;el&&!vm;el=el.parentElement){
        const key=Object.keys(el).find(k=>k.startsWith('__reactFiber'));
        for(let f=el[key];f&&!vm;f=f.return)for(const p of [f.memoizedProps,f.stateNode?.props])if(p?.vm?.runtime?.getTargetForStage){vm=p.vm;break}
      }
      if(!vm)throw Error('Scratch VM not found');
      const rt=vm.runtime,stage=rt.getTargetForStage(),renderer=rt.renderer;
      const vars=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
      const get=n=>vars[n].value,set=(n,v)=>{vars[n].value=v};
      const targets=n=>rt.targets.filter(t=>t.getName()===n);
      const target=n=>targets(n)[0];
      const name=t=>t.getCostumes()[t.currentCostume].name;
      const backdropNames=stage.getCostumes().map(c=>c.name);
      const frame=()=>new Promise(r=>requestAnimationFrame(r));
      const waitFor=async(predicate,label,ms=30000)=>{
        const deadline=Date.now()+ms;
        while(Date.now()<deadline){
          if(predicate())return;
          await frame();
        }
        throw Error('Native render readiness timeout: '+label+' phase='+get('Phase'));
      };
      const norm=s=>String(s).replace(/\|/g,' ').replace(/\s+/g,' ').trim();
      const bounds=id=>{const b=renderer.getBounds(id);return {left:b.left,right:b.right,top:b.top,bottom:b.bottom}};
      const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.top,b.top)-Math.max(a.bottom,b.bottom)>1;
      const finite=b=>Object.values(b).every(Number.isFinite)&&b.right>b.left&&b.top>b.bottom;
      const inStage=b=>finite(b)&&b.left>=-241&&b.right<=241&&b.top<=181&&b.bottom>=-181;
      const metrics=new Map();
      function textMetrics(c){
        if(metrics.has(c.assetId))return metrics.get(c.assetId);
        const xml=new TextDecoder().decode(c.asset.data);
        const el=document.importNode(new DOMParser().parseFromString(xml,'image/svg+xml').documentElement,true);
        el.style.position='absolute';el.style.left='-10000px';el.style.top='0';el.style.visibility='hidden';
        document.body.appendChild(el);
        try{
          const view=el.viewBox.baseVal;
          const rows=[...el.querySelectorAll('text')].map(t=>{
            const b=t.getBBox();
            return {text:t.textContent,x:b.x,y:b.y,w:b.width,h:b.height,font:parseFloat(t.getAttribute('font-size'))};
          });
          const m={width:view.width||parseFloat(el.getAttribute('width')),height:view.height||parseFloat(el.getAttribute('height')),rows};
          metrics.set(c.assetId,m);return m;
        }finally{el.remove()}
      }
      let errors=[],counts={},minFont={},samples={};
      const fail=(c,why,detail)=>errors.push({case:c.id,group:c.group,why,detail});
      async function display(c){
        set('Phase',c.phase);set('Spieler',1);set('Hotseat',1);set('Besitz',[1,2,...Array(28).fill(0)]);set('GegnerAnzeige',0);
        set('Ort',[1,2]);set('Ausgeruestet',[0,0]);set('Schulmission',0);
        set('WeltWandel','');set('GeistFrage','');set('GansMeldung','');set('Klick',0);
        set('Richtig',0);set('Ziel',0);set('JubelBereit',[0,0]);
        for(const [k,v] of Object.entries(c.vars||{}))set(k,v);
        if(c.backdrop){
          const index=stage.getCostumeIndexByName(c.backdrop);
          if(index<0)throw Error('missing backdrop '+c.backdrop);
          stage.setCostume(index);
        }
        // Wait for this exact native render broadcast to finish, including
        // hide/move updates of the other controls. No visual assertions skipped.
        const renderThreads=rt.startHats('event_whenbroadcastreceived',{BROADCAST_OPTION:'render'});
        await waitFor(()=>renderThreads.every(t=>!rt.isActiveThread(t)),'render '+c.id);
        const t=target(c.sprite);
        await frame();
        renderer.draw();
        return t;
      }
      const cases=[];
      const n=get('Tipp').length;
      for(let i=1;i<=n;i++){
        if(Number(get('LogikAnzahl')[i-1])>0){
          const h=get('LogikHilfe')[i-1];
          cases.push({id:'Logical '+i,group:'logical',phase:'Logical',backdrop:'Logical '+i,
            sprite:'Logik Denkhilfe',costume:'V'+h,expected:h,
            vars:{Aufgabe:i,Hinweis:h,LogikFehler:1,LogikN:Number(get('LogikAnzahl')[i-1]),LogikReihe:String(get('LogikStart')[i-1]).split('').map(Number)},
            controls:['Logik Karten','Logik Rückmeldung','Logik prüfen','Logik Tipp','Logik Blume','Logik aufgeben']});
        }else{
          const h=get('Tipp')[i-1];
          cases.push({id:'Aufgabe '+i,group:'quiz',phase:'Aufgabe',backdrop:'Aufgabe '+i,
            sprite:'Aufgabenhinweis',costume:'V'+h,expected:h,vars:{Aufgabe:i,Hinweis:h,Ziel:4},
            controls:['Antwort 1','Antwort 2','Antwort 3','Tipp','Stab im Rätsel']});
          cases.push({id:'Falsch '+i,group:'feedback',phase:'Feedback',backdrop:'Falsch',
            sprite:'Rückmeldung',expected:'Tipp: '+h,bubble:true,vars:{Aufgabe:i},
            controls:['Weltwandel','Nächster Zug']});
        }
      }
      for(const [id,h] of [[21,'Mein Stab: Erzeuge drei Runen ab Start, jeweils +2.'],[21,'Dein Stab: 10, 12, 14. Bei welchem zweiten Wechsel blinkt die Lampe?'],[163,'Mein Stab: Erzeuge drei Runen ab Start, jeweils +2.']]){
        cases.push({id:'Stab '+id+' '+h,group:'staff',phase:'Aufgabe',backdrop:'Aufgabe '+id,sprite:'Aufgabenhinweis',costume:'V'+h,expected:h,vars:{Aufgabe:id,Hinweis:h,Ziel:13},controls:['Antwort 1','Antwort 2','Antwort 3','Tipp','Stab im Rätsel','Blume öffnen']});
      }
      for(const [backdrop,ids] of [['Muffins',[3]],['Muffins Teilen',[65]],['Muffins Rest',[181]]]){
        const i=ids[0],h=get('Tipp')[i-1];
        const extras=backdrop==='Muffins'?['Alle Körbe gleich voll? Ist der Vorrat leer?']:
          backdrop==='Muffins Teilen'?['Gib jedem Korb reihum einen. Stoppe vor einer ungleichen Runde.']:
          ['Zähle je drei Muffins pro Korb. Was bleibt übrig?'];
        for(const hint of [h,...extras]){
          cases.push({id:backdrop+' '+hint,group:'muffin',phase:'Muffins',backdrop,
            sprite:'Aufgabenhinweis',costume:'V'+hint,expected:hint,vars:{Aufgabe:i,Hinweis:hint,Ziel:3,...(i===181?{Hotseat:0,Besitz:[1,2,2,...Array(27).fill(0)]}:{}),Koerbe:i===181?[11,0,0]:[0,0,0],MuffinVorrat:i===181?0:i===65?10:12,MuffinSoll:i===3?4:3,MuffinRest:i===181?2:i===65?1:0},
            controls:['Muffin prüfen','Muffin Blume','Muffin Tipp','Muffin aufgeben',...Array.from({length:3},(_,j)=>'Korb plus '+(j+1)),...Array.from({length:3},(_,j)=>'Korb minus '+(j+1))]});
        }
      }
      for(const [i,h] of ['Weiche aus. Plane bis zum Ziel.','Welche Reihe führt am Felsen vorbei?'].entries()){
        const backdrop=backdropNames.find(n=>n===(i?'Gans Reparatur Blau':'Gans Blau'))||backdropNames.find(n=>n.startsWith('Gans'));
        cases.push({id:'Gans '+i,group:'goose',phase:'Gans',backdrop,sprite:'Gans-Hinweis',costume:'V'+h,expected:h,
          vars:{Aufgabe:i?60:8,Hinweis:h,Ziel:8,WegeTraining:0,...(i?{Hotseat:0,Besitz:[1,2,0,0,0,0,0,2,...Array(22).fill(0)]}:{})},
          controls:['Gans Tipp','Gans Blume','Gans Norden','Gans Osten','Gans Süden','Gans Westen','Gans Neustart','Gans Programm','Gans prüfen','Gans aufgeben']});
      }
      const workControls=['Werk zurück','Werk Hilfe','Werk testen','Werk einsetzen','Geist Ideen','Werk ablegen'];
      const workPhases=['WerkGeist','WerkSchild','WerkFrei','WerkStab'];
      for(const [i,phase] of workPhases.entries()){
        const sprite='Werk-Hilfe '+(i+1),t=target(sprite);
        for(const side of [1,2])for(const [j,c] of t.getCostumes().entries())cases.push({id:sprite+' '+side+' '+j,group:'workshop',phase,backdrop:phase+(side===2?' Rot':''),
          sprite,costume:c.name,vars:{Spieler:side,WerkSeite:side,WerkHilfe:j,WerkArt:i+1,WerkMeldung:0,ZauberMeldung:'',EigenesWerk:[1,1]},controls:[...workControls,'Werk-Rückmeldung','Geist-Rätsel']});
      }
      const resultKinds={1:3,2:1,3:1,4:1,5:2,6:2,7:1,8:2,9:2,10:2,11:2,12:2,13:1,14:4,15:4,16:4,17:4,18:4,19:1,21:2,22:4};
      for(const c of target('Werk-Rückmeldung').getCostumes()){
        const [result,error]=c.name.slice(1).split(':').map(Number);
        if(!result)continue;
        if(result===20){
          for(const backdrop of ['Zauber Schild','Zauber Stab'])cases.push({id:'Beispiel '+backdrop,group:'work-result',phase:'ZauberSchule',backdrop,
            sprite:'Werk-Rückmeldung',costume:'V20',vars:{WerkMeldung:20,ZauberFehler:0,ZauberMeldung:''},controls:['Zauber prüfen','Zauber zurück']});
          continue;
        }
        // Boots use one shared backdrop for both colours, not a crafted-work scene.
        // Exercise all three reachable messages with the equipment and ownership
        // states that actually produce them.
        if([21,22,23].includes(result)){
          for(const side of [1,2]){
            const equipped=[0,0],positions=[1,2];
            if(result===23)equipped[side-1]=4;
            if(result===22)positions[side-1]=3;
            cases.push({id:'Stiefel '+side+' '+c.name,group:'work-result',phase:'WerkStiefel',backdrop:'WerkStiefel',
              sprite:'Werk-Rückmeldung',costume:c.name,vars:{Spieler:side,Schulmission:0,WerkArt:0,WerkMeldung:result,ZauberFehler:0,ZauberMeldung:'',Ausgeruestet:equipped,Ort:positions},
              controls:['Werk zurück','Stiefel anlegen','Stiefel ablegen','Eigene Ausrüstung']});
          }
          if(result===23)continue;
        }
        const kind=resultKinds[result],phase=workPhases[kind-1];
        for(const side of [1,2])cases.push({id:'Werk '+side+' '+c.name,group:'work-result',phase,backdrop:phase+(side===2?' Rot':''),
          sprite:'Werk-Rückmeldung',costume:c.name,vars:{Spieler:side,WerkSeite:side,WerkHilfe:0,WerkArt:kind,WerkMeldung:result,ZauberFehler:error||0,ZauberMeldung:'',GeistFrage:result===3?'3 + 4 = ?':''},
          controls:[...workControls,'Werk-Hilfe '+kind,'Geist-Rätsel']});
      }
      // Actual first failing output and the expected value must be visible
      // together, without covering the recipe or controls.
      for(const [kind,error,actual] of [[2,1,'Dein Schild hat kein Ergebnis.'],[2,2,'Dein Schild schützt.'],[2,3,'Dein Schild bleibt aus.'],[4,2,'Deine Runen: 4, 6, 9'],[4,4,'Deine Runen: 123456, 123456, 123456'],[4,2,'Deine Runen: 999 statt 3.']]){
        const phase=workPhases[kind-1],msg=kind===2?5:15;
        for(const side of [1,2])cases.push({id:'Ist '+side+' '+actual,group:'work-actual',phase,backdrop:phase+(side===2?' Rot':''),
          sprite:'Werk-Ist-Ergebnis',expected:actual,bubble:true,vars:{Spieler:side,WerkSeite:side,WerkHilfe:0,WerkArt:kind,WerkMeldung:msg,ZauberFehler:error,ZauberMeldung:actual},
          controls:[...workControls,'Werk-Rückmeldung','Werk-Hilfe '+kind]});
      }
      // The project's full set of cards/clones is created by the native flag.
      vm.greenFlag();
      // A loaded sprite list is not proof of completed native initialization.
      // The stage reaches its actual idle click dispatcher only AFTER resetting
      // the variables/lists and broadcasting the initial menu render.
      await waitFor(()=>get('Phase')==='Modus'&&target('Einzelspieler')?.visible&&
        rt.threads.some(t=>t.target===stage&&rt.isActiveThread(t)&&
          stage.blocks.getBlock(t.peekStack())?.opcode==='control_wait_until'),
        'initial menu and idle stage dispatcher',60000);
      console.log('NATIVE HINT PREVIEW READY');
      window.__hintPreview={display,cases,target,bounds,name};
      for(const c of cases){
        try{
          const t=await display(c);
          if(!t?.visible){fail(c,'hint not visible');continue}
          let b,m;
          if(c.bubble){
            const bubble=t.getCustomState('Scratch.looks');
            if(bubble?.text!==c.expected||bubble?.drawableId==null){fail(c,'wrong or missing speech bubble',bubble?.text);continue}
            b=bounds(bubble.drawableId);
          }else{
            if(name(t)!==c.costume){fail(c,'wrong hint costume',name(t));continue}
            b=bounds(t.drawableID);m=textMetrics(t.getCostumes()[t.currentCostume]);
            if(!m.rows.length)fail(c,'empty SVG text');
            const displayed=norm(m.rows.map(r=>r.text).join(' '));
            if(c.expected&&displayed!==norm(c.expected))fail(c,'text changed/truncated',{expected:c.expected,displayed});
            for(const r of m.rows){
              if(r.x<0||r.y<0||r.x+r.w>m.width||r.y+r.h>m.height)fail(c,'text clipped',{row:r,width:m.width,height:m.height});
              if(r.font<12)fail(c,'font below 12 stage px',r);
              minFont[c.group]=Math.min(minFont[c.group]??Infinity,r.font);
            }
          }
          if(!inStage(b))fail(c,'hint outside stage',b);
          if(c.group==='goose'&&target('Wortsammlung').visible)fail(c,'free goose help must not show a word counter over the task');
          for(const control of c.controls)for(const other of targets(control)){
            if(!other.visible||other===t)continue;
            const ob=bounds(other.drawableID);
            if(finite(ob)&&overlap(b,ob))fail(c,'hint overlaps '+control,{hint:b,control:ob});
          }
          // Hints must not cover the backdrop's task text (actual browser glyph bounds).
          const bm=textMetrics(stage.getCostumes()[stage.currentCostume]);
          for(const r of bm.rows){
            const rb={left:r.x-240,right:r.x+r.w-240,top:180-r.y,bottom:180-r.y-r.h};
            if(overlap(b,rb))fail(c,'hint covers backdrop text',{text:r.text,hint:b,textBounds:rb});
          }
          counts[c.group]=(counts[c.group]||0)+1;
          const length=(c.expected||'').length;
          if(!samples[c.group]||length>samples[c.group].length)samples[c.group]={id:c.id,length};
        }catch(e){fail(c,'exception',String(e))}
      }
      return {counts,minFont,samples,errors};
    });
    console.log('HINT COVERAGE',JSON.stringify({counts:result.counts,minFont:result.minFont,samples:result.samples}));
    for(const error of result.errors.slice(0,40))console.error('HINT ERROR',JSON.stringify(error));
    fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(result,null,2));
    for(const [group,sample] of Object.entries(result.samples)){
      for(const [device,viewport] of Object.entries({desktop:{width:1280,height:900},tablet:{width:820,height:1180}})){
        await page.setViewportSize(viewport);
        await page.evaluate(async id=>{const h=window.__hintPreview;await h.display(h.cases.find(c=>c.id===id))},sample.id);
        const canvas=(await page.locator('canvas').all())[0];
        await canvas.screenshot({path:path.join(out,group+'-'+device+'.png')});
      }
    }
    assert.equal(result.errors.length,0,'Hint layout errors (see results.json): '+result.errors.length);
    console.log('ALL HINTS RENDERED AND CHECKED');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
