#!/usr/bin/env python3
r"""dong_bo — VOICE THU RIÊNG ↔ VIDEO CÓ TIẾNG (quay camera có mic): đo lệch bằng tương quan đường bao tiếng (chính xác ~10 ms),
ghép voice vào thay tiếng camera → 1 file như quay liền (30/11, chủ kênh: bấm ghi voice / quay lệch nhau vài giây).

    python dong_bo.py <video> <voice> <ra.mov>

Đo lệch ở đoạn ĐẦU và đoạn CUỐI (mỗi đoạn 90 s): lệch nhau > 40 ms = đồng hồ máy ghi âm trôi → "!!" (không tự kéo giãn).
Hình chép nguyên (-c:v copy, giữ thẻ màu); tiếng = voice dời đúng độ lệch, PCM 48 kHz. Video KHÔNG có tiếng / tiếng không phải
giọng (quay màn hình có webcam) → (01/12) tự ĐO THEO KHẨU HÌNH (khau_hinh: miệng trong webcam ↔ lúc nói của voice); không
thấy mặt + --khop-dau → ghép từ đầu clip, in "?".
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
    # 01/12 (chủ kênh: cảnh 09 W49 khẩu hình lệch): clip câm / tiếng clip không phải giọng nói → ĐO THEO KHẨU HÌNH (chuyển
    # động miệng trong webcam ↔ lúc nói của voice) TRƯỚC, chỉ khi không thấy mặt mới ghép từ đầu clip.
    if not pcm(v, 0, 5).size or _cam(v):
        kh = khau_hinh(v, a)
        if kh:
            return ghep(v, a, out, kh[0], kh[1])
        if khop_dau:
            return ghep(v, a, out, 0.0, "?  video không có tiếng, không thấy mặt → ghép voice từ đầu clip (lệch 0) — KIỂM khi duyệt")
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
        kh = khau_hinh(v, a)                    # tiếng clip không phải giọng (tiếng máy / demo) → đo theo khẩu hình
        if kh:
            return ghep(v, a, out, kh[0], kh[1])
        if khop_dau:
            return ghep(v, a, out, 0.0, "?  độ khớp thấp, không thấy mặt → ghép voice từ đầu clip (lệch 0) — KIỂM khi duyệt")
        sys.exit("!! độ khớp thấp — voice có thể không phải của video này; HỎI chủ kênh")
    if abs(d2 - d1) > 0.04:
        print(f"!! đồng hồ máy ghi âm TRÔI {abs(d2 - d1) * 1000:.0f} ms trên cả bài — báo chủ kênh (chưa tự kéo giãn)")
    ghep(v, a, out, d1, "")


def _cam(v):
    """tiếng clip gần như câm (quay màn hình ghi kèm rãnh tiếng rỗng: −91 dB)"""
    x = pcm(v, 0, 120)
    return x.size == 0 or float(np.abs(x).max()) < 30


def _webcam(v):
    """dò mặt trên 12 khung → vùng webcam (x, y, w, h) quanh mặt, hoặc None"""
    import json
    import cv2
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height", "-of", "json", v], capture_output=True, text=True).stdout)
    W, H = j["streams"][0]["width"], j["streams"][0]["height"]
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    bx, dv = [], dai(v)
    for t in np.linspace(min(5, dv / 4), max(dv - 5, dv * 3 / 4), 12):
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-f", "rawvideo",
                            "-pix_fmt", "gray", "-"], capture_output=True).stdout
        if len(b) < W * H:
            continue
        fs = casc.detectMultiScale(np.frombuffer(b, np.uint8)[:W * H].reshape(H, W), 1.1, 5, minSize=(40, 40))
        if len(fs):
            bx.append(max(fs, key=lambda r: r[2] * r[3]))
    if len(bx) < 4:
        return None
    x, y, w, h = np.median(np.array(bx), 0)
    cw, ch = 2.4 * w, 2.6 * h
    x0, y0 = max(0, x + w / 2 - cw / 2), max(0, y - 0.7 * h)
    cw, ch = min(cw, W - x0), min(ch, H - y0)
    return int(x0) // 2 * 2, int(y0) // 2 * 2, int(cw) // 2 * 2, int(ch) // 2 * 2


def khau_hinh(v, a, FPS=30, MAX=20.0):
    """VOICE ↔ KHẨU HÌNH (01/12, cách của ytb-16x9 seg_qa sync, sửa lỗi bỏ sót lệch ÂM): chuyển động miệng trong webcam vs
    lúc nói của voice. 2 phép đo độc lập: tương quan cả bài + trung bình quanh các ĐIỂM BẮT ĐẦU NÓI sau quãng im ≥ 0,6 s.
    → (d, ghi chú) như lech(): tiếng ở mốc T của voice = hình ở mốc T + d. None nếu không thấy mặt.
    W49 cảnh 09: #9.1 −0,57 s · #9.3 −4,53 s (đỉnh rõ gấp 2–3 lần đỉnh kế) — ghép lệch 0 thì khẩu hình sai hẳn."""
    import cv2
    wc = _webcam(v)
    if not wc:
        return None
    X0, Y0, Wc, Hc = wc
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", v, "-vf", f"fps={FPS},crop={Wc}:{Hc}:{X0}:{Y0},format=gray",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    sig, box, prev, i = [], None, None, 0
    while True:
        b = p.stdout.read(Wc * Hc)
        if len(b) < Wc * Hc:
            break
        f = np.frombuffer(b, np.uint8).reshape(Hc, Wc)
        if i % 5 == 0:
            fs = casc.detectMultiScale(f, 1.1, 4, minSize=(30, 30))
            if len(fs):
                box = max(fs, key=lambda r: r[2] * r[3])
        if box is not None:
            x, y, w, h = box
            m = f[y + int(h * .62):y + h, x + int(w * .2):x + int(w * .8)].astype(np.float32)
            sig.append(np.abs(m - prev).mean() if prev is not None and prev.shape == m.shape else 0)
            prev = m
        else:
            sig.append(0)
            prev = None
        i += 1
    s = np.convolve(np.array(sig), np.ones(6) / 6, "same")
    s = (s - s.mean()) / (s.std() + 1e-6)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    hop = 16000 // FPS
    n = len(x) // hop
    e = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    sp = (e > np.percentile(e, 30) + 8).astype(np.float32)
    A = (sp - sp.mean()) / (sp.std() + 1e-6)
    on, k = [], 0                                    # điểm bắt đầu nói: im ≥ 0,6 s rồi nói ≥ 0,4 s
    while k < len(sp) - 12:
        if sp[k] == 0:
            j = k
            while j < len(sp) and sp[j] == 0:
                j += 1
            if j - k >= 18 and j + 12 < len(sp) and sp[j:j + 12].mean() > .7:
                on.append(j)
            k = j
        else:
            k += 1
    Ls = np.arange(-int(MAX * FPS), int(MAX * FPS) + 1)
    corr, ons, phu = [], [], []
    for L in Ls:
        lo, hi = max(0, -L), min(len(A), len(s) - L)
        corr.append(float(np.dot(s[lo + L:hi + L], A[lo:hi]) / (hi - lo)) if hi - lo > 10 * FPS else -9)
        q = [s[o + L:o + L + 15].mean() - s[o + L - 15:o + L].mean() for o in on if o + L - 15 >= 0 and o + L + 15 <= len(s)]
        ons.append(float(np.mean(q)) if q else -9)
        phu.append(max(0, hi - lo) / min(len(A), len(s)))          # phần chồng nhau (2 máy bấm gần cùng lúc)
    corr, ons, phu = np.array(corr), np.array(ons), np.array(phu)

    def dinh(arr):
        o, kq = np.argsort(-arr), []
        for ix in o:
            if all(abs(Ls[ix] - Ls[j]) > FPS // 2 for j in kq):
                kq.append(ix)
            if len(kq) == 2:
                break
        return kq
    io, ic = dinh(ons), dinh(corr)
    ro = ons[io[0]] / max(ons[io[1]], 1e-3) if len(io) > 1 else 9.0
    chac = ro >= 1.5 and abs(Ls[io[0]] - Ls[ic[0]]) <= 6
    if chac:
        d = Ls[io[0]] / FPS
    else:
        tong = (corr / corr.max() + ons / max(ons.max(), 1e-3)) * phu
        d = Ls[int(np.argmax(tong))] / FPS
    print(f"lệch theo khẩu hình {d:+.3f}s (webcam {Wc}×{Hc} tại {X0},{Y0} · {len(on)} lần bắt đầu nói · đỉnh bắt-đầu-nói "
          f"{Ls[io[0]] / FPS:+.2f}s gấp {ro:.1f}× đỉnh kế · tương quan {Ls[ic[0]] / FPS:+.2f}s)")
    note = "" if chac else "?  khẩu hình KHÔNG CHẮC (đỉnh không nổi rõ) — dùng ước lượng tốt nhất; KIỂM khẩu hình khi duyệt"
    return d, note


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
