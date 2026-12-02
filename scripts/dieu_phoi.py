#!/usr/bin/env python3
r"""[ytb-16x9-gon] LUỒNG GỌN (02/12 — storyboard duyệt CÙNG bản cắt):
  bat_dau → ytbg-edit → sau_edit → (cảnh có minh họa) ytbg-minh-hoa GĐ1 SỚM → [news] → storyboard (GỬI CHỦ KÊNH: bản cắt +
  trang storyboard) → gop_y_chung --file (CẮT → agent edit · STORYBOARD → agent minh họa · CHỮ → chu.json) → … → storyboard
  | duyet (4K + khóa gói) → chang_c → sau_mh2 (cổng 2) → ket_thuc.   Cảnh KHÔNG minh họa: sau_edit gửi bản cắt như cũ.
  python dieu_phoi.py storyboard  <O> [--canh b03,b07]   # (NỀN) dời mốc nếu bản cắt đổi → verify → nháp 1080p → trang HTML
  python dieu_phoi.py gop_y_chung <O> --file <khối dán từ trang>   # chia góp ý CẮT / STORYBOARD / CHỮ
  python dieu_phoi.py gop_y_sb    <O> --noi-dung "b05: … | b07: …" # góp ý hình viết tay → agent minh họa GĐ1
  python dieu_phoi.py sua_chu     <O> --noi-dung "b03.tieu_de = …" | --file <f>   # đổi CHỮ TRÊN HÌNH, không agent
  python dieu_phoi.py trang_thai  --tuan <thư mục tuần> | <O>   # bảng mọi cảnh: mốc · ai giữ việc · lệnh kế tiếp
Bước nặng (nhận giọng, chặng B, chot4k, storyboard, chặng C) xếp HÀNG ĐỢI chung máy (hang_doi.py) — nhiều cảnh chạy song song an toàn.
Mốc do_xong / may_4k / sau_cong1 / sua_nhanh / can_edit ĐÃ BỎ (dòng mô tả cũ bên dưới giữ để tra cứu).

dieu_phoi — MỖI RANH GIỚI CỦA LUỒNG = 1 LỆNH (chốt 17/11). Phiên chính (phiên CHẠY) chỉ gọi lệnh này rồi gửi đúng lời giao
nó in ra — không tự ghép lời giao, không tự chạy script chặng, không chép nhận định của agent sang cổng.

  python dieu_phoi.py bat_dau   --video <V> [--loai A|B|C|V] [--voice <voice riêng>] [--ten-rieng "…"] [--yeu-cau "…"]
                                [--kich-ban <.docx>] [--cho-kich-ban] [--khong-minh-hoa] [--bo-nhan-giong] [--lat co|khong]
                                [--sub-in] [--khong-duyet]
                                # 29/11: mặc định sub ra <tên>_sub.srt (KHÔNG in hình) — --sub-in để in như cũ; loại A/V mặc
                                #   định DỪNG CHỜ CHỦ KÊNH DUYỆT bản cắt sau cổng 1 (duyet / sua_nhanh) — --khong-duyet để bỏ
                                # loại A (26/11): chau_cay.py dò CHẬU CÂY trên nguồn → cây PHẢI = lật, cây TRÁI = không lật;
                                #   không rõ → CẦN HỎI chủ kênh rồi chạy lại bat_dau … --lat co|khong (câu trả lời của chủ kênh)
                                # --khong-minh-hoa (loại A): cả video giữ mặt TOÀN KHUNG + sub, không minh họa → sau_cong1
                                #   chot4k + phủ sub lên bản cắt 4K = final → ket_thuc (không GĐ1 / chặng C / cổng 2)
                                # --cho-kich-ban: video nói KHÔNG kịch bản, chủ kênh chỉ định ký hiệu SAU khi duyệt bản cắt →
                                #   sau_edit KHÔNG giao GĐ1; GĐ1 do lệnh kich_ban giao
  python dieu_phoi.py sau_edit  <O>     # edit / sửa cắt vừa trả CHỜ CỔNG 1 → kiểm file + xu_ly_cho_ngat.json (9b) → (lần đầu) GĐ1
  python dieu_phoi.py do_xong   <O>     # (NỀN) script đo cổng 1 ĐÚNG 1 LẦN / mã băm → "!!" → ytbg-sua-cat MỚI, hoặc lời giao cổng 1
  python dieu_phoi.py may_4k    <O>     # (NỀN, cùng lúc cổng 1) render 4K "ăn may" vào _work/_4k_may (cổng đòi sửa → bỏ)
  python dieu_phoi.py news      <O>     # GĐ1 ghi news_can_nguon.json (NEWS không có link) → lời giao agent ytbg-news MỚI
  python dieu_phoi.py sau_cong1 <O>     # agent soát cổng 1 vừa trả (lỗi → ytbg-sua-cat MỚI; completed → [CHỜ CHỦ KÊNH DUYỆT] →
                                        #   chot4k + khóa gói)
  python dieu_phoi.py duyet     <O>     # (29/11) chủ kênh "duyệt" bản xem thử → chot4k + khóa gói (NỀN)
  python dieu_phoi.py sua_nhanh <O> --noi-dung "…" [--thu]   # (29/11, NỀN) góp ý ở bước duyệt: `m:ss bỏ "chữ"` / `m:ss-m:ss bỏ`
                                        #   → script tự cắt + chang_b + do_xong → sạch: chủ kênh duyệt lại; ý khác → ytbg-sua-cat
                                        #   MỚI · --thu: chỉ in sẽ cắt gì
  python dieu_phoi.py hoc       <O> --noi-dung "…"   # (29/11) việc phải sửa SKILL → kinh-nghiem/viec_hoc.md (phiên bảo trì)
  python dieu_phoi.py chang_c   <O>     # (NỀN) CHẶNG C = GĐ2 bằng script: khoa → retime → nháp 1080p → lời giao ytbg-sua-canh
  python dieu_phoi.py chang_c   <O> --4k [--canh b06]   # (NỀN) sau NHÁP OK: 4K → kiem_trong → ghép → phủ sub → khoa final
  python dieu_phoi.py chang_c   <O> --4k --chi-ghep     # (NỀN) 4K đã OK, chỉ chạy lại kiem_trong → ghép → phủ sub → khoa final
  python dieu_phoi.py sau_mh2   <O>     # agent minh họa vừa trả CHỜ CỔNG 2 (lần đầu hoặc sau khi sửa)
  python dieu_phoi.py ket_thuc  <O>     # agent soát cổng 2 vừa trả (lỗi lần 1 → lời sửa; xong → dọn tạm + bảng chi phí)
  python dieu_phoi.py gop_y     <O> --noi-dung "…"   # chủ kênh duyệt bản cắt muốn sửa (trước khóa gói) → ytbg-sua-cat MỚI
                                                    #   → sau_edit mở lại cổng 1 (lần N+1)
  python dieu_phoi.py kich_ban  <O> --toan-bo 2D|SCREEN|3D|FACE | --file <.docx|.txt>   # nạp kịch bản ký hiệu SAU khi cắt
                                                    #   (trước chặng C) → kich_ban.json + lời giao minh họa GĐ1
                                                    #   26/11: chỉ FACE + THẺ <( … )> → KHÔNG GĐ1: sau_cong1 phủ thẻ
                                                    #   (the_phu.py) + sub lên bản cắt 4K = final → ket_thuc
  python dieu_phoi.py mo_goi    <O> --ly-do "…" [--minh-hoa] [--giu-cong1]   # (26/11) gói ĐÃ KHÓA / đã giao mà chủ kênh
                                                    #   muốn sửa cắt / thêm minh họa → cất khoa.json + lịch sử cổng → gop_y
                                                    #   (cổng 1 đếm lại) · --minh-hoa: bỏ khong_minh_hoa, chờ kich_ban
  python dieu_phoi.py o_mat     <O> [--goc duoi_phai] [--ti-le 0.85] [--bo-goc 28] [--hien-tu <giây>]   # ô mặt RIÊNG (trước khóa
                                                    #   gói) → slot_rieng.json + chang_b --tu o_mat → đo + cổng 1 lại
  python dieu_phoi.py han_muc   [<O>]   # chỉ in 1 dòng % hạn mức (câu "còn bao nhiêu %")
  python dieu_phoi.py can_edit  <O> --ly-do "…"   # agent sửa cắt trả CẦN EDIT (đổi lần nói) → lời giao agent ytbg-edit MỚI
  python dieu_phoi.py ghi_cong  <O> --cong 1|2 --lan N --ket-qua "completed|lỗi (n)" [--so-loi n]   # AGENT SOÁT gọi
  python dieu_phoi.py ghi_tu_kiem <O> --ai edit|sua-cat|mh --loi n --da-sua n                      # AGENT LÀM gọi
  python dieu_phoi.py gd1_kiem  <O>     # AGENT MINH HỌA GĐ1 gọi làm bước cuối: verify phải sạch (mọi !! là lỗi)
  (agent KHÔNG tự sửa kiem-duyet.json / dieu_phoi.json — chỉ qua 3 lệnh trên)
  python dieu_phoi.py chi_phi   <O>     # LỆNH CUỐI của phiên chạy: bảng chi phí từ lượt đầu phiên chạy tới giờ (mọi phiên)
  (mọi lệnh) thêm `--that <% khung 5 giờ> <% tuần>` = số thật của app (get_usage) → % in ra = số app + tăng ước.
<O> = thư mục kết quả (hoặc _work). Mỗi lệnh:
  1. KIỂM điều kiện chuyển mốc (kiem-duyet.json, xem_thu.txt, khoa.json, file giao) — sai thì TỪ CHỐI (mã 2), không làm gì;
  2. chạy script chặng (bat_dau: thư mục, tạm tuần, kịch bản, nhận giọng nguồn · sau_edit: chụp NEWS từ link kịch bản ·
     do_xong: cong1.py + nghe cách ly mốc ? (1 lần / mã băm) · may_4k: chot4k --may · sau_cong1: chot4k.py (dùng bản ăn may
     nếu hợp lệ) + khoa.py tao + lời giao GĐ2 cho agent MỚI · sau_mh2: khoa.py final · ket_thuc: don_tam.py don + bảng chi phí);
  3. ghi `_work\log_phien.jsonl` (mốc, giờ, kết quả, % hạn mức);
  4. in LỜI GIAO MẪU cho agent kế tiếp (đường dẫn + loại nguồn + lần soát + báo cáo soát trước) — KHÔNG có trường nào để
     chép nhận định / lời kể của agent làm sang cổng (độc lập);
  5. in 1 dòng `% khung 5 giờ · % tuần · quy đổi khoảng vừa qua` (han_muc.py, cộng MỌI phiên).
Việc dài (nhận giọng nguồn ~1', chot4k ~8–10') → phiên chính chạy lệnh này bằng run_in_background rồi đọc kết quả 1 lần.
Mã thoát: 0 = xong, in lời giao · 1 = script chặng báo lỗi (!!) → DỪNG, báo chủ kênh · 2 = từ chối (sai mốc / thiếu file).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

S = Path(__file__).resolve().parent
SK = S.parent
PY = sys.executable
sys.path.insert(0, str(S))
import han_muc  # noqa: E402

MOC = ("bat_dau", "sau_edit", "do_xong", "may_4k", "news", "sau_cong1", "chang_c", "sau_mh2", "ket_thuc", "han_muc", "chi_phi",
       "can_edit", "ghi_cong", "ghi_tu_kiem", "gd1_kiem", "gop_y", "kich_ban", "o_mat", "mo_goi", "duyet", "sua_nhanh", "hoc", "don_canh",
       "storyboard", "gop_y_sb", "gop_y_chung", "sua_chu", "trang_thai")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def tu_W(p):
    p = Path(p)
    return p / "_work" if (p / "_work").is_dir() and not (p / "cut.json").exists() and p.name != "_work" else p


def tu_choi(msg):
    print(f"!! TỪ CHỐI: {msg}")
    sys.exit(2)


def env(st=None):
    e = dict(os.environ, PYTHONIOENCODING="utf-8")
    if st and st.get("tmp"):
        e["TMP"] = e["TEMP"] = st["tmp"]
    return e


def chay(cmd, st=None, in_ra=True, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env(st), **kw)
    out = (r.stdout or "") + (r.stderr or "")
    if in_ra:
        for x in out.splitlines():
            if x.startswith(("!!", "? ", "?  ")) or "TỪ CHỐI" in x:
                print("   " + x[:200])
    return r.returncode, out


def doc_st(W):
    f = W / "dieu_phoi.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def ghi_st(W, st):
    (W / "dieu_phoi.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


def lich_su(W):
    """lịch sử tự kiểm / cổng trong kiem-duyet.json. 18/11 (AB3): agent soát từng ghi kết quả cổng vào khóa RIÊNG ("soat")
    thay vì mảng "lich_su" → sau_cong1 từ chối. Giờ gom mọi dòng có "cong" + "ket_qua" ở khóa lạ về cuối "lich_su" (ghi lại
    file, in cảnh báo) — kết quả vẫn là của agent soát, script chỉ chuyển chỗ."""
    f = W / "kiem-duyet.json"
    if not f.exists():
        return []
    d = json.loads(f.read_text(encoding="utf-8"))
    ls = d.get("lich_su", [])
    lac = [(k, x) for k, v in d.items() if k != "lich_su" and isinstance(v, list)
           for x in v if isinstance(x, dict) and "cong" in x and "ket_qua" in x]
    if lac:
        for k, x in lac:
            if x not in ls:
                ls.append(x)
        for k in {k for k, _ in lac}:
            d.pop(k, None)
        d["lich_su"] = ls
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"?  kiem-duyet.json: chuyển {len(lac)} dòng cổng từ khóa lạ ({', '.join(sorted({k for k, _ in lac}))}) về lich_su")
    return ls


def cong(ls, c):
    return [x for x in ls if str(x.get("cong")) == str(c) and x.get("soat")]


def cuoi_la(ls, keys):
    """mục cuối cùng trong lịch sử có một trong các khóa (tu_kiem_edit / tu_kiem_mh / cong)."""
    for x in reversed(ls):
        if any(k in x for k in keys):
            return x
    return None


def log(W, moc, ket_qua, extra=None):
    f = W / "log_phien.jsonl"
    prev = None
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            try:
                j = json.loads(line)
            except ValueError:
                continue
            t = j.get("luc") or j.get("ket_thuc") or j.get("bat_dau")
            if t:
                prev = t
    tu = datetime.fromisoformat(prev).timestamp() if prev else None
    line, hm = han_muc.mot_dong(tu=tu)
    row = {"buoc": moc, "luc": datetime.now().astimezone().isoformat(timespec="seconds"), "ket_qua": ket_qua, "han_muc": hm}
    if extra:
        row.update(extra)
    with open(f, "a", encoding="utf-8") as fp:
        fp.write(json.dumps(row, ensure_ascii=False) + "\n")
    return line


def loi_giao(ten, dong):
    print(f"\n── LỜI GIAO cho {ten} (gửi NGUYÊN VĂN, không thêm nhận định / lời kể của agent khác) ──")
    for x in dong:
        print(x)
    print("──")


def file_giao(O):
    return sorted(O.glob("*_16x9_final.mp4")), sorted(O.glob("*_voice.wav"))


# ───────────── lật gương theo CHẬU CÂY (26/11, chủ kênh chốt sau video Memory) ─────────────
def quyet_lat(V, W, lat=None):
    """loại A: chau_cay.py dò chậu cây trên khung NGUỒN → (chau_cay.json, dòng lời giao, [câu CẦN HỎI]).
    cây PHẢI → mirror true · cây TRÁI → mirror false · không rõ → hỏi chủ kênh; `lat` = câu trả lời (co|khong) thắng."""
    import chau_cay
    cc = chau_cay.nguon(V, W)
    lat = (lat or "").lower()
    if lat in ("co", "khong"):
        cc.update(mirror=(lat == "co"), nguon_quyet="chủ kênh (--lat)")
        (Path(W) / "chau_cay.json").write_text(json.dumps(cc, ensure_ascii=False, indent=1), encoding="utf-8")
    if cc["mirror"] is None:
        return cc, "", ["!! CẦN HỎI (lật gương): script không thấy rõ chậu cây (cây xanh trong bình trắng) trên khung nguồn — "
                        "hỏi chủ kênh: chậu cây bên phải (→ lật) hay bên trái (→ không lật)? rồi chạy lại bat_dau … --lat co|khong"]
    dong = (f" — LẬT GƯƠNG: {'CÓ' if cc['mirror'] else 'KHÔNG'} → cut.json \"mirror\": {str(cc['mirror']).lower()} ("
            + ("chủ kênh trả lời" if lat in ("co", "khong") else cc["mo_ta"])
            + "; luật 26/11: cây phải → lật, cây trái → không lật; sau lật cây phải nằm bên TRÁI)")
    return cc, dong, []


def loi_mirror(W, st):
    """sau_edit: cut.json "mirror" phải đúng quyết định chậu cây của bat_dau (None = không lệch / chưa quyết)."""
    if st.get("loai") != "A" or st.get("mirror") is None or not (W / "cut.json").exists():
        return None
    mj = bool(json.loads((W / "cut.json").read_text(encoding="utf-8")).get("mirror", False))
    if mj != st["mirror"]:
        return (f"cut.json \"mirror\": {str(mj).lower()} nhưng bat_dau quyết {str(st['mirror']).lower()} theo chậu cây "
                f"({W / 'chau_cay.json'}) → sửa cut.json rồi render lại")
    return None


# ───────────── bat_dau ─────────────
def bat_dau():
    # 30/11 (chủ kênh chốt): THƯ MỤC TUẦN E:\YTB\<năm>-W<tuần> <tên>\ — `--tuan <thư mục tuần> --canh NN` tự lấy video quay
    # chính + mẫu [[ ]] trong 2_nguyen_lieu\NN…\, kịch bản 1_kich_ban\*.docx (phần sau dòng #NN); làm việc ở _may\NN\.
    # (--video <file> vẫn chạy kiểu cũ, ra E:\Claude YTB\<tuần>\…)
    import tuan as TU
    T, nl, kb_canh = None, None, None
    if arg("--tuan"):
        T = Path(arg("--tuan"))
        if not (T / "2_nguyen_lieu").is_dir():
            tu_choi(f"{T} không phải thư mục tuần (thiếu 2_nguyen_lieu) — tạo bằng: python tuan.py tao \"<tên video>\"")
        if not (arg("--canh") or "").isdigit():
            tu_choi("cần --canh NN (số cảnh, khớp dòng #NN trong kịch bản và tên thư mục cảnh)")
        n = int(arg("--canh"))
        import kich_ban as KB
        kbs = TU.kich_ban_docx(T)
        if len(kbs) > 1:
            tu_choi(f"1_kich_ban có {len(kbs)} file .docx — chỉ để 1 kịch bản cho cả video")
        dd = TU.doan_canh(KB.doc_doan(kbs[0]), n) if kbs else None
        if kbs and not dd:
            tu_choi(f"kịch bản {kbs[0].name} không có phần cảnh #{n:02d} (dòng riêng `#{n:02d}` trước đoạn của cảnh)")
        nl, loi_nl, cb_nl = TU.quet(T, n, dd)
        for x in cb_nl:
            print("?  " + x)
        if loi_nl and "--bo-qua-thieu" not in sys.argv:
            print("\n".join("!! " + x for x in loi_nl) + "\n→ HỎI chủ kênh (gộp 1 câu): bổ sung / đổi tên file trong "
                  f"{T / '2_nguyen_lieu'} rồi chạy lại (hoặc thêm --bo-qua-thieu nếu cố ý thiếu)")
            sys.exit(1)
        if nl and nl.get("phan"):                 # 01/12: các phần #N.1, #N.2… nối tiếp → 1 nguồn (ghep_phan.py)
            Wg = T / "_may" / nl["canh"] / "_work"
            Wg.mkdir(parents=True, exist_ok=True)
            ng = Wg / "nguon_ghep.mov"
            if not ng.exists():
                print(f"nối {len(nl['phan'])} phần → {ng} …", flush=True)
                files = []
                for k, g in enumerate(nl["phan"], 1):   # cùng số phần có video + voice → đồng bộ trước (dong_bo.py)
                    if len(g) == 2:
                        pk = Wg / f"phan_{k}_dong_bo.mov"
                        r = subprocess.run([PY, S / "dong_bo.py", g[0], g[1], pk, "--khop-dau"], capture_output=True, text=True,
                                           encoding="utf-8", errors="replace")
                        print(f"  phần {k}: " + " ".join(x for x in r.stdout.splitlines() if x.startswith(("lệch", "!!", "?", "ĐỒNG"))))
                        if r.returncode or not pk.exists():
                            print(f"!! phần {k}: voice {Path(g[1]).name} không khớp video {Path(g[0]).name} → HỎI chủ kênh")
                            sys.exit(1)
                        files.append(str(pk))
                    else:
                        files.append(g[0])
                r = subprocess.run([PY, S / "ghep_phan.py", ng, *files], capture_output=True, text=True,
                                   encoding="utf-8", errors="replace")
                kq = [x for x in r.stdout.splitlines() if x.startswith("{")]
                if r.returncode or not kq:
                    print("!! nối phần lỗi:\n" + (r.stdout + r.stderr)[-600:]); sys.exit(1)
                nl["khong_mat"] = json.loads(kq[-1])["khong_mat"]
                (Wg / "ghep_phan.json").write_text(kq[-1], encoding="utf-8")
            else:
                nl["khong_mat"] = json.loads((Wg / "ghep_phan.json").read_text(encoding="utf-8"))["khong_mat"]
            nl["video"] = str(ng)
        if not nl or not nl.get("video"):
            tu_choi("không xác định được video quay chính của cảnh")
        V = Path(nl["video"])
        kb_canh = (kbs[0], n) if kbs else None
    else:
        V = arg("--video")
        if not V or not Path(V).exists():
            tu_choi("cần --tuan <thư mục tuần> --canh NN (hoặc --video <file> kiểu cũ)")
        V = Path(V)
    # 30/11: LOẠI NGUỒN máy tự nhận (tuan.nhan_nguon) — chỉ quyết phần kỹ thuật; --loai = chủ kênh ghi đè
    loai = (arg("--loai") or (nl or {}).get("loai") or "A").upper()
    if loai not in ("A", "B", "C", "V"):
        tu_choi("--loai phải là A, B, C hoặc V")
    for _pc in (arg("--phong-cach") or "").split(","):     # 02/12: 1 tên hoặc BỘ "a,b,c" (xen kẽ theo đoạn)
        if _pc.strip() and not (SK / "remotion" / "phong_cach" / _pc.strip() / "phong_cach.json").exists():
            tu_choi(f"không có phong cách \"{_pc.strip()}\" — xem: python phong_cach.py ds")
    t0 = time.time()
    rc, out = chay(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "format=duration", "-of", "csv=p=0", V], in_ra=False)
    if rc:
        tu_choi(f"không đọc được {V}")
    tai = time.time() - t0
    if T:
        O = T / "_may" / nl["canh"]
        (O / "_work").mkdir(parents=True, exist_ok=True)
    else:
        rc, out = chay([PY, S / "thu_muc.py", "tao", V.stem], in_ra=False)
        O = Path(out.strip().splitlines()[-1])
    W = O / "_work"
    if not (W / "kiem-duyet.json").exists():
        (W / "kiem-duyet.json").write_text(json.dumps({"lich_su": []}, ensure_ascii=False), encoding="utf-8")
    rc, out = chay([PY, S / "don_tam.py", "tao", O], in_ra=False)
    m = re.search(r'export TMP="([^"]+)"', out)
    exp = m[0] + '; export TEMP="$TMP"' if m else ""
    st = {"video": str(V), "loai": loai, "tmp": m[1].replace("\\\\", "\\") if m else "", "export": exp, "voice": arg("--voice") or (nl or {}).get("voice"),
          "ten_rieng": arg("--ten-rieng"), "yeu_cau": arg("--yeu-cau"), "cho_kich_ban": "--cho-kich-ban" in sys.argv, "khong_minh_hoa": "--khong-minh-hoa" in sys.argv,
          # 29/11 (chủ kênh chốt): sub ra file .srt (không in hình) trừ khi --sub-in; loại A/V dừng chờ chủ kênh DUYỆT bản
          # cắt sau cổng 1 (trước khóa gói / minh họa) trừ khi --khong-duyet
          "sub": "in" if "--sub-in" in sys.argv else "srt",
          # 02/12: phong cách minh họa (thư viện remotion/phong_cach/<tên>/ — `phong_cach.py ds`); mặc định claude-toi
          # 02/12 (chủ kênh): mặc định BỘ 3 phong cách xen kẽ theo cụm ý — so-tay-ho-phach (dạy, đầu bộ: SCREEN / NEWS dùng) ·
          #   mau-khoi-nhip (nhấn) · dem-cam (trình diễn). 1 phong cách cố định: --phong-cach claude-toi
          "phong_cach": arg("--phong-cach") or "so-tay-ho-phach,mau-khoi-nhip,dem-cam",
          "duyet_chu_kenh": loai in ("A", "V") and "--khong-duyet" not in sys.argv, "bat_dau": datetime.now().astimezone().isoformat(timespec="seconds"),
          # 18/11: lượt đầu của phiên chạy (trước bat_dau) — bảng chi phí tính từ đây, không mất lượt chuẩn bị
          "dau_phien": datetime.fromtimestamp(han_muc.dau_phien(han_muc.nap(), time.time())).astimezone().isoformat(timespec="seconds")}
    if T:
        st.update(tuan=str(T), canh=nl["canh"], ten=nl["ten"])
        (W / "nguyen_lieu.json").write_text(json.dumps(nl, ensure_ascii=False, indent=1), encoding="utf-8")
    free = shutil.disk_usage("C:\\").free / 1e9
    print((f"cảnh {nl['canh']} \"{nl['ten']}\" · video quay: {V.name} · làm việc ở {O}" if T else
           f"thư mục kết quả (tên TẠM, agent edit đổi sau khi nghe): {O}") + f"\n{exp}\nổ C: còn {free:.0f} GB · đọc nguồn {tai:.0f}s")
    if free < 30:
        print("!! ổ C: còn < 30 GB → báo chủ kênh trước khi chạy")
    hoi = []
    if loai == "V":
        rc, out = chay([PY, S / "voice_nen.py", V, W], st)
        if rc:
            print("!! voice_nen.py lỗi:\n" + out[-800:]); sys.exit(1)
        st["video"] = str(W / "nguon_voice.mkv")
    # 30/11 (chủ kênh): KHÔNG lật gương — chủ kênh tự lật trước khi gửi. cut.json "mirror" luôn false.
    lat_dong = " — KHÔNG lật gương (cut.json \"mirror\": false; chủ kênh tự lật)"
    st["mirror"] = False
    if nl:
        print(f"loại nguồn: {loai} — {nl.get('nguon', '?')}" + (" (chủ kênh ghi đè --loai)" if arg("--loai") else ""))
    if loai == "A" and st.get("voice"):
        # quay camera có mic + voice thu riêng song song → đồng bộ bằng tiếng 1 lần, ghép voice vào → 1 file như quay liền
        dbo = W / "dong_bo.mov"
        rc, out = chay([PY, S / "dong_bo.py", V, st["voice"], dbo], st)
        print("\n".join(x for x in out.splitlines() if x.startswith(("lệch", "!!", "ĐỒNG BỘ"))))
        if rc or not dbo.exists():
            hoi.append("!! không đồng bộ được voice riêng với video quay (xem dòng trên) — hỏi chủ kênh: voice này có quay "
                       "song song với video không? (bỏ voice ra khỏi thư mục cảnh = dùng tiếng camera)")
        else:
            st["video"] = str(dbo)
            st["voice_da_ghep"] = True
    kb = arg("--kich-ban") or (str(kb_canh[0]) if kb_canh else None)
    if kb:
        rc, out = chay([PY, S / "kich_ban.py", "doc", kb, O] + (["--canh", str(kb_canh[1])] if kb_canh else []), st)
        hoi += [x for x in out.splitlines() if x.startswith("!!")]
        st["kich_ban"] = kb
        k = json.loads((W / "kich_ban.json").read_text(encoding="utf-8")) if (W / "kich_ban.json").exists() else {"cau": []}
        if any(c.get("loai") == "SCREEN" for c in k["cau"]) and nl:
            am = TU.mau_man_hinh(nl, W) or (W / "mau_man_hinh")     # liên kết cứng mẫu S1…, S2… (không tốn chỗ)
            (W / "anh_man_hinh_can.txt").write_text(str(am), encoding="utf-8")
            print(f"SCREEN: {len(nl['screen'])} khối [[ ]] · mẫu → {am} (khối k = file S<k>…; nguyen_lieu.json)")
        elif any(c.get("loai") == "SCREEN" for c in k["cau"]):
            am = V.parent / "anh_man_hinh"
            # 17/11 (A/B IMG_0166): clip có thể chỉ là 1 phần kịch bản → ở đây CHỈ cảnh báo; chặn thật ở `kich_ban.py gioi`
            # (sau edit, khi biết đoạn SCREEN có thật trong lời đã cắt không) — gioi đọc lại đường dẫn từ file dưới
            (W / "anh_man_hinh_can.txt").write_text(str(am), encoding="utf-8")
            if not am.is_dir() or not any(am.iterdir()):
                print(f"?  CẢNH BÁO: kịch bản có đoạn [[ ]] (SCREEN) nhưng chưa có mẫu ở {am} — chưa chặn; nếu đoạn SCREEN "
                      "có trong clip thì `kich_ban.py gioi` sẽ chặn → lúc đó mới hỏi chủ kênh (ảnh / video quay màn hình)")
            else:
                print(f"SCREEN: có mẫu ở {am} — đối chiếu remotion/khuon/src/kho_giao_dien/DANH_MUC.md, thiếu màn hình nào thì hỏi")
    # 30/11: CÁCH EDIT do ký hiệu kịch bản quyết — không kịch bản / chỉ đoạn không bọc = GIỮ HÌNH GỐC, không minh họa
    kbj = json.loads((W / "kich_ban.json").read_text(encoding="utf-8")) if (W / "kich_ban.json").exists() else {"cau": []}
    co_ky_hieu = any(c.get("loai", "FACE") != "FACE" or c.get("news") for c in kbj["cau"])
    if not co_ky_hieu and not st.get("cho_kich_ban"):
        st["khong_minh_hoa"] = True
        print("cách edit: không có ký hiệu → GIỮ HÌNH GỐC cả cảnh, không minh họa")
    elif loai in ("B", "C") and co_ky_hieu:
        print("?  cảnh quay màn hình có ký hiệu minh họa — đợt này CHƯA hỗ trợ minh họa trên nguồn quay màn hình → làm hình "
              "gốc cả cảnh; BÁO chủ kênh")
    # nhận giọng NGUỒN (việc dài biết trước → chạy ngoài agent): large-v3 → src_words.json
    if loai in ("A", "V") and "--bo-nhan-giong" not in sys.argv and not (W / "src_words.json").exists():
        from hang_doi import nang
        with nang("nhận giọng large-v3", O):
            chay([PY, S / "ram.py", "cho"], st, in_ra=False)
            t1 = time.time()
            rc, out = chay([PY, S / "sm_overlay.py", "transcribe", st["video"], "-o", W / "src_words.json", "--model", "large-v3"], st)
        print(f"nhận giọng nguồn large-v3: {'OK' if rc == 0 else '!! LỖI'} {time.time() - t1:.0f}s → {W / 'src_words.json'}")
        st["nhan_giong_nguon_giay"] = round(time.time() - t1)
        if rc:
            print(out[-800:])
    ghi_st(W, st)
    line = log(W, "bat_dau", "hỏi chủ kênh" if hoi else "giao edit", {"video": str(V), "loai": loai})
    if hoi:
        print("\n".join(hoi) + "\n→ HỎI chủ kênh (gộp 1 câu) trước khi gọi agent edit.")
        print(line); sys.exit(1)
    loi_giao("agent ytbg-edit (subagent_type: ytbg-edit)", [
        f"Video gốc: {st['video']}",
        f"Thư mục kết quả: {O}",
        f"Lệnh tạm (đầu mỗi lệnh Bash nặng): {exp}",
        f"Loại nguồn: {loai}" + {"A": lat_dong, "V": " (chỉ có voice — chi_voice.txt)", "B": "", "C": ""}[loai],
        f"Voice thu riêng: {st['voice'] or 'không'} · Tên riêng: {st['ten_rieng'] or 'không'} · Yêu cầu riêng: {st['yeu_cau'] or 'không'}",
        f"Kịch bản: {W / 'kich_ban.txt'}" if kb else "Kịch bản: không",
        *([f"GHI CHÚ của chủ kênh ({x['file']}, nguyên văn): {x['noi_dung'].strip()}" for x in (nl or {}).get("ghi_chu", [])]),
        "Sub: bạn KHÔNG làm sub / hook / hiệu ứng — chang_b.py tự dựng words_final + <tên>_sub.srt",
        f"Nhận giọng nguồn: {'đã có ' + str(W / 'src_words.json') + ' (KHÔNG chạy lại transcribe)' if (W / 'src_words.json').exists() else 'chưa — tự chạy'}",
        ("Thư mục CỐ ĐỊNH (thư mục tuần) — KHÔNG đổi tên, KHÔNG chạy thu_muc.py doi. " if T else "")
        + "Trả: TRẠNG THÁI: CHỜ CHỦ KÊNH DUYỆT (hoặc CẦN HỎI)" + ("" if T else " + đường dẫn thư mục MỚI sau khi đổi tên")
        + ". Báo cáo ≤ 3 KB.",
    ])
    print(f"Agent trả CHỜ CHỦ KÊNH DUYỆT → python dieu_phoi.py sau_edit \"{O if T else '<thư mục MỚI>'}\"")
    print(line)


# ───────────── đo cổng 1: 1 lần, do script, gắn mã băm (bước 4, 18/11) ─────────────
DO_FILES = ("cut.json", "segments.json", "words_final.json", "cut_16x9_enh.mp4", "xem_thu_cong1.mp4", "face.mp4",
            "face_crop.json", "slot.json", "plan.json")


def ma_do(W):
    """MÃ BĂM của mọi thứ phép đo cổng 1 đọc (bản cắt + sub + ô mặt + voice). Đổi → đo lại. File > 8 MB: cỡ + 4 MB đầu +
    4 MB cuối (nhanh; mọi lần render lại đều đổi); file nhỏ: cả nội dung."""
    import hashlib
    h = hashlib.sha256()
    for f in [W / n for n in DO_FILES] + list(file_giao(W.parent)[1]):
        if not f.exists():
            h.update(f"{f.name}:-".encode()); continue
        n = f.stat().st_size
        h.update(f"{f.name}:{n}".encode())
        with open(f, "rb") as fp:
            if n <= 8 << 20:
                h.update(fp.read())
            else:
                h.update(fp.read(4 << 20)); fp.seek(-(4 << 20), 2); h.update(fp.read())
    return h.hexdigest()[:12]


def thu_muc_do(W, ma):
    return W / "do_cong1" / ma


# ───────────── agent sửa cắt nhỏ (18/11, review lần 2 mục 2) ─────────────
def loi_giao_sua_cat(W, st, nguon, viec):
    """Sửa sau số đo !! / sau cổng 1 = agent ytbg-sua-cat MỚI (khung ~10k, không lịch sử) — KHÔNG SendMessage agent edit cũ
    (AB3: gọi tiếp edit sau 336 s → ghi lại đệm 148k + mang ngữ cảnh ~150k ≈ 6 điểm)."""
    O = W.parent
    loi_giao("agent ytbg-sua-cat MỚI (subagent_type: ytbg-sua-cat) — SỬA BẢN CẮT NHỎ", [
        f"Thư mục kết quả: {O}",
        f"Video gốc: {st['video']}",
        f"Lệnh tạm: {st['export']}",
        f"Chỉ định: {nguon}",
        f"Việc: {viec}",
        f"Bản cắt: {W / 'cut.json'} (_notes = lý do của lần cắt trước) · chỗ ngắt: {W / 'xu_ly_cho_ngat.json'}",
        "Trả: CHỜ CỔNG 1 (đã chạy chang_b.py + ghi_tu_kiem) hoặc CẦN EDIT: <mốc — vì sao phải đổi lần nói>. Báo cáo ≤ 2 KB.",
    ])
    print(f"Trả CHỜ CỔNG 1 → python dieu_phoi.py sau_edit \"{O}\"  ·  trả CẦN EDIT → python dieu_phoi.py can_edit \"{O}\" "
          "--ly-do \"<nguyên văn dòng CẦN EDIT>\"")


def can_edit(W):
    """agent sửa cắt trả CẦN EDIT (phải đổi LẦN NÓI) → lời giao agent ytbg-edit MỚI (Việc 3) — không SendMessage agent cũ."""
    O = W.parent
    st = doc_st(W)
    ly = arg("--ly-do", "")
    if not ly:
        tu_choi("cần --ly-do \"<nguyên văn dòng CẦN EDIT của agent sửa cắt>\"")
    ls = lich_su(W)
    c1 = cong(ls, 1)
    bc = W / f"soat_c1_lan_{c1[-1]['soat']}.md" if c1 else None
    d = st.get("do") or {}
    so_do = W / "do_cong1" / d["ma"] / "cong1_bao_cao.md" if d.get("ma") else None
    log(W, "can_edit", ly[:200])
    loi_giao("agent ytbg-edit MỚI (subagent_type: ytbg-edit) — VIỆC 3: ĐỔI LẦN NÓI theo chỉ định", [
        f"Video gốc: {st['video']}",
        f"Thư mục kết quả: {O}",
        f"Lệnh tạm: {st['export']}",
        f"Loại nguồn: {st['loai']}" + (f" — mirror: {str(st['mirror']).lower()} (chau_cay.json, giữ nguyên)" if st.get("mirror") is not None else ""),
        "Bản cắt đã có (KHÔNG làm lại từ đầu): cut.json + _notes, src_words.json, xu_ly_cho_ngat.json — chỉ đổi lần nói ở mốc được chỉ.",
        f"Chỉ định (agent sửa cắt): {ly}",
        "Báo cáo nguồn: " + " · ".join(str(x) for x in (bc, so_do) if x and x.exists()),
        "Xong: chang_b.py → ghi_tu_kiem → trả CHỜ CỔNG 1.",
    ])
    print(f"Sau khi edit trả → python dieu_phoi.py sau_edit \"{O}\"")
    print(han_muc.mot_dong()[0])


def ghi_cong(W):
    """(mục 8) agent soát KHÔNG tự sửa kiem-duyet.json: ghi kết quả cổng bằng lệnh này (AB3: ghi nhầm khóa 'soat')."""
    c, N, kq = arg("--cong"), arg("--lan"), arg("--ket-qua", "")
    if c not in ("1", "2") or not (N or "").isdigit():
        tu_choi("cần --cong 1|2 --lan N --ket-qua \"completed\"|\"lỗi (n)\" [--so-loi n]")
    if not (kq.startswith("completed") or kq.startswith("lỗi")):
        tu_choi("--ket-qua phải bắt đầu bằng 'completed' hoặc 'lỗi'")
    ls = lich_su(W)
    if int(N) != len(cong(ls, c)) + 1:
        tu_choi(f"cổng {c} đang ở lần {len(cong(ls, c)) + 1}, không phải lần {N}")
    bc = W / f"soat_c{c}_lan_{N}.md"
    if not bc.exists():
        tu_choi(f"chưa có báo cáo {bc.name} — ghi báo cáo trước rồi mới ghi kết quả")
    f = W / "kiem-duyet.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    d.setdefault("lich_su", []).append({"cong": int(c), "soat": int(N), "ket_qua": kq,
                                        "so_loi": int(arg("--so-loi", "0") or 0),
                                        "luc": datetime.now().astimezone().isoformat(timespec="seconds")})
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"đã ghi cổng {c} lần {N}: {kq} → {f}")


def ghi_tu_kiem(W):
    """agent edit / sửa cắt / minh họa ghi lần tự kiểm bằng lệnh này (không sửa JSON tay)."""
    ai = arg("--ai", "")
    if ai not in ("edit", "sua-cat", "mh"):
        tu_choi("cần --ai edit|sua-cat|mh --loi n --da-sua n")
    f = W / "kiem-duyet.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    ls = d.setdefault("lich_su", [])
    khoa = "tu_kiem_mh" if ai == "mh" else "tu_kiem_edit"
    k = sum(1 for x in ls if khoa in x) + 1
    bc = W / ({"edit": f"tu_kiem_edit_{k}.md", "sua-cat": f"sua_cat_{k}.md", "mh": f"tu_kiem_mh_{k}.md"}[ai])
    if ai != "mh" and not bc.exists():
        tu_choi(f"chưa có {bc.name} (bảng Mã | đạt/lỗi | bằng chứng | đã sửa) — ghi file trước")
    if ai != "mh" and (W / "chang_b.json").exists():
        cb = json.loads((W / "chang_b.json").read_text(encoding="utf-8"))
        if cb.get("ket_qua") != "OK":
            tu_choi(f"chang_b.json: {cb.get('ket_qua')} — chạy chang_b.py tới OK trước khi ghi tự kiểm")
    ls.append({khoa: k, "ai": ai, "loi": int(arg("--loi", "0") or 0), "da_sua": int(arg("--da-sua", "0") or 0),
               "file": bc.name, "luc": datetime.now().astimezone().isoformat(timespec="seconds")})
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"đã ghi {khoa} {k} ({ai}) → {f}")


def gd1_kiem(W):
    """(mục 8) agent minh họa GĐ1 chạy lệnh này làm bước CUỐI: npm run verify — MỌI dòng !! (kể cả 'chỉ còn N frame để thấy',
    'sát cuối đoạn') là LỖI, GĐ1 sửa trước khi trả CHỜ KHÓA GÓI (AB3: b02 thiếu 1 khung bị để lại → tốn 1 agent sửa cảnh)."""
    P = W / "anim"
    if not (P / "package.json").exists():
        tu_choi(f"không có dự án Remotion {P}")
    npm = shutil.which("npm") or "npm"
    r = subprocess.run([npm, "run", "verify"], cwd=P, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       shell=os.name == "nt")
    out = (r.stdout or "") + (r.stderr or "")
    loi = [x.strip() for x in out.splitlines() if "!!" in x]
    ok = r.returncode == 0 and not loi
    (W / "gd1_kiem.json").write_text(json.dumps({"ok": ok, "luc": datetime.now().astimezone().isoformat(timespec="seconds"),
                                                 "loi": loi[:30]}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("GĐ1 OK — verify sạch" if ok else "!! GĐ1 CHƯA XONG — verify còn lỗi (sửa rồi chạy lại lệnh này):\n" + "\n".join(loi[:20]))
    if ok:                                   # 02/12: sửa storyboard xong → bỏ "sb" khỏi danh sách đang sửa
        st = doc_st(W)
        if "sb" in st.get("dang_sua", []):
            st["dang_sua"] = [x for x in st["dang_sua"] if x != "sb"]
            ghi_st(W, st)
    sys.exit(0 if ok else 1)


# ───────────── minh họa GĐ1 (dùng chung: sau_edit lần đầu · kich_ban sau khi cắt) ─────────────
def _news_kich_ban(W, st):
    """NEWS từ link chủ kênh gửi (script, không cần agent) — chạy TRƯỚC khi gọi minh họa GĐ1."""
    # 25/11: vùng << >> (nhiều câu, 1 bài) có link → 1 ảnh + mỗi câu nói 1 câu gạch (" || "); KHÔNG link → news_can_nguon.json
    #   (mục kb_news_<k>; GĐ1 đổi beat theo id rồi `dieu_phoi news` giao ytbg-news) — không tự tìm nguồn ở đây.
    tin, can = [], []
    if (W / "kich_ban.json").exists() and any(c.get("news") for c in json.loads((W / "kich_ban.json").read_text(encoding="utf-8"))["cau"]):
        chay([PY, S / "anim.py", "prep", W, "--som"], st, in_ra=False)
        runs = json.loads((W / "doan_kich_ban.json").read_text(encoding="utf-8")) if (W / "doan_kich_ban.json").exists() else []
        k = 0
        for r in runs:
            if not r.get("news") and not r.get("can_nguon"):
                continue
            k += 1
            bid = f"kb_news_{k}"
            cm = r.get("cau_moc") or []
            if r.get("can_nguon"):
                can.append({"beat": bid, "moc": r["s"], "het": r["e"], "cau_noi": r["text"], "chu_de": "", "tu_khoa": [],
                            "vung": True, "cau_moc": [{"s": c["s"], "e": c["e"], "text": c["text"]} for c in cm]})
                tin.append(f"  {bid} @{r['s']:.1f}–{r['e']:.1f}s bản cắt: vùng << >> {len(cm)} câu, KHÔNG link → "
                           "news_can_nguon.json (đổi beat theo id, điền chu_de / tu_khoa; KHÔNG xóa mục)")
                print(f"NEWS {bid}: vùng << >> chưa link → news_can_nguon.json (ytbg-news tìm)")
                continue
            loi = " || ".join(c["text"] for c in cm) if len(cm) > 1 else r["text"]
            rc, out = chay([PY, S / "chup_bai.py", r["news"], "--gan", loi, W / "anim", bid], st, in_ra=False)
            kq = {0: "OK câu tự chọn — PHẢI so lại với lời", 3: "? không chắc câu → tự chọn (xem _ung_vien.json)"}.get(rc, "!! link lỗi → báo phiên chính")
            tin.append(f"  {bid} @{r['s']:.1f}s bản cắt{f' (vùng << >> {len(cm)} câu → {len(cm)} câu gạch)' if len(cm) > 1 else ''}: "
                       f"{r['news']} → {kq}")
            print(f"NEWS {bid}: {kq}")
    if can:
        (W / "news_can_nguon.json").write_text(json.dumps(can, ensure_ascii=False, indent=1), encoding="utf-8")
    return tin


def _loi_giao_gd1(W, st, tin, som=False):
    pc = st.get("phong_cach") or "claude-toi"
    loi_giao("agent ytbg-minh-hoa MỚI (subagent_type: ytbg-minh-hoa) — GIAI ĐOẠN 1 " + (
        "(TRƯỚC duyệt — để làm STORYBOARD gửi chủ kênh cùng bản cắt)" if som else "(chủ kênh ĐÃ DUYỆT bản cắt, gói đã khóa)"), [
        f"Thư mục kết quả: {W.parent}",
        ("Giai đoạn 1 SỚM (02/12): bản cắt CHƯA duyệt / chưa khóa — gói hiện tại (bản xem thử 1080p) dùng để viết kịch bản minh "
         "họa + code cảnh; chủ kênh sẽ duyệt bản cắt và STORYBOARD (ảnh nháp từng cảnh) CÙNG LÚC. Chạy `anim.py prep <W> --som`. "
         if som else
         "Giai đoạn 1: chủ kênh đã duyệt bản cắt (thay cổng 1), gói bàn giao ĐÃ KHÓA (khoa.json) là CHUẨN. ")
        + "Giữ nguyên luật ký hiệu kịch bản (// \\\\ · [[ ]] · (( )) · << >> · <( )>). Đọc luật, kịch bản, code cảnh, verify — KHÔNG "
        "render (storyboard do phiên chính chạy bằng script), KHÔNG nhận giọng. MỌI chữ hiện trên hình qua chu(ID, \"khoa\", "
        "\"…\") (verify báo !! CHU). → ghi _work\\ban_giao_gd1.md → gd1_kiem → trả CHỜ KHÓA GÓI.",
        f"Phong cách: {pc} — đọc anim/phong_cach.md" + (" (BỘ nhiều phong cách: mỗi beat ANIM ghi `phong_cach`, xen kẽ theo "
        "cụm ý; trong cảnh `const C = mau(ID); const T = chuPC(ID);` — verify báo !! PC)" if "," in pc else " (màu đã nạp vào tokens.ts C)"),
        f"Lệnh tạm: {st['export']}",
        f"Yêu cầu riêng: {st.get('yeu_cau') or 'không'}",
    ] + ([f"Kịch bản ký hiệu: {W / 'kich_ban.txt'} (nạp sau khi cắt — `kich_ban.py gioi` gióng vào lời đã cắt)"]
         if (W / "kich_ban.json").exists() else [])
      + (["NEWS từ kịch bản (có link: đã chụp ảnh + câu gạch ở anim/assets/news/kb_news_*.png/.json — đổi tên theo beat id; "
          "vùng << >> = 1 beat NEWS giữ bài SUỐT vùng, `vung: true`, anchors = trang + mỗi câu nói 1 câu gạch):"]
         + tin if tin else []))


# ───────────── kich_ban: nạp kịch bản ký hiệu SAU khi cắt (20/11) ─────────────
KY = {"2D": ("// ", " \\\\"), "SCREEN": ("[[ ", " ]]"), "3D": ("(( ", " ))"), "FACE": ("", "")}


def kich_ban_sau(W):
    """Video nói KHÔNG kịch bản: chủ kênh duyệt bản cắt rồi mới chỉ định ký hiệu. `--toan-bo 2D|SCREEN|3D|FACE` dựng kịch
    bản từ lời ĐÃ CẮT (words_final.txt) bọc 1 ký hiệu; `--file` = kịch bản chủ kênh viết. → kich_ban.py doc (như bat_dau)
    → in lời giao minh họa GĐ1 (GĐ1 cũ, nếu đã chạy, bị thay: ban_giao_gd1 / gd1_kiem đổi tên *_truoc_kich_ban)."""
    O = W.parent
    st = doc_st(W)
    if st.get("loai") not in ("A", "V"):
        tu_choi("chỉ loại A / V có minh họa")
    lg = (W / "log_phien.jsonl").read_text(encoding="utf-8") if (W / "log_phien.jsonl").exists() else ""
    if '"buoc": "chang_c"' in lg[lg.rfind('"buoc": "mo_goi"') + 1:]:          # 26/11: chỉ tính sau lần mo_goi cuối
        tu_choi("chặng C đã chạy — kịch bản phải nạp TRƯỚC chặng C")
    tb, f = arg("--toan-bo"), arg("--file")
    if bool(tb) == bool(f):
        tu_choi("cần đúng 1 trong --toan-bo 2D|SCREEN|3D|FACE hoặc --file <.docx|.txt>")
    if tb:
        tb = tb.upper()
        if tb not in KY:
            tu_choi(f"--toan-bo {tb}: chỉ nhận 2D | SCREEN | 3D | FACE")
        if tb == "FACE":                     # 20/11: cả video mặt toàn khung = KHÔNG minh họa (không GĐ1 / chặng C / cổng 2)
            if (W / "ban_giao_gd1.md").exists():
                print("?  GĐ1 đã chạy — bỏ, không dùng (video không minh họa)")
            st["khong_minh_hoa"] = True
            ghi_st(W, st)
            if (W / "xem_thu_o_mat.mp4").exists() and (W / "plan.json").exists():   # bản xem thử = mặt toàn khung + sub
                rc, out = chay([PY, S / "chang_b.py", W, "--tu", "phu_sub"], st)
                print("\n".join(out.splitlines()[-3:]))
                if rc:
                    print("!! chang_b --tu phu_sub lỗi → DỪNG, báo chủ kênh"); sys.exit(1)
            log(W, "kich_ban", "toàn bộ FACE → không minh họa")
            if (W / "khoa.json").exists():
                return _final_khong_mh(W, st)
            print("KHÔNG MINH HỌA: cả video giữ mặt toàn khung. Chủ kênh duyệt → python dieu_phoi.py duyet "
                  f"\"{O}\" (4K + khóa gói + final + khoa final) → ket_thuc")
            return
        if not (W / "words_final.txt").exists():
            tu_choi("thiếu words_final.txt (bản cắt chưa xong)")
        loi = [re.sub(r"^\[[\d:.]+\]\s*", "", x).strip() for x in
               (W / "words_final.txt").read_text(encoding="utf-8").splitlines()]
        mo, dong = KY[tb]
        f = W / "kich_ban_tu_ban_cat.txt"
        f.write_text(mo + " ".join(x for x in loi if x) + dong + "\n", encoding="utf-8")
    elif not Path(f).exists():
        tu_choi(f"không thấy {f}")
    rc, out = chay([PY, S / "kich_ban.py", "doc", f, O], st)
    hoi = [x for x in out.splitlines() if x.startswith("!!")]
    if rc or hoi:
        print("\n".join(hoi) or out[-600:])
        print("→ HỎI chủ kênh (gộp 1 câu), sửa kịch bản rồi chạy lại lệnh này."); sys.exit(1)
    k = json.loads((W / "kich_ban.json").read_text(encoding="utf-8"))
    if _chi_the(W, st, k):
        return
    if any(c.get("loai") == "SCREEN" for c in k["cau"]):
        am = O / "anh_man_hinh"              # 26/11: mẫu cạnh thư mục kết quả trước, rồi cạnh video gốc
        if not am.is_dir() or not any(am.iterdir()):
            am = Path(st["video"]).parent / "anh_man_hinh"
        (W / "anh_man_hinh_can.txt").write_text(str(am), encoding="utf-8")
        if not am.is_dir() or not any(am.iterdir()):
            print(f"?  có đoạn [[ ]] (SCREEN) mà chưa có mẫu ở {am} — `kich_ban.py gioi` sẽ chặn; hỏi chủ kênh ảnh / video quay màn hình")
    for n in ("ban_giao_gd1.md", "gd1_kiem.json"):
        if (W / n).exists():
            (W / n).replace(W / n.replace(".", "_truoc_kich_ban.", 1))
            print(f"?  GĐ1 cũ (không kịch bản) bị thay: {n} → {n.replace('.', '_truoc_kich_ban.', 1)}")
    st["kich_ban"] = str(f)
    st["gd1_da_giao"] = True
    tin = _news_kich_ban(W, st)
    ghi_st(W, st)
    dem = {}
    for c in k["cau"]:
        dem[c.get("loai", "FACE")] = dem.get(c.get("loai", "FACE"), 0) + 1
    log(W, "kich_ban", "nạp sau khi cắt: " + " · ".join(f"{a} {b} câu" for a, b in dem.items()))
    print(f"kịch bản: {W / 'kich_ban.txt'} · " + " · ".join(f"{a} {b} câu" for a, b in dem.items()))
    _loi_giao_gd1(W, st, tin)
    _sau_gd1(O)
    print(han_muc.mot_dong()[0])


def _chi_the(W, st, k):
    """26/11 (chủ kênh): kịch bản chỉ có FACE + THẺ <( … )> = mặt TOÀN KHUNG cả video, đoạn THẺ thêm thẻ sticker 2D bên
    phải ngang đỉnh đầu → KHÔNG GĐ1 / chặng C / cổng 2: sau_cong1 = chot4k → the_phu.py (phủ thẻ) → phủ sub → khoa final.
    Trộn THẺ với 2D / SCREEN / 3D / NEWS: chưa hỗ trợ → từ chối (hỏi chủ kênh bỏ bớt một kiểu). → True nếu đã xử lý."""
    loai = {c.get("loai", "FACE") for c in k["cau"]}
    if "THE" not in loai:
        if st.pop("the_phu", None):
            st["khong_minh_hoa"] = False
            ghi_st(W, st)
        return False
    khac = (loai - {"FACE", "THE"}) | ({"NEWS"} if any(c.get("news") for c in k["cau"]) else set())
    if khac:
        tu_choi("kịch bản trộn THẺ <( … )> với " + ", ".join(sorted(khac)) +
                " — chưa hỗ trợ trong cùng video; hỏi chủ kênh rồi nạp lại")
    st.update(khong_minh_hoa=True, the_phu=True)
    ghi_st(W, st)
    n = sum(c["loai"] == "THE" for c in k["cau"])
    log(W, "kich_ban", f"FACE + THẺ ({n} câu) → không minh họa, duyet phủ thẻ")
    if (W / "khoa.json").exists():
        _final_khong_mh(W, st)
        return True
    print(f"THẺ PHỦ: {n} câu <( … )> — mặt toàn khung cả video, thẻ sticker bên phải ngang đỉnh đầu (the_phu.py). "
          f"KHÔNG GĐ1 / chặng C / cổng 2. Chủ kênh duyệt → python dieu_phoi.py duyet \"{W.parent}\" (4K → phủ thẻ → "
          "khoa final) → gửi chủ kênh the_luoi.jpg + final → ket_thuc")
    print(han_muc.mot_dong()[0])
    return True


# ───────────── gop_y: chủ kênh duyệt bản cắt và muốn sửa (20/11) ─────────────
def gop_y(W):
    """Chủ kênh xem bản cắt (thường sau cổng 1 completed, trước khóa gói) và muốn sửa cắt → ghi nguyên văn vào gop_y.md +
    lời giao ytbg-sua-cat MỚI; cho phép sau_edit mở lại cổng 1 (lần N+1) sau khi agent sửa cắt ghi tự kiểm."""
    st = doc_st(W)
    nd = arg("--noi-dung")
    if not nd:
        tu_choi("cần --noi-dung \"<nguyên văn góp ý của chủ kênh>\"")
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa (khoa.json) — sửa cắt sau khóa gói phải hỏi phiên thiết kế")
    with open(W / "gop_y.md", "a", encoding="utf-8") as fp:
        fp.write(f"\n## {datetime.now():%d/%m/%Y %H:%M} — chủ kênh góp ý bản cắt (mã {(st.get('do') or {}).get('ma', '?')})\n"
                 f"- Nguyên văn: \"{nd}\"\n")
    if st.get("cho_duyet"):              # 29/11: góp ý ở bước duyệt → sửa xong, số đo sạch thì về chủ kênh (không cổng 1 agent)
        st["sau_duyet"] = True
        st.pop("duyet", None)
    if _co_mh(st) and st.get("gd1_da_giao"):     # 02/12: storyboard đi cùng → sau_edit chờ đủ rồi mới làm lại storyboard
        st["dang_sua"] = sorted(set(st.get("dang_sua", [])) | {"cat"})
    return _giao_gop_y(W, st, nd)


def _giao_gop_y(W, st, nd):
    """skill gọn: góp ý của chủ kênh → agent ytbg-edit sửa (SendMessage tới ĐÚNG agent edit vừa làm video này; nếu nó không
    còn → ytbg-edit MỚI với lời giao dưới) → chang_b → sau_edit gửi lại chủ kênh."""
    O = W.parent
    st.pop("duyet", None)
    st.pop("cho_duyet", None)            # 02/12: đã góp ý → hết "chờ duyệt" tới khi gửi lại (trang_thai đọc đúng)
    ghi_st(W, st)
    log(W, "gop_y", nd[:200])
    loi_giao("agent ytbg-edit (SendMessage tới agent edit của video này; không còn → subagent_type: ytbg-edit MỚI) — SỬA THEO GÓP Ý", [
        f"Thư mục kết quả: {O}",
        f"Video gốc: {st['video']}",
        f"Lệnh tạm: {st['export']}",
        f"Loại nguồn: {st['loai']}" + (f" — mirror: {str(st['mirror']).lower()} (giữ nguyên)" if st.get("mirror") is not None else ""),
        f"GÓP Ý CỦA CHỦ KÊNH (nguyên văn, cũng ở {W / 'gop_y.md'}): \"{nd}\"",
        "Việc: sửa ĐÚNG góp ý (mốc theo bản xem thử — tra words_final.txt), KHÔNG làm lại từ đầu: đổi cut.json → kiểm âm quanh "
        "mốc → chang_b.py → trả CHỜ CHỦ KÊNH DUYỆT.",
    ])
    print(f"Agent trả CHỜ CHỦ KÊNH DUYỆT → python dieu_phoi.py sau_edit \"{O}\"")
    print(f"(góp ý lộ lỗi CÔNG CỤ / LUẬT của skill → python dieu_phoi.py hoc \"{O}\" --noi-dung \"…\" — KHÔNG sửa skill "
          "trong phiên dựng)")
    print(han_muc.mot_dong()[0])


# ───────────── mo_goi: mở lại gói ĐÃ KHÓA (26/11) ─────────────
def mo_goi(W):
    """Gói đã khóa (kể cả đã ket_thuc) mà chủ kênh muốn sửa cắt và / hoặc thêm minh họa (video Memory 26/11: đã giao
    'không minh họa', sau đó duyệt cắt 1 câu + gửi kịch bản ký hiệu). khoa.json → khoa_truoc_mo_goi_<k>.json; lịch sử cổng
    cất vào kiem-duyet.json["truoc_mo_goi"]["<k>"] (dict — lich_su() không gom lại) → cổng 1 đếm lại từ lần 1.
      --minh-hoa : bỏ khong_minh_hoa, bật cho_kich_ban → cổng 1 đạt rồi nạp kịch bản bằng `kich_ban` (in lời giao GĐ1).
      --giu-cong1: KHÔNG sửa cắt — giữ lịch sử cổng 1 (đã completed) → `kich_ban` → GĐ1 → sau_cong1 khóa lại.
    Không --giu-cong1 → bước kế: `gop_y` (sửa cắt) → ytbg-sua-cat → sau_edit → do_xong → cổng 1 như thường."""
    O = W.parent
    st = doc_st(W)
    ly = arg("--ly-do")
    if not ly:
        tu_choi("cần --ly-do \"<nguyên văn yêu cầu của chủ kênh>\"")
    if not (W / "khoa.json").exists():
        tu_choi("gói chưa khóa — không cần mo_goi (sửa cắt → gop_y)")
    if (W / "chang_c.json").exists() and "--minh-hoa" not in sys.argv:
        tu_choi("đã chạy chặng C — mở lại phải kèm --minh-hoa (minh họa dựng lại theo bản cắt mới)")
    mh, giu = "--minh-hoa" in sys.argv, "--giu-cong1" in sys.argv
    if mh and st.get("loai") not in ("A", "V"):
        tu_choi("chỉ loại A / V có minh họa")
    if giu and not mh:
        tu_choi("--giu-cong1 chỉ dùng kèm --minh-hoa (không sửa cắt, không thêm minh họa thì không cần mở gói)")
    k = len(list(W.glob("khoa_truoc_mo_goi_*.json"))) + 1
    (W / "khoa.json").replace(W / f"khoa_truoc_mo_goi_{k}.json")
    # 26/11 (Memory lần 2): đã có chặng C / cổng 2 → cất trạng thái chặng C + báo cáo soát cũ (cổng đếm lại, agent không đọc nhầm)
    for n in ["chang_c.json", "sua_nhap.json"] + ([] if giu else [x.name for x in W.glob("soat_c[12]_lan_*.md") if "truoc" not in x.name]):
        if (W / n).exists():
            (W / n).replace(W / n.replace(".", f"_truoc_mo_goi_{k}.", 1))
    # 26/11 (Memory lần 2): bản chụp lời lúc viết kịch bản cũ còn lại → GĐ1 mới gióng beats theo bản cắt mới rồi chang_c
    # retime dời THÊM lần nữa (từ bản chụp cũ) = mốc dời gấp đôi. Cất đi → GĐ1 mới (prep --som) chụp lại đúng bản cắt mới.
    for n in ("words_final_luc_dau.json", "retime_xong.txt"):
        f = W / "anim" / "_cut" / n
        if f.exists():
            f.replace(f.with_name(n.replace(".", f"_truoc_mo_goi_{k}.", 1)))
    if not giu:
        f = W / "kiem-duyet.json"
        d = json.loads(f.read_text(encoding="utf-8"))
        d.setdefault("truoc_mo_goi", {})[str(k)] = d.get("lich_su", [])
        d["lich_su"] = []
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        for n in ("do", "tra_edit", "gop_y_sau_cong1", "duyet", "cho_duyet", "sau_duyet"):
            st.pop(n, None)
    if mh:
        st["khong_minh_hoa"] = False
        st["cho_kich_ban"] = True
        st.pop("gd1_da_giao", None)
        if st.get("yeu_cau"):                # yêu cầu cũ ("KHÔNG minh họa") sẽ vào lời giao GĐ1 → thay bằng yêu cầu mới
            st["yeu_cau_truoc_mo_goi"] = st["yeu_cau"]
        st["yeu_cau"] = ly
    st["dau_phien"] = st["bat_dau"] = datetime.now().astimezone().isoformat(timespec="seconds")   # bảng chi phí tính từ lần mở
    st.setdefault("mo_goi", []).append({"lan": k, "luc": datetime.now().astimezone().isoformat(timespec="seconds"),
                                        "ly_do": ly, "minh_hoa": mh, "giu_cong1": giu})
    ghi_st(W, st)
    bo_may(W)
    with open(W / "gop_y.md", "a", encoding="utf-8") as fp:
        fp.write(f"\n## {datetime.now():%d/%m/%Y %H:%M} — MỞ LẠI GÓI lần {k}\n- Nguyên văn: \"{ly}\"\n")
    log(W, "mo_goi", f"lần {k}" + (" · thêm minh họa" if mh else "") + (" · giữ cổng 1" if giu else " · cổng 1 đếm lại"))
    print(f"ĐÃ MỞ GÓI (lần {k}): khoa.json → khoa_truoc_mo_goi_{k}.json"
          + ("" if giu else f" · lịch sử cổng cất ở kiem-duyet.json[truoc_mo_goi][{k}]"))
    if giu:
        print(f"→ python dieu_phoi.py sau_edit \"{O}\" → chủ kênh duyệt (duyet khóa lại) → kich_ban \"{O}\" --file <kịch bản> → GĐ1 → chang_c")
    else:
        print(f"→ python dieu_phoi.py gop_y \"{O}\" --noi-dung \"<nguyên văn sửa cắt>\" → agent edit sửa → sau_edit → chủ kênh duyệt"
              + (f" → python dieu_phoi.py kich_ban \"{O}\" --file <kịch bản> → GĐ1 → chang_c" if mh else ""))
    print(han_muc.mot_dong()[0])


# ───────────── o_mat: ô mặt RIÊNG cho 1 video (20/11) ─────────────
def o_mat_rieng(W):
    """Chủ kênh muốn ô mặt khác khuôn cho video này → <W>/slot_rieng.json (o_mat.py ưu tiên) + chang_b --tu o_mat (dựng lại
    face / xem thử / kiểm). slot.json nằm trong mã đo → phép đo + cổng 1 chạy lại. Phải xong TRƯỚC khi khóa gói."""
    O = W.parent
    st = doc_st(W)
    if st.get("loai") != "A":
        tu_choi("ô mặt chỉ có ở loại A")
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa (khoa.json) — ô mặt phải đổi trước khi chủ kênh duyệt")
    goc = arg("--goc", "duoi_phai")
    if goc not in ("duoi_trai", "duoi_phai", "tren_trai", "tren_phai"):
        tu_choi("--goc: duoi_trai | duoi_phai | tren_trai | tren_phai")
    k = float(arg("--ti-le", "1"))
    if not 0.4 <= k <= 1.5:
        tu_choi("--ti-le phải trong 0.4–1.5 (so với ô khuôn)")
    kh = json.loads((SK / "remotion" / "khuon" / "slot.json").read_text(encoding="utf-8"))
    le_x, le_day = min(kh["x"], 1920 - kh["x"] - kh["w"]), 1080 - (kh["y"] + kh["h"])   # lề khuôn: 36 px cạnh, 32 px đáy
    w, h = round(kh["w"] * k / 2) * 2, round(kh["h"] * k / 2) * 2
    x = le_x if goc.endswith("trai") else 1920 - le_x - w
    y = 1080 - le_day - h if goc.startswith("duoi") else le_day
    r = int(arg("--bo-goc", kh["radius"]))
    sl = {"x": x, "y": y, "w": w, "h": h, "radius": r,
          "_note": f"ô RIÊNG video này ({datetime.now():%d/%m}): {goc}, ×{k:g} ô khuôn, bo {r}px — dieu_phoi.py o_mat"}
    if arg("--hien-tu"):                 # 26/11: ô mặt chỉ hiện từ mốc này (giây bản cắt), hiện mềm 0,6 s (Stage.tsx)
        sl["hien_tu"] = float(arg("--hien-tu"))
    (W / "slot_rieng.json").write_text(json.dumps(sl, ensure_ascii=False), encoding="utf-8")
    print(f"slot_rieng.json: {w}×{h} tại ({x}, {y}) bo {r}px → chang_b --tu o_mat …", flush=True)
    rc, out = chay([PY, S / "chang_b.py", W, "--tu", "o_mat"], st)
    print("\n".join(out.splitlines()[-12:]))
    log(W, "o_mat", f"ô riêng {goc} ×{k:g} bo {r} → chang_b {'OK' if rc == 0 else '!! lỗi'}")
    if rc:
        print("!! chang_b --tu o_mat lỗi → DỪNG, báo chủ kênh"); sys.exit(1)
    print(f"→ python dieu_phoi.py sau_edit \"{O}\" (gửi lại chủ kênh bản xem thử với ô mặt mới)")


# ───────────── sau_edit (skill gọn: KHÔNG cổng 1 — chủ kênh duyệt) ─────────────
def sau_edit(W):
    """agent ytbg-edit vừa trả CHỜ CHỦ KÊNH DUYỆT → kiểm đủ file gói + lật gương + sub → in khối GỬI CHỦ KÊNH. Không phép đo
    cổng 1, không agent soát, không minh họa GĐ1 (minh họa chỉ chạy sau khi chủ kênh duyệt — lệnh `duyet`)."""
    O = W.parent
    st = doc_st(W)
    if not st:
        tu_choi(f"không có {W / 'dieu_phoi.json'} — luồng không bắt đầu bằng dieu_phoi.py bat_dau")
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa (khoa.json) — sửa sau khóa gói: mo_goi")
    loai = st["loai"]
    can = ["cut.json", "segments.json", "words_final.json", "cut_16x9_enh.mp4"]
    if loai in ("A", "V"):
        can += ["xem_thu.txt", "xem_thu_cong1.mp4", "face_crop.json", "slot.json"] + (["face.mp4"] if loai == "A" else [])
    thieu = [n for n in can if not (W / n).exists()]
    if not file_giao(O)[1]:
        thieu.append("<tên>_voice.wav")
    if loai in ("B", "C") and not file_giao(O)[0]:
        thieu.append("<tên>_16x9_final.mp4")
    if thieu:
        tu_choi("thiếu " + ", ".join(thieu) + " — agent edit chưa chạy xong chang_b.py")
    lm = loi_mirror(W, st)
    if lm:
        tu_choi(lm)
    if loai in ("A", "V") and (W / "chang_b.json").exists():
        cb = json.loads((W / "chang_b.json").read_text(encoding="utf-8"))
        if cb.get("ket_qua") != "OK":
            tu_choi(f"chang_b.json: {cb.get('ket_qua')} — agent edit phải chạy chang_b.py tới CHẶNG B OK")
    import subs
    hs = [subs.kiem_sha(W)] + subs.kiem_sua(W)
    if any(hs):
        tu_choi(" · ".join(x for x in hs if x))
    st.pop("duyet", None)
    if _co_mh(st):
        # 02/12 (chủ kênh): STORYBOARD duyệt CÙNG bản cắt — lần đầu: giao minh họa GĐ1 ngay (gói chưa khóa) → storyboard → GỬI
        # CHỦ KÊNH 1 lần (bản cắt + storyboard). Lần sau (sửa cắt theo góp ý): làm lại storyboard trên bản cắt mới.
        st["dang_sua"] = [x for x in st.get("dang_sua", []) if x != "cat"]
        ghi_st(W, st)
        if not st.get("gd1_da_giao"):
            tin = _news_kich_ban(W, st)
            st.update(gd1_da_giao=True, gd1_som=True)
            ghi_st(W, st)
            log(W, "sau_edit", "bản cắt xong → minh họa GĐ1 sớm (storyboard gửi cùng bản cắt)")
            print("bản cắt xong — CHƯA gửi chủ kênh: làm storyboard trước để chủ kênh duyệt 1 lần cả hai")
            _loi_giao_gd1(W, st, tin, som=True)
            print(f"Minh họa trả CHỜ KHÓA GÓI → (kèm `NEWS cần nguồn: n`: python dieu_phoi.py news \"{O}\" → ytbg-news xong) → "
                  f"(NỀN) python dieu_phoi.py storyboard \"{O}\"  (→ in khối GỬI CHỦ KÊNH)")
            print(han_muc.mot_dong()[0]); return
        log(W, "sau_edit", "bản cắt sửa xong" + (f" — còn chờ: {', '.join(st['dang_sua'])}" if st.get("dang_sua") else ""))
        if st.get("dang_sua"):
            print("bản cắt sửa xong — còn chờ agent minh họa sửa storyboard (nó chạy gd1_kiem rồi trả CHỜ KHÓA GÓI) → rồi "
                  f"(NỀN) python dieu_phoi.py storyboard \"{O}\"")
        else:
            print(f"bản cắt sửa xong → (NỀN) python dieu_phoi.py storyboard \"{O}\"  (dời mốc cảnh theo bản cắt mới + ảnh nháp "
                  "→ khối GỬI CHỦ KÊNH)")
        print(han_muc.mot_dong()[0]); return
    ghi_st(W, st)
    _cho_duyet(W, st, "agent edit trả CHỜ CHỦ KÊNH DUYỆT")


def _chay_do(W, st, D):
    """cong1.py (đo HẾT) + nghe cách ly mọi mốc "?"/"!!" bằng large-v3 từng đảo (cut_qa try --dao) — 1 lần cho mã này."""
    D.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rc, out = chay([PY, S / "cong1.py", W, st["video"], "--tam", D], st, in_ra=False)
    t_c1 = time.time() - t0
    bc = D / "cong1_bao_cao.md"
    txt = bc.read_text(encoding="utf-8") if bc.exists() else ""
    m = re.search(r"cut_qa\.py try \"[^\"]*\" ([\d.,]+)", txt)
    t1 = time.time()
    if m:
        rc2, out2 = chay([PY, S / "cut_qa.py", "try", W / "cut_16x9_enh.mp4", m[1], "--dao"], st, in_ra=False)
        (D / "nghe_dao.txt").write_text("# cut_qa.py try --dao (large-v3 từng đảo năng lượng, đệm ±0,15 s) — mốc bản cắt\n" + out2,
                                         encoding="utf-8")
    nb = sum(1 for x in txt.splitlines() if x.startswith("!!"))
    nh = sum(1 for x in txt.splitlines() if x.startswith("? "))
    d = {"ma": D.name, "ma_cong1": rc, "giay_cong1": round(t_c1), "giay_nghe_dao": round(time.time() - t1), "dong_loi": nb,
         "dong_hoi": nh, "bao_cao": str(bc), "luc": datetime.now().astimezone().isoformat(timespec="seconds")}
    if not txt:
        d["loi"] = out[-1500:]
    (D / "do.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def do_xong(W):
    """Script đo cổng 1 ĐÚNG 1 LẦN trên mã băm hiện tại (đo rồi → dùng lại) rồi rẽ:
      có "!!" và agent edit chưa trả lời số đo này → lời sửa cho EDIT (thấy SỐ ĐO, sửa trước khi giao — không tính lần cổng);
      còn lại → lời giao CỔNG 1 lần N kèm SỐ ĐO THÔ (không có kết luận của edit) + bảo chạy nền `may_4k` (4K ăn may)."""
    O = W.parent
    st = doc_st(W)
    if not st.get("do"):
        tu_choi("chưa qua sau_edit (chưa có mã đo) — chạy sau_edit trước")
    ma = ma_do(W)
    if ma != st["do"]["ma"]:
        tu_choi(f"bản cắt / sub / ô mặt / voice ĐỔI sau sau_edit (mã {st['do']['ma']} → {ma}) — chạy lại sau_edit")
    D = thu_muc_do(W, ma)
    if (D / "do.json").exists():
        d = json.loads((D / "do.json").read_text(encoding="utf-8"))
        print(f"số đo mã {ma} đã có ({d['luc']}) — dùng lại, KHÔNG đo lại")
    else:
        print(f"đo cổng 1 trên mã {ma} … (cong1.py + nghe cách ly các mốc)", flush=True)
        d = _chay_do(W, st, D)
        print(f"đo xong: cong1 {d['giay_cong1']}s · nghe đảo {d['giay_nghe_dao']}s · {d['dong_loi']} dòng !! · {d['dong_hoi']} dòng ?")
    if d.get("loi"):
        log(W, "do_xong", "!! cong1.py không ra báo cáo", {"ma": ma})
        print("!! cong1.py không ra báo cáo → DỪNG, báo phiên thiết kế:\n" + d["loi"]); sys.exit(1)
    if ma != ma_do(W):
        tu_choi("bản cắt đổi TRONG lúc đo — chạy lại sau_edit")
    ls = lich_su(W)
    N = len(cong(ls, 1)) + 1
    so_tk = sum(1 for x in ls if "tu_kiem_edit" in x)
    tra = st.setdefault("tra_edit", {})
    if d["dong_loi"] and so_tk == st["do"]["so_tk"] and tra.get(str(N), 0) < 2:
        tra[str(N)] = tra.get(str(N), 0) + 1
        ghi_st(W, st)
        log(W, "do_xong", f"mã {ma}: {d['dong_loi']} dòng !! → edit sửa trước cổng 1", {"ma": ma, "giay": d.get("giay_cong1")})
        loi_giao_sua_cat(W, st, f"Số đo của script (đo 1 lần trên mã {ma}): {d['bao_cao']} — {d['dong_loi']} dòng !!, "
                                f"{d['dong_hoi']} dòng ? · tiếng các mốc (large-v3 từng đảo): {D / 'nghe_dao.txt'}",
                         "Sửa mọi dòng !! (đo sai → chứng minh bằng bằng chứng mới trong sua_cat_<k>.md); dòng ? KHÔNG phải việc của bạn.")
        print(han_muc.mot_dong()[0]); return
    if st.get("sau_duyet") and not d["dong_loi"] and any("completed" in str(x.get("ket_qua", "")) for x in cong(ls, 1)):
        log(W, "do_xong", f"mã {ma}: sửa theo góp ý ở bước duyệt, số đo sạch → chủ kênh duyệt lại", {"ma": ma})
        return _cho_duyet(W, st, "đã sửa theo góp ý, số đo sạch (0 dòng !!)")
    log(W, "do_xong", f"mã {ma} → giao cổng 1 lần {N}", {"ma": ma})
    loi_giao(f"agent ytbg-soat MỚI (subagent_type: ytbg-soat) — CỔNG 1 lần {N}", [
        f"Thư mục kết quả: {O}",
        f"Video gốc: {st['video']}",
        f"Cổng: 1 · Lần: {N}" + (f" · Báo cáo lần trước: {W / f'soat_c1_lan_{N - 1}.md'}" if N > 1 else ""),
        f"Loại nguồn: {st['loai']}",
        f"Lệnh tạm: {st['export']}",
        f"Số đo: {D} (cong1_bao_cao.md · soat_lv3.txt · seg_isolated.txt · luoi_*.jpg · nghe_dao.txt — script đo 1 lần trên mã {ma}, KHÔNG chạy lại cong1.py)",
    ])
    if st["loai"] in ("A", "V") and not (W / "khoa.json").exists():
        print(f"\n→ CÙNG LÚC, CHẠY NỀN: python dieu_phoi.py may_4k \"{O}\"   — render 4K bản cắt 'ăn may' song song cổng 1 "
              "(phần nhận giọng của phép đo đã xong → không tranh GPU); cổng 1 đạt → dùng luôn, đòi sửa → bỏ.")
    print(han_muc.mot_dong()[0])


# ───────────── 4K ăn may ─────────────
def _pid_song(pid):
    if not pid:
        return False
    r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True, errors="replace")
    return str(pid) in r.stdout


def may_4k(W):
    """chot4k.py --may render vào _work/_4k_may/ (KHÔNG đụng bản xem thử cổng 1 đang soát)."""
    st = doc_st(W)
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa")
    if os.environ.get("YTB_BAI_THU"):
        print("4K ăn may: bỏ qua (bài thử)"); return
    M = W / "_4k_may"
    M.mkdir(exist_ok=True)
    (M / "pid.txt").write_text(str(os.getpid()), encoding="utf-8")
    t0 = time.time()
    rc, out = chay([PY, S / "chot4k.py", W, st["video"], "--may"], st)
    log(W, "may_4k", "OK" if rc == 0 else "lỗi / bỏ", {"giay": round(time.time() - t0)})
    print("\n".join(out.splitlines()[-4:]))


def bo_may(W):
    """cổng 1 đòi sửa → bỏ bản 4K ăn may (dừng đúng PID nếu còn chạy — không taskkill /IM —, xóa _work/_4k_may)."""
    M = W / "_4k_may"
    if not M.exists():
        return
    pid = (M / "pid.txt").read_text(encoding="utf-8").strip() if (M / "pid.txt").exists() else ""
    if _pid_song(pid):
        subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], capture_output=True)
        time.sleep(2)
    for f in sorted(M.rglob("*"), key=lambda x: len(x.parts), reverse=True):
        try:
            f.unlink() if f.is_file() else f.rmdir()
        except OSError:
            pass
    try:
        M.rmdir()
    except OSError:
        pass
    print("bỏ bản 4K ăn may (cổng 1 đòi sửa) — render lại sau khi đạt")


def cho_may(W, toi_da=1200):
    """cổng 1 completed → chờ bản 4K ăn may chạy xong (nếu đang chạy) để chot4k dùng luôn."""
    M = W / "_4k_may"
    pid = (M / "pid.txt").read_text(encoding="utf-8").strip() if (M / "pid.txt").exists() else ""
    t0 = time.time()
    while pid and not (M / "may.json").exists() and _pid_song(pid) and time.time() - t0 < toi_da:
        time.sleep(10)
    return (M / "may.json").exists()


def news(W):
    """bước 5d (18/11) — CHẶNG NEWS RIÊNG khi kịch bản không có link: agent nhỏ `ytbg-news` (có WebSearch / WebFetch) tìm nguồn
    theo bậc + chup_bai.py → news_da_tim.json (đường dẫn + ảnh + câu nguyên văn). Agent minh họa không mang chữ trang web."""
    st = doc_st(W)
    f = W / "news_can_nguon.json"
    if not f.exists():
        tu_choi(f"không có {f} — agent minh họa GĐ1 chưa ghi NEWS cần nguồn")
    ds = json.loads(f.read_text(encoding="utf-8"))
    if not ds:
        tu_choi("news_can_nguon.json rỗng — không cần chặng NEWS")
    log(W, "news", f"giao ytbg-news {len(ds)} NEWS")
    loi_giao("agent ytbg-news MỚI (subagent_type: ytbg-news) — chạy nền, song song", [
        f"Thư mục kết quả: {W.parent}",
        f"NEWS cần nguồn: {f} ({len(ds)} mục: " + ", ".join(str(x.get('beat')) for x in ds) + ")",
        f"Lệnh tạm: {st.get('export', '')}",
        f"Ghi kết quả: {W / 'news_da_tim.json'}",
    ])
    print(han_muc.mot_dong()[0])


def loi_giao_gd2(W, st):
    """GĐ2 = agent minh họa MỚI (không gọi tiếp agent GĐ1 ~160k ngữ cảnh), nhận việc qua FILE BÀN GIAO của GĐ1."""
    O = W.parent
    bg = [("anim/beats.json", W / "anim" / "beats.json"), ("beats_bang.md", W / "beats_bang.md"),
          ("ban_giao_gd1.md", W / "ban_giao_gd1.md"), ("doan_kich_ban.json", W / "doan_kich_ban.json"),
          ("news_da_tim.json", W / "news_da_tim.json")]
    co = [str(p) for n, p in bg if p.exists()]
    thieu = [n for n, p in bg[:3] if not p.exists()]
    sc = W / "anim" / "src" / "scenes"
    canh = sorted(x.stem for x in sc.glob("*.tsx")) if sc.is_dir() else []
    loi_giao("agent ytbg-minh-hoa MỚI (subagent_type: ytbg-minh-hoa) — GIAI ĐOẠN 2 (KHÔNG SendMessage agent GĐ1; chỉ gọi khi GĐ1 đã trả CHỜ KHÓA GÓI)", [
        f"Thư mục kết quả: {O}",
        "Gói đã khóa — làm GIAI ĐOẠN 2 (agent mới, nhận việc qua file bàn giao của GĐ1).",
        f"Lệnh tạm: {st.get('export', '')}",
        "File bàn giao: " + (" · ".join(co) if co else "(không thấy)"),
        f"Cảnh đã code (anim/src/scenes): {', '.join(canh) if canh else '(không thấy)'}",
        f"Tiêu chí tự kiểm: {SK / 'kinh-nghiem' / 'nhat-ky.md'} — bảng TIÊU CHÍ, dòng Cổng 2, cột \"Cách kiểm\".",
    ])
    if (W / "news_can_nguon.json").exists() and not (W / "news_da_tim.json").exists():
        print("?  có news_can_nguon.json mà chưa có news_da_tim.json — chờ agent ytbg-news xong rồi mới gọi GĐ2")
    if thieu:
        print("?  thiếu file bàn giao GĐ1: " + ", ".join(thieu) + " — GĐ2 tự dựng lại từ beats / scenes (báo trong lời trả về)")


# ───────────── sau_cong1 ─────────────
def sau_cong1(W):
    O = W.parent
    st = doc_st(W)
    ls = lich_su(W)
    c1 = cong(ls, 1)
    last = cuoi_la(ls, ("tu_kiem_edit", "cong"))
    if not c1 or not last or str(last.get("cong")) != "1":
        tu_choi("chưa có kết quả cổng 1 mới trong kiem-duyet.json (agent soát chưa ghi)")
    N, kq = int(c1[-1]["soat"]), str(c1[-1].get("ket_qua", ""))
    bc = W / f"soat_c1_lan_{N}.md"
    if "completed" not in kq:
        if N >= 3:
            tu_choi("cổng 1 lần 3 phải luôn completed — xem lại báo cáo agent soát")
        bo_may(W)
        log(W, "sau_cong1", f"cổng 1 lần {N}: {kq} → edit sửa")
        loi_giao_sua_cat(W, st, f"Báo cáo cổng 1 lần {N}: {bc}",
                         f"Sửa theo `{bc}` — ĐÚNG từng lỗi được chỉ (mốc + cách sửa), không sửa chỗ khác.")
        print(han_muc.mot_dong()[0]); return
    txt = bc.read_text(encoding="utf-8") if bc.exists() else ""
    if "TC-00 CHƯA ĐẠT" in txt or re.search(r"chưa sửa[^\n]*(TC-00|đổi timeline: *có)", txt, re.I):
        log(W, "sau_cong1", "DỪNG — còn lỗi TC-00 / đổi timeline")
        print(f"!! DỪNG: cổng 1 lần {N} còn lỗi TC-00 hoặc lỗi đổi timeline → báo chủ kênh từng lỗi (mốc) từ {bc}, chờ quyết")
        sys.exit(1)
    if st["loai"] in ("B", "C"):
        log(W, "sau_cong1", "cổng 1 completed (B/C, không minh họa)")
        print(f"cổng 1 completed — loại {st['loai']} không có minh họa → python dieu_phoi.py ket_thuc \"{O}\"")
        print(han_muc.mot_dong()[0]); return
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa rồi (khoa.json) — mốc kế tiếp là sau_mh2")
    if st.get("duyet_chu_kenh") and (st.get("duyet") or {}).get("ma") != ma_do(W):
        return _cho_duyet(W, st, f"cổng 1 lần {N} completed")
    return _khoa_goi(W, st)


# ───────────── bước DUYỆT BẢN CẮT của chủ kênh (29/11) ─────────────
def _cho_duyet(W, st, ly_do):
    """skill gọn: agent edit xong → DỪNG, gửi chủ kênh bản xem thử (chủ kênh thay cổng 1). Chưa minh họa, chưa 4K."""
    O = W.parent
    ma = ma_do(W)
    st["cho_duyet"] = True
    ghi_st(W, st)
    log(W, "cho_duyet", f"{ly_do} → chờ chủ kênh duyệt bản cắt mã {ma}")
    srt = sorted(O.glob("*_sub.srt"))
    fin = file_giao(O)[0]
    xem = fin[0] if st.get("loai") in ("B", "C") and fin else W / "xem_thu_cong1.mp4"
    if st.get("tuan") and xem.exists():          # 30/11: bản xem thử vào 3_ban_cat\ bằng LIÊN KẾT CỨNG (không tốn chỗ)
        import tuan as TU
        bx = Path(st["tuan"]) / "3_ban_cat" / f"{st['canh']}_xem_thu.mp4"
        TU.lien_ket(xem, bx)
        xem = bx
    sbj = json.loads((W / "storyboard.json").read_text(encoding="utf-8")) if (W / "storyboard.json").exists() else None
    sb = sbj and Path(sbj["html"]).exists() and sbj.get("ma_cat") == ma
    print("\n── GỬI CHỦ KÊNH — DUYỆT BẢN CẮT" + (" + STORYBOARD" if sb else
          " (chưa minh họa; ô mặt nhỏ là chỗ minh họa sẽ phủ)" if st.get("loai") in ("A", "V") else "") + " ──")
    if sb:
        print(f"Storyboard (mở bằng trình duyệt — có video bản cắt, ảnh nháp từng cảnh, ô sửa chữ, ô góp ý): {sbj['html']}")
        print("Góp ý cắt + storyboard + chữ ngay trong trang → bấm \"Sao chép góp ý\" → dán vào đây (hoặc bấm \"Duyệt\").")
    print(f"Bản xem: {xem}" + (f"\nPhụ đề: {srt[0]}" if srt else "") + f"\nGhi chú cắt (giữ có chủ đích): {W / 'cut.json'} (_notes)")
    print("Chủ kênh trả lời: \"duyệt\" — hoặc góp ý (mốc m:ss theo bản xem + việc cần sửa)."
          + (f" Tự cắt trên CapCut: lưu {st['canh']}_capcut.mp4 vào 3_ban_cat (chưa nhận tự động — báo phiên chính)."
             if st.get("tuan") else ""))
    print("──")
    print(f"→ chủ kênh \"duyệt\": (NỀN) python dieu_phoi.py duyet \"{O}\"   (4K + khóa gói → "
          + ("chặng C" if sb else "lời giao agent minh họa") + ")")
    if sb:
        print(f"→ chủ kênh dán khối góp ý từ trang: GHI NGUYÊN VĂN vào {W / 'gop_y_trang.txt'} (công cụ Write) → python dieu_phoi.py "
              f"gop_y_chung \"{O}\" --file \"{W / 'gop_y_trang.txt'}\"   (tự chia: CẮT → agent edit · STORYBOARD → agent minh họa · "
              "CHỮ → ghi chu.json, không agent)")
        print(f"→ góp ý viết tay: phần cắt → gop_y \"{O}\" --noi-dung \"…\" · phần hình → gop_y_sb \"{O}\" --noi-dung \"b05: …\"")
    else:
        print(f"→ chủ kênh góp ý: python dieu_phoi.py gop_y \"{O}\" --noi-dung \"<nguyên văn góp ý>\"   (→ agent edit sửa)")
    print(han_muc.mot_dong()[0])


def duyet(W):
    """chủ kênh nói "duyệt" → ghi duyệt cho ĐÚNG mã bản cắt hiện tại → (A/V) render 4K + khóa gói + lời giao minh họa;
    (B/C) → ket_thuc."""
    O = W.parent
    st = doc_st(W)
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa (khoa.json)")
    if not st.get("cho_duyet"):
        tu_choi("chưa tới bước duyệt — agent edit trả CHỜ CHỦ KÊNH DUYỆT rồi chạy sau_edit trước")
    ma = ma_do(W)
    st["duyet"] = {"ma": ma, "luc": datetime.now().astimezone().isoformat(timespec="seconds")}
    st.pop("cho_duyet", None)
    ghi_st(W, st)
    log(W, "duyet", f"chủ kênh duyệt bản cắt mã {ma}")
    print(f"ĐÃ DUYỆT bản cắt mã {ma}")
    if st.get("loai") in ("B", "C"):
        print(f"loại {st['loai']} không minh họa → python dieu_phoi.py ket_thuc \"{O}\"")
        print(han_muc.mot_dong()[0]); return
    return _khoa_goi(W, st)


_CHU = r"(\d+:\d{1,2}(?:[.,]\d+)?)"
_BO = r"(?:bỏ|bo|cắt|cat|xóa|xoá|xoa)"


def _giay(m):
    a, b = m.replace(",", ".").split(":")
    return int(a) * 60 + float(b)


def _chuan(t):
    return re.sub(r"[^\w]", "", t.lower())


def _tach_gop_y(nd, ws):
    """góp ý → ([(i0, i1, ý)], [ý script không tự làm được]) — i0..i1 = chỉ số chữ trong words_final (mốc bản cắt)."""
    lam, con = [], []
    for y in [x.strip() for x in re.split(r"[;\n·|]+", nd) if x.strip()]:
        m = re.match(_CHU + r"\s*[-–—]\s*" + _CHU + r"\s*" + _BO + r"(?!\w)", y, re.I)
        if m:
            a, b = _giay(m[1]), _giay(m[2])
            ix = [i for i, x in enumerate(ws) if a <= (x["s"] + x["e"]) / 2 <= b]
            if ix:
                lam.append((ix[0], ix[-1], y))
            else:
                con.append(y + "  (không có chữ nào trong khoảng)")
            continue
        m = re.match(_CHU + r"\s*" + _BO + r"\s*(?:chữ|từ|câu|cụm)?\s*[\"“”'‘’«](.+?)[\"“”'‘’»]", y, re.I)
        if m:
            t, tok = _giay(m[1]), [_chuan(x) for x in m[2].split() if _chuan(x)]
            hop = [i for i in range(len(ws) - len(tok) + 1) if abs(ws[i]["s"] - t) <= 4
                   and all(_chuan(ws[i + k]["w"]) == tok[k] for k in range(len(tok)))] if tok else []
            if hop:
                i = min(hop, key=lambda i: abs(ws[i]["s"] - t))
                lam.append((i, i + len(tok) - 1, y))
            else:
                con.append(y + "  (không thấy đúng các chữ này quanh mốc ±4 s)")
            continue
        con.append(y)
    return lam, con


def _quang_bo(ws, i0, i1):
    """→ (a, b, het_cau) mốc BẢN CẮT của quãng bỏ. Bỏ trọn câu: giữ nhịp nghỉ TRƯỚC câu bỏ, bỏ cả lặng sau nó tới đầu câu kế
    (mép thường). Bỏ chữ giữa câu: mép ở giữa quãng lặng hai bên → ranges --tight bám sát tiếng."""
    het_cau = i0 == 0 or ws[i0 - 1]["w"][-1:] in ".?!"
    if het_cau:
        a = ws[i0]["s"] - 0.03
        b = ws[i1 + 1]["s"] - 0.05 if i1 + 1 < len(ws) else ws[i1]["e"] + 0.05
    else:
        a = (ws[i0 - 1]["e"] + ws[i0]["s"]) / 2
        b = (ws[i1]["e"] + ws[i1 + 1]["s"]) / 2 if i1 + 1 < len(ws) else ws[i1]["e"] + 0.05
    return a, b, het_cau


def _doan(segs, t):
    for g in segs:
        if g["out_s"] - 1e-6 <= t <= g["out_e"] + 1e-6:
            return g
    return None


def _lang(W, t, rong=0.35, toi_thieu=0.06):
    """khoảng LẶNG THẬT (đường bao NGUỒN ≤ ngưỡng của chunks.json, dài ≥ toi_thieu) gần mốc nguồn t nhất, trong ±rong
    → (đầu, cuối) giây nguồn, hoặc None. Mốc chữ whisper lệch với chữ ngắn (thử 29/11: "rất" ghi 0,08 s, thật ~0,3 s)."""
    import numpy as np
    db = np.load(W / "envelope.npy")
    thr = json.loads((W / "chunks.json").read_text(encoding="utf-8"))["threshold_db"]
    i0, i1 = max(0, int((t - rong) / 0.01)), min(len(db), int((t + rong) / 0.01) + 1)
    runs, i = [], i0
    while i < i1:
        if db[i] <= thr:
            j = i
            while j < len(db) and db[j] <= thr:
                j += 1
            k = i
            while k > 0 and db[k - 1] <= thr:
                k -= 1
            if (j - k) * 0.01 >= toi_thieu:
                runs.append((k * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    if not runs:
        return None
    return min(runs, key=lambda r: 0 if r[0] <= t <= r[1] else min(abs(t - r[0]), abs(t - r[1])))


def _ke_cat(W, segs, ws, i0, i1):
    """→ ((A, B, tight), None) quãng NGUỒN sẽ bỏ, hoặc (None, lý do) → giao agent. Hai mép phải nằm trong lặng thật; quãng bỏ
    không vắt qua mối nối; dài ≥ 0,12 s / chữ (chặn cắt hụt như lần thử "rất")."""
    a, b, hc = _quang_bo(ws, i0, i1)
    ga, gb = _doan(segs, a), _doan(segs, b)
    if not ga or not gb or gb["src_s"] < ga["src_s"]:
        return None, "không đặt được quãng bỏ lên nguồn (đoạn đảo thứ tự) — agent nghe rồi cắt"
    # vắt qua mối nối được: keep_ranges theo thứ tự nguồn → 1 lệnh cắt [A, B] trên nguồn bỏ trọn phần giữa
    A0, B0 = ga["src_s"] + (a - ga["out_s"]), gb["src_s"] + (b - gb["out_s"])
    la, lb = _lang(W, A0), _lang(W, B0)
    if not la or not lb or la == lb:
        return None, "không thấy khoảng lặng thật ở mép chữ (nói liền) — agent nghe rồi cắt"
    if hc:      # trọn câu: giữ nhịp nghỉ trước (cắt từ lúc câu bỏ bắt đầu), bỏ cả lặng sau tới đầu câu kế
        A, B, tight = la[1] - 0.03, lb[1] - 0.05, False
    else:       # giữa câu: mép giữa 2 khoảng lặng, ranges --tight bám sát tiếng
        A, B, tight = (la[0] + la[1]) / 2, (lb[0] + lb[1]) / 2, True
    if B - A < 0.12 * (i1 - i0 + 1):
        return None, f"quãng tìm được quá ngắn ({B - A:.2f} s cho {i1 - i0 + 1} chữ) — agent nghe rồi cắt"
    return (A, B, tight), None


def sua_nhanh(W):
    """chủ kênh góp ý ở bước duyệt → script TỰ CẮT các ý dạng `m:ss bỏ "chữ"` / `m:ss-m:ss bỏ` (ranges.py, không gọi agent),
    dựng lại (chang_b), đo lại (do_xong) → số đo sạch thì gửi chủ kênh duyệt lại (KHÔNG soát cổng 1 lại bằng agent).
    Ý khác → agent ytbg-sua-cat MỚI (như gop_y). --thu: chỉ in sẽ cắt gì, không đổi gì."""
    st = doc_st(W)
    nd = arg("--noi-dung")
    if not nd:
        tu_choi("cần --noi-dung \"<nguyên văn góp ý của chủ kênh>\"")
    thu = "--thu" in sys.argv
    if not thu:
        if (W / "khoa.json").exists():
            tu_choi("gói đã khóa — sửa sau khóa gói: mo_goi")
        if not any("completed" in str(x.get("ket_qua", "")) for x in cong(lich_su(W), 1)):
            tu_choi("cổng 1 chưa completed — góp ý ở bước duyệt (sau cổng 1)")
    ws = json.loads((W / "words_final.json").read_text(encoding="utf-8"))["words"]
    segs = json.loads((W / "segments.json").read_text(encoding="utf-8"))
    segs = segs["segments"] if isinstance(segs, dict) else segs
    lam, con = _tach_gop_y(nd, ws)
    ke = []
    for i0, i1, y in lam:
        chu = " ".join(x["w"] for x in ws[i0:i1 + 1])
        q, ly = _ke_cat(W, segs, ws, i0, i1)
        if q:
            ke.append((y, chu, not q[2], [(q[0], q[1])], ws[i0]["s"]))
        else:
            con.append(f"{y}  ({ly})")
    if thu:
        for y, chu, hc, ng, _ in ke:
            print(f"TỰ CẮT: {y} → bỏ \"{chu}\" · {'trọn câu (giữ nhịp trước)' if hc else 'giữa câu (--tight)'} · nguồn "
                  + ", ".join(f"{A:.2f}–{B:.2f}" for A, B in ng))
        for y in con:
            print(f"GIAO AGENT: {y}")
        return
    with open(W / "gop_y.md", "a", encoding="utf-8") as fp:
        fp.write(f"\n## {datetime.now():%d/%m/%Y %H:%M} — chủ kênh góp ý ở bước DUYỆT (mã {ma_do(W)})\n- Nguyên văn: \"{nd}\"\n"
                 + "".join(f"- script tự cắt: {y}\n" for y, *_ in ke) + "".join(f"- giao agent: {y}\n" for y in con))
    st.update(gop_y_sau_cong1=True, sau_duyet=True)
    st.pop("duyet", None)
    ghi_st(W, st)
    if not ke:
        log(W, "sua_nhanh", "không ý nào script tự cắt được → agent")
        return _giao_gop_y(W, st, " ; ".join(con))
    bo_may(W)
    dong = []
    for y, chu, hc, ng, _ in ke:
        for A, B in ng:
            rc, out = chay([PY, S / "ranges.py", "cut", W, f"{A:.3f}", f"{B:.3f}"] + ([] if hc else ["--tight"])
                           + ["--note", f"chủ kênh duyệt: {y}"], st, in_ra=False)
            dong.append(f"| {y} | \"{chu}\" | nguồn {A:.2f}–{B:.2f}{'' if hc else ' (tight)'} | "
                        + (out.strip().splitlines()[-1] if out.strip() else "") + " |")
            if rc:
                log(W, "sua_nhanh", f"!! ranges.py cut lỗi: {y}")
                print(f"!! ranges.py cut lỗi ở ý \"{y}\" → DỪNG, báo chủ kênh:\n{out[-500:]}"); sys.exit(1)
    print(f"script tự cắt {len(ke)} ý → dựng lại bản cắt (chang_b.py, ~3–5') …", flush=True)
    t0 = time.time()
    rc, out = chay([PY, S / "chang_b.py", W], st)
    print("\n".join(out.splitlines()[-6:]))
    if rc:
        log(W, "sua_nhanh", f"!! chang_b lỗi sau khi tự cắt {len(ke)} ý")
        loi_giao_sua_cat(W, st, f"Góp ý chủ kênh ở bước duyệt (đã TỰ CẮT bằng ranges.py: {' · '.join(y for y, *_ in ke)}) — "
                                f"chang_b.py báo lỗi: {W / 'chang_b.json'}" + (f" · ý còn lại: {' ; '.join(con)}" if con else ""),
                         "Sửa cho chang_b.py OK (mép vừa cắt có thể lẹm — nghe quanh mốc), làm nốt ý còn lại nếu có.")
        return
    moi = json.loads((W / "words_final.json").read_text(encoding="utf-8"))["words"]
    con_chu = []
    for y, chu, hc, ng, t0c in ke:          # chữ bỏ còn nghe thấy quanh mốc cũ (±3 s) → cắt hụt → agent
        tok = [_chuan(x) for x in chu.split() if _chuan(x)]
        if any(abs(moi[i]["s"] - t0c) <= 3 and all(_chuan(moi[i + j]["w"]) == tok[j] for j in range(len(tok)))
               for i in range(len(moi) - len(tok) + 1)):
            con_chu.append(f"{y}  (script đã cắt nguồn {ng[0][0]:.2f}–{ng[0][1]:.2f} nhưng nghe lại VẪN còn \"{chu}\")")
    if con_chu:
        log(W, "sua_nhanh", f"!! {len(con_chu)} ý cắt hụt → agent")
        return _giao_gop_y(W, st, " ; ".join(con_chu + con))
    f = W / "kiem-duyet.json"
    dkd = json.loads(f.read_text(encoding="utf-8"))
    lsd = dkd.setdefault("lich_su", [])
    k = sum(1 for x in lsd if "tu_kiem_edit" in x) + 1
    (W / f"sua_nhanh_{k}.md").write_text(
        f"# Sửa nhanh theo duyệt của chủ kênh (script, không agent) — {datetime.now():%d/%m/%Y %H:%M}\n\n"
        "| Ý góp | Chữ bỏ | Quãng nguồn | ranges.py |\n|---|---|---|---|\n" + "\n".join(dong) + "\n\n"
        f"chang_b.py OK ({time.time() - t0:.0f}s). Nghe lại (large-v3 bản cắt mới): chữ bỏ không còn quanh mốc. "
        "Số đo cổng 1 chạy lại (do_xong) trên bản mới.\n", encoding="utf-8")
    lsd.append({"tu_kiem_edit": k, "ai": "sua-nhanh", "loi": len(ke), "da_sua": len(ke), "file": f"sua_nhanh_{k}.md",
                "luc": datetime.now().astimezone().isoformat(timespec="seconds")})
    f.write_text(json.dumps(dkd, ensure_ascii=False, indent=1), encoding="utf-8")
    log(W, "sua_nhanh", f"script tự cắt {len(ke)} ý · chang_b OK" + (f" · {len(con)} ý giao agent" if con else ""),
        {"giay": round(time.time() - t0)})
    if con:
        return _giao_gop_y(W, st, " ; ".join(con))
    st["do"] = {"ma": ma_do(W), "so_tk": k, "luc": datetime.now().astimezone().isoformat(timespec="seconds")}
    ghi_st(W, st)
    print("đo lại bản cắt mới (do_xong) …", flush=True)
    return do_xong(W)


def _khoa_goi(W, st):
    """skill gọn: chủ kênh duyệt → chot4k (render 4K 1 lần) + khóa gói → final không minh họa, hoặc lời giao minh họa GĐ1
    (minh họa chỉ bắt đầu SAU khi chủ kênh duyệt — GĐ1 trả CHỜ KHÓA GÓI → news nếu cần → chặng C)."""
    O = W.parent
    print("chạy chot4k.py (render 4K bản cắt đã duyệt ĐÚNG 1 lần) … ~3–10'", flush=True)
    t0 = time.time()
    from hang_doi import nang
    with nang("chot4k (render 4K bản cắt)", O):
        rc, out = chay([PY, S / "chot4k.py", W, st["video"], "--bo-kiem-cong"], st)
    if rc:
        log(W, "duyet", "!! chot4k lỗi", {"giay": round(time.time() - t0)})
        print("!! chot4k.py báo lỗi → DỪNG, báo chủ kênh:\n" + "\n".join(out.splitlines()[-8:])); sys.exit(1)
    rc, out = chay([PY, S / "khoa.py", "tao", W], st)
    if rc:
        print("!! khoa.py tao lỗi:\n" + out[-600:]); sys.exit(1)
    log(W, "duyet", "chủ kênh duyệt → chot4k OK → gói đã khóa", {"chot4k_giay": round(time.time() - t0)})
    print(f"chot4k OK ({time.time() - t0:.0f}s) · ĐÃ KHÓA gói → {W / 'khoa.json'}")
    if st.get("khong_minh_hoa"):
        return _final_khong_mh(W, st)
    if st.get("cho_kich_ban") and not (W / "kich_ban.json").exists():
        print(f"CHỜ KỊCH BẢN: chủ kênh chỉ định ký hiệu → python dieu_phoi.py kich_ban \"{O}\" --toan-bo 2D | --file <.docx|.txt>"
              " (lệnh đó in lời giao minh họa GĐ1)")
        print(han_muc.mot_dong()[0]); return
    if st.get("gd1_som"):                    # 02/12: GĐ1 đã làm trước duyệt (storyboard chủ kênh đã duyệt cùng bản cắt)
        st["storyboard_duyet"] = True
        ghi_st(W, st)
        if (W / "news_can_nguon.json").exists() and not (W / "news_da_tim.json").exists():
            print(f"còn NEWS cần nguồn → python dieu_phoi.py news \"{O}\" → ytbg-news xong → (NỀN) python dieu_phoi.py chang_c \"{O}\"")
        else:
            print(f"GĐ1 + storyboard đã duyệt → (NỀN) python dieu_phoi.py chang_c \"{O}\"  (khoa → retime → nháp → ytbg-sua-canh → 4K)")
        print(han_muc.mot_dong()[0]); return
    tin = _news_kich_ban(W, st)
    st["gd1_da_giao"] = True
    ghi_st(W, st)
    _loi_giao_gd1(W, st, tin)
    _sau_gd1(O)
    print(han_muc.mot_dong()[0])


def _co_mh(st):
    """02/12: cảnh CÓ minh họa (loại A/V, có ký hiệu, không chờ kịch bản) → storyboard đi cùng bản cắt."""
    return st.get("loai") in ("A", "V") and not st.get("khong_minh_hoa") and not st.get("cho_kich_ban")


# ───────────── storyboard (02/12): chủ kênh duyệt hình minh họa CÙNG bản cắt, trước 4K ─────────────
def storyboard(W):
    O = W.parent
    st = doc_st(W)
    if not _co_mh(st):
        tu_choi("cảnh không minh họa — không có storyboard (bản cắt gửi bằng sau_edit)")
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa — storyboard chỉ làm trước duyệt; sửa hình sau khóa: chang_c (nháp) / sua_chu")
    gk = json.loads((W / "gd1_kiem.json").read_text(encoding="utf-8")) if (W / "gd1_kiem.json").exists() else {}
    if not gk.get("ok"):
        tu_choi("minh họa GĐ1 chưa xong (gd1_kiem chưa OK) — chờ agent minh họa trả CHỜ KHÓA GÓI")
    if st.get("dang_sua"):
        tu_choi("còn chờ agent sửa xong: " + ", ".join({"cat": "agent edit (sửa cắt → sau_edit)",
                                                         "sb": "agent minh họa (sửa storyboard → gd1_kiem)"}.get(x, x)
                                                        for x in st["dang_sua"]))
    if (W / "news_can_nguon.json").exists() and not (W / "news_da_tim.json").exists():
        tu_choi(f"còn NEWS cần nguồn — python dieu_phoi.py news \"{O}\" → ytbg-news xong trước")
    canh = arg("--canh")
    t0 = time.time()
    print("chạy storyboard.py dung (dời mốc nếu bản cắt đổi → verify → nháp 1080p → trang duyệt) …", flush=True)
    rc, out = chay([PY, S / "storyboard.py", "dung", W] + (["--canh", canh] if canh else []), st, in_ra=False)
    g = round(time.time() - t0)
    print("\n".join(x for x in out.splitlines() if x.strip()[:3] in ("OK ", "!! ", "?  ") or x.startswith(("STORYBOARD", "   !!")))[-3000:])
    if rc == 2:
        tu_choi(out.strip().splitlines()[-1])
    if rc:
        log(W, "storyboard", f"!! lỗi ({g}s)", {"giay": g})
        st["dang_sua"] = sorted(set(st.get("dang_sua", [])) | {"sb"})
        ghi_st(W, st)
        loi_giao("agent ytbg-minh-hoa (SendMessage tới agent minh họa GĐ1 của cảnh này; không còn → subagent_type: ytbg-minh-hoa MỚI) "
                 "— SỬA ĐỂ DỰNG STORYBOARD", [
                     f"Thư mục kết quả: {O}",
                     "Lỗi của script storyboard (verify / nháp): " + " | ".join(x.strip() for x in out.splitlines() if "!!" in x)[:1500],
                     f"Lệnh tạm: {st.get('export', '')}",
                     "Việc: sửa ĐÚNG cảnh lỗi (đoạn chứa lời đổi sau khi sửa cắt: xem lại anchors + nội dung), cập nhật "
                     "ban_giao_gd1.md, chạy gd1_kiem tới GĐ1 OK → trả CHỜ KHÓA GÓI. KHÔNG render.",
                 ])
        print(f"Agent trả CHỜ KHÓA GÓI → (NỀN) python dieu_phoi.py storyboard \"{O}\"")
        print(han_muc.mot_dong()[0]); sys.exit(1)
    log(W, "storyboard", f"xong ({g}s)", {"giay": g})
    _cho_duyet(W, st, "storyboard xong")


def _ghi_gop_y(W, st, nd, loai="bản cắt"):
    with open(W / "gop_y.md", "a", encoding="utf-8") as fp:
        fp.write(f"\n## {datetime.now():%d/%m/%Y %H:%M} — chủ kênh góp ý {loai}\n- Nguyên văn: \"{nd}\"\n")


def _giao_gop_y_sb(W, st, sb):
    """góp ý STORYBOARD → agent minh họa GĐ1 sửa đúng beat được chỉ (không render) → gd1_kiem → CHỜ KHÓA GÓI → storyboard."""
    O = W.parent
    st["dang_sua"] = sorted(set(st.get("dang_sua", [])) | {"sb"})
    st.pop("duyet", None)
    st.pop("cho_duyet", None)            # đã góp ý → hết "chờ duyệt" tới khi storyboard gửi lại
    ghi_st(W, st)
    dong = [f"{b}: {t}" for b, t in sb.items()]
    _ghi_gop_y(W, st, " | ".join(dong), "storyboard")
    log(W, "gop_y_sb", " | ".join(dong)[:200])
    loi_giao("agent ytbg-minh-hoa (SendMessage tới agent minh họa GĐ1 của cảnh này; không còn → subagent_type: ytbg-minh-hoa MỚI) "
             "— SỬA THEO GÓP Ý STORYBOARD", [
                 f"Thư mục kết quả: {O}",
                 f"GÓP Ý STORYBOARD CỦA CHỦ KÊNH (nguyên văn, cũng ở {W / 'gop_y.md'}):",
                 *[f"  {x}" for x in dong],
                 f"Lệnh tạm: {st.get('export', '')}",
                 "Việc: sửa ĐÚNG các đoạn được chỉ (beats.json idea + file cảnh .tsx; '_chung' = góp ý chung cho mọi cảnh), giữ "
                 "nguyên đoạn khác; chữ trên hình qua chu(); cập nhật ban_giao_gd1.md + beats_bang.md → gd1_kiem tới GĐ1 OK → "
                 "trả CHỜ KHÓA GÓI kèm danh sách beat đã sửa. KHÔNG render (storyboard do phiên chính chạy).",
             ])


def gop_y_sb(W):
    st = doc_st(W)
    nd = arg("--noi-dung")
    if not nd:
        tu_choi("cần --noi-dung \"b05: … | b07: …\" (nguyên văn góp ý storyboard)")
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa — góp ý hình sau khóa: báo phiên chính (chang_c nháp / ytbg-sua-canh)")
    sb = {}
    for x in re.split(r"\s*\|\s*|\n", nd):
        m = re.match(r"^\s*(\w+)\s*(\([^)]*\))?\s*:\s*(.+)$", x)
        if m and m[1] != "_chung":
            sb[m[1]] = (sb.get(m[1], "") + " " + m[3]).strip()
        elif x.strip():
            sb["_chung"] = (sb.get("_chung", "") + " " + x.strip()).strip()
    _giao_gop_y_sb(W, st, sb)
    print(f"Agent trả CHỜ KHÓA GÓI → (NỀN) python dieu_phoi.py storyboard \"{W.parent}\"")
    print(han_muc.mot_dong()[0])


def _ap_chu(W, chu):
    """ghi chữ chủ kênh sửa vào anim/chu.json → trả danh sách beat đổi (khóa lạ → in ?)."""
    P = W / "anim"
    f = P / "chu.json"
    md = json.loads((P / "chu_mac_dinh.json").read_text(encoding="utf-8")) if (P / "chu_mac_dinh.json").exists() else {}
    da = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    doi = set()
    for b, o in chu.items():
        for k, v in o.items():
            if k not in md.get(b, {}):
                print(f"?  {b}.{k}: không có trong chu_mac_dinh.json — bỏ qua (cảnh không dùng khóa này)"); continue
            if v == md[b][k]:
                da.get(b, {}).pop(k, None)
            else:
                da.setdefault(b, {})[k] = v
            doi.add(b)
    da = {b: o for b, o in da.items() if o}
    f.write_text(json.dumps(da, ensure_ascii=False, indent=1), encoding="utf-8")
    return sorted(doi)


def sua_chu(W):
    """02/12: chủ kênh đổi CHỮ TRÊN HÌNH (không cần agent). --file <khối góp ý / dòng `b03.khoa = chữ`> hoặc --noi-dung.
    Trước khóa: ghi chu.json → (NỀN) storyboard --canh … · sau final: chang_c --4k --canh … (render lại đúng cảnh + ghép)."""
    O = W.parent
    st = doc_st(W)
    import storyboard as SB
    nd = Path(arg("--file")).read_text(encoding="utf-8") if arg("--file") else arg("--noi-dung")
    if not nd:
        tu_choi("cần --file <khối góp ý> hoặc --noi-dung \"b03.tieu_de = Chữ mới\"")
    t = SB.tach(nd if "[CHỮ]" in nd else "[CHỮ]\n" + nd)
    if not t["chu"]:
        tu_choi("không thấy dòng nào dạng `b03.khoa = chữ mới`")
    doi = _ap_chu(W, t["chu"])
    log(W, "sua_chu", f"{sum(len(o) for o in t['chu'].values())} chữ · cảnh {','.join(doi)}")
    print(f"đã ghi {W / 'anim' / 'chu.json'} — cảnh đổi: {', '.join(doi) or 'không'}")
    if not doi:
        return
    _sau_chu(W, st, doi)


def _sau_chu(W, st, doi):
    O = W.parent
    cc = json.loads((W / "chang_c.json").read_text(encoding="utf-8")) if (W / "chang_c.json").exists() else {}
    if cc.get("final") and not (W / "face.mp4").exists():
        print("!! cảnh đã dọn (don_canh) — không render lại được; chữ mới đã ghi chu.json, cần dựng lại từ đầu chặng C")
    elif cc.get("final"):
        print(f"→ (NỀN) python dieu_phoi.py chang_c \"{O}\" --4k --canh {','.join(doi)}   (render lại đúng các cảnh + ghép + "
              "khoa final; chỉ đổi chữ → không cần cổng 2 lại)" + (f" → ket_thuc \"{O}\" để cập nhật 4_thanh_pham" if st.get("tuan") else ""))
    elif (W / "khoa.json").exists():
        print("→ chữ mới sẽ vào ở chặng C (nháp / 4K) — không cần làm gì thêm")
    else:
        print(f"→ (NỀN) python dieu_phoi.py storyboard \"{O}\" --canh {','.join(doi)}   (ảnh nháp mới cho các cảnh đổi chữ)")


def gop_y_chung(W):
    """02/12: chủ kênh dán KHỐI GÓP Ý từ trang storyboard ([CẮT] [STORYBOARD] [CHỮ]) → chia việc: CHỮ ghi chu.json ngay (không
    agent) · CẮT → agent edit (như gop_y) · STORYBOARD → agent minh họa GĐ1. Hai agent chạy SONG SONG (khác file)."""
    O = W.parent
    st = doc_st(W)
    f = arg("--file")
    if not f or not Path(f).exists():
        tu_choi("cần --file <khối góp ý chủ kênh dán, ghi nguyên văn>")
    if (W / "khoa.json").exists():
        tu_choi("gói đã khóa — dùng mo_goi (sửa cắt) hoặc sua_chu (chữ)")
    import storyboard as SB
    t = SB.tach(Path(f).read_text(encoding="utf-8"))
    viec = []
    if t["chu"]:
        doi = _ap_chu(W, t["chu"])
        viec.append(f"CHỮ: {sum(len(o) for o in t['chu'].values())} ô → chu.json (cảnh {', '.join(doi)})")
    if t["sb"]:
        _giao_gop_y_sb(W, st, t["sb"])
        st = doc_st(W)
        viec.append(f"STORYBOARD: {len(t['sb'])} đoạn → agent minh họa")
    if t["cat"]:
        st["dang_sua"] = sorted(set(st.get("dang_sua", [])) | {"cat"})
        _ghi_gop_y(W, st, t["cat"])
        if st.get("cho_duyet"):
            st["sau_duyet"] = True
            st.pop("duyet", None)
        _giao_gop_y(W, st, t["cat"])
        viec.append("CẮT → agent edit")
    print("ĐÃ CHIA GÓP Ý: " + " · ".join(viec))
    if t["sb"] or t["cat"]:
        print("Gọi các agent ở trên SONG SONG. Agent edit trả → sau_edit; agent minh họa trả CHỜ KHÓA GÓI → khi CẢ HAI xong: "
              f"(NỀN) python dieu_phoi.py storyboard \"{O}\" (lệnh tự từ chối nếu còn agent chưa xong)")
    elif t["chu"]:
        print(f"chỉ đổi chữ → (NỀN) python dieu_phoi.py storyboard \"{O}\" --canh {','.join(doi)}")
    print(han_muc.mot_dong()[0])


def _sau_gd1(O):
    print(f"Minh họa GĐ1 trả CHỜ KHÓA GÓI → (nếu kèm `NEWS cần nguồn: n`) python dieu_phoi.py news \"{O}\" → ytbg-news xong → "
          f"(NỀN) python dieu_phoi.py chang_c \"{O}\"")


def _final_khong_mh(W, st):
    """20/11: loại A KHÔNG minh họa — final = bản cắt 4K đã khóa + sub (cùng plan.json cổng 1 đã duyệt, chép nguyên tiếng)."""
    O = W.parent
    fin = O / f"{O.name}_16x9_final.mp4"
    t0 = time.time()
    nen = W / "cut_16x9_enh.mp4"
    if st.get("the_phu"):                  # 26/11: FACE + THẺ <( … )> — phủ thẻ lên bản cắt 4K đã khóa, rồi mới phủ sub
        nen = W / "cut_16x9_the.mp4"
        print("phủ THẺ (the_phu.py tat_ca: gióng → dò mặt → render Remotion nền trong suốt → phủ → tự kiểm) …", flush=True)
        rc, out = chay([PY, S / "the_phu.py", "tat_ca", W, W / "cut_16x9_enh.mp4", nen], st)
        print("\n".join(x for x in out.splitlines() if x.startswith(("THẺ", "!!", "?", "OK", "số khung", "lưới", "the_phu"))))
        if rc:
            log(W, "sau_cong1", "!! the_phu lỗi")
            print("!! the_phu.py báo lỗi → DỪNG, báo chủ kênh (dòng !! ở trên)"); sys.exit(1)
    if st.get("sub") == "srt":             # 29/11: không in sub — final = bản cắt 4K (+ thẻ) chép nguyên + <tên>_sub.srt
        shutil.copy2(nen, fin)
        rc, out = chay([PY, S / "subs.py", "srt", W], st, in_ra=False)
    else:
        rc, out = chay([PY, S / "sm_overlay.py", "render", nen, W / "plan.json", "-o", fin], st)
    if rc:
        log(W, "sau_cong1", "!! phủ sub / xuất .srt final lỗi")
        print("!! phủ sub / xuất .srt final lỗi → DỪNG, báo chủ kênh:\n" + out[-800:]); sys.exit(1)
    rc, out = chay([PY, S / "khoa.py", "final", W, fin], st)
    print("\n".join(out.splitlines()[-6:]))
    if rc:
        log(W, "sau_cong1", "!! khoa final lỗi (không minh họa)")
        print("!! khoa.py final báo lỗi → DỪNG, báo chủ kênh"); sys.exit(1)
    sub = ".srt" if st.get("sub") == "srt" else "sub"
    log(W, "sau_cong1", "không minh họa → final = bản cắt 4K + " + (f"thẻ + {sub}" if st.get("the_phu") else sub),
        {"giay": round(time.time() - t0)})
    print(f"FINAL (không minh họa{', có THẺ' if st.get('the_phu') else ''}) → {fin} ({time.time() - t0:.0f}s)")
    if st.get("the_phu"):
        print(f"→ gửi chủ kênh lưới thẻ {W / 'the_luoi.jpg'} cùng final; muốn đổi tiêu đề thẻ → gợi ý {{ … }} sau câu "
              "trong kịch bản, nạp lại (mo_goi … --minh-hoa --giu-cong1 → kich_ban --file) → sau_cong1")
    print(f"→ python dieu_phoi.py ket_thuc \"{O}\"")
    print(han_muc.mot_dong()[0])


# ───────────── chang_c (GĐ2 bằng script) ─────────────
def chang_c(W):
    """18/11 (5a): GĐ2 = script chang_c.py; agent nhỏ ytbg-sua-canh chỉ XEM LƯỚI nháp + sửa đúng cảnh lỗi."""
    O = W.parent
    st = doc_st(W)
    if st.get("loai") not in ("A", "V"):
        tu_choi("chặng C chỉ cho loại A / V (có minh họa)")
    if not (W / "khoa.json").exists():
        tu_choi("gói chưa khóa (khoa.json) — chạy sau_cong1 trước")
    if (W / "news_can_nguon.json").exists() and not (W / "news_da_tim.json").exists():
        tu_choi("còn NEWS cần nguồn (news_can_nguon.json) mà agent ytbg-news chưa ghi news_da_tim.json")
    k4 = "--4k" in sys.argv
    canh = arg("--canh")
    cmd = [PY, S / "chang_c.py", "4k" if k4 else "nhap", W] + (["--canh", canh] if canh else []) +         (["--chi-ghep"] if k4 and "--chi-ghep" in sys.argv else [])
    t0 = time.time()
    print(f"chạy chang_c.py {'4k' if k4 else 'nhap'}{(' --canh ' + canh) if canh else ''} …", flush=True)
    from hang_doi import nang
    with nang("chặng C " + ("4K" if k4 else "nháp"), O):
        rc, out = chay(cmd, st, in_ra=False)
    g = round(time.time() - t0)
    if rc == 2:
        tu_choi(next((x for x in out.splitlines() if "TỪ CHỐI" in x), out[-300:]).replace("TỪ CHỐI: ", ""))
    tt = json.loads((W / "chang_c.json").read_text(encoding="utf-8")) if (W / "chang_c.json").exists() else {}
    loi = [x for x in out.splitlines() if x.lstrip().startswith(("!!", "?"))]
    ex = f"Lệnh tạm: {st.get('export', '')}"
    if not k4:
        if rc:
            log(W, "chang_c", f"!! nháp / verify lỗi ({g}s)", {"giay": g})
            loi_giao("agent ytbg-sua-canh MỚI (subagent_type: ytbg-sua-canh) — SỬA LỖI ĐO trước nháp", [
                f"Thư mục kết quả: {O}",
                "Lỗi đo của script (chang_c.py nhap): " + " | ".join(loi[:12])[:1500],
                f"Chi tiết: {W / 'chang_c.json'}",
                ex,
                f"Sửa xong: chạy `python {S / 'chang_c.py'} nhap \"{W}\" --canh <cảnh đã sửa>` tới khi OK, rồi làm Việc A (xem nháp).",
            ])
            print(han_muc.mot_dong()[0]); sys.exit(1)
        log(W, "chang_c", f"nháp xong ({g}s) → giao ytbg-sua-canh xem lưới", {"giay": g})
        doi = tt.get("loi_doi", [])
        loi_giao("agent ytbg-sua-canh MỚI (subagent_type: ytbg-sua-canh) — XEM NHÁP (Việc A)", [
            f"Thư mục kết quả: {O}",
            "Lưới nháp: " + " · ".join(tt.get("nhap", {}).get("luoi", []))[:1800],
            "Câu đổi lời so với lúc viết kịch bản: " + (" | ".join(doi)[:1200] if doi else "không"),
            f"Ghi kết quả: {W / 'sua_nhap.json'}",
            ex,
        ])
        print(f"Agent trả NHÁP OK → (NỀN) python dieu_phoi.py chang_c \"{O}\" --4k")
        print(han_muc.mot_dong()[0]); return
    if rc:
        kt = tt.get("kiem_trong", {}).get("loi", [])
        ids = sorted({m.group(1) for x in kt for m in [re.match(r"!! (\w+)", x)] if m})
        log(W, "chang_c", f"!! 4K lỗi ({g}s): {len(kt)} cảnh trống" if kt else f"!! 4K / ghép / phủ sub lỗi ({g}s)", {"giay": g})
        loi_giao("agent ytbg-sua-canh (SendMessage tới ĐÚNG agent sửa cảnh vừa xem nháp) — SỬA 4K (Việc B)", [
            "Lỗi đo của script (chang_c.py 4k): " + " | ".join(loi[:12])[:1500],
            f"Chi tiết: {W / 'chang_c.json'}",
        ])
        print(f"Agent trả ĐÃ SỬA 4K → (NỀN) python dieu_phoi.py chang_c \"{O}\" --4k --canh {','.join(ids) or '<cảnh đã sửa>'}")
        print("(lỗi không phải cảnh trống — ghép / phủ sub / khoa final — mà agent không sửa được → DỪNG, báo chủ kênh)")
        print(han_muc.mot_dong()[0]); sys.exit(1)
    log(W, "chang_c", f"final xong ({g}s) — tu_kiem_mh do script ghi", {"giay": g, "final": tt.get("final")})
    print(f"CHẶNG C XONG ({g}s) · final: {tt.get('final')}")
    if st.get("tuan") and (Path(st["tuan"]) / "4_thanh_pham" / f"{st.get('ten') or st['canh']}.mp4").exists():
        _dua_thanh_pham(O, st)           # 02/12: final làm lại sau khi đã giao (sua_chu) → cập nhật 4_thanh_pham
        print("final đã giao trước đó → đã cập nhật 4_thanh_pham; chỉ đổi chữ (sua_chu) thì KHÔNG cần cổng 2 lại")
        print(han_muc.mot_dong()[0]); return
    print(f"→ python dieu_phoi.py sau_mh2 \"{O}\"   (khoa final lại + lời giao cổng 2)")
    print(han_muc.mot_dong()[0])


# ───────────── sau_mh2 ─────────────
def sau_mh2(W):
    O = W.parent
    st = doc_st(W)
    if not (W / "khoa.json").exists():
        tu_choi("gói chưa khóa (không có khoa.json) — chạy duyet trước")
    ls = lich_su(W)
    c2 = cong(ls, 2)
    if c2 and "completed" in str(c2[-1].get("ket_qua", "")):
        tu_choi("cổng 2 đã completed — mốc kế tiếp là ket_thuc")
    if len(c2) >= 2:
        tu_choi("cổng 2 đã soát đủ 2 lần")
    last = cuoi_la(ls, ("tu_kiem_mh", "cong"))
    if not last or "tu_kiem_mh" not in last:
        tu_choi("agent minh họa chưa ghi lần tự kiểm mới (tu_kiem_mh) vào kiem-duyet.json")
    fin = file_giao(O)[0]
    if not fin:
        tu_choi("chưa có <tên>_16x9_final.mp4")
    rc, out = chay([PY, S / "khoa.py", "final", W, fin[0]], st)
    if rc:
        log(W, "sau_mh2", "!! khoa final lỗi → trả lại minh họa")
        loi_giao("agent ytbg-minh-hoa (SendMessage)", [f"`khoa.py final` báo lỗi trên {fin[0].name} — sửa cho OK rồi trả CHỜ CỔNG 2."])
        sys.exit(1)
    N = len(c2) + 1
    log(W, "sau_mh2", f"giao cổng 2 lần {N}")
    loi_giao(f"agent ytbg-soat MỚI (subagent_type: ytbg-soat) — CỔNG 2 lần {N}", [
        f"Thư mục kết quả: {O}",
        f"Video gốc: {st['video']}",
        f"Final: {fin[0]}",
        f"Cổng: 2 · Lần: {N}" + (f" · Báo cáo lần trước: {W / f'soat_c2_lan_{N - 1}.md'}" if N > 1 else ""),
        f"Lệnh tạm: {st['export']}",
    ])
    print(han_muc.mot_dong()[0])


# ───────────── ket_thuc ─────────────
def _buoc_ke(W, ngan=False):
    """02/12 — trạng thái 1 cảnh đọc từ FILE (không cần nhớ cuộc trò chuyện) → (mốc, ai đang giữ việc, việc kế tiếp).
    ngan: <O> viết tắt `_may/NN` (bảng cả tuần)."""
    O = W.parent
    st = doc_st(W)
    if not st:
        return "chưa bắt đầu", "phiên chính", "bat_dau --tuan … --canh NN"
    lg = [json.loads(x) for x in (W / "log_phien.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] \
        if (W / "log_phien.jsonl").exists() else []
    cuoi = lg[-1]["buoc"] if lg else "bat_dau"
    q = f"_may/{O.name}" if ngan else f"\"{O}\""
    if any(x["buoc"] == "ket_thuc" and x.get("ket_qua") == "xong" for x in lg):
        return "XONG", "chủ kênh", f"xem thành phẩm; chốt rồi → don_canh {q}"
    if st.get("dang_sua"):
        ai = " + ".join({"cat": "ytbg-edit", "sb": "ytbg-minh-hoa"}.get(x, x) for x in st["dang_sua"])
        return "đang sửa theo góp ý: " + ", ".join(st["dang_sua"]), ai, \
            ("edit trả → sau_edit " + q + " · ") * ("cat" in st["dang_sua"]) + f"xong hết → storyboard {q}"
    if st.get("cho_duyet"):
        return "CHỜ CHỦ KÊNH DUYỆT" + (" bản cắt + storyboard" if (W / "storyboard.json").exists() else " bản cắt"), "chủ kênh", \
            f"duyệt → duyet {q} · góp ý → gop_y_chung / gop_y {q}"
    cc = json.loads((W / "chang_c.json").read_text(encoding="utf-8")) if (W / "chang_c.json").exists() else {}
    if cuoi == "sau_mh2" or cc.get("final"):
        return "cổng 2", "ytbg-soat", f"soát trả → ket_thuc {q}"
    if (W / "khoa.json").exists():
        if cc.get("nhap") and not cc.get("final"):
            return "chặng C (nháp xong)", "ytbg-sua-canh", f"NHÁP OK → chang_c {q} --4k"
        if st.get("khong_minh_hoa"):
            return "khóa gói (không minh họa)", "phiên chính", f"ket_thuc {q}"
        return "đã khóa gói", "phiên chính", f"(NỀN) chang_c {q}"
    if st.get("gd1_da_giao"):
        gk = json.loads((W / "gd1_kiem.json").read_text(encoding="utf-8")) if (W / "gd1_kiem.json").exists() else {}
        if not gk.get("ok"):
            return "minh họa GĐ1", "ytbg-minh-hoa", f"trả CHỜ KHÓA GÓI → (NỀN) storyboard {q}"
        return "GĐ1 xong, chưa storyboard", "phiên chính", f"(NỀN) storyboard {q}"
    if cuoi == "gop_y":
        return "sửa cắt theo góp ý", "ytbg-edit", f"trả → sau_edit {q}"
    return "cắt ghép", "ytbg-edit", f"trả CHỜ CHỦ KÊNH DUYỆT → sau_edit {q}"


def trang_thai():
    """python dieu_phoi.py trang_thai --tuan <thư mục tuần> | <O>  — bảng mọi cảnh: mốc · ai giữ việc · lệnh kế tiếp.
    Dùng khi mở phiên MỚI (sau /clear, phiên riêng từng cảnh) để biết làm tiếp từ đâu."""
    if arg("--tuan"):
        T = Path(arg("--tuan"))
        ds = sorted(p for p in (T / "_may").glob("*") if (p / "_work").is_dir() and not p.name.startswith("_"))             if (T / "_may").is_dir() else []
        canh = sorted(p.name[:2] for p in (T / "2_nguyen_lieu").glob("*") if p.is_dir() and p.name[:2].isdigit()) \
            if (T / "2_nguyen_lieu").is_dir() else []
        print(f"TUẦN {T.name}")
        da = {p.name for p in ds}
        for n in canh:
            if n not in da:
                print(f"  #{n}  chưa bắt đầu          · phiên chính · bat_dau --tuan \"{T}\" --canh {n}")
        for p in ds:
            W = p / "_work"
            m, ai, ke = _buoc_ke(W, ngan=True)
            st = doc_st(W)
            print(f"  #{p.name}  {st.get('ten', '')[:28]:<28} {m:<36} · {ai:<14} · {ke}")
        print(f"(lệnh: python dieu_phoi.py <việc> \"{T / '_may' / 'NN'}\")")
        from hang_doi import doc as khoa_doc
        k = khoa_doc()
        if k:
            print(f"bước nặng đang chạy: {k.get('viec')} · {k.get('canh')} · từ {k.get('luc')}")
        return
    if len(sys.argv) < 3 or not Path(sys.argv[2]).exists():
        tu_choi("cần --tuan <thư mục tuần> hoặc <thư mục cảnh _may\\NN>")
    W = tu_W(sys.argv[2])
    m, ai, ke = _buoc_ke(W)
    print(f"{W.parent}\nmốc: {m}\nđang giữ việc: {ai}\nviệc kế tiếp (python dieu_phoi.py …): {ke}")
    if ai.startswith(("ytbg", "agent")):
        print("(phiên mới không còn agent cũ → gọi agent MỚI cùng loại; lời giao in lại bằng lệnh của mốc trước, VD gop_y / "
              "sau_edit / storyboard — các lệnh đọc trạng thái từ file)")


def _dua_thanh_pham(O, st):
    """thành phẩm → <tuần>\\4_thanh_pham\\ bằng liên kết cứng (tên theo cảnh). Gọi lại sau khi final đổi (sua_chu)."""
    import tuan as TU
    fin, voi = file_giao(O)
    TP = Path(st["tuan"]) / "4_thanh_pham"
    ten = st.get("ten") or st["canh"]
    TU.lien_ket(fin[0], TP / f"{ten}.mp4")
    TU.lien_ket(voi[0], TP / f"{ten}_voice.wav")
    for x in sorted(O.glob("*_sub.srt"))[:1]:
        TU.lien_ket(x, TP / f"{ten}.srt")
    print(f"thành phẩm → {TP / (ten + '.mp4')} (+ _voice.wav, .srt)")


def ket_thuc(W):
    O = W.parent
    st = doc_st(W)
    ls = lich_su(W)
    if st.get("loai") in ("B", "C") or st.get("khong_minh_hoa"):
        if not st.get("duyet"):
            tu_choi("chủ kênh chưa duyệt bản cắt (dieu_phoi.py duyet)")
        if st.get("khong_minh_hoa") and not (W / "khoa.json").exists():
            tu_choi("chưa khóa gói / chưa có final — chạy duyet trước")
    else:
        c = cong(ls, 2)
        last = cuoi_la(ls, ("tu_kiem_mh", "cong"))
        if not c or str(last.get("cong")) != "2":
            tu_choi("chưa có kết quả cổng 2 mới trong kiem-duyet.json")
        if "completed" not in str(c[-1].get("ket_qua", "")):
            if int(c[-1]["soat"]) >= 2:
                tu_choi("cổng 2 lần 2 phải luôn completed — xem lại báo cáo agent soát")
            log(W, "ket_thuc", "cổng 2 lần 1 lỗi → minh họa sửa")
            if (W / "chang_c.json").exists():
                loi_giao("agent ytbg-sua-canh MỚI (subagent_type: ytbg-sua-canh) — SỬA THEO CỔNG 2 (Việc B)", [
                    f"Thư mục kết quả: {O}",
                    f"Báo cáo cổng 2: {W / 'soat_c2_lan_1.md'} — sửa ĐÚNG cảnh bị chỉ; lỗi ngoài cảnh (.tsx / beats) → CẦN HỎI.",
                    f"Lệnh tạm: {st.get('export', '')}",
                ])
                print(f"Agent trả ĐÃ SỬA 4K: <cảnh> → (NỀN) python dieu_phoi.py chang_c \"{O}\" --4k --canh <cảnh> → sau_mh2")
            else:
                loi_giao("agent ytbg-minh-hoa (SendMessage)", [f"Sửa theo `{W / 'soat_c2_lan_1.md'}` (chỉ render lại cảnh liên quan), tự kiểm 1 lần, trả CHỜ CỔNG 2."])
                print(f"Sau khi minh họa trả → python dieu_phoi.py sau_mh2 \"{O}\"")
            print(han_muc.mot_dong()[0]); return
    fin, voi = file_giao(O)
    if not fin or not voi:
        tu_choi("thiếu file giao (final / voice)")
    if st.get("tuan"):                            # 30/11: thứ để đăng → 4_thanh_pham\ (liên kết cứng, tên theo cảnh)
        _dua_thanh_pham(O, st)
    rc, out = chay([PY, S / "don_tam.py", "don", O], st, in_ra=False)
    don = next((x for x in out.splitlines() if x.startswith("đã dọn")), out.strip()[-200:])
    bang = ghi_chi_phi(W, st)
    log(W, "ket_thuc", "xong", {"don": don})
    print(f"giao: {fin[0]}\n      {voi[0]}\n{don}\nbảng chi phí từng phiên / agent (cộng mọi phiên): {W / 'bao_cao_chi_phi.md'}")
    print(bang.splitlines()[-1])
    print(f"lịch sử cổng: " + " · ".join(f"c{x['cong']}-{x['soat']} {x.get('ket_qua')}" for x in ls if x.get("cong")))
    print(han_muc.mot_dong()[0])
    for x in sorted(O.glob("*_sub.srt")):
        print(f"phụ đề YouTube (tải lên mục Phụ đề, không in trong hình): {x}")
    n = _dem_hoc()
    if n:
        print(f"việc học đang chờ: {n} mục ({VIEC_HOC}) — làm ở phiên bảo trì skill, KHÔNG làm trong phiên dựng")
    print(f"→ LỆNH CUỐI CÙNG của phiên chạy (sau khi viết báo cáo cho chủ kênh): python dieu_phoi.py chi_phi \"{O}\" "
          "— tính lại bảng tới lúc đó (lượt sau ket_thuc cũng được đếm)")
    print("→ báo chủ kênh 1 dòng (không bắt buộc): muốn video sau nhẹ hơn thì gõ /clear trước khi bắt đầu.")
    if st.get("tuan"):
        print(f"→ chủ kênh chốt video xong (đã xem thành phẩm): HỎI rồi mới chạy python dieu_phoi.py don_canh \"{O}\" — xóa file "
              "lớn trong _may (thành phẩm ở 4_thanh_pham vẫn còn, là liên kết cứng)")


# ───────────── don_canh: dọn _may\NN sau khi chủ kênh chốt video (30/11) ─────────────
def don_canh(W):
    """Xóa file ≥ 5 MB trong _may/NN (bản cắt 4K, ô mặt, cảnh render, bản nháp…) + bản xem thử trong 3_ban_cat. Giữ file nhỏ
    (cut.json, kịch bản, beats, mã cảnh…) để sửa lại được. Thành phẩm ở 4_thanh_pham là liên kết cứng → vẫn còn nguyên.
    Chỉ chạy khi chủ kênh đồng ý (phiên chính hỏi trước)."""
    O = W.parent
    st = doc_st(W)
    if not st.get("tuan"):
        tu_choi("chỉ dùng cho cảnh trong thư mục tuần E:/YTB")
    T = Path(st["tuan"])
    ten = st.get("ten") or st["canh"]
    if not (T / "4_thanh_pham" / f"{ten}.mp4").exists():
        tu_choi(f"chưa có thành phẩm {T / '4_thanh_pham' / (ten + '.mp4')} — chạy ket_thuc trước")
    freed, n = 0, 0
    for f in sorted(O.rglob("*")):
        if f.is_file() and not f.is_symlink() and f.stat().st_size >= 5 << 20 and "node_modules" not in f.parts:
            freed += f.stat().st_size; n += 1
            f.unlink()
    for f in (T / "3_ban_cat").glob(f"{st['canh']}_*"):
        f.unlink(); n += 1
    log(W, "don_canh", f"xóa {n} file, {freed / 1e9:.2f} GB")
    print(f"đã dọn cảnh {st['canh']}: {n} file, {freed / 1e9:.2f} GB (giữ file nhỏ để sửa lại; thành phẩm ở {T / '4_thanh_pham'})")


# ───────────── hoc: hoãn việc sửa skill sang phiên bảo trì (29/11) ─────────────
VIEC_HOC = SK / "kinh-nghiem" / "viec_hoc.md"


def _dem_hoc():
    return sum(1 for x in VIEC_HOC.read_text(encoding="utf-8").splitlines() if x.startswith("- [ ]")) if VIEC_HOC.exists() else 0


def hoc(W):
    """góp ý / lỗi lộ ra việc phải sửa SKILL (script, luật, từ điển, agent) → ghi 1 dòng chờ vào kinh-nghiem/viec_hoc.md, KHÔNG
    sửa ngay trong phiên dựng (phiên Memory 26/11: sửa công cụ giữa lúc dựng → 142 lượt, 4,9M token). Phiên bảo trì làm theo §5."""
    nd = arg("--noi-dung")
    if not nd:
        tu_choi("cần --noi-dung \"<việc cần học / sửa — nguyên văn + mốc>\"")
    if not VIEC_HOC.exists():
        VIEC_HOC.write_text("# Việc học chờ phiên bảo trì (dieu_phoi.py hoc ghi; làm xong đổi [ ] → [x] rồi commit)\n\n",
                            encoding="utf-8")
    with open(VIEC_HOC, "a", encoding="utf-8") as fp:
        fp.write(f"- [ ] {datetime.now():%d/%m/%Y %H:%M} · {W.parent.name} · {nd} · (góp ý: {W / 'gop_y.md'})\n")
    log(W, "hoc", nd[:200])
    print(f"đã ghi việc học ({_dem_hoc()} mục chờ) → {VIEC_HOC}. Phiên dựng chạy tiếp, không sửa skill.")


def dau_luong(st):
    """mốc đầu bảng chi phí = lượt đầu của phiên chạy (dau_phien) hoặc bat_dau, lấy cái sớm hơn."""
    ms = [datetime.fromisoformat(st[k]).timestamp() for k in ("dau_phien", "bat_dau") if st.get(k)]
    return min(ms) if ms else time.time() - 3 * 3600


def ghi_chi_phi(W, st):
    bang = han_muc.bang(dau_luong(st), time.time())
    (W / "bao_cao_chi_phi.md").write_text(f"# Chi phí luồng {W.parent.name}\n\n{bang}\n", encoding="utf-8")
    return bang


def chi_phi(W):
    """18/11: bảng chi phí từ lượt đầu phiên chạy tới BÂY GIỜ (mọi lượt, mọi phiên) — lệnh cuối của phiên chạy."""
    st = doc_st(W)
    bang = ghi_chi_phi(W, st)
    print(f"bảng chi phí: {W / 'bao_cao_chi_phi.md'}\n" + bang.splitlines()[0] + "\n" + bang.splitlines()[-1])


BO = ("do_xong", "may_4k", "sau_cong1", "sua_nhanh", "can_edit")   # skill gọn: các mốc cổng 1 đã bỏ


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in MOC:
        sys.exit(__doc__)
    moc = sys.argv[1]
    if "--that" in sys.argv:            # số thật của app (get_usage) lúc này → han_muc neo vào đó (ước thô lệch nền)
        i = sys.argv.index("--that")
        han_muc.dat_neo(sys.argv[i + 1], sys.argv[i + 2])
        del sys.argv[i:i + 3]
    if moc == "bat_dau":
        return bat_dau()
    if moc == "han_muc":
        print(han_muc.mot_dong()[0]); return
    if moc == "trang_thai":
        return trang_thai()
    if len(sys.argv) < 3 or not Path(sys.argv[2]).exists():
        tu_choi("cần <thư mục kết quả> có thật")
    W = tu_W(sys.argv[2])
    if not (W / "kiem-duyet.json").exists():
        tu_choi(f"{W} không phải _work của luồng (thiếu kiem-duyet.json)")
    if moc in BO:
        tu_choi(f"`{moc}` không dùng trong skill ytb-16x9-gon (không cổng 1 — chủ kênh duyệt): agent edit trả → sau_edit → "
                "duyet | gop_y")
    {"sau_edit": sau_edit, "do_xong": do_xong, "may_4k": may_4k, "news": news, "sau_cong1": sau_cong1, "chang_c": chang_c,
     "sau_mh2": sau_mh2,
     "ket_thuc": ket_thuc, "chi_phi": chi_phi, "can_edit": can_edit, "ghi_cong": ghi_cong, "ghi_tu_kiem": ghi_tu_kiem,
     "gd1_kiem": gd1_kiem, "gop_y": gop_y, "kich_ban": kich_ban_sau, "o_mat": o_mat_rieng, "mo_goi": mo_goi,
     "duyet": duyet, "sua_nhanh": sua_nhanh, "hoc": hoc, "don_canh": don_canh,
     "storyboard": storyboard, "gop_y_sb": gop_y_sb, "gop_y_chung": gop_y_chung, "sua_chu": sua_chu}[moc](W)


if __name__ == "__main__":
    main()
