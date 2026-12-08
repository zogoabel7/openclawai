import math
F='/tmp/claude-0/-home-user-openclawai/641ea356-eb46-5872-9e48-7187e0f060a5/scratchpad/tools/node_modules/@fontsource'
wa=open('wa.svg').read().replace('fill="#F3EDE2"','fill="#141210"').replace('<svg ','<svg width="64" height="64" ')
# logo final : lettres séparées
s=900/635; LX=90-135*s; LY=620-80*s
regions=[('N',125,306),('E',307,461),('U',462,630),('F',631,790)]
letters=''.join(f"<g id='L{n}'><clipPath id='c{n}'><rect x='{a}' y='0' width='{b-a}' height='300'/></clipPath><g clip-path='url(#c{n})'><text x='450' y='222' clip-path='url(#LL)' class='ll'>NEUF</text><text x='450' y='222' clip-path='url(#RR)' fill='#141210'>NEUF</text></g></g>" for n,a,b in regions)
logo=f"<svg id='lg' style='position:absolute;left:{LX:.1f}px;top:{LY:.1f}px;overflow:visible' width='{900*s:.1f}' height='{330*s:.1f}' viewBox='0 0 900 330'><defs><clipPath id='LL'><polygon points='0,0 478,0 412,300 0,300'/></clipPath><clipPath id='RR'><polygon points='478,0 900,0 900,300 412,300'/></clipPath></defs><g font-family='U' font-weight='800' font-size='190' text-anchor='middle'>{letters}</g></svg>"
X=lambda y: 490-90*(y+10)/320
b1=(LX+X(40)*s, LY+40*s); b2=(LX+X(262)*s, LY+262*s)
LB=dict(cx=(b1[0]+b2[0])/2, cy=(b1[1]+b2[1])/2, L=math.hypot(b2[0]-b1[0],b2[1]-b1[1])+16*s, w=16*s, a=math.degrees(math.atan2(b1[0]-b2[0], b2[1]-b1[1])))
print(LB)
stars=''.join(f"<div class='st' style='left:{x}px;top:{y}px;transform:scale({k})'></div>" for x,y,k in [(90,520,1),(900,450,.8),(160,1380,.7),(880,1300,1.1),(520,330,.6),(760,1600,.9)])
feed=''.join(f"<div class='fd' id='fd{i}'><div class='av'></div><div class='ln' style='width:300px'></div><div class='im' style='background:{c}'></div><div class='ln' style='width:620px;margin-top:22px'></div><div class='ln' style='width:420px'></div></div>" for i,c in enumerate(['#d8cfc2','#cfd5d8','#d9c9c9','#d2d8cc','#d8d2c4','#cdd0d9','#d8cfc2']))
html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Fr;font-style:italic;src:url({F}/fraunces/files/fraunces-latin-400-italic.woff2)}}
@font-face{{font-family:U;font-weight:500;src:url({F}/unbounded/files/unbounded-latin-500-normal.woff2)}}
@font-face{{font-family:U;font-weight:700;src:url({F}/unbounded/files/unbounded-latin-700-normal.woff2)}}
@font-face{{font-family:U;font-weight:800;src:url({F}/unbounded/files/unbounded-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:500;src:url({F}/jost/files/jost-latin-500-normal.woff2)}}
@font-face{{font-family:LG;src:url({F}/luckiest-guy/files/luckiest-guy-latin-400-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
:root{{--cr:#F3EDE2;--ink:#141210;--kb:#2B3BFF;--lav:#8f97f0}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:var(--cr);color:var(--ink)}}
.sc{{position:absolute;inset:0;display:none;overflow:hidden}}
.ab{{position:absolute}}
.lbl{{position:absolute;left:50%;transform:translateX(-50%);white-space:nowrap;font-family:Fr;font-style:italic;font-size:70px;background:var(--ink);color:var(--cr);padding:8px 34px 18px;z-index:50}}
/* amateur */
.am{{position:absolute;inset:0}}
.sun{{position:absolute;left:-700px;top:-400px;width:2480px;height:2720px;background:repeating-conic-gradient(from 0deg at 50% 50%,#ff2a7a 0 10deg,#ff9a00 10deg 20deg,#ffe600 20deg 30deg,#2fd35c 30deg 40deg,#1aa7ff 40deg 50deg,#9b3cff 50deg 60deg)}}
.pr{{position:absolute;left:0;width:1080px;top:780px;text-align:center;font-family:LG;font-size:250px;color:#ffe600;-webkit-text-stroke:10px #e3001b;text-shadow:12px 12px 0 #3a0a7a,0 0 40px #fff}}
.b50{{position:absolute;left:700px;top:1180px;width:300px;height:300px;border-radius:50%;background:radial-gradient(#7dff6a,#0d9c2a);border:12px dashed #ffe600;font-family:LG;font-size:110px;color:#fff;display:flex;align-items:center;justify-content:center;-webkit-text-stroke:4px #0a5a14}}
.st{{position:absolute;width:110px;height:110px;background:#ffe600;clip-path:polygon(50% 0,61% 35%,98% 35%,68% 57%,79% 91%,50% 70%,21% 91%,32% 57%,2% 35%,39% 35%)}}
/* barre */
#bar{{position:absolute;left:0;top:0;z-index:40;transform-origin:50% 50%}}
#bari{{width:100%;height:100%;background:var(--kb);border-radius:999px;transform-origin:50% 0}}
/* affiche pro */
#pos{{position:absolute;left:140px;top:360px;width:800px;height:1000px;background:#fbf7f0;box-shadow:0 30px 70px rgba(20,18,16,.25);overflow:hidden}}
.gl{{position:absolute;height:1.5px;background:var(--ink);transform-origin:0 50%}}
/* créations */
.pn{{position:absolute;inset:0}}
.tagk{{position:absolute;left:60px;top:60px;font-family:J;font-weight:500;font-size:34px;letter-spacing:8px}}
/* ça bouge */
.lt{{display:inline-block;transform-origin:50% 100%}}
.kf{{position:absolute;width:30px;height:30px;margin:-15px 0 0 -15px;background:var(--ink);transform:rotate(45deg) scale(0)}}
/* fil */
.fd{{position:absolute;left:90px;width:900px;height:660px;background:#fffaf3;border-radius:18px;padding:30px;box-shadow:0 8px 24px rgba(0,0,0,.08)}}
.fd .av{{width:60px;height:60px;border-radius:50%;background:#cfc6b6;float:left;margin-right:20px}}
.fd .ln{{height:18px;border-radius:9px;background:#e1d9cc;margin:8px 0}}
.fd .im{{clear:both;height:380px;border-radius:10px;margin-top:30px}}
.grain{{position:absolute;inset:0;background:url(grain.png);background-size:1080px 1350px;mix-blend-mode:multiply;opacity:.12;pointer-events:none;z-index:100}}
</style></head><body>
<!-- S1 amateur (deux moitiés) -->
<div class="sc" id="s1">
 <div class="am" id="amA"><div class="sun" id="sunA"></div>{stars}<div class="pr" id="prA">PROMO !!!</div><div class="b50" id="b5A">-50%</div></div>
 <div class="am" id="amB"><div class="sun" id="sunB"></div>{stars}<div class="pr" id="prB">PROMO !!!</div><div class="b50" id="b5B">-50%</div></div>
 <div class="lbl" id="q1" style="top:150px">Ton affiche fait amateur ?</div>
</div>
<!-- S2 affiche pro construite -->
<div class="sc" id="s2">
 <div id="pos">
  <div class="gl" id="g1" style="left:60px;top:120px;width:680px"></div><div class="gl" id="g2" style="left:60px;top:640px;width:680px"></div><div class="gl" id="g3" style="left:60px;top:900px;width:680px"></div>
  <div class="ab" id="p1" style="left:60px;top:60px;font-family:J;font-weight:500;font-size:28px;letter-spacing:7px">GRANDE PROMO · CHIC &amp; GLAMOUR</div>
  <div class="ab" id="p2" style="left:52px;top:150px;font-family:U;font-weight:800;font-size:250px;letter-spacing:-12px;line-height:1">-50<span style="font-size:150px">%</span></div>
  <div class="ab" id="p3" style="left:60px;top:430px;font-family:Fr;font-style:italic;font-size:76px;line-height:1.05">sur toute<br>la collection.</div>
  <div class="ab" id="p4" style="left:0;top:664px;width:800px;height:212px;background:var(--kb)"></div>
  <div class="ab" id="p5" style="left:60px;top:700px;font-family:U;font-weight:700;font-size:58px;color:var(--cr);letter-spacing:-1px;line-height:1.1">Chic &amp;<br>Glamour</div>
  <div class="ab" id="p6" style="left:60px;top:925px;font-family:J;font-weight:500;font-size:28px;letter-spacing:3px">BOUTIQUE · LIVRAISON DISPO</div>
 </div>
 <div class="ab" id="q2" style="left:0;width:1080px;top:1470px;text-align:center"><span style="font-family:Fr;font-style:italic;font-size:76px">Je la rends </span><span style="font-family:U;font-weight:800;font-size:110px;letter-spacing:-4px">PRO.</span></div>
</div>
<!-- S3 trois créations révélées par la barre -->
<div class="sc" id="s3">
 <div class="pn" id="n1" style="background:var(--cr)"><div class="tagk">POST</div>
  <div class="ab" style="left:90px;top:400px;width:900px;height:1125px;background:var(--kb);color:var(--cr);box-shadow:0 30px 70px rgba(20,30,120,.3)">
   <div class="ab" style="left:60px;top:70px;font-family:Fr;font-style:italic;font-size:96px">Nouvelle</div>
   <div class="ab" style="left:52px;top:190px;font-family:U;font-weight:800;font-size:128px;letter-spacing:-6px;line-height:.95">COLLEC<br>TION</div>
   <div class="ab" style="left:60px;top:980px;width:780px;height:1.5px;background:var(--cr)"></div>
   <div class="ab" style="left:60px;top:1010px;font-family:J;font-weight:500;font-size:34px;letter-spacing:6px">CHIC &amp; GLAMOUR</div></div></div>
 <div class="pn" id="n2" style="background:var(--ink);color:var(--cr)"><div class="tagk">STORY</div>
   <div class="ab" style="left:70px;top:380px;font-family:Fr;font-style:italic;font-size:110px;color:var(--lav)">ce samedi</div>
   <div class="ab" style="left:60px;top:540px;font-family:U;font-weight:800;font-size:200px;letter-spacing:-9px;line-height:.92">VENTE<br>PRI<br>VÉE</div>
   <div class="ab" style="left:70px;top:1500px;width:940px;height:1.5px;background:var(--cr)"></div>
   <div class="ab" style="left:70px;top:1540px;font-family:J;font-weight:500;font-size:38px;letter-spacing:7px">CHIC &amp; GLAMOUR · 18 H</div></div>
 <div class="pn" id="n3" style="background:var(--cr)"><div class="tagk">LOGO</div>
   <div class="ab" style="left:290px;top:560px;width:500px;height:500px;border-radius:50%;background:var(--ink);color:var(--cr);display:flex;align-items:center;justify-content:center;font-family:Fr;font-style:italic;font-size:230px;letter-spacing:-10px">C<span style="color:var(--lav);font-size:150px;margin:0 6px">&amp;</span>G</div>
   <div class="ab" style="left:0;width:1080px;top:1140px;text-align:center;font-family:J;font-weight:500;font-size:46px;letter-spacing:16px">CHIC &amp; GLAMOUR</div></div>
 <div class="lbl" id="q3" style="top:180px;background:var(--kb)">Ou je t'en crée une.</div>
</div>
<!-- S4 ça bouge -->
<div class="sc" id="s4" style="background:var(--cr)">
 <div class="ab" id="q4a" style="left:0;width:1080px;top:560px;text-align:center;font-family:Fr;font-style:italic;font-size:88px">Et maintenant,</div>
 <div class="ab" id="q4b" style="left:0;width:1080px;top:820px;text-align:center;font-family:U;font-weight:800;font-size:190px;letter-spacing:-8px">{''.join(f"<span class='lt' id='t{i}'>{c if c!=' ' else '&nbsp;'}</span>" for i,c in enumerate('ça bouge.'))}</div>
 <div class="ab" id="tcd" style="left:60px;top:1450px;font-family:U;font-weight:500;font-size:46px"></div>
 <div class="kf" id="k0"></div><div class="kf" id="k1"></div><div class="kf" id="k2"></div><div class="kf" id="k3"></div>
 <div class="ab" id="ph" style="width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:var(--ink)"></div>
</div>
<!-- S5 fil + arrêt -->
<div class="sc" id="s5" style="background:#ebe4d8">{feed}
 <div id="fl" class="ab" style="inset:0;background:#fff;opacity:0"></div>
 <div class="lbl" id="q5" style="top:850px;font-family:U;font-style:normal;font-weight:700;font-size:84px;letter-spacing:-2px;padding:22px 40px 28px">Toi, tu les arrêtes.</div>
</div>
<!-- S6 logo -->
<div class="sc" id="s6" style="background:var(--cr)">{logo}
 <div class="ab" id="q6" style="left:0;width:1080px;top:960px;text-align:center;font-family:J;font-weight:500;font-size:42px;letter-spacing:9px">VISUELS &amp; MOTION DESIGN</div>
 <div class="ab" id="cta" style="left:0;width:1080px;top:1270px;text-align:center">
  <div style="display:flex;justify-content:center;align-items:center;gap:22px">{wa}<div style="font-family:J;font-weight:500;font-size:42px;letter-spacing:2px;line-height:1.1;text-align:left">ENVOIE TON AFFICHE<br>OU TON IDÉE</div></div>
  <div style="font-family:U;font-weight:500;font-size:104px;letter-spacing:-3px;margin-top:26px">682 61 12 16</div></div>
</div>
<div id="bar"><div id="bari"></div></div>
<div class="grain"></div>
<script>
const LB={LB};
const $=id=>document.getElementById(id);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,p)=>a+(b-a)*p;
const eo=x=>1-Math.pow(1-cl(x),3), ei=x=>Math.pow(cl(x),3), eio=x=>{{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}};
const back=x=>{{x=cl(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
const seg=(t,a,b)=>cl((t-a)/(b-a));
const show=(id,on)=>$(id).style.display=on?'block':'none', op=(id,v)=>$(id).style.opacity=v;
const A=15.7, TN=Math.tan(A*Math.PI/180);
function setBar(o){{const b=$('bar'); b.style.display=o.op?'block':'none'; if(!o.op)return;
 b.style.width=o.w+'px'; b.style.height=o.L+'px'; b.style.left=(o.cx-o.w/2)+'px'; b.style.top=(o.cy-o.L/2)+'px'; b.style.transform=`rotate(${{o.a}}deg)`;
 $('bari').style.transform=`scaleY(${{o.d==null?1:o.d}})`;}}
const BIG={{cx:540,cy:960,L:2400,w:46,a:A}};
const RULE={{cx:140+48,cy:360+500,L:1000,w:14,a:0}};
const TL={{cx:540,cy:1560,L:960,w:10,a:90}};
function mix(p,q,k){{return {{cx:lerp(p.cx,q.cx,k),cy:lerp(p.cy,q.cy,k),L:lerp(p.L,q.L,k),w:lerp(p.w,q.w,k),a:lerp(p.a,q.a,k),op:1}}}}
function clipLeft(x){{return `polygon(-50px -50px,${{x+960*TN}}px -50px,${{x-960*TN}}px 1970px,-50px 1970px)`}}
function clipRight(x){{return `polygon(${{x+960*TN}}px -50px,1130px -50px,1130px 1970px,${{x-960*TN}}px 1970px)`}}
function render(t){{
 show('s1',t<2.1); show('s2',t>=1.9&&t<4.6); show('s3',t>=4.0&&t<6.5); show('s4',t>=6.5&&t<9); show('s5',t>=9&&t<11.4); show('s6',t>=11.4);
 $('s1').style.zIndex=3; $('s2').style.zIndex=1; $('s3').style.zIndex=2; $('s6').style.zIndex=4;
 let bar={{op:0}};
 // S1
 if(t<2.1){{
  const st=Math.floor(t*10)/10;
  ['A','B'].forEach(k=>{{$('sun'+k).style.transform=`rotate(${{t*40}}deg)`;
   $('pr'+k).style.transform=`translateY(${{-Math.abs(Math.sin(st*7))*60}}px) rotate(${{Math.sin(st*5)*5}}deg)`;
   $('b5'+k).style.transform=`rotate(${{st*90}}deg)`;}});
  document.querySelectorAll('.st').forEach((e,i)=>e.style.opacity=(Math.floor(t*8+i)%2));
  const g=seg(t,1.62,2.1), dt=Math.max(0,t-1.62);
  $('amA').style.clipPath=clipLeft(540); $('amB').style.clipPath=clipRight(540);
  $('amA').style.transform=`translate(${{-dt*500}}px,${{0.5*5200*dt*dt}}px) rotate(${{-dt*25}}deg)`;
  $('amB').style.transform=`translate(${{dt*500}}px,${{0.5*4200*dt*dt}}px) rotate(${{dt*22}}deg)`;
  ['amA','amB'].forEach(id=>$(id).style.filter=`grayscale(${{g}})`);
  op('q1',1-seg(t,1.62,1.8));
  if(t>=1.5) bar={{...BIG,op:1,d:eo(seg(t,1.5,1.62))}};
 }}
 // S2 construction + tenue
 if(t>=1.9&&t<4.6){{
  if(t>=1.9&&t<2.45) bar=mix(BIG,RULE,eio(seg(t,1.95,2.4)));
  if(t>=2.45&&t<4.0) bar={{...RULE,op:1}};
  [['g1',2.3],['g2',2.38],['g3',2.46]].forEach(([id,a])=>$(id).style.transform=`scaleX(${{eo(seg(t,a,a+.25))}})`);
  [['p1',2.45,0],['p2',2.5,-60],['p3',2.6,40],['p4',2.55,0],['p5',2.65,40],['p6',2.7,0]].forEach(([id,a,dx])=>{{const p=eo(seg(t,a,a+.3)); op(id,p); $(id).style.transform=id=='p4'?`scaleX(${{p}})`:`translate(${{dx*(1-p)}}px,${{(1-p)*40}}px)`; $(id).style.transformOrigin='0 50%';}});
  const k=seg(t,3.0,3.2), sq=t>=3.0&&t<3.35?Math.sin(seg(t,3.0,3.35)*Math.PI)*.18:0;
  op('q2',t>=3.0?1:0); $('q2').style.transform=`translateY(${{(1-eo(k))*-60}}px) scale(${{1+sq}},${{1-sq}})`;
 }}
 // S3 trois coupes
 if(t>=4.0&&t<6.5){{
  const cuts=[[4.15,4.5,'n1'],[4.85,5.2,'n2'],[5.55,5.9,'n3']];
  ['n1','n2','n3'].forEach((id,i)=>{{const [a,b]=cuts[i]; show(id,t>=a); $(id).style.zIndex=i+1; const x=lerp(-700,1800,eio(seg(t,a,b))); $(id).style.clipPath=t<b?clipLeft(x):'none'; if(t>=a&&t<b) bar={{...BIG,cx:x,op:1}};}});
  op('q3',eo(seg(t,4.3,4.5))); show('q3',t>=4.3);
 }}
 // S4 ça bouge
 if(t>=6.5&&t<9){{
  bar=mix({{...TL,cx:-600}},TL,eo(seg(t,6.5,6.85)));
  op('q4a',eo(seg(t,6.6,6.9)));
  const x0=60,x1=1020, u=seg(t,6.9,8.9), px=lerp(x0,x1,u);
  $('ph').style.left=px+'px'; $('ph').style.top='1560px'; op('ph',t>=6.85?1:0);
  [7.2,7.6,8.0,8.4].forEach((a,i)=>{{const kx=lerp(x0,x1,(a-6.9)/2); const e=$('k'+i); e.style.left=kx+'px'; e.style.top='1560px';
    const p=back(seg(t,a,a+.25)); e.style.transform=`rotate(45deg) scale(${{p*(t>=a?1:0)}})`; e.style.background=t>=a?'#2B3BFF':'#141210';}});
  const fr=Math.max(0,Math.floor((t-6.9)*25)); $('tcd').textContent=t>=6.9?'00:00:'+String(Math.floor(fr/25)).padStart(2,'0')+':'+String(fr%25).padStart(2,'0'):'';
  for(let i=0;i<9;i++){{const e=$('t'+i); const t0=7.05+i*.07; let y=0,sx=1,sy=1,o=t>=t0?1:0;
   if(t>=t0){{const q=(t-t0)%0.6, h=t-t0<1.2?1:0.35; if(q<0.42){{const r=q/0.42; y=-120*h*4*r*(1-r); sx=1-0.08*Math.sin(r*Math.PI); sy=1+0.12*Math.sin(r*Math.PI)}} else {{const r=(q-.42)/.18; const s2=Math.sin(r*Math.PI)*.22*h; sx=1+s2; sy=1-s2}}
    if(t>8.7){{y=0;sx=1;sy=1}} }}
   e.style.opacity=o; e.style.transform=`translateY(${{y}}px) scale(${{sx}},${{sy}})`;}}
 }}
 // S5 fil puis arrêt
 if(t>=9&&t<11.4){{
  const tt=Math.min(t,10.0); const off=(tt-9)*(tt-9)*1800+ (tt-9)*2600;
  for(let i=0;i<7;i++) $('fd'+i).style.top=(1950+i*720-off)+'px';
  if(t>=10.0) bar={{...BIG,op:1,d:eo(seg(t,10.0,10.1))}};
  op('fl',t>=10.08?Math.max(0,.9-5*(t-10.08)):0);
  const p=seg(t,10.15,10.35); op('q5',t>=10.15?1:0); const sq=t>=10.15&&t<10.5?Math.sin(seg(t,10.15,10.5)*Math.PI)*.12:0;
  $('q5').style.transform=`translateX(-50%) scale(${{lerp(1.3,1,back(p))*(1+sq)}},${{lerp(1.3,1,back(p))*(1-sq)}})`;
  if(t>=11.0) bar=mix(BIG,{{...LB}},eio(seg(t,11.0,11.4)));
 }}
 // S6 logo
 if(t>=11.4){{
  bar={{...LB,op:1}};
  ['N','E','U','F'].forEach((n,i)=>{{const a=11.4+i*.1, p=back(seg(t,a,a+.4)); const g=$('L'+n); g.setAttribute('transform',`translate(0 ${{(1-p)*-260}})`); g.style.opacity=t>=a?1:0;}});
  const pale=eo(seg(t,12.0,12.3)); const c=[20+(207-20)*pale,18+(198-18)*pale,16+(182-16)*pale].map(Math.round);
  document.querySelectorAll('.ll').forEach(e=>e.setAttribute('fill',`rgb(${{c}})`));
  op('q6',eo(seg(t,12.3,12.6))); op('cta',eo(seg(t,12.5,12.9))); $('cta').style.transform=`translateY(${{(1-eo(seg(t,12.5,12.9)))*40}}px)`;
 }}
 setBar(bar);
}}
render(0);
</script></body></html>'''
open('mv2.html','w').write(html)
