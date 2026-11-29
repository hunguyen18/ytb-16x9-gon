// 26/11 — Entry RIÊNG cho THẺ PHỦ (ký hiệu <( … )> của kịch bản): không đọc data/ của project (beats, slot…) → render
// thẳng từ khuôn trong skill: `the_phu.py render` truyền --props + --public-dir=assets (font cục bộ).
import { registerRoot } from "remotion";
import { TheRoot } from "./TheRoot";

registerRoot(TheRoot);
