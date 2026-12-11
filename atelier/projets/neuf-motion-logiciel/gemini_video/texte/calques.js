// Rend chaque élément .L en PNG transparent séparé + sa boîte englobante.
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const [,,src,outdir]=process.argv;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+path.resolve(src));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const ids=await p.$$eval('.L',els=>els.map(e=>e.id));const boxes={};
for(const id of ids){
 await p.evaluate(id=>{document.querySelectorAll('.L').forEach(e=>e.style.visibility=e.id===id?'visible':'hidden')},id);
 const r=await p.$eval('#'+id,e=>{const b=e.getBoundingClientRect();return [b.left,b.top,b.right,b.bottom]});boxes[id]=r;
 await p.screenshot({path:path.join(outdir,id+'.png'),omitBackground:true});}
await p.evaluate(()=>document.querySelectorAll('.L').forEach(e=>e.style.visibility='visible'));
await p.screenshot({path:path.join(outdir,'tout.png'),omitBackground:true});
fs.writeFileSync(path.join(outdir,'boites.json'),JSON.stringify(boxes));await b.close();})();
