import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { AEScreen, Cursor } from "./ae/AEScreen";
import { etat, compCX, compCY, META_LAYERS, Etat } from "./ae/etat";
import { C, TL, clamp, eIn, eIO, eOut, lerp, pad, rand, seg, track, tw } from "./lib";
import { DISPLAY, MONO } from "./fonts";
import { LogoAnim } from "./LogoAnim";

// ---------------- caméra sur l'écran After Effects ----------------
// clés [image, cx, cy, k] : point de l'écran AE au centre de l'image verticale, et grossissement
const CAM: [number, number, number, number][] = [
  [TL.split, 966, 314, 1.0],
  [TL.drawEnd, 1250, 470, 1.12],
  [89, 210, 330, 2.6], // panneau Projet
  [93, 210, 330, 2.6],
  [101, 420, 700, 2.2], // on suit le glisser-déposer
  [104, 420, 700, 2.2],
  [110, 958, 380, 2.4], // le plan brut arrive dans le viewer
  [114, 958, 380, 2.4],
  [119, 1150, 540, 1.778], // éditeur de graphiques + viewer
  [146, 1150, 540, 1.778],
  [151, 980, 320, 3.2], // trajectoire du citron, de près
  [180, 980, 320, 3.2],
  [185, 225, 400, 2.4], // Lumetri
  [203, 225, 400, 2.4],
  [207, 958, 380, 2.4], // résultat étalonné
  [212, 958, 380, 2.4],
  [215, 980, 330, 2.9], // frappe du texte
  [228, 980, 330, 2.9],
  [232, 1060, 600, 2.0], // images clés
  [240, 1060, 600, 2.0],
  [243, 1700, 700, 2.6], // file d'attente de rendu
  [TL.dive, 1700, 700, 2.6],
];

function camAt(f: number) {
  let cx: number, cy: number, k: number;
  if (f < TL.dive) {
    cx = track(f, CAM.map((c) => [c[0], c[1]] as [number, number]), eIO);
    cy = track(f, CAM.map((c) => [c[0], c[2]] as [number, number]), eIO);
    k = track(f, CAM.map((c) => [c[0], c[3]] as [number, number]), eIO);
  } else {
    const u = seg(f, TL.dive, TL.plein);
    k = Math.exp(lerp(Math.log(2.6), Math.log(4.0), eIn(u)));
    cx = lerp(1700, compCX, eIO(u));
    cy = lerp(700, compCY, eIO(u));
  }
  const hw = 540 / k, hh = 960 / k;
  if (hw <= 960 && hh <= 540) {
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
  const s = Math.floor(f / 2);
  const dx = Math.floor(rand(s) * 300), dy = Math.floor(rand(s + 7) * 400);
  return (
    <AbsoluteFill style={{ backgroundImage: `url(${staticFile("grain.png")})`, backgroundPosition: `${-dx}px ${-dy}px`, backgroundSize: "1080px 1350px", mixBlendMode: "soft-light", opacity: o, pointerEvents: "none" }} />
  );
};
const imgFinal = (n: number) => staticFile(`coca/final/${pad(Math.max(0, Math.min(191, Math.round(n))), 3)}.jpg`);

// ---------------- logo NEUF (mêmes cotes que l'animation) ----------------
const CX: Record<string, number> = { N: 215.5, E: 384, U: 545, F: 706 };
const COL: Record<string, string> = { N: C.cream, E: C.cream, U: C.lav, F: C.lav };
const BASE = 222;
const LogoSVG: React.FC<{ bar: number }> = ({ bar }) => {
  const X = (y: number) => 490 - (90 * (y + 10)) / 320;
  const y2 = lerp(40, 262, bar);
  return (
    <g>
      {["N", "E", "U", "F"].map((k) => (
        <text key={k} x={CX[k]} y={BASE} fontFamily="Unbounded" fontWeight={800} fontSize={190} textAnchor="middle" fill={COL[k]}>{k}</text>
      ))}
      {bar > 0 && <line x1={X(40)} y1={40} x2={X(y2)} y2={y2} stroke={C.klein} strokeWidth={16} strokeLinecap="round" />}
    </g>
  );
};
const LOGO_DX = 88, LOGO_DY = 859;
const P0 = { x: 475.9 + LOGO_DX, y: 40 + LOGO_DY };
const DIR = (() => { const dx = 413.5 - 475.9, dy = 222; const l = Math.hypot(dx, dy); return { x: dx / l, y: dy / l }; })();
const NRM = { x: -DIR.y, y: DIR.x };
const pt = (s: number, t: number) => `${P0.x + DIR.x * s - NRM.x * t},${P0.y + DIR.y * s - NRM.y * t}`;
const bande = (g: number, L = 4000) => `${pt(-L, -g / 2)} ${pt(L, -g / 2)} ${pt(L, g / 2)} ${pt(-L, g / 2)}`;
const demiPlan = (side: 1 | -1, L = 4000) => `${pt(-L, 0)} ${pt(L, 0)} ${pt(L, side * L)} ${pt(-L, side * L)}`;

// ---------------- 1. accroche : « Personne n'a filmé ça. » ----------------
// Image 0 = l'image la plus forte de la pub. Puis une tête de lecture After Effects l'attrape et rembobine.
const Accroche: React.FC<{ f: number }> = ({ f }) => {
  // image de la pub : vit doucement, puis rembobinage qui accélère jusqu'à l'image 0
  const n = f < TL.rewind ? 100 + f * 0.6 : lerp(107, 0, eIn(seg(f, TL.rewind + 2, TL.collapse)));
  const col = eIn(seg(f, TL.collapse, TL.logoIn)); // l'image se replie en composition vide
  const sc = lerp(1, 0.08, col);
  const strip = eOut(seg(f, TL.rewind - 2, TL.rewind + 2)) * (1 - eIn(seg(f, TL.collapse, TL.collapse + 3)));
  // la règle AE en bas : la tête de lecture recule avec l'image
  const ctiX = lerp(120, 960, n / 191);
  const lignes: [string, string][] = [["Personne", C.ink], ["n'a filmé", C.ink], ["ça.", C.klein]];
  const sortie = eIn(seg(f, TL.rewind + 6, TL.collapse));
  return (
    <>
      <div style={{ position: "absolute", left: 540 - 540 * sc, top: 960 - 960 * sc, width: 1080 * sc, height: 1920 * sc, overflow: "hidden", background: "#000" }}>
        <Img src={imgFinal(n)} style={{ width: "100%", height: "100%" }} />
        {/* bandes de rembobinage : légère instabilité horizontale, comme une tête de lecture qui force */}
        {f >= TL.rewind + 2 && f < TL.collapse && (
          <AbsoluteFill style={{ background: `repeating-linear-gradient(180deg, rgba(255,255,255,0) 0 ${37 + (f % 5) * 9}px, rgba(255,255,255,.10) ${37 + (f % 5) * 9}px ${40 + (f % 5) * 9}px)`, mixBlendMode: "screen" }} />
        )}
        {col === 0 && lignes.map(([t, c], i) => (
          <div key={i} style={{ position: "absolute", left: 66, top: 150 + i * 150, height: 150, overflow: "hidden", width: 1000 }}>
            <div style={{ transform: `translateY(${sortie * 160 * (1 + i * 0.15)}px)`, fontFamily: DISPLAY, fontWeight: 800, fontSize: 128, lineHeight: "150px", letterSpacing: "-0.03em", color: c }}>{t}</div>
          </div>
        ))}
      </div>
      {strip > 0 && (
        <div style={{ position: "absolute", left: 60, top: 1520 + (1 - strip) * 60, width: 960, height: 74, opacity: strip, background: "rgba(24,24,24,.92)", border: "1px solid #3a3a3a", borderRadius: 4 }}>
          <div style={{ position: "absolute", left: 60, right: 40, top: 12, height: 6, background: "#555" }} />
          <div style={{ position: "absolute", left: 60, top: 12, height: 6, width: Math.max(0, ctiX - 60), background: "#39b54a" }} />
          {Array.from({ length: 9 }).map((_, i) => (
            <div key={i} style={{ position: "absolute", left: 60 + i * 107, top: 30, width: 1, height: 14, background: "#888" }} />
          ))}
          {Array.from({ length: 9 }).map((_, i) => (
            <div key={"t" + i} style={{ position: "absolute", left: 64 + i * 107, top: 46, fontFamily: "'Source Sans 3'", fontSize: 18, color: "#aaa" }}>{i === 0 ? "0s" : pad(i) + "s"}</div>
          ))}
          <div style={{ position: "absolute", left: ctiX, top: 0, width: 2, height: 74, background: "#2d8ceb" }} />
          <svg style={{ position: "absolute", left: ctiX - 11, top: -14 }} width={24} height={30} viewBox="0 0 15 26"><path d="M1 0h13v15l-6.5 9L1 15z" fill="#2d8ceb" /></svg>
          {/* le curseur tient la tête de lecture */}
          <svg style={{ position: "absolute", left: ctiX + 2, top: 8 }} width={33} height={48} viewBox="0 0 22 32">
            <path d="M1 1 L1 24 L6.5 18.8 L10.4 28 L14 26.4 L10.2 17.6 L17.6 17.6 Z" fill="#000" stroke="#fff" strokeWidth={1.6} strokeLinejoin="round" />
          </svg>
        </div>
      )}
    </>
  );
};

// ---------------- AE (fente, montage, plongée) ----------------
const EcranAE: React.FC<{ f: number; clip?: string; draw: number }> = ({ f, clip, draw }) => {
  const { cx, cy, k } = camAt(f);
  const e = etat(f);
  return (
    <AbsoluteFill style={{ clipPath: clip }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "0 0", transform: `translate(540px, 960px) scale(${k}) translate(${-cx}px, ${-cy}px)` }}>
        <AEScreen e={e} f={f} draw={draw} />
        {f >= TL.montage && f < TL.dive + 4 && <Cursor e={e} />}
      </div>
    </AbsoluteFill>
  );
};

// ---------------- légendes du montage : on comprend chaque geste ----------------
const ETAPES: [string, number, number][] = [
  ["On importe les plans.", 85, 114],
  ["On règle la vitesse.", 114, 146],
  ["On anime le citron.", 146, 180],
  ["On étalonne.", 180, 212],
  ["On pose le texte.", 212, 240],
  ["On lance le rendu.", 240, 254],
];
const Legende: React.FC<{ f: number }> = ({ f }) => {
  const cur = ETAPES.find(([, a, b]) => f >= a && f < b);
  if (!cur) return null;
  const [txt, a, b] = cur;
  const u = eOut(seg(f, a, a + 7));
  const v = eIn(seg(f, b - 4, b));
  const last = b === 254;
  return (
    <>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 380, background: `linear-gradient(180deg, rgba(20,18,16,.92) 0%, rgba(20,18,16,.78) 55%, rgba(20,18,16,0) 100%)`, opacity: last ? 1 - v : 1 }} />
      <div style={{ position: "absolute", left: 0, top: 150, width: 1080, height: 90, overflow: "hidden" }}>
        <div style={{ transform: `translateY(${(1 - u) * 90 - v * 90}px)`, textAlign: "center", fontFamily: DISPLAY, fontWeight: 800, fontSize: 62, lineHeight: "90px", letterSpacing: "-0.02em", color: C.cream }}>{txt}</div>
      </div>
    </>
  );
};

// ---------------- révélation : la vraie composition de la vidéo ----------------
const metaCTI = (f: number) => {
  if (f < TL.metaRewind) return 405;
  if (f < TL.metaRewind + 28) return lerp(405, 0, eIO(seg(f, TL.metaRewind, TL.metaRewind + 28)));
  if (f < TL.metaZoom - 2) return 0;
  return TL.logoAnim;
};
function camMeta(f: number) {
  if (f < TL.metaZoom) {
    const e = eIO(seg(f, TL.meta, TL.meta + 12));
    return { k: Math.exp(lerp(Math.log(4.0), Math.log(0.5625), e)), cx: lerp(compCX, 960, e), cy: lerp(compCY, 540, e) };
  }
  const u = seg(f, TL.metaZoom, TL.logoAnim);
  return { k: Math.exp(lerp(Math.log(0.5625), Math.log(4.0), eIn(u))), cx: lerp(960, compCX, eOut(u)), cy: lerp(540, compCY, eOut(u)) };
}
const Revelation: React.FC<{ f: number }> = ({ f }) => {
  const cti = metaCTI(f);
  const base = etat(200);
  const e: Etat = {
    ...base, f: 9999, cti, total: 576, layers: META_LAYERS, comp: "NEUF_VIDEO_24s", meta: true, cacheMax: 576,
    bottomTab: "tl", leftTab: "projet", zoomTL: 0, twirl: "", selLayer: "", graph: false, chemin: 0, rendering: false, marquee: null,
  };
  const { cx, cy, k } = camMeta(f);
  const n = Math.round(cti);
  const viewer = (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transform: "scale(0.25)", transformOrigin: "0 0" }}>
      <Scene f={n >= TL.meta && n < TL.logoAnim ? 405 : n} inner />
    </div>
  );
  const ligne = (txt: string, y: number, a: number, dir: 1 | -1, c: string = C.cream, s = 66) => {
    const u = eOut(seg(f, a, a + 8));
    const v = eIn(seg(f, TL.metaZoom, TL.metaZoom + 6));
    return (
      <div style={{ position: "absolute", left: 0, top: y, width: 1080, height: s * 1.4, overflow: "hidden" }}>
        <div style={{ transform: `translateY(${((1 - u) * dir + v * -dir) * s * 1.4}px)`, textAlign: "center", fontFamily: DISPLAY, fontWeight: 800, fontSize: s, lineHeight: `${s * 1.4}px`, color: c, letterSpacing: "-0.02em" }}>{txt}</div>
      </div>
    );
  };
  return (
    <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
      <Fond />
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "0 0", transform: `translate(540px, 960px) scale(${k}) translate(${-cx}px, ${-cy}px)` }}>
        <AEScreen e={e} f={f} draw={9999} viewerNode={viewer} />
      </div>
      {ligne("Tout ce que tu", 380, TL.meta + 12, 1)}
      {ligne("viens de voir…", 472, TL.meta + 15, 1)}
      {ligne("…même le logiciel,", 1300, TL.metaRewind + 10, -1)}
      {ligne("c'est une animation.", 1392, TL.metaRewind + 20, -1, C.lav)}
      <Grain f={f} />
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
      {L("ÉCRIS AU", TL.fin + 6, 1452, 26, C.lav, MONO, 500, "0.24em")}
      {L("+237 682 61 12 16", TL.fin + 8, 1492, 58, C.cream, DISPLAY, 600, "0")}
    </>
  );
};

// ---------------- la vidéo, image par image ----------------
export const Scene: React.FC<{ f: number; inner?: boolean }> = ({ f, inner }) => {
  // 1. accroche + logo qui s'écrase + fente
  if (f < TL.drawEnd) {
    const land = TL.logoLand;
    const sIn = f < TL.logoIn ? 0 : track(f, [[TL.logoIn, 3.6], [land, 1]], eOut);
    const shake = f >= land ? Math.exp(-(f - land) / 2.5) * 9 : 0;
    const shx = shake * Math.sin(f * 2.7), shy = shake * Math.cos(f * 3.3);
    const bar = tw(f, TL.slash, TL.slash + 4, 0, 1, eOut);
    const flash = f >= TL.slash && f < TL.slash + 4 ? 0.22 * (1 - (f - TL.slash) / 4) : 0;
    const g = f < TL.split ? 0 : track(f, [[TL.split, 0], [TL.split + 5, 46], [TL.split + 18, 2600]], eIn);
    const off = g / 2;
    return (
      <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
        <Fond />
        {f < TL.logoIn + 1 && <Accroche f={f} />}
        <div style={{ position: "absolute", inset: 0, transform: `translate(${shx}px, ${shy}px)` }}>
          {sIn > 0 && (
            <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
              <defs>
                <clipPath id={inner ? "gi" : "g"}><polygon points={demiPlan(-1)} /></clipPath>
                <clipPath id={inner ? "di" : "d"}><polygon points={demiPlan(1)} /></clipPath>
              </defs>
              <g transform={`translate(540 1010) scale(${sIn}) translate(-540 -1010)`}>
                <g transform={`translate(${NRM.x * off} ${NRM.y * off})`}>
                  <g clipPath={`url(#${inner ? "gi" : "g"})`}><g transform={`translate(${LOGO_DX} ${LOGO_DY})`}><LogoSVG bar={bar} /></g></g>
                </g>
                <g transform={`translate(${-NRM.x * off} ${-NRM.y * off})`}>
                  <g clipPath={`url(#${inner ? "di" : "d"})`}><g transform={`translate(${LOGO_DX} ${LOGO_DY})`}><LogoSVG bar={bar} /></g></g>
                </g>
              </g>
            </svg>
          )}
        </div>
        {g > 0 && (
          <>
            <EcranAE f={f} draw={f - TL.drawStart} clip={`polygon(${bande(g).split(" ").map((p) => p.replace(",", "px ") + "px").join(", ")})`} />
            <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
              <polygon points={bande(g)} fill="none" stroke={C.klein} strokeWidth={5} />
            </svg>
          </>
        )}
        <AbsoluteFill style={{ background: "#fff", opacity: flash, mixBlendMode: "screen" }} />
        {!inner && <Grain f={f} />}
      </AbsoluteFill>
    );
  }

  // 2. montage dans After Effects (avec légendes) + plongée
  if (f < TL.plein) {
    return (
      <AbsoluteFill style={{ background: C.ink }}>
        <EcranAE f={f} draw={9999} />
        {!inner && <Legende f={f} />}
        {!inner && <Grain f={f} o={0.14} />}
      </AbsoluteFill>
    );
  }

  // 3. le rendu final, plein écran
  if (f < TL.meta) {
    return (
      <AbsoluteFill style={{ background: "#000" }}>
        <Img src={imgFinal(f - 214)} style={{ width: 1080, height: 1920 }} />
      </AbsoluteFill>
    );
  }

  // 4. révélation : on recule, c'est la composition de toute la vidéo, la tête de lecture rembobine tout
  if (f < TL.logoAnim) return <Revelation f={f} />;

  // 5. logo + message final
  const L = f - TL.logoAnim;
  const flash = L >= 61 && L < 64 ? 0.18 * (1 - (L - 61) / 3) : 0;
  return (
    <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
      <Fond />
      <LogoAnim L={L} />
      <Fin f={f} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash, mixBlendMode: "screen" }} />
      {!inner && <Grain f={f} />}
    </AbsoluteFill>
  );
};

export const Film: React.FC = () => <Scene f={useCurrentFrame()} />;
