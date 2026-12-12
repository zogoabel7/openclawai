# Couverture magazine SOLAIRE pour Safoura : python3 couverture.py -> couverture_story.html / couverture_post.html
import sys; sys.path.insert(0,'../../outils')
from typologo_neuf import logo
FS='../../tools/node_modules/@fontsource/'
fonts=''.join(f'<link rel="stylesheet" href="{FS}{f}">' for f in ['dm-serif-display/400.css','cormorant-garamond/500-italic.css','cormorant-garamond/600-italic.css','jost/400.css','jost/500.css','jost/600.css'])
CR,OR='#F3EBD8','#EBB75C'
def html(W,H,sig_top,ph_w,ph_top,ph_left,mast_top,mast_size,name_top,lines_top):
    bars=''.join(f'<i style="display:inline-block;width:{w}px;height:46px;background:#141210;margin-right:{m}px"></i>' for w,m in [(2,1),(1,2),(3,1),(1,1),(2,3),(1,1),(3,2),(1,1),(2,1),(1,3),(3,1),(1,2),(2,1),(1,1),(3,2),(2,1),(1,1),(2,2),(1,1),(3,1)])
    return f'''<!doctype html><meta charset="utf-8">{fonts}<style>*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;color:{CR};font-family:Jost;
background:radial-gradient(120% 70% at 85% 30%,#6f8f5f 0%,#4b6a40 35%,#2d4225 75%,#1f2e1a 100%)}}
.mt{{font:500 17px Jost;letter-spacing:.24em;text-transform:uppercase}}
.l{{position:absolute;width:270px}} .l b{{display:block;font:600 15px Jost;letter-spacing:.22em;text-transform:uppercase;color:{OR};margin-bottom:6px}}
.l span{{font:italic 500 34px/1.05 'Cormorant Garamond'}}
.grain{{position:absolute;inset:0;opacity:.16;mix-blend-mode:overlay;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='260' height='260' filter='url(%23n)'/></svg>")}}
@font-face{{font-family:U;font-weight:800;src:url({FS}unbounded/files/unbounded-latin-800-normal.woff2)}}</style>
<div style="position:absolute;inset:0;background:linear-gradient(115deg,transparent 52%,rgba(255,214,140,.16) 60%,transparent 70%)"></div>
<div class="mt" style="position:absolute;left:56px;right:56px;top:{mast_top-44}px;display:flex;justify-content:space-between;font-size:15px"><span>N°01 · Décembre 2026</span><span>Édition Golden Hour</span></div>
<div style="position:absolute;left:0;right:0;top:{mast_top}px;text-align:center;font:400 {mast_size}px/0.8 'DM Serif Display';letter-spacing:-.035em;color:{CR}">SOLAIRE</div>
<img src="safoura_x2.png" style="position:absolute;left:{ph_left}px;top:{ph_top}px;width:{ph_w}px;filter:drop-shadow(0 30px 40px rgba(10,20,8,.35)) saturate(1.05) contrast(1.04)">
<div class="l" style="right:52px;top:{lines_top}px;text-align:right"><b>Golden hour</b><span>La lumière<br>lui appartient</span></div>
<div class="l" style="right:52px;top:{lines_top+200}px;text-align:right"><b>Portrait</b><span>Les yeux fermés,<br>elle voit plus loin</span></div>
<div class="l" style="right:52px;top:{lines_top+400}px;text-align:right"><b>Sans filtre</b><span>Le naturel<br>comme signature</span></div>
<div style="position:absolute;left:52px;top:{name_top}px">
 <div class="mt" style="color:{OR};font-size:16px;margin-bottom:4px;text-shadow:0 1px 10px rgba(0,0,0,.8)">En couverture</div>
 <div style="font:italic 600 {int(mast_size*0.52)}px/0.9 'Cormorant Garamond';color:{CR};text-shadow:0 4px 30px rgba(0,0,0,.35)">Safoura</div></div>
<div style="position:absolute;right:52px;bottom:56px;background:{CR};padding:10px 12px 6px;color:#141210;text-align:center">
 <div style="white-space:nowrap;line-height:0">{bars}</div><div style="font:500 11px Jost;letter-spacing:.18em;margin-top:6px">PRIX : INESTIMABLE</div></div>
<div style="position:absolute;right:52px;top:{sig_top}px;width:330px;height:120px">
 {logo(330-52-170-8,0,170,'#8f97f0',CR,'#2B3BFF',bar=(40,262))}
 <div style="position:absolute;right:0;top:52px;text-align:right;font:500 13px/1.6 Jost;letter-spacing:.2em;text-transform:uppercase;color:{CR};white-space:nowrap">Visuels &amp; motion design<br><span style="color:{OR}">+237 682 61 12 16</span></div></div>
<div class="grain"></div></html>'''
open('couverture_story_neuf.html','w').write(html(1080,1920,150,1240,420,-140,330,262,1520,820))
open('couverture_post_neuf.html','w').write(html(1080,1350,1060,920,232,-70,150,236,1010,520))
