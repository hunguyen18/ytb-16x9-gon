#!/usr/bin/env python3
r"""nhan_capcut — NHẬN BẢN CẮT CAPCUT CỦA CHỦ KÊNH làm chuẩn (02/12). Chủ kênh cắt trên bản xem thử 1080p (có thể ghép thêm khúc
từ bản xem thử của CẢNH KHÁC) → máy DÒ KHỚP TIẾNG từng khúc với mọi bản xem thử của tuần → quy ra mốc trên VIDEO NGUỒN của cảnh
đó (segments.json) → DỰNG LẠI 4K TỪ NGUỒN (không dùng hình CapCut: dính ô mặt xem thử, nén lại). Ô mặt / chữ / màu CapCut bỏ.

    python nhan_capcut.py <tuần> <NN> [--file "<bản capcut>"] [--noi <mốc cut>:<giây>]… [--lech <a>-<b>:<giây>]… [--thu]

  mặc định file = 3_ban_cat\#NN cut.mp4 | #NN.mp4 | NN_capcut.mp4
  --noi t:g    : khúc có MÉP CUỐI gần mốc t (giây trên bản CapCut) kéo dài thêm g giây ở nguồn (vd chữ cuối bị cụt "…disclo|sure")
  --lech a-b:g : trên NGUỒN (giây nguồn của cảnh) quãng [a, b] HÌNH lệch tiếng g giây → lấy hình ở (t + g) (sửa khẩu hình)
  --thu        : chỉ in bảng khúc ↔ nguồn, không dựng
Ra <tuần>\_may\NN\_work\: capcut_edl.json (khúc → nguồn) · cut_16x9.mp4 (4K từ nguồn) · capcut.json (dấu cho dieu_phoi: bỏ chot4k)
→ sau đó: chang_b.py <W> --tu enhance (chuẩn âm, sub, ô mặt, voice) → sau_edit → duyet.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

SR, HOP = 8000, 80           # đường bao 10 ms
WIN, BUOC = 150, 50          # cửa sổ dò 1,5 s, bước 0,5 s


def am(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                       capture_output=True).stdout
    x = np.frombuffer(b, np.int16).astype(np.float32)
    n = len(x) // HOP
    return np.log(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1)


def ncc(win, ref):
    """tương quan chuẩn hóa trượt của win (L) trên ref → mảng điểm theo độ dời."""
    L = len(win)
    if len(ref) < L:
        return np.zeros(1)
    w = (win - win.mean()) / (win.std() + 1e-6)
    c = np.correlate(ref, w, "valid")
    cs, cs2 = np.cumsum(np.r_[0, ref]), np.cumsum(np.r_[0, ref ** 2])
    s, s2 = cs[L:] - cs[:-L], cs2[L:] - cs2[:-L]
    sd = np.sqrt(np.maximum(s2 / L - (s / L) ** 2, 1e-6))
    return c / (L * sd)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    T, NN = Path(sys.argv[1]), f"{int(sys.argv[2]):02d}"
    args = sys.argv[3:]
    lay = lambda k: [args[i + 1] for i, x in enumerate(args) if x == k]
    if lay("--file"):
        cap = Path(lay("--file")[0])
    else:
        c = [x for x in (T / "3_ban_cat").iterdir() if re.match(rf"^#0*{int(NN)}(\D|$)", x.stem) or x.stem == f"{NN}_capcut"]
        if not c:
            sys.exit(f"!! không thấy bản CapCut của cảnh {NN} trong 3_ban_cat")
        cap = c[0]
    # tham chiếu: bản xem thử (timeline bản cắt) + segments.json + nguồn của MỌI cảnh trong tuần
    refs = []
    for W in sorted((T / "_may").glob("[0-9][0-9]/_work")):
        st = json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")) if (W / "dieu_phoi.json").exists() else {}
        xt = W / "xem_thu_cong1.mp4"
        if xt.exists() and (W / "segments.json").exists() and st.get("video"):
            refs.append({"canh": W.parent.name, "xt": xt, "segs": json.loads((W / "segments.json").read_text(encoding="utf-8")),
                         "nguon": st["video"], "env": am(xt)})
    if not refs:
        sys.exit("!! không có bản xem thử nào trong _may\\NN\\_work")
    e = am(cap)
    n = len(e)
    # 1) mỗi cửa sổ → (tham chiếu, độ dời) khớp nhất
    pick = []
    for i in range(0, max(1, n - WIN + 1), BUOC):
        w = e[i:i + WIN]
        if w.std() < 0.15:                          # cửa sổ gần như im lặng → không dò được, bỏ qua
            pick.append(None); continue
        best = (0, None, 0)
        for k, r in enumerate(refs):
            s = ncc(w, r["env"])
            j = int(np.argmax(s))
            if s[j] > best[0]:
                best = (float(s[j]), k, j - i)
        pick.append(best if best[0] >= 0.75 else None)
    # 2) gom cửa sổ liên tiếp cùng (tham chiếu, độ dời ±3 khung) thành khúc
    runs = []
    for wi, p in enumerate(pick):
        if p is None:
            continue
        i0 = wi * BUOC
        if runs and runs[-1]["k"] == p[1] and abs(runs[-1]["off"] - p[2]) <= 3 and i0 <= runs[-1]["b"] + BUOC:
            runs[-1]["b"] = i0 + WIN
        else:
            runs.append({"k": p[1], "off": p[2], "a": i0, "b": i0 + WIN})
    if not runs:
        sys.exit("!! không khớp được khúc nào với các bản xem thử")
    # 2b) (02/12, chạy thử cảnh 02) khúc chỉ 1–2 cửa sổ (< 2,5 s) nằm GIỮA 2 khúc dài = khớp nhầm (tiếng giống ở cảnh khác) → bỏ,
    #     rồi gộp lại 2 khúc kề nhau cùng tham chiếu + cùng độ dời. Khúc ngắn ở ĐẦU / CUỐI vẫn giữ (có thể là chèn thật).
    NGAN = WIN + 2 * BUOC
    if len(runs) > 2:
        runs = [r for i, r in enumerate(runs) if not (0 < i < len(runs) - 1 and r["b"] - r["a"] < NGAN)]
    gop = []
    for r in runs:
        if gop and gop[-1]["k"] == r["k"] and abs(gop[-1]["off"] - r["off"]) <= 3:
            gop[-1]["b"] = max(gop[-1]["b"], r["b"])
        else:
            gop.append(dict(r))
    runs = gop
    # 3) mép giữa 2 khúc: chọn khung chuyển có sai lệch tích lũy nhỏ nhất (chính xác ~10 ms)
    runs[0]["a"], runs[-1]["b"] = 0, n
    for r0, r1 in zip(runs, runs[1:]):
        lo, hi = max(r0["a"], r1["a"] - WIN), min(r1["b"], r0["b"] + WIN, n)
        lo, hi = min(lo, r1["a"]), max(hi, r0["b"])
        hi = min(hi, n)
        e0 = refs[r0["k"]]["env"]; e1 = refs[r1["k"]]["env"]
        def err(env, off, t):
            j = t + off
            return abs(e[t] - env[j]) if 0 <= j < len(env) else 3.0
        best, bt = None, r1["a"]
        acc0 = np.cumsum([err(e0, r0["off"], t) for t in range(lo, hi)])
        acc1 = np.cumsum([err(e1, r1["off"], t) for t in range(lo, hi)][::-1])[::-1]
        for t in range(lo, hi):
            v = (acc0[t - lo - 1] if t > lo else 0) + acc1[t - lo]
            if best is None or v < best:
                best, bt = v, t
        bt = min(max(bt, r0["a"] + 1), r1["b"] - 1)   # giữ thứ tự: không khúc nào dài âm
        r0["b"], r1["a"] = bt, bt
    # 4) quy khúc (giây bản xem thử của cảnh k) → giây NGUỒN qua segments.json
    edl, bang = [], []
    for r in runs:
        ref = refs[r["k"]]
        a, b = (r["a"] + r["off"]) * HOP / SR, (r["b"] + r["off"]) * HOP / SR
        bang.append(f"  CapCut {r['a'] / 100:7.2f}–{r['b'] / 100:7.2f}s ← xem thử cảnh {ref['canh']} {a:7.2f}–{b:7.2f}s")
        for sg in ref["segs"]:
            x0, x1 = max(a, sg["out_s"]), min(b, sg["out_e"])
            if x1 - x0 > 0.02:
                edl.append({"nguon": ref["nguon"], "canh_goc": ref["canh"], "s": round(sg["src_s"] + x0 - sg["out_s"], 3),
                            "e": round(sg["src_s"] + x1 - sg["out_s"], 3), "cap_s": round(r["a"] / 100 + x0 - a, 3)})
    hut = sum(1 for p in pick if p is None and True)
    for spec in lay("--noi"):                       # kéo dài mép cuối khúc gần mốc t thêm g giây
        t, g = (float(x) for x in spec.split(":"))
        k = min(range(len(edl)), key=lambda i: abs(edl[i]["cap_s"] + edl[i]["e"] - edl[i]["s"] - t))
        edl[k]["e"] = round(edl[k]["e"] + g, 3)
        bang.append(f"  --noi: khúc {k} kéo mép cuối +{g}s (nguồn → {edl[k]['e']})")
    lech = []
    for spec in lay("--lech"):
        ab, g = spec.rsplit(":", 1)
        a, b = (float(x) for x in ab.split("-"))
        lech.append((a, b, float(g)))
    for p in edl:
        p["lech_hinh"] = next((g for a, b, g in lech if a <= p["s"] < b), 0.0)
    W = T / "_may" / NN / "_work"
    (W / "capcut_edl.json").write_text(json.dumps({"capcut": str(cap), "edl": edl}, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
    print(f"bản CapCut: {cap.name} ({n / 100:.1f}s) → {len(runs)} khúc khớp, {len(edl)} mảnh nguồn"
          + (f" · {hut} cửa sổ im lặng / không khớp (bình thường ở chỗ lặng)" if hut else ""))
    print("\n".join(bang))
    tong = sum(p["e"] - p["s"] for p in edl)
    if abs(tong - n / 100) > 0.5:
        print(f"?  tổng nguồn {tong:.2f}s ≠ CapCut {n / 100:.2f}s (lệch {tong - n / 100:+.2f}s — có khúc không khớp)")
    if "--thu" in args:
        return
    dung(W, edl)


def dung(W, edl):
    """dựng 4K từ nguồn theo EDL → <W>/cut_16x9.mp4 (+ segments.json mới, capcut.json)."""
    srcs = sorted({p["nguon"] for p in edl})
    v0 = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height,pix_fmt,color_transfer,color_primaries,color_space", "-of", "json",
                                    srcs[0]], capture_output=True, text=True).stdout)["streams"][0]
    Wd, Hd = max(3840, v0["width"]), max(2160, v0["height"])
    Wd, Hd = (3840, 2160) if v0["width"] < 3840 else (v0["width"], v0["height"])
    fc, cat = [], ""
    for i, p in enumerate(edl):
        k = srcs.index(p["nguon"])
        vs, ve = p["s"] + p["lech_hinh"], p["e"] + p["lech_hinh"]
        d = p["e"] - p["s"]
        fc.append(f"[{k}:v]trim=start={vs:.3f}:end={ve:.3f},setpts=PTS-STARTPTS,fps=30,scale={Wd}:{Hd}:force_original_aspect_ratio="
                  f"decrease,pad={Wd}:{Hd}:(ow-iw)/2:(oh-ih)/2,setsar=1,format={v0.get('pix_fmt', 'yuv420p')}[v{i}]")
        fc.append(f"[{k}:a]atrim=start={p['s']:.3f}:end={p['e']:.3f},asetpts=PTS-STARTPTS,aresample=48000,"
                  f"afade=t=in:d=0.012,afade=t=out:st={max(0, d - 0.012):.3f}:d=0.012[a{i}]")
        cat += f"[v{i}][a{i}]"
    fc.append(f"{cat}concat=n={len(edl)}:v=1:a=1[v][a]")
    (W / "capcut_fc.txt").write_text(";\n".join(fc), encoding="utf-8")
    tags = [x for kk, o in (("color_transfer", "-color_trc"), ("color_primaries", "-color_primaries"),
                            ("color_space", "-colorspace")) if v0.get(kk) for x in (o, v0[kk])]
    ins = [x for s in srcs for x in ("-i", s)]
    out = W / "cut_16x9.mp4"
    base = ["ffmpeg", "-v", "error", "-y", *ins, "-/filter_complex", str(W / "capcut_fc.txt"), "-map", "[v]", "-map", "[a]"]
    r = subprocess.run(base + ["-c:v", "hevc_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "16", "-b:v", "0", "-tag:v", "hvc1",
                               *tags, "-c:a", "pcm_s16le", str(out)], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    if r.returncode:
        r = subprocess.run(base + ["-c:v", "libx265", "-crf", "14", "-preset", "fast", "-tag:v", "hvc1", *tags,
                                   "-c:a", "pcm_s16le", str(out)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit("!! dựng 4K lỗi:\n" + r.stderr[-800:])
    segs, t = [], 0.0
    for p in edl:
        d = p["e"] - p["s"]
        segs.append({"out_s": round(t, 3), "out_e": round(t + d, 3), "src_s": p["s"], "src_e": p["e"], "zoom": 1.0,
                     "nguon": p["nguon"]})
        t += d
    (W / "segments.json").write_text(json.dumps(segs, indent=1, ensure_ascii=False), encoding="utf-8")
    (W / "capcut.json").write_text(json.dumps({"dung_4k": str(out), "dai": round(t, 3)}, ensure_ascii=False), encoding="utf-8")
    (W / "xem_thu.txt").unlink(missing_ok=True)
    print(f"DỰNG 4K TỪ NGUỒN OK → {out} ({t:.1f}s, {len(edl)} mảnh) · tiếp: chang_b.py \"{W}\" --tu enhance")


if __name__ == "__main__":
    main()
