import React from "react";
import { Composition } from "remotion";
import "../lib/tokens";            // nạp font cục bộ (delayRender trong tokens.ts)
import { MAU } from "./mau";
import { PcMau } from "./xem_pc";
import { PcReel } from "./xem_reel";

const KhoMau: React.FC<{ i: number }> = ({ i }) => {
  const M = MAU[i]?.el;
  return M ? <M /> : null;
};

export const KhoMauRoot: React.FC = () => (
  <>
    <Composition id="KhoMau" component={KhoMau} width={1920} height={1080} fps={30} durationInFrames={30} defaultProps={{ i: 0 }} />
    <Composition id="PcMau" component={PcMau} width={1920} height={1080} fps={30} durationInFrames={30} defaultProps={{ id: "", ten: "" }} />
    <Composition id="PcReel" component={PcReel} width={1920} height={1080} fps={30} durationInFrames={460} defaultProps={{ ten: "dem-cam" }} />
  </>
);
