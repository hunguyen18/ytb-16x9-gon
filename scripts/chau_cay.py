#!/usr/bin/env python3
"""chau_cay — LẬT GƯƠNG THEO CHẬU CÂY (loại A, chủ kênh chốt 26/11, video "Giới thiệu tính năng Memory của Claude"):
  "skill phải check nếu chậu cây ở bên phải thì lật, nếu chậu cây ở bên trái thì k lật"

  python chau_cay.py nguon <video gốc> [--ghi <_work>]   # dò chậu cây trên 5 khung NGUỒN → quyết mirror (+ ghi chau_cay.json)
  python chau_cay.py cat   <bản cắt>                     # (cổng 1) dò trên bản ĐÃ lật: cây phải nằm bên TRÁI
  python chau_cay.py anh   <ảnh.jpg> [...]               # dò 1 ảnh (thử / bài thử)

Chậu cây = mảng LÁ XANH (H 30–90, S ≥ 25 trên ảnh 640×360) đủ lớn (≥ 1500 px sau khi đóng lỗ) có BÌNH TRẮNG ngay bên dưới
(≥ 30 % điểm sáng, ít màu trong 60 px dưới mảng lá). Tâm lá < 40 % rộng → TRÁI; > 60 % → PHẢI; giữa / không thấy → không rõ.
Quyết theo phiếu ≥ 3 / 5 khung cùng phía và KHÔNG khung nào phía ngược lại; còn lại → KHONG_RO → phiên chính HỎI chủ kênh.
  cây PHẢI nguồn → "mirror": true (sau lật cây sang trái) · cây TRÁI nguồn → "mirror": false.
Mã thoát (nguon/cat): 0 = quyết được, 3 = không rõ.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

W0, H0 = 640, 360
LA_MIN = 1500          # px lá (640×360) — mẫu thật 4751 / 5385; khung không cây ≤ 140
CHAU_MIN = 0.30        # tỉ lệ điểm bình trắng dưới lá — mẫu thật 0,61 / 0,92
TRAI, PHAI = 0.40, 0.60


def phan_tich(bgr):
    """1 ảnh BGR → {"phia": "trai"|"phai"|"giua"|None, "cx": tỉ lệ, "la": px, "chau": tỉ lệ}"""
    import cv2
    im = cv2.resize(bgr, (W0, H0), interpolation=cv2.INTER_AREA)
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = ((h[..., 0] >= 30) & (h[..., 0] <= 90) & (h[..., 1] >= 25) & (h[..., 2] >= 40)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, c = cv2.connectedComponentsWithStats(m)
    tot = None
    for i in sorted(range(1, n), key=lambda i: -st[i, 4])[:4]:
        x, y, w, hh, a = (int(v) for v in st[i])
        if a < LA_MIN:
            break
        duoi = h[y + hh:min(H0, y + hh + 60), x:x + w]
        chau = float(((duoi[..., 1] < 45) & (duoi[..., 2] > 170)).mean()) if duoi.size else 0.0
        if chau >= CHAU_MIN:
            tot = {"cx": round(float(c[i][0]) / W0, 3), "la": a, "chau": round(chau, 2)}
            break
    if not tot:
        return {"phia": None}
    tot["phia"] = "trai" if tot["cx"] < TRAI else "phai" if tot["cx"] > PHAI else "giua"
    return tot


def khung(video, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", f"scale={W0}:{H0}", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], capture_output=True)
    if len(r.stdout) < W0 * H0 * 3:
        return None
    return np.frombuffer(r.stdout[:W0 * H0 * 3], np.uint8).reshape(H0, W0, 3)


def do_video(video, n=5):
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                       capture_output=True, text=True).stdout.strip()
    dur = float(d) if d else 10.0
    ts = [min(3.0, dur * 0.1)] + [dur * k / (n + 1) for k in range(2, n + 1)]
    ket = []
    for t in ts:
        f = khung(video, t)
        r = phan_tich(f) if f is not None else {"phia": None, "loi": "không giải mã"}
        r["t"] = round(t, 1)
        ket.append(r)
    return ket


def quyet(ket):
    """phiếu các khung → "trai" | "phai" | "khong_ro" """
    p = [r["phia"] for r in ket]
    nt, np_ = p.count("trai"), p.count("phai")
    can = max(2, (len(p) + 1) // 2)
    if nt >= can and np_ == 0:
        return "trai"
    if np_ >= can and nt == 0:
        return "phai"
    return "khong_ro"


def mo_ta(phia, ket):
    pv = " · ".join(f"{r['t']}s:{r['phia'] or '-'}" for r in ket)
    return {"trai": "chậu cây ở bên TRÁI", "phai": "chậu cây ở bên PHẢI"}.get(phia, "KHÔNG RÕ chậu cây") + f" ({pv})"


def nguon(video, W=None):
    """quyết lật cho video GỐC loại A → dict ghi chau_cay.json"""
    ket = do_video(video)
    phia = quyet(ket)
    out = {"video": str(video), "phia_nguon": phia, "mirror": {"phai": True, "trai": False}.get(phia),
           "nguon_quyet": "script" if phia != "khong_ro" else None, "khung": ket, "mo_ta": mo_ta(phia, ket)}
    if W:
        Path(W, "chau_cay.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("nguon", "cat", "anh"):
        print(__doc__); sys.exit(2)
    lenh = sys.argv[1]
    if lenh == "anh":
        import cv2
        for f in sys.argv[2:]:
            print(f, json.dumps(phan_tich(cv2.imdecode(np.fromfile(f, np.uint8), 1)), ensure_ascii=False))
        return
    if lenh == "nguon":
        W = sys.argv[sys.argv.index("--ghi") + 1] if "--ghi" in sys.argv else None
        o = nguon(sys.argv[2], W)
        print(o["mo_ta"])
        if o["mirror"] is None:
            print("?  KHÔNG RÕ → HỎI chủ kênh: lật gương hay không (cây phải → lật, cây trái → không lật)"); sys.exit(3)
        print(f'→ "mirror": {str(o["mirror"]).lower()}')
        return
    ket = do_video(sys.argv[2])
    phia = quyet(ket)
    print(mo_ta(phia, ket) + " trên BẢN CẮT")
    sys.exit(0 if phia != "khong_ro" else 3)


if __name__ == "__main__":
    main()
