import React from "react";
import { C, eIn, eIO, eOut, lerp, seg, track, tw } from "./lib";

// Animation du logo NEUF, refaite image par image (plus de squash & stretch, de poids et de lisibilité que la v5).
// Histoire : le logo arrive de la gauche à toute vitesse, freine brutalement ; le F, percuté, vacille et tombe,
// couché sur ses barres ; N et E, abattus, vont le relever ; le U, égocentrique, se détourne. Puis la barre Klein tranche.
// Pas de visages. L = image relative au début de la séquence (24 i/s).

const CX: Record<string, number> = { N: 215.5, E: 384, U: 545, F: 706 };
const COL: Record<string, string> = { N: C.cream, E: C.cream, U: C.lav, F: C.lav };
const BASE = 222;
const ORDRE = ["N", "E", "U", "F"];
// points d'appui du F (repère écran du logo) : coin bas-droit du fût, bouts des barres
const F_PIV = { x: 688.8, y: 222 };
const F_PTS = [
  [643.8, 222], [688.8, 222], [772.8, 117], [772.8, 80], [769.8, 174], [769.8, 136],
];

// oscillation amortie (ressort) après un choc, pour l'écrasement à l'arrêt
const rebond = (t: number, amp: number, freq = 0.55, dmp = 0.32) => (t < 0 ? 0 : amp * Math.exp(-dmp * t) * Math.cos(freq * Math.PI * t));

type Pose = { x: number; y: number; rot: number; sx: number; sy: number; px: number; py: number };

export function poses(L: number): Record<string, Pose> {
  const P: Record<string, Pose> = {};
  ORDRE.forEach((k, i) => {
    // arrivée : vitesse constante, arrêt sec en accordéon (le F d'abord)
    const stop = 8 + (3 - i);
    const v = 190;
    let x = L < stop ? -v * (stop - L) : 0;
    // petit tassement : la lettre suivante entre un peu dans la précédente puis se dégage
    if (L >= stop) x += rebond(L - stop, -10, 0.7, 0.5);
    const moving = L < stop;
    let sx = moving ? 1.32 : 1 + rebond(L - stop, -0.2);
    let sy = moving ? 0.9 : 1 + rebond(L - stop, 0.14);
    let y = 0, rot = 0;
    let px = CX[k], py = BASE;
    if (k !== "F" && k !== "U") {
      // sursaut quand le F touche le sol, puis regard vers lui, puis abattement
      y += -14 * Math.sin(Math.PI * seg(L, 26, 31));
      rot += tw(L, 31, 35, 0, 5, eOut) - tw(L, 52, 57, 0, 5, eIO);
      sy *= 1 - 0.08 * (tw(L, 35, 40, 0, 1, eIO) - tw(L, 40, 44, 0, 1, eOut));
      // ils sautent par-dessus U et le F pour aller le relever par la droite
      const aller = k === "E" ? seg(L, 39, 46) : seg(L, 40, 48);
      const retour = k === "E" ? seg(L, 52, 58) : seg(L, 53, 59);
      const cible = k === "E" ? 470 : 790;
      const haut = k === "E" ? 240 : 270;
      x += cible * (eIO(aller) - eIO(retour));
      y += -haut * (Math.sin(Math.PI * aller) + Math.sin(Math.PI * retour));
      rot += 14 * Math.sin(Math.PI * aller) - 14 * Math.sin(Math.PI * retour);
      // à l'atterrissage : écrasement, puis ils poussent (penchés vers la gauche)
      if (L >= (k === "E" ? 46 : 48) && L < 52) {
        sy *= 1 + rebond(L - (k === "E" ? 46 : 48), -0.12, 0.8, 0.5);
        rot += -8 * Math.sin(Math.PI * seg(L, 46, 52));
      }
    }
    if (k === "U") {
      y += -10 * Math.sin(Math.PI * seg(L, 26, 30));
      rot += tw(L, 31, 35, 0, 4, eOut) - tw(L, 38, 42, 0, 4, eIO);
      // égocentrique : se détourne, se gonfle, ne bouge pas
      rot += -9 * (tw(L, 41, 45, 0, 1, eOut) - tw(L, 54, 58, 0, 1, eIO));
      sy *= 1 + 0.06 * (tw(L, 41, 45, 0, 1, eOut) - tw(L, 54, 58, 0, 1, eIO));
    }
    if (k === "F") {
      // percuté : vacille, perd l'équilibre, tombe (gravité), rebondit, puis on le relève
      const vac = track(L, [[9, 0], [12, 10], [15, 3], [18, 8], [20, 6]], eIO);
      const chute = L < 20 ? 0 : L < 26 ? lerp(6, 58, eIn(seg(L, 20, 26))) : L < 47 ? 58 + rebond(L - 26, -5, 0.8, 0.45) : 58;
      const releve = tw(L, 47, 52, 0, 1, eOut);
      rot = L < 20 ? vac : lerp(chute, 0, releve) + (L >= 52 ? rebond(L - 52, -4, 0.7, 0.5) : 0);
      px = F_PIV.x; py = F_PIV.y;
      // contact au sol : on soulève pour que le point le plus bas reste sur la ligne de base
      const a = (rot * Math.PI) / 180;
      let maxY = -1e9;
      F_PTS.forEach(([qx, qy]) => {
        const dx = qx - px, dy = qy - py;
        maxY = Math.max(maxY, py + dx * Math.sin(a) + dy * Math.cos(a));
      });
      y += Math.min(0, BASE - maxY);
      if (L >= 26 && L < 30) sy *= 1 + rebond(L - 26, -0.06);
    }
    // impact de la barre : tout le logo encaisse
    sy *= 1 - 0.05 * Math.sin(Math.PI * seg(L, 61, 65));
    P[k] = { x, y, rot, sx, sy, px, py };
  });
  return P;
}

const Lettre: React.FC<{ k: string; p: Pose; o?: number; dx?: number }> = ({ k, p, o = 1, dx = 0 }) => (
  <g opacity={o} transform={`translate(${p.x + dx} ${p.y}) translate(${p.px} ${p.py}) rotate(${p.rot}) scale(${p.sx} ${p.sy}) translate(${-p.px} ${-p.py})`}>
    <text x={CX[k]} y={BASE} fontFamily="Unbounded" fontWeight={800} fontSize={190} textAnchor="middle" fill={COL[k]}>{k}</text>
  </g>
);

export const LogoAnim: React.FC<{ L: number }> = ({ L }) => {
  const P = poses(L);
  const bar = tw(L, 58, 62, 0, 1, eOut);
  const X = (y: number) => 490 - (90 * (y + 10)) / 320;
  const y2 = lerp(40, 262, bar);
  // secousse de caméra : arrêt brutal, chute du F, barre
  const sh = (a: number, amp: number) => (L >= a ? amp * Math.exp(-(L - a) / 2.2) : 0);
  const s = sh(8, 7) + sh(26, 6) + sh(61, 4);
  const shx = s * Math.sin(L * 2.9), shy = s * Math.cos(L * 3.7);
  const pan = -150 * (tw(L, 38, 45, 0, 1, eIO) - tw(L, 53, 59, 0, 1, eIO));
  // poussière à la chute du F
  const pu = seg(L, 26, 36);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
      <g transform={`translate(${88 + shx + pan} ${859 + shy})`}>
        {/* traînées de vitesse à l'arrivée */}
        {L < 11 &&
          ORDRE.map((k) =>
            [1, 2, 3].map((j) => <Lettre key={k + j} k={k} p={P[k]} o={(0.22 / j) * (L < 8 ? 1 : 1 - (L - 8) / 3)} dx={-j * 70} />),
          )}
        {pu > 0 && pu < 1 &&
          [0, 1, 2, 3, 4, 5].map((i) => {
            const dir = i % 2 ? 1 : -1;
            const d = lerp(8, 70 + i * 12, eOut(pu));
            return <circle key={i} cx={760 + dir * d} cy={214 - 18 * Math.sin(pu * 3) - i * 3} r={lerp(10, 3, pu) * (1 + (i % 3) * 0.3)} fill={C.cream} opacity={0.5 * (1 - pu)} />;
          })}
        {ORDRE.map((k) => <Lettre key={k} k={k} p={P[k]} />)}
        {bar > 0 && <line x1={X(40)} y1={40} x2={X(y2)} y2={y2} stroke={C.klein} strokeWidth={16} strokeLinecap="round" />}
      </g>
    </svg>
  );
};
