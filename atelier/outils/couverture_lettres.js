// usage: node covany.js page.html selector out_prefix  -> renders each letter of elements matched (spans .c) alone in white on black
const {chromium}=require('playwright');
(async()=>{const [,,src,pref]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+require('path').resolve(src));await p.evaluate(()=>document.fonts.ready);
const n=await p.evaluate(()=>{document.body.style.background='#000';document.querySelectorAll('body > *:not(.cov)').forEach(e=>e.style.visibility='hidden');
 const cs=[...document.querySelectorAll('.cov .c')];cs.forEach(c=>{c.style.color='#000';c.style.textShadow='none'});return cs.length});
for(let i=0;i<n;i++){await p.evaluate(i=>{const cs=[...document.querySelectorAll('.cov .c')];cs.forEach((c,j)=>c.style.color=j==i?'#fff':'#000')},i);
 await p.screenshot({path:`${pref}_${i}.png`});}
console.log(n);await b.close();})();
