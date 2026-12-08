// Editor load time comparison in the official Scratch editor.
// Usage: node tools/editor_load_time.cjs <rounds> <a.sb3> <b.sb3> ...
// Each round loads every file once in a fresh page, in alternating order, so
// runner speed drift affects all files alike. Reports each sample and the median.
const path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const [rounds,...files]=process.argv.slice(2);
(async()=>{
  const browser=await chromium.launch({headless:true,args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const samples=Object.fromEntries(files.map(f=>[f,[]]));
  try{
    for(let r=0;r<Number(rounds||3);r++){
      for(const file of r%2?[...files].reverse():files){
        const page=await browser.newPage({viewport:{width:1280,height:900},locale:'en-US'});
        page.on('dialog',d=>d.accept());
        await page.goto('https://scratch.mit.edu/projects/editor/',{waitUntil:'domcontentloaded',timeout:60000});
        await page.getByRole('button',{name:'File menu'}).click();
        const [chooser]=await Promise.all([page.waitForEvent('filechooser'),page.getByText('Load from your computer',{exact:true}).click()]);
        const start=Date.now();
        await chooser.setFiles(path.resolve(file));
        await page.locator('[class*="sprite-selector-item_sprite-name"]').and(page.getByText('01 Hallo Blau',{exact:true})).first()
          .waitFor({state:'attached',timeout:Number(process.env.EDITOR_LOAD_TIMEOUT_MS||600000)});
        const ms=Date.now()-start;samples[file].push(ms);
        console.log('LOAD',r+1,file,ms);
        await page.close();
      }
    }
  }finally{await browser.close()}
  for(const [file,s] of Object.entries(samples)){
    const sorted=[...s].sort((a,b)=>a-b);
    console.log('MEDIAN MS',file,sorted[Math.floor(sorted.length/2)],JSON.stringify(s));
  }
})().catch(e=>{console.error(e);process.exit(1)});
