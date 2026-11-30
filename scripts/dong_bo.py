#!/usr/bin/env python3
r"""dong_bo — VOICE THU RIÊNG ↔ VIDEO CÓ TIẾNG (quay camera có mic): đo lệch bằng tương quan đường bao tiếng (chính xác ~10 ms),
ghép voice vào thay tiếng camera → 1 file như quay liền (30/11, chủ kênh: bấm ghi voice / quay lệch nhau vài giây).

    python dong_bo.py <video> <voice> <ra.mov>

Đo lệch ở đoạn ĐẦU và đoạn CUỐI (mỗi đoạn 90 s): lệch nhau > 40 ms = đồng hồ máy ghi âm trôi → "!!" (không tự kéo giãn).
Hình chép nguyên (-c:v copy, giữ thẻ màu); tiếng = voice dời đúng độ lệch, PCM 48 kHz. Video KHÔNG có tiếng (quay màn hình)
→ không dùng được script này: luồng quay màn hình (seg_qa sync theo khẩu hình / dựng theo voice) do agent edit làm.
"""
import subprocess
import sys

import numpy as np

SR, HOP = 8000, 80          # đường bao 10 ms


def pcm(f, ss, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, ss):.3f}", "-t", f"{t:.3f}", "-i", f, "-map", "0:a:0",
                        "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32)


def bao(x):
    n = len(x) // HOP
    e = np.log(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1)
    return (e - e.mean()) / (e.std() + 1e-6)


def dai(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout or 0)


def lech(video, voice, ss_v, ss_a, tv, ta):
    """→ d (giây): tiếng ở mốc T của voice = tiếng ở mốc T + d của video. Cửa sổ video tv (dài, chứa mọi độ lệch có thể),
    cửa sổ voice ta."""
    a, b = bao(pcm(video, ss_v, tv)), bao(pcm(voice, ss_a, ta))
    if a.size < 100 or b.size < 100:
        return 0.0, 0.0
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    k = int(np.argmax(c))
    k = k - n if k > n // 2 else k
    diem = float(c.max() / (np.sqrt((a ** 2).sum() * (b ** 2).sum()) + 1e-6))
    return k * HOP / SR + (ss_v - ss_a), diem


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    v, a, out = sys.argv[1:4]
    # --khop-dau (01/12): clip QUAY MÀN HÌNH + voice quay song song (clip không có tiếng nói để đo) → không đo được thì
    # ghép voice từ đầu clip (lệch 0) và in "?" để chủ kênh kiểm khi duyệt — không dừng cả lượt.
    khop_dau = "--khop-dau" in sys.argv
    if not pcm(v, 0, 5).size:
        if khop_dau:
            return ghep(v, a, out, 0.0, "?  video không có tiếng → ghép voice từ đầu clip (lệch 0) — KIỂM khi duyệt")
        sys.exit("!! video không có tiếng — không đồng bộ được bằng tiếng (quay màn hình → agent edit dùng luồng quay màn hình)")
    dv, da = dai(v), dai(a)
    ta = min(60.0, da)
    d1, s1 = lech(v, a, 0, 0, min(dv, 900), ta)                     # đầu voice tìm trong cả video
    if da >= 40:                                                    # cuối voice → đo trôi đồng hồ
        ss_a = da - ta
        d2, s2 = lech(v, a, max(0, ss_a + d1 - 20), ss_a, ta + 40, ta)
    else:
        d2, s2 = d1, s1
    print(f"lệch đầu {d1:+.3f}s (độ khớp {s1:.2f}) · lệch cuối {d2:+.3f}s (độ khớp {s2:.2f})")
    if min(s1, s2) < 0.3:
        if khop_dau:
            return ghep(v, a, out, 0.0, "?  độ khớp thấp (clip không có tiếng nói) → ghép voice từ đầu clip (lệch 0) — KIỂM khi duyệt")
        sys.exit("!! độ khớp thấp — voice có thể không phải của video này; HỎI chủ kênh")
    if abs(d2 - d1) > 0.04:
        print(f"!! đồng hồ máy ghi âm TRÔI {abs(d2 - d1) * 1000:.0f} ms trên cả bài — báo chủ kênh (chưa tự kéo giãn)")
    ghep(v, a, out, d1, "")


def ghep(v, a, out, d, note):
    if note:
        print(note)
    af = f"adelay={int(round(d * 1000))}:all=1" if d > 0 else f"atrim=start={-d:.3f},asetpts=PTS-STARTPTS"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                        "-af", f"{af},aresample=48000,apad", "-c:a", "pcm_s16le", "-shortest", "-strict", "unofficial", out])
    if r.returncode:
        sys.exit("!! ghép voice lỗi")
    print(f"ĐỒNG BỘ OK → {out} (voice dời {d * 1000:+.0f} ms)")


if __name__ == "__main__":
    main()
