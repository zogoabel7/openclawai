# Génère les planches RED-MAKE (3 variantes) en HTML, rendues ensuite par atelier/render.js
import re, pathlib
D=pathlib.Path(__file__).parent
FS='../../../tools/node_modules/@fontsource/'
s=(D/'arbre.svg').read_text()
vb=re.search(r'viewBox="([^"]+)"',s).group(1)
g=s[s.index('<g'):s.rindex('</svg>')]
SYM=f'<svg width="0" height="0" style="position:absolute"><symbol id="arbre" viewBox="{vb}">{g}</symbol></svg>'
W,H=[float(v) for v in vb.split()[2:]]
R=W/H
def arbre(h,col,extra=''):
    return f'<svg style="height:{h}px;width:{h*R:.1f}px;color:{col};display:block;{extra}"><use href="#arbre"/></svg>'
fonts=''.join(f'<link rel="stylesheet" href="{FS}{f}">' for f in
 ['cormorant-garamond/500.css','cormorant-garamond/600.css','cormorant-garamond/500-italic.css','cormorant-garamond/400-italic.css',
  'jost/400.css','jost/500.css','jost/600.css','manrope/500.css','manrope/700.css','manrope/800.css','instrument-serif/400-italic.css'])
TAG1,TAG2='Pour un management humain','épanouissant et efficace'

# ---------- lockups ----------
def A(fond,arb,txt,acc,s=1.0,tag=None):
    tag=tag or acc
    return f'''<div style="display:flex;flex-direction:column;align-items:center;gap:{18*s}px">
 {arbre(330*s,arb)}
 <div style="width:{64*s}px;height:{1.5*s}px;background:{acc};margin-top:{14*s}px"></div>
 <div style="font:600 {78*s}px 'Cormorant Garamond';letter-spacing:.16em;margin-right:-.16em;color:{txt};line-height:1">RED-MAKE</div>
 <div style="font:italic 500 {30*s}px/1.3 'Cormorant Garamond';color:{tag};text-align:center;letter-spacing:.02em">{TAG1}<br>{TAG2}</div></div>'''

def B_sceau(d,arb,ring,acc):
    r=d/2; rt=r-d*0.085
    txt='POUR UN MANAGEMENT HUMAIN ✦ ÉPANOUISSANT ET EFFICACE ✦ '
    return f'''<svg width="{d}" height="{d}" viewBox="0 0 {d} {d}" style="display:block;overflow:visible">
 <defs><path id="cercle{d}" d="M {r} {r} m -{rt} 0 a {rt} {rt} 0 1 1 {2*rt} 0 a {rt} {rt} 0 1 1 -{2*rt} 0"/></defs>
 <circle cx="{r}" cy="{r}" r="{r-1}" fill="none" stroke="{ring}" stroke-width="{d*0.006}"/>
 <circle cx="{r}" cy="{r}" r="{r-d*0.15}" fill="none" stroke="{ring}" stroke-width="{d*0.003}"/>
 <text style="font:500 {d*0.043}px Jost;letter-spacing:{d*0.0105}px" fill="{ring}"><textPath href="#cercle{d}" textLength="{2*3.14159*rt*0.985}" lengthAdjust="spacing">{txt}</textPath></text>
 <circle cx="{r}" cy="{d-d*0.15}" r="{d*0.012}" fill="{acc}"/>
 <svg x="{r-d*0.27*R}" y="{d*0.215}" width="{d*0.54*R}" height="{d*0.54}" style="color:{arb}"><use href="#arbre" width="100%" height="100%"/></svg>
</svg>'''
def B(fond,arb,ring,acc,txt,s=1.0):
    return f'''<div style="display:flex;flex-direction:column;align-items:center;gap:{40*s}px">
 {B_sceau(int(560*s),arb,ring,acc)}
 <div style="font:600 {64*s}px Jost;letter-spacing:.38em;margin-right:-.38em;color:{txt};line-height:1">RED<span style="color:{acc}">·</span>MAKE</div></div>'''

def C(fond,arb,txt,acc,s=1.0):
    return f'''<div style="display:flex;align-items:flex-end;gap:{26*s}px">
 {arbre(300*s,arb)}
 <div style="padding-bottom:{6*s}px">
  <div style="font:800 {108*s}px/0.86 Manrope;letter-spacing:-.045em;color:{txt}">RED<br>MAKE<span style="color:{acc}">.</span></div>
  <div style="width:{46*s}px;height:{4*s}px;background:{acc};margin:{22*s}px 0 {16*s}px"></div>
  <div style="font:500 {20*s}px/1.35 Manrope;color:{txt};opacity:.78;letter-spacing:.01em">{TAG1}<br>{TAG2}</div></div></div>'''

V={
 'A':dict(nom='Héritage',fond='#F4EEE3',enc='#1C1714',acc='#A9823A',prim='#7A2612',
   pal=[('#F4EEE3','Crème lin',60),('#7A2612','Terre de Sienne',30),('#A9823A','Or vieilli',10)],
   typo='Cormorant Garamond 600 · capitales espacées<br>Cormorant italique pour la signature',
   idee="L'arbre garde sa couleur terre d'origine, épuré. Un nom gravé comme sur une plaque de cabinet. Sobre, institutionnel, rassurant pour un DRH.",
   lock=lambda s=1:A('#F4EEE3','#7A2612','#7A2612','#A9823A',s,'#7A2612'),
   inv=lambda s=1:A('#7A2612','#F4EEE3','#F4EEE3','#D9B56A',s,'#F4EEE3'),
   mono=lambda s=1:A('#fff','#1C1714','#1C1714','#1C1714',s),
   inv_fond='#7A2612', mono_fond='#FFFFFF',
   av=('#7A2612','#F4EEE3')),
 'B':dict(nom='Sceau',fond='#1F3B30',enc='#F2ECE0',acc='#C9824F',prim='#F2ECE0',
   pal=[('#1F3B30','Vert forêt',60),('#F2ECE0','Écorce claire',30),('#C9824F','Cuivre',10)],
   typo='Jost 500–600 · capitales très espacées<br>Signature gravée en couronne',
   idee="On garde le cercle d'origine mais on en fait un vrai sceau : la signature tourne autour de l'arbre. Le vert du nom d'origine devient l'environnement.",
   lock=lambda s=1:B('#1F3B30','#F2ECE0','#F2ECE0','#C9824F','#F2ECE0',s),
   inv=lambda s=1:B('#F2ECE0','#1F3B30','#1F3B30','#B5652F','#1F3B30',s),
   mono=lambda s=1:B('#fff','#141210','#141210','#141210','#141210',s),
   inv_fond='#F2ECE0', mono_fond='#FFFFFF',
   av=('#1F3B30','#F2ECE0')),
 'C':dict(nom='Contemporain',fond='#EFE9DF',enc='#161311',acc='#C8361B',prim='#C8361B',
   pal=[('#EFE9DF','Papier',60),('#161311','Encre',30),('#C8361B','Rouge RED',10)],
   typo='Manrope 800 · serré, moderne<br>Manrope 500 pour la signature',
   idee="Le « RED » du nom devient la couleur de l'arbre. Nom massif en deux lignes, point final rouge : une marque de conseil d'aujourd'hui, directe.",
   lock=lambda s=1:C('#EFE9DF','#C8361B','#161311','#C8361B',s),
   inv=lambda s=1:C('#161311','#E2482A','#EFE9DF','#E2482A',s),
   mono=lambda s=1:C('#fff','#161311','#161311','#161311',s),
   inv_fond='#161311', mono_fond='#FFFFFF',
   av=('#C8361B','#EFE9DF')),
}

def page(body,w,h,bg='#E9E4DB'):
    return f'''<!doctype html><meta charset="utf-8">{fonts}<style>*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{w}px;height:{h}px;background:{bg};overflow:hidden;font-family:Manrope;position:relative}}
.mt{{font:500 15px Jost;letter-spacing:.22em;text-transform:uppercase}}
.grain{{position:absolute;inset:0;pointer-events:none;opacity:.10;mix-blend-mode:multiply;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='220' height='220' filter='url(%23n)'/></svg>")}}
</style>{SYM}{body}</html>'''

def centre(contenu,fond,w,h,extra=''):
    return f'<div style="width:{w}px;height:{h}px;background:{fond};display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden;{extra}">{contenu}</div>'

def avatar(k,d=220):
    f,a=V[k]['av']
    if k=='B' and d>=150:
        inner=B_sceau(int(d*0.86),a,a,a)
    else:
        inner=arbre(d*0.70,a)
    return f'<div style="width:{d}px;height:{d}px;border-radius:50%;background:{f};display:flex;align-items:center;justify-content:center;overflow:hidden">{inner}</div>'

def carte(k):
    v=V[k]
    recto=centre(v['lock'](0.42),v['fond'],420,250,'border-radius:6px;box-shadow:0 30px 50px -18px rgba(0,0,0,.45),0 2px 4px rgba(0,0,0,.15);transform:rotate(-4deg)')
    vfond=v['inv_fond']
    verso=f'''<div style="width:420px;height:250px;background:{vfond};border-radius:6px;box-shadow:0 30px 50px -18px rgba(0,0,0,.45);transform:rotate(3deg) translate(150px,-150px);padding:34px 38px;color:{'#F2ECE0' if k!='B' else '#1F3B30'};display:flex;flex-direction:column;justify-content:space-between">
 <div style="font:600 22px Jost;letter-spacing:.06em">Prénom Nom</div><div style="font:500 13px Jost;letter-spacing:.2em;text-transform:uppercase;opacity:.75">Consultante RH · coach</div>
 <div style="font:400 14px/1.6 Jost;opacity:.85">+237 6XX XX XX XX<br>contact@red-make.xx</div></div>'''
    return f'<div style="position:relative;width:600px;height:420px;padding:110px 0 0 20px">{verso.replace("transform:","position:absolute;left:40px;top:40px;transform:")}<div style="position:absolute;left:20px;top:150px">{recto}</div></div>'

def planche(k):
    v=V[k]; W_,H_=1080,1920
    sw=''.join(f'<div style="flex:{p};background:{c};height:86px;padding:12px 14px;color:{"#F4EEE3" if c in("#7A2612","#1F3B30","#161311","#C8361B","#A9823A","#C9824F") else "#1C1714"};display:flex;flex-direction:column;justify-content:space-between"><span class="mt" style="font-size:11px">{n}</span><span style="font:500 13px Jost;white-space:nowrap">{c} · {p}%</span></div>' for c,n,p in v['pal'])
    body=f'''
<div style="position:absolute;left:60px;top:54px;right:60px;display:flex;justify-content:space-between;color:#1C1714">
 <div class="mt">RED-MAKE — refonte du logo</div><div class="mt">Variante {k} / 3</div></div>
<div style="position:absolute;left:60px;top:96px;font:italic 400 92px/1 'Instrument Serif';color:#1C1714">{v['nom']}</div>
<div style="position:absolute;left:60px;top:205px">{centre(v['lock'](1.0 if k!='C' else 1.3),v['fond'],960,860)}</div>
<div style="position:absolute;left:60px;top:1085px;display:flex;gap:20px">
 {centre(v['inv'](0.40),v['inv_fond'],470,330)}{centre(v['mono'](0.40),v['mono_fond'],470,330,'outline:1px solid #d6cfc3')}</div>
<div style="position:absolute;left:60px;top:1438px;display:flex;gap:16px;align-items:center">
 {avatar(k,180)}{avatar(k,96)}{avatar(k,48)}
 </div><div class="mt" style="position:absolute;left:60px;top:1640px;font-size:11px;color:#6d655c">Avatar · 180 · 96 · 48 px · WhatsApp / LinkedIn</div>
<div style="position:absolute;left:600px;top:1448px;width:420px;font:500 17px/1.5 Jost;color:#2a241f">
 <div class="mt" style="font-size:11px;color:#8a8177;margin-bottom:10px">L'idée</div>{v['idee']}
 <div class="mt" style="font-size:11px;color:#8a8177;margin:18px 0 8px">Typographie</div><div style="font-size:15px">{v['typo']}</div></div>
<div style="position:absolute;left:60px;right:60px;top:1700px;display:flex;gap:0">{sw}</div>
<div style="position:absolute;left:60px;right:60px;bottom:46px;display:flex;justify-content:space-between;color:#8a8177"><div class="mt" style="font-size:11px">Arbre d'origine conservé · redessiné en vectoriel</div><div class="mt" style="font-size:11px">NEUF</div></div>
<div class="grain"></div>'''
    return page(body,W_,H_)

def seul(k,which):
    v=V[k]; fond={'lock':v['fond'],'inv':v['inv_fond'],'mono':v['mono_fond']}[which]
    return page(centre(v[which](1.55 if k=='A' else 1.0),fond,1400,1400),1400,1400,fond)

for k in V:
    (D/f'rendus/planche_{k}.html').write_text(planche(k))
    for w in ('lock','inv','mono'):
        (D/f'rendus/{k}_{w}.html').write_text(seul(k,w))
# planche de comparaison
cmp=''.join(f'<div style="position:absolute;left:60px;top:{170+i*575}px">{centre(V[k]["lock"](0.55 if k!="B" else 0.62),V[k]["fond"],960,545)}<div class="mt" style="position:absolute;left:22px;top:20px;font-size:12px;color:{V[k]["enc"]};opacity:.7">{k} · {V[k]["nom"]}</div></div>' for i,k in enumerate('ABC'))
(D/'rendus/comparaison.html').write_text(page(f'<div style="position:absolute;left:60px;top:58px;right:60px;display:flex;justify-content:space-between;align-items:flex-end"><div style="font:italic 400 70px/1 \'Instrument Serif\'">Trois directions</div><div class="mt" style="font-size:13px">RED-MAKE · refonte</div></div>{cmp}<div class="grain"></div>',1080,1920))
print('ok')
