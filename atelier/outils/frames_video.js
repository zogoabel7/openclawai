const {chromium}=require('playwright');
(async()=>{const [,,src,dir,fps,dur,only]=process.argv;
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+require('path').resolve(src));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const n=Math.round(+fps*+dur); const list=only?only.split(',').map(Number):[...Array(n).keys()];
for(const i of list){const t=only?i:i/+fps; await p.evaluate(t=>render(t),t); await p.screenshot({path:`${dir}/f${String(only?Math.round(t*100):i).padStart(5,'0')}.${only?'png':'jpg'}`,type:only?'png':'jpeg',quality:only?undefined:92});}
await b.close();})();
