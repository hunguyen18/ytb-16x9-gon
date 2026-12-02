#!/usr/bin/env python3
"""frames — chốt mốc FRAME cho từng đoạn sau khi duyệt beat sheet (giữ NGUYÊN tốc độ video đã cắt).

  python frames.py <project>

Đầu vào: <project>/_cut/face_cut.mp4, <project>/_cut/words_final.json, <project>/beats.json (start_cut/end_cut).
Đầu ra : <project>/face.mp4 (= face_cut.mp4 mã hóa lại: khung khóa mỗi 1s, không B-frame), <project>/_cut/words_face.json,
         beats.json: f0/f1 (frame nguyên — nguồn duy nhất cho Remotion + assemble), start/end = f0/f1 ÷ 30.

User chốt 02/11: KHÔNG giảm tốc giọng (khó tự nhiên). Đoạn nói nhanh → làm animation đơn giản hơn cho kịp tiếng.
Đoạn sau bắt đầu ĐÚNG frame đoạn trước kết thúc → không bao giờ có khe hở giữa 2 đoạn.
"""
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import colorkeep as ck   # ytb-16x9: giữ thẻ màu nguồn

FPS = 30


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    P = Path(sys.argv[1])
    src = P / "_cut" / "face_cut.mp4"
    nfr = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_packets", "-of", "csv=p=0", str(src)],
                             capture_output=True, text=True, check=True).stdout)
    # face.mp4 được Remotion tua tới từng frame (lớp mặt trong clip ANIM). Bản cắt có khung khóa 8,3s/lần + B-frame →
    # tua chậm và lỗi "No frame found … face.mp4" (video-test-2 02/11: render 6 cảnh 372s, 3 cảnh lỗi hẳn).
    # Khung khóa mỗi 1s, không B-frame → 140s, hết lỗi đó. Tiếng copy nguyên.
    # ytb-16x9 (15/11): face.mp4 do AGENT EDIT làm sẵn (o_mat.py) và đã KHÓA sau khi chủ kênh duyệt → anim.py prep nối vào, KHÔNG nén lại.
    if (P / "face.mp4").exists():
        print("face.mp4 có sẵn từ gói bàn giao (o_mat.py) → giữ nguyên, không nén lại")
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v", "-map", "0:a", "-c:v", "h264_nvenc", "-preset", "p5",
                        "-rc", "vbr", "-cq", "16", "-b:v", "0", "-g", str(FPS), "-bf", "0", "-pix_fmt", "yuv420p", *ck.tags(ck.info(src)),
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy",
                        "-movflags", "+faststart", str(P / "face.mp4")], check=True)
    shutil.copyfile(P / "_cut" / "words_final.json", P / "_cut" / "words_face.json")
    beats = json.loads((P / "beats.json").read_text(encoding="utf-8"))
    for i, b in enumerate(beats):
        for k in ("tempo", "speak_rate"):
            b.pop(k, None)
        b["f0"] = beats[i - 1]["f1"] if i else 0
        b["f1"] = nfr if i == len(beats) - 1 else int(math.floor(b["end_cut"] * FPS + 0.5))
        b["start"], b["end"] = round(b["f0"] / FPS, 3), round(b["f1"] / FPS, 3)
    (P / "beats.json").write_text(json.dumps(beats, ensure_ascii=False, indent=1), encoding="utf-8")
    print("beats.json: " + " · ".join(f"{b['id']} {b['f0']}–{b['f1']}" for b in beats))
    print(f"face.mp4 = face_cut.mp4 ({nfr} frame, {nfr / FPS:.2f}s)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
