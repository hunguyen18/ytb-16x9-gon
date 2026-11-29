"""seg_qa — KIỂM DUYỆT SÂU cho video cắt ghép (chủ kênh chốt 2026-11-12, video KB1 — "khi bàn giao file phải thật sạch").

Bài học KB1: nghe lại CẢ bản cắt (whisper có ngữ cảnh) GIẤU lỗi — câu nói lại 2–3 lần vẫn ra 1 câu liền. Phải nghe
TỪNG ĐOẠN RIÊNG, và nghe RIÊNG từng mối nối. Khẩu hình thì đo tương quan chuyển động miệng ra "khớp" nhưng mắt thấy
miệng mở chậm 0.1–0.3s → luôn soát bằng ẢNH MIỆNG phóng to ở điểm bắt đầu nói.

python seg_qa.py sync     <video> <voice> <work> [--webcam 1462,800,300,280]   # voice thu riêng → <work>/synced.mov
python seg_qa.py isolate  <video> <work> [--keep keep.json]      # nghe RIÊNG từng đoạn giữ → seg_isolated.txt (+ cờ LẶP?)
python seg_qa.py joints   <video_ra> <timeline.json>              # nghe ±2.2s quanh TỪNG mối nối của bản dựng → joints_iso.txt
python seg_qa.py mouth    <video> <work> --at 41.7,86.1 [--face 1342,680,420,400] [-o mouth.jpg]
                                                                  # ảnh miệng phóng to -0.5…+0.4s quanh điểm bắt đầu nói
python seg_qa.py zoomscan <video_ra> <timeline.json>              # cú zoom / đổi cảnh lọt VÀO giữa đoạn hoặc sát mối nối
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
_M = None


def _nap():
    from faster_whisper import WhisperModel
    try:
        m = WhisperModel("medium", device="cuda", compute_type="float16")
        list(m.transcribe(np.zeros(16000, np.float32), language="vi")[0])     # chạy thật (generator) → lộ lỗi thiếu cuBLAS
        return m
    except Exception:
        return WhisperModel("medium", device="cpu", compute_type="int8")


def model():
    """18/11: bọc ĐỆM (dem_whisper) — isolate cùng đoạn (kiem_tieng của edit ↔ cong1) không nghe lại."""
    global _M
    if _M is None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from dem_whisper import MoHinhDem
        _M = MoHinhDem("medium", _nap)
    return _M


def pcm(video, a, b, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.3f}", "-to", f"{b:.3f}", "-i", str(video), "-vn",
                          "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def hear(video, ranges):
    """nghe 1 hoặc nhiều mảnh ghép lại (đệm 0.5s lặng, KHÔNG VAD — VAD nuốt chữ đầu, mảnh ngắn sinh chữ ảo)"""
    sil = np.zeros(8000, np.float32)
    x = np.concatenate([sil] + [pcm(video, a, b) for a, b in ranges] + [sil])
    segs, _ = model().transcribe(x, language="vi", vad_filter=False, condition_on_previous_text=False)
    t = " ".join(s.text.strip() for s in segs)
    return "" if re.search(r"subscribe|Ghiền Mì Gõ|đăng ký kênh", t, re.I) else t     # chữ ảo kinh điển của whisper


def words(t):
    return re.findall(r"\w+", t.lower())


def cmd_isolate(a):
    work = Path(a.work)
    keep = json.loads((work / a.keep).read_text(encoding="utf-8"))
    segs = keep["segments"] if isinstance(keep, dict) and "segments" in keep else keep
    out, prev = [], []
    for i, s in enumerate(segs):
        t = hear(a.video, [(s["s"], s["e"])]); w = words(t)
        flag = []
        tri = lambda ws: {" ".join(ws[j:j + 3]) for j in range(len(ws) - 2)}
        if prev and tri(prev) & tri(w): flag.append("LẶP với đoạn trước?")
        half = len(w) // 2
        if half >= 3 and tri(w[:half]) & tri(w[half:]): flag.append("LẶP trong đoạn?")
        if len(w) <= 2 and s["e"] - s["s"] > 0.6: flag.append("mẩu ngắn — vấp / bỏ dở?")
        line = f"{i:3d} {s['s']:8.2f}-{s['e']:8.2f} {'!! ' + ' · '.join(flag) if flag else '  '} {t}"
        out.append(line); prev = w
        if flag or a.day_du:
            print(line, flush=True)
    od = Path(a.out) if a.out else work
    od.mkdir(parents=True, exist_ok=True)
    (od / "seg_isolated.txt").write_text("\n".join(out), encoding="utf-8")
    nf = sum(" !! " in x for x in out)
    print(f"isolate: {len(out)} đoạn, {nf} dòng !! → {od / 'seg_isolated.txt'}  — ĐỌC TỪNG dòng trong file như người xem: "
          "câu bỏ dở, nói lại, chữ thừa ở mép")


def cmd_joints(a):
    tl = json.loads(Path(a.timeline).read_text(encoding="utf-8"))
    out = []
    for i in range(1, len(tl)):
        if tl[i]["kind"] == "fill": continue
        t = tl[i]["out"]
        line = f"nối {i:3d} @{t:7.2f} [{tl[i - 1].get('joint', tl[i - 1]['kind'])}→{tl[i]['kind']}]  {hear(a.video, [(max(0, t - 2.2), t + 2.2)])}"
        print(line); out.append(line)
    p = Path(a.timeline).with_name("joints_iso.txt"); p.write_text("\n".join(out), encoding="utf-8")
    print(f"→ {p}  — mỗi dòng phải là lời liền mạch: không lặp chữ, không mất chữ, không câu cụt")


def cmd_mouth(a):
    import cv2
    work = Path(a.work); env = np.load(work / "envelope.npy") if (work / "envelope.npy").exists() else None
    fx, fy, fw, fh = (int(v) for v in a.face.split(","))
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    rows, font = [], cv2.FONT_HERSHEY_SIMPLEX
    for t0 in (float(v) for v in a.at.split(",")):
        on = t0
        if env is not None:
            seg = env[int((t0 - 0.3) * 100):int((t0 + 1.0) * 100)]; on = t0 - 0.3 + np.argmax(seg > -50) / 100
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{on - 0.5:.3f}", "-i", a.video, "-frames:v", "19", "-vf",
                            f"fps=20,crop={fw}:{fh}:{fx}:{fy}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        fr = np.frombuffer(b, np.uint8).reshape(-1, fh, fw, 3)
        g = cv2.cvtColor(fr[len(fr) // 2], cv2.COLOR_BGR2GRAY); fs = casc.detectMultiScale(g, 1.1, 4, minSize=(40, 40))
        x, y, w, h = max(fs, key=lambda r: r[2] * r[3]) if len(fs) else (fw // 4, fh // 5, fw // 2, fh // 2)
        tiles = []
        for k, f in enumerate(fr):
            m = f[y + int(h * 0.55):min(fh, y + int(h * 1.1)), x + int(w * 0.1):x + int(w * 0.9)]
            m = cv2.resize(m, (96, max(1, int(96 * m.shape[0] / max(1, m.shape[1])))))
            m = cv2.copyMakeBorder(m, 14, 0, 0, 2, cv2.BORDER_CONSTANT, value=(0, 0, 0)); dt = k * 0.05 - 0.5
            cv2.putText(m, f"{dt:+.2f}", (2, 11), font, 0.35, (0, 255, 255) if abs(dt) < 0.01 else (255, 255, 255), 1)
            tiles.append(m)
        hh = max(t.shape[0] for t in tiles); tiles = [cv2.copyMakeBorder(t, 0, hh - t.shape[0], 0, 0, cv2.BORDER_CONSTANT) for t in tiles]
        row = cv2.copyMakeBorder(np.hstack(tiles), 0, 4, 70, 0, cv2.BORDER_CONSTANT)
        cv2.putText(row, f"{on:.2f}", (2, 40), font, 0.45, (0, 255, 0), 1); rows.append(row)
    wm = max(r.shape[1] for r in rows)
    out = Path(a.output or (work / "mouth_check.jpg"))
    cv2.imwrite(str(out), np.vstack([cv2.copyMakeBorder(r, 0, 0, 0, wm - r.shape[1], cv2.BORDER_CONSTANT) for r in rows]))
    print(f"→ {out}  — cột vàng (+0.00) = tiếng bắt đầu. Miệng mở ở +0.10…+0.30 → tiếng đi TRƯỚC hình: tăng 'd' đoạn đó."
          " Bình thường môi mở trước tiếng 0–0.1s. (Dòng nào thấy vệt hòa hình = trúng mối nối, bỏ qua.)")


def cmd_zoomscan(a):
    tl = json.loads(Path(a.timeline).read_text(encoding="utf-8"))
    fps = float(eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                                     "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout.strip()))
    for p in tl:
        if p["kind"] != "seg": continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{p['out']:.3f}", "-t", f"{p['len']:.3f}", "-i", a.video, "-vf",
                              f"fps={fps},scale=220:136,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        f = np.frombuffer(raw, np.uint8).reshape(-1, 136, 220).astype(np.float32)
        if len(f) < 12: continue
        f[:, 97:, 180:] = 0
        head, tail = np.abs(f[:10] - f[0]).mean((1, 2)).max(), np.abs(f[-10:] - f[-1]).mean((1, 2)).max()
        if head > 2.0 or tail > 2.0:
            print(f"đoạn ra {p['out']:7.2f}-{p['out'] + p['len']:7.2f} (nguồn {p.get('s', 0):.2f}): "
                  f"{'ĐẦU' if head > 2 else ''} {'CUỐI' if tail > 2 else ''} có chuyển động lớn (zoom/đổi cảnh?) → xem ảnh")
    print("zoomscan xong — dòng nào cũng phải xem ảnh: zoom tự động của phần mềm quay sát mép = 'zoom vô nghĩa' (chủ kênh bắt)")


def cmd_sync(a):
    """voice thu riêng ↔ video quay (webcam): đo lệch + trôi đồng hồ bằng chuyển động miệng, ghép ra synced.mov.
    KẾT QUẢ CHỈ LÀ ƯỚC LƯỢNG — bắt buộc soát lại bằng `mouth` (KB1: tương quan báo khớp, mắt thấy lệch 0.15s)."""
    import cv2, wave
    work = Path(a.work); work.mkdir(parents=True, exist_ok=True)
    X0, Y0, W, H = (int(v) for v in a.webcam.split(",")); FPS = 30
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"fps={FPS},crop={W}:{H}:{X0}:{Y0},format=gray",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    sig, box, prev, i = [], None, None, 0
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H: break
        f = np.frombuffer(b, np.uint8).reshape(H, W)
        if i % 5 == 0:
            fs = casc.detectMultiScale(f, 1.1, 4, minSize=(40, 40))
            if len(fs): box = max(fs, key=lambda r: r[2] * r[3])
        if box is not None:
            x, y, w, h = box; m = f[y + int(h * .62):y + h, x + int(w * .2):x + int(w * .8)].astype(np.float32)
            sig.append(np.abs(m - prev).mean() if prev is not None and prev.shape == m.shape else 0); prev = m
        else: sig.append(0); prev = None
        i += 1
    s = np.convolve(np.array(sig), np.ones(6) / 6, "same"); s = (s - s.mean()) / (s.std() + 1e-6)
    v = pcm(a.voice, 0, 1e5); hop = 16000 // FPS; n = len(v) // hop
    e = 20 * np.log10(np.sqrt((v[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    sp = (e > np.percentile(e, 30) + 8).astype(np.float32); A = (sp - sp.mean()) / sp.std()
    def best(c0, L0, lo, hi):
        r = []
        for L in range(int(lo * FPS), int(hi * FPS) + 1):
            if c0 + L < 0: continue
            vv = s[c0 + L:c0 + L + L0]; aa = A[c0:c0 + len(vv)]
            if len(vv) > FPS * 10: r.append((float(np.dot(vv, aa) / len(vv)), L / FPS))
        return max(r) if r else (0, 0)
    g = best(0, len(A), -20, 20)[1]
    pts = [(c / FPS + 45, best(c, 90 * FPS, g - 1.0, g + 1.0)) for c in range(0, len(A) - 60 * FPS, 45 * FPS)]
    t = np.array([q[0] for q in pts]); l = np.array([q[1][1] for q in pts]); wgt = np.array([max(q[1][0], 1e-3) for q in pts])
    k, b0 = np.polyfit(t, l, 1, w=wgt) if len(t) > 2 else (0.0, g)
    for tt, (r, ll) in pts: print(f"  {tt:6.0f}s  lệch {ll:+.3f}  r {r:.2f}")
    rate = 1 / (1 + k)
    print(f"lệch đầu {b0:+.3f}s · trôi {k * 1000:+.3f} ms/s → voice asetrate ×{rate:.6f}, adelay {max(0, b0) * 1000:.0f}ms")
    delay = max(0.0, b0)
    pre = [] if b0 >= 0 else ["-ss", f"{-b0:.3f}"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, *pre, "-i", a.voice, "-filter_complex",
                    f"[1:a]aresample=48000,asetrate=48000*{rate:.6f},aresample=48000,adelay={int(delay * 1000)}:all=1,apad[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_s16le", "-shortest", str(work / "synced.mov")], check=True)
    print(f"→ {work / 'synced.mov'}  — chạy cut_edit analyze trên file này; SAU KHI chọn đoạn: `seg_qa.py mouth` ở điểm bắt đầu"
          " của từng đoạn → độ trễ 'd' từng đoạn trong keep.json")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("sync"); p.add_argument("video"); p.add_argument("voice"); p.add_argument("work")
    p.add_argument("--webcam", default="1462,800,300,280", help="x,y,w,h vùng webcam để dò miệng"); p.set_defaults(f=cmd_sync)
    p = sp.add_parser("isolate"); p.add_argument("video"); p.add_argument("work"); p.add_argument("--keep", default="keep.json")
    p.add_argument("--out", help="thư mục ghi seg_isolated.txt (agent soát: thư mục tạm riêng — không ghi đè file agent edit)")
    p.add_argument("--day-du", action="store_true", help="in mọi dòng (mặc định chỉ in dòng !!)")
    p.set_defaults(f=cmd_isolate)
    p = sp.add_parser("joints"); p.add_argument("video"); p.add_argument("timeline"); p.set_defaults(f=cmd_joints)
    p = sp.add_parser("mouth"); p.add_argument("video"); p.add_argument("work"); p.add_argument("--at", required=True)
    p.add_argument("--face", default="1342,680,420,400", help="x,y,w,h vùng tìm mặt (mặc định: góc webcam 1762x1080)")
    p.add_argument("-o", "--output"); p.set_defaults(f=cmd_mouth)
    p = sp.add_parser("zoomscan"); p.add_argument("video"); p.add_argument("timeline"); p.set_defaults(f=cmd_zoomscan)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
