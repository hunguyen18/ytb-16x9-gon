import React from "react";
import { Composition } from "remotion";
import { TheDan, TheProps } from "./TheDan";

const MAC_DINH: TheProps = {
  dur: 300, x: 1400, y: 120, s: 1, title: "Ủng hộ mình nhé",
  tiles: [{ k: "like", label: "Like", f: 30 }, { k: "sub", label: "Đăng ký", f: 90 }, { k: "share", label: "Chia sẻ", f: 160 }],
};

export const TheRoot: React.FC = () => (
  <Composition id="TheDan" component={TheDan} fps={30} width={1920} height={1080} durationInFrames={300}
    defaultProps={MAC_DINH}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.max(1, Math.round(props.dur)) })} />
);
