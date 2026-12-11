import React, { createContext, useContext } from "react";
import { clamp } from "../lib";
import { UI } from "../fonts";

// « Le logiciel se dessine » : chaque élément a un retard qui dépend de sa distance à l'origine du dessin.
// t = temps de dessin en images (grand = tout est dessiné). ox, oy = origine (la fente du logo).
export const DrawCtx = createContext({ t: 9999, ox: 958, oy: 360 });

export const useDelay = (x: number, y: number) => {
  const { t, ox, oy } = useContext(DrawCtx);
  const d = Math.hypot((x - ox) * 1.0, (y - oy) * 1.25) / 1150; // 0..~1
  return { t, d: d * 26 };
};

// Panneau : le contour se trace, puis le fond se pose (volet), sans fondu.
export const Box: React.FC<{
  x: number; y: number; w: number; h: number; bg?: string; line?: string; r?: number; z?: number; children?: React.ReactNode; noDraw?: boolean;
}> = ({ x, y, w, h, bg = "#232323", line = "#3a3a3a", r = 0, children, z, noDraw }) => {
  const { t, d } = useDelay(x + w / 2, y + h / 2);
  const p1 = noDraw ? 1 : clamp((t - d) / 7);
  const p2 = noDraw ? 1 : clamp((t - d - 4) / 6);
  if (p1 <= 0) return null;
  const ln = (s: React.CSSProperties) => <div style={{ position: "absolute", background: line, ...s }} />;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, zIndex: z }}>
      <div style={{ position: "absolute", inset: 0, background: bg, borderRadius: r, clipPath: `inset(0 0 ${(1 - p2) * 100}% 0)` }} />
      {p2 < 1 && (
        <>
          {ln({ left: 0, top: 0, height: 1, width: `${p1 * 100}%` })}
          {ln({ right: 0, top: 0, width: 1, height: `${p1 * 100}%` })}
          {ln({ right: 0, bottom: 0, height: 1, width: `${p1 * 100}%` })}
          {ln({ left: 0, bottom: 0, width: 1, height: `${p1 * 100}%` })}
        </>
      )}
      {p2 > 0.5 && children}
    </div>
  );
};

// Texte d'interface : révélé de gauche à droite (volet), positions en coordonnées absolues de l'écran AE.
export const Tx: React.FC<{
  x: number; y: number; s?: number; c?: string; w?: number; children: React.ReactNode; font?: string; ls?: number; right?: boolean; noDraw?: boolean; style?: React.CSSProperties;
}> = ({ x, y, s = 12.5, c = "#c2c2c2", w = 400, children, font = UI, ls = 0, right, noDraw, style }) => {
  const { t, d } = useDelay(x, y);
  const p = noDraw ? 1 : clamp((t - d - 8) / 5);
  if (p <= 0) return null;
  return (
    <div
      style={{
        position: "absolute", left: right ? undefined : x, right: right ? 1920 - x : undefined, top: y,
        fontFamily: font, fontSize: s, color: c, fontWeight: w, letterSpacing: ls, whiteSpace: "nowrap", lineHeight: 1,
        clipPath: `inset(-4px ${(1 - p) * 100}% -4px -4px)`, ...style,
      }}
    >
      {children}
    </div>
  );
};

// Élément quelconque (icône…) : apparaît d'un coup d'échelle quand la vague l'atteint.
export const Pop: React.FC<{ x: number; y: number; children: React.ReactNode; noDraw?: boolean }> = ({ x, y, children, noDraw }) => {
  const { t, d } = useDelay(x, y);
  const p = noDraw ? 1 : clamp((t - d - 7) / 4);
  if (p <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, transform: `scale(${p})`, transformOrigin: `${x + 8}px ${y + 8}px` }}>
      {children}
    </div>
  );
};

// Contenu brut (barres de calques…) : apparaît / disparaît avec le volet de son panneau.
export const Wipe: React.FC<{ x: number; y: number; w: number; h: number; children: React.ReactNode }> = ({ x, y, w, h, children }) => {
  const { t, d } = useDelay(x + w / 2, y + h / 2);
  const p2 = clamp((t - d - 4) / 6);
  if (p2 <= 0) return null;
  return <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, clipPath: `inset(${y}px ${1920 - x - w}px ${1080 - y - h * p2}px ${x}px)` }}>{children}</div>;
};
