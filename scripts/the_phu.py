#!/usr/bin/env python3
r"""the_phu — THẺ PHỦ (chủ kênh 26/11, ký hiệu kịch bản `<( … )>`): MẶT GIỮ TOÀN KHUNG, KHÔNG thu nhỏ; thêm thẻ sticker 2D
BÊN PHẢI người, NGANG ĐỈNH ĐẦU (mẫu: giấy kem viền đậm, bóng chấm bi, băng dính, nhãn băng cam + hàng ô biểu tượng).
Không qua minh họa / chặng C: Remotion dựng thẻ trên nền TRONG SUỐT (entry riêng remotion/khuon/src/the) → phủ lên bản cắt
4K đã khóa; ngoài vùng thẻ điểm ảnh giữ nguyên, tiếng chép nguyên.

  python the_phu.py tao    <W>                 # gióng kịch bản (kich_ban.py gioi) → đoạn THE → chữ khóa → dò mặt → the_phu.json
  python the_phu.py render <W>                 # mỗi đoạn → _the/<id>.mov (ProRes 4444 alpha, 4K = --scale 2)
  python the_phu.py ghep   <W> <vào> <ra>      # phủ các .mov lên <vào> theo SỐ KHUNG → <ra> + tự kiểm + the_luoi.jpg
  python the_phu.py tat_ca <W> <vào> <ra>      # cả 3 bước (dieu_phoi sau_cong1 gọi, trước khi phủ sub)

Chữ khóa → ô biểu tượng (lấy lần nói CUỐI của mỗi loại trong đoạn — "thông tin mình chia sẻ" trước lời kêu gọi không tính):
  like · subscribe / sub / đăng ký · chia sẻ / share · chuông / thông báo · bình luận / comment.
Tiêu đề thẻ: gợi ý `{ … }` sau câu trong kịch bản (trường y) → không có: "Ủng hộ mình nhé" (khi có ô) → không ô, không gợi
ý → `!!` (hỏi chủ kênh tiêu đề).
Kiểm (mã 1 khi lỗi): số khung ra = vào · thẻ KHÔNG chạm vùng mặt + tóc (dò mặt trên chính bản cắt) · ngoài vùng thẻ sai khác
trung bình < 0,8 mức xám (mặt / nền không đổi) · trong vùng thẻ giữa đoạn thẻ có hiện (sai khác > 8).
"""
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np

S = Path(__file__).resolve().parent
sys.path.insert(0, str(S))
import colorkeep as ck  # noqa: E402

KHUON = S.parent / "remotion" / "khuon"
CHROME = Path("D:/Projects/Claude-Remotion-YouTube/tools/chrome/chrome-headless-shell-win64/chrome-headless-shell.exe")
FPS = 30
LEAD = 4                       # ô hiện sớm hơn chữ 4 khung (như minh họa — timing.ts LEAD)
PW, PH_TILE, PH_TITLE = 470, 214, 104   # khớp TheDan.tsx
LE_PHAI = 48
KHOA = [  # (loại, nhãn, mẫu chữ đã chuẩn hóa — so trên chuỗi chữ cách nhau 1 dấu cách)
    ("like", "Like", [r"\blike\b", r"\blai\b"]),
    ("sub", "Đăng ký", [r"\bsubscribe\b", r"\bsubcribe\b", r"\bsub\b", r"\bđăng ký\b", r"\bđăng kí\b"]),
    ("share", "Chia sẻ", [r"\bchia sẻ\b", r"\bshare\b"]),
    ("bell", "Thông báo", [r"\bchuông\b", r"\bthông báo\b"]),
    ("comment", "Bình luận", [r"\bbình luận\b", r"\bcomment\b"]),
]


def tu_W(p):
    p = Path(p)
    return p / "_work" if (p / "_work").is_dir() and not (p / "cut.json").exists() else p


def nfc(s):
    return unicodedata.normalize("NFC", s).lower()


def tmp_dir(W):
    t = os.environ.get("TMP") or os.environ.get("TEMP") or ""
    d = Path(t) / "the_phu" if t and not t.upper().startswith("C:") else W / "_the" / "_tmp"
    d.mkdir(parents=True, exist_ok=True)
    return d


# ───────────── tao ─────────────
def tu_khoa(ws):
    """ws: chữ trong đoạn [{w,s,e}] → ô [{k,label,t}] theo thứ tự thời gian (lần nói CUỐI của mỗi loại)."""
    toks, vt = [], []          # chuỗi chữ + vị trí ký tự đầu của từng chữ
    pos = 0
    for w in ws:
        t = re.sub(r"[^\w]+", "", nfc(w["w"]))
        vt.append(pos); toks.append(t); pos += len(t) + 1
    chuoi = " ".join(toks)
    out = []
    for k, label, mau in KHOA:
        last = None
        for m in mau:
            for mm in re.finditer(m, chuoi):
                if last is None or mm.start() > last:
                    last = mm.start()
        if last is not None:
            i = max(j for j, p in enumerate(vt) if p <= last)
            out.append({"k": k, "label": label, "t": ws[i]["s"]})
    return sorted(out, key=lambda x: x["t"])


def do_mat(video, t0, t1):
    """Dò mặt (haar, 960 px) trên chính bản cắt trong [t0, t1] → hộp mặt trung vị (hệ 1920×1080) hoặc None."""
    import cv2
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    hops = []
    t = t0 + 0.2
    while t < t1:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
                              "-vf", "scale=960:540", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        if len(raw) == 960 * 540:
            g = np.frombuffer(raw, np.uint8).reshape(540, 960)
            f = cas.detectMultiScale(g, 1.1, 6, minSize=(60, 60))
            if len(f):
                x, y, w, h = max(f, key=lambda r: r[2] * r[3])
                hops.append((x * 2, y * 2, w * 2, h * 2))
        t += 0.5
    if not hops:
        return None, 0
    a = np.median(np.array(hops, float), axis=0)
    return [float(v) for v in a], len(hops)


def vung_mat(m):
    """Vùng cấm quanh mặt (tóc trên đầu, tai) — hệ 1920×1080."""
    fx, fy, fw, fh = m
    return [fx - 0.22 * fw, fy - 0.55 * fh, fx + 1.22 * fw, fy + 1.3 * fh]


def dat_the(m, co_tile):
    """→ (props x, y, s, hộp thẻ thấy được) hoặc lỗi. Thẻ sát lề phải, đỉnh thẻ quanh đỉnh đầu."""
    ph = PH_TILE if co_tile else PH_TITLE
    cam = vung_mat(m)
    x_min = cam[2] + 24
    s = min(1.0, (1920 - LE_PHAI - x_min) / PW)
    if s < 0.7:
        return None, f"bên phải mặt chỉ còn {1920 - LE_PHAI - x_min:.0f} px (< {0.7 * PW:.0f}) — không đặt được thẻ không chạm mặt"
    dinh_dau = m[1] - 0.42 * m[3]
    y = max(36.0, dinh_dau - 0.3 * ph * s)
    x = 1920 - LE_PHAI - PW                     # khung gốc; transformOrigin góc trên PHẢI → thu về phía phải
    hop = [1920 - LE_PHAI - PW * s - 14, y - 22, 1920 - LE_PHAI + 14, y + ph * s + 16]   # + băng dính, bóng, nghiêng
    return {"x": x, "y": round(y, 1), "s": round(s, 3), "hop": [round(v) for v in hop]}, None


def tao(W):
    import kich_ban
    if not (W / "kich_ban.json").exists():
        sys.exit("!! thiếu kich_ban.json (nạp kịch bản có <( … )> bằng dieu_phoi.py kich_ban trước)")
    kich_ban.gioi(W)
    runs = json.loads((W / "doan_kich_ban.json").read_text(encoding="utf-8"))
    cau = json.loads((W / "kich_ban.json").read_text(encoding="utf-8"))["cau"]
    ws = json.loads((W / "words_final.json").read_text(encoding="utf-8"))["words"]
    nen = W / "cut_16x9_enh.mp4"
    tong = nframes(nen)
    out, loi = [], []
    for r in runs:
        if r["loai"] != "THE":
            continue
        f0, f1 = round(r["s"] * FPS) - LEAD, round(r["e"] * FPS) + 8
        f0, f1 = max(0, f0), min(f1, tong) if tong > 0 else f1
        chu = [w for w in ws if w["s"] >= r["s"] - 0.01 and w["e"] <= r["e"] + 0.01]
        tiles = tu_khoa(chu)
        ids = r.get("cau") or []
        y_hint = next((c.get("y") for c in cau if c["i"] in ids and c.get("y")), None)
        title = y_hint or ("Ủng hộ mình nhé" if tiles else None)
        tag = f"{kich_ban.mmss(r['s'])}–{kich_ban.mmss(r['e'])}"
        if not title:
            loi.append(f"!! THẺ {tag}: không có chữ khóa (like / subscribe / chia sẻ…) và không có gợi ý {{ … }} — hỏi chủ kênh tiêu đề thẻ")
            continue
        m, n = do_mat(nen, r["s"], r["e"])
        if m is None:
            loi.append(f"!! THẺ {tag}: không dò được mặt trên bản cắt — không biết đỉnh đầu ở đâu")
            continue
        pos, e = dat_the(m, bool(tiles))
        if e:
            loi.append(f"!! THẺ {tag}: {e}")
            continue
        out.append({"id": f"the{len(out) + 1}", "f0": f0, "f1": f1, "s_cut": r["s"], "e_cut": r["e"], "text": r["text"],
                    "mat": [round(v) for v in m], "mat_lan_do": n, "hop": pos.pop("hop"),
                    "props": {"dur": f1 - f0, **pos, "title": title,
                              "tiles": [{"k": t["k"], "label": t["label"], "f": max(0, round(t["t"] * FPS) - f0 - LEAD)} for t in tiles]}})
        print(f"THẺ {out[-1]['id']} {tag} \"{title}\" · ô: {', '.join(t['label'] for t in tiles) or 'không'} · "
              f"mặt {[round(v) for v in m]} ({n} lần dò) → thẻ x {out[-1]['hop'][0]}–{out[-1]['hop'][2]}, y {out[-1]['hop'][1]}–{out[-1]['hop'][3]}")
    for x in loi:
        print(x)
    if not out and not loi:
        loi.append("!! kịch bản không có đoạn THẺ <( … )> nào")
        print(loi[-1])
    (W / "the_phu.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if loi else 0


# ───────────── render ─────────────
def nframes(v):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", str(v)], capture_output=True, text=True).stdout.strip()
    return int(o) if o.isdigit() else -1


def render(W):
    the = json.loads((W / "the_phu.json").read_text(encoding="utf-8"))
    if not (KHUON / "node_modules").is_dir():
        sys.exit(f"!! khuôn Remotion chưa cài node_modules: {KHUON}")
    od = W / "_the"
    od.mkdir(exist_ok=True)
    npx = "npx.cmd" if os.name == "nt" else "npx"
    bad = 0
    for t in the:
        pj = tmp_dir(W) / f"{t['id']}_props.json"
        pj.write_text(json.dumps(t["props"], ensure_ascii=False), encoding="utf-8")
        out, part = od / f"{t['id']}.mov", od / f".{t['id']}.part.mov"
        cmd = [npx, "remotion", "render", "src/the/index.ts", "TheDan", str(part), f"--props={pj}",
               f"--public-dir={KHUON / 'assets'}", "--codec=prores", "--prores-profile=4444",
               "--pixel-format=yuva444p10le", "--image-format=png", "--scale=2", "--muted", "--gl=angle", "--log=error"]
        if CHROME.exists():
            cmd.append(f"--browser-executable={CHROME}")
        for lan in range(2):
            r = subprocess.run(cmd, cwd=KHUON, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0 and part.exists():
                os.replace(part, out)
                break
            print(f"  ! {t['id']} render lỗi lần {lan + 1}: " + " | ".join(
                l for l in (r.stdout + r.stderr).splitlines() if l.strip() and not l.strip().startswith("at "))[:400])
        n = nframes(out) if out.exists() else -1
        ok = n == t["f1"] - t["f0"]
        bad += not ok
        print(f"{'OK' if ok else '!!'} {t['id']}.mov {n} / {t['f1'] - t['f0']} khung")
    return 1 if bad else 0


# ───────────── ghep ─────────────
def gray_at(video, f, crop=None):
    vf = "scale=960:540" + (f",crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}" if crop else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"select=eq(n\\,{f}),{vf}", "-fps_mode", "passthrough",
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    w, h = (crop[2], crop[3]) if crop else (960, 540)
    return np.frombuffer(raw, np.uint8)[: w * h].reshape(h, w).astype(np.float32) if len(raw) >= w * h else None


def ghep(W, vao, ra):
    the = json.loads((W / "the_phu.json").read_text(encoding="utf-8"))
    vao, ra = Path(vao), Path(ra)
    i = ck.info(vao)
    sx = i["w"] / 1920
    inputs, fc = ["-i", str(vao)], []
    m, rg = ck.matrix(i), "full" if i["range"] == "pc" else "limited"
    af = "yuva420p10le" if (i["deep"] or i["hdr"]) else "yuva420p"
    cur = "0:v"
    for k, t in enumerate(the, 1):
        mov = W / "_the" / f"{t['id']}.mov"
        if not mov.exists():
            sys.exit(f"!! thiếu {mov} — chạy the_phu.py render trước")
        inputs += ["-i", str(mov)]
        fc.append(f"[{k}:v]scale={i['w']}:{i['h']}:out_color_matrix={m}:out_range={rg},format={af},"
                  f"setpts=PTS-STARTPTS+{t['f0']}/({FPS}*TB)[t{k}]")
        fc.append(f"[{cur}][t{k}]overlay=enable='between(n,{t['f0']},{t['f1'] - 1})':eof_action=pass:format=auto[v{k}]")
        cur = f"v{k}"
    if i["hdr"]:
        print("?  nguồn HDR — màu thẻ dựng cho SDR, xem lại thẻ trên màn hình HDR")
    _, enc = ck.encoder(i)
    fcf = tmp_dir(W) / "the_fc.txt"
    fcf.write_text(";\n".join(fc), encoding="utf-8")
    ra.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-/filter_complex", str(fcf), "-map", f"[{cur}]", "-map", "0:a",
                    *enc, "-r", str(FPS), "-c:a", "copy", "-movflags", "+faststart", str(ra)], check=True)
    return kiem(W, vao, ra, the, sx)


def kiem(W, vao, ra, the, sx):
    bad = 0
    na, nb = nframes(vao), nframes(ra)
    if na != nb:
        bad += 1
        print(f"!! số khung ra {nb} ≠ vào {na}")
    else:
        print(f"số khung ra = vào: {nb} OK")
    hops = []
    for t in the:
        h = [max(0, round(v / 2)) for v in t["hop"]]          # hệ 960×540
        h = [h[0], h[1], min(960, h[2]) - h[0], min(540, h[3]) - h[1]]
        hops.append(h)
        # thẻ không chạm vùng mặt (dò lại mặt trên bản RA ở giữa đoạn)
        m, _ = do_mat(ra, t["s_cut"], t["e_cut"])
        if m:
            c = vung_mat(m)
            if not (t["hop"][0] >= c[2] or t["hop"][2] <= c[0] or t["hop"][1] >= c[3] or t["hop"][3] <= c[1]):
                bad += 1
                print(f"!! {t['id']}: thẻ {t['hop']} chạm vùng mặt + tóc {[round(v) for v in c]}")
    # ngoài vùng thẻ: điểm ảnh không đổi · trong vùng thẻ: thẻ có hiện
    for t, h in zip(the, hops):
        for f in (t["f0"] + 20, (t["f0"] + t["f1"]) // 2, t["f1"] - 14):
            a, b = gray_at(vao, f), gray_at(ra, f)
            if a is None or b is None:
                bad += 1
                print(f"!! {t['id']} khung {f}: không lấy được khung để so (ffmpeg) — chưa kiểm được thẻ")
                continue
            mk = np.ones_like(a, bool)
            mk[h[1]:h[1] + h[3], h[0]:h[0] + h[2]] = False
            ngoai = float(np.abs(a - b)[mk].mean())
            trong = float(np.abs(a - b)[~mk].mean())
            if ngoai >= 0.8:
                bad += 1
                print(f"!! {t['id']} khung {f}: ngoài vùng thẻ sai khác {ngoai:.2f} (≥ 0,8) — mặt / nền bị đổi")
            if f == (t["f0"] + t["f1"]) // 2 and trong <= 8:
                bad += 1
                print(f"!! {t['id']} khung {f}: trong vùng thẻ gần như không đổi ({trong:.1f}) — thẻ không hiện")
            print(f"   {t['id']} khung {f}: ngoài thẻ {ngoai:.2f} · trong thẻ {trong:.1f}")
    luoi(W, ra, the)
    print("the_phu kiem: " + ("OK" if not bad else f"{bad} lỗi"))
    return 1 if bad else 0


def luoi(W, ra, the):
    """Lưới xem nhanh cho chủ kênh: mỗi thẻ 3 khung (vào · ô cuối hiện · giữa ra) → <W>/the_luoi.jpg."""
    fs = []
    for t in the:
        last = max([x["f"] for x in t["props"]["tiles"]] or [0]) + t["f0"] + 18
        fs += [t["f0"] + 12, min(last, t["f1"] - 12), t["f1"] - 12]
    if not fs:
        return
    sel = "+".join(f"eq(n\\,{f})" for f in fs)
    cols = 3
    rows = (len(fs) + cols - 1) // cols
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ra), "-vf",
                    f"select='{sel}',scale=960:-2,tile={cols}x{rows}:padding=6", "-fps_mode", "passthrough", "-frames:v", "1",
                    str(W / "the_luoi.jpg")], check=False)
    print(f"lưới thẻ: {W / 'the_luoi.jpg'}" if (W / "the_luoi.jpg").exists() else "!! không tạo được lưới thẻ")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a or a[0] not in ("tao", "render", "ghep", "tat_ca") or len(a) < 2:
        sys.exit(__doc__)
    W = tu_W(a[1])
    if a[0] == "tao":
        sys.exit(tao(W))
    if a[0] == "render":
        sys.exit(render(W))
    if len(a) < 4:
        sys.exit(__doc__)
    if a[0] == "ghep":
        sys.exit(ghep(W, a[2], a[3]))
    rc = tao(W) or render(W) or ghep(W, a[2], a[3])
    sys.exit(rc)


if __name__ == "__main__":
    main()
