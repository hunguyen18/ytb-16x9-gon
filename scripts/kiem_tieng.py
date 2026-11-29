#!/usr/bin/env python3
"""kiem_tieng — BỘ ĐO TIẾNG DÙNG CHUNG cho agent edit (vòng chỉ-tiếng, TRƯỚC mọi render hình) và cổng 1 (cong1.py import
đúng các hàm này). Chủ kênh chốt 17/11: cái gì cổng 1 bắt được thì agent edit phải thấy TRƯỚC — v3 lọt "ở ‖ ở", "nó ‖ nó"
vì bộ dò lặp qua mối chỉ có ở cổng 1, phải render 4K lần 3 + soát cổng 1 lần 2.

  python kiem_tieng.py <W> [--quanh t1,t2,…] [--isolate --video <video gốc>] [--day-du]

Chạy trên bản CHỈ-TIẾNG (`cut_edit.py render … --preview --audio-only` + `subs.py nghe`). In gọn: dòng !! / ? + tổng kết.
  1. pauses.py (ngưỡng của agent edit, chặt hơn cổng 1) — chữ large-v3 còn khớp mã cắt; dấu câu theo nguồn (dau_cau, 9a).
     1b. (9b, 18/11) MỖI dòng "? GIỮA CÂU" → 1 mục phải quyết trong <W>/xu_ly_cho_ngat.json (khóa theo mốc NGUỒN, giữ
     quyết định qua các vòng; lệnh `ranges.py cut … --tight` + lệnh nghe cách ly dựng sẵn) — dieu_phoi sau_edit kiểm.
  2. LẶP QUA MỐI NỐI trên chữ nghe riêng từng đoạn (seg_isolated.txt của `--isolate` / lần chạy trước): 2 chữ đầu đoạn sau
     nằm liền nhau trong 6 chữ cuối đoạn trước, hoặc chữ cuối đoạn trước = chữ đầu đoạn sau.
  3. CHỮ VẮT QUA QUÃNG LẶNG: một chữ (large-v3 cả bài) dài ≥ 0,30 s mà bên trong có quãng lặng ≥ 0,12 s, ở gần mối nối
     (±0,8 s) → dấu hiệu large-v3 GỘP 2 chữ lặp làm 1 ("ở ‖ ở" 1:49 v3: "ở" dài 0,52 s vắt qua lặng 0,22 s).
  4. KỊCH BẢN (nếu có `kich_ban.json`): `kich_ban.py kiem` — ý lặp 2 lần / ý chưa có trong bản cắt.
--quanh: chỉ báo trong ±3 s quanh các mốc (bản cắt) vừa sửa — vòng giữa. Vòng CUỐI chạy không có --quanh (đủ cả bài).
--isolate: chạy seg_qa isolate (GPU) trên các đoạn (mọi đoạn, hoặc đoạn chạm --quanh) → <W>/_kt/seg_isolated.txt.
Mã thoát 1 khi còn "!!".
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

S = Path(__file__).resolve().parent
PY = sys.executable
SR, HOP = 16000, 0.01


def mmss(t):
    m, s = divmod(max(0.0, t), 60)
    return f"{int(m)}:{s:05.2f}"


def tu_W(p):
    """Nhận cả thư mục kết quả lẫn _work."""
    p = Path(p)
    return p / "_work" if (p / "_work").is_dir() and not (p / "cut.json").exists() else p


def doc_segs(W):
    g = json.loads((W / "segments.json").read_text(encoding="utf-8"))
    return g["segments"] if isinstance(g, dict) else g


def isolate_texts(isotxt):
    """seg_isolated.txt → {chỉ số đoạn: chữ nghe riêng}."""
    FL = ("LẶP với đoạn trước?", "LẶP trong đoạn?", "mẩu ngắn — vấp / bỏ dở?")
    texts, flags = {}, {}
    for line in isotxt.splitlines():
        m = re.match(r"\s*(\d+)\s+[\d.]+-\s*[\d.]+\s(.*)$", line)
        if not m:
            continue
        k, rest = int(m[1]), m[2]
        flags[k] = [f for f in FL if f in rest]
        t = rest
        for f in FL:
            t = t.replace(f, "")
        texts[k] = t.replace("!!", "").replace(" · ", " ").strip()
    return texts, flags


def lap_qua_moi(texts, segs):
    """[(k, mốc, cuối đoạn trước, đầu đoạn sau)] — dùng chung edit + cổng 1."""
    out = []
    for k in range(1, len(segs)):
        a_ = re.findall(r"\w+", texts.get(k - 1, "").lower())[-6:]
        b_ = re.findall(r"\w+", texts.get(k, "").lower())[:4]
        if (len(b_) >= 2 and any(a_[i:i + 2] == b_[:2] for i in range(len(a_) - 1))) or (a_ and b_ and a_[-1] == b_[0]):
            out.append((k, segs[k]["out_s"], " ".join(a_), " ".join(b_)))
    return out


def env_db(wav_or_video):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav_or_video), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.float32)
    n = len(x) // int(SR * HOP)
    fr = x[:n * int(SR * HOP)].reshape(n, -1)
    return 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)


def chu_ao(words, db):
    """17/11 (IMG_0166): CHỮ ẢO của whisper trên quãng lặng ("Cảm ơn các bạn đã theo dõi và hẹn gặp lại" ở 0,5 s lặng cuối —
    chữ dài 0 s / mốc dồn về cuối) → (chữ giữ, [chữ bỏ]). Dùng CHUNG subs.py + cong1.py + kiem_tieng.
    Chữ ≥ 0,1 s: < 10 % khung có tiếng bên trong chữ. Chữ ngắn / dài 0 s: < 3 khung có tiếng trong ±0,08 s.
    Chỉ bỏ cụm ≥ 3 chữ ảo liền nhau hoặc chữ dài 0 s."""
    if not len(db):
        return list(words), []
    floor, loud = np.percentile(db, 10), np.percentile(db, 90)
    voiced = db >= floor + 0.35 * (loud - floor)
    n = len(voiced)
    keep, drop, flags = [], [], []
    for w in words:
        s, e = w["s"], max(w["e"], w["s"])
        if e - s >= 0.10:
            a, b = int((s + 0.05) / HOP), int(e / HOP)
            v = voiced[min(a, n):min(max(b, a + 1), n)]
            ao = len(v) == 0 or v.mean() < 0.10
        else:
            a, b = int(max(0.0, s - 0.08) / HOP), int((e + 0.08) / HOP)
            ao = int(voiced[min(a, n):min(b, n)].sum()) < 3
        flags.append(ao)
    # 19/11 (lần E @1:58): ≥ 3 chữ LIỀN NHAU dài 0 s = chữ ảo dồn mốc ("là phần tài liệu" cùng mốc 118.18 chen giữa tiếng thật)
    # → ảo dù quanh đó có tiếng (cong1 từng báo nhầm "SUB THIẾU" vì chữ ảo này)
    i = 0
    while i < len(words):
        j = i
        while j < len(words) and words[j]["e"] - words[j]["s"] <= 0.02:
            j += 1
        if j - i >= 3:
            for q in range(i, j):
                flags[q] = True
        i = max(j, i + 1)
    # chỉ bỏ CỤM ảo: ≥ 3 chữ liền nhau cùng ảo, hoặc chữ dài 0 s — 1–2 chữ thật bị whisper đặt lệch vào chỗ lặng ("thì",
    # "quy" ở bài thử v1 / IMG_0166) thì GIỮ (bỏ là mất chữ trên sub)
    i = 0
    while i < len(words):
        j = i
        while j < len(words) and flags[j]:
            j += 1
        if j > i:
            grp = words[i:j]
            if j - i >= 3 or all(x["e"] - x["s"] <= 0.02 for x in grp):
                drop += grp
            else:
                keep += grp
            i = j
        else:
            keep.append(words[i]); i += 1
    return keep, drop


def nhom_chu(ws):
    """[(mốc, "chữ chữ chữ")] — gom chữ bỏ liền nhau (cách < 1 s) để in gọn."""
    out = []
    for w in ws:
        if out and w["s"] - out[-1][2] < 1.0:
            out[-1][1].append(w["w"]); out[-1][2] = max(w["e"], w["s"])
        else:
            out.append([w["s"], [w["w"]], max(w["e"], w["s"])])
    return [(t, " ".join(x)) for t, x, _ in out]


def so_cau(words):
    return sum(1 for x in words if x["w"][-1:] in ".?!")


def thieu_dau_cau(words, med=None):
    """17/11: lượt large-v3 đôi khi MẤT DẤU CÂU (IMG_0166: 2 câu / 257 chữ) → sub dồn, words_final.txt 1 dòng dài.
    Trả câu báo (chuỗi) hoặc None. Chuẩn: ≥ 1 câu / 50 chữ, và ≥ 50 % số câu của bản medium trên nguồn (nếu có)."""
    n, c = len(words), so_cau(words)
    if n < 40:
        return None
    mc = so_cau(med) if med else 0
    if c < n / 50 or (mc >= 4 and c < 0.5 * mc):
        return (f"MẤT DẤU CÂU: {c} câu / {n} chữ" + (f" (medium trên nguồn: {mc} câu)" if mc else "")
                + " → nghe lại (`subs.py nghe` / `build --force`) hoặc thêm dấu câu theo giọng, rồi ghi _notes")
    return None


def vat_lang(words, db, segs, gan=0.8, min_chu=0.30, min_lang=0.12):
    """Chữ dài vắt qua quãng lặng gần mối nối → [(mốc, chữ, độ dài chữ, quãng lặng)]."""
    floor, loud = np.percentile(db, 10), np.percentile(db, 90)
    quiet = db < floor + 0.35 * (loud - floor)
    joints = [g["out_s"] for g in segs[1:]]
    out = []
    for w in words:
        s, e = w["s"], w["e"]
        if e - s < min_chu or not any(s - gan <= j <= e + gan for j in joints):
            continue
        q = quiet[int(s / HOP):int(e / HOP)]
        # quãng lặng NẰM GIỮA chữ: phải có tiếng ≥ 80 ms TRƯỚC và SAU nó trong cùng chữ (mốc whisper hay kéo đầu chữ lùi
        # vào khoảng lặng trước câu → lặng ở ĐẦU / CUỐI chữ là bình thường, không tính)
        best, k = 0, 0
        while k < len(q):
            if q[k]:
                j = k
                while j < len(q) and q[j]:
                    j += 1
                if (j - k) * HOP >= min_lang and (~q[:k]).sum() >= 8 and (~q[j:]).sum() >= 8:
                    best = max(best, j - k)
                k = j
            else:
                k += 1
        if best * HOP >= min_lang:
            out.append((s, w["w"], e - s, best * HOP))
    return out


def chu_lv3(W):
    f = W / "cut_words_lv3.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    try:
        from subs import ma_cat
        if d.get("ma_cat") != ma_cat(W):
            return None
    except Exception:
        return None
    return d["words"]


XU_LY = "xu_ly_cho_ngat.json"
DONG_NGAT = re.compile(r"^\?\s+(\d+):([\d.]+)\s+([\d.]+)s\s+GIỮA CÂU\s+nguồn\s+([\d.]+)–\s*([\d.]+)\s+'(.*?)' … '(.*?)'(.*)$")
DONG_NGAT_MOI = re.compile(r"^\?\s+(\d+):([\d.]+)\s+([\d.]+)s\s+GIỮA CÂU\s+nguồn\s+\(qua mối nối\)\s+'(.*?)' … '(.*?)'")


def _khop(a, b, tol=0.06):
    return abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol


def ghi_xu_ly(W, pz_lines, gan, ma=None):
    """18/11 (9b) — MỖI dòng "? GIỮA CÂU" của pauses = 1 MỤC phải xử lý trong <W>/xu_ly_cho_ngat.json (chống "nhờn cảnh báo":
    AB3 agent edit gạt cả 15 dòng bằng 1 câu). KHÓA THEO MỐC NGUỒN (timeline bản cắt trôi giữa các vòng). Chạy lại: mục
    cùng mốc nguồn (±0,06 s) GIỮ quyết định đã điền ("giu" + lý do + mẩu nghe); mục "sua" mà ngắt VẪN CÒN → xóa quyết định
    (sửa chưa ăn); mục không còn → chuyển "da_het". Edit điền "quyet": "sua" | "giu", "ly_do", "nghe" (file nghe cách ly của
    RIÊNG mốc đó — lệnh "nghe_lenh" dựng sẵn). dieu_phoi sau_edit từ chối khi còn mục trống / lệch mã / giu thiếu nghe riêng /
    ≥ 2 giu cùng lý do. KHÔNG vào lời giao cổng (cổng chỉ nhận số đo thô — độc lập)."""
    try:
        from subs import ma_cat
        ma = ma or ma_cat(W)
    except Exception:
        ma = ma or "?"
    f = W / XU_LY
    cu = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    cu_muc = cu.get("muc", [])
    nghe_v = W / "cut_16x9_preview.mp4" if (W / "cut_16x9_preview.mp4").exists() else W / "cut_audio.wav"
    moi, gap = [], set()
    for line in pz_lines:
        m = DONG_NGAT.match(line)
        if m:
            ra = int(m[1]) * 60 + float(m[2])
            ng = [float(m[4]), float(m[5])]
            khoa = f"{ng[0]:.2f}-{ng[1]:.2f}"
            x = {"khoa": khoa, "nguon": ng, "ra": f"{m[1]}:{m[2]}", "dai": float(m[3]), "truoc": m[6], "sau": m[7],
                 "moi_noi": "[mối nối]" in m[8],
                 "goi_y": "kéo lặng ≤ 0,1 s (bỏ quãng nguồn này, mép bám sát tiếng) — nếu là chỗ tách đôi cụm từ",
                 "lenh": f"python \"{S / 'ranges.py'}\" cut \"{W}\" {ng[0]:.2f} {ng[1]:.2f} --tight --note \"9b: ngắt giữa câu "
                         f"'{m[6]} … {m[7]}' {float(m[3]):.2f}s\"",
                 "nghe_lenh": f"python \"{S / 'cut_qa.py'}\" try \"{nghe_v}\" {ra:.2f} --dao > \"{W / '_kt' / ('nghe_' + khoa + '.txt')}\""}
        else:
            m = DONG_NGAT_MOI.match(line)
            if not m:
                continue
            ra = int(m[1]) * 60 + float(m[2])
            khoa = f"ra{ra:.2f}"
            x = {"khoa": khoa, "nguon": None, "ra": f"{m[1]}:{m[2]}", "dai": float(m[3]), "truoc": m[4], "sau": m[5],
                 "moi_noi": True, "goi_y": "ngắt nằm ĐÚNG mối nối — dời mép đoạn (cut.json) thay vì ranges cut",
                 "lenh": "", "nghe_lenh": f"python \"{S / 'cut_qa.py'}\" try \"{nghe_v}\" {ra:.2f} --dao > "
                                          f"\"{W / '_kt' / ('nghe_' + khoa + '.txt')}\""}
        if not gan(ra):
            continue
        old = None
        for o in cu_muc:
            if id(o) in gap:
                continue
            if (x["nguon"] and o.get("nguon") and _khop(o["nguon"], x["nguon"])) or (not x["nguon"] and o.get("khoa") == x["khoa"]):
                old = o
                break
        if old:
            gap.add(id(old))
            q = old.get("quyet", "")
            if q == "sua":
                x.update(quyet="", ly_do="", nghe="", lich_su=old.get("lich_su", []) + [
                    f"đã ghi 'sua' nhưng ngắt VẪN CÒN {x['dai']:.2f}s ở mã {ma} → quyết lại"])
            else:
                x.update(quyet=q, ly_do=old.get("ly_do", ""), nghe=old.get("nghe", ""), lich_su=old.get("lich_su", []))
        else:
            x.update(quyet="", ly_do="", nghe="", lich_su=[])
        moi.append(x)
    # mục cũ không thấy lại: --quanh (ngoài vùng) → giữ nguyên; còn lại → đã hết (đã sửa / bản cắt đổi)
    da_het = cu.get("da_het", [])
    for o in cu_muc:
        if id(o) in gap:
            continue
        t = o.get("ra", "0:0").split(":")
        ra = int(t[0]) * 60 + float(t[1])
        if not gan(ra):
            moi.append(o)
        else:
            da_het.append(dict(o, het_o_ma=ma))
    d = {"ma_cat": ma, "luc": time.strftime("%Y-%m-%dT%H:%M:%S"), "huong_dan":
         "Mỗi mục: điền quyet = 'sua' (chạy 'lenh' hoặc dời mép, rồi render chỉ-tiếng + kiem_tieng lại) hoặc 'giu' + ly_do "
         "RIÊNG cho mốc này + nghe = file nghe cách ly của RIÊNG mốc này (chạy 'nghe_lenh'). Không được gạt cả loạt.",
         "muc": moi, "da_het": da_het}
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def kiem_xu_ly(W):
    """→ danh sách lý do TỪ CHỐI (rỗng = đạt) cho dieu_phoi sau_edit (9b)."""
    f = W / XU_LY
    if not f.exists():
        return [f"chưa có {f.name} — chạy kiem_tieng.py (cả bài, không --quanh) trên bản cắt cuối"]
    d = json.loads(f.read_text(encoding="utf-8"))
    loi = []
    try:
        from subs import ma_cat
        ma = ma_cat(W)
    except Exception:
        ma = None
    if ma and d.get("ma_cat") != ma:
        loi.append(f"{f.name} của mã cắt {d.get('ma_cat')} ≠ bản cắt hiện tại {ma} — chạy lại kiem_tieng.py")
    trong = [x["ra"] for x in d.get("muc", []) if x.get("quyet") not in ("sua", "giu")]
    if trong:
        loi.append(f"{len(trong)} chỗ ngắt chưa quyết (sua / giu): " + ", ".join(trong[:12]))
    sua = [x["ra"] for x in d.get("muc", []) if x.get("quyet") == "sua"]
    if sua and not loi:
        loi.append("mục 'sua' mà bản cắt chưa đổi từ lần kiem_tieng cuối (" + ", ".join(sua[:12]) + ") — sửa rồi chạy lại kiem_tieng")
    giu = [x for x in d.get("muc", []) if x.get("quyet") == "giu"]
    nghe = {}
    for x in giu:
        p = (x.get("nghe") or "").strip()
        if not p or not Path(p).is_file() or Path(p).stat().st_size == 0:
            loi.append(f"{x['ra']} 'giu' không có mẩu nghe cách ly riêng (nghe = file của 'nghe_lenh')")
        else:
            nghe.setdefault(str(Path(p).resolve()).lower(), []).append(x["ra"])
        if not (x.get("ly_do") or "").strip():
            loi.append(f"{x['ra']} 'giu' không có lý do")
    for p, ras in nghe.items():
        if len(ras) > 1:
            loi.append(f"{len(ras)} mục 'giu' dùng CHUNG 1 file nghe ({', '.join(ras)}) — mỗi mốc phải nghe riêng")
    lyd = {}
    for x in giu:
        k = re.sub(r"\W+", " ", (x.get("ly_do") or "").lower()).strip()
        if k:
            lyd.setdefault(k, []).append(x["ra"])
    for k, ras in lyd.items():
        if len(ras) > 1:
            loi.append(f"{len(ras)} mục 'giu' CÙNG lý do \"{k[:60]}\" ({', '.join(ras)}) — gạt cả loạt; mỗi mốc lý do riêng")
    return loi


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    W = tu_W(sys.argv[1])
    full = "--day-du" in sys.argv
    quanh = [float(x) for x in sys.argv[sys.argv.index("--quanh") + 1].split(",")] if "--quanh" in sys.argv else []
    gan = (lambda t: any(abs(t - q) <= 3.0 for q in quanh)) if quanh else (lambda t: True)
    segs = doc_segs(W)
    rows = []
    # 1. pauses (ngưỡng agent edit)
    pz = subprocess.run([PY, S / "pauses.py", W], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    for line in pz.splitlines():
        m = re.match(r"(!!|\? ) (\d+):([\d.]+)\s", line)
        if m and gan(int(m[2]) * 60 + float(m[3])):
            rows.append((m[1], "TC-02", line[3:].strip()))
    # 1b. (9b) mỗi "? GIỮA CÂU" = 1 mục phải quyết trong xu_ly_cho_ngat.json (khóa theo mốc nguồn, giữ quyết định cũ)
    (W / "_kt").mkdir(exist_ok=True)
    xl = ghi_xu_ly(W, pz.splitlines(), gan)
    con = [x for x in xl["muc"] if x.get("quyet") not in ("sua", "giu")]
    if con:
        rows.append(("? ", "TC-02", f"{len(con)} chỗ ngắt GIỮA CÂU chưa quyết → điền TỪNG mục trong {W / XU_LY} "
                                    "(sua / giu + lý do riêng + mẩu nghe riêng) — dieu_phoi sau_edit từ chối nếu còn trống"))
    # 2. lặp qua mối (nghe riêng từng đoạn)
    kt = W / "_kt"
    if "--isolate" in sys.argv:
        kt.mkdir(exist_ok=True)
        ks = [k for k, g in enumerate(segs) if gan(g["out_s"]) or gan(g["out_e"])]
        keep = kt / "keep_iso.json"
        keep.write_text(json.dumps([{"s": segs[k]["src_s"], "e": segs[k]["src_e"]} for k in ks]), encoding="utf-8")
        V = sys.argv[sys.argv.index("--video") + 1] if "--video" in sys.argv else None
        if not V:
            sys.exit("!! --isolate cần --video <video gốc>")
        else:
            subprocess.run([PY, S / "ram.py", "cho"], capture_output=True)
            subprocess.run([PY, S / "seg_qa.py", "isolate", V, W, "--keep", keep, "--out", kt], capture_output=True)
    iso = kt / "seg_isolated.txt" if (kt / "seg_isolated.txt").exists() else W / "seg_isolated.txt"
    if iso.exists():
        texts, _ = isolate_texts(iso.read_text(encoding="utf-8"))
        for k, t, a_, b_ in lap_qua_moi(texts, segs):
            if gan(t):
                # "?" như cổng 1 (cùng phép dò): có thể là chủ ý ("Cái thứ ba là lịch sử chat. ‖ Lịch sử chat ở đây…")
                rows.append(("? ", "TC-01", f"{mmss(t)} LẶP QUA MỐI NỐI (đoạn {k - 1}→{k}): …{a_} ‖ {b_}… → BẮT BUỘC nghe "
                                            f"`cut_qa.py try` quanh mối; lặp thật → dời mép, chủ ý → ghi _notes"))
    else:
        rows.append(("? ", "TC-01", "chưa có seg_isolated.txt → chạy lại với --isolate (bắt lặp qua mối)"))
    # 3. chữ vắt qua quãng lặng
    words = chu_lv3(W)
    if words is None:
        rows.append(("? ", "TC-01", "cut_words_lv3.json chưa có / cũ hơn bản cắt → `subs.py nghe` rồi chạy lại"))
    else:
        src = W / "cut_audio.wav" if (W / "cut_audio.wav").exists() else W / "cut_16x9_preview.mp4"
        for t, w, L, q in vat_lang(words, env_db(src), segs):
            if gan(t):
                rows.append(("? ", "TC-01", f"{mmss(t)} chữ \"{w}\" dài {L:.2f}s vắt qua lặng {q:.2f}s gần mối — "
                                            "large-v3 có thể GỘP 2 chữ lặp → nghe riêng 2 nửa"))
    # 4. kịch bản
    if (W / "kich_ban.json").exists():
        kb = subprocess.run([PY, S / "kich_ban.py", "kiem", W], capture_output=True, text=True, encoding="utf-8",
                            errors="replace").stdout
        for line in kb.splitlines():
            if line[:2] in ("!!", "? "):
                rows.append((line[:2], "KB", line[3:].strip()))
    nb, ns = sum(r[0] == "!!" for r in rows), sum(r[0] == "? " for r in rows)
    lines = [f"{m} {tc}  {t}" for m, tc, t in sorted(rows, key=lambda r: (r[0] != "!!", r[1]))]
    (W / "kiem_tieng.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for x in lines if full or len(lines) <= 60 else lines[:60]:
        print(x)
    print(f"kiem_tieng: {nb} !! · {ns} ? {'(quanh ' + ', '.join(mmss(q) for q in quanh) + ')' if quanh else '(cả bài)'}"
          f" → {W / 'kiem_tieng.txt'}" + ("" if nb else "  — KHÔNG còn !!; nghe hết các ? rồi mới render bản xem thử"))
    sys.exit(1 if nb else 0)


if __name__ == "__main__":
    main()
