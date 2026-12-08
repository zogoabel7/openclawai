# Typologo NEUF officiel (géométrie de atelier/projets/neuf/NEUF_logo_*.html), mis à l'échelle.
# Lettres en vb : N 135-296, E 317-451, U 472-618, F 642-770 ; capitales y 80 à 222.
# Barre officielle (490,-10)->(400,310), épaisseur 16, bouts ronds, PAR-DESSUS les lettres.
# bar=(y1,y2) en vb pour raccourcir la barre sur la même droite (validé : 40 -> 262 sur les affiches).
# echoF=[(dx_vb, opacité),...] : échos pleins du F seul, derrière le F.
def logo(left_letters, cap_top, letters_w, ne, uf, barc, bar=(-10,310), echoF=()):
    s=letters_w/635; L=left_letters-135*s; T=cap_top-80*s
    X=lambda y: 490-90*(y+10)/320
    ech=''.join(f"<g transform='translate({dx} 0)' opacity='{o}'><text x='450' y='222' clip-path='url(#FF)' fill='{uf}'>NEUF</text></g>" for dx,o in sorted(echoF,reverse=True))
    return (f"<svg style='position:absolute;left:{L:.1f}px;top:{T:.1f}px;overflow:visible' width='{900*s:.1f}' height='{330*s:.1f}' viewBox='0 0 900 330'>"
     "<defs><clipPath id='LL'><polygon points='0,0 478,0 412,300 0,300'/></clipPath><clipPath id='RR'><polygon points='478,0 900,0 900,300 412,300'/></clipPath>"
     "<clipPath id='FF'><rect x='632' y='0' width='160' height='300'/></clipPath></defs>"
     f"<g font-family='U' font-weight='800' font-size='190' text-anchor='middle'>{ech}"
     f"<text x='450' y='222' clip-path='url(#LL)' fill='{ne}'>NEUF</text><text x='450' y='222' clip-path='url(#RR)' fill='{uf}'>NEUF</text></g>"
     f"<line x1='{X(bar[0]):.1f}' y1='{bar[0]}' x2='{X(bar[1]):.1f}' y2='{bar[1]}' stroke='{barc}' stroke-width='16' stroke-linecap='round'/></svg>")
