"""pauses — dò CHỖ NGẮT GIỮA CÂU trên bản đã cắt (lỗi chủ kênh bắt 2026-11-13, đo được 0.24s và 0.26s: "1p36s 'mức độ … nỗ lực' có khoảng ngắt
ngắn", "1p54s 'đã làm ở … ví dụ'"). review/listen không bắt được vì khoảng ngắt < 0.6s.

    python pauses.py <work> [--video cut_16x9_preview.mp4] [--min 0.20]

In mỗi khoảng lặng ≥ --min giây: mốc trên video ra (mm:ss), mốc NGUỒN (để dùng `ranges.py cut … --tight`), độ dài,
chữ trước/sau, và nhãn:
  GIỮA CÂU  — chữ trước không có dấu câu. ≥ 0.4s → "!!" gần như chắc phải bỏ; 0.20–0.4s → "?" NGHE THỬ (`cut_qa try`)
              — chỗ tách đôi một cụm từ ("mức độ … nỗ lực", "làm ở … ví dụ") phải bỏ: `ranges.py cut A B --tight`.
              Whisper hay thiếu dấu phẩy → một số "GIỮA CÂU" thật ra là chỗ phẩy tự nhiên: nghe rồi mới quyết.
  hết câu   — sau dấu . ? ! → để nguyên (nhịp tự nhiên)
  phẩy      — sau dấu , → để nguyên trừ khi > 0.45s
Chữ (để biết dấu câu): words_final.json → nếu chưa có thì cut_words_lv3.json của `subs.py nghe` (large-v3, có dấu câu)
khi mã cắt còn khớp → cuối cùng words.json. Luồng 16/11: chạy trên bản CHỈ-TIẾNG sau `subs.py nghe`, TRƯỚC render 4K.
In gọn: chỉ dòng !! / ? + tổng kết + đường dẫn (mọi dòng ghi <work>/pauses.txt); --day-du in cả dòng thường.
--words F : dùng file chữ khác (agent soát dùng bản tự nhận giọng). --out DIR : ghi pauses.txt vào DIR (không ghi đè của agent edit).
--soat    : ngưỡng cổng 1 (cong1.py). Mặc định = ngưỡng agent edit, CHẶT HƠN ở dấu phẩy (17/11): phẩy > 0,45 s "!!", 0,40–0,45 "?".
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

SR, HOP = 16000, 0.01


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    w = Path(sys.argv[1])
    if (w / "_work").is_dir() and not (w / "cut.json").exists():   # nhận cả thư mục kết quả
        w = w / "_work"
    video = w / arg("--video", "cut_16x9_preview.mp4")
    if not video.exists():
        video = w / "cut_16x9.mp4"
    mn = float(arg("--min", "0.20"))
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.float32)
    n = len(x) // int(SR * HOP)
    fr = x[:n * int(SR * HOP)].reshape(n, -1)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    floor, loud = np.percentile(db, 10), np.percentile(db, 90)
    thr = floor + 0.35 * (loud - floor)
    quiet = db < thr
    # Nguồn chữ (sửa 17/11 — v3 lấy nhầm words_final.json CŨ sau khi đã sửa cắt → lệch timeline): bản large-v3 CÒN KHỚP mã
    # cắt trước, rồi words_final.json (chỉ khi cut_words_lv3 cùng mã cắt — build làm từ đó), cuối cùng words.json (medium).
    wf = Path(arg("--words", "")) if "--words" in sys.argv else None
    tuoi = False
    if wf is None and (w / "cut_words_lv3.json").exists():
        try:
            from subs import ma_cat
            tuoi = json.loads((w / "cut_words_lv3.json").read_text(encoding="utf-8")).get("ma_cat") == ma_cat(w)
        except Exception:
            pass
        if tuoi:
            wf = w / "cut_words_lv3.json"
    if wf is None and tuoi and (w / "words_final.json").exists():
        wf = w / "words_final.json"
    if wf is None and (w / "words.json").exists():
        wf = w / "words.json"
    soat = "--soat" in sys.argv
    words = json.loads(wf.read_text(encoding="utf-8"))["words"] if wf else []
    # 18/11 (9a): dấu câu theo NGUỒN (dau_cau.py: kịch bản → âm học → large-v3) — large-v3 mất dấu chấm / phẩy làm AB3 có 6/15
    # "? GIỮA CÂU" báo nhầm → agent edit nhờn cảnh báo, gạt cả loạt. Cả chế độ edit lẫn --soat (kịch bản là của chủ kênh,
    # không phải nhận định của agent làm → không phá độc lập). --dau-lv3: tắt (chỉ dấu của large-v3, như trước 18/11).
    dem_dau = None
    if words and "--dau-lv3" not in sys.argv:
        try:
            import dau_cau
            words, _, dem_dau = dau_cau.ap([q for q in words if dau_cau._n(q["w"])], w, db, video=video, am_chua_het=False)
        except Exception as ex:                       # không bao giờ chặn phép đo vì dau_cau — báo rồi dùng dấu large-v3
            print(f"?  dau_cau lỗi ({type(ex).__name__}: {ex}) → dùng dấu câu của large-v3")
    segs = json.loads((w / "segments.json").read_text(encoding="utf-8")) if (w / "segments.json").exists() else []
    segs = segs["segments"] if isinstance(segs, dict) else segs

    def src(t):
        for g in segs:
            if g["out_s"] <= t < g["out_e"]:
                return g["src_s"] + (t - g["out_s"])
        return None

    def near_joint(a, b):
        return any(a - 0.05 <= g["out_s"] <= b + 0.05 for g in segs[1:])

    i, rows = 0, []
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            a, b = i * HOP, j * HOP
            if b - a >= mn and a > 0.3 and b < n * HOP - 0.3:
                prev = [q for q in words if q["e"] <= a + 0.15]
                nxt = [q for q in words if q["s"] >= b - 0.15]
                pw = prev[-1]["w"] if prev else ""
                nw = nxt[0]["w"] if nxt else ""
                dn = prev[-1].get("dau_nguon", "") if prev else ""
                if pw[-1:] in ".?!":
                    kind = "hết câu"
                elif pw[-1:] in ",;:":
                    kind = "phẩy" + (" (DÀI)" if b - a > 0.45 else "")
                else:
                    kind = "GIỮA CÂU"
                sa, sb = src(a + 0.01), src(b - 0.01)
                rows.append((a, b, kind, pw, nw, sa, sb, near_joint(a, b), dn))
            i = j
        else:
            i += 1
    flag, out = 0, []
    full = "--day-du" in sys.argv
    DN = {"kb": "dấu: kịch bản", "am": "dấu: âm học", "lv3": "dấu: large-v3"}
    for a, b, kind, pw, nw, sa, sb, jt, dn in rows:
        mid = kind.startswith("GIỮA")
        # > 0.6s ở BẤT KỲ đâu (kể cả hết câu) = TC-02 → "!!" (bài thử lỗi v1: 0.62s ở 3:01.94 sau dấu chấm)
        mark = "!!" if (mid and b - a >= 0.4) or b - a > 0.6 else "? " if (mid or "DÀI" in kind) else "  "
        # Agent edit (mặc định) CHẶT HƠN cổng 1 (--soat): dấu phẩy do máy nghe đặt, bản nghe của soát có thể không có phẩy
        # → v3 lọt 3 chỗ 0,42–0,57 s "giữa 2 vế". Phẩy > 0,45 s → "!!"; phẩy 0,40–0,45 s → "?" phải nghe.
        if not soat and kind.startswith("phẩy"):
            mark = "!!" if b - a > 0.45 else "? " if b - a >= 0.40 else mark
        flag += mark != "  "
        srcs = f"nguồn {sa:7.2f}–{sb:7.2f}" if sa is not None and sb is not None else "nguồn  (qua mối nối)"
        line = (f"{mark} {int(a // 60)}:{a % 60:05.2f}  {b - a:4.2f}s  {kind:10s} {srcs}  '{pw}' … '{nw}'"
                + ("  [mối nối]" if jt else "") + (f"  ({DN[dn]})" if dn in DN else ""))
        out.append(line)
        if full or mark != "  ":
            print(line)
    od = Path(arg("--out", str(w)))
    od.mkdir(parents=True, exist_ok=True)
    (od / "pauses.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"pauses: {flag} chỗ cần nghe (!! / ?) / {len(rows)} khoảng lặng ≥ {mn}s — {video.name}, chữ {wf.name if wf else '—'}"
          f" → {od / 'pauses.txt'}" + (f" · dấu câu: kịch bản {dem_dau['kb']} / âm học {dem_dau['am']} / large-v3 {dem_dau['lv3']}"
                                       if dem_dau else " · dấu câu: large-v3"))


if __name__ == "__main__":
    main()
