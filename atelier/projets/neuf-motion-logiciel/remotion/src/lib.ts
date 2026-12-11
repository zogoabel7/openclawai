import { Easing, interpolate } from "remotion";

export const FPS = 24;
export const W = 1080;
export const H = 1920;

// Charte NEUF
export const C = {
  ink: "#141210",
  cream: "#F3EDE2",
  lav: "#8f97f0",
  klein: "#2B3BFF",
};

// Courbes (claude-motion-motion-design + motionmaxxing : l'arrivée décélère, la sortie accélère)
export const eOut = Easing.bezier(0.16, 1, 0.3, 1);
export const eIn = Easing.bezier(0.6, 0, 0.9, 0.35);
export const eIO = Easing.bezier(0.65, 0, 0.35, 1);
export const eAE = Easing.bezier(0.33, 0, 0.67, 1); // Easy Ease d'After Effects (influence 33 %)

export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const seg = (f: number, a: number, b: number) => clamp((f - a) / (b - a));
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;

// tween en images : valeur de v0 à v1 entre les images a et b
export const tw = (
  f: number,
  a: number,
  b: number,
  v0: number,
  v1: number,
  e: (x: number) => number = eIO,
) =>
  interpolate(f, [a, b], [v0, v1], {
    easing: e,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

// piste de clés [[image, valeur], ...] avec une courbe entre chaque paire
export const track = (
  f: number,
  keys: [number, number][],
  e: (x: number) => number = eIO,
) => {
  if (f <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i][0]) {
      const u = (f - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]);
      return lerp(keys[i - 1][1], keys[i][1], e(u));
    }
  }
  return keys[keys.length - 1][1];
};

// pseudo-aléatoire déterministe
export const rand = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

export const pad = (n: number, l = 2) => String(Math.floor(n)).padStart(l, "0");
// timecode After Effects 0:00:03:12 (24 i/s)
export const tc = (frame: number) => {
  const f = Math.max(0, Math.round(frame));
  const s = Math.floor(f / 24);
  return `0:00:${pad(s)}:${pad(f % 24)}`;
};

// Timeline globale de la vidéo (images à 24 i/s), 24 s = 576 images
export const TL = {
  total: 576,
  hook: 0,
  logoIn: 25, // le logo arrive de très près (3,6×)
  logoLand: 32, // impact
  slash: 39, // la barre tranche
  split: 44, // le logo s'ouvre
  drawStart: 46, // le logiciel se dessine dans la fente
  drawEnd: 92,
  montage: 92,
  dive: 226, // plongée dans le viewer
  plein: 244, // rendu final plein écran
  reveal: 390, // recul : écran After Effects complet en 16:9
  undraw: 428,
  zoomOut: 442,
  logoAnim: 452,
  fin: 516, // message final
};
