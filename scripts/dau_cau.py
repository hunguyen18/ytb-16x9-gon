#!/usr/bin/env python3
r"""dau_cau — DẤU CÂU cho chang_a theo THỨ TỰ NGUỒN (bước 5b, 18/11). large-v3 đặt dấu chấm / phẩy không đáng tin (từng làm
chang_a coi câu cụt là "câu trọn", tách cụm sai) → mỗi chỗ giữa 2 chữ quyết "có hết câu không" theo nguồn ưu tiên:

  1. KỊCH BẢN (<W>/kich_ban.json, kich_ban.py doc): chữ nói KHỚP chữ kịch bản (gióng difflib như kich_ban.gioi) — chữ i khớp
     chữ CUỐI một câu kịch bản và chữ i+1 khớp chữ ĐẦU câu kế → HẾT CÂU (dấu của kịch bản .?!); i và i+1 khớp 2 chữ liền nhau
     TRONG một câu → KHÔNG hết câu. Chữ không khớp → kịch bản không có ý kiến.
  2. ÂM HỌC: quãng sau chữ i ≥ 0,35 s và năng lượng TẮT (≤ −45 dB) + (cao độ HẠ ≥ 8 % ở 0,15 s cuối chữ — cần --video — hoặc
     chữ cuối KÉO DÀI ≥ 1,6 × trung vị) → HẾT CÂU; quãng < 0,12 s và không tắt → KHÔNG hết câu; còn lại → không ý kiến.
  3. large-v3: dấu .?! sau chữ i (nguồn cuối, luôn có ý kiến); 18/11 (9a): mất dấu mà chữ i+1 viết HOA (không phải tên
     riêng — ten_rieng()) → HẾT CÂU. Kịch bản còn cho dấu PHẨY trong câu. Dùng ở chang_a, pauses.py (am_chua_het=False:
     bỏ ý kiến "chưa hết câu" của âm học vì pauses đã thấy lặng thật) và subs.py build (chỉ thêm dấu).
Nguồn ưu tiên nhất có ý kiến THẮNG; nguồn sau có ý kiến NGƯỢC → ghi "?" (agent edit nghe chỗ đó). Không bao giờ tự cho qua
chỗ không kiểm được.

  python dau_cau.py <W> [--video V]     # in thống kê + ≤ 15 chỗ "?" (bài thử / xem nhanh)
Dùng trong code: dau_cau.ap(ws, W, db, video=None) → (ws mới — trường "w" sửa dấu cuối + "dau_nguon", danh sách "?")
"""
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HOP = 0.01
LANG_DB = -45.0
SR = 16000
KET = ".?!"


def _n(t):
    return re.findall(r"\w+", t.lower())


def y_kich_ban(ws, W):
    """→ list[None | (True, dấu) | (False, None)] cho quãng sau mỗi chữ."""
    f = Path(W) / "kich_ban.json"
    out = [None] * len(ws)
    if not f.exists():
        return out
    cau = json.loads(f.read_text(encoding="utf-8"))["cau"]
    st, sid, slast, sdau, sphay = [], [], [], [], []
    for c in cau:
        txt = c["text"].lower()
        toks = list(re.finditer(r"\w+", txt))
        for j, m in enumerate(toks):
            st.append(m[0]); sid.append(c["i"]); slast.append(j == len(toks) - 1)
            sdau.append(c["text"].rstrip()[-1:] if c["text"].rstrip()[-1:] in KET else ".")
            # 18/11 (9a): dấu PHẨY / chấm phẩy / hai chấm / gạch ngang của kịch bản sau chữ này (trong câu)
            sphay.append(txt[m.end():].lstrip()[:1] in ",;:—–")
    ct, cw = [], []
    for k, w in enumerate(ws):
        for t in _n(w["w"]):
            ct.append(t); cw.append(k)
    # chữ nói (có thể 1 "w" nhiều token) → token kịch bản của token CUỐI / ĐẦU chữ đó
    cuoi, dau = {}, {}
    sm = difflib.SequenceMatcher(None, st, ct, autojunk=False)
    for a, b, n in sm.get_matching_blocks():
        for q in range(n):
            k = cw[b + q]
            cuoi[k] = a + q
            dau.setdefault(k, a + q)
    for i in range(len(ws) - 1):
        if i not in cuoi or i + 1 not in dau:
            continue
        x, y = cuoi[i], dau[i + 1]
        if y == x + 1 and slast[x]:
            out[i] = (True, sdau[x])
        elif y == x + 1 and sid[x] == sid[y]:
            out[i] = (False, "," if sphay[x] else None)
    return out


def _pcm(video):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32)


def _f0(x):
    """cao độ (Hz) bằng tự tương quan, None nếu không hữu thanh."""
    if len(x) < 640:
        return None
    x = x - x.mean()
    e = float(np.dot(x, x))
    if e < 1e-6:
        return None
    lo, hi = SR // 400, SR // 70
    c = np.correlate(x, x, "full")[len(x) - 1:]
    k = lo + int(np.argmax(c[lo:hi]))
    return SR / k if c[k] / e > 0.45 else None


def ha_giong(pcm, w):
    """cao độ 0,15 s cuối chữ so với phần đầu chữ: tỉ lệ (< 0,92 = HẠ) hoặc None."""
    s, e = int(w["s"] * SR), int(w["e"] * SR)
    if e - s < int(0.2 * SR) or e > len(pcm):
        return None
    cuoi = [_f0(pcm[t:t + 640]) for t in range(e - int(0.15 * SR), e - 640, 320)]
    dau_ = [_f0(pcm[t:t + 640]) for t in range(s, max(s + 1, e - int(0.15 * SR) - 640), 320)]
    cuoi = [f for f in cuoi if f]; dau_ = [f for f in dau_ if f]
    if len(cuoi) < 2 or len(dau_) < 2:
        return None
    return float(np.median(cuoi) / np.median(dau_))


def y_am_hoc(ws, db, pcm=None):
    out = [None] * len(ws)
    if db is None:
        return out
    dur = np.median([w["e"] - w["s"] for w in ws]) if ws else 0.2
    for i in range(len(ws) - 1):
        gap = ws[i + 1]["s"] - ws[i]["e"]
        a, b = int(ws[i]["e"] / HOP), int(ws[i + 1]["s"] / HOP)
        tat = b > a and b <= len(db) and float(np.min(db[a:b])) <= LANG_DB
        if gap >= 0.35 and tat:
            keo = (ws[i]["e"] - ws[i]["s"]) >= 1.6 * dur
            ha = ha_giong(pcm, ws[i]) if pcm is not None else None
            if keo or (ha is not None and ha < 0.92):
                out[i] = (True, ".")
        elif gap < 0.12 and not tat:
            out[i] = (False, None)
    return out


def ten_rieng(ws, W=None):
    """Chữ viết HOA mà là TÊN RIÊNG (không phải chữ đầu câu): có chữ hoa sau chữ cái đầu (AI, ChatGPT) · hoặc viết hoa ≥ 2 lần
    và không lần nào viết thường (Claude / "Cloth" large-v3 nghe nhầm) · hoặc kịch bản viết hoa nó giữa câu."""
    hoa, thuong = {}, set()
    for w in ws:
        for t in re.findall(r"\w+", w["w"]):
            (hoa.__setitem__(t.lower(), hoa.get(t.lower(), 0) + 1) if t[:1].isupper() else thuong.add(t.lower()))
    out = {t for t, n in hoa.items() if n >= 2 and t not in thuong}
    out |= {t.lower() for w in ws for t in re.findall(r"\w+", w["w"]) if any(c.isupper() for c in t[1:])}
    f = Path(W) / "kich_ban.json" if W else None
    if f and f.exists():
        for c in json.loads(f.read_text(encoding="utf-8"))["cau"]:
            txt = c["text"].strip()
            for m in re.finditer(r"\w+", txt):
                truoc = re.sub(r"[\s\"'(“”]+$", "", txt[:m.start()])
                # chỉ tính khi chữ đứng NGAY sau một chữ thường ("với Claude") — sau "2," / "(3)" / ":" là đầu ý, không phải tên
                if m[0][:1].isupper() and truoc[-1:].isalpha() and truoc[-1:].islower():
                    out.add(m[0].lower())
    return out


def hoa_dau_cau(ws, i, rieng):
    """18/11 (9a): large-v3 hay MẤT dấu chấm nhưng vẫn viết HOA chữ đầu câu sau ("công thức ‖ Thì ta…", "code ‖ Phục vụ…")."""
    if i + 1 >= len(ws) or ws[i]["w"][-1:] in ",;:":
        return False
    t = (re.findall(r"\w+", ws[i + 1]["w"]) or [""])[0]
    return t[:1].isupper() and not t[:1].isdigit() and t.lower() not in rieng


def ap(ws, W, db, video=None, am_chua_het=True):
    """am_chua_het=False (pauses.py): bỏ ý kiến "CHƯA hết câu" của âm học — nó đo quãng giữa 2 mốc chữ whisper (< 0,12 s), mà
    pauses đã thấy quãng lặng THẬT ≥ 0,2 s ở đó (mốc whisper kéo đuôi chữ vào lặng) → ý kiến đó sai chỗ."""
    kb = y_kich_ban(ws, W)
    pcm = _pcm(video) if video else None
    am = y_am_hoc(ws, db, pcm)
    if not am_chua_het:
        am = [y if y is None or y[0] else None for y in am]
    rieng = ten_rieng(ws, W)
    hoi, moi, dem = [], [], {"kb": 0, "am": 0, "lv3": 0}
    for i, w in enumerate(ws):
        goc = w["w"]
        lv3 = (goc[-1:] in KET, goc[-1:] if goc[-1:] in KET else None)
        if not lv3[0] and hoa_dau_cau(ws, i, rieng):
            lv3 = (True, ".")
        nguon = [("kb", kb[i]), ("am", am[i]), ("lv3", lv3)] if i < len(ws) - 1 else [("lv3", lv3)]
        co = [(t, y) for t, y in nguon if y is not None]
        ten, (het, dau) = co[0]
        # mâu thuẫn tính giữa KỊCH BẢN và ÂM HỌC (2 nguồn đo được); large-v3 thua lặng lẽ (nó là nguồn kém nhất)
        nguoc = ["am"] if ten == "kb" and i < len(am) and am[i] is not None and am[i][0] != het else []
        dem[ten] += 1
        than = re.sub(r"[.?!…]+$", "", goc) if goc[-1:] in KET or goc.endswith("...") else goc
        if goc.endswith("...") and not het:
            than = goc                      # "..." (bỏ dở) giữ nguyên — chang_a dùng làm dấu hiệu nói dở
        elif het:
            than = than + (dau or ".")
        elif dau == "," and than[-1:] not in ",;:":
            than = than + ","               # 9a: phẩy theo kịch bản (large-v3 hay mất phẩy → pauses báo nhầm "GIỮA CÂU")
        moi.append(dict(w, w=than, dau_nguon=ten))
        if nguoc and i < len(ws) - 1:
            hoi.append(f"? dấu câu @{w['e']:.2f} sau \"{goc}\": {ten} nói {'HẾT câu' if het else 'chưa hết'}, "
                       f"{'/'.join(nguoc)} nói ngược")
    return moi, hoi, dem


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    W = Path(sys.argv[1])
    if (W / "_work").is_dir() and not (W / "src_words.json").exists():
        W = W / "_work"
    v = sys.argv[sys.argv.index("--video") + 1] if "--video" in sys.argv else None
    ws = [w for w in json.loads((W / "src_words.json").read_text(encoding="utf-8"))["words"] if _n(w["w"])]
    db = np.load(W / "envelope.npy") if (W / "envelope.npy").exists() else None
    moi, hoi, dem = ap(ws, W, db, v)
    doi = sum(1 for a, b in zip(ws, moi) if (a["w"][-1:] in KET) != (b["w"][-1:] in KET))
    print(f"dau_cau: {len(ws)} chữ · nguồn kịch bản {dem['kb']} · âm học {dem['am']} · large-v3 {dem['lv3']} · "
          f"đổi dấu {doi} chỗ · {len(hoi)} chỗ ?")
    for h in hoi[:15]:
        print(h)


if __name__ == "__main__":
    main()
