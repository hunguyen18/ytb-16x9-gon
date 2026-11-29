#!/usr/bin/env python3
"""cong1 — chạy HẾT phép đo của CỔNG 1 (soát việc agent edit), in 1 báo cáo gọn (chủ kênh chốt 16/11).

  python cong1.py <W> <video gốc> --tam <thư mục tạm của agent soát> [--day-du]

Agent soát chạy script này TRƯỚC, rồi chỉ nghe / xem các chỗ bị đánh dấu + phần BẮT BUỘC tự làm:
  • đọc TOÀN VĂN bản tự nhận giọng (large-v3, script chạy giúp → <tam>/soat_lv3.txt) như người xem,
  • xem MỌI ảnh lưới (miệng ở mối nối, giữa mỗi đoạn, ô mặt, sub),
  • nghe mọi chỗ "!!" / "?" bằng `cut_qa.py try`.
ĐỘC LẬP: đo trên SẢN PHẨM (cut_16x9_enh.mp4, words_final.json, xem_thu_cong1.mp4, face.mp4, voice) + VIDEO GỐC; dữ liệu thô
chỉ làm bản đồ (segments.json — từng đoạn được kiểm lại bằng tương quan tiếng với nguồn; envelope/chunks cho edges).
KHÔNG đọc tu_kiem_*.md, cut.json _notes. Mọi file ghi vào --tam (không ghi đè file của agent edit). Không đo được → nói rõ.

Thứ tự (máy 24 luồng, 1 GPU 8 GB, 15,7 GB RAM): seg_qa isolate chạy NỀN (GPU) song song với đo TC-00 + ảnh lưới (CPU);
xong isolate mới tới repeats → large-v3 (không bao giờ 2 lần nhận giọng cùng lúc). Kiểm RAM trống trước bước nặng.

Mã thoát: 0 = không có "!!"; 1 = có "!!" (lỗi chắc chắn / gần chắc) — "?" là chỗ PHẢI nghe/xem rồi tự kết luận.
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

S = Path(__file__).resolve().parent
PY = sys.executable
FPS = 30
SR = 16000


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def pcm(f, ss=None, to=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + ["-i", str(f)] + \
          (["-t", f"{to - ss:.3f}"] if to is not None else []) + ["-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)


def gray(f, ss, n, flip=False, size=(96, 54), crop=None):
    vf = (f"crop={crop}," if crop else "") + ("hflip," if flip else "") + f"scale={size[0]}:{size[1]},format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, ss):.4f}", "-i", str(f), "-an", "-frames:v", str(n), "-vf", vf,
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0]).astype(np.float32)
    return (a - a.mean(axis=(1, 2), keepdims=True)) / (a.std(axis=(1, 2), keepdims=True) + 1e-6)


def mmss(t):
    m, s = divmod(max(0.0, t), 60)
    return f"{int(m)}:{s:05.2f}"


def probe(f):
    out = run(["ffprobe", "-v", "error", "-count_packets", "-show_entries",
               "stream=codec_type,width,height,r_frame_rate,nb_read_packets,channels,color_primaries,color_transfer,color_space,pix_fmt"
               ":format=duration", "-of", "json", f]).stdout
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), {})
    return v, a, float(j["format"]["duration"])


class Rep:
    def __init__(self):
        self.rows, self.nghe, self.xem = [], [], []

    def add(self, mark, tc, txt):
        self.rows.append((mark, tc, txt))

    def ok(self, tc, txt): self.add("  ", tc, txt)
    def bad(self, tc, txt): self.add("!!", tc, txt)
    def sus(self, tc, txt): self.add("? ", tc, txt)


def norm(w):
    return re.sub(r"[^\w]", "", w.lower())


# ───────────── TC-00: hình–tiếng từng đoạn ─────────────
def tc00(R, W, V, cut, segs, src_pts, cut_a, src_a, mirror, tam):
    lech, khong, rows = [], 0, []
    flip_err = noflip_err = None
    for k, g in enumerate(segs):
        L = g["out_e"] - g["out_s"]
        if L < 0.45:
            khong += 1; rows.append(f"{k:3d} {mmss(g['out_s'])} ngắn {L:.2f}s — không đo"); continue
        n = int(min(14, (L - 0.2) * FPS))
        c0 = int(np.ceil(g["out_s"] * FPS)) + 3
        tc = c0 / FPS
        A = gray(cut, tc - 0.5 / FPS, n)
        ts = g["src_s"] + (tc - g["out_s"])                       # mốc nguồn mong đợi của khung c0
        i0 = int(np.searchsorted(src_pts, ts - 0.30))
        B = gray(V, src_pts[i0] - 0.004, n + 20, flip=mirror)
        if len(A) < n or len(B) < n + 1:
            khong += 1; continue
        errs = [float(np.mean((A - B[o:o + n]) ** 2)) for o in range(0, len(B) - n + 1)]
        o = int(np.argmin(errs))
        srt = sorted(errs)
        if k == 0:
            flip_err = srt[0]
            Bn = gray(V, src_pts[i0] - 0.004, n + 20, flip=not mirror)
            noflip_err = min(float(np.mean((A - Bn[q:q + n]) ** 2)) for q in range(0, len(Bn) - n + 1))
        if srt[0] > 0.5 or (len(srt) > 1 and srt[1] < srt[0] * 1.08 and abs(int(np.argsort(errs)[1]) - o) > 1):
            khong += 1; rows.append(f"{k:3d} {mmss(g['out_s'])} hình tĩnh / không khớp (sai khác {srt[0]:.2f}) — không đo"); continue
        dv = src_pts[i0 + o] - ts                                  # hình: khung nguồn thật − mốc mong đợi
        # tiếng: tương quan cả đoạn cắt với nguồn quanh mốc (±0,25 s)
        a = cut_a[int((g["out_s"] + 0.03) * SR):int((g["out_e"] - 0.03) * SR)]
        s0 = g["src_s"] + 0.03 - 0.25
        b = src_a[max(0, int(s0 * SR)):int((g["src_e"] - 0.03 + 0.25) * SR)]
        if len(a) < SR * 0.3 or np.std(a) < 1e-4 or len(b) <= len(a):
            khong += 1; rows.append(f"{k:3d} {mmss(g['out_s'])} tiếng lặng / ngắn — không đo"); continue
        nfft = 1 << int(np.ceil(np.log2(len(a) + len(b))))
        cc = np.fft.irfft(np.fft.rfft(b, nfft) * np.conj(np.fft.rfft(a, nfft)), nfft)[:len(b) - len(a) + 1]
        lag = int(np.argmax(cc))
        peak = cc[lag] / (np.linalg.norm(a) * np.linalg.norm(b[lag:lag + len(a)]) + 1e-9)
        da = (max(0, int(s0 * SR)) + lag) / SR - (g["src_s"] + 0.03)
        if peak < 0.5:
            R.bad("TC-00", f"đoạn {k} @{mmss(g['out_s'])}: tiếng bản cắt KHÔNG khớp nguồn theo bản đồ (tương quan {peak:.2f}) → nghe")
            continue
        d = (dv - da) * 1000
        lech.append((k, g["out_s"], d, dv * 1000, da * 1000))
        rows.append(f"{k:3d} {mmss(g['out_s'])} hình {dv * 1000:+6.1f} ms · tiếng {da * 1000:+6.1f} ms → lệch {d:+6.1f} ms")
    (tam / "tc00_doan.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    if not lech:
        R.bad("TC-00", "KHÔNG đo được đoạn nào — soát bằng ảnh miệng"); return
    big = [x for x in lech if abs(x[2]) > 25]
    mid = [x for x in lech if 17 < abs(x[2]) <= 25]
    mx = max(lech, key=lambda x: abs(x[2]))
    for k, t, d, dv, da in big:
        R.bad("TC-00", f"đoạn {k} @{mmss(t)}: HÌNH LỆCH TIẾNG {d:+.0f} ms (dương = hình đi trước tiếng; hình {dv:+.0f}, tiếng {da:+.0f})")
    for k, t, d, dv, da in mid:
        R.sus("TC-00", f"đoạn {k} @{mmss(t)}: lệch {d:+.0f} ms (sát ngưỡng 1/2 khung) → xem ảnh miệng")
    if not big:
        R.ok("TC-00", f"đo {len(lech)}/{len(segs)} đoạn: hình–tiếng lệch tối đa {mx[2]:+.0f} ms (đoạn {mx[0]}, ngưỡng ±25 ms); "
                      f"{khong} đoạn không đo được (ngắn/tĩnh) → chi tiết {tam / 'tc00_doan.txt'}")
    if flip_err is not None:
        if flip_err < noflip_err * 0.5:
            R.ok("TC-10", f"lật gương đúng (sai khác {flip_err:.2f} so với {noflip_err:.2f} khi không lật)" if mirror else
                 f"không lật, đúng nguồn ({flip_err:.2f} vs {noflip_err:.2f})")
        else:
            R.bad("TC-10", f"lật gương SAI: khớp {'đã lật' if mirror else 'không lật'} {flip_err:.2f}, chiều ngược lại {noflip_err:.2f}")


def tc10_chau_cay(R, W, cut, mirror, tam):
    """26/11 luật chủ kênh: chậu cây PHẢI nguồn → lật, TRÁI → không lật ⇒ trên BẢN CẮT cây luôn ở bên TRÁI.
    cây bên phải bản cắt → !! TC-10 · cut.json lệch chau_cay.json → !! · nguồn có cây mà bản cắt không thấy → ?"""
    import chau_cay
    cc = json.loads((W / "chau_cay.json").read_text(encoding="utf-8")) if (W / "chau_cay.json").exists() else {}
    ket = chau_cay.do_video(cut)
    phia = chau_cay.quyet(ket)
    Path(tam).mkdir(parents=True, exist_ok=True)
    (Path(tam) / "tc10_chau_cay.txt").write_text(chau_cay.mo_ta(phia, ket) + "\n", encoding="utf-8")
    if cc.get("mirror") is not None and bool(cc["mirror"]) != mirror:
        R.bad("TC-10", f"cut.json mirror {str(mirror).lower()} ≠ quyết theo chậu cây {str(cc['mirror']).lower()} "
                       f"({cc.get('mo_ta', '')}; {cc.get('nguon_quyet')})")
    if phia == "phai":
        R.bad("TC-10", "bản cắt: CHẬU CÂY ở bên PHẢI — luật 26/11: sau lật cây phải nằm bên TRÁI (cây phải nguồn → lật, "
                       f"cây trái nguồn → không lật) · {chau_cay.mo_ta(phia, ket)}")
    elif phia == "trai":
        R.ok("TC-10", "chậu cây bên TRÁI bản cắt (đúng luật lật 26/11)")
    elif cc.get("phia_nguon") in ("trai", "phai"):
        R.sus("TC-10", f"nguồn có chậu cây ({cc['phia_nguon']}) nhưng bản cắt không thấy rõ → xem 1 khung: cây phải bên TRÁI")
    else:
        R.ok("TC-10", "không có chậu cây rõ (nguồn + bản cắt) — hướng lật theo câu trả lời chủ kênh"
                      + (f" (mirror {str(cc['mirror']).lower()})" if cc.get("mirror") is not None else ""))
    return phia


# ───────────── ảnh lưới ─────────────
def luoi(paths_rows, out, w=200):
    from PIL import Image
    rows = []
    for r in paths_rows:
        ims = [Image.open(p) for p in r]
        ims = [im.resize((w, int(w * im.height / im.width))) for im in ims]
        h = max(im.height for im in ims)
        row = Image.new("RGB", (w * len(ims) + 4 * (len(ims) - 1), h), "white")
        for i, im in enumerate(ims):
            row.paste(im, (i * (w + 4), 0))
        rows.append(row)
    W_ = max(r.width for r in rows)
    img = Image.new("RGB", (W_, sum(r.height for r in rows) + 4 * (len(rows) - 1)), "white")
    y = 0
    for r in rows:
        img.paste(r, (0, y)); y += r.height + 4
    img.save(out, quality=85)


def frames_at(f, times, outdir, tag, vf=""):
    outdir.mkdir(parents=True, exist_ok=True)
    ps = []
    for i, t in enumerate(times):
        p = outdir / f"{tag}_{i:03d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", str(f), "-frames:v", "1", "-vf",
                        (vf + "," if vf else "") + "scale=480:-2", str(p)], capture_output=True)
        ps.append(p)
    return [p for p in ps if p.exists()]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("W"); ap.add_argument("video"); ap.add_argument("--tam", required=True)
    ap.add_argument("--day-du", action="store_true"); ap.add_argument("--bo-nhan-giong", action="store_true",
                                                                      help="(bài thử) dùng lại isolate / repeats / large-v3 có sẵn trong --tam")
    a = ap.parse_args()
    W, V, tam = Path(a.W), Path(a.video), Path(a.tam)
    if (W / "_work").is_dir() and not (W / "cut.json").exists():   # nhận cả thư mục kết quả (17/11)
        W = W / "_work"
    xem_thu = (W / "xem_thu.txt").exists()                          # 17/11: cổng 1 soát trên bản xem thử 1080p
    chi_voice = (W / "chi_voice.txt").exists()                      # 17/11: chỉ có voice → không khẩu hình / ô mặt
    srt = (W / "dieu_phoi.json").exists() and json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")).get("sub") == "srt"   # 29/11: sub ra .srt, không in hình
    tam.mkdir(parents=True, exist_ok=True)
    T0 = time.time()
    R = Rep()
    cut = W / "cut_16x9_enh.mp4"
    segs = json.loads((W / "segments.json").read_text(encoding="utf-8"))
    segs = segs["segments"] if isinstance(segs, dict) else segs
    cj = json.loads((W / "cut.json").read_text(encoding="utf-8"))
    mirror = bool(cj.get("mirror", False))

    # 0. isolate NỀN (GPU) — nghe riêng từng đoạn trên NGUỒN theo bản đồ
    keep = tam / "keep_soat.json"
    keep.write_text(json.dumps([{"s": g["src_s"], "e": g["src_e"]} for g in segs]), encoding="utf-8")
    subprocess.run([PY, S / "ram.py", "cho"], capture_output=True)
    reuse = a.bo_nhan_giong and (tam / "seg_isolated.txt").exists()
    iso = None if reuse else subprocess.Popen([PY, S / "seg_qa.py", "isolate", V, W, "--keep", keep, "--out", tam],
                                              stdout=open(tam / "isolate.log", "w", encoding="utf-8"), stderr=subprocess.STDOUT)

    # 1. CPU song song: TC-00, TC-06, TC-10, lưới
    vi, ai, dur = probe(cut)
    vs, as_, _ = probe(V)
    src_pts = np.array([float(x) for x in run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                               "packet=pts_time", "-of", "csv=p=0", V]).stdout.split() if x], float)
    src_pts.sort()
    src_pts = src_pts[src_pts >= -1e-6]          # 17/11: gói pts < 0 (edit list MOV iPhone) không giải mã ra khung
    cut_a, src_a = pcm(cut), pcm(V)
    if chi_voice:
        R.ok("TC-00", "CHỈ CÓ VOICE (chi_voice.txt) — không có khẩu hình để so; TC-10 lật gương / TC-20 ô mặt không áp dụng")
    else:
        tc00(R, W, V, cut, segs, src_pts, cut_a, src_a, mirror, tam)

    # TC-06 âm lượng / độ dài
    e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", cut, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", e); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    I = float(I[-1]) if I else None; P = float(P[-1]) if P else None
    if I is None:
        R.bad("TC-06", "không đo được âm lượng")
    elif not (-15 <= I <= -13) or (P is not None and P > -1.0):
        R.bad("TC-06", f"âm lượng {I:.1f} LUFS, đỉnh {P} dBTP (cần −14 ±1, đỉnh ≤ −1)")
    else:
        R.ok("TC-06", f"{I:.1f} LUFS, đỉnh {P} dBTP")
    if int(ai.get("channels", 0)) != 2:
        R.bad("TC-06", f"tiếng {ai.get('channels')} kênh — phải stereo")
    nfr = int(vi.get("nb_read_packets", 0))
    adur = len(cut_a) / SR
    if abs(adur - nfr / FPS) > 1.0 / FPS:
        R.bad("TC-06", f"tiếng {adur:.3f}s ≠ hình {nfr / FPS:.3f}s ({nfr} khung)")
    else:
        R.ok("TC-06", f"hình {nfr} khung = tiếng {adur:.3f}s")
    voices = sorted(W.parent.glob("*_voice.wav"))
    if not voices:
        R.bad("TC-15", "chưa có <tên>_voice.wav")
    else:
        # 17/11: so với SỐ KHUNG / 30 (độ dài vỏ AAC có đệm khung 1024 mẫu → IMG_0166 57,700 vs 57,633 báo nhầm)
        vd, vdur = probe(voices[0])[2], nfr / FPS
        (R.ok if abs(vd - vdur) <= 0.05 else R.bad)("TC-15", f"voice {voices[0].name} {vd:.3f}s / hình {nfr} khung = {vdur:.3f}s")
    # TC-10 thông số
    keys = ("color_primaries", "color_transfer", "color_space") if xem_thu else \
        ("width", "height", "color_primaries", "color_transfer", "color_space")
    diff = [k for k in keys if vi.get(k) != vs.get(k)]
    if xem_thu and (int(vi.get("width", 0)), int(vi.get("height", 0))) != (1920, 1080):
        diff.append(f"bản xem thử {vi.get('width')}×{vi.get('height')} (cần 1920×1080)")
    (R.bad if diff else R.ok)("TC-10", ("khác nguồn: " + ", ".join(f"{k} {vi.get(k)}≠{vs.get(k)}" if k in keys else k for k in diff))
                              if diff else f"{vi.get('width')}×{vi.get('height')} {vi.get('r_frame_rate')} {vi.get('color_transfer')} "
                              + ("— BẢN XEM THỬ (4K + đúng nguồn do chot4k.py kiểm sau cổng 1)" if xem_thu else "= nguồn"))

    # TC-10 hướng lật theo CHẬU CÂY (26/11, Memory: nguồn có cây bên trái mà vẫn bị lật). Sau lật cây phải nằm bên TRÁI.
    dp = json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")) if (W / "dieu_phoi.json").exists() else {}
    if dp.get("loai", "A") == "A" and not chi_voice:
        tc10_chau_cay(R, W, cut, mirror, tam)

    # lưới: miệng ở ≥ 10 mối nối (8 khung −0,13…+0,13 s), giữa mỗi đoạn, ô mặt, cuối video
    xem = []
    fc = json.loads((W / "face_crop.json").read_text(encoding="utf-8")) if (W / "face_crop.json").exists() else None
    if fc:
        k4 = int(vi["width"]) / 1920
        crop = f"{int(fc['w'] * 0.6 * k4)}:{int(fc['h'] * 0.5 * k4)}:{int((fc['x'] + fc['w'] * 0.2) * k4)}:{int((fc['y'] + fc['h'] * 0.25) * k4)}"
    else:
        crop = "iw/3:ih/3:iw/3:ih/3"
    js = [g["out_s"] for g in segs[1:]]
    pick = [js[int(i)] for i in np.linspace(0, len(js) - 1, min(12, len(js)))] if js and not chi_voice else []
    rows = []
    for j, t in enumerate(pick):
        rows.append(frames_at(cut, [t + d / FPS for d in range(-4, 4)], tam / "khung", f"m{j}", vf=f"crop={crop}"))
    if rows:
        luoi(rows, tam / "luoi_mieng_moi_noi.jpg", w=150)
        xem.append(f"{tam / 'luoi_mieng_moi_noi.jpg'} — mỗi hàng 1 mối nối ({', '.join(mmss(t) for t in pick)}), 8 khung quanh mối: "
                   "miệng liền mạch, không giật / nhảy khẩu hình")
    mids = [] if chi_voice else [(g["out_s"] + g["out_e"]) / 2 for g in segs]
    ps = frames_at(cut, mids, tam / "khung", "d")
    for q in range(0, len(ps), 40):
        part = ps[q:q + 40]
        luoi([part[i:i + 8] for i in range(0, len(part), 8)], tam / f"luoi_giua_doan_{q // 40 + 1}.jpg", w=180)
        xem.append(f"{tam / f'luoi_giua_doan_{q // 40 + 1}.jpg'} — giữa đoạn {q}…{q + len(part) - 1} (8/hàng): cảnh lạ, zoom, lộ thư mục")
    ps = frames_at(cut, [dur - 3, dur - 2, dur - 1, dur - 0.2], tam / "khung", "cuoi")
    if ps:
        luoi([ps], tam / "luoi_cuoi.jpg", w=320); xem.append(f"{tam / 'luoi_cuoi.jpg'} — 3 s cuối (TC-12)")
    xt = W / "xem_thu_cong1.mp4"
    if xt.exists():
        xv = probe(xt)
        if int(xv[0].get("nb_read_packets", 0)) != nfr:
            R.bad("TC-20", f"xem_thu_cong1.mp4 {xv[0].get('nb_read_packets')} khung ≠ bản cắt {nfr}")
        ps = frames_at(xt, [dur * r for r in (0.15, 0.4, 0.65, 0.9)], tam / "khung", "o")
        luoi([ps], tam / "luoi_o_mat.jpg", w=400)
        kmh = (W / "dieu_phoi.json").exists() and json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")).get("khong_minh_hoa")
        if srt:
            xem.append(f"{tam / 'luoi_o_mat.jpg'} — " + ("MẶT TOÀN KHUNG (video KHÔNG minh họa = bản giao; sub ra .srt, không in hình)"
                       if kmh else "ô mặt (TC-20): đúng ô slot, không cụt cằm/đầu (sub ra .srt, không in hình)"))
        else:
            xem.append(f"{tam / 'luoi_o_mat.jpg'} — " + ("MẶT TOÀN KHUNG + sub (video KHÔNG minh họa = bản giao; TC-13): sub không che mặt"
                       if kmh else "ô mặt + sub (TC-20, TC-13): đúng ô slot, không cụt cằm/đầu, sub không che mặt"))
    else:
        R.bad("TC-20", "thiếu xem_thu_cong1.mp4")
    fm = W / "face.mp4"
    if fm.exists() and int(probe(fm)[0].get("nb_read_packets", 0)) != nfr:
        R.bad("TC-20", "face.mp4 khác số khung bản cắt")
    plan = W / "plan.json"
    if srt:   # 29/11: chế độ .srt — không có sub in hình để chụp; TC-13 không áp dụng; .srt phải có + khớp words_final
        fs = sorted(W.parent.glob("*_sub.srt"))
        if not fs:
            R.bad("TC-14", "chế độ sub .srt mà thiếu <tên>_sub.srt cạnh file giao (chang_b xuất)")
        elif fs[0].stat().st_mtime + 1 < (W / "words_final.json").stat().st_mtime:
            R.bad("TC-14", f"{fs[0].name} CŨ hơn words_final.json — chạy lại chang_b.py --tu phu_sub")
        else:
            R.ok("TC-13", f"sub .srt (không in hình) — {fs[0].name}; TC-13 không áp dụng")
    elif plan.exists():
        r = run([PY, S / "sm_overlay.py", "snap", cut, plan, "--at", f"0,{dur / 2:.1f},{dur - 1:.1f}", "-o", tam / "snap"])
        sn = sorted((tam / "snap").glob("*.jpg")) + sorted((tam / "snap").glob("*.png"))
        if sn:
            luoi([sn[:3]], tam / "luoi_sub.jpg", w=520)
            xem.append(f"{tam / 'luoi_sub.jpg'} — sub trên mặt toàn khung (0 s không tiêu đề, karaoke 2–3 chữ, không che mặt)")

    # 2. chờ isolate (GPU) rồi mới tới repeats / large-v3
    if iso:
        iso.wait()
    isotxt = (tam / "seg_isolated.txt").read_text(encoding="utf-8") if (tam / "seg_isolated.txt").exists() else ""
    if not isotxt:
        R.bad("TC-01", f"isolate không chạy được → {tam / 'isolate.log'}")
    # cờ "LẶP với đoạn trước?" của seg_qa (trùng bộ 3 chữ bất kỳ) báo quá nhiễu → cong1 tự dò lặp QUA MỐI NỐI: 2 chữ đầu đoạn (hoặc chữ cuối đoạn trước = chữ đầu đoạn sau)
    # sau nằm liền nhau trong 6 chữ cuối đoạn trước ("coi nó là ‖ nó là các…" — bài thử v1 2:00.6). Giữ cờ "LẶP trong đoạn",
    # "mẩu ngắn".
    # 17/11: phép dò dùng CHUNG với agent edit (kiem_tieng.py) — edit thấy trước đúng cái cổng 1 sẽ bắt
    from kiem_tieng import isolate_texts, lap_qua_moi, vat_lang, env_db, chu_ao, nhom_chu, thieu_dau_cau
    texts, flags = isolate_texts(isotxt)
    for k, fl in flags.items():
        keep = [f for f in fl if not f.startswith("LẶP với")]
        if keep and k < len(segs):
            R.sus("TC-01", f"đoạn {k} @{mmss(segs[k]['out_s'])} isolate {' · '.join(keep)}: {texts.get(k, '')[:120]}")
            R.nghe.append(segs[k]["out_s"])
    for k, t, a_, b_ in lap_qua_moi(texts, segs):
        R.sus("TC-01", f"đoạn {k - 1}→{k} @{mmss(t)} LẶP QUA MỐI NỐI: …{a_} ‖ {b_}…")
        R.nghe.append(t)
    subprocess.run([PY, S / "ram.py", "cho"], capture_output=True)
    if not (a.bo_nhan_giong and (tam / "repeats.txt").exists()):
        run([PY, S / "cut_qa.py", "repeats", W, "--video", cut, "--out", tam])
    for m in re.finditer(r"\?\? (\d+):([\d.]+)\s+\"([^\"]*)\" có tiếng ([\d.]+)s([^\n]*)\n\s+cả bài nghe : ([^\n]*)\n\s+nghe hẹp    : ([^\n]*)\n\s+nghe rộng   : ([^\n]*)",
                         (tam / "repeats.txt").read_text(encoding="utf-8") if (tam / "repeats.txt").exists() else ""):
        t = int(m[1]) * 60 + float(m[2])
        R.sus("TC-01", f"@{mmss(t)} \"{m[3]}\" kéo dài {m[4]}s{m[5]} · hẹp: {m[7][:70]} · rộng: {m[8][:70]}")
        R.nghe.append(t)
    lv3 = tam / "soat_lv3.json"
    if not a.bo_nhan_giong or not lv3.exists():
        subprocess.run([PY, S / "ram.py", "cho"], capture_output=True)
        run([PY, S / "sm_overlay.py", "transcribe", cut, "-o", lv3, "--model", "large-v3"])
    own = json.loads(lv3.read_text(encoding="utf-8"))["words"] if lv3.exists() else []
    if not own:
        R.bad("TC-14", "không tự nhận giọng được large-v3")
    else:
        cdb = env_db(cut)
        own, ao = chu_ao(own, cdb)                 # 17/11: bỏ chữ ảo trên quãng lặng (cụm ≥ 3 chữ / dài 0 s)
        for t, txt in nhom_chu(ao):
            R.ok("TC-14", f"bỏ chữ ẢO của bản tự nghe @{mmss(t)} (quãng lặng, không tính): {txt[:80]}")
        for t, w, L, q in vat_lang(own, cdb, segs):
            R.sus("TC-01", f"@{mmss(t)} chữ \"{w}\" dài {L:.2f}s vắt qua lặng {q:.2f}s gần mối — có thể 2 chữ lặp bị gộp")
            R.nghe.append(t)

    # 3. pauses với chữ của chính mình (ngưỡng cổng 1)
    pz = run([PY, S / "pauses.py", W, "--video", cut.name, "--words", lv3, "--out", tam, "--soat"]).stdout
    for line in pz.splitlines():
        m = re.match(r"(!!|\? ) (\d+):([\d.]+)\s+([\d.]+)s\s+(.{10}) (nguồn.*)", line)
        if m:
            t = int(m[2]) * 60 + float(m[3])
            (R.bad if m[1] == "!!" else R.sus)("TC-02", f"@{mmss(t)} lặng {m[4]}s {m[5].strip()} · {m[6].strip()[:110]}")
            R.nghe.append(t)
    # edges (mép cắt giữa tiếng) — dùng envelope nguồn làm bản đồ
    if (W / "envelope.npy").exists() and (W / "chunks.json").exists():
        ed = run([PY, S / "cut_qa.py", "edges", W]).stdout
        for line in ed.splitlines():
            if "!!" in line:
                R.sus("TC-03", line.strip()[3:150])
    # 4. TC-14 / TC-16 / TC-12 trên bản tự nhận giọng
    wf = json.loads((W / "words_final.json").read_text(encoding="utf-8"))["words"] if (W / "words_final.json").exists() else []
    if not wf:
        R.bad("TC-14", "thiếu words_final.json")
    if own and wf:
        import difflib
        A_, B_ = [norm(x["w"]) for x in own], [norm(x["w"]) for x in wf]
        sm = difflib.SequenceMatcher(None, A_, B_, autojunk=False)
        nd, lag = 0, []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                lag += [abs(own[i1 + q]["s"] - wf[j1 + q]["s"]) for q in range(i2 - i1)]
                continue
            nd += 1
            mine = " ".join(x["w"] for x in own[i1:i2]); sub = " ".join(x["w"] for x in wf[j1:j2])
            t = own[i1]["s"] if i1 < len(own) else wf[j1]["s"]
            if i2 - i1 >= 4 and j2 - j1 <= 1:
                R.bad("TC-14", f"@{mmss(t)} SUB THIẾU {i2 - i1} chữ: \"{mine[:90]}\"")
            elif max(i2 - i1, j2 - j1) >= 2 or op != "replace":
                R.sus("TC-14", f"@{mmss(t)} sub \"{sub[:50]}\" ≠ nghe \"{mine[:50]}\" → nghe, tự quyết bên nào đúng")
        late = sum(x > 0.4 for x in lag)
        m = thieu_dau_cau(wf)
        if m:
            R.bad("TC-14", "sub words_final.json " + m)
        R.ok("TC-14", f"{len(wf)} chữ sub / {len(own)} chữ tự nghe, {nd} chỗ khác; mốc lệch > 0,4 s: {late} chữ")
        # TC-16 từ đệm đầu câu
        starts, nxt = [], True
        for x in own:
            if nxt:
                starts.append((x["s"], norm(x["w"])))
            nxt = x["w"][-1:] in ".?!"
        for i in range(len(starts) - 2):
            if starts[i][1] in ("ok", "và", "thì", "rồi", "vậy") and starts[i][1] == starts[i + 1][1] == starts[i + 2][1]:
                R.bad("TC-16", f"@{mmss(starts[i][0])} 3 câu liền mở đầu bằng \"{starts[i][1]}\"")
        tail = dur - own[-1]["e"]
        (R.ok if 0.25 <= tail <= 1.2 else R.sus)("TC-12", f"chữ cuối hết @{mmss(own[-1]['e'])}, video còn {tail:.2f}s (≈ 0,5 s)")
    rs = isotxt.count("\n") + 1 if isotxt else 0

    # BÁO CÁO
    order = {"!!": 0, "? ": 1, "  ": 2}
    R.rows.sort(key=lambda r: (order[r[0]], r[1]))
    nb, ns = sum(r[0] == "!!" for r in R.rows), sum(r[0] == "? " for r in R.rows)
    lines = [f"# cong1.py — {W.parent.name}  ({time.time() - T0:.0f}s)", f"bản cắt {dur:.2f}s · {len(segs)} đoạn · isolate {rs} dòng",
             f"KẾT QUẢ ĐO: {nb} dòng !! · {ns} dòng ? (phải nghe/xem) · {sum(r[0] == '  ' for r in R.rows)} đạt", ""]
    lines += [f"{m} {tc}  {t}" for m, tc, t in R.rows]
    nghe = []
    for t in sorted(R.nghe):                         # gộp mốc cách nhau < 1,5 s (nhiều phép đo cùng chỉ 1 chỗ)
        if not nghe or t - 0.6 - nghe[-1] >= 1.5:
            nghe.append(round(t - 0.6, 1))
    lines += ["", "NGHE (mốc bản cắt − 0,6 s): python cut_qa.py try \"<cut_16x9_enh.mp4>\" " + ",".join(f"{t:.1f}" for t in nghe)]
    lines += ["", "XEM (bắt buộc, mọi ảnh):"] + [f"  {x}" for x in xem]
    lines += ["", "BẮT BUỘC TỰ LÀM: đọc toàn văn " + str(lv3.with_suffix(".txt")) + " như người xem (câu bỏ dở, nói lại, chính tả, tên riêng);"
              f" đọc từng dòng {tam / 'seg_isolated.txt'}; xem mọi ảnh ở trên; nghe mọi mốc ở trên."]
    (tam / "cong1_bao_cao.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    show = lines if a.day_du else [x for x in lines if not x.startswith("   ")]
    print("\n".join(show))
    print(f"→ {tam / 'cong1_bao_cao.md'}")
    sys.exit(1 if nb else 0)


if __name__ == "__main__":
    main()
