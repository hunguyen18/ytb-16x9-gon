#!/usr/bin/env python3
"""assemble — ghép video hoàn chỉnh cho 1 project YouTube (Resource/assemble.md).

  python assemble.py crop  <project>     dò mặt trong face.mp4 → <project>/face_crop.json (khung đầu + vai cho ô mặt)
  python assemble.py build <project> [-o out/final.mp4] [--preview] [--nen <bản cắt.mp4>]
                                         face.mp4 (hoặc --nen) làm nền + phủ clip ANIM theo SỐ FRAME (beats.json f0/f1)
                                         → out/final.mp4, rồi KIỂM NHÁY từng frame (lỗi → mã thoát 1)

Bài học 26/11 (Memory: final bt709 ≠ bản cắt smpte170m): face.mp4 là bản nén lại cho Remotion tua khung, o_mat gắn
bt709 → ffmpeg ĐỔI ĐIỂM ẢNH (ma trận 601→709, Y lệch ~2 mức) chứ không chỉ đổi thẻ; build lại ép thêm thẻ bt709.
Từ đó: ytb-16x9 (chang_c) truyền --nen = cut_16x9_enh.mp4 đã khóa → nền FACE lấy thẳng bản cắt (bớt 1 lần nén) và file
ra mang ĐÚNG thẻ màu + dải của nền (colorkeep), không ép bt709.

Mặt trong ô + chuyển cảnh thu nhỏ/phóng to do Remotion dựng sẵn trong clip ANIM (đọc face_crop.json);
bước build chỉ đặt clip vào đúng frame và copy nguyên tiếng của face.mp4. Không phụ đề.

Bài học 02/11 (lỗi nháy 1 frame mặt toàn khung giữa 2 đoạn ANIM): mép đoạn tính bằng giây làm tròn 4 chữ số
(28.0667) lệch frame thật (28.06666…) → khe hở 1 frame. Từ đó: mép = frame nguyên (f0/f1), đoạn sau bắt đầu đúng
frame đoạn trước kết thúc, overlay bật theo `n` (số frame), clip thiếu frame thì GIỮ frame cuối, và build luôn
kiểm từng frame trong vùng ANIM.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import colorkeep as ck   # ytb-16x9: file ra mang đúng thẻ màu của nguồn

FPS = 30
FACE_STEP = 0.5          # giây giữa 2 lần dò mặt
CROP_SCALE = 2.0         # bề rộng khung cắt = 2 × bề rộng mặt (đầu + vai, giống ô mặt video mẫu)
EYE_Y = 0.42             # tâm mặt nằm ở 42% chiều cao khung cắt (chừa vai bên dưới)
TRANS = 24               # frame chuyển cảnh mặt toàn khung ↔ ô mặt (khớp src/lib/timing.ts TRANS)


def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=width,height,nb_read_packets:format=duration", "-of", "json", str(video)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"]), int(s["nb_read_packets"])


def load(P):
    beats = json.loads((P / "beats.json").read_text(encoding="utf-8"))
    if any("f0" not in b for b in beats):
        sys.exit("beats.json chưa có f0/f1 — chạy tools/cut/frames.py trước")
    for a, b in zip(beats, beats[1:]):
        if a["f1"] != b["f0"]:
            sys.exit(f"!! beats.json: {a['id']} kết thúc frame {a['f1']} ≠ {b['id']} bắt đầu {b['f0']} (khe hở / chồng)")
    return beats


# ───────────── crop ─────────────
def face_box(video, windows):
    """Trung vị (cx, cy, fw) của mặt TO NHẤT dò được trong các đoạn ANIM (pixel nguồn).
    Nhiều bộ dò + mặt nghiêng cả 2 chiều: có kính, micro, quay nghiêng thì 1 bộ dò đơn lẻ hay trượt
    (video test 02/11: frontal_default một mình dò được 1/6 khung, lại bắt nhầm mẩu 144px)."""
    import cv2
    D = cv2.data.haarcascades
    cas = [cv2.CascadeClassifier(D + n) for n in ("haarcascade_frontalface_default.xml",
                                                   "haarcascade_frontalface_alt2.xml", "haarcascade_profileface.xml")]
    cap = cv2.VideoCapture(str(video))
    pts = []
    for s, e in windows:
        t = s + 0.2
        while t < e:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, fr = cap.read()
            t += FACE_STEP
            if not ok:
                continue
            g = cv2.equalizeHist(cv2.cvtColor(cv2.resize(fr, None, fx=0.5, fy=0.5), cv2.COLOR_BGR2GRAY))
            fs = []
            for c in cas:
                fs += [tuple(b) for b in c.detectMultiScale(g, 1.05, 3, minSize=(80, 80))]
                fs += [(g.shape[1] - x - w, y, w, h) for x, y, w, h in c.detectMultiScale(cv2.flip(g, 1), 1.05, 3, minSize=(80, 80))]
            if fs:
                x, y, w, h = (np.array(max(fs, key=lambda b: b[2] * b[3])) * 2).tolist()
                pts.append((x + w / 2, y + h / 2, w))
    cap.release()
    if not pts:
        return None, 0
    return np.median(np.array(pts), axis=0), len(pts)


def cmd_crop(a):
    P = Path(a.project)
    beats = load(P)
    slot = json.loads((P / "slot.json").read_text(encoding="utf-8"))
    sw, sh, _, _ = probe(P / "face.mp4")
    fb, n = face_box(P / "face.mp4", [(b["f0"] / FPS, b["f1"] / FPS) for b in beats if b["label"] == "ANIM"])
    if fb is None:
        sys.exit("!! không dò được mặt trong các đoạn ANIM — ghi tay face_crop.json (x, y, w, h) theo assemble.md")
    cx, cy, fw = fb
    cw = min(sw, CROP_SCALE * fw)
    ch = cw * slot["h"] / slot["w"]
    if ch > sh:
        ch, cw = sh, sh * slot["w"] / slot["h"]
    x = min(max(0, cx - cw / 2), sw - cw)
    y = min(max(0, cy - EYE_Y * ch), sh - ch)
    k = 1920 / sw   # ytb-16x9: face.mp4 có thể là 4K — Stage.tsx tính theo khung 1920×1080 → quy đổi
    crop = {"x": round(x * k), "y": round(y * k), "w": round(cw * k), "h": round(ch * k), "src": [sw, sh],
            "_dò": f"{n} lần, mặt rộng {fw:.0f}px (nguồn), toạ độ quy về 1920×1080"}
    (P / "face_crop.json").write_text(json.dumps(crop, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Mặt: tâm ({cx:.0f}, {cy:.0f}), rộng {fw:.0f}px ({n} lần dò) → khung {crop['w']}×{crop['h']} tại ({crop['x']}, {crop['y']}) → face_crop.json")


# ───────────── build ─────────────
def encoder(preview):
    ok = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1",
                         "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True).returncode == 0
    if ok:
        return ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "24" if preview else "18", "-b:v", "0"]
    return ["-c:v", "libx264", "-preset", "veryfast" if preview else "medium", "-crf", "23" if preview else "18"]


def gray_frames(video, w=96, h=54):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"scale={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def check_flash(final, face, beats):
    """Trong vùng ANIM (trừ đoạn chuyển cảnh với FACE ở 2 đầu), không frame nào được giống face.mp4 → không nháy."""
    A, B = gray_frames(final), gray_frames(face)
    n = min(len(A), len(B))
    diff = np.abs(A[:n] - B[:n]).mean(axis=(1, 2))
    bad = []
    for i, b in enumerate(beats):
        if b["label"] != "ANIM":
            continue
        lo = b["f0"] + (TRANS if i == 0 or beats[i - 1]["label"] != "ANIM" else 0)
        hi = b["f1"] - (TRANS if i == len(beats) - 1 or beats[i + 1]["label"] != "ANIM" else 0)
        bad += [f for f in range(lo, min(hi, n)) if diff[f] < 3.0]
    return bad, len(A), len(B)


def cmd_build(a):
    P = Path(a.project)
    beats = load(P)
    face = P / "face.mp4"
    _, _, dur, nface = probe(face)
    nen = Path(a.nen) if a.nen else face
    if nen != face:
        nw, nh, _, nn = probe(nen)
        fw, fh, _, _ = probe(face)
        if (nn, nw, nh) != (nface, fw, fh):
            sys.exit(f"!! nền {nen.name} {nw}×{nh} {nn} frame ≠ face.mp4 {fw}×{fh} {nface} frame — không ghép được")
    out = Path(a.out) if a.out else P / "out" / "final.mp4"
    anim = []
    for b in beats:
        if b["label"] != "ANIM":
            continue
        clip = P / "out" / f"{b['id']}_{'slot' if b.get('slot', True) else 'full'}.mp4"
        if not clip.exists() and (P / "out" / f"{b['id']}_slot.mp4").exists():   # 02/12: render_all luôn ghi _slot (cả beat slot:false)
            clip = P / "out" / f"{b['id']}_slot.mp4"
        if not clip.exists():
            sys.exit(f"thiếu clip {clip} — render đoạn {b['id']} trước")
        _, _, _, nclip = probe(clip)
        need = b["f1"] - b["f0"]
        # PHẢI khớp đúng: clip dài hơn = render từ bảng chia đoạn cũ (vd render sẵn lúc user còn đang sửa bảng) → sai nội dung
        if nclip != need:
            sys.exit(f"!! clip {clip.name} có {nclip} frame, đoạn cần {need} — clip cũ/lệch bảng chia đoạn → render lại đoạn này")
        anim.append((b, clip))

    inputs = ["-i", str(nen)]
    fc = ["[0:v]format=yuv420p,settb=1/30[base]"]
    cur = "base"
    for k, (b, clip) in enumerate(anim, 1):
        inputs += ["-i", str(clip)]
        fc.append(f"[{k}:v]trim=end_frame={b['f1'] - b['f0']},setpts=PTS-STARTPTS+{b['f0']}/(30*TB),format=yuv420p[a{k}]")
        fc.append(f"[{cur}][a{k}]overlay=enable='between(n,{b['f0']},{b['f1'] - 1})':eof_action=repeat[v{k}]")
        cur = f"v{k}"
    # 17/11: chặn số khung bằng trim TRONG bộ lọc, KHÔNG dùng -frames:v (nó cắt luôn luồng tiếng chép nguyên → mất 4 gói
    #        AAC cuối, IMG_0166) — tiếng -c:a copy phải đủ từng gói như bản cắt đã duyệt
    fc.append(f"[{cur}]trim=end_frame={nface},setpts=PTS-STARTPTS[vout]")
    out.parent.mkdir(parents=True, exist_ok=True)
    fcf = out.parent / "assemble_fc.txt"
    fcf.write_text(";\n".join(fc), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-/filter_complex", str(fcf),
                    "-map", "[vout]", "-map", "0:a", *encoder(a.preview), *ck.tags(ck.info(nen)), "-r", str(FPS),
                    "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)

    _, _, odur, nout = probe(out)
    bad, na, nb = check_flash(out, face, beats)
    qa = out.parent / "qa"
    qa.mkdir(exist_ok=True)
    for b, _ in anim:
        t = (b["f0"] + b["f1"]) / 2 / FPS
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(out), "-frames:v", "1",
                        "-vf", "scale=960:-2", str(qa / f"{b['id']}.png")], check=True)
    print(f"{'OK' if nout == nface else '!!'} số frame final {nout} / face.mp4 {nface} · độ dài {odur:.2f}s / {dur:.2f}s")
    if bad:
        print(f"!! NHÁY: {len(bad)} frame trong vùng ANIM giống hệt mặt toàn khung: {bad[:20]}")
        sys.exit(1)
    print(f"OK không nháy (đã soát từng frame vùng ANIM) → {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(required=True)
    p = sp.add_parser("crop"); p.add_argument("project"); p.set_defaults(f=cmd_crop)
    p = sp.add_parser("build"); p.add_argument("project"); p.add_argument("-o", "--out")
    p.add_argument("--preview", action="store_true")
    p.add_argument("--nen", help="video nền thay face.mp4 (ytb-16x9: cut_16x9_enh.mp4 đã khóa — giữ đúng điểm ảnh + thẻ màu)")
    p.set_defaults(f=cmd_build)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
