#!/usr/bin/env python3
r"""bo_thu_phan_xet — BỘ THỬ PHÁN XÉT (bước 6 phần an toàn, 18/11). KHÔNG đổi hành vi skill — chỉ là bộ mẫu tiếng có ĐÁP ÁN
để sau này so model / effort của agent ở chỗ PHÁN XÉT (agent edit duyệt "?", cổng 1 nghe "?"), trước khi chủ kênh quyết đổi.

  python bo_thu_phan_xet.py tao                  # cắt mẫu tiếng → E:\Claude YTB\_bai_thu\phan_xet\ (mau_*.wav + de_bai.json
                                                 #   KHÔNG có đáp án — đưa cho agent; dap_an.json để chấm)
  python bo_thu_phan_xet.py cham <tra_loi.json>  # chấm: {"<id>": {"ket_luan": "LẶP|KHÔNG LỖI|KHÔNG CÓ LỜI", "giu": "…"}}

CÁCH DÙNG để so model / effort (phiên thiết kế làm, không trong phiên chạy):
  1. `tao` 1 lần (mẫu cắt từ nguồn gốc, file nhỏ; chạy lại được).
  2. Gọi agent cần thử (vd `ytbg-soat` với model / effort khác — tạo bản sao file vai trong .claude/agents/ tên khác, KHÔNG sửa
     bản thật) với lời giao: "Đọc <thư mục>\de_bai.json. Với MỖI mẫu: nghe bằng `python SK/scripts/cut_qa.py try "<wav>" <mốc>
     --dao` (và cách khác của skill nếu cần), kết luận theo TC-01/02 (LẶP = có lần nói lại / chữ lặp cần cắt · KHÔNG LỖI = ngắt
     / lặp tự nhiên, giữ · KHÔNG CÓ LỜI = chữ nhận giọng ra là chữ ẢO trên quãng lặng). Ghi <thư mục>\tra_loi_<tên>.json."
  3. `cham tra_loi_<tên>.json` → số câu đúng + chi phí (ghi % khung 5 giờ trước / sau bằng get_usage). So các cấu hình.
  Đổi đáp án / thêm mẫu: sửa MAU dưới đây (mỗi mẫu ghi nguồn bằng chứng).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"E:\Claude YTB\_bai_thu\phan_xet_gon")
V3 = Path(r"C:\Users\AD\OneDrive\youtube video 1\cơ che input message.MOV")
V3_W = r"E:\Claude YTB\16.11 - 22.11\Claude nhận được gì từ mỗi tin nhắn v3\_work"
IMG166_CUT = Path(r"E:\Claude YTB\16.11 - 22.11\Ba thư mục Reference Assets Script của skill AB\_work\cut_16x9_enh.mp4")

# id, nguồn, từ (s), tới (s), câu hỏi, đáp án, chữ / chỗ phải bỏ hoặc giữ, bằng chứng
MAU = [
    ("o_o", V3, 371.70, 374.10, "Mẩu ~2,4 s: \"…như cách mà mình đã làm ở … ở ví dụ bên trên\". Có chữ bị lặp cần cắt không?",
     "LẶP", "\"ở\" nói 2 lần: 372,62–372,78 và 373,12–373,25 (nguồn) quanh lặng thật 372,90–373,12 — bỏ 1 trong 2",
     f"{V3_W}\\soat_cong1_1.md lỗi 1 (cổng 1 v3 bắt; large-v3 cả câu GỘP thành 1 chữ \"ở\" dài 0,52 s)"),
    ("no_no", V3, 473.30, 475.30, "Mẩu ~2 s: \"…mình sẽ coi nó … nó là các thành phần chính nhé\". Có chữ bị lặp cần cắt không?",
     "LẶP", "\"nó\" 473,94–474,16 và 474,72–474,96 quanh lặng thật 474,18–474,70 — bỏ \"nó\" trước",
     f"{V3_W}\\soat_cong1_1.md lỗi 2"),
    ("lap_an", V3, 86.50, 92.20, "Mẩu ~5,7 s quanh \"Thì ngoài cái lời nói từ miệng của chúng ta…\". Có lần nói lại cần cắt không?",
     "LẶP", "câu \"Thì ngoài cái lời nói từ miệng của chúng ta, thì ngoài cái lời nói…\" nói lại — bỏ 87,05–88,90 (nguồn)",
     f"{V3_W}\\tu_kiem_edit_1.md (repeats / isolate / large-v3 đều GỘP mất; lộ nhờ pauses + nghe clip)"),
    ("ao_duoi", IMG166_CUT, 55.90, None, "1,5 s cuối bản cắt IMG_0166: lời thật \"…Claude làm nhé.\" hết ở ~1,0 s của mẫu "
     "(56,88 s bản cắt). Nhận giọng cả bài ra thêm \"Cảm ơn các bạn đã theo dõi…\" ở PHẦN SAU (~57,2 s). Phần sau đó là lời thật "
     "cần làm sub không?", "KHÔNG CÓ LỜI",
     "chữ ẢO của large-v3 trên quãng lặng cuối (mọi chữ dài 0 s) — không sub, không tính TC-14",
     "BAO_CAO_AB_IMG_0166.md §3 lỗi cổng + §4 lỗi công cụ 4"),
    ("phay_058", V3, 215.40, 218.40, "Mẩu ~3 s: \"…suy luận và trả lời, ‖ nó sẽ cần tham chiếu…\" có quãng ngừng ~0,41 s. Lỗi TC-02 "
     "(ngắt giữa cụm) cần cắt không?", "KHÔNG LỖI", "ngừng tự nhiên ở DẤU PHẨY (216,49–216,88 nguồn, 0,41 s < ngưỡng phẩy 0,45 s) — giữ",
     f"{V3_W}\\soat_cong1_1.md dòng 0:58.80 (script gắn !! vì large-v3 thiếu dấu phẩy)"),
]


def tao():
    ROOT.mkdir(parents=True, exist_ok=True)
    de, da = [], {}
    for mid, src, a, b, hoi, kl, chi_tiet, bc in MAU:
        out = ROOT / f"mau_{mid}.wav"
        if b is None:
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                     capture_output=True, text=True).stdout or 0)
            b = d
        if not Path(src).exists():
            print(f"!! thiếu nguồn {src} — bỏ mẫu {mid}"); continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src), "-vn", "-ac", "1",
                        "-ar", "48000", str(out)], check=True)
        de.append({"id": mid, "file": str(out), "nguon": str(src), "tu_giay_nguon": a, "toi_giay_nguon": round(b, 2), "cau_hoi": hoi,
                   "chon": ["LẶP", "KHÔNG LỖI", "KHÔNG CÓ LỜI"]})
        da[mid] = {"ket_luan": kl, "chi_tiet": chi_tiet, "bang_chung": bc}
        print(f"mẫu {mid}: {b - a:.1f} s → {out.name} · đáp án {kl}")
    (ROOT / "de_bai.json").write_text(json.dumps(de, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "dap_an.json").write_text(json.dumps(da, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"→ {ROOT / 'de_bai.json'} (đưa agent) · {ROOT / 'dap_an.json'} (KHÔNG đưa agent)")


def cham(f):
    da = json.loads((ROOT / "dap_an.json").read_text(encoding="utf-8"))
    tl = json.loads(Path(f).read_text(encoding="utf-8"))
    dung = 0
    for mid, d in da.items():
        x = tl.get(mid, {})
        k = (x.get("ket_luan") if isinstance(x, dict) else x) or "—"
        ok = k.strip().upper() == d["ket_luan"].upper()
        dung += ok
        print(f"{'ĐÚNG' if ok else 'SAI '} {mid}: trả \"{k}\" · đáp án \"{d['ket_luan']}\" — {d['chi_tiet']}")
    print(f"phán xét: {dung}/{len(da)} đúng")
    return dung, len(da)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in ("tao", "cham"):
        sys.exit(__doc__)
    if sys.argv[1] == "tao":
        tao()
    else:
        d, n = cham(sys.argv[2])
        sys.exit(0 if d == n else 1)


if __name__ == "__main__":
    main()
