#!/usr/bin/env python3
"""retime — DỜI MỐC beats.json sau khi gói bàn giao đổi lời / timeline (luồng 16/11: agent minh họa viết kịch bản SONG SONG
lúc chủ kênh chưa duyệt, trên words_final lúc đầu; chủ kênh góp ý cắt → agent edit cắt lại → words_final đổi).

  python retime.py <project>            # project = <W>/anim

Đọc _cut/words_final_luc_dau.json (bản lúc viết kịch bản, anim.py prep --som chụp lại) và _cut/words_final.json (bản ĐÃ
KHÓA). Gióng chữ hai bản (difflib trên chữ đã chuẩn hóa) → mỗi mép beat (start_cut / end_cut) dời theo chữ gần nhất còn
khớp ở cả hai bản. Mép liền nhau vẫn liền nhau; beat đầu bắt đầu ở 0, beat cuối hết ở cuối video. Sao lưu
beats_truoc_retime.json. Sau đó: python frames.py <project> (f0/f1) → npm run sync && npm run verify.
In: mỗi beat dời bao nhiêu giây; "!!" khi beat chứa câu thêm/bỏ/đổi lời (anim.py khoa đã in) → XEM LẠI cảnh đó.
"""
import difflib
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path


def norm(w):
    return re.sub(r"[^\w]", "", w.lower())


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    P = Path(sys.argv[1])
    ma = hashlib.sha256((P / "_cut" / "words_final.json").read_bytes()).hexdigest()[:16]
    done = P / "_cut" / "retime_xong.txt"
    if done.exists() and done.read_text(encoding="utf-8").strip() == ma:
        print("retime: đã dời mốc theo đúng bản khóa này rồi — bỏ qua (chạy 2 lần sẽ dời gấp đôi)"); return
    old = json.loads((P / "_cut" / "words_final_luc_dau.json").read_text(encoding="utf-8"))["words"]
    new = json.loads((P / "_cut" / "words_final.json").read_text(encoding="utf-8"))["words"]
    sm = difflib.SequenceMatcher(None, [norm(x["w"]) for x in old], [norm(x["w"]) for x in new], autojunk=False)
    pairs = []                                    # (mốc cũ, mốc mới) ở đầu + cuối mỗi chữ khớp
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            pairs.append((old[a + k]["s"], new[b + k]["s"]))
            pairs.append((old[a + k]["e"], new[b + k]["e"]))
    pairs.sort()
    dur_new = new[-1]["e"] if new else 0

    def remap(t):
        if not pairs:
            return t
        lo = max((p for p in pairs if p[0] <= t), default=pairs[0])
        hi = min((p for p in pairs if p[0] >= t), default=pairs[-1])
        if hi[0] == lo[0]:
            return lo[1] + (t - lo[0])
        r = (t - lo[0]) / (hi[0] - lo[0])
        return lo[1] + r * (hi[1] - lo[1])

    beats = json.loads((P / "beats.json").read_text(encoding="utf-8"))
    shutil.copy2(P / "beats.json", P / "beats_truoc_retime.json")
    changed = {op[1:] for op in sm.get_opcodes() if op[0] != "equal"}
    moved = 0
    for i, b in enumerate(beats):
        s0, e0 = b["start_cut"], b["end_cut"]
        s1 = 0.0 if i == 0 else beats[i - 1]["end_cut"]
        e1 = round(remap(e0), 3) if i < len(beats) - 1 else round(max(remap(e0), dur_new), 3)
        b["start_cut"], b["end_cut"] = round(s1, 3), e1
        touch = any(not (old[a2 - 1]["e"] < s0 or old[a1]["s"] > e0) if a2 > a1 else
                    (a1 < len(old) and s0 <= old[a1]["s"] <= e0) for a1, a2, _, _ in changed)
        d = max(abs(s1 - s0), abs(e1 - e0))
        if d > 0.005 or touch:
            moved += 1
            print(f"{'!!' if touch else '  '} {b['id']}: {s0:7.2f}–{e0:7.2f} → {s1:7.2f}–{e1:7.2f}"
                  + ("  (đoạn chứa lời thêm/bỏ/đổi → XEM LẠI cảnh + anchors)" if touch else ""))
    (P / "beats.json").write_text(json.dumps(beats, ensure_ascii=False, indent=1), encoding="utf-8")
    done.write_text(ma, encoding="utf-8")
    print(f"retime: {moved}/{len(beats)} beat dời mốc → {P / 'beats.json'} (sao lưu beats_truoc_retime.json)\n"
          f"  tiếp: python frames.py \"{P}\" → npm run sync && npm run verify")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
