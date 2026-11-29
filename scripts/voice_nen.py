#!/usr/bin/env python3
"""voice_nen — chế độ CHỈ CÓ VOICE (chủ kênh 17/11: "nếu chỉ có voice thì không cần khung mặt").

  python voice_nen.py <voice.wav|m4a|mp3> <W>

Tạo <W>/nguon_voice.mkv = nền ĐEN 3840×2160 30 khung/s + tiếng voice GỐC (FLAC, không nén mất dữ liệu) để toàn bộ luồng
loại A chạy như có video (cắt, sub, chuẩn âm, khóa gói, ghép), và ghi <W>/chi_voice.txt. Khi có chi_voice.txt:
  • agent edit: dùng nguon_voice.mkv làm "video gốc", KHÔNG lật gương ("mirror": false), `cut_edit analyze --no-face`;
  • o_mat.py: không dò mặt, slot.json `an: true` (KHÔNG có ô mặt) — minh họa TOÀN KHUNG;
  • cổng 1: bỏ TC-00 khẩu hình / TC-10 lật gương / TC-20 ô mặt (không có mặt), giữ mọi phép đo tiếng + sub;
  • kịch bản: đoạn không bọc (FACE) không có mặt để chiếu → dựng 2D, báo chủ kênh;
  • khoa.py / chot4k.py: bỏ phần so mặt / so hình, giữ số khung + tiếng trùng từng mẫu.
"""
import subprocess
import sys
from pathlib import Path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    V, W = Path(sys.argv[1]), Path(sys.argv[2])
    if (W / "_work").is_dir() and not (W / "cut.json").exists():
        W = W / "_work"
    W.mkdir(parents=True, exist_ok=True)
    out = W / "nguon_voice.mkv"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=3840x2160:r=30", "-i", str(V),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage",
                    "-crf", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-c:a", "flac", "-shortest", str(out)], check=True)
    (W / "chi_voice.txt").write_text(f"CHỈ CÓ VOICE: {V}\nvideo gốc của luồng = {out.name} (nền đen + tiếng gốc)\n",
                                     encoding="utf-8")
    print(f"chỉ có voice → {out} (video gốc cho luồng, không lật gương, không ô mặt) + {W / 'chi_voice.txt'}")


if __name__ == "__main__":
    main()
