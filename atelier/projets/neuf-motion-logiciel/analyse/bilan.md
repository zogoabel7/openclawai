# Bilan des 3 analyses (pub Coca 10 s v1)

| Tranche | Note | Images fautives | Clés manquantes |
|---|---|---|---|
| 0 – 3,5 s | 2/10 | 22 extraites | 7 (+2 option) : citron qui bascule, filet, impact, couronne |
| 3,5 – 7 s | 2/10 | 18 extraites | 14 : entrée de la main, recul, prise de la canette, sourire, yeux |
| 7 – 10 s | 2,5/10 | 78/90 | 17 nouvelles + 5 à refaire (k10b, k10c, k14, k13, k15) |

Total : ≈ 38 nouvelles images + 5 à refaire.

## Causes de fond (communes)
1. Clés trop espacées : il faut ≤ 0,10 s pour la main, le liquide et le citron ; ≤ 0,20-0,25 s pour la tête et le sourire ; rien ne doit bouger de plus de 3 % de la largeur entre deux clés.
2. Flux optique DIS + fondu : tout ce qui apparaît, disparaît ou bouge beaucoup se dédouble.
3. Vitesse en dents de scie (interpolation linéaire par segment), clés hors grille 1/30 s (k05b, k05d jamais affichées nettes).
4. Rien ne vit entre les clés : pas de respiration, gouttes qui s'effacent au lieu de tomber, caméra flottante invisible (0,1-0,7 px/image) sans parallaxe.
5. Chaque génération Gemini change un peu tout (gouttes, bagues, visage de k14, couleur et lettrage du macro k13).

## Recommandations retenues
- Blender (Colab GPU) : canette 3D avec la vraie étiquette (vraie rotation, reflet fixe, flou de bouge), macro avec mise au point qui glisse et gouttes qui coulent, jus et éclaboussure en simulation de fluide.
- Interpolation RIFE ou FILM (sur Colab GPU) à la place de DIS + fondu, courbe de temps continue, clés calées sur la grille 1/30 s.
- Caméra 2,5D (femme détourée du mur, parallaxe), respiration en code, étalonnage commun.
- Femme : soit ≈ 38 images de plus (plafond estimé ~6/10 avec RIFE/FILM), soit un modèle vidéo libre « image de début → image de fin » sur Colab (à tester, qualité non garantie sur un GPU T4).
- Question ouverte : le citron pressé par la main de la femme plutôt que flottant ?
