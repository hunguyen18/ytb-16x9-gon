import React from "react";
import { Composition } from "remotion";
import { BEATS, durationFrames, FPS } from "./lib/timing";
import { B02Rain, B02Rain3D } from "./scenes/B02Rain";
import { B03Predict, B03Predict3D } from "./scenes/B03Predict";
import { B05Sources, B05Sources3D } from "./scenes/B05Sources";
import { B06Role, B06Role3D } from "./scenes/B06Role";
import { B07Marketing, B07Marketing3D } from "./scenes/B07Marketing";
import { B01IntroV2 } from "./scenes/v2/B01IntroV2";
import { B02RainV2 } from "./scenes/v2/B02RainV2";
import { B03PredictV2 } from "./scenes/v2/B03PredictV2";
import { B04Limit } from "./scenes/v2/B04Limit";
import { B04LimitV2 } from "./scenes/v2/B04LimitV2";
import { B04bQuestion } from "./scenes/v2/B04bQuestion";
import { B06RoleV2 } from "./scenes/v2/B06RoleV2";

// Mỗi đoạn ANIM = một Composition, độ dài = f1 − f0. 2 option cho user chọn: 2D (giao diện phẳng) và 3D (CSS 3D, cùng nội dung/nhịp).
// render.py lấy bản khai báo SAU CÙNG của mỗi beat → scripts/variant.py đảo thứ tự 2 khối dưới để render từng option.
// @@BEGIN
const SCENES_3D = [
  { id: "B02Rain3D", beat: "b02", component: B02Rain3D },
  { id: "B03Predict3D", beat: "b03", component: B03Predict3D },
  { id: "B05Sources3D", beat: "b05", component: B05Sources3D },
  { id: "B06Role3D", beat: "b06", component: B06Role3D },
  { id: "B07Marketing3D", beat: "b07", component: B07Marketing3D },
];
// V2 bản 3D (góp ý user 11/11): bỏ hết đoạn mặt full (b01, b04 thành ANIM; b04 chia b04 + b04b); khung chat 2D đứng yên + khối 3D
// bên trong; cảnh Vai trò minh hoạ 2D. Cảnh không bị góp ý giữ bản 3D (b05, b07).
const SCENES_3D_V2 = [
  { id: "B01IntroV2", beat: "b01", component: B01IntroV2 },
  { id: "B02RainV2", beat: "b02", component: B02RainV2 },
  { id: "B03PredictV2", beat: "b03", component: B03PredictV2 },
  { id: "B04Limit", beat: "b04", component: B04Limit },
  { id: "B04LimitV2", beat: "b04", component: B04LimitV2 }, // bản 2 (user 11/11: thêm "trời mưa") — render.py lấy bản sau cùng
  { id: "B04bQuestion", beat: "b04b", component: B04bQuestion },
  { id: "B05Sources3Dv2", beat: "b05", component: B05Sources3D },
  { id: "B06RoleV2", beat: "b06", component: B06RoleV2 },
  { id: "B07Marketing3Dv2", beat: "b07", component: B07Marketing3D },
];
const SCENES_2D = [
  { id: "B02Rain", beat: "b02", component: B02Rain },
  { id: "B03Predict", beat: "b03", component: B03Predict },
  { id: "B05Sources", beat: "b05", component: B05Sources },
  { id: "B06Role", beat: "b06", component: B06Role },
  { id: "B07Marketing", beat: "b07", component: B07Marketing },
];
// @@END

export const RemotionRoot: React.FC = () => (
  <>
    {[...SCENES_2D, ...SCENES_3D, ...SCENES_3D_V2].filter((s) => BEATS.some((b) => b.id === s.beat)).map((s) => ( // beats_2d không có b04b → bỏ qua cảnh của beat không tồn tại
      <Composition key={s.id} id={s.id} component={s.component as React.FC} width={1920} height={1080} fps={FPS} durationInFrames={durationFrames(s.beat)} />
    ))}
  </>
);
