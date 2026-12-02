#!/usr/bin/env python3
"""khoa — KHÓA GÓI BÀN GIAO giữa agent edit và agent minh họa (chủ kênh chốt 15/11).

  python khoa.py tao   <W>                 # sau khi chủ kênh duyệt + chot4k: ghi mã kiểm tra các file chuẩn → <W>/khoa.json
  python khoa.py kiem  <W>                 # gói còn nguyên không (agent minh họa chạy trước khi giao, cổng 2 chạy lại)
  python khoa.py final <W> <final.mp4>     # CỔNG 2: bản final còn giữ đúng CHUẨN đã nhận không

Gói (W = _work): cut_16x9_enh.mp4, words_final.json, segments.json, cut.json, face.mp4, face_crop.json, slot.json,
<tên>_voice.wav (thư mục kết quả). Agent minh họa KHÔNG được đổi file nào trong gói.

`final` kiểm (không chấm lại việc agent edit, chỉ kiểm agent minh họa có giữ nguyên chuẩn không):
  • tiếng final TRÙNG TỪNG MẪU với tiếng cut_16x9_enh.mp4 (giải mã ra PCM rồi so mã MD5)
  • số khung, độ phân giải, thẻ màu bằng bản cắt; voice.wav dài bằng video
  • mặt trong ô của từng đoạn ANIM trùng ĐÚNG KHUNG với face.mp4 (so khung giữa đoạn với face.mp4 lệch −2…+2 khung,
    khung giống nhất phải là lệch 0) → mặt trong ô khớp tiếng
Mã thoát 1 khi có lỗi.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

FILES = ["cut_16x9_enh.mp4", "words_final.json", "segments.json", "cut.json", "face.mp4", "face_crop.json", "slot.json"]
FPS = 30
TRANS = 24   # = timing.ts TRANS (kiểu B, 0,8 s)


def sha(f):
    h = hashlib.sha256()
    with open(f, "rb") as fp:
        for b in iter(lambda: fp.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def voice_of(W):
    v = sorted(W.parent.glob("*_voice.wav"))
    return v[0] if v else None


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=width,height,nb_read_packets,color_primaries,color_transfer,color_space,pix_fmt",
                          "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    return {k: s.get(k) for k in ("width", "height", "nb_read_packets", "color_primaries", "color_transfer",
                                  "color_space", "pix_fmt")}


def audio_md5(f):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:a:0", "-f", "md5", "-"],
                         capture_output=True, text=True, check=True).stdout
    return out.strip().split("=")[-1]


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True, check=True).stdout)


def tao(W):
    if (W / "xem_thu.txt").exists():
        sys.exit("!! bản cắt còn là BẢN XEM THỬ 1080p — chạy chot4k.py (render 4K sau khi chủ kênh duyệt) rồi mới khóa gói")
    miss = [n for n in FILES if not (W / n).exists()]
    if miss:
        sys.exit(f"!! thiếu file gói: {', '.join(miss)}")
    v = voice_of(W)
    if not v:
        sys.exit("!! chưa có <tên>_voice.wav ở thư mục kết quả (voice.py export)")
    k = {"files": {n: sha(W / n) for n in FILES}, "voice": [v.name, sha(v)],
         "cut": probe(W / "cut_16x9_enh.mp4"), "audio_md5": audio_md5(W / "cut_16x9_enh.mp4")}
    (W / "khoa.json").write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"ĐÃ KHÓA gói bàn giao ({len(FILES)} file + {v.name}) → {W / 'khoa.json'}")


def kiem(W, quiet=False):
    k = json.loads((W / "khoa.json").read_text(encoding="utf-8"))
    bad = [n for n, h in k["files"].items() if not (W / n).exists() or sha(W / n) != h]
    vn, vh = k["voice"]
    if not (W.parent / vn).exists() or sha(W.parent / vn) != vh:
        bad.append(vn)
    for n in bad:
        print(f"!! GÓI BỊ ĐỔI: {n} — agent minh họa không được sửa file chủ kênh đã duyệt (chép lại bản gốc hoặc báo phiên chính)")
    if not bad and not quiet:
        print("gói bàn giao còn nguyên: OK")
    return len(bad)


def gray(f, t, n, crop, size=64):
    vf = f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]},scale={size}:{size},format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", str(f), "-an", "-frames:v", str(n), "-vf", vf, "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, size, size).astype(np.float32)
    return (a - a.mean(axis=(1, 2), keepdims=True)) / (a.std(axis=(1, 2), keepdims=True) + 1e-6)


def final(W, F):
    bad = kiem(W, quiet=True)
    k = json.loads((W / "khoa.json").read_text(encoding="utf-8"))
    p = probe(F)
    chi_voice = (W / "chi_voice.txt").exists()     # 17/11: nền đen của bản cắt không mang thẻ màu của minh họa
    for key, v in k["cut"].items():
        if key == "pix_fmt" or (chi_voice and key not in ("width", "height", "nb_read_packets")):
            continue
        if p[key] != v:
            bad += 1
            print(f"!! final {key} = {p[key]} ≠ bản cắt {v}")
    if audio_md5(F) != k["audio_md5"]:
        bad += 1
        print("!! TIẾNG FINAL KHÁC tiếng đã duyệt (cut_16x9_enh.mp4) — phải chép nguyên (-c:a copy), không chuẩn âm lại")
    else:
        print("tiếng final trùng từng mẫu với bản đã duyệt: OK")
    v = W.parent / k["voice"][0]
    # 17/11: so với SỐ KHUNG / 30, không so độ dài vỏ AAC (đệm khung 1024 mẫu làm "video" dài hơn ~0,07 s → báo nhầm)
    vdur = int(p["nb_read_packets"]) / FPS
    if abs(dur(v) - vdur) > 0.05:
        bad += 1
        print(f"!! voice {dur(v):.3f}s ≠ hình {p['nb_read_packets']} khung = {vdur:.3f}s")
    # mặt trong ô khớp đúng khung
    beats_f = W / "anim" / "beats.json"
    if chi_voice:
        print("chỉ có voice: không có ô mặt → bỏ phần so mặt trong ô")
    elif beats_f.exists():
        beats = json.loads(beats_f.read_text(encoding="utf-8"))
        slot = json.loads((W / "slot.json").read_text(encoding="utf-8"))
        fc = json.loads((W / "face_crop.json").read_text(encoding="utf-8"))
        s4 = p["width"] / 1920
        ins = 0.12
        sl = [round((slot["x"] + slot["w"] * ins) * s4), round((slot["y"] + slot["h"] * ins) * s4),
              round(slot["w"] * (1 - 2 * ins) * s4), round(slot["h"] * (1 - 2 * ins) * s4)]
        kf = fc["src"][0] / 1920
        fx = [round((fc["x"] + fc["w"] * ins) * kf), round((fc["y"] + fc["h"] * ins) * kf),
              round(fc["w"] * (1 - 2 * ins) * kf), round(fc["h"] * (1 - 2 * ins) * kf)]
        lech = []
        # 26/11: slot.json `hien_tu` (o_mat --hien-tu) — ô mặt chưa hiện trước mốc + 0,6 s hiện dần → chỉ so phần ô đã hiện rõ
        hien_f = round((slot["hien_tu"] + 0.7) * FPS) if slot.get("hien_tu") is not None else 0
        for b in beats:
            # 02/12: beat chỉ có voice (slot false) / mặt toàn khung giữa do cảnh tự vẽ (mat_giua) — không có ô mặt để so
            if b.get("label") != "ANIM" or b.get("slot") is False or b.get("mat_giua"):
                continue
            lo, hi = max(b["f0"] + TRANS, hien_f), b["f1"] - TRANS
            if hi - lo < 10:
                if hien_f > b["f0"]:
                    print(f"{b['id']}: ô mặt chưa hiện (hien_tu {slot['hien_tu']} s) — bỏ so mặt")
                continue
            # chuỗi khung liên tiếp (1 khung đơn lẻ không phân biệt được khi mặt đứng yên): tối đa 40 khung giữa đoạn
            n = min(40, hi - lo)
            f = (lo + hi - n) // 2
            a = gray(F, (f - 0.5) / FPS, n, sl, 96)
            c = gray(W / "face.mp4", (f - 3.5) / FPS, n + 6, fx, 96)
            m = min(len(a), len(c) - 6)
            d = [float(np.mean([np.mean((a[i] - c[i + 3 + o]) ** 2) for i in range(m)])) for o in range(-3, 4)]
            off = int(np.argmin(d)) - 3
            # Remotion vẽ lại ô (thu nhỏ, bo góc) nên sai khác nền ~0.07–0.1 dù đúng khung; khung kề chỉ hơn ~5% khi mặt
            # ít cử động → chỉ tính LỆCH khi khung lệch rõ ràng tốt hơn khung 0 (≥ 15%), hoặc không giống mặt (> 0.5).
            if (off != 0 and d[3] > 1.15 * d[off + 3]) or d[3] > 0.5:
                lech.append(f"{b['id']}@{f}–{f + n}: mặt lệch {off:+d} khung (sai khác {d[3]:.3f} vs {d[off + 3]:.3f})")
        if lech:
            bad += 1
            print("!! MẶT TRONG Ô KHÔNG KHỚP KHUNG (lệch tiếng): " + " · ".join(lech))
        else:
            print(f"mặt trong ô khớp đúng khung ở mọi đoạn ANIM: OK")
    print("khoa final: " + ("OK — chuẩn còn nguyên" if not bad else f"{bad} lỗi"))
    return bad


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("tao", "kiem", "final"):
        sys.exit(__doc__)
    W = Path(sys.argv[2])
    if (W / "_work").is_dir() and not (W / "cut.json").exists():   # nhận cả thư mục kết quả (17/11)
        W = W / "_work"
    if sys.argv[1] == "tao":
        tao(W)
    elif sys.argv[1] == "kiem":
        sys.exit(1 if kiem(W) else 0)
    else:
        sys.exit(1 if final(W, Path(sys.argv[3])) else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
