import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { AEScreen, Cursor } from "./ae/AEScreen";
import { etat, compCX, compCY } from "./ae/etat";
import { C, TL, clamp, eIn, eIO, eOut, lerp, pad, rand, seg, track, tw } from "./lib";
import { DISPLAY, MONO } from "./fonts";
import { LogoAnim } from "./LogoAnim";

// ---------------- caméra sur l'écran After Effects ----------------
// clés [image, cx, cy, k] : point de l'écran AE au centre de l'image verticale, et grossissement
const CAM: [number, number, number, number][] = [
  [TL.split, 966, 314, 1.0],
  [TL.drawEnd, 1250, 470, 1.12],
  [95, 1250, 470, 1.12],
  [100, 210, 320, 2.6], // panneau Projet
  [104, 210, 320, 2.6],
  [110, 420, 700, 2.2], // on suit le glisser-déposer
  [114, 420, 700, 2.2],
  [119, 1150, 540, 1.778], // éditeur de graphiques + viewer
  [140, 1150, 540, 1.778],
  [143, 1100, 540, 1.778], // la tête de lecture balaie, le viewer suit
  [158, 1100, 540, 1.778],
  [162, 225, 400, 2.4], // Lumetri
  [177, 225, 400, 2.4],
  [181, 958, 400, 2.4], // coup d'œil au viewer étalonné
  [199, 958, 400, 2.4],
  [204, 1060, 600, 2.0], // images clés
  [212, 1060, 600, 2.0],
  [216, 1700, 700, 2.6], // file d'attente de rendu : bouton Rendu + progression
  [TL.dive, 1700, 700, 2.6],
];
// rampes rapides (fouettés) : courbe très tendue
const whip = (x: number) => eIO(x);

function camAt(f: number) {
  let cx: number, cy: number, k: number;
  if (f < TL.dive) {
    cx = track(f, CAM.map((c) => [c[0], c[1]] as [number, number]), whip);
    cy = track(f, CAM.map((c) => [c[0], c[2]] as [number, number]), whip);
    k = track(f, CAM.map((c) => [c[0], c[3]] as [number, number]), whip);
  } else if (f < TL.plein) {
    const u = seg(f, TL.dive, TL.plein);
    const e = eIn(u);
    // on interpole l'échelle en logarithme pour une plongée régulière
    k = Math.exp(lerp(Math.log(2.6), Math.log(4.0), e));
    cx = lerp(1700, compCX, eIO(u));
    cy = lerp(700, compCY, eIO(u));
  } else if (f < TL.zoomOut) {
    // recul vers l'écran complet 16:9
    const u = seg(f, TL.reveal, TL.reveal + 16);
    const e = eIO(u);
    k = Math.exp(lerp(Math.log(4.0), Math.log(0.5625), e));
    cx = lerp(compCX, 960, e);
    cy = lerp(compCY, 540, e);
  } else {
    const u = seg(f, TL.zoomOut, TL.logoAnim);
    const e = eIn(u);
    k = Math.exp(lerp(Math.log(0.5625), Math.log(4.0), e));
    cx = lerp(960, compCX, eOut(u));
    cy = lerp(540, compCY, eOut(u));
  }
  // garder le cadre dans l'écran AE quand il est assez grand
  const hw = 540 / k, hh = 960 / k;
  if (hw <= 960 && hh <= 540 && f < TL.dive) {
    cx = clamp(cx, hw, 1920 - hw);
    cy = clamp(cy, hh, 1080 - hh);
  }
  return { cx, cy, k };
}

// ---------------- monde : encre + lueur chaude + grain ----------------
const Fond: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 45% at 50% 52%, #241e18 0%, ${C.ink} 70%)` }} />
);
const Grain: React.FC<{ f: number; o?: number }> = ({ f, o = 0.22 }) => {
  // grain réensemencé toutes les 2 images (décalage du motif)
  const s = Math.floor(f / 2);
  const dx = Math.floor(rand(s) * 300), dy = Math.floor(rand(s + 7) * 400);
  return (
    <AbsoluteFill style={{ backgroundImage: `url(${staticFile("grain.png")})`, backgroundPosition: `${-dx}px ${-dy}px`, backgroundSize: "1080px 1350px", mixBlendMode: "soft-light", opacity: o, pointerEvents: "none" }} />
  );
};

// ---------------- logo NEUF (mêmes cotes que l'animation v5) ----------------
const CX: Record<string, number> = { N: 215.5, E: 384, U: 545, F: 706 };
const COL: Record<string, string> = { N: C.cream, E: C.cream, U: C.lav, F: C.lav };
const BASE = 222;
const LogoSVG: React.FC<{ bar: number; clip?: string }> = ({ bar, clip }) => {
  const X = (y: number) => 490 - (90 * (y + 10)) / 320;
  const y2 = lerp(40, 262, bar);
  return (
    <g clipPath={clip}>
      {["N", "E", "U", "F"].map((k) => (
        <text key={k} x={CX[k]} y={BASE} fontFamily="Unbounded" fontWeight={800} fontSize={190} textAnchor="middle" fill={COL[k]}>{k}</text>
      ))}
      {bar > 0 && <line x1={X(40)} y1={40} x2={X(y2)} y2={y2} stroke={C.klein} strokeWidth={16} strokeLinecap="round" />}
    </g>
  );
};
// transformation du logo : (x,y) logo → écran = (x + 88, y + 859) à l'échelle 1
const LOGO_DX = 88, LOGO_DY = 859;
// barre en coordonnées écran
const P0 = { x: 475.9 + LOGO_DX, y: 40 + LOGO_DY };
const DIR = (() => { const dx = 413.5 - 475.9, dy = 222; const l = Math.hypot(dx, dy); return { x: dx / l, y: dy / l }; })();
const NRM = { x: -DIR.y, y: DIR.x }; // perpendiculaire (vers la gauche-haut)… on prend la droite : -NRM
const bande = (g: number, L = 4000) => {
  const a = (s: number, t: number) => `${P0.x + DIR.x * s + -NRM.x * t},${P0.y + DIR.y * s + -NRM.y * t}`;
  return `${a(-L, -g / 2)} ${a(L, -g / 2)} ${a(L, g / 2)} ${a(-L, g / 2)}`;
};
const demiPlan = (side: 1 | -1, L = 4000) => {
  const a = (s: number, t: number) => `${P0.x + DIR.x * s + -NRM.x * t},${P0.y + DIR.y * s + -NRM.y * t}`;
  return `${a(-L, 0)} ${a(L, 0)} ${a(L, side * L)} ${a(-L, side * L)}`;
};

// ---------------- accroche ----------------
const MOTS: { t: string; x: number; y: number; s: number; c: string }[] = [
  { t: "Comment", x: 540, y: 700, s: 118, c: C.cream },
  { t: "on fait", x: 540, y: 838, s: 118, c: C.cream },
  { t: "une", x: 540, y: 976, s: 118, c: C.cream },
  { t: "animation ?", x: 540, y: 1128, s: 132, c: C.lav },
];
const Accroche: React.FC<{ f: number }> = ({ f }) => {
  const imp = TL.logoLand;
  return (
    <>
      {MOTS.map((m, i) => {
        // vivant : léger souffle ; à l'impact, chaque mot est soufflé et tombe
        const b = Math.sin((f + i * 5) / 6) * 2.2;
        const t = Math.max(0, f - TL.logoIn);
        const side = i % 2 ? 1 : -1;
        const vx = side * (40 + i * 9), vy = -(30 - i * 5);
        const dx = vx * t, dy = vy * t + 3.4 * t * t;
        const rot = side * t * (5 + i * 2);
        // le logo qui arrive de très près fait reculer les mots (anticipation)
        const ant = tw(f, TL.logoIn, imp, 0, 1, eIn);
        const sc = 1 - 0.06 * ant;
        if (dy > 1400) return null;
        return (
          <div key={i} style={{ position: "absolute", left: 0, top: 0, width: 1080, transform: `translate(${dx}px, ${m.y - m.s * 0.5 + dy + b}px) rotate(${rot}deg) scale(${sc})`, transformOrigin: "540px 60px", textAlign: "center", fontFamily: DISPLAY, fontWeight: 800, fontSize: m.s, lineHeight: 1, letterSpacing: "-0.02em", color: m.c }}>
            {m.t}
          </div>
        );
      })}
    </>
  );
};

// ---------------- AE dans la fente / plein écran ----------------
const EcranAE: React.FC<{ f: number; clip?: string; draw: number; reveal?: boolean }> = ({ f, clip, draw, reveal }) => {
  const { cx, cy, k } = camAt(f);
  let e = etat(f);
  let nForce: number | undefined;
  if (reveal) {
    const base = etat(212);
    nForce = f < TL.reveal + 16 ? 191 : Math.min(191, (f - TL.reveal - 16) * 6);
    e = { ...base, f, bottomTab: "tl", leftTab: "projet", zoomTL: 0, twirl: "", selLayer: "", kfSel: false, kfEase: true, cti: nForce, cacheMax: 0, rendering: true, graph: false };
  }
  return (
    <AbsoluteFill style={{ clipPath: clip }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "0 0", transform: `translate(540px, 960px) scale(${k}) translate(${-cx}px, ${-cy}px)` }}>
        <AEScreen e={e} f={f} draw={draw} nForce={nForce} />
        {!reveal && f >= TL.montage && f < TL.dive + 4 && <Cursor e={e} />}
      </div>
    </AbsoluteFill>
  );
};

// ---------------- fin ----------------
const Fin: React.FC<{ f: number }> = ({ f }) => {
  const L = (txt: string, a: number, y: number, s: number, c: string, font = DISPLAY, w = 700, ls = "-0.01em") => {
    const u = eOut(seg(f, a, a + 9));
    return (
      <div style={{ position: "absolute", left: 0, top: y, width: 1080, height: s * 1.25, overflow: "hidden" }}>
        <div style={{ transform: `translateY(${(1 - u) * s * 1.2}px)`, textAlign: "center", fontFamily: font, fontWeight: w, fontSize: s, lineHeight: 1.2, color: c, letterSpacing: ls }}>{txt}</div>
      </div>
    );
  };
  return (
    <>
      {L("Ton affiche", TL.fin, 1214, 64, C.cream)}
      {L("peut prendre vie.", TL.fin + 3, 1294, 64, C.cream)}
      {L("ÉCRIS AU", TL.fin + 8, 1452, 26, C.lav, MONO, 500, "0.24em")}
      {L("+237 682 61 12 16", TL.fin + 10, 1492, 58, C.cream, DISPLAY, 600, "0")}
    </>
  );
};

export const Film: React.FC = () => {
  const f = useCurrentFrame();

  // ---- 1. accroche + logo qui s'écrase + fente ----
  if (f < TL.drawEnd) {
    const land = TL.logoLand;
    const sIn = f < TL.logoIn ? 0 : track(f, [[TL.logoIn, 3.6], [land, 1]], eOut);
    const shake = f >= land ? Math.exp(-(f - land) / 2.5) * 9 : 0;
    const shx = shake * Math.sin(f * 2.7), shy = shake * Math.cos(f * 3.3);
    const bar = tw(f, TL.slash, TL.slash + 4, 0, 1, eOut);
    const flash = f >= TL.slash && f < TL.slash + 4 ? 0.22 * (1 - (f - TL.slash) / 4) : 0;
    // ouverture : lente anticipation, puis accélère
    const g = f < TL.split ? 0 : track(f, [[TL.split, 0], [TL.split + 5, 46], [TL.split + 18, 2600]], eIn);
    const off = g / 2;
    return (
      <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
        <Fond />
        <div style={{ position: "absolute", inset: 0, transform: `translate(${shx}px, ${shy}px)` }}>
          {f < land + 16 && <Accroche f={f} />}
          {sIn > 0 && (
            <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
              <defs>
                <clipPath id="g"><polygon points={demiPlan(-1)} /></clipPath>
                <clipPath id="d"><polygon points={demiPlan(1)} /></clipPath>
              </defs>
              <g transform={`translate(540 1010) scale(${sIn}) translate(-540 -1010)`}>
                <g transform={`translate(${NRM.x * off} ${NRM.y * off})`}>
                  <g clipPath="url(#g)"><g transform={`translate(${LOGO_DX} ${LOGO_DY})`}><LogoSVG bar={bar} /></g></g>
                </g>
                <g transform={`translate(${-NRM.x * off} ${-NRM.y * off})`}>
                  <g clipPath="url(#d)"><g transform={`translate(${LOGO_DX} ${LOGO_DY})`}><LogoSVG bar={bar} /></g></g>
                </g>
              </g>
            </svg>
          )}
        </div>
        {g > 0 && (
          <>
            <EcranAE f={f} draw={f - TL.drawStart} clip={`polygon(${bande(g).split(" ").map((p) => p.replace(",", "px ") + "px").join(", ")})`} />
            {/* lèvres de la fente : fil Klein */}
            <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
              <polygon points={bande(g)} fill="none" stroke={C.klein} strokeWidth={5} />
            </svg>
          </>
        )}
        <AbsoluteFill style={{ background: "#fff", opacity: flash, mixBlendMode: "screen" }} />
        <Grain f={f} />
      </AbsoluteFill>
    );
  }

  // ---- 2. montage dans After Effects + plongée ----
  if (f < TL.plein) {
    return (
      <AbsoluteFill style={{ background: C.ink }}>
        <EcranAE f={f} draw={9999} />
        <Grain f={f} o={0.16} />
      </AbsoluteFill>
    );
  }

  // ---- 3. le rendu final, plein écran ----
  if (f < TL.reveal) {
    const n = Math.min(191, f - 198);
    return (
      <AbsoluteFill style={{ background: "#000" }}>
        <Img src={staticFile(`coca/final/${pad(n, 3)}.jpg`)} style={{ width: 1080, height: 1920 }} />
      </AbsoluteFill>
    );
  }

  // ---- 4. recul : l'écran After Effects complet en 16:9, puis le logiciel se défait ----
  if (f < TL.logoAnim) {
    const draw = f < TL.undraw ? 9999 : lerp(44, -12, seg(f, TL.undraw, TL.undraw + 14));
    const tIn = TL.reveal + 14, tOut = TL.zoomOut;
    const ligne = (txt: string, y: number, a: number, dir: 1 | -1) => {
      const u = eOut(seg(f, a, a + 8));
      const v = eIn(seg(f, tOut, tOut + 7));
      return (
        <div style={{ position: "absolute", left: 0, top: y, width: 1080, height: 100, overflow: "hidden" }}>
          <div style={{ transform: `translateY(${(1 - u) * 100 * dir + v * 110 * -dir}px)`, textAlign: "center", fontFamily: DISPLAY, fontWeight: 800, fontSize: 76, lineHeight: "100px", color: C.cream, letterSpacing: "-0.02em" }}>{txt}</div>
        </div>
      );
    };
    return (
      <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
        <Fond />
        <EcranAE f={f} draw={draw} reveal />
        {ligne("Tout ça ?", 470, tIn, 1)}
        {ligne("Une animation.", 1350, tIn + 6, -1)}
        <Grain f={f} />
      </AbsoluteFill>
    );
  }

  // ---- 5. animation du logo (v5, accélérée) + message final ----
  const L = f - TL.logoAnim;
  const flash = L >= 61 && L < 64 ? 0.18 * (1 - (L - 61) / 3) : 0;
  return (
    <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
      <Fond />
      <LogoAnim L={L} />
      <Fin f={f} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash, mixBlendMode: "screen" }} />
      <Grain f={f} />
    </AbsoluteFill>
  );
};
