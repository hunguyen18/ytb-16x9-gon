"""ranges — sửa keep_ranges trong cut.json bằng lệnh, không sửa JSON tay (bài học 2026-11-13: sửa tay dễ lệch mép,
quên tách đoạn, và bị `wordsnap` ghi đè mất).

    python ranges.py list  <work>                   # keep_ranges + lời (med_words) từng vùng
    python ranges.py cut   <work> A B [--tight] [--note "..."]
        bỏ quãng nguồn [A, B] (vấp, nói hụt, chỗ ngừng). Vùng giữ chứa A..B bị tách đôi.
        --tight : chỗ NGẮT GIỮA CÂU (chủ kênh không muốn nghe khoảng nghỉ): mép bám sát tiếng (±0.02s) để engine
                  KHÔNG đệm thêm 0.1s mỗi bên → còn ~0.12–0.18s, nghe như nói liền (mép sau lùi thêm 0,07 s
                  trước tiếng để giữ phụ âm vô thanh đầu chữ — 17/11). Không dùng --tight cho mối
                  giữa 2 câu (ở đó cần nhịp nghỉ tự nhiên).
    python ranges.py apply <work>                   # áp lại mọi lệnh cut đã lưu (cut.json "range_edits") — chạy SAU
                                                    #   mỗi lần `cut_qa.py wordsnap` (wordsnap ghi đè keep_ranges)
"""
import json, sys
from pathlib import Path
import numpy as np

HOP = 0.01
TIGHT_BACK = 0.07     # giây — giữ phụ âm vô thanh đầu chữ sau mép --tight


def load(w):
    c = json.loads((w / "cut.json").read_text(encoding="utf-8"))
    return c


def save(w, c):
    (w / "cut.json").write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")


def tight_edges(w, a, b):
    db = np.load(w / "envelope.npy")
    thr = json.loads((w / "chunks.json").read_text(encoding="utf-8"))["threshold_db"]
    i = int(round(a / HOP))
    while i > 0 and db[i] <= thr:          # lùi về cuối tiếng trước
        i -= 1
    j = int(round(b / HOP))
    while j < len(db) - 1 and db[j] <= thr:  # tiến tới đầu tiếng sau
        j += 1
    # 17/11 (IMG_0166 "ạo thêm"): mép SAU lùi thêm TIGHT_BACK trước điểm vượt ngưỡng — phụ âm vô thanh đầu chữ (t, k, h, s)
    # nằm DƯỚI ngưỡng −62 dB nên bám sát ngưỡng là cắt mất. Agent edit lần IMG_0166 đã chỉnh tay đúng như vậy.
    a2, b2 = round(i * HOP + 0.02, 3), round(max(i * HOP + 0.04, j * HOP - 0.02 - TIGHT_BACK), 3)
    # Bẫy (15/11): mép trùng/vượt ranh giới câu (chunk) → engine coi là mép lặng tự nhiên, đệm PAD 0.1s mỗi bên → chỗ
    # ngắt còn ~0.2s. Dời mép vào TRONG câu 0.01s để engine coi là mép cắt giữa câu (không đệm thêm).
    chunks = json.loads((w / "chunks.json").read_text(encoding="utf-8"))["chunks"]
    for c in chunks:
        if c["s"] < a2 - 0.02 <= c["e"] + 0.05 and a2 >= c["e"] - 0.005:
            a2 = round(c["e"] - 0.01, 3)
        if c["s"] - 0.05 <= b2 + 0.02 < c["e"] and b2 <= c["s"] + 0.005:
            b2 = round(c["s"] + 0.01, 3)
    return a2, b2


def apply_cut(kr, a, b):
    out = []
    for s, e in kr:
        if b <= s or a >= e:
            out.append([s, e]); continue
        if a > s + 0.02:
            out.append([s, round(a, 3)])
        if b < e - 0.02:
            out.append([round(b, 3), e])
    return out


def words(w):
    p = w / "med_words.json"
    return json.loads(p.read_text(encoding="utf-8"))["words"] if p.exists() else []


def main():
    cmd, w = sys.argv[1], Path(sys.argv[2])
    c = load(w)
    if "keep_ranges" not in c:
        sys.exit("cut.json chưa có keep_ranges — chạy cut_qa.py wordsnap trước")
    if cmd == "list":
        ws = words(w)
        for k, (s, e) in enumerate(c["keep_ranges"]):
            t = " ".join(x["w"] for x in ws if s <= x["s"] < e)
            print(f"{k:3d} [{s:8.2f} → {e:8.2f}] ({e - s:5.2f}s)  {t}")
        return
    if cmd == "cut":
        a, b = float(sys.argv[3]), float(sys.argv[4])
        tight = "--tight" in sys.argv
        note = sys.argv[sys.argv.index("--note") + 1] if "--note" in sys.argv else ""
        if tight:
            a, b = tight_edges(w, a, b)
        # phần tử thứ 4 "tight" → cut_qa edges biết mép này CỐ Ý sát tiếng, không báo "cắt giữa tiếng" (5.1, 16/11)
        c.setdefault("range_edits", []).append([a, b, note] + (["tight"] if tight else []))
        c["keep_ranges"] = apply_cut(c["keep_ranges"], a, b)
        if note:
            c.setdefault("_notes", {})[f"{a:.2f}-{b:.2f}"] = note
        save(w, c)
        print(f"bỏ [{a:.2f}, {b:.2f}]{' (tight)' if tight else ''} → {len(c['keep_ranges'])} vùng giữ")
        return
    if cmd == "apply":
        for e in c.get("range_edits", []):
            a, b = e[0], e[1]
            c["keep_ranges"] = apply_cut(c["keep_ranges"], a, b)
        save(w, c)
        print(f"áp lại {len(c.get('range_edits', []))} lệnh cut → {len(c['keep_ranges'])} vùng giữ")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
