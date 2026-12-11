import "./fonts";
import { Composition } from "remotion";
import { AEScreen, Cursor } from "./ae/AEScreen";
import { etat } from "./ae/etat";
import { useCurrentFrame } from "remotion";
import { TL } from "./lib";
import { Film } from "./Film";

const AETest = () => {
  const f = useCurrentFrame();
  const e = etat(f);
  return (
    <div style={{ width: 1920, height: 1080, position: "relative", overflow: "hidden" }}>
      <AEScreen e={e} f={f} draw={f < TL.drawEnd ? f - TL.drawStart : 9999} />
      <Cursor e={e} />
    </div>
  );
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Film" component={Film} durationInFrames={TL.total} fps={24} width={1080} height={1920} />
    <Composition id="AETest" component={AETest} durationInFrames={TL.total} fps={24} width={1920} height={1080} />
  </>
);
