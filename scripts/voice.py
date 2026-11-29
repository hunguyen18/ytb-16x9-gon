"""voice — vòng "chủ kênh tự cải thiện voice" (lặp lại ở mọi video từ 2026-11-12).

    python voice.py export <final.mp4 | thư mục kết quả | _work> [-o <wav>]
        Xuất WAV 24-bit KHÔNG nén / KHÔNG chuẩn âm theo đúng timeline bản giao. Lấy tiếng CHỈ từ <work>/cut_16x9.mp4
        (đã cắt, trước loudnorm); thiếu file đó → DỪNG (không bao giờ lấy _enh / final). Mặc định: thư mục kết quả,
        tên "<tên video>_voice.wav".

    python voice.py mux <final.mp4> <voice-enhanced.wav>
        Ghép voice đã cải thiện vào bản giao:
          1. đo lệch (tương quan bao năng lượng 5ms, cả bài + 20s đầu + 20s cuối) với voice gốc → phải 0 ms, r ≥ 0.6;
             lệch / trôi → DỪNG, báo (không tự đoán).
          2. hình chép nguyên (-c:v copy), tiếng = voice mới, KHÔNG -shortest (từng làm mất 2 khung cuối);
          3. chuẩn âm −14 LUFS bằng enhance.py ra file tạm; 4. kiểm số khung hình = bản giao, đo lại lệch trên file ra;
          5. đạt → THAY THẲNG bản giao. KHÔNG giữ backup video cũ (chủ kênh 25/11: bản sửa sau luôn ưng hơn); file trung
             gian (.mov) xóa ngay. Lệch khung → DỪNG, bản giao giữ nguyên, xóa file tạm.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

S = Path(__file__).resolve().parent


def pcm(p, sr=8000):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32)


def lag(a, b):
    def env(x):
        n = len(x) // 40 * 40
        return np.abs(x[:n]).reshape(-1, 40).mean(1)        # 5 ms
    ea, eb = env(a), env(b)
    n = min(len(ea), len(eb)); ea, eb = ea[:n] - ea[:n].mean(), eb[:n] - eb[:n].mean()
    res = []
    for sl in (slice(0, n), slice(0, min(n, 4000)), slice(max(0, n - 4000), n)):
        x, y = ea[sl], eb[sl]
        c = [np.dot(x[max(0, -k):len(x) - max(0, k)], y[max(0, k):len(y) - max(0, -k)]) for k in range(-100, 101)]
        k = int(np.argmax(c)) - 100
        res.append((k * 5, max(c) / (np.sqrt(np.dot(x, x) * np.dot(y, y)) + 1e-9)))
    return res


def frames(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout
    return int(o.strip() or 0)


def lufs(p):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    I = [l for l in o.splitlines() if l.strip().startswith("I:")]
    return I[-1].strip() if I else "?"


def nguon_voice(arg):
    """18/11 (A/B IMG_0166 lỗi 5): voice = tiếng ĐÃ CẮT, CHƯA chuẩn âm, đúng timeline = <work>/cut_16x9.mp4.
    Nhận <final.mp4> | thư mục kết quả | thư mục _work | chính cut_16x9(_enh).mp4 → (nguồn, thư mục ra, tên).
    KHÔNG BAO GIỜ lấy *_enh* / *_final* (đã chuẩn âm −14 LUFS)."""
    arg = arg.resolve()
    if arg.is_dir():
        work = arg if arg.name == "_work" else arg / "_work"
    else:
        work = arg.parent if arg.parent.name == "_work" else arg.parent / "_work"
    out_dir = work.parent
    src = work / "cut_16x9.mp4"
    if not src.exists():
        sys.exit(f"!! không thấy {src} (tiếng đã cắt, chưa chuẩn âm) — KHÔNG xuất voice từ bản _enh / final "
                 f"(đã chuẩn âm). Render bản cắt trước (cut_edit render / chot4k).")
    fin = sorted(out_dir.glob("*_16x9_final.mp4"))
    if arg.name.endswith("_16x9_final.mp4"):
        name = arg.stem.replace("_16x9_final", "")
    elif fin:
        name = fin[0].stem.replace("_16x9_final", "")
    else:
        name = out_dir.name
    return src, out_dir, name


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    cmd, final = sys.argv[1], Path(sys.argv[2])
    work = final.parent / "_work"
    name = final.stem.replace("_16x9_final", "")
    if cmd == "export":
        src, out_dir, name = nguon_voice(Path(sys.argv[2]))
        out = Path(sys.argv[sys.argv.index("-o") + 1]) if "-o" in sys.argv else out_dir / f"{name}_voice.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-c:a", "pcm_s24le", str(out)], check=True)
        print(f"voice → {out}  (từ {src.name}, 24-bit, chưa chuẩn âm, khớp timeline bản cắt)")
        return
    if cmd == "mux":
        enh = Path(sys.argv[3])
        ref = final.parent / f"{name}_voice.wav"
        ref = ref if ref.exists() else (work / "cut_16x9.mp4" if (work / "cut_16x9.mp4").exists() else final)
        r = lag(pcm(ref), pcm(enh))
        print("lệch so với voice gốc (ms, r): cả bài %s · 20s đầu %s · 20s cuối %s" % tuple(f"{l:+d} r={c:.2f}" for l, c in r))
        if any(abs(l) > 20 for l, _ in r) or min(c for _, c in r) < 0.6:
            sys.exit("!! voice mới LỆCH hoặc không giống voice gốc → DỪNG, báo chủ kênh (không tự dịch)")
        # 25/11: KHÔNG giữ backup video cũ — ghi ra file tạm cạnh bản giao, đạt thì thay thẳng
        raw = work / f"{name}_voice_enh_raw.mov"
        moi = final.with_name(final.stem + "_moi.mp4")
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-i", str(enh), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "pcm_s24le", str(raw)], check=True)
            subprocess.run([sys.executable, str(S / "enhance.py"), str(raw), "-o", str(moi)], check=True)
        finally:
            raw.unlink(missing_ok=True)
        fa, fb = frames(final), frames(moi)
        print(f"khung hình: bản giao {fa} · mới {fb} {'OK' if fa == fb else '!! LỆCH'}")
        if fa != fb:
            moi.unlink(missing_ok=True)
            sys.exit("!! số khung khác bản giao → DỪNG, bản giao giữ nguyên, báo chủ kênh")
        moi.replace(final)
        r2 = lag(pcm(enh), pcm(final))
        print("lệch trên file ra: " + " · ".join(f"{l:+d}ms r={c:.2f}" for l, c in r2))
        print(f"âm lượng: {lufs(final)}  · đã thay thẳng {final.name} (không giữ bản cũ)")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
