#!/usr/bin/env python3
"""enhance — đưa âm lượng giọng nói về chuẩn cho video ĐÃ CẮT. CHẠY ĐÚNG 1 LẦN, ở agent edit, ngay sau bản cắt 4K.
Hình giữ nguyên (copy, không encode lại). KHÔNG khử ồn, KHÔNG làm đẹp hình (chủ kênh chốt).
Agent minh họa KHÔNG được chạy lại script này: tiếng chủ kênh đã duyệt là CHUẨN, các bước sau chỉ chép nguyên.

  python enhance.py <cut.mp4> -o <cut_enh.mp4> [--lufs -14]

• loudnorm 2 LƯỢT (lượt 1 đo, lượt 2 chỉnh tuyến tính theo số đo) về --lufs (mặc định −14 LUFS: chuẩn YouTube),
  đỉnh ≤ −1.5 dBTP (không rè). Xuất STEREO 48 kHz (nguồn iPhone mono → 2 kênh giống nhau).
  Sửa 15/11: bản 1 lượt + mono chỉ đạt −15,7 … −16,8 LUFS.
• In kết quả đo lại sau khi xuất; lệch > 1 LU so với mục tiêu → báo "!!".
"""
import argparse
import json
import re
import subprocess
import sys


def measure(src):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-map", "0:a", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    tail = err[err.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
    return i, tp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--lufs", type=float, default=-14, help="độ lớn chuẩn (LUFS)")
    a = ap.parse_args()
    want = a.lufs
    for k in range(3):   # giọng nói có đỉnh cao → loudnorm phải chặn đỉnh, hay hụt 1–2 LU → bù mục tiêu, tối đa 3 lần
        tgt = f"I={want:.2f}:TP=-1.5:LRA=11"
        # lượt 1: đo
        err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-map", "0:a", "-ac", "2",
                              "-af", f"loudnorm={tgt}:print_format=json", "-f", "null", "-"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        m = json.loads(err[err.rfind("{"):err.rfind("}") + 1])
        # lượt 2: chỉnh theo số đo (tuyến tính nếu đủ khoảng trống đỉnh, không thì loudnorm tự chuyển động)
        af = (f"loudnorm={tgt}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-map", "0:v?", "-map", "0:a", "-c:v", "copy",
                        "-ac", "2", "-af", af, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out],
                       check=True)
        i, tp = measure(a.out)
        if abs(i - a.lufs) <= 0.7:
            break
        want = min(-8.0, want + (a.lufs - i))
    if i < a.lufs - 0.7 and tp < -1.6:   # loudnorm động vẫn hụt mà còn khoảng trống đỉnh → bù thẳng bằng volume
        extra = min(a.lufs - i, -1.5 - tp)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-map", "0:v?", "-map", "0:a", "-c:v", "copy",
                        "-ac", "2", "-af", af + f",volume={extra:.2f}dB", "-c:a", "aac", "-b:a", "256k",
                        "-movflags", "+faststart", a.out], check=True)
        i, tp = measure(a.out)
    flag = "!! " if abs(i - a.lufs) > 1 or tp > -1.0 else ""
    print(f"{flag}Xong → {a.out}  (đo lại: {i:.1f} LUFS, đỉnh {tp:.1f} dBTP; mục tiêu {a.lufs} LUFS, ≤ −1 dBTP)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
