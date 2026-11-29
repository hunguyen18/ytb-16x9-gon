# YouTube conventions — code và xuất file

## Composition

```tsx
<Composition
  id="B02Flow"                  // PascalCase, ghi kèm beat id trong Root.tsx (SCENES: { id, beat, component })
  component={B02Flow}
  width={1920} height={1080}    // 16:9
  fps={30}
  durationInFrames={…}          // = f1 − f0 trong beats.json (frame nguyên), không gõ tay, không tính từ giây
/>
```

- **Mỗi đoạn ANIM = một Composition**, đăng ký trong `Root.tsx`. Không gộp cả video vào một Composition.
- Mốc hiện hình lấy từ cụm từ trong lời: `at(id, "cụm từ")` (đọc `words_face.json`, đã trừ `LEAD` = 4 frame), không phải số frame gõ tay.
- Mọi scene bọc trong `<Stage id={ID}>`: nền tối + hạt + lớp mặt (`face.mp4` + `face_crop.json` + `slot.json`) + chuyển cảnh FACE ↔ ANIM `TRANS` = 15 frame (5 kiểu, `Transition.tsx`). Scene không tự vẽ mặt hay ô mặt.
- Nội dung không chạm vùng ô mặt (17/11: góc dưới trái, `FACE_ZONE` x < 380, y ≥ 700 — trước đó x ≥ 1640). Trong `TRANS` frame cuối đoạn trước FACE, chuyển cảnh ra che dần nội dung.

## Cấu trúc project (mẫu: `021126_video-test/`)

```
src/
  Root.tsx  index.ts  verify.ts
  lib/        tokens.ts (màu, font sans + serif)  timing.ts (beats, at, TRANS, LEAD, transIn/transOut)  motion.ts
  components/ Stage.tsx (nền + mặt + chuyển cảnh)  Transition.tsx (5 kiểu FACE ↔ ANIM)  three.tsx (khối 3D dùng chung)  ui.tsx (khối 2D)
  scenes/     B02Flow.tsx …
  data/       ← scripts/sync-data.mjs chép beats.json, slot.json, face_crop.json, words_face.json
public/face.mp4                    ← sync-data (hardlink)
beats.json  slot.json  face_crop.json  face.mp4  _cut/
out/
```

## Quy tắc code

- Mọi giá trị animate xuất phát từ `useCurrentFrame()`. Không `useState` + timer, không CSS transition/animation, không `requestAnimationFrame`, không `useFrame` của react-three-fiber.
- **Xác định**: cùng frame → cùng hình. Random dùng `random(seed)` của Remotion với seed cố định.
- Layout absolute trong khung 1920×1080; 2D vẽ bằng SVG/div; 3D bằng `@remotion/three` (`style_youtube.md`).
- TypeScript, functional components, props có type đầy đủ.
- Số liệu hiện trên màn hình lấy từ lời user nói (bản phiên âm đã soát), không gõ tay trong JSX.

## Kiểm tra trước khi giao

1. `npm run verify`: mọi cụm neo tìm được trong đoạn; 2 nhịp liền nhau cách ≥ 15 frame; nhịp cuối còn ≥ 24 frame để thấy (`beat_sheet.md`). Chạy trước khi render, mỗi lần đổi neo.
2. Render vài frame `npx remotion still … --scale=0.5 --gl=angle`, xem tận mắt: dấu tiếng Việt, vùng ô mặt, mép 3D, chữ đọc rõ trên nền tối.
3. Render bằng `python tools/assemble/render.py <project>` (không gõ lệnh `npx remotion render` tay):
   - tuần tự (`--jobs 1`), `--concurrency 6`, tự chạy lại tối đa 2 lần, ghi file tạm rồi mới đổi tên; Composition = bản khai báo **sau cùng** của mỗi beat trong `Root.tsx` (`SCENES: { id, beat }`).
   - Chrome dùng chung `tools/chrome/chrome-headless-shell-win64/chrome-headless-shell.exe` (render.py tự truyền `--browser-executable`); user đã gán file này cho **GPU NVIDIA** trong Windows Graphics settings. Đổi/cập nhật file này → nhắc user gán lại.
   - Đo 02/11 (6 cảnh, RTX 4060 laptop, RAM 16 GB): Intel 119s → NVIDIA 94s; concurrency 6 nhanh như 12 mà RAM đỉnh thấp hơn ~1,5 GB; song song 2–3 cảnh làm lỗi đọc `face.mp4` tăng vọt → không dùng.
4. `assemble.py build` soát nháy từng frame — báo lỗi thì không giao.

## Xuất file

- mp4 H.264, 1920×1080, 30fps, `--muted` (tiếng chỉ lấy từ `face.mp4` ở bước ghép).
- Tên: `out/<beat id>_slot.mp4`. Bản sửa scene: Composition mới (`scene_revision.md`), không ghi đè code cũ.
- Không phụ đề (YouTube tự tạo).

## Bẫy đã gặp

- `pathLength` trên `<rect>` không chạy trong Chrome headless → dùng `<path>`.
- SVG `vectorEffect="non-scaling-stroke"` + `pathLength` → nét vẽ dần bị vỡ thành nét đứt; đường gạch thẳng thì dùng `<div>` có chiều rộng animate.
- `transformBox: fill-box` trên `<text>`/`<g>` làm chữ nháy khi xoay → dùng `transform` attribute native.
- Đừng nuốt lỗi bằng `2>/dev/null` hay `| head`; đọc exit code.
- `npx remotion add <pkg>` fail trên Windows → cài bằng `npm i --save-exact <pkg>@<version>`.
- Toán thuần dùng cho `verify.ts` (chạy bằng Node) không được import `remotion`.
- `OffthreadVideo`: dùng `trimBefore` (`startFrom` đã đổi tên ở 4.0.489).
- "No frame found at position … face.mp4" khi render: `face.mp4` có khung khóa thưa (bản cắt NVENC: 8,3s) + B-frame → `frames.py` mã hóa lại khung khóa 1s, không B-frame (SSIM 0,996 so với bản cắt). ERR_NETWORK_CHANGED: mạng đổi giữa chừng, chạy lại là qua.
