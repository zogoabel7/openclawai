# Génère la couverture 3:4 et la story 9:16 à partir de l'affiche 4:5 (affiche_45_v2.html)
src = open('affiche_45_v2.html').read()
head, body = src.split('</style></head><body>')
L = body.split('\n')
grp = lambda a, b: '\n'.join(L[a - 1:b])           # numéros de ligne du corps
fond_bg = grp(2, 3); photo = grp(4, 5); top = grp(7, 25); bottom = grp(27, 39); grain = grp(41, 41)
def box(content, dy, h=1350):
    return f'<div class="ab" style="left:0;top:{dy}px;width:1080px;height:{h}px">\n{content}\n</div>'
def page(H, parts):
    hd = head.replace('height:1350px;position:relative', f'height:{H}px;position:relative')
    return hd + '</style></head><body>\n' + fond_bg + '\n' + '\n'.join(parts) + '\n' + grain.replace('height="1350"', f'height="{H}"') + '\n</body></html>'

# --- STORY 9:16 : tout le contenu, marges de sécurité haut/bas ~230 px
open('story_916.html', 'w').write(page(1920, [box(photo, 270), box(top, 200), box(bottom, 430)]))

# --- COUVERTURE 3:4 (ebook) : pas de bouton, prix ni WhatsApp ; les 3 modules passent en bas
top_cov = '\n'.join(l for l in top.split('\n') if 'class="ab step"' not in l and 'dashed' not in l)
top_cov = top_cov.replace('top:522px;opacity:.6">avec', 'top:560px;opacity:.6">avec').replace('left:42px;top:548px;font-family:SE;font-style:italic;font-size:58px', 'left:42px;top:588px;font-family:SE;font-style:italic;font-size:74px')
axis = grp(27, 29)
mods = ''.join(f'<div class="ab step" style="left:{x}px;top:1262px;font-size:36px;align-items:flex-start"><b style="margin-top:3px">{n}</b><span>{t}</span></div>\n'
               for x, n, t in [(40, '01', 'Lire un<br>graphique'), (388, '02', 'Gérer son<br>risque'), (736, '03', 'Comprendre<br>les marchés')])
open('couverture_34.html', 'w').write(page(1440, [box(photo, 90), box(top_cov, 0), box(axis.replace('1132', '1222').replace('1128', '1218') + '\n' + mods, 0, 1440)]))
print('ok')
