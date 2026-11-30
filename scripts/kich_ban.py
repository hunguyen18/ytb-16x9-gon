#!/usr/bin/env python3
r"""kich_ban — KỊCH BẢN CÓ KÝ HIỆU của chủ kênh (chốt 17/11): biết đoạn nào dựng kiểu gì. Sub KHÔNG lấy từ kịch bản (sub
theo voice). Lời nói khớp kịch bản ~80 % chữ, đúng 100 % ý + thứ tự → mọi phép so theo Ý + THỨ TỰ, không đòi khớp từng chữ.

Ký hiệu (bảng đầy đủ: references/ky-hieu-kich-ban.md):
  không bọc        → FACE   : chỉ cắt, mặt toàn khung, VẪN có sub karaoke
  // … \\          → 2D     : minh họa 2D theo lời (+ ô mặt nếu có video)
  [[ … ]]          → SCREEN : mô phỏng thao tác trên màn hình Claude (kho giao diện, ảnh trong anh_man_hinh\)
  (( … ))          → 3D     : minh họa 3D theo luật hiện tại
  <( … )>          → THE    : (26/11) mặt TOÀN KHUNG (không thu nhỏ) + thẻ sticker 2D bên phải ngang đỉnh đầu — the_phu.py
                              phủ lên bản cắt 4K (chưa trộn được với 2D / SCREEN / 3D / NEWS trong cùng video)
  << … >>          → NEWS   : (25/11) bọc 1 hay nhiều câu liền nhau (được nhiều dòng, mở/đóng giữa câu), bên trong đoạn
                              // \\ · [[ ]] · (( )) hoặc đoạn không bọc; hết >> → theo ký hiệu đoạn chứa nó. Link NGAY SAU >>
                              (hoặc ngay trước >>) = nguồn đã duyệt; không link → news "?" → news_can_nguon.json (ytbg-news)
  link http(s)://… → NEWS   : (cách cũ, vẫn chạy) câu NGAY TRƯỚC link hiện bài viết (link chủ kênh = nguồn đã duyệt)
  .txt có mốc [m:ss.s] đầu dòng (kich_ban_tu_ban_cat.txt): bỏ mốc, bỏ phần đầu trước dòng có mốc đầu tiên và từ dòng
  "--- … ---" trở đi (phần hỏi chủ kênh); { … } sau câu = gợi ý hình → trường "y" của câu, không tính vào lời.

  python kich_ban.py doc  <kịch bản.docx|.txt|.md> <W> [--canh NN]   # → <W>/kich_ban.json + kich_ban.txt; --canh: chỉ phần sau dòng #NN
  python kich_ban.py kiem <W>                            # agent edit (kiem_tieng.py gọi): ý LẶP 2 lần / ý CHƯA CÓ trong bản cắt
  python kich_ban.py gioi <W>                            # agent minh họa (anim.py prep tự gọi): gióng vào words_final →
                                                         #   <W>/doan_kich_ban.json (đoạn liền: loại, mốc bản cắt, link NEWS)
  python kich_ban.py soat <W>                            # cổng 2 (cong2.py gọi) + agent minh họa tự chạy: beats.json đúng ký hiệu?
"""
import difflib
import html
import json
import re
import sys
import zipfile
from pathlib import Path

URL = re.compile(r"https?://[^\s<>\"]+")
# 26/11: <( … )> = THẺ — mặt TOÀN KHUNG (không thu nhỏ) + thẻ sticker 2D bên phải ngang đỉnh đầu (the_phu.py)
MO = {"//": "2D", "[[": "SCREEN", "((": "3D", "<(": "THE"}
DONG = {"\\\\": "2D", "]]": "SCREEN", "))": "3D", ")>": "THE"}
TOKEN = re.compile(r"(<<|>>|<\(|\)>|//|\\\\|\[\[|\]\]|\(\(|\)\))")
MOC = re.compile(r"^\s*\[\d+:\d+(?:[.,]\d+)?\]\s*")
CAN_NGUON = "?"   # news của vùng << >> không có link → agent ytbg-news tìm nguồn


def tu_W(p):
    p = Path(p)
    return p / "_work" if (p / "_work").is_dir() and not (p / "cut.json").exists() else p


def mmss(t):
    m, s = divmod(max(0.0, t), 60)
    return f"{int(m)}:{s:05.2f}"


def norm_words(t):
    return [w for w in re.findall(r"\w+", t.lower())]


# ───────────── doc ─────────────
def doc_doan(f):
    f = Path(f)
    if f.suffix.lower() == ".docx":
        x = zipfile.ZipFile(f).read("word/document.xml").decode("utf-8")
        out = []
        for p in re.findall(r"<w:p[ >].*?</w:p>", x, flags=re.S):
            p = re.sub(r"<w:(tab|br)[^>]*/>", " ", p)
            out.append(html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))))
        # link gắn bằng hyperlink (không hiện chữ URL) → lấy từ quan hệ của tài liệu
        try:
            rels = zipfile.ZipFile(f).read("word/_rels/document.xml.rels").decode("utf-8")
            for rid, url in re.findall(r'Id="(rId\d+)"[^>]*Target="(https?://[^"]+)"', rels):
                for i, p in enumerate(re.findall(r"<w:p[ >].*?</w:p>", x, flags=re.S)):
                    if f'r:id="{rid}"' in p and url not in out[i]:
                        out[i] += " " + html.unescape(url)
        except KeyError:
            pass
        return out
    lines = f.read_text(encoding="utf-8-sig").splitlines()
    if any(MOC.match(x) for x in lines):     # kich_ban_tu_ban_cat.txt: chỉ lấy phần lời (có mốc), bỏ đầu / phần hỏi cuối
        k0 = next(i for i, x in enumerate(lines) if MOC.match(x))
        k1 = next((i for i, x in enumerate(lines) if i > k0 and re.match(r"^\s*-{3,}", x)), len(lines))
        lines = [MOC.sub("", x) for x in lines[k0:k1]]
    return lines


def doc(src, W, canh=None):
    W.mkdir(parents=True, exist_ok=True)
    doan = doc_doan(src)
    if canh is not None:                           # ytb-16x9-gon (30/11): 1 kịch bản cả video, mỗi cảnh mở bằng dòng `#NN`
        import tuan
        co = tuan.cac_canh(doan)
        doan = tuan.doan_canh(doan, canh)
        if not doan:
            print(f"!! kịch bản không có phần cảnh #{int(canh):02d} (dòng riêng `#{int(canh):02d}` trước đoạn của cảnh) — "
                  f"các cảnh thấy được: {', '.join(f'#{x:02d}' for x in co) or 'không có dòng #NN nào'}")
            return 1
    cur, mo_tai, cau, loi = "FACE", None, [], []
    # vùng << >>: số vùng đang mở · câu đầu vùng · đếm vùng · vùng VỪA đóng còn chờ link ngay sau >>
    vung, vung_dau, n_vung, cho_link = None, 0, 0, None
    for pi, para in enumerate(doan):
        urls = URL.findall(para)
        body = URL.sub(" \x00 ", para)             # che URL ("https://" có "//") rồi mới dò ký hiệu

        def gan_vung(v, url):
            for c in cau:
                if c.get("vung") == v:
                    c["news"] = url

        def flush(buf, loai):
            nonlocal cho_link
            parts = buf.split("\x00")
            for k, part in enumerate(parts):
                if cho_link is not None and norm_words(part):
                    cho_link = None                  # có lời giữa >> và link → link đó KHÔNG thuộc vùng
                n0 = len(cau)
                cau.extend(cat(part, loai, pi, cau))
                if vung is not None:
                    for c in cau[n0:]:
                        c["vung"], c["news"] = vung, CAN_NGUON
                if k < len(parts) - 1 and urls:
                    url = urls.pop(0).rstrip(".,)")
                    if cho_link is not None:          # link NGAY SAU >> → nguồn của cả vùng
                        gan_vung(cho_link, url); cho_link = None
                    elif vung is not None:           # link trong vùng (thường ngay trước >>) → nguồn của cả vùng
                        if any(c.get("vung") == vung and c["news"] not in (CAN_NGUON, url) for c in cau):
                            loi.append(f"!! đoạn {pi + 1}: vùng << >> có 2 link khác nhau — 1 vùng = 1 bài")
                        gan_vung(vung, url)
                    elif not cau:
                        loi.append(f"!! đoạn {pi + 1}: link {url} không có câu nào phía trước")
                    else:
                        cau[-1]["news"] = url

        buf = ""
        for tok in TOKEN.split(body):
            if tok == "<<":
                if vung is not None:
                    loi.append(f"!! đoạn {pi + 1}: mở '<<' khi '<<' chưa đóng")
                flush(buf, cur); buf = ""
                n_vung += 1
                vung, vung_dau, cho_link = n_vung, len(cau), None
            elif tok == ">>":
                if vung is None:
                    loi.append(f"!! đoạn {pi + 1}: đóng '>>' mà chưa mở '<<'")
                flush(buf, cur); buf = ""
                if vung is not None and len(cau) == vung_dau:
                    loi.append(f"!! đoạn {pi + 1}: vùng << >> không có câu nào")
                cho_link, vung = vung, None
            elif tok in MO:
                if cur != "FACE":
                    loi.append(f"!! đoạn {pi + 1}: mở '{tok}' khi '{mo_tai}' chưa đóng (không lồng ký hiệu)")
                if vung is not None:
                    loi.append(f"!! đoạn {pi + 1}: mở '{tok}' bên trong << >> — đóng '>>' trước")
                flush(buf, cur); buf = ""
                cur, mo_tai = MO[tok], tok
            elif tok in DONG:
                if cur != DONG[tok]:
                    loi.append(f"!! đoạn {pi + 1}: đóng '{tok}' nhưng đang ở '{cur}'")
                if vung is not None:
                    loi.append(f"!! đoạn {pi + 1}: đóng '{tok}' khi '<<' chưa đóng — đóng '>>' trước")
                flush(buf, cur); buf = ""
                cur, mo_tai = "FACE", None
            else:
                buf += tok
        flush(buf, cur)                              # cho_link giữ qua đoạn: link có thể nằm ở dòng ngay sau >>
    if cur != "FACE":
        loi.append(f"!! hết kịch bản mà '{mo_tai}' chưa đóng")
    if vung is not None:
        loi.append("!! hết kịch bản mà '<<' chưa đóng")
    for i, c in enumerate(cau):
        c["i"] = i
    d = {"nguon": str(src), "cau": cau, "loi": loi}
    (W / "kich_ban.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

    def nhan(c):
        if not c.get("news"):
            return ""
        return f" +NEWS<<{c['vung']}>>" if c.get("vung") else " +NEWS"

    def nguon(c):
        if not c.get("news"):
            return ""
        return "  ← (chưa có link → ytbg-news tìm)" if c["news"] == CAN_NGUON else f"  ← {c['news']}"
    txt = [f"{c['i']:3d} [{c['loai']}{nhan(c)}] {c['text']}{nguon(c)}" + (f"  {{{c['y']}}}" if c.get("y") else "")
           for c in cau]
    (W / "kich_ban.txt").write_text("\n".join(loi + txt) + "\n", encoding="utf-8")
    dem = {k: sum(c["loai"] == k for c in cau) for k in ("FACE", "2D", "SCREEN", "3D", "THE")}
    vs = sorted({c["vung"] for c in cau if c.get("vung")})
    chua = sum(1 for v in vs if all(c["news"] == CAN_NGUON for c in cau if c.get("vung") == v))
    for x in loi:
        print(x)
    print(f"kich_ban doc: {len(cau)} câu · " + " · ".join(f"{k} {v}" for k, v in dem.items())
          + f" · NEWS {sum(bool(c.get('news')) for c in cau)} câu"
          + (f" ({len(vs)} vùng << >>, {chua} chưa link → ytbg-news)" if vs else "") + f" → {W / 'kich_ban.txt'}")
    return 1 if loi else 0


def cat(text, loai, pi, truoc=()):
    """Tách câu. { … } = gợi ý hình của câu NGAY TRƯỚC (kể cả câu ở lần cắt trước — `truoc`), không tính vào lời."""
    out = []
    for s in re.split(r"(?<=[.?!…])\s+", text.strip()):
        m = re.match(r"^\s*((?:\{[^{}]*\}\s*)+)", s)
        if m:                                   # { … } đứng đầu mẩu = của câu trước
            y0 = " · ".join(x.strip() for x in re.findall(r"\{([^{}]*)\}", m.group(1)) if x.strip())
            dich = out[-1] if out else truoc[-1] if truoc else None
            if dich is not None and y0:
                dich["y"] = (dich.get("y", "") + " · " + y0).strip(" ·")
            s = s[m.end():]
        y = " · ".join(x.strip() for x in re.findall(r"\{([^{}]*)\}", s) if x.strip())
        s = re.sub(r"\s+", " ", re.sub(r"\{[^{}]*\}", " ", s)).strip()
        if norm_words(s):
            out.append({"loai": loai, "text": s, "doan": pi + 1, "news": None, **({"y": y} if y else {})})
        elif y and (out or truoc):
            dich = out[-1] if out else truoc[-1]
            dich["y"] = (dich.get("y", "") + " · " + y).strip(" ·")
    return out


# ───────────── chung ─────────────
def kb(W):
    return json.loads((W / "kich_ban.json").read_text(encoding="utf-8"))


def chu_cat(W, uu_tien_final=False):
    """Chữ trên timeline bản cắt: words_final (minh họa) hoặc large-v3 còn khớp mã cắt / words.json (vòng chỉ-tiếng)."""
    if uu_tien_final and (W / "words_final.json").exists():
        return json.loads((W / "words_final.json").read_text(encoding="utf-8"))["words"]
    f = W / "cut_words_lv3.json"
    if f.exists():
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from subs import ma_cat
            d = json.loads(f.read_text(encoding="utf-8"))
            if d.get("ma_cat") == ma_cat(W):
                return d["words"]
        except Exception:
            pass
    return json.loads((W / "words.json").read_text(encoding="utf-8"))["words"]


# ───────────── kiem (agent edit) ─────────────
def kiem(W):
    cau = kb(W)["cau"]
    ws = chu_cat(W)
    toks, tms = [], []
    for w in ws:
        for t in norm_words(w["w"]):
            toks.append(t); tms.append(w["s"])
    n_lap = n_mat = 0
    for c in cau:
        S_ = norm_words(c["text"])
        n = len(S_)
        if n < 5:
            continue
        sset = set(S_)
        cand = []
        for i in range(0, max(1, len(toks) - n + 1)):
            win = toks[i:i + n]
            if len(sset & set(win)) < 0.5 * len(sset):
                continue
            r = difflib.SequenceMatcher(None, S_, win, autojunk=False).ratio()
            if r >= 0.55:
                cand.append((r, i))
        cand.sort(reverse=True)
        peaks = []
        for r, i in cand:
            if all(abs(i - j) >= n for _, j in peaks):
                peaks.append((r, i))
        if len(peaks) >= 2:
            (r1, i1), (r2, i2) = sorted(peaks[:2], key=lambda x: x[1])
            mark = "!!" if min(r1, r2) >= 0.75 else "? "
            n_lap += 1
            print(f"{mark} Ý LẶP 2 lần — câu {c['i']} \"{c['text'][:70]}\" ở {mmss(tms[i1])} ({r1:.0%}) và {mmss(tms[i2])} "
                  f"({r2:.0%}) → nói lại? giữ lần SAU trọn ý (trừ khi chủ ý nhắc lại)")
        elif not peaks and n >= 6:
            n_mat += 1
            print(f"?  Ý CHƯA CÓ trong bản cắt — câu {c['i']} [{c['loai']}] \"{c['text'][:80]}\" → không nói, hay cắt nhầm? "
                  "(nghe nguồn; câu tiêu đề trong kịch bản thường không nói)")
    print(f"kich_ban kiem: {n_lap} chỗ ý lặp · {n_mat} câu chưa thấy trong bản cắt (so theo ý, ngưỡng 55 %)")


# ───────────── gioi (agent minh họa) ─────────────
def gioi(W):
    cau = kb(W)["cau"]
    if (W / "chi_voice.txt").exists():   # chỉ có voice: không có mặt để chiếu đoạn không bọc → dựng 2D, báo chủ kênh
        # (đoan_kich_ban.json ghi loại ĐÃ ĐỔI → soat chấm theo 2D)
        n = sum(c["loai"] == "FACE" for c in cau)
        for c in cau:
            if c["loai"] == "FACE":
                c["loai"] = "2D"
        if n:
            print(f"?  CHỈ CÓ VOICE: {n} câu không bọc (FACE) không có mặt để chiếu → dựng 2D — ghi vào báo cáo cho chủ kênh")
    ws = chu_cat(W, uu_tien_final=True)
    st, sid = [], []
    for c in cau:
        for t in norm_words(c["text"]):
            st.append(t); sid.append(c["i"])
    ct, cw = [], []
    for k, w in enumerate(ws):
        for t in norm_words(w["w"]):
            ct.append(t); cw.append(k)
    sm = difflib.SequenceMatcher(None, st, ct, autojunk=False)
    lab = [None] * len(ws)
    hit = [False] * len(ws)
    for a, b, n in sm.get_matching_blocks():
        for q in range(n):
            lab[cw[b + q]] = sid[a + q]; hit[cw[b + q]] = True
    # chữ nói thêm (không khớp) → theo câu khớp gần nhất phía trước (cùng đoạn ý), đầu video → câu khớp đầu tiên
    # 17/11 (IMG_0166 "Vậy thì lúc | này" 13,06 s → đúng 12,40 s): cụm chữ nói thêm chứa ĐẦU CÂU (sau .?! hoặc ngừng
    # ≥ 0,15 s) → phần từ đầu câu trở đi thuộc câu khớp PHÍA SAU, chỉ phần trước đầu câu theo câu phía trước
    ngat = lambda k: k == 0 or ws[k - 1]["w"][-1:] in ".?!" or ws[k]["s"] - ws[k - 1]["e"] >= 0.15
    k = 0
    while k < len(ws):
        if lab[k] is not None:
            k += 1; continue
        j = k
        while j < len(ws) and lab[j] is None:
            j += 1
        nxt = lab[j] if j < len(ws) else None
        b = max((q for q in range(k, j) if ngat(q)), default=None) if nxt is not None else None
        if b is not None:
            for q in range(b, j):
                lab[q] = nxt
        k = j
    last = next((x for x in lab if x is not None), 0)
    for k in range(len(ws)):
        if lab[k] is None:
            lab[k] = last
        last = lab[k]
    # mỗi câu dài hơn 2 chữ mà chỉ khớp 1–2 chữ lẻ → không đủ tin; vẫn giữ nhãn, báo khớp thấp
    # 25/11: vùng << >> = MỘT đoạn NEWS liền (1 bài suốt vùng); `cau_moc` = mốc từng câu nói trong vùng (gạch chân đổi
    # theo câu). news = link chủ kênh, hoặc None + can_nguon (không link → ytbg-news tìm nguồn).
    runs = []
    for k, w in enumerate(ws):
        c = cau[lab[k]]
        if c.get("vung"):
            key = (c["loai"], "vung", c["vung"])
        else:
            key = (c["loai"], c.get("news") if c.get("news") else None, lab[k] if c.get("news") else None)
        if runs and runs[-1]["_key"] == key:
            r = runs[-1]; r["e"] = w["e"]; r["n"] += 1; r["khop"] += hit[k]; r["cau"].add(lab[k]); r["text"] += " " + w["w"]
        else:
            r = {"_key": key, "loai": c["loai"], "news": None if c.get("news") == CAN_NGUON else c.get("news"),
                 "s": w["s"], "e": w["e"], "n": 1, "khop": int(hit[k]), "cau": {lab[k]}, "text": w["w"]}
            if c.get("vung"):
                r.update(vung=c["vung"], can_nguon=c.get("news") == CAN_NGUON, cau_moc=[])
            runs.append(r)
        if c.get("vung"):
            cm = r["cau_moc"]
            if cm and cm[-1]["i"] == lab[k]:
                cm[-1]["e"] = w["e"]; cm[-1]["text"] += " " + w["w"]
            else:
                cm.append({"i": lab[k], "s": w["s"], "e": w["e"], "text": w["w"]})
    for a, b in zip(runs, runs[1:]):              # mép đoạn = GIỮA quãng ngừng trước chữ đầu đoạn sau
        if b["s"] > a["e"]:
            a["e"] = b["s"] = round((a["e"] + b["s"]) / 2, 2)
        if a.get("cau_moc"):
            a["cau_moc"][-1]["e"] = a["e"]
        if b.get("cau_moc"):
            b["cau_moc"][0]["s"] = b["s"]
    out = []
    for r in runs:
        r["cau"] = sorted(r["cau"]); r["khop"] = round(r["khop"] / r["n"], 2); r.pop("_key")
        out.append(r)
    (W / "doan_kich_ban.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = 0
    for r in out:
        tag = r["loai"] + (f" +NEWS<<{len(r['cau_moc'])} câu>>" if r.get("vung") else " +NEWS" if r["news"] else "")
        mark = "? " if r["khop"] < 0.5 and r["n"] >= 6 else "  "
        bad += mark != "  "
        print(f"{mark} {mmss(r['s'])}–{mmss(r['e'])} {tag:12s} khớp {r['khop']:.0%}  {r['text'][:70]}"
              + (f"  ← {r['news']}" if r["news"] else "  ← (chưa link → ytbg-news)" if r.get("can_nguon") else "")
              + ("  (khớp thấp → nghe, tự gióng)" if mark != "  " else ""))
    nk = sum(1 for c in cau if c["i"] not in {x for r in out for x in r["cau"]})
    print(f"kich_ban gioi: {len(out)} đoạn liền · {bad} đoạn khớp thấp · {nk} câu kịch bản không có trong bản cắt "
          f"→ {W / 'doan_kich_ban.json'}")
    # chặn SCREEN thiếu mẫu — chỉ khi đoạn [[ ]] THẬT SỰ có trong lời đã cắt (dieu_phoi bat_dau chỉ cảnh báo)
    sc = [r for r in out if r["loai"] == "SCREEN"]
    f = W / "anh_man_hinh_can.txt"
    if sc and f.exists():
        am = Path(f.read_text(encoding="utf-8").strip())
        if not am.is_dir() or not any(am.iterdir()):
            print(f"!! {len(sc)} đoạn SCREEN có trong clip ({', '.join(mmss(r['s']) for r in sc[:5])}) nhưng chưa có mẫu ở {am}"
                  " → DỪNG, hỏi chủ kênh (ảnh / video quay màn hình)")
            sys.exit(1)


# ───────────── soat (cổng 2 / agent minh họa) ─────────────
def soat(W):
    runs = json.loads((W / "doan_kich_ban.json").read_text(encoding="utf-8"))
    beats = json.loads((W / "anim" / "beats.json").read_text(encoding="utf-8"))
    hook_e = runs[0]["e"] if runs else 0
    cau = kb(W)["cau"] if (W / "kich_ban.json").exists() else []
    if cau:   # hook = 2 câu đầu video: SCREEN ở đó được dựng 2D (chủ kênh 17/11)
        ws = chu_cat(W, uu_tien_final=True)
        hook_e = ws[min(len(ws) - 1, max(1, len(" ".join(c["text"] for c in cau[:2]).split()) - 1))]["e"] if ws else 0

    def hop(r, b):
        if r["news"] or r.get("vung"):
            return b.get("kind") == "news"
        k = b.get("kieu") or ("2D" if b.get("label") == "ANIM" else "FACE")
        if b.get("label") == "FACE":
            return r["loai"] in ("FACE", "THE")
        if b.get("kind") == "news":
            return False
        if r["loai"] == "SCREEN" and k == "2D" and b["start_cut"] < hook_e:
            return True
        return k == r["loai"]

    n_bad = 0
    for r in runs:
        L = r["e"] - r["s"]
        if L < 0.8:
            continue
        ok = sum(max(0.0, min(r["e"], b["end_cut"]) - max(r["s"], b["start_cut"])) for b in beats if hop(r, b))
        # NEWS link-sau-câu: đủ 4 s đầu hoặc ≥ 50 % câu · vùng << >>: bài giữ SUỐT vùng (≥ 90 %)
        need = 0.9 if r.get("vung") else min(0.5, 4.0 / max(L, 0.1)) if r["news"] else 0.7
        if ok / L < need:
            n_bad += 1
            ids = ",".join(b["id"] for b in beats if b["start_cut"] < r["e"] and b["end_cut"] > r["s"])
            tag = f" +NEWS<< >> ({len(r['cau_moc'])} câu)" if r.get("vung") else f" +NEWS {r['news']}" if r["news"] else ""
            print(f"!! {mmss(r['s'])}–{mmss(r['e'])} kịch bản {r['loai']}{tag} nhưng "
                  f"beat [{ids}] dựng khác ({ok / L:.0%} đúng) — \"{r['text'][:60]}\""
                  + (" — vùng << >> = 1 beat NEWS giữ bài suốt vùng" if r.get("vung") else ""))
        elif r.get("vung") and L > 6.0 and len(r["cau_moc"]) > 1:
            # vùng dài > 6 s: gạch chân ĐỔI theo từng câu nói → beat NEWS phải có ≥ 1 + số câu anchors (trang + mỗi câu 1 gạch)
            nb = [b for b in beats if b.get("kind") == "news" and b["start_cut"] < r["e"] and b["end_cut"] > r["s"]]
            thieu = [b["id"] for b in nb if len(b.get("anchors") or []) < 1 + len(r["cau_moc"])]
            if thieu:
                n_bad += 1
                print(f"!! {mmss(r['s'])}–{mmss(r['e'])} vùng << >> {L:.1f} s, {len(r['cau_moc'])} câu nói nhưng beat "
                      f"[{','.join(thieu)}] ít hơn {1 + len(r['cau_moc'])} anchors — mỗi câu nói 1 câu gạch (anchors[1..]), "
                      "câu gạch khớp chủ thể · sự kiện · con số của câu đó")
    print(f"kich_ban soat: {len(runs)} đoạn kịch bản, {n_bad} đoạn dựng sai ký hiệu")
    return 1 if n_bad else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("doc", "kiem", "gioi", "soat"):
        sys.exit(__doc__)
    if sys.argv[1] == "doc":
        sys.exit(doc(Path(sys.argv[2]), tu_W(sys.argv[3]),
                     int(sys.argv[sys.argv.index("--canh") + 1]) if "--canh" in sys.argv else None))
    W = tu_W(sys.argv[2])
    if sys.argv[1] == "kiem":
        kiem(W)
    elif sys.argv[1] == "gioi":
        gioi(W)
    else:
        sys.exit(soat(W))


if __name__ == "__main__":
    main()
