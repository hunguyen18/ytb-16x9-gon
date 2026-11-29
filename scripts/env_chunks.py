"""env_chunks — dựng lại chunks.json theo NĂNG LƯỢNG ÂM THANH THẬT (không theo chữ máy nhận giọng).

Vì sao (bài học "cơ che input message", 2026-11-13): `cut_edit analyze` tách câu theo khoảng cách giữa các CHỮ mà
whisper nghe được. Whisper bỏ sót chữ (lần nói lại, nói nhỏ) → câu bị cắt cụt hoặc mất hẳn (VD 702–715s có 3 lần nói
"Vậy thì đối với các thành phần…" mà chunks chỉ thấy mảnh). Engine chỉ giữ tiếng NẰM TRONG chunk → mất tiếng thật.

    python env_chunks.py <work>            # sao lưu chunks.json → chunks_words_based.json, ghi chunks.json + chunks_env.txt

Cần: <work>/envelope.npy, chunks.json (từ analyze), med_words.json (tùy chọn — chỉ để in chữ cho dễ đọc).
"""
import json, sys
from pathlib import Path
import numpy as np

HOP, MIN_PAUSE, MIN_SPEECH = 0.01, 0.60, 0.12


def main():
    w = Path(sys.argv[1])
    cj = json.loads((w / "chunks.json").read_text(encoding="utf-8"))
    thr = cj["threshold_db"]
    db = np.load(w / "envelope.npy")
    sp = db > thr
    runs, i, n = [], 0, len(sp)
    while i < n:
        if sp[i]:
            j = i
            while j < n and sp[j]:
                j += 1
            runs.append([i * HOP, j * HOP]); i = j
        else:
            i += 1
    merged = []
    for s, e in runs:
        if merged and s - merged[-1][1] < MIN_PAUSE:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    merged = [m for m in merged if m[1] - m[0] >= MIN_SPEECH]
    words = []
    if (w / "med_words.json").exists():
        words = json.loads((w / "med_words.json").read_text(encoding="utf-8"))["words"]
    elif (w / "src_words.json").exists():
        words = json.loads((w / "src_words.json").read_text(encoding="utf-8"))["words"]
    ch = [{"i": k, "s": round(s, 2), "e": round(e, 2),
           "text": " ".join(x["w"] for x in words if s - 0.1 <= x["s"] < e)} for k, (s, e) in enumerate(merged)]
    bak = w / "chunks_words_based.json"
    if not bak.exists():
        bak.write_text((w / "chunks.json").read_text(encoding="utf-8"), encoding="utf-8")
    cj["chunks"] = ch
    cj["by"] = "energy"
    (w / "chunks.json").write_text(json.dumps(cj, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"#{c['i']:>3} [{c['s']:7.2f} → {c['e']:7.2f}] ({c['e'] - c['s']:4.1f}s)  {c['text']}" for c in ch]
    (w / "chunks_env.txt").write_text("\n".join(lines), encoding="utf-8")
    (w / "chunks.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(ch)} câu theo năng lượng (ngưỡng {thr:.1f} dB) → chunks.json / chunks.txt  (bản theo chữ: {bak.name})")


if __name__ == "__main__":
    main()
