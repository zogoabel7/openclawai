from PIL import Image, ImageDraw, ImageFont
B='/usr/share/fonts/truetype/inter/Inter-Bold.ttf'; R='/usr/share/fonts/truetype/inter/Inter-Regular.ttf'
import subprocess
B=subprocess.check_output(['fc-match','-f','%{file}','Inter:bold']).decode(); R=subprocess.check_output(['fc-match','-f','%{file}','Inter']).decode()
CAP={
1:("0:00 · 0 s","L'écran s'ouvre","Projet vide : aucun calque, aperçu transparent. Le monteur ouvre la composition COCA_ZERO_10s (10 s)."),
2:("2 s · MONTAGE","Le décor se pose","Fond jaune, puis le visage flou. Premières images clés (échelle, opacité) et courbe de vitesse douce : l'aperçu respire déjà."),
3:("5 s · MONTAGE","La canette monte","Gouttes, puis canette et main arrivent du bas. Chemin de mouvement, rotation, courbe avec léger rebond."),
4:("7 s · MONTAGE","Le citron tombe","Le citron et le jus entrent par le haut avec rotation. Gestes rapides : clic, déplacer, image clé, courbe."),
5:("9 s · MONTAGE","Le flash et le titre","Le calque FLASH (3 images) marque l'impact, le titre se révèle. Aperçu RAM en vert, lecture lancée."),
6:("10 s · RENDU","Rendu à 100 %","La file d'attente se remplit jusqu'à 100 %. Tout le montage a tenu en environ 10 s à l'écran."),
7:("11 s à 21 s · RÉSULTAT","La pub de 10 s en plein écran","L'interface disparaît. 10 s pleines, vivantes : respiration, gouttes qui glissent, citron qui tombe, flash d'impact (~16 s), balayage de lumière, titre, fin tenue."),
8:("21 s à 24 s · MESSAGE","La signature NEUF","Fond sombre, typologo NEUF, phrase au tutoiement (à valider), VISUELS & MOTION DESIGN, WhatsApp 682 61 12 16."),
}
FW,FH=700,1244
def board(a,b,name):
    W=FW*2+150; H=FH+420
    im=Image.new('RGB',(W,H),'#F3EDE2'); d=ImageDraw.Draw(im)
    d.text((50,30),f"NEUF · storyboard motion 24 s · planches {a}–{b}",font=ImageFont.truetype(B,34),fill='#141210')
    for i,n in enumerate((a,b)):
        x=50+i*(FW+50); y=100
        f=Image.open(f'sb_f{n}.png').convert('RGB').resize((FW,FH),Image.LANCZOS); im.paste(f,(x,y))
        d.rectangle((x-3,y-3,x+FW+3,y+FH+3),outline='#2B3BFF',width=5)
        t,h,c=CAP[n]
        d.text((x,y+FH+25),f"{n}  ·  {t}",font=ImageFont.truetype(B,28),fill='#2B3BFF')
        d.text((x,y+FH+68),h,font=ImageFont.truetype(B,40),fill='#141210')
        # texte retourné à la ligne
        words=c.split(); line=''; yy=y+FH+125; fnt=ImageFont.truetype(R,29)
        for w in words:
            if d.textlength(line+' '+w,font=fnt)>FW: d.text((x,yy),line,font=fnt,fill='#141210'); yy+=40; line=w
            else: line=(line+' '+w).strip()
        d.text((x,yy),line,font=fnt,fill='#141210')
    im.save(name)
for k,(a,b) in enumerate([(1,2),(3,4),(5,6),(7,8)],1): board(a,b,f'storyboard_planche{k}.png')
