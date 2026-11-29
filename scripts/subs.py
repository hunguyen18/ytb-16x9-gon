"""subs — dựng sub karaoke words_final.json cho bản đã cắt, gom các bài học về sub:

  1. Nhận giọng LẠI trên chính video đã cắt (large-v3) — mốc khớp hơn dời mốc từ nguồn, có dấu câu.
  2. Sửa chính tả theo từ điển references/sua-chinh-ta.json (Cloth/Clot → Claude, tẹp → tệp, biu → bill…).
     Gặp lỗi mới → THÊM vào từ điển (skill khôn dần), đừng chỉ sửa tay 1 lần.
  3. BÙ CÂU BỊ MẤT: large-v3 hay nuốt trọn câu ngắn ("Tại sao mình nói khó có thể can thiệp được?", "Tạm thời ở đây
     chúng ta sẽ chỉ…" — 2026-11-13). So từng đoạn trong segments.json: đoạn nào sub có < 50% số chữ của bản medium
     trên nguồn (med_words.json) → thay bằng chữ medium dời mốc, in ra để rà chính tả.
  4. Chữ đầu câu sau chỗ lặng whisper đặt sớm 0.3–0.6s → dời mốc bắt đầu tới lúc có tiếng thật.
  5. (17/11, IMG_0166) BỎ CHỮ ẢO trên quãng lặng ("Cảm ơn các bạn đã theo dõi…" ở 0,5 s lặng cuối, chữ dài 0 s) và BÁO
     MẤT DẤU CÂU (lượt large-v3 ra 2 câu / 257 chữ) — `nghe` và `build` đều in dòng !! (kiem_tieng.chu_ao / thieu_dau_cau).

    python subs.py nghe  <work>          # (16/11) NGHE KỸ large-v3 trên cut_audio.wav của vòng sửa cắt cuối (chỉ-tiếng),
                                          # TRƯỚC render 4K → cut_words_lv3.json kèm mã kiểm tra cắt (cut.json + segments.json)
    python subs.py build <work> [--video cut_16x9_enh.mp4] [--force] [--day-du]
    → <work>/words_final.json + words_final.txt (toàn văn có mốc — ĐỌC file này soát như người xem)
    python subs.py sua <work> --thay <t> "<chữ cũ>" "<chữ mới>" --ly-do "<bằng chứng>"   # (19/11) SỬA SUB BỀN — chữ nghe sai,
    python subs.py sua <work> --chen <t> "<chữ mới>" --ly-do "…"                         # dấu câu, tên riêng, chữ bị nuốt
    python subs.py sua <work> --xem | --bo <id>
    python subs.py srt <work> [-o <file.srt>]   # (29/11) phụ đề YouTube từ words_final.json → <tên>_sub.srt cạnh file giao
      t = mốc bản cắt; lưu ở _work/sua_sub.json theo MỐC NGUỒN; `build` ÁP LẠI sau mỗi lần dựng (kể cả khi mã cắt đổi và
      nghe lại) → không mất. Chữ mới có thể kèm mốc bản cắt "description.@118.40-118.88". CẤM sửa tay words_final.json
      (words_final.sha: chang_b / sau_edit bắt).
    `build` DÙNG LẠI cut_words_lv3.json nếu mã kiểm tra cắt không đổi (cut_edit render 4K và --audio-only dùng CHUNG
    cut_audio.wav → mốc y hệt). Mã khác (đã sửa cắt) → tự nghe lại trên video. In gọn: BÙ CÂU + tổng kết + đường dẫn.
"""
import hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kiem_tieng import chu_ao, env_db, nhom_chu, thieu_dau_cau  # noqa: E402  bộ đo chung (17/11)

SKILL = Path(__file__).resolve().parent.parent
SR, HOP = 16000, 0.01


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def ma_cat(w):
    """mã kiểm tra timeline cắt: cut.json (bỏ _notes — ghi chú không đổi cắt) + segments.json."""
    w = Path(w)
    c = json.loads((w / "cut.json").read_text(encoding="utf-8"))
    c.pop("_notes", None)
    h = hashlib.sha256(json.dumps(c, sort_keys=True, ensure_ascii=False).encode())
    h.update((w / "segments.json").read_bytes())
    return h.hexdigest()[:16]


def nghe(w):
    src = w / "cut_audio.wav"
    if not src.exists():
        sys.exit("!! chưa có cut_audio.wav — chạy cut_edit.py render … --audio-only trước")
    raw = w / "cut_words_lv3.json"
    subprocess.run([sys.executable, str(SKILL / "scripts" / "sm_overlay.py"), "transcribe", str(src),
                    "-o", str(raw), "--model", "large-v3"], check=True, stdout=subprocess.DEVNULL)
    d = json.loads(raw.read_text(encoding="utf-8"))
    d["ma_cat"], d["nguon"] = ma_cat(w), "cut_audio.wav"
    raw.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"nghe kỹ large-v3: {len(d['words'])} chữ, mã cắt {d['ma_cat']} → {raw}  (bản đọc: {raw.with_suffix('.txt')})")
    canh_bao(w, d["words"], env_db(src))


def med_trong_cat(w):
    """chữ medium trên NGUỒN nằm trong các đoạn giữ (để so số câu)."""
    if not (w / "med_words.json").exists() or not (w / "segments.json").exists():
        return []
    segs = json.loads((w / "segments.json").read_text(encoding="utf-8"))
    segs = segs["segments"] if isinstance(segs, dict) else segs
    med = json.loads((w / "med_words.json").read_text(encoding="utf-8"))["words"]
    return [x for x in med if any(g["src_s"] <= x["s"] < g["src_e"] for g in segs)]


def canh_bao(w, ws, db):
    """17/11: chữ ảo trên quãng lặng + mất dấu câu → in dòng !! (subs nghe / build)."""
    _, drop = chu_ao(ws, db)
    for t, txt in nhom_chu(drop):
        print(f"!! CHỮ ẢO trên quãng lặng @{t:.2f}s (build tự bỏ; nghe `cut_qa.py try` nếu nghi): {txt}")
    m = thieu_dau_cau([x for x in ws if x not in drop], med_trong_cat(w))
    if m:
        print("!! " + m)
    return drop


def bu_dau_cau(w, ws):
    """18/11 (AB3): lượt large-v3 MẤT DẤU CÂU → chép dấu .?! của bản medium trên NGUỒN (med_words.json) sang chữ large-v3
    CÙNG CHỮ gần nhất (≤ 0,6 s) trên timeline bản cắt. Chữ cuối câu medium hay kéo sang quãng lặng ĐÃ CẮT → mốc rơi vào
    khe giữa 2 đoạn → dời về CUỐI đoạn giữ ngay trước. Trả số dấu đã thêm (agent edit khỏi thêm tay mỗi lần build)."""
    import re
    med = med_trong_cat(w)
    if not med or not (w / "segments.json").exists():
        return 0
    segs = json.loads((w / "segments.json").read_text(encoding="utf-8"))
    segs = segs["segments"] if isinstance(segs, dict) else segs
    goc = lambda t: re.sub(r"[^\w]", "", t.lower())

    def ra_cat(t):
        tr = [g for g in segs if g["src_s"] <= t]
        if not tr:
            return None
        g = tr[-1]
        return min(g["out_s"] + t - g["src_s"], g["out_e"])
    n = 0
    for m in med:
        d = m["w"][-1:]
        if d not in ".?!":
            continue
        t = ra_cat(m["e"])
        if t is None:
            continue
        ung = [i for i, x in enumerate(ws) if abs(x["e"] - t) <= 0.6 and goc(x["w"]) == goc(m["w"])]
        if not ung:
            continue
        j = min(ung, key=lambda i: abs(ws[i]["e"] - t))
        if ws[j]["w"][-1:] not in ".?!":
            ws[j]["w"] = ws[j]["w"].rstrip(",;:") + d
            n += 1
    return n


def fix_spelling(ws, dic):
    """Trả DANH SÁCH MỚI. 'cum': khóa 2–3 chữ (viết thường) → thay bằng 1..n chữ; ít chữ hơn thì GỘP (chữ cuối kéo mốc tới hết
    cụm — VD "skill .md" → "SKILL.md", "tệp đến kèm" → "tệp đính kèm"). Giữ hoa chữ đầu + dấu câu đuôi chữ cuối."""
    one, cum = dic.get("tu", {}), dic.get("cum", {})
    split = lambda s: (s.rstrip(".,?!;:"), s[len(s.rstrip(".,?!;:")):])
    out, i = [], 0
    while i < len(ws):
        hit = False
        for n in (3, 2):
            if i + n > len(ws):
                continue
            parts = [split(ws[i + q]["w"]) for q in range(n)]
            key = " ".join(p[0].lower() for p in parts)
            if key not in cum:
                continue
            rep = cum[key].split()
            if len(rep) > n:
                rep = rep[:n - 1] + [" ".join(rep[n - 1:])]
            for q, r in enumerate(rep):
                y = dict(ws[i + q])
                if q == 0 and parts[0][0][:1].isupper():
                    r = r[:1].upper() + r[1:]
                if q == len(rep) - 1:
                    y["e"] = ws[i + n - 1]["e"]
                    y["w"] = r + parts[n - 1][1]
                else:
                    y["w"] = r + parts[q][1]
                out.append(y)
            i += n
            hit = True
            break
        if hit:
            continue
        x = dict(ws[i])
        core, tail = split(x["w"])
        if core in one:
            x["w"] = one[core] + tail
        out.append(x)
        i += 1
    return out


# ───────────── 19/11 (lần E): SỬA SUB BỀN — `subs.py sua` ghi _work\sua_sub.json, build áp lại mỗi lần ─────────────
SUA = "sua_sub.json"


def _n(t):
    import re
    return re.sub(r"[^\w]", "", t.lower())


def doc_segs(w):
    segs = json.loads((Path(w) / "segments.json").read_text(encoding="utf-8"))
    return segs["segments"] if isinstance(segs, dict) else segs


def ra_nguon(segs, t):
    """mốc bản cắt → mốc nguồn (None nếu ngoài mọi đoạn)."""
    for g in segs:
        if g["out_s"] - 1e-6 <= t <= g["out_e"] + 1e-6:
            return round(g["src_s"] + t - g["out_s"], 3)
    return None


def ra_cat(segs, x):
    """mốc nguồn → mốc bản cắt trên timeline HIỆN TẠI (None nếu mốc đã bị cắt bỏ)."""
    for g in segs:
        if g["src_s"] - 1e-6 <= x <= g["src_e"] + 1e-6:
            return round(g["out_s"] + x - g["src_s"], 3)
    return None


def sha_wf(w):
    import hashlib
    f = Path(w) / "words_final.json"
    return hashlib.sha256(f.read_bytes()).hexdigest()[:16] if f.exists() else None


def kiem_sha(w):
    """words_final.json bị sửa NGOÀI subs.py (build/sua) → trả dòng lỗi; chưa có dấu (dữ liệu cũ) → None."""
    f = Path(w) / "words_final.sha"
    if not f.exists() or not (Path(w) / "words_final.json").exists():
        return None
    if f.read_text(encoding="utf-8").strip() != sha_wf(w):
        return ("words_final.json bị SỬA TAY (ngoài subs.py build / sua) — cấm: sửa sub bằng `subs.py sua` "
                "(bền qua mọi lần dựng lại), rồi chang_b.py --tu subs")
    return None


def viet_wf(w, ws, in_day=False):
    w = Path(w)
    (w / "words_final.json").write_text(json.dumps({"words": ws}, ensure_ascii=False, indent=1), encoding="utf-8")
    rows, line, t0 = [], [], 0.0
    for x in ws:
        line.append(x["w"])
        if x["w"][-1:] in ".?!":
            rows.append(f"[{int(t0 // 60)}:{t0 % 60:04.1f}] {' '.join(line)}"); line = []
            t0 = x["e"]
    if line:
        rows.append(f"[{int(t0 // 60)}:{t0 % 60:04.1f}] {' '.join(line)}")
    (w / "words_final.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (w / "words_final.sha").write_text(sha_wf(w), encoding="utf-8")
    if in_day:
        print("\n".join(rows))
    return rows


def _co_moc(s):
    if "@" not in s:
        return None
    m = s.rsplit("@", 1)[1]
    try:
        a, b = (float(v) for v in m.split("-"))
        return s.rsplit("@", 1)[0], a, b
    except ValueError:
        return None


def _token(s, segs):
    """'chữ' hoặc 'chữ@a-b' (mốc BẢN CẮT) → {w, src_s, src_e} (mốc lưu theo NGUỒN)."""
    m = _co_moc(s)
    if m:
        return {"w": m[0], "src_s": ra_nguon(segs, m[1]), "src_e": ra_nguon(segs, m[2])}
    return {"w": s, "src_s": None, "src_e": None}


def _rai(toks, s0, e0):
    """gán mốc: chữ có mốc giữ nguyên; các chữ trống mốc liền nhau chia khoảng trống theo độ dài chữ."""
    out, i = [dict(t) for t in toks], 0
    while i < len(out):
        if out[i].get("s") is not None:
            i += 1; continue
        j = i
        while j < len(out) and out[j].get("s") is None:
            j += 1
        a = out[i - 1]["e"] if i else s0
        b = out[j]["s"] if j < len(out) else e0
        b = max(b, a + 0.08 * (j - i))
        wt = [len(_n(out[q]["w"])) + 1 for q in range(i, j)]
        t = a
        for q, k in zip(range(i, j), wt):
            dd = (b - a) * k / sum(wt)
            out[q]["s"], out[q]["e"] = round(t, 2), round(t + dd, 2); t += dd
        i = j
    return out


def _co_san(ws, moi, t, tam=1.5, nguyen_van=False):
    """moi đã có quanh t? nguyen_van: so cả dấu câu + hoa thường (bản sửa chỉ dấu câu / tên riêng)."""
    f = (lambda x: x.strip()) if nguyen_van else _n
    m = [f(x["w"]) for x in moi]
    for i in range(len(ws) - len(m) + 1):
        if abs(ws[i]["s"] - t) <= tam and [f(x["w"]) for x in ws[i:i + len(m)]] == m:
            return i
    return None


def _chi_dau(e):
    """mục sửa chỉ đổi dấu câu / hoa thường (chữ giống hệt khi bỏ dấu)."""
    return e["loai"] == "thay" and [_n(c) for c in e["cu"].split()] == [_n(x["w"]) for x in e["moi"]]


def ap_mot(ws, e, segs):
    """áp 1 mục sửa lên danh sách chữ (timeline hiện tại) → (ws mới, 'áp' | 'đã có' | lý do không áp)."""
    t = ra_cat(segs, e["src"])
    if t is None:
        return ws, f"mốc nguồn {e['src']:.2f}s đã bị cắt bỏ"
    moi = []
    for x in e["moi"]:
        a = ra_cat(segs, x["src_s"]) if x.get("src_s") is not None else None
        b = ra_cat(segs, x["src_e"]) if x.get("src_e") is not None else None
        ok = a is not None and b is not None
        moi.append({"w": x["w"], "s": a if ok else None, "e": b if ok else None})
    if _co_san(ws, moi, t, nguyen_van=_chi_dau(e)) is not None:   # lần nghe mới đã ĐÚNG sẵn → không áp ("description description")
        return ws, "đã có"
    if e["loai"] == "thay":
        cu = [_n(c) for c in e["cu"].split()]
        ung = [i for i in range(len(ws) - len(cu) + 1)
               if [_n(x["w"]) for x in ws[i:i + len(cu)]] == cu and abs(ws[i]["s"] - t) <= 1.0]
        if not ung:
            return ws, ("đã có" if _co_san(ws, moi, t, nguyen_van=_chi_dau(e)) is not None else
                        f"không thấy \"{e['cu']}\" quanh @{t:.2f}s bản cắt")
        i = min(ung, key=lambda q: abs(ws[q]["s"] - t))
        old = ws[i:i + len(cu)]
        if len(moi) == len(old) and all(x["s"] is None for x in moi):     # chữ / dấu câu / tên riêng: giữ mốc từng chữ
            new = [dict(o, w=x["w"]) for o, x in zip(old, moi)]
        else:
            new = _rai(moi, old[0]["s"], old[-1]["e"])
        return ws[:i] + new + ws[i + len(cu):], "áp"
    if _co_san(ws, moi, t) is not None:                                  # chen
        return ws, "đã có"
    k = next((q for q, x in enumerate(ws) if x["s"] >= t - 0.01), len(ws))
    e0 = ws[k]["s"] if k < len(ws) else t + 0.35 * len(moi)
    out = sorted(ws[:k] + _rai(moi, t, max(e0, t + 0.1)) + ws[k:], key=lambda x: x["s"])
    for p, q in zip(out, out[1:]):
        if p["e"] > q["s"]:
            p["e"] = max(p["s"], q["s"])
    return out, "áp"


def ap_sua(w, ws, segs=None, in_ra=True):
    """build gọi: áp lại MỌI mục trong sua_sub.json lên bản sub vừa dựng (từ lần nghe mới) → ws; ghi ap_cuoi."""
    f = Path(w) / SUA
    if not f.exists():
        return ws
    d = json.loads(f.read_text(encoding="utf-8"))
    segs = segs or doc_segs(w)
    kq = {}
    for e in d.get("muc", []):
        ws, r = ap_mot(ws, e, segs)
        kq[str(e["id"])] = r
        if in_ra and r not in ("áp", "đã có"):
            print(f"!! SỬA SUB #{e['id']} KHÔNG ÁP ĐƯỢC ({r}): \"{e.get('cu', '')}\" → \"{' '.join(x['w'] for x in e['moi'])}\""
                  " — xem `subs.py sua <W> --xem`")
    d["ap_cuoi"] = {"luc": __import__("time").strftime("%Y-%m-%dT%H:%M:%S"), "kq": kq}
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    if in_ra and kq:
        print(f"sửa sub bền ({SUA}): {sum(v in ('áp', 'đã có') for v in kq.values())}/{len(kq)} mục áp lại")
    return ws


def kiem_sua(w):
    """chang_b kiem (đo ĐỘC LẬP, không tin ap_cuoi): mỗi mục sửa phải có mặt trong words_final.json → [dòng !!]."""
    w = Path(w)
    f = w / SUA
    if not f.exists() or not (w / "words_final.json").exists():
        return []
    ws = json.loads((w / "words_final.json").read_text(encoding="utf-8"))["words"]
    segs, loi = doc_segs(w), []
    for e in json.loads(f.read_text(encoding="utf-8")).get("muc", []):
        t = ra_cat(segs, e["src"])
        if t is None:
            loi.append(f"!! TC-14 sửa sub #{e['id']}: mốc nguồn {e['src']:.2f}s đã bị cắt — bỏ mục: `subs.py sua <W> --bo {e['id']}`")
        elif _co_san(ws, e["moi"], t, nguyen_van=_chi_dau(e)) is None:
            loi.append(f"!! TC-14 sửa sub #{e['id']} MẤT trong words_final.json @{t:.2f}s: \"{' '.join(x['w'] for x in e['moi'])}\"")
    return loi


def tu_kich_ban(w):
    f = Path(w) / "kich_ban.json"
    if not f.exists():
        return None
    import re
    kb = json.loads(f.read_text(encoding="utf-8"))
    return {_n(t) for c in kb.get("cau", []) for t in re.split(r"[\s/>(),\"“”]+", c.get("text", "")) if _n(t)}


def sua(w):
    """subs.py sua <W> --thay <t> "<chữ cũ>" "<chữ mới>" --ly-do "…" | --chen <t> "<chữ mới>" --ly-do "…" | --xem | --bo <id>
    t = mốc BẢN CẮT (words_final.txt / số đo); lưu theo MỐC NGUỒN → còn đúng khi mã cắt đổi. Chữ mới có thể kèm mốc bản cắt:
    "description.@118.40-118.88". Thay cùng số chữ, không kèm mốc = giữ mốc từng chữ (dấu câu, tên riêng, chính tả)."""
    w = Path(w)
    f = w / SUA
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {
        "_ghi_chu": "SỬA SUB BỀN (subs.py sua) — khóa theo MỐC NGUỒN; subs.py build áp lại sau MỖI lần dựng sub (kể cả khi mã cắt "
                    "đổi và nghe lại). Không sửa tay file này / words_final.json.", "muc": []}
    if "--xem" in sys.argv:
        segs = doc_segs(w)
        for e in d["muc"]:
            t = ra_cat(segs, e["src"])
            print(f"#{e['id']} {e['loai']} @{'cắt bỏ' if t is None else f'{t:.2f}s'} (nguồn {e['src']:.2f}) "
                  f"\"{e.get('cu', '')}\" → \"{' '.join(x['w'] for x in e['moi'])}\" — {e['ly_do']} "
                  f"[lần áp cuối: {(d.get('ap_cuoi') or {}).get('kq', {}).get(str(e['id']), '—')}]")
        return print(f"{len(d['muc'])} mục · {f}")
    if "--bo" in sys.argv:
        k = int(arg("--bo", "0"))
        d["muc"] = [e for e in d["muc"] if e["id"] != k]
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        return print(f"đã bỏ mục #{k} (sub hiện tại chưa đổi — chạy chang_b.py --tu subs để dựng lại)")
    loai = "thay" if "--thay" in sys.argv else "chen" if "--chen" in sys.argv else None
    ly = arg("--ly-do", "")
    if not loai or not ly:
        sys.exit("!! TỪ CHỐI: cần --thay <t> \"<chữ cũ>\" \"<chữ mới>\" hoặc --chen <t> \"<chữ mới>\", kèm --ly-do \"<bằng chứng: "
                 "file nghe / kịch bản>\"")
    hong = kiem_sha(w)
    if hong:
        sys.exit("!! TỪ CHỐI: " + hong)
    i0 = sys.argv.index("--" + loai)
    t = float(sys.argv[i0 + 1])
    cu = sys.argv[i0 + 2] if loai == "thay" else ""
    moi_s = (sys.argv[i0 + 3] if loai == "thay" else sys.argv[i0 + 2]).split()
    segs = doc_segs(w)
    src = ra_nguon(segs, t)
    if src is None:
        sys.exit(f"!! TỪ CHỐI: @{t}s ngoài bản cắt")
    moi = [_token(s, segs) for s in moi_s]
    if any(_co_moc(s) and (x["src_s"] is None or x["src_e"] is None) for x, s in zip(moi, moi_s)):
        sys.exit("!! TỪ CHỐI: mốc kèm chữ mới nằm ngoài bản cắt")
    nc = len(cu.split())
    if nc > 8 or len(moi) > nc + 6 or not moi:
        sys.exit("!! TỪ CHỐI: mỗi lệnh sửa ≤ 8 chữ cũ và thêm ≤ 6 chữ — nhiều chỗ thì chạy nhiều lệnh (mỗi chỗ 1 lý do)")
    kb = tu_kich_ban(w)
    if kb is not None:
        la = [x["w"] for x in moi if _n(x["w"]) and _n(x["w"]) not in kb and _n(x["w"]) not in {_n(c) for c in cu.split()}]
        if la:
            print(f"?  chữ mới KHÔNG có trong kịch bản: {', '.join(la)} — chỉ sửa theo TIẾNG NÓI THẬT (đã nghe), ghi bằng chứng ở --ly-do")
    e = {"id": max([x["id"] for x in d["muc"]] + [0]) + 1, "loai": loai, "src": src, "cu": cu, "moi": moi, "ly_do": ly,
         "luc": __import__("time").strftime("%Y-%m-%dT%H:%M:%S")}
    ws = json.loads((w / "words_final.json").read_text(encoding="utf-8"))["words"]
    n0 = len(ws)
    ws2, r = ap_mot(ws, e, segs)
    if r not in ("áp", "đã có"):
        near = " ".join(f"{x['w']}@{x['s']:.2f}" for x in ws if abs(x["s"] - t) <= 1.5)
        sys.exit(f"!! TỪ CHỐI: {r}. Chữ sub quanh @{t}s: {near}")
    d["muc"].append(e)
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    viet_wf(w, ws2)
    gan = " ".join(x["w"] for x in ws2 if abs(x["s"] - t) <= 2.0)
    print(f"sửa sub #{e['id']} ({r}): \"{cu}\" → \"{' '.join(x['w'] for x in moi)}\" @{t:.2f}s bản cắt = {src:.2f}s nguồn · "
          f"số chữ sub {n0} → {len(ws2)} (Δ{len(ws2) - n0:+d})\n  quanh mốc: {gan}\n  lưu bền: {f} (build áp lại mỗi lần)"
          f"\n→ chạy `chang_b.py \"{w}\" --tu phu_sub` (chỉ đổi sub) — KHÔNG sửa tay words_final.json")


def _tg(t):
    t = max(0.0, t)
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def cau_srt(ws, max_chu=80, max_giay=6.0, ngat=0.8):
    """gom words_final thành dòng phụ đề YouTube: hết câu (. ? !) / > max_chu ký tự / > max_giay / lặng > ngat → dòng mới;
    sau dấu phẩy mà dòng đã > 60 % max_chu cũng xuống dòng; dòng > 42 ký tự tách 2 hàng ở khoảng trắng gần giữa nhất
    (chuẩn phụ đề YouTube: ≤ 2 hàng × ~42 ký tự). → [(bắt đầu, kết thúc, chữ)]."""
    ra, cur = [], []

    def chot():
        if cur:
            ra.append([cur[0]["s"], cur[-1]["e"], " ".join(x["w"] for x in cur)])
            cur.clear()

    for x in ws:
        if not str(x.get("w", "")).strip():
            continue
        if cur:
            dai = len(" ".join(y["w"] for y in cur)) + 1 + len(x["w"])
            if (cur[-1]["w"][-1:] in ".?!" or dai > max_chu or x["e"] - cur[0]["s"] > max_giay
                    or x["s"] - cur[-1]["e"] > ngat
                    or (cur[-1]["w"][-1:] in ",;:" and dai - len(x["w"]) > 0.6 * max_chu)):
                chot()
        cur.append(x)
    chot()
    for i, c in enumerate(ra):                     # giữ dòng trên màn hình đủ đọc: kéo đuôi ≤ 0,4 s, không chồng dòng sau
        nxt = ra[i + 1][0] if i + 1 < len(ra) else c[1] + 1.0
        c[1] = max(c[1], min(max(c[1] + 0.4, c[0] + 0.8), nxt - 0.05))
        t = c[2]
        if len(t) > 42:
            cach = [j for j, ch in enumerate(t) if ch == " "]
            if cach:
                k = min(cach, key=lambda j: abs(j - len(t) / 2))
                c[2] = t[:k] + "\n" + t[k + 1:]
    return ra


def srt(w, out=None):
    """(29/11, chủ kênh chốt) phụ đề .srt cho YouTube thay sub in vào hình — từ words_final.json (đã soát TC-14, cùng
    timeline bản cắt = final). Mặc định ghi <thư mục kết quả>/<tên>_sub.srt (tên = tên file voice, không có thì tên thư mục)."""
    w = Path(w)
    ws = json.loads((w / "words_final.json").read_text(encoding="utf-8"))["words"]
    if out is None:
        v = sorted(w.parent.glob("*_voice.wav"))
        ten = v[0].stem[: -len("_voice")] if v else w.parent.name
        out = w.parent / f"{ten}_sub.srt"
    out = Path(out)
    for cu in w.parent.glob("*_sub.srt"):           # tên thư mục đổi giữa chừng → không để 2 file phụ đề
        if cu.resolve() != out.resolve():
            cu.unlink()
    ds = cau_srt(ws)
    out.write_text("".join(f"{i}\n{_tg(a)} --> {_tg(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(ds, 1)), encoding="utf-8")
    print(f"phụ đề .srt: {len(ds)} dòng, {len(ws)} chữ → {out}")
    return out


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("build", "nghe", "sua", "srt"):
        sys.exit(__doc__)
    w = Path(sys.argv[2])
    if sys.argv[1] == "nghe":
        return nghe(w)
    if sys.argv[1] == "sua":
        return sua(w)
    if sys.argv[1] == "srt":
        return srt(w, arg("-o", None))
    video = w / arg("--video", "cut_16x9_enh.mp4")
    raw = w / "cut_words_lv3.json"
    old = json.loads(raw.read_text(encoding="utf-8")) if raw.exists() else {}
    if "--force" not in sys.argv and old.get("ma_cat") == ma_cat(w):
        print(f"dùng lại bản nghe kỹ large-v3 (mã cắt {old['ma_cat']} không đổi, nguồn {old.get('nguon')})")
    else:
        if old:
            print("mã cắt đã đổi (hoặc --force) → nghe lại large-v3 trên video")
        subprocess.run([sys.executable, str(SKILL / "scripts" / "sm_overlay.py"), "transcribe", str(video),
                        "-o", str(raw), "--model", "large-v3"], check=True, stdout=subprocess.DEVNULL)
        d = json.loads(raw.read_text(encoding="utf-8"))
        d["ma_cat"], d["nguon"] = ma_cat(w), video.name
        raw.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding="utf-8")
    ws = json.loads(raw.read_text(encoding="utf-8"))["words"]
    dic = json.loads((SKILL / "references" / "sua-chinh-ta.json").read_text(encoding="utf-8"))
    ws = fix_spelling(ws, dic)

    # 3. bù câu bị mất
    segs = json.loads((w / "segments.json").read_text(encoding="utf-8"))
    segs = segs["segments"] if isinstance(segs, dict) else segs
    med = json.loads((w / "med_words.json").read_text(encoding="utf-8"))["words"] if (w / "med_words.json").exists() else []
    # bỏ chữ ảo của medium: độ dài 0 hoặc mốc không tăng (hallucination lặp "các thông tin dữ liệu khác" ×3 cùng 1 mốc)
    clean, last = [], -1.0
    for x in med:
        if x["e"] - x["s"] > 0.01 and x["s"] > last:
            clean.append(x); last = x["s"]
    med = clean
    added = []
    for k, g in enumerate(segs):
        off = g["out_s"] - g["src_s"]
        src = [{"w": x["w"], "s": round(x["s"] + off, 2), "e": round(min(x["e"] + off, g["out_e"]), 2)}
               for x in med if g["src_s"] <= x["s"] < g["src_e"] - 0.05]
        # chữ medium không có chữ sub nào phủ (±0.3s) = sub bị nuốt; gom cụm ≥ 2 chữ liền nhau rồi chèn
        miss = [x for x in src if not any(y["s"] - 0.3 < x["e"] and x["s"] < y["e"] + 0.3 for y in ws)]
        groups, cur = [], []
        for x in miss:
            if cur and src.index(x) != src.index(cur[-1]) + 1:
                groups.append(cur); cur = []
            cur.append(x)
        if cur:
            groups.append(cur)
        norm = lambda t: t.rstrip(".,?!;:").lower()
        for grp in groups:
            if len(grp) < 2:
                continue
            # kéo dài cụm tới hết câu bị nuốt: chữ medium kế tiếp mà chữ sub chồng lên nó KHÁC chữ → vẫn là phần mất
            j = src.index(grp[-1]) + 1
            while j < len(src):
                ov = [y for y in ws if y["s"] < src[j]["e"] and src[j]["s"] < y["e"]]
                if ov and any(norm(y["w"]) == norm(src[j]["w"]) for y in ov):
                    break
                grp.append(src[j]); j += 1
            grp = fix_spelling(grp, dic)
            end = grp[-1]["e"]
            for y in ws:                            # chữ sub sau đó mà bị đặt sớm chồng lên cụm → dời ra sau
                if grp[0]["s"] <= y["s"] < end:
                    y["s"] = end; y["e"] = max(y["e"], end + 0.05)
            ws += grp
            added.append((k, grp[0]["s"], " ".join(x["w"] for x in grp)))
    ws.sort(key=lambda x: x["s"])

    # 4. dời chữ ra khỏi khoảng lặng
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.float32)
    n = len(a) // int(SR * HOP)
    db = 20 * np.log10(np.sqrt((a[:n * int(SR * HOP)].reshape(n, -1) ** 2).mean(1)) + 1e-9)
    thr = np.percentile(db, 10) + 0.35 * (np.percentile(db, 90) - np.percentile(db, 10))
    # 3b. (17/11) bỏ CHỮ ẢO trên quãng lặng (cụm ≥ 3 chữ / chữ dài 0 s) + báo mất dấu câu
    drop = canh_bao(w, ws, db)
    ws = [x for x in ws if x not in drop]
    if thieu_dau_cau(ws, med_trong_cat(w)):
        nd = bu_dau_cau(w, ws)
        con = thieu_dau_cau(ws, med_trong_cat(w))
        print(f"bù dấu câu từ medium nguồn: +{nd} dấu → {'VẪN ' + con if con else 'đủ'}")
    # 3c. (18/11, 9a) có KỊCH BẢN → thêm dấu chấm / phẩy của kịch bản ở chỗ chữ nói khớp chữ kịch bản (chỉ THÊM, không bỏ dấu
    # nào) — AB3: agent edit thêm tay ~10 dấu × 3 lần build
    if (w / "kich_ban.json").exists():
        try:
            from dau_cau import y_kich_ban, hoa_dau_cau, ten_rieng
            kb, them = y_kich_ban(ws, w), 0
            rieng = ten_rieng(ws, w)
            for i, (x, y) in enumerate(zip(ws, kb)):
                if x["w"][-1:] in ".?!,;:…":
                    continue
                if y is None and hoa_dau_cau(ws, i, rieng):     # large-v3 bỏ dấu chấm nhưng viết HOA chữ đầu câu sau
                    y = (True, ".")
                if not y:
                    continue
                if y[0]:
                    x["w"] += y[1] or "."; them += 1
                elif y[1] == ",":
                    x["w"] += ","; them += 1
            if them:
                print(f"dấu câu theo kịch bản: +{them} dấu")
        except Exception as ex:
            print(f"?  dấu câu theo kịch bản lỗi ({type(ex).__name__}: {ex}) — bỏ qua")
    moved = 0
    for x in ws:
        i, j = int(x["s"] / HOP), int(x["e"] / HOP)
        k = i
        while k < min(j, n) and db[k] < thr:
            k += 1
        if k - i >= 20 and k < j:          # ≥ 0.2s lặng ở đầu chữ
            x["s"] = round(k * HOP, 2); moved += 1
    # 5. (19/11, lần E) áp lại MỌI bản sửa sub bền (subs.py sua) — mốc nguồn → timeline hiện tại
    ws = sorted(ap_sua(w, ws, segs), key=lambda x: x["s"])
    for p, q in zip(ws, ws[1:]):
        if p["e"] > q["s"]:
            p["e"] = q["s"]

    for k, t, txt in added:
        print(f"!! BÙ CÂU đoạn {k} @{t:.1f}s (sub thiếu, lấy chữ medium — RÀ CHÍNH TẢ): {txt}")
    rows = viet_wf(w, ws, "--day-du" in sys.argv)
    print(f"subs: {len(ws)} chữ, {len(rows)} câu, bù {len(added)} câu, dời {moved} chữ khỏi khoảng lặng → {w / 'words_final.json'}"
          f"\n  toàn văn (đọc soát như người xem): {w / 'words_final.txt'}")


if __name__ == "__main__":
    main()
