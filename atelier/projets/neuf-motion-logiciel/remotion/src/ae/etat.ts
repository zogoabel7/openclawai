import { clamp, eIO, eOut, lerp, seg, track, tw, TL } from "../lib";

// Géométrie de l'écran After Effects (1920 × 1080)
export const G = {
  compX: 823, compY: 124, compW: 270, compH: 480, // viewer à 25 %
  rx0: 708, rx1: 1908, // règle temporelle
  rowY: 732, rowH: 22,
};
export const compCX = G.compX + G.compW / 2; // 958
export const compCY = G.compY + G.compH / 2; // 364

// Calques de la composition CITRON_FR_8s (images de compo 0..192)
export type Layer = {
  id: string; name: string; kind: "video" | "adj" | "img" | "text"; label: string; born: number; in: number; out: number; kf?: number[];
};
const T0 = 124;
const DEP: Record<string, number> = { l1: 0, l2: 3, l3: 6, l4: 9, l5: 14, l6: 16, l7: 20, l8: 24, l9: 27 };
// couleurs d'étiquette AE (atténuées) : Aqua vidéo, Rouge texte, Lavande image, Violet calque d'effets
const AQUA = "#8fb2ae", RED = "#b65454", LAVL = "#9c9cc4", PURP = "#9568a8";
export const LAYERS: Layer[] = [
  { id: "l9", name: "SAVOURE L'INSTANT", kind: "text", label: RED, born: 205, in: T0 + DEP.l9, out: 192 },
  { id: "l8", name: "FRAÎCHEUR CITRON | ZÉRO SUCRE…", kind: "text", label: RED, born: 204, in: T0 + DEP.l8, out: 192 },
  { id: "l7", name: "logo_coca.png", kind: "img", label: LAVL, born: 203, in: T0 + DEP.l7, out: 192 },
  { id: "l6", name: "100 % TOI.", kind: "text", label: RED, born: 202, in: T0 + DEP.l6, out: 192 },
  { id: "l5", name: "— FRAÎCHEUR CITRON.", kind: "text", label: RED, born: 201, in: T0 + DEP.l5, out: 192 },
  { id: "l4", name: "COMPROMIS.", kind: "text", label: RED, born: 200, in: T0 + DEP.l4, out: 192 },
  { id: "l3", name: "ZÉRO", kind: "text", label: RED, born: 199, in: T0 + DEP.l3, out: 192 },
  { id: "l2", name: "GOÛT.", kind: "text", label: RED, born: 199, in: T0 + DEP.l2, out: 192 },
  { id: "l1", name: "VRAI", kind: "text", label: RED, born: 189, in: T0 + DEP.l1, out: 192, kf: [T0, T0 + 9] },
  { id: "adj", name: "Calque d'effets 1", kind: "adj", label: PURP, born: 160, in: 0, out: 192 },
  { id: "B", name: "citron_B.mp4", kind: "video", label: AQUA, born: 111, in: 125, out: 192 },
  { id: "v2", name: "citron_v2.mp4", kind: "video", label: AQUA, born: 110, in: 0, out: 125, kf: [0, 50, 92, 116] },
];

// Trajectoire du curseur (coordonnées écran AE) : il se gare avant d'agir, puis agit.
const CUR: [number, number, number][] = [
  // [image, x, y]
  [92, 980, 420],
  [99, 132, 263],
  [102, 132, 263], // saisit citron_v2.mp4
  [110, 330, 788], // dépose dans la timeline
  [113, 330, 788],
  [118, 612, 690], // bouton éditeur de graphiques
  [120, 612, 690],
  [124, 1088, 1000], // poignée de la courbe de vitesse
  [136, 1180, 905], // tire la poignée
  [139, 1180, 905],
  [143, 1005, 690], // tête de lecture
  [149, 1408, 690],
  [153, 1445, 690],
  [158, 1308, 690],
  [161, 1308, 690],
  [164, 236, 304], // valeur Contraste
  [172, 298, 304],
  [174, 240, 402], // valeur Saturation
  [178, 262, 402],
  [182, 302, 46], // outil Texte
  [185, 302, 46],
  [189, 968, 165], // clic dans le viewer
  [199, 1000, 168],
  [203, 985, 922],
  [205, 985, 922], // début du rectangle de sélection
  [209, 1165, 956],
  [212, 1165, 956],
  [217, 1846, 690], // bouton Rendu
  [226, 1846, 690],
  [240, 1500, 760],
];
const PRESS = [102, 118, 124, 143, 164, 174, 184, 189, 205, 218];
const RELEASE: Record<number, number> = { 102: 110, 124: 136, 143: 158, 164: 172, 174: 178, 205: 209 };

export type Etat = ReturnType<typeof etat>;

export function etat(f: number) {
  const cx = track(f, CUR.map(([a, x]) => [a, x] as [number, number]), eOut);
  const cy = track(f, CUR.map(([a, , y]) => [a, y] as [number, number]), eOut);
  // appui : écrasement de 2-3 images
  let press = 0;
  for (const p of PRESS) {
    const r = RELEASE[p] ?? p + 2;
    if (f >= p && f < r) press = 1;
    if (f >= r && f < r + 2) press = 1 - (f - r) / 2;
  }
  const dragging = f >= 102 && f < 110;
  const ibeam = f >= 185 && f < 200;

  // tête de lecture (image de compo)
  let cti = 0;
  if (f >= 110) cti = 60;
  if (f >= 143) cti = track(f, [[143, 60], [149, 112], [153, 118], [158, 96]], eIO);
  if (f >= 186) cti = 160;
  const renderStart = 219;
  if (f >= renderStart) cti = Math.min(191, 160 + 0); // le viewer joue le rendu (voir viewerSrc)
  // cache vert (aperçu RAM) : grandit avec la lecture
  const cacheMax = f < 143 ? 0 : f < 149 ? track(f, [[143, 60], [149, 112]], eIO) : f < 153 ? track(f, [[149, 112], [153, 118]], eIO) : 118;

  const graph = f >= 119 && f < 141;
  const curve = tw(f, 124, 136, 0, 1, eIO);
  const leftTab = f >= 162 ? "effet" : "projet";
  const bottomTab = f >= 213 ? "rq" : "tl";
  const tool = f >= 184 && f < 199 ? "text" : "sel";
  const contraste = tw(f, 164, 172, 0, 18, (x) => x);
  const saturation = tw(f, 174, 178, 100, 106, (x) => x);
  const grade = clamp(contraste / 18) * 0.65 + clamp((saturation - 100) / 6) * 0.35;
  const typed = "VRAI".slice(0, f < 190 ? 0 : f < 192 ? 1 : f < 193 ? 2 : f < 196 ? 3 : 4);
  const textLayers = f < 199 ? 0 : Math.min(8, Math.floor(f - 199) + 1); // l2..l9 en rafale
  const marquee = f >= 205 && f < 209 ? { x0: 985, y0: 922, x1: cx, y1: cy } : null;
  const kfSel = f >= 209;
  const kfEase = f >= 211; // F9 : Lissage de vitesse (sablier)
  const renderProg = clamp((f - renderStart) / 40);
  const zoomTL = tw(f, 200, 205, 0, 1, eOut); // zoom de la timeline sur 4-8 s
  const twirl = f >= 113 && f < 141 ? "v2" : f >= 206 ? "l1" : "";
  const selLayer = f >= 110 && f < 160 ? "v2" : f >= 160 && f < 189 ? "adj" : f >= 189 ? "l1" : "";
  const projSel = f >= 99 && f < 113;

  let X = cx, Y = cy;
  if (f >= 124 && f <= 136) { const h = poignee(curve); X = h.x; Y = h.y; }
  if (f >= 143 && f <= 158) { X = rx(cti, 0) + 1; Y = 686; }
  return {
    f, cur: { x: X, y: Y, press, dragging, ibeam }, cti, cacheMax, graph, curve, leftTab, bottomTab, tool,
    contraste, saturation, grade, typed, textLayers, marquee, kfSel, kfEase, renderProg, zoomTL, twirl, selLayer, projSel,
    rendering: f >= renderStart,
  };
}

// Image affichée dans le viewer : [dossier, index, mélange étalonné]
export function viewerSrc(e: Etat, f: number, nForce?: number): { dir: "brut" | "etal" | "final" | "noir"; n: number; grade: number; texts: number; typed: string } {
  if (nForce !== undefined) return { dir: "final", n: nForce, grade: 1, texts: 0, typed: "" };
  if (f < 110) return { dir: "noir", n: 0, grade: 0, texts: 0, typed: "" };
  if (e.rendering) return { dir: "final", n: Math.min(191, f - 198), grade: 1, texts: 0, typed: "" };
  const n = Math.round(e.cti);
  if (f < 186) return { dir: "brut", n, grade: e.grade, texts: 0, typed: "" };
  return { dir: "etal", n, grade: 1, texts: e.textLayers, typed: e.typed };
}

// Échelle de temps de la règle (zoom de timeline)
export const rx = (n: number, zoom: number) => {
  const a = lerp(0, 100, zoom), b = 192;
  return G.rx0 + ((n - a) / (b - a)) * (G.rx1 - G.rx0);
};
export const TLx = TL;
export { seg };

// éditeur de graphiques : géométrie partagée (dessin + curseur)
export const GR = { y0: 734, y1: 1046 };
export const gX = (n: number) => rx(n, 0);
export const gY = (v: number) => GR.y1 - 18 - (v / 420) * (GR.y1 - GR.y0 - 30);
export const vit = (u: number): [number, number][] => [[0, 190], [50, 230], [92, lerp(230, 115, u)], [116, 400], [138, 145], [170, 240], [192, 160]];
export const poignee = (u: number) => {
  const hk = (gX(116) - gX(92)) * (0.33 + 0.25 * u);
  return { x: gX(92) + hk, y: gY(lerp(230, 115, u)) };
};
