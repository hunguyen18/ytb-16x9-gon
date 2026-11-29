#!/usr/bin/env python3
r"""chang_a — SCRIPT CHẶNG EDIT, phần ĐỀ XUẤT LẦN NÓI + MÉP (bước 5, 18/11). CHẾ ĐỘ: CHỈ ĐỀ XUẤT.

  python chang_a.py de_xuat <W> [--video <V>] [--nghe]   # → <W>/de_xuat_cat.json + <W>/de_xuat_cat.md (≤ 3 KB, chỉ chỗ "?")
  python chang_a.py cham <W> <cut.json tham chiếu>      # bài thử: chấm đề xuất theo "vi phạm TC-01/03 + giữ đủ ý"

Đầu vào: <W>/src_words.json (large-v3 nguồn — dieu_phoi bat_dau, qua ĐỆM) + <W>/envelope.npy (analyze, 10 ms/khung).
Quy tắc (chủ kênh chốt):
  • LẦN NÓI: một cụm bắt đầu ở ĐẦU CỤM (sau quãng ngừng) mà ≥ 3 chữ đầu được nói lại ở một đầu cụm khác trong 25 s sau → bỏ
    lần trước, GIỮ LẦN NÓI TRỌN VẸN CUỐI CÙNG. Lặp 1–2 chữ qua quãng ngừng ("ở ‖ ở", "nó ‖ nó") → bỏ chữ trước. Lặp chữ đứng
    giữa cụm (không sau ngừng) KHÔNG bỏ (tiêu đề rồi giải thích: "lịch sử chat. Lịch sử chat ở đây…").
  • MÉP: lùi / tiến tới khoảng lặng thật ≤ −45 dB trong 0,30 s; đầu đoạn đệm thêm 70 ms (phụ âm vô thanh); ngừng > 0,5 s trong
    lần nói được giữ → tách đôi, mỗi bên chừa 0,15 s.
  • "?" (agent edit phải phán xét): bỏ > 12 s một lần; lần bị bỏ là câu TRỌN (có dấu chấm) mà khác chữ lần giữ > 40 %; lần giữ
    cuối CỤT (không dấu câu, ngắn hơn lần bỏ); mép không tìm được lặng thật; (--nghe) mối nối nghe CÁCH LY bằng large-v3 lệch
    chữ mong đợi.
  • (18/11, 5c) thêm: A) cụm ≤ 8 chữ kết "..." (bỏ dở) mà cụm sau tới trong ≤ 0,9 s → bỏ; B) lần nói lại bắt đầu GIỮA cụm
    trước (≥ 4 chữ trùng, sau ngắt câu / phẩy / ngừng nhỏ) → bỏ phần cũ; C) chuỗi ≥ 4 chữ lặp trong cùng cụm trong 6 s → bỏ
    lần đầu; khớp mờ nói lại khác chữ BẬT với ngưỡng chặt (≥ 0,7 trong 15 s). Tắt: --luat-cu / --khong-mo.
  • (18/11, 5b) DẤU CÂU theo nguồn (dau_cau.py): kịch bản (chữ khớp) → âm học (cao độ hạ, năng lượng tắt, kéo dài chữ cuối)
    → large-v3; kịch bản ↔ âm học ngược nhau → "?". Tắt: --dau-lv3. --video bật đo cao độ.
  Bài thử v3 (đáp án = cut.json đã qua cổng): GIỮ NHẦM 18 → 13, 0 mất ý, phủ 97,6 % — CHƯA đạt (cần 0) → vẫn CHỈ ĐỀ XUẤT.
Script KHÔNG BAO GIỜ tự cho qua chỗ nó không kiểm được — chỗ đó là "?". Agent edit duyệt "?", chọn lần nói mơ hồ, rồi chép
vào cut.json (keep_ranges) như cũ. Chưa có bài thử đạt → KHÔNG dùng làm cut.json trực tiếp.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

S = Path(__file__).resolve().parent
HOP = 0.01
NGUNG = 0.30        # quãng ngừng tính là "đầu cụm"
CUA_SO = 25.0
LANG_DB = -45.0
DEM_DAU = 0.07


def norm(w):
    return re.sub(r"[^\wÀ-ỹ]", "", w.lower())


def doc_chu(W, video=None, hoi=None):
    """chữ large-v3 + DẤU CÂU theo nguồn (dau_cau.py: kịch bản → âm học → large-v3; mâu thuẫn → "?" vào `hoi`)."""
    ws = json.loads((W / "src_words.json").read_text(encoding="utf-8"))["words"]
    ws = [dict(w, n=norm(w["w"])) for w in ws if norm(w["w"])]
    if "--dau-lv3" in sys.argv:
        return ws
    sys.path.insert(0, str(S))
    import dau_cau
    db = np.load(W / "envelope.npy") if (W / "envelope.npy").exists() else None
    ws, h, _ = dau_cau.ap(ws, W, db, video)
    if hoi is not None:
        hoi += h
    return ws


def dau_cum(ws):
    """chỉ số chữ đứng ở ĐẦU CỤM (đầu bài, sau ngừng ≥ NGUNG, hoặc sau dấu kết câu)."""
    out = []
    for i, w in enumerate(ws):
        if i == 0 or w["s"] - ws[i - 1]["e"] >= NGUNG or ws[i - 1]["w"][-1:] in ".?!":
            out.append(i)
    return out


MO = "--khong-mo" not in sys.argv   # 18/11 (5c): khớp mờ BẬT lại với ngưỡng chặt (r ≥ 0,7, trong 15 s) — v3: 0 mất ý
MO_R = 0.7
MO_T = 15.0          # khớp mờ: thử 18/11 trên v3 làm MẤT Ý 2 chỗ → mặc định TẮT
BO_DEM = {"thì", "và", "ok", "vậy", "à", "ừ", "thế", "rồi", "là"}


def giong_mo(ws, a, b, L=6):
    """nói lại KHÁC CHỮ: 6 chữ nội dung đầu của 2 cụm giống ≥ 60 % (bỏ từ đệm đầu câu), cụm trước không dài quá 3 lần."""
    import difflib
    x = [w["n"] for w in ws[a:b] if w["n"] not in BO_DEM][:L]
    y = [w["n"] for w in ws[b:b + 3 * L] if w["n"] not in BO_DEM][:L]
    if len(x) < 3 or len(y) < 3:
        return False
    if ws[b]["s"] - ws[a]["s"] > MO_T:
        return False
    return difflib.SequenceMatcher(None, x, y).ratio() >= MO_R


CU = "--luat-cu" in sys.argv        # tắt luật A/B/C (so với bản 18/11 sáng)
GAP_A = 0.9                          # A: cụm sau tới trong ≤ 0,9 s (thử 1,5 / 4 s → bỏ nhầm câu thật)
MIN_B = 4                            # B: ≥ 4 chữ trùng (3 chữ → mất ý @216.9 v3)
RULES = {"A", "B", "C"}


def cum_cua(ws, dc):
    """[(đầu, cuối+1)] các cụm theo đầu cụm."""
    out = []
    for k, a in enumerate(dc):
        out.append((a, dc[k + 1] if k + 1 < len(dc) else len(ws)))
    return out


def luat_moi(ws, dc):
    """18/11 (5c) — 3 kiểu GIỮ NHẦM trên v3:
    A) đoạn BỎ DỞ: cụm ≤ 8 chữ kết bằng "..." và cụm sau tới trong ≤ 0,9 s → bỏ cả cụm.
    B) lần nói lại bắt đầu GIỮA cụm trước: ≥ 4 chữ đầu cụm sau trùng chữ ở vị trí p giữa cụm trước (p sau ngắt câu / phẩy /
       ngừng nhỏ ≥ 0,12 s) → bỏ p → hết cụm trước. Trong cùng 1 cụm: chuỗi ≥ 4 chữ lặp lại trong 6 s → bỏ lần đầu.
    """
    n = len(ws)
    bo = []
    cums = cum_cua(ws, dc)
    def ngat(i):
        return i > 0 and (ws[i - 1]["w"][-1:] in ".,?!" or ws[i]["s"] - ws[i - 1]["e"] >= 0.15)
    for k, (a, b) in enumerate(cums):
        if "A" in RULES and ws[b - 1]["w"].endswith("...") and b < n and ws[b]["s"] - ws[b - 1]["e"] <= GAP_A and b - a <= 8:
            bo.append((a, b))
        if "B" in RULES and k > 0:
            a0, b0 = cums[k - 1]
            for p in range(a0 + 1, b0):
                if ws[a]["s"] - ws[p]["s"] > CUA_SO or not ngat(p):
                    continue
                m = 0
                while p + m < b0 and a + m < n and ws[p + m]["n"] == ws[a + m]["n"]:
                    m += 1
                if m >= MIN_B:
                    bo.append((p, b0)); break
        if "C" in RULES:
            for p in range(a, b):
                for q in range(p + 4, b):
                    if ws[q]["s"] - ws[p]["s"] > 6:
                        break
                    m = 0
                    while p + m < q and q + m < b and ws[p + m]["n"] == ws[q + m]["n"]:
                        m += 1
                    if m >= 4:
                        bo.append((p, q)); break
                else:
                    continue
                break
    return bo


def de_xuat_lan_noi(ws):
    """→ (giữ[bool], các lần bỏ [(i0, i1, lý do, ?)]) theo chữ."""
    n = len(ws)
    giu = [True] * n
    dc = dau_cum(ws)
    dcs = set(dc)
    bo = []
    for a in dc:
        if not giu[a]:
            continue
        best = None
        for b in dc:
            if b <= a or ws[b]["s"] - ws[a]["s"] > CUA_SO:
                continue
            k = 0
            while a + k < b and b + k < n and ws[a + k]["n"] == ws[b + k]["n"]:
                k += 1
            if k >= 3 or (k >= 1 and b - a == k and ws[b]["s"] - ws[b - 1]["e"] >= 0.15):
                best = b                                  # lần nói lại MUỘN NHẤT bắt đầu giống → giữ lần cuối
            elif MO and b - a >= 3 and giong_mo(ws, a, b):
                best = b
        if best is not None:
            bo.append((a, best))
    if not CU:
        bo += luat_moi(ws, dc)
    # gộp chuỗi bỏ chồng nhau
    bo.sort()
    gop = []
    for a, b in bo:
        if gop and a <= gop[-1][1]:
            gop[-1] = (gop[-1][0], max(gop[-1][1], b))
        else:
            gop.append((a, b))
    lan_bo = []
    for a, b in gop:
        for i in range(a, b):
            giu[i] = False
        dai = ws[b - 1]["e"] - ws[a]["s"]
        bo_txt = [w["n"] for w in ws[a:b]]
        j_end = b
        while j_end < n and (j_end == b or j_end not in dcs):
            j_end += 1
        giu_txt = [w["n"] for w in ws[b:j_end]]
        hoi = []
        if dai > 12:
            hoi.append(f"bỏ dài {dai:.1f} s")
        tron = any(w["w"][-1:] in ".?!" for w in ws[a:b])
        khac = 1 - len(set(bo_txt) & set(giu_txt)) / max(1, len(set(bo_txt)))
        if tron and khac > 0.4:
            hoi.append(f"lần bỏ là câu trọn, khác lần giữ {khac:.0%}")
        if ws[j_end - 1]["w"][-1:] not in ".?!," and len(giu_txt) < len(bo_txt) * 0.6:
            hoi.append("lần giữ có vẻ CỤT")
        lan_bo.append({"i0": a, "i1": b, "s": ws[a]["s"], "e": ws[b - 1]["e"], "bo": " ".join(w["w"] for w in ws[a:b]),
                       "giu_dau": " ".join(w["w"] for w in ws[b:min(n, b + 8)]), "hoi": hoi})
    return giu, lan_bo


def mep(db, t, huong, gioi):
    """tìm khoảng lặng thật ≤ LANG_DB gần t (huong −1: lùi về trước, +1: tiến) trong 0,30 s, không vượt `gioi`."""
    i = int(round(t / HOP))
    for k in range(31):
        j = i + huong * k
        tt = j * HOP
        if (huong < 0 and tt < gioi) or (huong > 0 and tt > gioi) or j < 0 or j >= len(db):
            break
        if db[j] <= LANG_DB:
            return tt, True
    return t, False


def khoang_giu(ws, giu, db):
    runs, cur = [], None
    for i, w in enumerate(ws):
        if not giu[i]:
            cur = None; continue
        if cur is not None and w["s"] - ws[i - 1]["e"] <= 0.5:
            cur[1] = i
        else:
            cur = [i, i]; runs.append(cur)
    out = []
    for a, b in runs:
        lo = ws[a - 1]["e"] if a > 0 else 0.0
        hi = ws[b + 1]["s"] if b + 1 < len(ws) else ws[b]["e"] + 1.0
        s, ok1 = mep(db, ws[a]["s"], -1, lo) if db is not None else (ws[a]["s"], False)
        e, ok2 = mep(db, ws[b]["e"], +1, hi) if db is not None else (ws[b]["e"], False)
        s = max(lo, s - DEM_DAU)
        out.append({"s": round(s, 2), "e": round(e + 0.03, 2), "chu": " ".join(w["w"] for w in ws[a:b + 1])[:60],
                    "lang_dau": ok1, "lang_cuoi": ok2})
    return out


def de_xuat(W, nghe=False, video=None):
    hoi_dau = []
    ws = doc_chu(W, video, hoi_dau)
    db = np.load(W / "envelope.npy") if (W / "envelope.npy").exists() else None
    giu, lan_bo = de_xuat_lan_noi(ws)
    kg = khoang_giu(ws, giu, db)
    hoi = [f"? @{x['s']:.2f}–{x['e']:.2f} bỏ \"{x['bo'][:70]}\" → giữ \"{x['giu_dau'][:40]}…\": {'; '.join(x['hoi'])}"
           for x in lan_bo if x["hoi"]]
    hoi += [f"? mép @{k['s']:.2f}/{k['e']:.2f} không thấy lặng thật ≤ −45 dB (\"{k['chu'][:30]}\")"
            for k in kg if not (k["lang_dau"] and k["lang_cuoi"])][:15]
    hoi += hoi_dau[:15]
    if nghe and video:
        hoi += nghe_moi(video, kg)
    out = {"che_do": "CHỈ ĐỀ XUẤT", "keep_ranges": [[k["s"], k["e"]] for k in kg], "lan_bo": lan_bo, "hoi": hoi,
           "giu_chu": sum(giu), "tong_chu": len(ws)}
    (W / "de_xuat_cat.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# chang_a — ĐỀ XUẤT cắt (CHỈ ĐỀ XUẤT, agent edit duyệt)",
          f"{len(kg)} khoảng giữ · {sum(k['e'] - k['s'] for k in kg):.1f} s · bỏ {len(lan_bo)} lần nói / lặp · {len(hoi)} chỗ ?", ""]
    md += [f"- bỏ @{x['s']:.1f} \"{x['bo'][:50]}\"" for x in lan_bo if not x["hoi"]][:25]
    md += [""] + hoi
    txt = "\n".join(md)
    if len(txt.encode()) > 3000:
        txt = txt.encode()[:2950].decode(errors="ignore") + "\n… (đủ ở de_xuat_cat.json)"
    (W / "de_xuat_cat.md").write_text(txt + "\n", encoding="utf-8")
    print(txt)
    return out


def nghe_moi(video, kg):
    """mỗi mối nối: ghép 0,8 s cuối khoảng trước + 0,8 s đầu khoảng sau, nghe CÁCH LY bằng large-v3 (qua đệm) → lệch chữ → ?"""
    sys.path.insert(0, str(S))
    from cut_qa import model
    from seg_qa import pcm
    m = model("large-v3")
    sil = np.zeros(8000, np.float32)
    hoi = []
    for k in range(1, len(kg)):
        a, b = kg[k - 1], kg[k]
        x = np.concatenate([sil, pcm(video, max(a["s"], a["e"] - 0.8), a["e"]), pcm(video, b["s"], min(b["e"], b["s"] + 0.8)), sil])
        r, _ = m.transcribe(x, language="vi", vad_filter=False, temperature=0, condition_on_previous_text=False)
        nghe = [norm(t) for q in r for t in q.text.split() if norm(t)]
        mong = [norm(t) for t in (a["chu"].split()[-3:] + b["chu"].split()[:3]) if norm(t)]
        if not nghe or len(set(mong) - set(nghe)) > 2 or len(nghe) > len(mong) + 3:
            hoi.append(f"? mối @{a['e']:.2f}|{b['s']:.2f} nghe cách ly \"{' '.join(nghe)[:50]}\" ≠ mong \"{' '.join(mong)}\"")
    return hoi


def cham(W, ref):
    """bài thử: so đề xuất với cut.json đã qua cổng — theo CHỮ (giữa chữ nằm trong khoảng giữ)."""
    ws = doc_chu(W)
    dx = json.loads((W / "de_xuat_cat.json").read_text(encoding="utf-8"))["keep_ranges"]
    rk = json.loads(Path(ref).read_text(encoding="utf-8"))["keep_ranges"]

    def trong(rs, t):
        return any(s <= t <= e for s, e in rs)
    a = [trong(dx, (w["s"] + w["e"]) / 2) for w in ws]
    r = [trong(rk, (w["s"] + w["e"]) / 2) for w in ws]
    du = [i for i in range(len(ws)) if a[i] and not r[i]]
    thieu = [i for i in range(len(ws)) if r[i] and not a[i]]

    def chuoi(ix):
        out, cur = [], []
        for i in ix:
            if cur and i == cur[-1] + 1:
                cur.append(i)
            else:
                cur = [i]; out.append(cur)
        return out
    # TC-01: chuỗi chữ DƯ ≥ 3 chữ mà nội dung lặp lại chữ được giữ trong ±25 s = giữ nhầm lần nói lại
    vp01 = []
    for c in chuoi(du):
        if len(c) < 3:
            continue
        txt = [ws[i]["n"] for i in c]
        gan = {ws[j]["n"] for j in range(len(ws)) if r[j] and abs(ws[j]["s"] - ws[c[0]]["s"]) < CUA_SO}
        if len(set(txt) & gan) / len(set(txt)) >= 0.6:
            vp01.append((ws[c[0]]["s"], " ".join(ws[i]["w"] for i in c)[:80]))
    # đủ ý: chữ tham chiếu giữ mà đề xuất bỏ — chuỗi ≥ 3 chữ không có bản lặp nào được giữ gần đó = MẤT Ý
    mat = []
    for c in chuoi(thieu):
        txt = [ws[i]["n"] for i in c]
        gan = {ws[j]["n"] for j in range(len(ws)) if a[j] and abs(ws[j]["s"] - ws[c[0]]["s"]) < CUA_SO}
        if len(c) >= 3 and len(set(txt) & gan) / len(set(txt)) < 0.6:
            mat.append((ws[c[0]]["s"], " ".join(ws[i]["w"] for i in c)[:80]))
    phu = sum(1 for i in range(len(ws)) if r[i] and a[i]) / max(1, sum(r))
    le = [c for c in chuoi(du) if len(c) <= 2]
    kq = {"phu_chu_tham_chieu": round(phu, 3), "vi_pham_TC01": vp01, "mat_y": mat, "chu_le_du": len(le),
          "dat": not vp01 and not mat and phu >= 0.97}
    return kq


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    W = Path(sys.argv[2])
    if (W / "_work").is_dir() and not (W / "src_words.json").exists():
        W = W / "_work"
    if sys.argv[1] == "de_xuat":
        v = sys.argv[sys.argv.index("--video") + 1] if "--video" in sys.argv else None
        de_xuat(W, "--nghe" in sys.argv, v)
    elif sys.argv[1] == "cham":
        kq = cham(W, sys.argv[3])
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        sys.exit(0 if kq["dat"] else 1)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
