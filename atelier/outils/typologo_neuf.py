# Typologo NEUF officiel (géométrie de atelier/projets/neuf/NEUF_logo_*.html), mis à l'échelle.
# Lettres en coordonnées vb : x 135-770, haut des capitales y=80, base y=222. Barre (490,-10)->(400,310), épaisseur 16, bouts ronds, PAR-DESSUS les lettres.
def logo(left_letters, cap_top, letters_w, ne, uf, bar, echoes=False):
    s=letters_w/635; L=left_letters-135*s; T=cap_top-80*s
    ech=''
    if echoes:
        for dx,o in ((78,.2),(52,.42),(26,.7)):
            ech+=f"<text x='{450+dx/s:.1f}' y='222' clip-path='url(#E)' fill='none' stroke='{uf}' stroke-width='{2.5/s:.2f}' opacity='{o}'>NEUF</text>"
    return (f"<svg style='position:absolute;left:{L:.1f}px;top:{T:.1f}px;overflow:visible' width='{900*s:.1f}' height='{330*s:.1f}' viewBox='0 0 900 330'>"
     "<defs><clipPath id='LL'><polygon points='0,0 478,0 412,300 0,300'/></clipPath><clipPath id='RR'><polygon points='478,0 900,0 900,300 412,300'/></clipPath>"
     "<clipPath id='E'><rect x='775' y='0' width='200' height='300'/></clipPath></defs>"
     f"<g font-family='U' font-weight='800' font-size='190' text-anchor='middle'>{ech}"
     f"<text x='450' y='222' clip-path='url(#LL)' fill='{ne}'>NEUF</text><text x='450' y='222' clip-path='url(#RR)' fill='{uf}'>NEUF</text></g>"
     f"<line x1='490' y1='-10' x2='400' y2='310' stroke='{bar}' stroke-width='16' stroke-linecap='round'/></svg>")
