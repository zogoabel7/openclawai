import React from "react";

// Petites icônes vectorielles dans l'esprit de l'interface After Effects (traits fins, gris clair)
type P = { x: number; y: number; s?: number; c?: string; o?: number };
const wrap = (x: number, y: number, s: number, o: number, children: React.ReactNode, w = 16, h = 16) => (
  <svg
    style={{ position: "absolute", left: x, top: y, overflow: "visible", opacity: o }}
    width={w * s}
    height={h * s}
    viewBox={`0 0 ${w} ${h}`}
  >
    {children}
  </svg>
);
const st = (c: string) => ({ fill: "none", stroke: c, strokeWidth: 1.3, strokeLinecap: "round" as const, strokeLinejoin: "round" as const });

export const Eye = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <>
    <path d="M1.5 8 Q8 2 14.5 8 Q8 14 1.5 8Z" {...st(c)} />
    <circle cx="8" cy="8" r="2.2" fill={c} />
  </>);
export const Speaker = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <>
    <path d="M2 6h3l4-3v10l-4-3H2z" {...st(c)} />
    <path d="M11.5 5.5q2 2.5 0 5" {...st(c)} />
  </>);
export const Dot = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <circle cx="8" cy="8" r="3.2" {...st(c)} />);
export const Lock = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <>
    <rect x="3.5" y="7.5" width="9" height="6.5" rx="1" {...st(c)} />
    <path d="M5.5 7.5V5a2.5 2.5 0 0 1 5 0v2.5" {...st(c)} />
  </>);
export const Folder = ({ x, y, s = 1, c = "#d8b94a", o = 1 }: P) =>
  wrap(x, y, s, o, <path d="M1.5 4h4.5l1.5 1.6h7v7.4h-13z" fill={c} opacity={0.9} />);
export const Film = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <>
    <rect x="2" y="3" width="12" height="10" rx="1" {...st(c)} />
    <path d="M5 3v10M11 3v10M2 6h3M2 10h3M11 6h3M11 10h3" {...st(c)} />
  </>);
export const Comp = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <>
    <rect x="1.5" y="3" width="13" height="10" rx="1.2" {...st(c)} />
    <path d="M1.5 6.5h13" {...st(c)} />
    <circle cx="4" cy="4.8" r="0.6" fill={c} />
  </>);
export const Img = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <>
    <rect x="2" y="3" width="12" height="10" rx="1" {...st(c)} />
    <path d="M3 12l3.5-4 2.5 3 2-2 2.5 3" {...st(c)} />
  </>);
export const TIcon = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <path d="M3 3.5h10M8 3.5v10M3 3.5v1.6M13 3.5v1.6" {...st(c)} />);
export const Adj = ({ x, y, s = 1, c = "#bdbdbd", o = 1 }: P) =>
  wrap(x, y, s, o, <>
    <rect x="2" y="3" width="12" height="10" rx="1" {...st(c)} />
    <path d="M8 3v10" {...st(c)} />
    <path d="M8 3h5a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1H8z" fill={c} opacity={0.5} />
  </>);
export const Search = ({ x, y, s = 1, c = "#9a9a9a", o = 1 }: P) =>
  wrap(x, y, s, o, <>
    <circle cx="7" cy="7" r="4.2" {...st(c)} />
    <path d="M10.2 10.2l3.6 3.6" {...st(c)} />
  </>);
export const Menu = ({ x, y, s = 1, c = "#9a9a9a", o = 1 }: P) =>
  wrap(x, y, s, o, <path d="M3 5h10M3 8h10M3 11h10" {...st(c)} />);
export const Twirl = ({ x, y, s = 1, c = "#bdbdbd", o = 1, open = false }: P & { open?: boolean }) =>
  wrap(x, y, s, o, open ? <path d="M4 6l4 4.5 4-4.5z" fill={c} /> : <path d="M6 4l4.5 4L6 12z" fill={c} />);
export const Stopwatch = ({ x, y, s = 1, c = "#bdbdbd", o = 1, on = false }: P & { on?: boolean }) =>
  wrap(x, y, s, o, <>
    <circle cx="8" cy="9" r="5" {...st(on ? "#2d8ceb" : c)} fill={on ? "rgba(45,140,235,.25)" : "none"} />
    <path d="M8 9V6.2M6.5 2.6h3M8 2.6v1.4" {...st(on ? "#2d8ceb" : c)} />
  </>);

// Barre d'outils After Effects (sélection, main, loupe, rotation, caméra, ancrage, formes, plume, texte, pinceau, tampon, gomme, roto, marionnette)
export const ToolGlyph = ({ k, x, y, c = "#c8c8c8", o = 1 }: { k: string; x: number; y: number; c?: string; o?: number }) => {
  const g: Record<string, React.ReactNode> = {
    home: <path d="M2.5 8L8 3l5.5 5M4 7v6h8V7" {...st(c)} />,
    sel: <path d="M4 2.5v10.5l3-3 2 4.2 1.6-.8-2-4.1H13z" fill={c} />,
    hand: <path d="M5 13V7M5 7V3.5M7.5 7V2.5M10 7V3.5M12.5 8V5.5M5 13q1 1.5 4 1.5 3.5 0 3.5-4V8" {...st(c)} />,
    zoom: <><circle cx="7" cy="7" r="4.2" {...st(c)} /><path d="M10.2 10.2l3.6 3.6M5 7h4M7 5v4" {...st(c)} /></>,
    rot: <path d="M12.5 8a4.5 4.5 0 1 1-1.5-3.4M11 2.5v2.4h-2.4" {...st(c)} />,
    cam: <><rect x="1.8" y="5" width="9" height="7" rx="1" {...st(c)} /><path d="M10.8 7.5l3.4-2v6l-3.4-2" {...st(c)} /></>,
    anchor: <><circle cx="8" cy="8" r="2.5" {...st(c)} /><path d="M8 2v3.5M8 10.5V14M2 8h3.5M10.5 8H14" {...st(c)} /></>,
    rect: <rect x="2.5" y="3.5" width="11" height="9" {...st(c)} />,
    pen: <path d="M8 2.5l4 6-4 5-4-5zM8 2.5v6" {...st(c)} />,
    text: <path d="M3 3.5h10M8 3.5v10M3 3.5v1.6M13 3.5v1.6" {...st(c)} />,
    brush: <path d="M13 2.5L7 9M7 9q-3 0-3 3.5 2.5 0 3.5-1.5" {...st(c)} />,
    stamp: <path d="M6 2.5h4v4l2 1.5v2H4V8l2-1.5zM3.5 13h9" {...st(c)} />,
    eraser: <path d="M3 10l6-6 4 4-6 6H5zM6.5 7.5l4 4" {...st(c)} />,
    roto: <><path d="M3 12q2-8 9-9" {...st(c)} /><circle cx="11" cy="11" r="2" {...st(c)} /></>,
    puppet: <><circle cx="8" cy="3.5" r="1.6" {...st(c)} /><path d="M8 5v5M4 7h8M8 10l-3 4M8 10l3 4" {...st(c)} /></>,
  };
  return (
    <svg style={{ position: "absolute", left: x, top: y, opacity: o }} width={18} height={18} viewBox="0 0 16 16">
      {g[k]}
    </svg>
  );
};

// Curseur flèche (macOS), pointe en (0,0)
export const Arrow = ({ press = 0 }: { press?: number }) => (
  <svg width={22} height={32} viewBox="0 0 22 32" style={{ overflow: "visible", transform: `scale(${1 - 0.12 * press})`, transformOrigin: "0 0" }}>
    <path d="M1 1 L1 24 L6.5 18.8 L10.4 28 L14 26.4 L10.2 17.6 L17.6 17.6 Z" fill="#000" stroke="#fff" strokeWidth={1.6} strokeLinejoin="round" />
  </svg>
);
// Curseur texte (I-beam)
export const IBeam = () => (
  <svg width={14} height={28} viewBox="0 0 14 28" style={{ overflow: "visible", transform: "translate(-7px,-14px)" }}>
    <path d="M3 2h3.5Q7 2 7 4v20q0 2 .5 2H11M3 26h3.5Q7 26 7 24M11 2H7.5Q7 2 7 4" fill="none" stroke="#fff" strokeWidth={3.4} />
    <path d="M3 2h3.5Q7 2 7 4v20q0 2 .5 2H11M3 26h3.5Q7 26 7 24M11 2H7.5Q7 2 7 4" fill="none" stroke="#000" strokeWidth={1.4} />
  </svg>
);
