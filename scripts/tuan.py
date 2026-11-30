#!/usr/bin/env python3
r"""tuan — THƯ MỤC LÀM VIỆC THEO TUẦN của skill ytb-16x9-gon (chủ kênh chốt 30/11). Mỗi tuần 1 video:

  E:\YTB\<năm>-W<tuần> <tên video>\
    1_kich_ban\     kich_ban.docx — 1 file cho cả video, mỗi cảnh mở bằng 1 dòng riêng `#02` (hoặc `#02 Tên cảnh`)
    2_nguyen_lieu\  mỗi cảnh 1 thư mục, tên BẮT ĐẦU bằng số cảnh: `02 Skill la gi\`
                      video quay chính = file video / tiếng KHÔNG có tiền tố S/D (giữ tên iPhone)
                      S1…, S2… = mẫu cho khối [[ ]] thứ 1, 2 CỦA CẢNH ĐÓ (S1-1, S1-2 = thứ tự thao tác)
                      D1…, D2… = ảnh gợi ý cho khối // \\ thứ 1, 2 (tùy chọn)
                      cảnh chỉ có 1 khối [[ ]] → mọi file không tiền tố khác video quay chính thuộc khối đó
    3_ban_cat\      <NN>_xem_thu.mp4 (liên kết cứng tới bản xem thử của agent edit — không tốn thêm chỗ) · <NN>_capcut.mp4
    4_thanh_pham\   <tên cảnh>.mp4 · <tên cảnh>_voice.wav · <tên cảnh>.srt (liên kết cứng tới bản giao)
    _may\<NN>\      thư mục làm việc của máy cho cảnh NN (= <O>; bên trong có _work\) — dọn file lớn sau khi giao
  E:\YTB\_he_thong\  tam\ (file tạm theo cảnh) · dem\ (đệm nhận giọng, hạn mức) · kho_giao_dien\anh_mau\

    python tuan.py tu_kich_ban "<kịch bản.docx>" [--ten "<tên video>"] [--ngay YYYY-MM-DD]
                                  # CÁCH CHÍNH: đọc các dòng #NN → tạo thư mục tuần + 1 thư mục / cảnh, CHUYỂN kịch bản vào
                                  # 1_kich_ban, in danh sách cần bỏ vào từng cảnh (chạy lại khi kịch bản sửa: chỉ thêm cảnh mới)
    python tuan.py tao "<tên video>" [--ngay YYYY-MM-DD]   # chỉ tạo khung E:\YTB\<năm>-W<tuần> <tên>\
    python tuan.py quet "<thư mục tuần>" <NN>              # in nguyên liệu cảnh NN + lỗi (không ghi gì)
"""
import json
import os
import re
import sys
import zipfile
from datetime import date, datetime
from pathlib import Path

ROOT = Path(r"E:\YTB")
HE_THONG = ROOT / "_he_thong"
VID = {".mov", ".mp4", ".m4v", ".mkv", ".avi", ".webm"}
AUD = {".wav", ".m4a", ".mp3", ".aac", ".flac"}
IMG = {".png", ".jpg", ".jpeg", ".webp"}
TIEN_TO = re.compile(r"^([SD])(\d+)(?:-(\d+))?(?=[_\-\s.]|$)", re.I)
MOC_CANH = re.compile(r"^\s*#\s*(\d{1,3})\b")


def so(n):
    return f"{int(n):02d}"


def la_tuan(p):
    """p nằm trong E:\\YTB\\<tuần>\\… → thư mục tuần, không thì None."""
    p = Path(p).resolve()
    for q in [p, *p.parents]:
        if q.parent == ROOT and not q.name.startswith("_"):
            return q
    return None


def thu_muc_canh(T, n):
    goc = Path(T) / "2_nguyen_lieu"
    ds = [d for d in goc.iterdir() if d.is_dir() and re.match(rf"^0*{int(n)}(?!\d)", d.name)] if goc.is_dir() else []
    return ds


def kich_ban_docx(T):
    ds = sorted(x for x in (Path(T) / "1_kich_ban").glob("*.docx") if not x.name.startswith("~$"))
    return ds


def doan_canh(docx_doan, n):
    """danh sách đoạn văn (doc_doan của kich_ban.py) → chỉ phần của cảnh n (sau dòng `#NN`, tới dòng `#…` kế)."""
    out, trong = [], False
    for p in docx_doan:
        m = MOC_CANH.match(p)
        if m:
            trong = int(m[1]) == int(n)
            continue
        if trong:
            out.append(p)
    return out


def cac_canh(docx_doan):
    return [int(m[1]) for p in docx_doan for m in [MOC_CANH.match(p)] if m]


def khoi(doan, mo, dong):
    """các khối ký hiệu theo thứ tự trong phần kịch bản của cảnh → [câu mở đầu ~8 từ]."""
    text = " ".join(doan)
    text = re.sub(r"https?://\S+", " ", text)                   # URL có "//" — che trước khi dò
    out = []
    for m in re.finditer(re.escape(mo) + r"(.*?)" + re.escape(dong), text, flags=re.S):
        out.append(" ".join(m[1].split()[:8]))
    return out


def quet(T, n, docx_doan=None):
    """→ (nl dict, lỗi [str], cảnh báo [str]). nl = {canh, ten, thu_muc, video, screen: [{khoi, mo_dau, files}], hinh_2d: […]}"""
    T = Path(T)
    loi, canh_bao = [], []
    ds = thu_muc_canh(T, n)
    if not ds:
        return None, [f"không có thư mục cảnh {so(n)} trong {T / '2_nguyen_lieu'} (tên phải bắt đầu bằng {so(n)})"], []
    if len(ds) > 1:
        return None, [f"có {len(ds)} thư mục cùng số cảnh {so(n)}: " + " · ".join(d.name for d in ds)], []
    D = ds[0]
    files = sorted(x for x in D.iterdir() if x.is_file() and not x.name.startswith((".", "~$")))
    chinh, s_files, d_files, khac = [], {}, {}, []
    for f in files:
        m = TIEN_TO.match(f.name)
        if m:
            (s_files if m[1].upper() == "S" else d_files).setdefault(int(m[2]), []).append(f)
        elif f.suffix.lower() in VID | AUD:
            chinh.append(f)
        else:
            khac.append(f)
    # 01/12: ghi chú của chủ kênh trong thư mục cảnh (.txt / .md) → chuyển nguyên văn cho agent
    ghi_chu = [{"file": x.name, "noi_dung": x.read_text(encoding="utf-8", errors="replace")[:4000]}
               for x in khac if x.suffix.lower() in (".txt", ".md")]
    khac = [x for x in khac if x.suffix.lower() not in (".txt", ".md")]
    # 01/12: file tên bắt đầu bằng "#" = video quay CHÍNH của cảnh; các video/tiếng không tiền tố khác = nguyên liệu phụ
    # (mẫu [[ ]] khi cảnh có 1 khối, hoặc clip chủ kênh dặn trong ghi chú)
    thang = [x for x in chinh if x.name.startswith("#")]
    phu = []
    if thang and len(thang) < len(chinh):
        phu = [x for x in chinh if x not in thang]
        khac += phu
        chinh = thang
    # 01/12: `#N.k…` (k = số phần, có thể thêm chữ: "#9.3 voice.m4a") = các PHẦN NỐI TIẾP của cảnh theo k — ghép thành 1
    # nguồn (ghep_phan.py). Cùng k có video + tiếng = cặp quay song song (dong_bo trước). Vai trò do lời ↔ ký hiệu quyết.
    def so_phan(x):
        m = re.match(r"^#?\s*\d+\.(\d+)", x.stem)
        return int(m[1]) if m else None
    phan_f = [x for x in chinh if so_phan(x) is not None]
    if len({so_phan(x) for x in phan_f}) >= 2:
        chinh = [x for x in chinh if x not in phan_f]
        if chinh:
            loi.append(f"cảnh {so(n)}: có phần đánh số ({', '.join(x.name for x in phan_f)}) lẫn file không số "
                       f"({', '.join(x.name for x in chinh)}) — đánh số hết hoặc bỏ số hết")
        nhom = {}
        for x in phan_f:
            nhom.setdefault(so_phan(x), []).append(x)
        for k, g in nhom.items():
            gv, ga = [x for x in g if x.suffix.lower() in VID], [x for x in g if x.suffix.lower() in AUD]
            if len(gv) > 1 or len(ga) > 1:
                loi.append(f"cảnh {so(n)} phần {k}: {len(g)} file ({', '.join(x.name for x in g)}) — mỗi phần tối đa 1 video + 1 voice")
        vp = [x for x in phan_f if x.suffix.lower() in VID]
        nl0 = {"canh": so(n), "ten": D.name, "thu_muc": str(D), "video": None, "voice": None,
               "phan": [[str(x) for x in sorted(nhom[k], key=lambda y: y.suffix.lower() in AUD)] for k in sorted(nhom)]}
        phan = phan_f
        nl0.update(nhan_nguon(vp[0], False) if vp else {"loai": "V", "nguon": "chỉ có voice"})
        nl0["nguon"] += f" · {len(nl0['phan'])} phần nối tiếp"
        chinh = []
    else:
        nl0 = None
    # 30/11: 1 video + 1 file tiếng (voice thu riêng, quay song song) = 1 cặp hợp lệ; chỉ 1 file tiếng = chỉ có voice
    vids = [x for x in chinh if x.suffix.lower() in VID]
    auds = [x for x in chinh if x.suffix.lower() in AUD]
    voice = None
    if nl0:
        pass
    elif len(vids) <= 1 and len(auds) == 1:
        voice = auds[0]
        chinh = vids or auds
    if nl0:
        pass
    elif not chinh:
        loi.append(f"cảnh {so(n)}: không thấy video quay chính (file video không có tiền tố S/D) trong {D}")
    elif len(auds) > 1:
        loi.append(f"cảnh {so(n)}: có {len(auds)} file tiếng ({', '.join(x.name for x in auds)}) — chỉ để 1 file voice / cảnh")
    elif len(chinh) > 1:
        # cảnh chỉ 1 khối [[ ]] được phép để video quay màn hình không tiền tố — nhưng phải phân biệt được video quay chính
        loi.append(f"cảnh {so(n)}: có {len(chinh)} file video không tiền tố ({', '.join(x.name for x in chinh)}) — "
                   "đặt tiền tố S1… cho video quay màn hình để máy biết đâu là video quay chính")
    sc = khoi(docx_doan, "[[", "]]") if docx_doan is not None else []
    d2 = khoi(docx_doan, "//", "\\\\") if docx_doan is not None else []
    if len(sc) == 1 and not s_files and khac:                    # rút gọn: 1 khối [[ ]] → file không tiền tố thuộc khối đó
        s_files[1] = [x for x in khac if x.suffix.lower() in IMG | VID]
    screen = [{"khoi": i + 1, "mo_dau": sc[i], "files": [str(x) for x in s_files.get(i + 1, [])]} for i in range(len(sc))]
    for b in screen:                            # 01/12: không có mẫu riêng → dùng KHO (ảnh mẫu + màn hình code đã dựng), chỉ nhắc
        if not b["files"]:
            canh_bao.append(f"cảnh {so(n)}: khối [[ ]] thứ {b['khoi']} (\"{b['mo_dau']}…\") không có mẫu riêng → dùng kho "
                            f"{HE_THONG / 'kho_giao_dien' / 'anh_mau'} + DANH_MUC.md; thiếu màn hình nào agent minh họa báo")
    for k in sorted(s_files):
        if k > len(sc):
            canh_bao.append(f"cảnh {so(n)}: có file S{k}… nhưng kịch bản cảnh này chỉ có {len(sc)} khối [[ ]] — bỏ qua")
    for k in sorted(d_files):
        if k > len(d2):
            canh_bao.append(f"cảnh {so(n)}: có file D{k}… nhưng kịch bản cảnh này chỉ có {len(d2)} khối // \\\\ — bỏ qua")
    hinh = [{"khoi": i + 1, "mo_dau": d2[i], "files": [str(x) for x in d_files.get(i + 1, [])]} for i in range(len(d2))]
    nl = {"canh": so(n), "ten": D.name, "thu_muc": str(D), "video": str(chinh[0]) if len(chinh) == 1 else None,
          "voice": str(voice) if voice and chinh and chinh[0] != voice else None, "screen": screen, "hinh_2d": hinh,
          "ghi_chu": ghi_chu, "phu": [str(x) for x in phu]}
    if nl0:
        nl0.update(screen=screen, hinh_2d=hinh, ghi_chu=ghi_chu, phu=[str(x) for x in phu])
        return nl0, loi, canh_bao
    if nl["video"] and not loi:
        nl.update(nhan_nguon(Path(nl["video"]), bool(nl["voice"])))
    return nl, loi, canh_bao


def nhan_nguon(v, voice_rieng):
    """LOẠI NGUỒN (chỉ quyết phần kỹ thuật — cách edit do ký hiệu kịch bản quyết): A quay camera · B quay màn hình có webcam ·
    C quay màn hình không webcam · V chỉ có voice. Camera = file có thẻ máy Apple / iPhone; còn lại = quay màn hình, dò mặt
    (OpenCV) trên 3 khung để biết có khung webcam không."""
    import subprocess
    if v.suffix.lower() in AUD:
        return {"loai": "V", "nguon": "chỉ có voice"}
    try:
        tags = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags:stream_tags", "-of", "json", str(v)],
                              capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.lower()
    except OSError:
        tags = ""
    if "apple" in tags or "iphone" in tags:
        return {"loai": "A", "nguon": "quay camera (iPhone)" + (" · voice riêng" if voice_rieng else "")}
    co_mat = None
    try:
        import cv2
        import numpy as np
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                                   capture_output=True, text=True).stdout or 0)
        cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        dem, rong = 0, 0.0
        for t in (dur * 0.2, dur * 0.5, dur * 0.8):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(v), "-frames:v", "1", "-vf",
                                  "scale=960:-2,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
            h = len(raw) // 960
            if h:
                g = np.frombuffer(raw[:960 * h], np.uint8).reshape(h, 960)
                mats = cas.detectMultiScale(g, 1.1, 5, minSize=(24, 24))
                dem += len(mats) > 0
                rong = max([rong] + [w / 960 for (_x, _y, w, _h) in mats])
        if dur <= 0:
            raise RuntimeError("không đọc được video")
        co_mat = dem >= 2
        if co_mat and rong >= 0.10:           # mặt rộng ≥ 10 % khung = quay camera (clip iPhone xuất lại mất thẻ Apple)
            return {"loai": "A", "nguon": "quay camera" + (" · voice riêng" if voice_rieng else "")}
    except Exception:
        return {"loai": "A", "nguon": "?? không đọc được video để nhận loại — coi như quay camera, HỎI chủ kênh"}
    vr = " · voice riêng" if voice_rieng else ""
    if co_mat:
        return {"loai": "B", "nguon": "quay màn hình có webcam" + vr}
    if co_mat is False:
        return {"loai": "C", "nguon": "quay màn hình không webcam" + vr}
    return {"loai": "B", "nguon": "quay màn hình (không dò được webcam — coi như có)" + vr}


def mau_man_hinh(nl, W):
    """mẫu SCREEN của cảnh → <W>/mau_man_hinh/ bằng LIÊN KẾT CỨNG (không tốn chỗ), tên S<k>-… giữ thứ tự khối / thao tác,
    để khung_mau.py + agent minh họa đọc 1 thư mục chỉ có mẫu (không lẫn video quay chính)."""
    M = Path(W) / "mau_man_hinh"
    if M.exists():
        for x in M.iterdir():
            x.unlink()
    co = [f for b in nl["screen"] for f in b["files"]]
    if not co:                                  # 01/12: không mẫu riêng → trỏ thẳng kho ảnh mẫu chung (không chép)
        k = HE_THONG / "kho_giao_dien" / "anh_mau"
        return k if k.is_dir() and any(k.iterdir()) else None
    M.mkdir(parents=True, exist_ok=True)
    for b in nl["screen"]:
        for f in b["files"]:
            f = Path(f)
            ten = f.name if TIEN_TO.match(f.name) else f"S{b['khoi']}_{f.name}"
            lien_ket(f, M / ten)
    return M


def lien_ket(src, dst):
    """liên kết cứng (cùng ổ E:) — không tốn thêm chỗ; khác ổ thì chép."""
    dst = Path(dst)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(src, dst)
    except OSError:
        import shutil
        shutil.copy2(src, dst)


def tam(O):
    """thư mục tạm RIÊNG cảnh (ASCII, ổ E:) — dọn không đụng cảnh khác đang chạy."""
    import hashlib
    O = Path(O).resolve()
    return HE_THONG / "tam" / f"{hashlib.md5(str(O.parent.parent).encode('utf-8')).hexdigest()[:6]}_{O.name}"


def tao(ten, ngay=None):
    d = ngay or date.today()
    y, w, _ = d.isocalendar()
    T = ROOT / f"{y}-W{w:02d} {' '.join(ten.split())}"
    for x in ("1_kich_ban", "2_nguyen_lieu"):
        (T / x).mkdir(parents=True, exist_ok=True)
    return T


CAM = r'[<>:"/\\|?*]'


def tu_kich_ban(src, ten=None, ngay=None):
    """30/11 (chủ kênh: "tôi upload kịch bản, bạn tạo thư mục"): đọc các dòng #NN trong kịch bản → tạo thư mục tuần +
    2_nguyen_lieu\\NN <tên cảnh>\\ cho từng cảnh, CHUYỂN (không chép) kịch bản vào 1_kich_ban\\. Chạy lại khi kịch bản sửa:
    cảnh đã có thư mục (theo số) giữ nguyên, chỉ tạo cảnh mới. → (T, [dòng báo cáo], [lỗi])"""
    import shutil
    sys.path.insert(0, str(Path(__file__).parent))
    import kich_ban
    src = Path(src)
    doan = kich_ban.doc_doan(src)
    canh, loi = [], []
    for p in doan:
        m = re.match(r"^\s*#\s*(\d{1,3})\b[\s\-–:.,;]*(.*)$", p)
        if m:
            canh.append((int(m[1]), " ".join(m[2].split())))
    if not canh:
        return None, [], ["kịch bản chưa có dòng chia cảnh nào — mỗi cảnh mở bằng 1 dòng riêng #01, #02 … (có thể thêm tên: "
                          "#02 Skill là gì)"]
    so_ = [n for n, _ in canh]
    trung = sorted({n for n in so_ if so_.count(n) > 1})
    if trung:
        return None, [], [f"kịch bản có số cảnh lặp: {', '.join(f'#{n:02d}' for n in trung)}"]
    ten = ten or re.sub(r"(?i)^kich[ _-]*ban[ _-]*", "", src.stem).replace("_", " ").strip() or src.stem
    ten = re.sub(CAM, "", ten).strip()
    T = tao(ten, ngay)
    K = T / "1_kich_ban"
    dich = K / src.name
    if src.resolve() != dich.resolve():
        cu = [x for x in K.glob("*.docx") if x.name != src.name and not x.name.startswith("~$")]
        for x in cu:                                       # bản kịch bản cũ → 1_kich_ban\_cu\ (máy chỉ đọc 1 file ở ngoài)
            (K / "_cu").mkdir(exist_ok=True)
            shutil.move(str(x), str(K / "_cu" / x.name))
        if dich.exists():
            dich.unlink()
        shutil.move(str(src), str(dich))
    bao = [f"Thư mục tuần: {T}", f"Kịch bản: {dich}"]
    for n, tieu_de in canh:
        da = thu_muc_canh(T, n)
        if da:
            D = da[0]
        else:
            tdd = re.sub(CAM, "", tieu_de).strip()[:40].strip()
            D = T / "2_nguyen_lieu" / (f"{so(n)} {tdd}" if tdd else so(n))
            D.mkdir(parents=True, exist_ok=True)
        dd = doan_canh(doan, n)
        sc, d2 = khoi(dd, "[[", "]]"), khoi(dd, "//", "\\\\")
        can = ["video quay"]
        if len(sc) == 1:
            can.append(f"mẫu màn hình cho [[ {sc[0]}… ]] (ảnh / clip, không cần tiền tố)")
        elif sc:
            can += [f"S{i + 1}… cho [[ {x}… ]]" for i, x in enumerate(sc)]
        if d2:
            can += [f"D{i + 1}… (tùy chọn) cho // {x}… \\\\" for i, x in enumerate(d2)]
        bao.append(f"  {D.name}\\  ← " + " · ".join(can))
    thua = [d.name for d in (T / "2_nguyen_lieu").iterdir() if d.is_dir()
            and not any(re.match(rf"^0*{n}(?!\d)", d.name) for n in so_)]
    if thua:
        bao.append("?  thư mục cảnh không còn trong kịch bản (để nguyên, máy bỏ qua): " + ", ".join(thua))
    return T, bao, loi


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("tao", "quet", "tu_kich_ban"):
        sys.exit(__doc__)
    if sys.argv[1] == "tu_kich_ban":
        ng = datetime.strptime(sys.argv[sys.argv.index("--ngay") + 1], "%Y-%m-%d").date() if "--ngay" in sys.argv else None
        T, bao, loi = tu_kich_ban(sys.argv[2], sys.argv[sys.argv.index("--ten") + 1] if "--ten" in sys.argv else None, ng)
        for x in loi:
            print("!! " + x)
        print("\n".join(bao))
        sys.exit(1 if loi else 0)
    if sys.argv[1] == "tao":
        ng = datetime.strptime(sys.argv[sys.argv.index("--ngay") + 1], "%Y-%m-%d").date() if "--ngay" in sys.argv else None
        T = tao(sys.argv[2], ng)
        print(T)
        print("→ bỏ kich_ban.docx vào 1_kich_ban\\ (mỗi cảnh mở bằng dòng #01, #02…), mỗi cảnh 1 thư mục trong 2_nguyen_lieu\\")
        return
    T, n = Path(sys.argv[2]), int(sys.argv[3])
    sys.path.insert(0, str(Path(__file__).parent))
    import kich_ban
    kb = kich_ban_docx(T)
    dd = doan_canh(kich_ban.doc_doan(kb[0]), n) if len(kb) == 1 else None
    nl, loi, cb = quet(T, n, dd)
    print(json.dumps(nl, ensure_ascii=False, indent=1))
    for x in loi:
        print("!! " + x)
    for x in cb:
        print("?  " + x)
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
