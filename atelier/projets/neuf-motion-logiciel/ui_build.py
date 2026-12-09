#!/usr/bin/env python3
"""Maquette de l'écran d'un logiciel de motion design (inspiration After Effects), 1080x1920.
Usage : python3 ui_build.py  -> écrit sb_f1.html ... sb_f8.html (storyboard)."""
import sys, json
sys.path.insert(0, '../../outils')
from typologo_neuf import logo

HERE = '/home/user/openclawai/atelier/projets/neuf-motion-logiciel'
FONT_U = '/tmp/claude-0/-home-user-openclawai/641ea356-eb46-5872-9e48-7187e0f060a5/scratchpad/tools/node_modules/@fontsource/unbounded/files/unbounded-latin-800-normal.woff2'
FONT_J = '/tmp/claude-0/-home-user-openclawai/641ea356-eb46-5872-9e48-7187e0f060a5/scratchpad/tools/node_modules/@fontsource/jost/files/jost-latin-500-normal.woff2'
POSTER = HERE + '/ref_coca.jpg'
S = 645 / 736.0          # échelle affiche -> aperçu
CX, CY = 217, 134        # position de la composition dans la vue
PX0, PX1 = 380, 1060     # zone des barres (10 s)
SEC = (PX1 - PX0) / 10.0

# régions de l'affiche (px d'origine 736x981) pour simuler les calques
CLIP = {
 'femme':   'polygon(0 0,420px 0,400px 330px,300px 372px,118px 372px,0 600px)',
 'canette': 'polygon(118px 372px,312px 370px,326px 560px,408px 565px,492px 690px,470px 800px,330px 852px,250px 845px,118px 838px)',
 'main':    'polygon(250px 560px,400px 560px,492px 690px,470px 800px,330px 852px,250px 845px)',
 'citron':  'ellipse(100px 100px at 608px 128px)',
 'jus':     'polygon(534px 210px,556px 210px,556px 335px,534px 335px)',
 'texte':   'polygon(440px 385px,700px 385px,700px 700px,440px 700px)',
 'logo':    'polygon(380px 735px,712px 735px,712px 960px,380px 960px)',
}
DROPS = [(455,144,5),(460,236,6),(414,237,5),(687,242,6),(585,278,8),(472,305,6),(480,365,5),(426,402,8),
         (67,331,8),(75,373,6),(88,428,6),(98,568,7),(210,840,7),(205,860,6),(235,880,6),(180,750,5)]

LAYERS = [  # nom, in, out, couleur, clé
 ('TEXTE_REAL_TASTE', 5.5, 10, '#d9a53c', 'texte'),
 ('LOGO_PICTOS',      6.8, 10, '#d9a53c', 'logo'),
 ('FLASH',            5.0, 5.2, '#e8e8e8', 'flash'),
 ('JUS',              4.2, 10, '#5fb3a5', 'jus'),
 ('CITRON',           4.0, 10, '#5fb3a5', 'citron'),
 ('MAIN',             2.5, 10, '#c97a8b', 'main'),
 ('CANETTE',          2.5, 10, '#c97a8b', 'canette'),
 ('GOUTTES',          1.0, 10, '#6b8fd1', 'gouttes'),
 ('FEMME_FLOUE',      0.0, 10, '#8f78c9', 'femme'),
 ('FOND_JAUNE',       0.0, 10, '#9a9a9a', 'fond'),
]

def css():
    return f"""
@font-face{{font-family:U;font-weight:800;src:url({FONT_U})}}
@font-face{{font-family:J;font-weight:500;src:url({FONT_J})}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#0d0d0d;font-family:Inter,'DejaVu Sans',sans-serif;color:#cfcfcf}}
.abs{{position:absolute}}
.menu{{left:0;top:0;width:1080px;height:64px;background:#2b2b2b;border-bottom:2px solid #111;display:flex;align-items:center;gap:30px;padding:0 24px;font-size:25px;color:#d8d8d8;white-space:nowrap}}
.tool{{left:0;top:64px;width:1080px;height:64px;background:#2f2f2f;border-bottom:2px solid #111;display:flex;align-items:center;gap:14px;padding:0 20px}}
.tool i{{display:block;width:44px;height:44px;border-radius:7px;background:#3a3a3a;position:relative}}
.tool i.on{{background:#4a4a4a;box-shadow:inset 0 0 0 2px #2d8ceb}}
.view{{left:0;top:128px;width:1080px;height:872px;background:#161616}}
.comp{{left:{CX}px;top:{CY}px;width:645px;height:860px;overflow:hidden;background:#000;box-shadow:0 0 0 2px #444}}
.vfoot{{left:0;top:1000px;width:1080px;height:56px;background:#2b2b2b;border-top:2px solid #111;border-bottom:2px solid #111;display:flex;align-items:center;gap:26px;padding:0 24px;font-size:23px;color:#bdbdbd}}
.vfoot b{{color:#2d8ceb;font-weight:600}}
.tl{{left:0;top:1056px;width:1080px;height:864px;background:#232323}}
.tab{{left:0;top:0;width:1080px;height:50px;background:#2b2b2b;border-bottom:2px solid #111;font-size:25px;display:flex;align-items:center;padding-left:22px;gap:14px}}
.tab span{{border-bottom:4px solid #2d8ceb;padding:9px 6px;color:#fff}}
.tc{{left:0;top:50px;width:380px;height:70px;background:#262626;font-size:40px;font-weight:600;color:#2d8ceb;padding:11px 20px;letter-spacing:.5px}}
.ruler{{left:{PX0}px;top:50px;width:{PX1-PX0+20}px;height:70px;background:#2a2a2a;border-bottom:2px solid #111}}
.row{{left:0;width:1080px;height:42px;border-bottom:1px solid #181818;font-size:24px}}
.row .nm{{position:absolute;left:112px;top:7px;white-space:nowrap}}
.row .lab{{position:absolute;left:14px;top:12px;width:18px;height:18px;border-radius:3px}}
.row .num{{position:absolute;left:42px;top:8px;color:#9a9a9a;width:34px;text-align:right;font-size:22px}}
.row .eye{{position:absolute;left:84px;top:14px;width:16px;height:14px;border:3px solid #b5b5b5;border-radius:50%}}
.bar{{position:absolute;top:6px;height:30px;border-radius:5px;opacity:.88}}
.prop{{background:#1f1f1f;color:#bdbdbd;font-size:23px}}
.prop .nm{{left:130px}}
.kf{{position:absolute;top:13px;width:16px;height:16px;background:#e9c46a;transform:rotate(45deg);box-shadow:0 0 0 1px #222}}
.ph{{width:3px;background:#2d8ceb;top:100px;height:1px}}
.phh{{background:#2d8ceb;color:#fff;font-size:21px;font-weight:600;border-radius:6px;padding:3px 9px;white-space:nowrap}}
"""

MENU = ['Fichier','Édition','Composition','Calque','Effet','Animation','Affichage','Fenêtre','Aide']

def tc(t, fps=30):
    f = int(round(t*fps)); s, ff = divmod(f, fps)
    return f"0:00:{s:02d}:{ff:02d}"

def layer_div(key, dx=0, dy=0, sc=1, op=1, blur=0, rot=0, extra=''):
    t = f"translate({dx}px,{dy}px) rotate({rot}deg) scale({sc})"
    fl = f"filter:blur({blur}px);" if blur else ''
    if key == 'femme': fl += "-webkit-mask-image:radial-gradient(ellipse 340px 380px at 190px 190px,#000 30%,transparent 100%);"

    return (f"<div class='abs' style='left:0;top:0;width:736px;height:981px;background:url({POSTER});"
            f"clip-path:{CLIP[key]};transform:{t};opacity:{op};{fl}{extra}'></div>")

def drops_svg(op=1):
    out = ''
    for x, y, r in DROPS:
        out += (f"<circle cx='{x}' cy='{y}' r='{r}' fill='rgba(255,247,200,.55)' stroke='rgba(255,255,255,.85)' stroke-width='1.5'/>"
                f"<circle cx='{x-r*.3}' cy='{y-r*.3}' r='{r*.3}' fill='#fff'/>")
    return f"<svg class='abs' style='left:0;top:0;opacity:{op}' width='736' height='981'>{out}</svg>"

def comp_preview(spec):
    """spec: dict de calques visibles avec offsets ; retourne le HTML du contenu de la composition (px d'affiche)."""
    inner = ''
    if spec.get('fond'):
        inner += "<div class='abs' style='left:0;top:0;width:736px;height:981px;background:radial-gradient(ellipse 75% 70% at 55% 38%,#f6b002 0%,#efa804 45%,#d38902 80%,#b47000 100%)'></div>"
    if 'femme' in spec: inner += layer_div('femme', **spec['femme'])
    if 'gouttes' in spec: inner += drops_svg(spec['gouttes'])
    if 'canette' in spec: inner += layer_div('canette', **spec['canette'])
    if 'main' in spec: inner += layer_div('main', **spec['main'])
    if 'jus' in spec: inner += layer_div('jus', **spec['jus'])
    if 'citron' in spec: inner += layer_div('citron', **spec['citron'])
    if 'texte' in spec: inner += layer_div('texte', **spec['texte'])
    if 'logo' in spec: inner += layer_div('logo', **spec['logo'])
    if spec.get('flash'): inner += f"<div class='abs' style='left:0;top:0;width:736px;height:981px;background:#fff;opacity:{spec['flash']}'></div>"
    if spec.get('path'): inner += spec['path']
    return f"<div class='abs' style='left:0;top:0;width:736px;height:981px;transform:scale({S});transform-origin:0 0'>{inner}</div>"

def ruler_html(ph):
    t = ''
    for i in range(11):
        x = i*SEC
        t += f"<div class='abs' style='left:{x}px;top:36px;width:2px;height:34px;background:#777'></div>"
        t += f"<div class='abs' style='left:{x+6}px;top:8px;font-size:21px;color:#aaa'>{i}s</div>"
    t += f"<div class='abs' style='left:0;top:0;width:{ph*SEC+0}px;height:6px;background:#3fa34d'></div>"   # aperçu RAM (vert)
    t += "<div class='abs' style='left:0;top:6px;width:680px;height:8px;background:#4b4b4b;border-radius:4px'></div>"  # zone de travail
    return f"<div class='abs ruler'>{t}</div>"

def timeline(ph, visible, selected, keys, graph=False, extra_bottom=''):
    """ph: temps playhead (s de la compo) ; visible: noms visibles ; selected: nom ; keys: {nom: {prop: [t,...]}}"""
    y = 120
    rows = ''
    for i, (nm, tin, tout, col, k) in enumerate(LAYERS):
        if nm not in visible: continue
        sel = (nm == selected)
        bg = '#3b4b63' if sel else ('#262626' if i % 2 == 0 else '#292929')
        rows += (f"<div class='abs row' style='top:{y}px;background:{bg}'>"
                 f"<div class='lab' style='background:{col}'></div><div class='num'>{i+1}</div><div class='eye'></div>"
                 f"<div class='nm' style='color:{'#fff' if sel else '#d0d0d0'}'>{nm}</div>"
                 f"<div class='bar' style='left:{PX0+tin*SEC}px;width:{max(8,(tout-tin)*SEC)}px;background:{col}'></div></div>")
        y += 42
        if sel and nm in keys:
            for prop, ts in keys[nm].items():
                kf = ''.join(f"<div class='kf' style='left:{PX0+t*SEC-8}px'></div>" for t in ts)
                rows += (f"<div class='abs row prop' style='top:{y}px'><div class='nm'>▸ {prop}</div>"
                         f"<div class='abs' style='left:{PX0}px;top:20px;width:680px;height:2px;background:#3a3a3a'></div>{kf}</div>")
                y += 42
    px = PX0 + ph*SEC
    phh = (f"<div class='abs ph' style='left:{px-1}px;top:110px;height:{1700-1056-110}px'></div>"
           f"<div class='abs phh' style='left:{px-46}px;top:112px'>{tc(ph)}</div>") if True else ''
    g = ''
    if graph: g = graph_editor()
    return (f"<div class='abs tl'><div class='abs tab'><span>COCA_ZERO_10s</span><span style='color:#888;border:none'>File d'attente de rendu</span></div>"
            f"<div class='abs tc'>{tc(ph)}</div>{ruler_html(ph)}{rows}"
            f"<div class='abs' style='left:{PX0-1}px;top:120px;width:2px;height:{1700-1056-120}px;background:#111'></div>"
            f"{phh}{g}{extra_bottom}</div>")

def graph_editor():
    # éditeur de courbes : courbe de vitesse avec dépassement (rebond) du calque sélectionné
    pts = "M 40 150 C 150 150 230 20 330 24 C 400 28 440 44 520 40 C 580 38 640 40 660 40"
    return (f"<div class='abs' style='left:0;top:650px;width:1080px;height:214px;background:#1a1a1a;border-top:2px solid #111'>"
            f"<div class='abs' style='left:14px;top:8px;font-size:21px;color:#999'>Éditeur de courbes · Vitesse</div>"
            f"<svg class='abs' style='left:{PX0-30}px;top:14px' width='700' height='190'>"
            + ''.join(f"<line x1='40' x2='660' y1='{y}' y2='{y}' stroke='#2c2c2c'/>" for y in (40,95,150))
            + f"<path d='{pts}' fill='none' stroke='#e9c46a' stroke-width='5'/>"
            "<circle cx='40' cy='150' r='9' fill='#e9c46a'/><circle cx='330' cy='24' r='9' fill='#e9c46a'/><circle cx='660' cy='40' r='9' fill='#e9c46a'/>"
            "<line x1='40' y1='150' x2='150' y2='150' stroke='#2d8ceb' stroke-width='3'/><circle cx='150' cy='150' r='7' fill='#2d8ceb'/>"
            "<line x1='330' y1='24' x2='230' y2='20' stroke='#2d8ceb' stroke-width='3'/><circle cx='230' cy='20' r='7' fill='#2d8ceb'/>"
            "</svg></div>")

def ui(ph, spec, visible, selected, keys, graph=False, vfoot='', extra_comp='', extra_bottom='', extra_top='', comp_style=''):
    menu = ''.join(f"<span>{m}</span>" for m in MENU)
    ic = ["<path d='M10 6l0 24 6-6 5 10 4-2-5-10 9 0z' fill='#cfcfcf'/>",
          "<path d='M12 24V12a2 2 0 014 0v7m0-9a2 2 0 014 0v8m0-6a2 2 0 014 0v9c0 6-3 9-8 9s-8-4-8-8v-3a2 2 0 014 0' fill='none' stroke='#cfcfcf' stroke-width='2.4'/>",
          "<circle cx='17' cy='17' r='8' fill='none' stroke='#cfcfcf' stroke-width='3'/><path d='M23 23l9 9' stroke='#cfcfcf' stroke-width='3.5'/>",
          "<path d='M30 20a10 10 0 11-4-8' fill='none' stroke='#cfcfcf' stroke-width='3'/><path d='M28 6l1 8-8 0z' fill='#cfcfcf'/>",
          "<rect x='5' y='12' width='20' height='16' rx='3' fill='none' stroke='#cfcfcf' stroke-width='2.8'/><path d='M26 18l9-5v14l-9-5z' fill='#cfcfcf'/>",
          "<rect x='7' y='9' width='22' height='22' fill='none' stroke='#cfcfcf' stroke-width='2.5' stroke-dasharray='4 3'/><circle cx='18' cy='20' r='3' fill='#cfcfcf'/>",
          "<path d='M8 32l4-12 14-14 6 6-14 14z' fill='none' stroke='#cfcfcf' stroke-width='2.8'/>",
          "<path d='M8 9h24M20 9v24' stroke='#cfcfcf' stroke-width='4.5'/>",
          "<path d='M10 32c0-8 4-8 6-12s6-10 12-12l2 2c-2 6-8 10-12 12s-4 8-8 10z' fill='#cfcfcf'/>",
          "<circle cx='20' cy='14' r='6' fill='#cfcfcf'/><path d='M20 20v14' stroke='#cfcfcf' stroke-width='3'/>"]
    tools = ''.join(f"<i class='{'on' if k==0 else ''}'><svg width='44' height='44' viewBox='0 0 40 40'>{g}</svg></i>" for k, g in enumerate(ic))
    return (f"<!doctype html><meta charset='utf-8'><style>{css()}</style>"
            f"<div class='abs menu'><b style='color:#7b61ff;font-size:30px'>◆</b>{menu}</div>"
            f"<div class='abs tool'>{tools}<div style='margin-left:auto;font-size:23px;color:#aaa'>Aligner</div></div>"
            f"<div class='abs view'></div>"
            f"<div class='abs comp' style='{comp_style}'>{comp_preview(spec)}{extra_comp}</div>"
            f"<div class='abs vfoot'><span>50 %</span><span>Complet</span><span>Caméra active</span><span style='margin-left:auto'><b>{tc(ph)}</b></span>{vfoot}</div>"
            f"{timeline(ph, visible, selected, keys, graph, extra_bottom)}{extra_top}")

def mp_path(d, pts):
    """chemin de mouvement + images clés (carrés) dans l'espace affiche"""
    sq = ''.join(f"<rect x='{x-9}' y='{y-9}' width='18' height='18' fill='#fff' stroke='#2d8ceb' stroke-width='3'/>" for x, y in pts)
    return (f"<svg class='abs' style='left:0;top:0' width='736' height='981'><path d='{d}' fill='none' stroke='#fff' stroke-width='3' stroke-dasharray='10 8' opacity='.9'/>{sq}</svg>")

ALL = [l[0] for l in LAYERS]
def vis(*names): return [n for n in ALL if n in names]
base = {'fond': True}

def frames():
    F = {}
    # F1 : projet vide
    F[1] = ui(0.0, {}, [], None, {}, extra_comp="<div class='abs' style='left:0;top:0;width:645px;height:860px;background:repeating-conic-gradient(#222 0 25%,#2a2a2a 0 50%) 0 0/40px 40px'></div>")
    # F2 : fond + visage
    F[2] = ui(2.0, {'fond': True, 'femme': dict(sc=1.03)}, vis('FEMME_FLOUE','FOND_JAUNE'), 'FEMME_FLOUE',
              {'FEMME_FLOUE': {'Échelle': [0, 10], 'Opacité': [0, 1]}}, graph=True)
    # F3 : gouttes + canette + main
    path = mp_path('M 230 1250 C 230 1000 235 700 232 600', [(230,1250),(232,600)])
    F[3] = ui(3.0, {'fond': True, 'femme': dict(sc=1.04), 'gouttes': .9, 'canette': dict(dy=190), 'main': dict(dy=190), 'path': path},
              vis('FEMME_FLOUE','FOND_JAUNE','GOUTTES','CANETTE','MAIN'), 'CANETTE',
              {'CANETTE': {'Position': [2.5, 3.5], 'Rotation': [2.5, 3.2, 3.5]}}, graph=True)
    # F4 : citron + jus
    path = mp_path('M 800 -140 C 760 0 700 60 610 128', [(800,-140),(610,128)])
    F[4] = ui(4.6, {'fond': True, 'femme': dict(sc=1.05), 'gouttes': 1, 'canette': dict(), 'main': dict(), 'jus': dict(op=.9), 'citron': dict(dx=40, dy=-60, rot=14), 'path': path},
              vis('FEMME_FLOUE','FOND_JAUNE','GOUTTES','CANETTE','MAIN','CITRON','JUS'), 'CITRON',
              {'CITRON': {'Position': [4.0, 4.6, 5.0], 'Rotation': [4.0, 5.0]}}, graph=True)
    # F5 : texte + logo, lecture
    F[5] = ui(5.2, {'fond': True, 'femme': dict(sc=1.06), 'gouttes': 1, 'canette': dict(), 'main': dict(), 'jus': dict(), 'citron': dict(), 'texte': dict(dy=14, op=.6), 'flash': .35},
              vis('TEXTE_REAL_TASTE','FLASH','JUS','CITRON','MAIN','CANETTE','GOUTTES','FEMME_FLOUE','FOND_JAUNE'), 'FLASH',
              {'FLASH': {'Opacité': [5.0, 5.07, 5.2]}}, graph=False, vfoot="<span style='color:#3fa34d'>▶ Aperçu RAM</span>")
    # F6 : rendu terminé
    full = {'fond': True, 'femme': dict(sc=1.06), 'gouttes': 1, 'canette': dict(), 'main': dict(), 'jus': dict(), 'citron': dict(), 'texte': dict(), 'logo': dict()}
    rq = ("<div class='abs' style='left:0;top:120px;width:1080px;height:744px;background:#232323'>"
          "<div class='abs' style='left:30px;top:26px;font-size:30px;color:#fff;font-weight:600'>File d'attente de rendu</div>"
          "<div class='abs' style='left:30px;top:90px;font-size:25px;color:#bbb;line-height:1.7'>COCA_ZERO_10s<br>Sortie : H.264 · 1080 × 1440 · 30 i/s · 0:00:10:00</div>"
          "<div class='abs' style='left:30px;top:250px;width:1020px;height:56px;background:#3a3a3a;border-radius:8px'><div style='width:100%;height:100%;background:linear-gradient(90deg,#2d8ceb,#4aa3ff);border-radius:8px'></div></div>"
          "<div class='abs' style='left:30px;top:330px;font-size:34px;color:#fff;font-weight:600'>100 % · Rendu terminé</div></div>")
    F[6] = ui(10.0, full, ALL, None, {}, extra_bottom=rq, vfoot="<span style='color:#3fa34d'>● Rendu</span>")
    return F


WA = "<svg width='46' height='46' viewBox='0 0 24 24' fill='#F3EDE2'><path d='M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.3 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.6 1.9 1.1 1 2 1.3 2.3 1.4.3.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.4.2.5.3.1.2.1.7-.1 1.2z'/></svg>"

def final_frame(t=5.3):
    """Résultat plein écran : la pub de 10 s occupe la largeur, 1080x1440, l'interface a disparu."""
    sc = 1080/736.0
    sweep = "<div class='abs' style='left:-300px;top:0;width:260px;height:1700px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);transform:rotate(18deg) translateX(780px);mix-blend-mode:screen'></div>"
    return (f"<!doctype html><meta charset='utf-8'><style>{css()}</style>"
            f"<div class='abs' style='left:0;top:0;width:1080px;height:1440px;overflow:hidden'>"
            f"<div class='abs' style='left:0;top:0;width:736px;height:981px;transform:scale({sc});transform-origin:0 0;background:url({POSTER})'></div>{sweep}"
            f"<div class='abs' style='left:0;top:0;width:1080px;height:1440px;background:#fff;opacity:.18'></div></div>"
            f"<div class='abs' style='left:60px;top:1560px;width:960px;height:8px;background:#2a2a2a;border-radius:4px'><div style='width:{t*9.6}%;height:100%;background:#F3EDE2;border-radius:4px'></div></div>"
            f"<div class='abs' style='left:60px;top:1600px;font-size:30px;color:#9a9a9a;font-weight:500'>{tc(t)} / 0:00:10:00</div>")

def sign_frame():
    lg = logo(150, 520, 780, '#F3EDE2', '#8f97f0', '#2B3BFF', bar=(40,262))
    return (f"<!doctype html><meta charset='utf-8'><style>{css()}"
            "html,body{background:#141210}.ph2{font-family:J;font-weight:500;color:#F3EDE2}</style>"
            f"{lg}"
            "<div class='abs ph2' style='left:90px;top:900px;width:900px;font-size:76px;line-height:1.12'>Ce que tu viens de voir, on le fait pour toi.</div>"
            f"<div class='abs' style='left:90px;top:1330px;font-family:U;font-weight:800;font-size:38px;color:#8f97f0;letter-spacing:1px'>VISUELS &amp; MOTION DESIGN</div>"
            f"<div class='abs ph2' style='left:90px;top:1420px;font-size:64px;display:flex;align-items:center;gap:20px'>{WA}682 61 12 16</div>")

if __name__ == '__main__':
    F = frames(); F[7] = final_frame(); F[8] = sign_frame()
    for n, h in F.items():
        open(f"{HERE}/sb_f{n}.html", 'w').write(h)
    print('ok')
