import React from "react";
import { Img, staticFile } from "remotion";
import { DrawCtx, Box, Tx, Pop, Wipe } from "./draw";
import * as I from "./icons";
import { G, Etat, rx, viewerSrc, compCX, compCY, GR, gX, gY, vit, CHEMIN, citronAt } from "./etat";
import { UI, MONO } from "../fonts";
import { clamp, pad, tc } from "../lib";

const BLUE = "#2d8ceb";
const TXT = "#c2c2c2";
const DIM = "#8b8b8b";
const PANEL = "#232323";
const STRIP = "#1c1c1c";

const Tab: React.FC<{ x: number; y: number; label: string; active?: boolean; menu?: boolean; focus?: boolean }> = ({ x, y, label, active, menu, focus }) => (
  <>
    <Tx x={x} y={y + 8} s={12.5} c={active ? "#e9e9e9" : "#9a9a9a"} w={active ? 600 : 400}>{label}</Tx>
    {menu && <Pop x={x + label.length * 6.6 + 6} y={y + 4}><I.Menu x={x + label.length * 6.6 + 6} y={y + 4} s={0.9} /></Pop>}
    {active && focus && <Box x={x - 4} y={y + 24} w={label.length * 6.6 + 30} h={2} bg={BLUE} line={BLUE} />}
  </>
);

// ---------- viewer (la composition) ----------
const Viewer: React.FC<{ e: Etat; f: number; node?: React.ReactNode }> = ({ e, f, node }) => {
  const v = viewerSrc(e, f);
  const { compX: x, compY: y, compW: w, compH: h } = G;
  const src = (dir: string, n: number) =>
    staticFile(`coca/${dir === "final" ? "final" : dir}/${pad(Math.max(0, Math.min(191, n)), 3)}.jpg`);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, overflow: "hidden", background: "#000" }}>
      {node}
      {!node && v.dir === "brut" && <Img src={src("brut", v.n)} style={{ position: "absolute", width: w, height: h, filter: "saturate(0.5) contrast(0.8) brightness(1.07)" }} />}
      {!node && (v.dir === "etal" || (v.dir === "brut" && v.grade > 0)) && (
        <Img src={src("etal", v.n)} style={{ position: "absolute", width: w, height: h, opacity: v.dir === "etal" ? 1 : v.grade }} />
      )}
      {!node && v.dir === "final" && <Img src={src("final", v.n)} style={{ position: "absolute", width: w, height: h }} />}
      {/* calques de texte (PNG plein cadre 1080×1920, réduits à 25 %) */}
      {v.dir === "etal" && v.typed.length === 4 && (
        <Img src={staticFile("texte/l1.png")} style={{ position: "absolute", width: w, height: h }} />
      )}
      {v.dir === "etal" &&
        ["l2", "l3", "l4", "l5", "l6", "l7", "l8", "l9"].slice(0, v.texts).map((k) => (
          <Img key={k} src={staticFile(`texte/${k}.png`)} style={{ position: "absolute", width: w, height: h }} />
        ))}
      {/* frappe au clavier du premier calque de texte */}
      {v.dir === "etal" && v.typed.length < 4 && f >= 216 && (
        <div style={{ position: "absolute", right: 70 * 0.25, top: 150 * 0.25 - 4, fontFamily: "Montserrat", fontWeight: 800, fontSize: 172 * 0.25, color: "#fff", lineHeight: 1, display: "flex", alignItems: "center" }}>
          {v.typed}
          <span style={{ display: "inline-block", width: 1.5, height: 40, background: "#fff", marginLeft: 1, opacity: Math.floor(f / 3) % 2 ? 1 : 0.15 }} />
        </div>
      )}
      {/* boîte du calque sélectionné pendant la frappe */}
      {v.dir === "etal" && f >= 216 && f < 227 && (
        <div style={{ position: "absolute", left: 560 * 0.25, top: 146 * 0.25, width: 452 * 0.25, height: 180 * 0.25, border: "1px solid #e04040" }} />
      )}
      {/* trajectoire du citron : chemin de mouvement en pointillés, images clés, boîte du calque */}
      {e.chemin > 0 && <Chemin e={e} />}
    </div>
  );
};

const Chemin: React.FC<{ e: Etat }> = ({ e }) => {
  const pts: string[] = [];
  const nMax = 24 + (128 - 24) * e.chemin;
  for (let n = 24; n <= nMax; n += 1) { const p = citronAt(n); pts.push(`${p.x * 0.25},${p.y * 0.25}`); }
  const c = citronAt(e.cti);
  const keys = [24, 48, 64, 96, 128];
  return (
    <svg width={270} height={480} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <polyline points={pts.join(" ")} fill="none" stroke="#e8e8e8" strokeWidth={1.1} strokeDasharray="1.2 2.6" />
      {CHEMIN.filter(([n]) => n <= nMax).map(([n, px, py]) => <circle key={n} cx={px * 0.25} cy={py * 0.25} r={0.9} fill="#e8e8e8" />)}
      {keys.filter((n) => n <= nMax).map((n) => {
        const p = citronAt(n); const sel = e.kfCitSel && n === 64;
        return <rect key={n} x={p.x * 0.25 - 3} y={p.y * 0.25 - 3} width={6} height={6} fill={sel ? "#ffffff" : "none"} stroke="#ffffff" strokeWidth={1} />;
      })}
      {e.kfCitSel && (() => { const p = citronAt(64); return (<>
        <line x1={p.x * 0.25 - 16} y1={p.y * 0.25 + 5} x2={p.x * 0.25 + 16} y2={p.y * 0.25 - 5} stroke="#fff" strokeWidth={0.8} />
        <circle cx={p.x * 0.25 - 16} cy={p.y * 0.25 + 5} r={1.8} fill="#fff" /><circle cx={p.x * 0.25 + 16} cy={p.y * 0.25 - 5} r={1.8} fill="#fff" />
      </>); })()}
      {/* boîte englobante du calque citron.png à l'image courante */}
      <rect x={c.x * 0.25 - 24} y={c.y * 0.25 - 22} width={48} height={44} fill="none" stroke="#e6d84a" strokeWidth={0.9} />
      {[[-24, -22], [24, -22], [-24, 22], [24, 22]].map(([dx, dy], i) => <rect key={i} x={c.x * 0.25 + dx - 1.6} y={c.y * 0.25 + dy - 1.6} width={3.2} height={3.2} fill="#e6d84a" />)}
      <circle cx={c.x * 0.25} cy={c.y * 0.25} r={2.2} fill="none" stroke="#e6d84a" strokeWidth={0.8} />
    </svg>
  );
};

// ---------- panneau Projet ----------
const Projet: React.FC<{ e: Etat }> = ({ e }) => {
  const rows: [number, React.ReactNode, string, string, string, string, string][] = [
    // indent, icône, nom, type, taille, cadence, durée
    [0, "folder", "01_SOURCES", "Dossier", "", "", ""],
    [1, "film", "citron_v2.mp4", "Vidéo MPEG", "9,1 Mo", "24", "Δ 0:00:10:00"],
    [1, "film", "citron_B.mp4", "Vidéo MPEG", "8,7 Mo", "24", "Δ 0:00:09:01"],
    [0, "folder", "02_HABILLAGE", "Dossier", "", "", ""],
    [1, "img", "logo_coca.png", "PNG", "184 Ko", "", ""],
    [0, "comp", "CITRON_FR_8s", "Composition", "", "24", "Δ 0:00:08:00"],
    [0, "folder", "Solides", "Dossier", "", "", ""],
  ];
  const y0 = 232;
  return (
    <>
      {/* vignette + infos du métrage sélectionné */}
      <Box x={14} y={100} w={44} h={78} bg="#111" line="#444">
        <Img src={staticFile("coca/brut/000.jpg")} style={{ width: 44, height: 78, opacity: 0.95 }} />
      </Box>
      <Tx x={68} y={102} c="#dedede" w={600}>citron_v2.mp4 ▾ , utilisé 1 fois</Tx>
      <Tx x={68} y={119} c={DIM}>720 x 1280 (1,00)</Tx>
      <Tx x={68} y={135} c={DIM}>Δ 0:00:10:00, 24,000 i/s</Tx>
      <Tx x={68} y={151} c={DIM}>Millions de couleurs</Tx>
      <Tx x={68} y={167} c={DIM}>H.264 · 48,000 kHz / 32 bits U / Stéréo</Tx>
      {/* recherche */}
      <Box x={10} y={188} w={316} h={20} bg="#1a1a1a" line="#3c3c3c">
        <I.Search x={6} y={2} s={1} />
      </Box>
      {/* en-têtes de colonnes */}
      <Box x={4} y={212} w={330} h={18} bg="#262626" line="#2e2e2e" />
      <Tx x={14} y={215} s={11.5} c={DIM}>Nom</Tx>
      <Tx x={120} y={215} s={11.5} c={DIM}>▲</Tx>
      <Tx x={140} y={215} s={11.5} c={DIM}>⬤</Tx>
      <Tx x={158} y={215} s={11.5} c={DIM}>Type</Tx>
      <Tx x={232} y={215} s={11.5} c={DIM}>Taille</Tx>
      <Tx x={280} y={215} s={11.5} c={DIM}>i/s</Tx>
      {rows.map(([ind, ic, nom, type, taille, ips], i) => {
        const y = y0 + i * 21;
        const sel = e.projSel && (i === 1 || i === 2);
        const x = 12 + (ind as number) * 16;
        const lab = ic === "folder" ? "#d8b94a" : ic === "comp" ? "#a89677" : ic === "img" ? "#9c9cc4" : "#8fb2ae";
        return (
          <React.Fragment key={i}>
            {sel && <div style={{ position: "absolute", left: 4, top: y - 2, width: 330, height: 20, background: "#3b4a5e" }} />}
            {ic === "folder" && <Pop x={x} y={y}><I.Twirl x={x - 2} y={y} s={0.8} c="#9a9a9a" open={i !== 6} /><I.Folder x={x + 12} y={y} s={0.95} /></Pop>}
            {ic === "film" && <Pop x={x} y={y}><I.Film x={x + 12} y={y} s={0.95} /></Pop>}
            {ic === "img" && <Pop x={x} y={y}><I.Img x={x + 12} y={y} s={0.95} /></Pop>}
            {ic === "comp" && <Pop x={x} y={y}><I.Comp x={x + 12} y={y} s={0.95} /></Pop>}
            <Tx x={x + 32} y={y + 2} c={sel ? "#fff" : TXT}>{nom}</Tx>
            <Pop x={140} y={y}><div style={{ position: "absolute", left: 141, top: y + 3, width: 9, height: 9, background: lab }} /></Pop>
            <Tx x={158} y={y + 2} c={DIM}>{type}</Tx>
            <Tx x={232} y={y + 2} c={DIM}>{taille}</Tx>
            <Tx x={282} y={y + 2} c={DIM}>{ips}</Tx>
          </React.Fragment>
        );
      })}
      {/* pied du panneau */}
      <Box x={4} y={614} w={330} h={26} bg="#202020" line="#2c2c2c" />
      <Pop x={14} y={619}><I.Folder x={14} y={619} s={0.9} c="#9a9a9a" /><I.Comp x={40} y={619} s={0.9} /></Pop>
      <Tx x={70} y={622} s={11.5} c={DIM}>8 bpc</Tx>
    </>
  );
};

// ---------- panneau Options d'effet : Lumetri Color ----------
const Lumetri: React.FC<{ e: Etat }> = ({ e }) => {
  const v = (n: number, d = 1) => n.toFixed(d).replace(".", ",");
  const rows: [number, string, string, boolean?][] = [
    [0, "▾ Correction de base", ""],
    [1, "Entrée LUT", "Aucun"],
    [1, "▾ Balance des blancs", ""],
    [2, "Température", "0,0"],
    [2, "Teinte", "0,0"],
    [1, "▾ Ton", ""],
    [2, "Exposition", "0,0"],
    [2, "Contraste", v(e.contraste), true],
    [2, "Tons clairs", "0,0"],
    [2, "Ombres", "0,0"],
    [2, "Blancs", "0,0"],
    [2, "Noirs", "0,0"],
    [1, "Saturation", v(e.saturation), true],
    [0, "▸ Créatif", ""],
    [0, "▸ Courbes", ""],
    [0, "▸ Roues chromatiques", ""],
    [0, "▸ Vignette", ""],
  ];
  const y0 = 162;
  return (
    <>
      <Tx x={12} y={104} c={DIM} s={12}>CITRON_FR_8s • Calque d'effets 1</Tx>
      <Box x={4} y={124} w={330} h={22} bg="#2a2a2a" line="#2a2a2a" />
      <Tx x={12} y={129} c="#e0e0e0" w={600}>fx  Lumetri Color</Tx>
      <Tx x={226} y={129} c={BLUE}>Réinitialiser</Tx>
      {rows.map(([ind, lab, val, hot], i) => {
        const y = y0 + i * 19.5;
        const active = (lab === "Contraste" && e.f >= 164 && e.f < 174) || (lab === "Saturation" && e.f >= 174 && e.f < 180);
        return (
          <React.Fragment key={i}>
            {active && <div style={{ position: "absolute", left: 4, top: y - 3, width: 330, height: 19, background: "#33363c" }} />}
            {ind === 2 && <Pop x={22} y={y}><I.Stopwatch x={24} y={y - 1} s={0.85} /></Pop>}
            <Tx x={14 + ind * 18 + (ind === 2 ? 22 : 0)} y={y} c={lab.startsWith("▾") || lab.startsWith("▸") ? "#d6d6d6" : TXT}>{lab}</Tx>
            {val && <Tx x={226} y={y} c={hot || val !== "Aucun" ? BLUE : TXT} w={hot && active ? 700 : 400}>{val}</Tx>}
          </React.Fragment>
        );
      })}
    </>
  );
};

// ---------- panneaux de droite ----------
const Droite: React.FC = () => {
  const X = 1582, Wd = 334;
  const blocs: [string, number, boolean][] = [
    ["Infos", 96, true],
    ["Audio", 22, false],
    ["Aperçu", 70, true],
    ["Effets et paramètres prédéfinis", 196, true],
    ["Aligner", 22, false],
    ["Bibliothèques", 22, false],
    ["Caractère", 22, false],
    ["Paragraphe", 22, false],
    ["Suivi", 22, false],
  ];
  let y = 66;
  const out: React.ReactNode[] = [];
  blocs.forEach(([nom, h, open], i) => {
    const top = y;
    out.push(<Box key={"b" + i} x={X} y={top} w={Wd} h={h + 24} bg={PANEL} line="#353535" />);
    out.push(<Box key={"s" + i} x={X} y={top} w={Wd} h={24} bg={STRIP} line="#2a2a2a" />);
    out.push(<Tx key={"t" + i} x={X + 22} y={top + 6} c={open ? "#e2e2e2" : "#a2a2a2"} w={open ? 600 : 400}>{nom}</Tx>);
    out.push(<Pop key={"w" + i} x={X + 4} y={top + 4}><I.Twirl x={X + 4} y={top + 4} s={0.8} c="#9a9a9a" open={open} /></Pop>);
    if (nom === "Infos") {
      ["R :", "V :", "B :", "A : 0"].forEach((l, j) => out.push(<Tx key={"i" + j} x={X + 14} y={top + 34 + j * 17} c={DIM}>{l}</Tx>));
      out.push(<Tx key="ix" x={X + 150} y={top + 34} c={DIM}>X : 1074</Tx>);
      out.push(<Tx key="iy" x={X + 150} y={top + 51} c={DIM}>Y : 412</Tx>);
    }
    if (nom === "Aperçu") {
      ["⏮", "◀▮", "▶", "▮▶", "⏭"].forEach((l, j) => out.push(<Tx key={"p" + j} x={X + 40 + j * 42} y={top + 38} s={15} c="#bdbdbd">{l}</Tx>));
      out.push(<Tx key="raccourci" x={X + 14} y={top + 72} c={DIM}>Raccourci  Barre d'espace</Tx>);
    }
    if (nom.startsWith("Effets")) {
      out.push(<Box key="es" x={X + 10} y={top + 32} w={Wd - 20} h={20} bg="#1a1a1a" line="#3c3c3c" />);
      out.push(<Pop key="esi" x={X + 16} y={top + 34}><I.Search x={X + 16} y={top + 34} /></Pop>);
      ["* Paramètres prédéfinis d'animation", "Audio", "Canal", "Correction des couleurs", "Couche 3D", "Déformation", "Effets de transition", "Esthétiques", "Flou et netteté", "Générer"].forEach((l, j) =>
        out.push(<Tx key={"e" + j} x={X + 30} y={top + 60 + j * 16} c={TXT} s={12}>{"▸  " + l}</Tx>),
      );
    }
    y += h + 26;
  });
  return <>{out}</>;
};

// ---------- timeline ----------
const Timeline: React.FC<{ e: Etat }> = ({ e }) => {
  const Y = 644;
  const z = e.zoomTL;
  const out: React.ReactNode[] = [];
  // en-tête : temps courant
  out.push(<Tx key="tc" x={16} y={Y + 32} s={21} c={BLUE} w={400} font={UI}>{tc(e.cti)}</Tx>);
  out.push(<Tx key="tcf" x={16} y={Y + 57} s={11} c={DIM}>{`${pad(Math.round(e.cti), 5)} (24,00 i/s)`}</Tx>);
  out.push(<Box key="srch" x={160} y={Y + 36} w={150} h={20} bg="#1a1a1a" line="#3c3c3c"><I.Search x={4} y={2} /></Box>);
  // boutons de commande de la timeline
  const btn = ["⇄", "◫", "≋", "◔", "⌁"];
  btn.forEach((b, i) =>
    out.push(<Tx key={"bt" + i} x={480 + i * 32} y={Y + 38} s={15} c={i === 4 && e.graph ? BLUE : "#b0b0b0"}>{b}</Tx>),
  );
  // règle temporelle
  const T = e.total;
  const RX = (n: number) => rx(n, z, T);
  const a = z * 0.52;
  out.push(<Box key="nav" x={G.rx0} y={Y + 30} w={G.rx1 - G.rx0} h={8} bg="#3a3a3a" line="#3a3a3a" />);
  out.push(<div key="navsel" style={{ position: "absolute", left: G.rx0 + a * (G.rx1 - G.rx0), top: Y + 30, width: (1 - a) * (G.rx1 - G.rx0), height: 8, background: "#6a6a6a", borderRadius: 4 }} />);
  out.push(<Box key="wa" x={G.rx0} y={Y + 42} w={G.rx1 - G.rx0} h={7} bg="#555" line="#555" />);
  if (e.cacheMax > 0)
    out.push(<div key="cache" style={{ position: "absolute", left: G.rx0, top: Y + 50, width: Math.max(0, Math.min(G.rx1, RX(e.cacheMax)) - G.rx0), height: 3, background: "#39b54a" }} />);
  if (e.rendering) out.push(<div key="cache2" style={{ position: "absolute", left: G.rx0, top: Y + 50, width: G.rx1 - G.rx0, height: 3, background: "#39b54a" }} />);
  for (let s = 0; s <= T / 24; s += T > 300 ? 2 : 1) {
    const n = s * 24;
    const x = RX(n);
    if (x < G.rx0 - 1 || x > G.rx1 + 1) continue;
    out.push(<Tx key={"r" + s} x={x + 3} y={Y + 55} s={11} c="#a8a8a8">{s === 0 ? "0s" : pad(s) + "s"}</Tx>);
  }
  for (let n = 0; n <= T; n += T > 300 ? 24 : 6) {
    const x = RX(n);
    if (x < G.rx0 || x > G.rx1) continue;
    out.push(<div key={"tk" + n} style={{ position: "absolute", left: x, top: Y + (n % 24 ? 62 : 54), width: 1, height: n % 24 ? 6 : 14, background: "#707070" }} />);
  }
  // en-têtes de colonnes
  out.push(<Box key="ch" x={4} y={G.rowY - 20} w={1912} h={20} bg="#272727" line="#2e2e2e" />);
  const heads: [number, string][] = [[146, "Nom des sources"], [452, "Mode"], [510, "T"], [528, "Cache"], [600, "Parent et lien"]];
  heads.forEach(([x, l]) => out.push(<Tx key={"h" + l} x={x} y={G.rowY - 16} s={11.5} c={DIM}>{l}</Tx>));
  out.push(<Tx key="hsw" x={330} y={G.rowY - 16} s={10} c={DIM} font={MONO}>⊕✱╲fx▣◐◎⬡</Tx>);
  out.push(<Pop key="hav" x={10} y={G.rowY - 18}><I.Eye x={10} y={G.rowY - 18} s={0.9} /><I.Speaker x={28} y={G.rowY - 18} s={0.9} /><I.Dot x={46} y={G.rowY - 18} s={0.9} /><I.Lock x={64} y={G.rowY - 18} s={0.9} /></Pop>);
  out.push(<Tx key="hn" x={104} y={G.rowY - 16} s={11.5} c={DIM}>#</Tx>);

  // calques présents (le plus récent en haut)
  const present = e.layers.filter((l) => e.meta || e.f >= l.born);
  let y = G.rowY;
  let idx = 1;
  // zone graphique (éditeur de graphiques) à la place des barres
  const graphRows = e.graph;
  present.forEach((l) => {
    const sel = e.selLayer === l.id || (e.meta && l.kind !== "audio" && e.cti >= l.in && e.cti < l.out && l.id !== "m9" && (l.id === "m3" || l.id === "m6" || l.id === "m8" || l.id === "m7" || l.id === "m2"));
    const pop = Math.min(1, (e.f - l.born + 1) / 2);
    out.push(
      <div key={"row" + l.id} style={{ position: "absolute", left: 4, top: y, width: 1912, height: G.rowH, background: sel ? "#353a42" : idx % 2 ? "#262626" : "#242424", borderBottom: "1px solid #1d1d1d", opacity: pop }} />,
    );
    out.push(<Pop key={"ic" + l.id} x={10} y={y + 3}><I.Eye x={10} y={y + 3} s={0.9} />{l.kind === "video" && <I.Speaker x={28} y={y + 3} s={0.9} />}</Pop>);
    out.push(<div key={"lab" + l.id} style={{ position: "absolute", left: 86, top: y + 6, width: 10, height: 10, background: l.label }} />);
    out.push(<Tx key={"n" + l.id} x={104} y={y + 5} c={TXT} noDraw>{String(idx)}</Tx>);
    const Ic = l.kind === "video" ? I.Film : l.kind === "adj" ? I.Adj : l.kind === "img" ? I.Img : l.kind === "comp" ? I.Comp : l.kind === "audio" ? I.Speaker : I.TIcon;
    out.push(<div key={"ty" + l.id}><Ic x={124} y={y + 3} s={0.9} /></div>);
    out.push(<Tx key={"nm" + l.id} x={146} y={y + 5} c={sel ? "#ffffff" : TXT} w={sel ? 600 : 400} noDraw>{l.name}</Tx>);
    out.push(<Tx key={"sw" + l.id} x={330} y={y + 5} s={10.5} c="#9a9a9a" font={MONO} noDraw>{l.kind === "adj" ? "⊕ · ╲ fx · · ⬡" : l.kind === "text" ? "⊕ ✱ ╲ · · · ·" : "⊕ · ╲ · · · ·"}</Tx>);
    out.push(<Tx key={"md" + l.id} x={452} y={y + 5} c={TXT} noDraw>Normal ▾</Tx>);
    out.push(<Tx key={"tm" + l.id} x={528} y={y + 5} c={DIM} noDraw>Aucun ▾</Tx>);
    out.push(<Tx key={"pr" + l.id} x={600} y={y + 5} c={DIM} noDraw>◎  Aucun ▾</Tx>);
    // barre de durée du calque
    if (!graphRows) {
      const x0 = Math.max(G.rx0, RX(l.in)), x1 = Math.min(G.rx1, RX(l.out));
      if (x1 > x0)
        out.push(<div key={"bar" + l.id} style={{ position: "absolute", left: x0, top: y + 3, width: (x1 - x0) * pop, height: G.rowH - 6, background: l.label, opacity: sel ? 0.95 : 0.72, borderRadius: 1 }} />);
    }
    y += G.rowH;
    idx++;
    // propriétés dépliées
    if (e.twirl === l.id) {
      const cp = citronAt(e.cti);
      const props = l.id === "v2" ? [["Remappage temporel", "0:00:02:03"]] : l.id === "cit" ? [["Position", `${cp.x.toFixed(1).replace(".", ",")} , ${cp.y.toFixed(1).replace(".", ",")}`]] : [["Position", "540,0 , 236,0"]];
      props.forEach(([p, val]) => {
        out.push(<div key={"pr" + p} style={{ position: "absolute", left: 4, top: y, width: 1912, height: G.rowH, background: "#232323", borderBottom: "1px solid #1d1d1d" }} />);
        out.push(<I.Stopwatch key={"sw" + p} x={150} y={y + 3} s={0.9} on />);
        out.push(<Tx key={"pp" + p} x={172} y={y + 5} c={TXT} noDraw>{p}</Tx>);
        out.push(<Tx key={"pv" + p} x={330} y={y + 5} c={BLUE} noDraw>{val}</Tx>);
        out.push(<Tx key={"kn" + p} x={100} y={y + 4} c="#b0b0b0" s={12} noDraw>◀ ◆ ▶</Tx>);
        if (!graphRows && l.kf) {
          l.kf.forEach((k, j) => {
            const x = RX(k);
            if (x < G.rx0 || x > G.rx1) return;
            const sel2 = (e.kfSel && l.id === "l1") || (e.kfCitSel && l.id === "cit" && k === 64);
            out.push(<Kf key={"kf" + j} x={x} y={y + 11} sel={sel2} ease={e.kfEase && l.id === "l1"} />);
          });
        }
        y += G.rowH;
      });
    }
  });
  if (graphRows) out.push(<Graphe key="graph" e={e} />);
  // tête de lecture (CTI)
  const xc = RX(e.cti);
  out.push(<div key="cti" style={{ position: "absolute", left: xc, top: Y + 30, width: 1, height: 1052 - (Y + 30), background: BLUE }} />);
  out.push(
    <svg key="ctih" style={{ position: "absolute", left: xc - 7, top: Y + 30 }} width={15} height={26} viewBox="0 0 15 26">
      <path d="M1 0h13v15l-6.5 9L1 15z" fill={BLUE} />
    </svg>,
  );
  // rectangle de sélection
  if (e.marquee) {
    const m = e.marquee;
    out.push(<div key="mq" style={{ position: "absolute", left: Math.min(m.x0, m.x1), top: Math.min(m.y0, m.y1), width: Math.abs(m.x1 - m.x0), height: Math.abs(m.y1 - m.y0), border: "1px dashed #d8d8d8", background: "rgba(255,255,255,.04)" }} />);
  }
  // barre du bas
  out.push(<Box key="bb" x={4} y={1052} w={1912} h={24} bg="#202020" line="#2a2a2a" />);
  out.push(<Tx key="bbt" x={14} y={1058} s={11.5} c={DIM}>Durée de rendu des images  14 ms</Tx>);
  out.push(<Tx key="bbm" x={560} y={1058} s={11.5} c={DIM}>Activer/désactiver les options/modes</Tx>);
  out.push(<Tx key="bbz" x={1700} y={1056} s={12} c="#9a9a9a">▲ ━━━━━━●━━ ▲</Tx>);
  return <>{out}</>;
};

// image clé : losange (linéaire) ou sablier (lissage de vitesse)
const Kf: React.FC<{ x: number; y: number; sel: boolean; ease: boolean }> = ({ x, y, sel, ease }) => {
  const fill = sel ? "#5aa4f0" : "#a9a9a9";
  const stroke = sel ? "#bfe0ff" : "#1a1a1a";
  return (
    <svg style={{ position: "absolute", left: x - 7, top: y - 7 }} width={14} height={14} viewBox="0 0 14 14">
      {ease ? <path d="M2 1.5h10L7 7l5 5.5H2L7 7z" fill={fill} stroke={stroke} strokeWidth={1.2} /> : <path d="M7 1l6 6-6 6-6-6z" fill={fill} stroke={stroke} strokeWidth={1.2} />}
    </svg>
  );
};

// éditeur de graphiques : graphique de vitesse du remappage temporel
const Graphe: React.FC<{ e: Etat }> = ({ e }) => {
  const x0 = G.rx0, x1 = G.rx1, y0 = GR.y0, y1 = GR.y1;
  const X = gX, Y = gY;
  // vitesse (%) par zone, comme le retiming réel de la scène
  const u = e.curve;
  const pts = vit(u);
  let d = `M${X(pts[0][0])} ${Y(pts[0][1])}`;
  for (let i = 1; i < pts.length; i++) {
    const [a, va] = pts[i - 1], [b, vb] = pts[i];
    const k = (X(b) - X(a)) * (0.33 + 0.25 * u);
    d += ` C${X(a) + k} ${Y(va)} ${X(b) - k} ${Y(vb)} ${X(b)} ${Y(vb)}`;
  }
  const hx = X(92), hy = Y(pts[2][1]);
  const hk = (X(116) - X(92)) * (0.33 + 0.25 * u);
  return (
    <>
      <div style={{ position: "absolute", left: x0, top: y0, width: x1 - x0, height: y1 - y0, background: "#1f1f1f" }} />
      {[0, 100, 200, 300, 400].map((v) => (
        <React.Fragment key={v}>
          <div style={{ position: "absolute", left: x0, top: Y(v), width: x1 - x0, height: 1, background: "#2f2f2f" }} />
          <div style={{ position: "absolute", left: x0 + 4, top: Y(v) - 13, fontFamily: UI, fontSize: 11, color: "#7a7a7a" }}>{v} %/s</div>
        </React.Fragment>
      ))}
      <svg style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }} width={1920} height={1080}>
        <path d={d} fill="none" stroke="#e3cf47" strokeWidth={1.8} />
        <line x1={hx} y1={hy} x2={hx + hk} y2={hy} stroke="#e3cf47" strokeWidth={1} />
        <line x1={hx} y1={hy} x2={hx - hk} y2={hy} stroke="#e3cf47" strokeWidth={1} />
        <circle cx={hx + hk} cy={hy} r={4} fill="#e3cf47" />
        <circle cx={hx - hk} cy={hy} r={4} fill="#e3cf47" />
        {pts.map(([n, v], i) => (
          <rect key={i} x={X(n) - 4} y={Y(v) - 4} width={8} height={8} fill={i === 2 ? "#fff3a0" : "#e3cf47"} />
        ))}
      </svg>
    </>
  );
};

// ---------- file d'attente de rendu ----------
const FileRendu: React.FC<{ e: Etat }> = ({ e }) => {
  const Y = 644;
  const p = e.renderProg;
  const el = Math.round(p * 11);
  return (
    <>
      <Tx x={16} y={Y + 36} c="#d8d8d8" w={600} noDraw>▸ Rendu actuel</Tx>
      <Tx x={420} y={Y + 36} c={DIM} noDraw>{`Écoulé : ${el} s`}</Tx>
      <Tx x={600} y={Y + 36} c={DIM} noDraw>{e.rendering ? `Durée restante estimée : ${Math.max(1, 11 - el)} s` : ""}</Tx>
      {["Media Encoder", "Arrêter", "Pause"].map((b, i) => (
        <div key={b} style={{ position: "absolute", left: 1500 + i * 102, top: Y + 30, width: 94, height: 26, border: "1px solid #4a4a4a", borderRadius: 3, fontFamily: UI, fontSize: 12.5, color: "#9a9a9a", textAlign: "center", lineHeight: "26px" }}>{b}</div>
      ))}
      <div style={{ position: "absolute", left: 1806, top: Y + 30, width: 100, height: 26, border: `1px solid ${e.cur.press && e.f > 216 && e.f < 221 ? "#7cc0ff" : "#5b5b5b"}`, borderRadius: 3, background: e.f >= 217 && e.f < 221 ? "#3e6fa8" : "#2f2f2f", fontFamily: UI, fontSize: 12.5, color: "#e8e8e8", textAlign: "center", lineHeight: "26px", fontWeight: 600 }}>Rendu</div>
      {/* barre de progression */}
      <div style={{ position: "absolute", left: 16, top: Y + 68, width: 1888, height: 12, background: "#1a1a1a", border: "1px solid #3a3a3a" }} />
      <div style={{ position: "absolute", left: 17, top: Y + 69, width: 1886 * p, height: 10, background: BLUE }} />
      <Tx x={16} y={Y + 88} c={DIM} noDraw>{e.rendering ? `Rendu de « CITRON_FR_8s »  ·  image ${Math.round(p * 192)} sur 192` : ""}</Tx>
      {/* tableau */}
      <div style={{ position: "absolute", left: 4, top: Y + 108, width: 1912, height: 20, background: "#272727" }} />
      {([[16, "Rendu"], [70, "⬤"], [96, "#"], [124, "Nom de la composition"], [520, "État"], [760, "Démarré"], [960, "Durée du rendu"], [1160, "Commentaire"]] as [number, string][]).map(([x, l]) => (
        <Tx key={l} x={x} y={Y + 112} s={11.5} c={DIM} noDraw>{l}</Tx>
      ))}
      <div style={{ position: "absolute", left: 4, top: Y + 130, width: 1912, height: 24, background: "#353a42" }} />
      <div style={{ position: "absolute", left: 22, top: Y + 135, width: 12, height: 12, border: "1px solid #bbb", background: BLUE }} />
      <div style={{ position: "absolute", left: 72, top: Y + 137, width: 10, height: 10, background: "#a89677" }} />
      <Tx x={98} y={Y + 136} c={TXT} noDraw>1</Tx>
      <Tx x={124} y={Y + 136} c="#fff" w={600} noDraw>CITRON_FR_8s</Tx>
      <Tx x={520} y={Y + 136} c={e.rendering ? "#f0c24a" : TXT} noDraw>{e.rendering ? "Rendu en cours" : "En file d'attente"}</Tx>
      <Tx x={760} y={Y + 136} c={TXT} noDraw>{e.rendering ? "11/12/2026 14:32:07" : "-"}</Tx>
      <Tx x={960} y={Y + 136} c={TXT} noDraw>-</Tx>
      <Tx x={40} y={Y + 164} c={TXT} noDraw>▸ Paramètres de rendu :</Tx>
      <Tx x={210} y={Y + 164} c={BLUE} noDraw>▾ Paramètres optimaux</Tx>
      <Tx x={760} y={Y + 164} c={TXT} noDraw>Journal :</Tx>
      <Tx x={830} y={Y + 164} c={BLUE} noDraw>▾ Erreurs uniquement</Tx>
      <Tx x={40} y={Y + 188} c={TXT} noDraw>▸ Module de sortie :</Tx>
      <Tx x={210} y={Y + 188} c={BLUE} noDraw>▾ H.264 - Débit correspondant à la source</Tx>
      <Tx x={760} y={Y + 188} c={TXT} noDraw>Sortie vers :</Tx>
      <Tx x={850} y={Y + 188} c={BLUE} noDraw>▾ NEUF_coca_citron_FR_8s.mp4</Tx>
    </>
  );
};

// ---------- écran complet ----------
export const AEScreen: React.FC<{ e: Etat; f: number; draw: number; viewerNode?: React.ReactNode }> = ({ e, f, draw, viewerNode }) => {
  const menus = ["Fichier", "Édition", "Composition", "Calque", "Effet", "Animation", "Affichage", "Fenêtre", "Aide"];
  const tools = ["home", "sel", "hand", "zoom", "rot", "cam", "anchor", "rect", "pen", "text", "brush", "stamp", "eraser", "roto", "puppet"];
  return (
    <DrawCtx.Provider value={{ t: draw, ox: compCX, oy: compCY }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, fontFamily: UI }}>
        <Box x={0} y={0} w={1920} h={1080} bg="#0e0e0e" line="#0e0e0e" />
        {/* barre de menus */}
        <Box x={0} y={0} w={1920} h={28} bg="#1b1b1b" line="#262626" />
        <Pop x={8} y={5}>
          <div style={{ position: "absolute", left: 8, top: 5, width: 18, height: 18, borderRadius: 3, background: "#00005b", border: "1px solid #9999ff", color: "#9999ff", fontFamily: UI, fontWeight: 700, fontSize: 10, textAlign: "center", lineHeight: "17px" }}>Ae</div>
        </Pop>
        {menus.map((m, i) => (
          <Tx key={m} x={38 + menus.slice(0, i).reduce((s, w) => s + w.length * 7.2 + 18, 0)} y={8} s={13} c="#cdcdcd">{m}</Tx>
        ))}
        <Tx x={960} y={8} s={12.5} c="#8f8f8f" style={{ transform: "translateX(-50%)" }}>{e.meta ? "Adobe After Effects 2026 - /Projets/NEUF/NEUF_video_24s.aep" : "Adobe After Effects 2026 - /Projets/NEUF/NEUF_citron_FR.aep *"}</Tx>
        {/* barre d'outils */}
        <Box x={0} y={28} w={1920} h={34} bg="#212121" line="#2a2a2a" />
        {tools.map((k, i) => {
          const x = 14 + i * 30 + (i > 0 ? 10 : 0);
          const on = (k === "sel" && e.tool === "sel") || (k === "text" && e.tool === "text");
          return (
            <Pop key={k} x={x} y={36}>
              {on && <div style={{ position: "absolute", left: x - 5, top: 32, width: 28, height: 26, background: "#3d3d3d", borderRadius: 3 }} />}
              <I.ToolGlyph k={k} x={x} y={36} c={on ? "#ffffff" : "#bdbdbd"} />
            </Pop>
          );
        })}
        <Tx x={520} y={40} s={12.5} c={TXT}>☐ Accrocher</Tx>
        {["Par défaut", "Apprentissage", "Normes", "Petit écran", "Bibliothèques"].map((w, i) => (
          <Tx key={w} x={1210 + i * 112} y={40} s={12.5} c={i === 0 ? "#5aa4f0" : "#a5a5a5"} w={i === 0 ? 600 : 400}>{w}</Tx>
        ))}
        <Tx x={1780} y={40} s={12.5} c="#a5a5a5">»</Tx>
        <Pop x={1880} y={38}><I.Search x={1880} y={38} /></Pop>

        {/* panneau gauche : Projet / Options d'effet */}
        <Box x={4} y={66} w={330} h={574} bg={PANEL} line="#363636" />
        <Box x={4} y={66} w={330} h={28} bg={STRIP} line="#2a2a2a" />
        <Tab x={14} y={68} label="Projet" active={e.leftTab === "projet"} menu={e.leftTab === "projet"} focus />
        <Tab x={84} y={68} label={e.leftTab === "effet" ? "Options d'effet : Calque d'effets 1" : "Options d'effet (sans)"} active={e.leftTab === "effet"} menu={e.leftTab === "effet"} focus />
        {e.leftTab === "projet" ? <Projet e={e} /> : <Lumetri e={e} />}

        {/* panneau central : Composition */}
        <Box x={338} y={66} w={1240} h={574} bg={PANEL} line="#363636" />
        <Box x={338} y={66} w={1240} h={28} bg={STRIP} line="#2a2a2a" />
        <Tab x={352} y={68} label={"Composition " + e.comp} active menu focus />
        <Tab x={582} y={68} label="Calque (sans)" />
        <Tab x={686} y={68} label="Métrage (sans)" />
        <Box x={346} y={98} w={110} h={18} bg="#2d2d2d" line="#3a3a3a" r={9} />
        <Tx x={358} y={101} s={11.5} c="#d0d0d0">{e.comp}</Tx>
        <Box x={340} y={118} w={1236} h={494} bg="#1a1a1a" line="#1a1a1a" />
        <Viewer e={e} f={f} node={viewerNode} />
        {/* barre du viewer */}
        <Box x={338} y={614} w={1240} h={26} bg="#202020" line="#2a2a2a" />
        {([[350, "25 % ▾"], [420, "⊞"], [452, tc(e.cti)], [560, "📷"], [592, "Complète ▾"], [690, "▦"], [720, "▩"], [756, "Caméra active ▾"], [880, "1 vue ▾"], [960, "⊙"], [990, "+0,0"]] as [number, string][]).map(([x, l]) => (
          <Tx key={x} x={x} y={620} s={12} c={l.startsWith("0:") ? BLUE : "#b3b3b3"}>{l}</Tx>
        ))}

        <Droite />

        {/* timeline / file d'attente de rendu */}
        <Box x={4} y={644} w={1912} h={432} bg={PANEL} line="#363636" />
        <Box x={4} y={644} w={1912} h={28} bg={STRIP} line="#2a2a2a" />
        <Tab x={18} y={646} label={"× " + e.comp} active={e.bottomTab === "tl"} menu={e.bottomTab === "tl"} focus />
        <Tab x={170} y={646} label="File d'attente de rendu" active={e.bottomTab === "rq"} menu={e.bottomTab === "rq"} focus />
        <Wipe x={4} y={672} w={1912} h={404}>{e.bottomTab === "tl" ? <Timeline e={e} /> : <FileRendu e={e} />}</Wipe>

        {/* fantôme de glisser-déposer */}
        {e.cur.dragging && (
          <div style={{ position: "absolute", left: e.cur.x + 14, top: e.cur.y + 18, padding: "3px 8px", background: "rgba(60,74,94,.85)", border: "1px solid #6c8bb3", fontFamily: UI, fontSize: 12, color: "#fff", whiteSpace: "nowrap" }}>
            citron_v2.mp4, citron_B.mp4
          </div>
        )}
      </div>
    </DrawCtx.Provider>
  );
};

// curseur (dessiné au-dessus, dans les coordonnées de l'écran AE)
export const Cursor: React.FC<{ e: Etat; o?: number }> = ({ e, o = 1 }) => (
  <div style={{ position: "absolute", left: e.cur.x, top: e.cur.y, opacity: o, filter: "drop-shadow(0 2px 3px rgba(0,0,0,.45))" }}>
    <div style={{ transform: "scale(1.45)", transformOrigin: "0 0" }}>{e.cur.ibeam ? <I.IBeam /> : <I.Arrow press={e.cur.press} />}</div>
  </div>
);

export { clamp };
