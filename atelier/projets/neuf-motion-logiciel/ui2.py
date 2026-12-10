#!/usr/bin/env python3
"""Maquette réaliste v2 : barre de titre avec l'icône Ae, onglets d'espace de travail, panneau Projet à gauche, panneau Propriétés à droite."""
import ui_build as B
B.S = 570/736.0
AE = ("<svg width='40' height='40' viewBox='0 0 40 40'><rect x='1' y='1' width='38' height='38' rx='9' fill='#00005B' stroke='#9999FF' stroke-width='1.6'/>"
      "<text x='20' y='27' text-anchor='middle' font-family='Inter' font-weight='700' font-size='20' fill='#9999FF' letter-spacing='-1'>Ae</text></svg>")
OVR = """<style>
.menu{top:56px!important;height:52px!important;font-size:24px!important;gap:26px!important}.menu b{display:none}
.tool{top:152px!important;height:60px!important}
.view{top:212px!important;height:788px!important;background:#171717!important}
.comp{left:255px!important;top:226px!important;width:570px!important;height:760px!important}
.t2{left:0;top:0;width:1080px;height:56px;background:#1e1e1e;border-bottom:1px solid #000;display:flex;align-items:center;gap:14px;padding:0 18px;font-size:23px;color:#b9b9b9}
.t2 .dots i{display:inline-block;width:16px;height:16px;border-radius:50%;margin-right:8px}
.ws{left:0;top:108px;width:1080px;height:44px;background:#262626;border-bottom:1px solid #111;display:flex;align-items:center;gap:6px;padding:0 14px;font-size:22px;color:#a9a9a9;white-space:nowrap}
.ws span{padding:5px 12px;border-radius:6px}.ws .on{background:#383838;color:#fff}
.pnl{top:212px;height:788px;background:#232323;border:1px solid #111;font-size:21px;color:#c3c3c3;overflow:hidden}
.pnl .hd{height:42px;background:#2b2b2b;border-bottom:1px solid #111;padding:9px 12px;font-size:21px;color:#e8e8e8}
.pnl .it{height:58px;display:flex;align-items:center;gap:10px;padding:0 10px;border-bottom:1px solid #1b1b1b;white-space:nowrap;font-size:20px}
.pnl .th{width:40px;height:40px;border-radius:5px;flex:none;background:#444}
.pnl .sub{color:#8b8b8b;font-size:17px}
.pr{height:40px;display:flex;justify-content:space-between;align-items:center;padding:0 12px;border-bottom:1px solid #1b1b1b;font-size:20px}
.pr b{color:#5aa9ff;font-weight:500}
</style>"""

def panels(sel, ph):
    t = ph/10.0
    proj = ("<div class='abs pnl' style='left:0;width:245px'><div class='hd'>Projet</div>"
            "<div style='padding:8px 10px'><div style='background:#1a1a1a;border-radius:6px;padding:6px 10px;font-size:19px;color:#777'>⌕  Rechercher</div></div>"
            + ''.join(f"<div class='it'><div class='th' style='background:{c}'></div><div>{n}<div class='sub'>{s}</div></div></div>" for n, s, c in [
                ('COCA_ZERO_10s', '1080×1440 · 30 i/s', '#6a5a9a'), ('FEMME.psd', '1086×1448', '#b27d12'),
                ('CANETTE.png', '480×641 · alpha', '#d9b310'), ('MAIN.png', '420×520 · alpha', '#8a5a3a'),
                ('CITRON.png', '220×220 · alpha', '#e6cf6a'), ('GOUTTES.png', '64×64 · alpha', '#8fa8c8'),
                ('MUSIQUE.wav', '0:24 · 48 kHz', '#2f6f6a')])
            + "</div>")
    rows = [('Position', f'540,{int(900-380*min(1,t*2)):d}'), ('Échelle', f'{100+4*t:.1f} %'), ('Rotation', f'0x{(-6+6*min(1,t*2.5)):+.1f}°'), ('Opacité', '100 %')]
    prop = (f"<div class='abs pnl' style='left:835px;width:245px'><div class='hd'>Propriétés</div>"
            f"<div style='padding:10px 12px;color:#fff;font-size:21px'>{sel or 'COCA_ZERO_10s'}</div>"
            "<div class='pr' style='background:#2a2a2a;color:#e8e8e8'><span>▾ Transformer</span><span style='color:#777'>Réinit.</span></div>"
            + ''.join(f"<div class='pr'><span>{k}</span><b>{v}</b></div>" for k, v in rows)
            + "<div class='pr' style='background:#2a2a2a;color:#e8e8e8;margin-top:14px'><span>▸ Effets</span></div>"
            "<div class='pr'><span>Flou gaussien</span><b>0,0</b></div><div class='pr'><span>Exposition</span><b>+0,2</b></div>"
            "<div class='pr' style='background:#2a2a2a;color:#e8e8e8;margin-top:14px'><span>▸ Aperçu</span></div>"
            "<div class='pr' style='justify-content:center;gap:26px;font-size:26px'><span>⏮</span><span style='color:#5aa9ff'>▶</span><span>⏭</span></div></div>")
    title = (f"<div class='abs t2'><span class='dots'><i style='background:#ff5f57'></i><i style='background:#febc2e'></i><i style='background:#28c840'></i></span>{AE}"
             "<span style='color:#e6e6e6'>Adobe After Effects 2026 — COCA_ZERO_10s.aep *</span></div>")
    ws = ("<div class='abs ws'><span>Par défaut</span><span>Apprendre</span><span>Montage</span><span class='on'>Animation</span><span>Texte</span><span>Couleur</span><span>≫</span></div>")
    return OVR + title + ws + proj + prop

def build():
    import re
    F = B.frames()
    out = {}
    sels = {1: None, 2: 'FEMME_FLOUE', 3: 'CANETTE', 4: 'CITRON', 5: 'FLASH', 6: None}
    phs = {1: 0.0, 2: 2.0, 3: 3.0, 4: 4.6, 5: 5.2, 6: 10.0}
    for n, h in F.items():
        out[n] = h + panels(sels[n], phs[n])
    return out

if __name__ == '__main__':
    for n, h in build().items():
        open(f'{B.HERE}/sb2_f{n}.html', 'w').write(h)
    print('ok')
