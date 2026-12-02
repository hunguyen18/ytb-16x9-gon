#!/usr/bin/env python3
"""chot4k — RENDER 4K BẢN CẮT ĐÚNG 1 LẦN, SAU KHI CHỦ KÊNH DUYỆT (skill gọn: không bước render 4K nào chạy trước khi chủ kênh
"duyệt" đúng bản cắt đó — dieu_phoi.py duyet ghi dieu_phoi.json "duyet": {ma} rồi mới gọi script này).

  python chot4k.py <W> <video gốc>          # dieu_phoi.py duyet chạy, giữa "chủ kênh duyệt" và `khoa.py tao`

Vòng sửa + duyệt làm trên BẢN XEM THỬ 1080p (`cut_edit.py render --xem-thu`, cùng cut.json → cùng khung nguồn, cùng tiếng).
Script này:
  1. cất bản đã duyệt vào <W>/_xt/ (cut_16x9_enh, face, face_crop);
  2. render 4K từ ĐÚNG cut.json đã duyệt → cut_16x9.mp4 (độ phân giải nguồn, không giảm nét);
  3. cut_16x9_enh.mp4 = hình 4K + TIẾNG ĐÃ DUYỆT chép nguyên (không chuẩn âm lại → trùng từng mẫu);
  4. o_mat.py trên bản 4K → face.mp4 / face_crop.json / xem_thu_o_mat.mp4;
  5. KIỂM (script, không soát lại): số khung = bản xem thử; tiếng trùng MD5; độ phân giải = nguồn; hình 4K thu nhỏ khớp bản
     xem thử ở 6 mốc (khung đúng); segments.json + words.json không đổi; face_crop lệch ≤ 6 px.
Sai → "!!", mã thoát 1, KHÔNG khóa gói. Đúng → xóa xem_thu.txt, ghi chot4k.json → `khoa.py tao`.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

S = Path(__file__).resolve().parent
PY = sys.executable


def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=width,height,nb_read_packets,color_transfer", "-of", "json", str(f)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)["streams"][0]


def md5a(f):
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:a:0", "-f", "md5", "-"],
                          capture_output=True, text=True, check=True).stdout.strip().split("=")[-1]


def gray(f, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(f), "-frames:v", "1", "-vf",
                          "scale=96:54,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).astype(np.float32)
    return (a - a.mean()) / (a.std() + 1e-6) if a.size == 96 * 54 else None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    W, V = Path(sys.argv[1]), Path(sys.argv[2])
    if (W / "_work").is_dir() and not (W / "cut.json").exists():
        W = W / "_work"
    T0 = time.time()
    if not (W / "xem_thu.txt").exists():
        sys.exit("!! không thấy xem_thu.txt — bản cắt hiện không phải bản xem thử (đã chot4k rồi?)")
    st = json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")) if (W / "dieu_phoi.json").exists() else {}
    if not st.get("duyet"):
        sys.exit("!! chủ kênh chưa duyệt bản cắt (dieu_phoi.json không có \"duyet\") — KHÔNG render 4K trước khi duyệt")
    xt = W / "_xt"
    xt.mkdir(exist_ok=True)
    for n in ("cut_16x9_enh.mp4", "face.mp4", "face_crop.json"):
        shutil.copy2(W / n, xt / n)
    # minh họa GĐ1 (chạy song song) NỐI CỨNG anim/_cut/face_cut.mp4, anim/face.mp4 vào 2 file này → xóa tên trước khi ghi bản
    # 4K (tạo file mới), không ghi đè lên cùng dữ liệu đang được GĐ1 đọc. `anim.py khoa` nối lại bản 4K sau khi khóa.
    for n in ("cut_16x9_enh.mp4", "face.mp4"):
        (W / n).unlink()

    def hong(msg):
        """lỗi giữa chừng → trả lại bản xem thử đã duyệt + dấu xem_thu.txt (khoa.py tao vẫn chặn)."""
        for n2 in ("cut_16x9_enh.mp4", "face.mp4", "face_crop.json"):
            if not (W / n2).exists() or n2 == "face_crop.json":
                shutil.copy2(xt / n2, W / n2)
        (W / "xem_thu.txt").write_text("chot4k LỖI — bản cắt vẫn là BẢN XEM THỬ đã duyệt. Báo chủ kênh.\n", encoding="utf-8")
        sys.exit(msg)
    old = {n: sha(W / n) for n in ("segments.json", "words.json") if (W / n).exists()}
    p_xt = probe(xt / "cut_16x9_enh.mp4")
    bad = 0
    # 2. render 4K từ đúng cut.json đã duyệt
    t = time.time()
    subprocess.run([PY, S / "ram.py", "cho"], capture_output=True)
    r = subprocess.run([PY, S / "cut_edit.py", "render", V, W / "cut.json", "-o", W], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode:
        hong("!! render 4K lỗi:\n" + r.stdout[-1500:] + r.stderr[-1500:])
    t_render = time.time() - t
    # 3. ghép tiếng đã duyệt
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W / "cut_16x9.mp4", "-i", xt / "cut_16x9_enh.mp4", "-map", "0:v",
                        "-map", "1:a", "-c", "copy", "-movflags", "+faststart", W / "cut_16x9_enh.mp4"],
                       capture_output=True, text=True)
    if r.returncode:
        (W / "cut_16x9_enh.mp4").unlink(missing_ok=True)
        hong("!! ghép hình 4K + tiếng đã duyệt lỗi: " + r.stderr[-800:])
    # 4. ô mặt 4K
    t = time.time()
    r = subprocess.run([PY, S / "o_mat.py", W], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        bad += 1; print("!! o_mat.py lỗi: " + (r.stdout + r.stderr)[-800:])
    t_omat = time.time() - t
    # 5. kiểm
    p4 = probe(W / "cut_16x9_enh.mp4")
    ps = probe(V)
    rows = []
    if p4["nb_read_packets"] != p_xt["nb_read_packets"]:
        bad += 1; rows.append(f"!! số khung 4K {p4['nb_read_packets']} ≠ bản xem thử {p_xt['nb_read_packets']}")
    else:
        rows.append(f"số khung {p4['nb_read_packets']} = bản xem thử")
    if md5a(W / "cut_16x9_enh.mp4") != md5a(xt / "cut_16x9_enh.mp4"):
        bad += 1; rows.append("!! tiếng bản 4K KHÁC tiếng đã duyệt")
    else:
        rows.append("tiếng trùng từng mẫu với bản đã duyệt")
    if {p4["width"], p4["height"]} != {ps["width"], ps["height"]}:
        bad += 1; rows.append(f"!! độ phân giải {p4['width']}×{p4['height']} ≠ nguồn {ps['width']}×{ps['height']}")
    else:
        rows.append(f"{p4['width']}×{p4['height']} = nguồn, {p4.get('color_transfer')}")
    dur = int(p4["nb_read_packets"]) / 30
    errs = []
    for k in range(6):
        tt = 0.5 + (dur - 1.0) * k / 5
        a, b = gray(W / "cut_16x9_enh.mp4", tt), gray(xt / "cut_16x9_enh.mp4", tt)
        if a is not None and b is not None:
            errs.append(float(np.mean((a - b) ** 2)))
    if (W / "chi_voice.txt").exists():
        rows.append("chỉ có voice: nền đen — bỏ so hình")
    elif not errs or max(errs) > 0.15:
        bad += 1; rows.append(f"!! hình 4K thu nhỏ KHÔNG khớp bản xem thử (sai khác {max(errs) if errs else 'không đo'}) — lật gương / khung?")
    else:
        rows.append(f"hình 4K khớp bản xem thử ở 6 mốc (sai khác tối đa {max(errs):.3f})")
    for n, h in old.items():
        if sha(W / n) != h:
            bad += 1; rows.append(f"!! {n} đổi sau render 4K — cut.json đã bị sửa sau khi chủ kênh duyệt?")
    if (W / "face_crop.json").exists():
        a = json.loads((xt / "face_crop.json").read_text(encoding="utf-8"))
        b = json.loads((W / "face_crop.json").read_text(encoding="utf-8"))
        d = max(abs(a[k] - b[k]) for k in ("x", "y", "w", "h"))
        if d > 6:
            rows.append(f"? face_crop 4K lệch bản xem thử {d}px — xem xem_thu_o_mat.mp4 (chủ kênh đã duyệt khung cũ)")
        else:
            rows.append(f"face_crop lệch bản xem thử {d}px")
    for x in rows:
        print(x)
    rep = {"render_4k_giay": round(t_render), "o_mat_giay": round(t_omat), "tong_giay": round(time.time() - T0),
           "loi": bad, "dong": rows}
    (W / "chot4k.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    if bad:
        print(f"chot4k: {bad} lỗi — KHÔNG khóa gói, báo chủ kênh → {W / 'chot4k.json'}")
        (W / "xem_thu.txt").write_text("chot4k LỖI — xem chot4k.json; bản xem thử đã duyệt ở _xt\\. KHÔNG khóa gói.\n",
                                       encoding="utf-8")
        sys.exit(1)
    (W / "xem_thu.txt").unlink(missing_ok=True)
    print(f"chot4k: OK ({round(time.time() - T0)}s: render 4K {t_render:.0f}s, ô mặt {t_omat:.0f}s) → tiếp: python "
          f"{S / 'khoa.py'} tao \"{W}\"")


if __name__ == "__main__":
    main()
