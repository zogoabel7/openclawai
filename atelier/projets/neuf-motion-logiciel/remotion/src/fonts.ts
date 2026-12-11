import "@fontsource/unbounded/800.css";
import "@fontsource/unbounded/600.css";
import "@fontsource/source-sans-3/400.css";
import "@fontsource/source-sans-3/600.css";
import "@fontsource/source-sans-3/700.css";
import "@fontsource/jetbrains-mono/500.css";
import { continueRender, delayRender, staticFile } from "remotion";

const faces: [string, string, string][] = [
  ["Montserrat", "800", "polices/montserrat-800.ttf"],
  ["Montserrat", "600", "polices/montserrat-600.ttf"],
];

const h = delayRender("polices");
Promise.all(
  faces.map(([fam, w, f]) => {
    const ff = new FontFace(fam, `url(${staticFile(f)})`, { weight: w });
    document.fonts.add(ff);
    return ff.load();
  }),
)
  .then(() =>
    Promise.all(
      [
        "800 40px Unbounded",
        "600 40px Unbounded",
        "400 13px 'Source Sans 3'",
        "600 13px 'Source Sans 3'",
        "700 13px 'Source Sans 3'",
        "500 13px 'JetBrains Mono'",
      ].map((s) => document.fonts.load(s, "AÉÇé0123")),
    ),
  )
  .then(() => continueRender(h));

export const UI = "'Source Sans 3', sans-serif";
export const DISPLAY = "Unbounded, sans-serif";
export const MONO = "'JetBrains Mono', monospace";
