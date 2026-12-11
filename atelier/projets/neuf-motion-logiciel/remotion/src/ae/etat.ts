import { clamp, eIO, eOut, lerp, track, tw } from "../lib";

// Géométrie de l'écran After Effects (1920 × 1080)
export const G = {
  compX: 823, compY: 124, compW: 270, compH: 480, // viewer à 25 %
  rx0: 708, rx1: 1908, // règle temporelle
  rowY: 732, rowH: 22,
};
export const compCX = G.compX + G.compW / 2; // 958
export const compCY = G.compY + G.compH / 2; // 364

export type Layer = {
  id: string; name: string; kind: "video" | "adj" | "img" | "text" | "audio" | "comp"; label: string; born: number; in: number; out: number; kf?: number[];
};
const T0 = 124;
const DEP: Record<string, number> = { l1: 0, l2: 3, l3: 6, l4: 9, l5: 14, l6: 16, l7: 20, l8: 24, l9: 27 };
// couleurs d'étiquette AE (atténuées)
export const LAB = { aqua: "#8fb2ae", red: "#b65454", lav: "#9c9cc4", purp: "#9568a8", yel: "#c9bd5a", sand: "#a89677", sea: "#9fb79f", blue: "#6f86d6", orange: "#d18a3a", pink: "#d6a7b5" };

// Moments du montage (images globales)
export const M = {
  start: 84,
  import: 84, vitesse: 114, citron: 146, etal: 180, texte: 212, rendu: 240,
  renderStart: 245,
  dive: 246,
};

export const LAYERS: Layer[] = [
  { id: "l9", name: "SAVOURE L'INSTANT", kind: "text", label: LAB.red, born: 234, in: T0 + DEP.l9, out: 192 },
  { id: "l8", name: "FRAÎCHEUR CITRON | ZÉRO SUCRE…", kind: "text", label: LAB.red, born: 233, in: T0 + DEP.l8, out: 192 },
  { id: "l7", name: "logo_coca.png", kind: "img", label: LAB.lav, born: 232, in: T0 + DEP.l7, out: 192 },
  { id: "l6", name: "100 % TOI.", kind: "text", label: LAB.red, born: 231, in: T0 + DEP.l6, out: 192 },
  { id: "l5", name: "— FRAÎCHEUR CITRON.", kind: "text", label: LAB.red, born: 230, in: T0 + DEP.l5, out: 192 },
  { id: "l4", name: "COMPROMIS.", kind: "text", label: LAB.red, born: 229, in: T0 + DEP.l4, out: 192 },
  { id: "l3", name: "ZÉRO", kind: "text", label: LAB.red, born: 228, in: T0 + DEP.l3, out: 192 },
  { id: "l2", name: "GOÛT.", kind: "text", label: LAB.red, born: 227, in: T0 + DEP.l2, out: 192 },
  { id: "l1", name: "VRAI", kind: "text", label: LAB.red, born: 216, in: T0 + DEP.l1, out: 192, kf: [T0, T0 + 9] },
  { id: "adj", name: "Calque d'effets 1", kind: "adj", label: LAB.purp, born: 180, in: 0, out: 192 },
  { id: "cit", name: "citron.png", kind: "img", label: LAB.yel, born: 103, in: 20, out: 192, kf: [24, 48, 64, 96, 128] },
  { id: "B", name: "citron_B.mp4", kind: "video", label: LAB.aqua, born: 102, in: 125, out: 192 },
  { id: "v2", name: "citron_v2.mp4", kind: "video", label: LAB.aqua, born: 101, in: 0, out: 125, kf: [0, 50, 92, 116] },
];

// Calques de la VRAIE composition : la vidéo que tu regardes (576 images)
export const META_LAYERS: Layer[] = [
  { id: "m1", name: "MESSAGE_FINAL", kind: "text", label: LAB.red, born: 0, in: 528, out: 576 },
  { id: "m2", name: "LOGO_NEUF", kind: "comp", label: LAB.sand, born: 0, in: 466, out: 576 },
  { id: "m3", name: "PUB_CITRON_FR.mp4", kind: "video", label: LAB.aqua, born: 0, in: 246, out: 406 },
  { id: "m4", name: "LÉGENDES", kind: "text", label: LAB.red, born: 0, in: 84, out: 252 },
  { id: "m5", name: "CURSEUR", kind: "img", label: LAB.lav, born: 0, in: 84, out: 246 },
  { id: "m6", name: "FAUX_AFTER_EFFECTS", kind: "comp", label: LAB.sand, born: 0, in: 46, out: 262 },
  { id: "m7", name: "LOGO_FENTE", kind: "comp", label: LAB.sand, born: 0, in: 30, out: 84 },
  { id: "m8", name: "ACCROCHE", kind: "comp", label: LAB.sand, born: 0, in: 0, out: 30 },
  { id: "m9", name: "MUSIQUE.wav", kind: "audio", label: LAB.sea, born: 0, in: 0, out: 576 },
];

// Trajectoire réelle du citron dans la composition (px de compo 1080×1920), relevée sur les images
export const CHEMIN: [number, number, number][] = [
  [24, 732, -150], [32, 732, 60], [40, 720, 480], [48, 720, 870], [56, 780, 600], [64, 810, 510], [72, 810, 540],
  [80, 810, 630], [88, 810, 690], [96, 870, 720], [104, 870, 810], [112, 870, 930], [120, 900, 1080], [128, 960, 1290],
];
export const citronAt = (n: number) => ({
  x: track(n, CHEMIN.map(([a, x]) => [a, x] as [number, number]), (u) => u),
  y: track(n, CHEMIN.map(([a, , y]) => [a, y] as [number, number]), (u) => u),
});
// en coordonnées écran AE
export const vX = (x: number) => G.compX + x * 0.25;
export const vY = (y: number) => G.compY + y * 0.25;

// Échelle de temps de la règle (zoom de timeline), pour une compo de `total` images
export const rx = (n: number, zoom: number, total = 192) => {
  const a = lerp(0, total * 0.52, zoom), b = total;
  return G.rx0 + ((n - a) / (b - a)) * (G.rx1 - G.rx0);
};

// éditeur de graphiques : géométrie partagée (dessin + curseur)
export const GR = { y0: 734, y1: 1046 };
export const gX = (n: number) => rx(n, 0);
export const gY = (v: number) => GR.y1 - 18 - (v / 420) * (GR.y1 - GR.y0 - 30);
export const vit = (u: number): [number, number][] => [[0, 190], [50, 230], [92, lerp(230, 115, u)], [116, 400], [138, 145], [170, 240], [192, 160]];
export const poignee = (u: number) => {
  const hk = (gX(116) - gX(92)) * (0.33 + 0.25 * u);
  return { x: gX(92) + hk, y: gY(lerp(230, 115, u)) };
};

const KF64 = { x: vX(810), y: vY(510) };

// Trajectoire du curseur : il se gare avant d'agir, puis agit.
const CUR: [number, number, number][] = [
  [84, 980, 420],
  [90, 100, 262],
  [93, 100, 262], // saisit les deux vidéos
  [101, 330, 788], // dépose dans la timeline
  [104, 330, 788],
  [112, 1060, 300],
  [116, 1060, 300],
  [119, 612, 690], // bouton éditeur de graphiques
  [121, 612, 690],
  [124, 1218, 1001],
  [137, 1236, 940],
  [140, 1150, 700],
  [146, 1150, 700],
  [153, KF64.x + 2, KF64.y + 2], // image clé du citron dans le viewer
  [180, KF64.x + 2, KF64.y + 2],
  [186, 236, 304], // valeur Contraste
  [188, 236, 304],
  [196, 298, 304],
  [198, 240, 402], // valeur Saturation
  [202, 262, 402],
  [207, 1040, 330],
  [212, 1040, 330],
  [215, 968, 165], // clic dans le viewer (outil Texte)
  [226, 1000, 168],
  [231, 985, 922],
  [233, 985, 922], // rectangle de sélection
  [237, 1165, 956],
  [240, 1165, 956],
  [243, 1846, 690], // bouton Rendu
  [246, 1846, 690],
  [262, 1500, 760],
];
const PRESS = [93, 120, 125, 156, 188, 198, 216, 233, 244];
const RELEASE: Record<number, number> = { 93: 101, 125: 137, 188: 196, 198: 202, 233: 237 };

export function etat(f: number) {
  let cx = track(f, CUR.map(([a, x]) => [a, x] as [number, number]), eOut);
  let cy = track(f, CUR.map(([a, , y]) => [a, y] as [number, number]), eOut);
  let press = 0;
  for (const p of PRESS) {
    const r = RELEASE[p] ?? p + 2;
    if (f >= p && f < r) press = 1;
    if (f >= r && f < r + 2) press = 1 - (f - r) / 2;
  }
  const dragging = f >= 93 && f < 101;
  const ibeam = f >= 213 && f < 227;

  // tête de lecture (image de compo)
  let cti = 0;
  if (f >= 101) cti = 60;
  if (f >= 138) cti = track(f, [[138, 0], [146, 72]], (u) => u);
  if (f >= 146) cti = 64;
  if (f >= 160) cti = track(f, [[160, 24], [176, 128]], (u) => u);
  if (f >= 177) cti = 100;
  if (f >= 212) cti = 160;
  const rendering = f >= M.renderStart;
  const cacheMax = f < 138 ? 0 : f < 146 ? cti : f < 160 ? 72 : f < 177 ? Math.max(72, cti) : 128;

  const curve = tw(f, 125, 137, 0, 1, eIO);
  if (f >= 125 && f <= 137) { const h = poignee(curve); cx = h.x; cy = h.y; }
  const graph = f >= 121 && f < 146;
  const leftTab = f >= 182 ? "effet" : "projet";
  const bottomTab = f >= 241 ? "rq" : "tl";
  const tool = f >= 213 && f < 227 ? "text" : "sel";
  const contraste = tw(f, 188, 196, 0, 18, (x) => x);
  const saturation = tw(f, 198, 202, 100, 106, (x) => x);
  const grade = clamp(contraste / 18) * 0.65 + clamp((saturation - 100) / 6) * 0.35;
  const typed = "VRAI".slice(0, f < 218 ? 0 : f < 220 ? 1 : f < 221 ? 2 : f < 224 ? 3 : 4);
  const textLayers = f < 227 ? 0 : Math.min(8, Math.floor(f - 227) + 1);
  const marquee = f >= 233 && f < 237 ? { x0: 985, y0: 922, x1: cx, y1: cy } : null;
  const kfSel = f >= 237;
  const kfEase = f >= 239; // F9 : Lissage de vitesse (sablier)
  const renderProg = clamp((f - M.renderStart) / 40);
  const zoomTL = tw(f, 228, 233, 0, 1, eOut);
  const twirl = f >= 102 && f < 146 ? "v2" : f >= 147 && f < 180 ? "cit" : f >= 230 ? "l1" : "";
  const selLayer = f >= 101 && f < 146 ? "v2" : f >= 146 && f < 180 ? "cit" : f >= 180 && f < 216 ? "adj" : f >= 216 ? "l1" : "";
  const projSel = f >= 90 && f < 104;
  // trajectoire du citron (étape « On anime le citron »)
  const chemin = f >= 147 && f < 182 ? tw(f, 147, 154, 0, 1, eOut) : 0;
  const kfCitSel = f >= 156;

  return {
    f, cur: { x: cx, y: cy, press, dragging, ibeam }, cti, cacheMax, graph, curve, leftTab, bottomTab, tool,
    contraste, saturation, grade, typed, textLayers, marquee, kfSel, kfEase, renderProg, zoomTL, twirl, selLayer, projSel,
    rendering, chemin, kfCitSel,
    // généralisation (composition « méta » = la vraie vidéo)
    total: 192, layers: LAYERS, comp: "CITRON_FR_8s", meta: false,
  };
}
export type Etat = ReturnType<typeof etat>;

// Image affichée dans le viewer
export function viewerSrc(e: Etat, f: number): { dir: "brut" | "etal" | "final" | "noir"; n: number; grade: number; texts: number; typed: string } {
  if (f < 101) return { dir: "noir", n: 0, grade: 0, texts: 0, typed: "" };
  if (e.rendering) return { dir: "final", n: Math.max(0, Math.min(191, f - 214)), grade: 1, texts: 0, typed: "" };
  const n = Math.round(e.cti);
  if (f < 212) return { dir: "brut", n, grade: e.grade, texts: 0, typed: "" };
  return { dir: "etal", n, grade: 1, texts: e.textLayers, typed: e.typed };
}
