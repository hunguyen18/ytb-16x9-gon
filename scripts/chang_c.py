#!/usr/bin/env python3
r"""chang_c — CHẶNG C = GIAI ĐOẠN 2 minh họa bằng SCRIPT (bước 5a, 18/11). Trước đây GĐ2 là 1 agent minh họa mới (~60 lượt) tự gõ
chuỗi lệnh retime → nháp → 4K → kiem_trong → ghép → phủ sub → khoa final. Giờ script chạy hết phần MÁY; agent nhỏ
`ytbg-sua-canh` chỉ được gọi để XEM LƯỚI nháp / sửa ĐÚNG cảnh lỗi (chỗ phải có mắt người).

  python chang_c.py nhap <W> [--canh b06,b14]   # khoa (so lời) → retime → frames → sync → verify → [kich_ban soat] → ram →
                                                #   NHÁP ĐIỂM 1080p (mọi cảnh, hoặc chỉ --canh) → <W>/chang_c.json + lưới
  python chang_c.py 4k   <W> [--canh b06]       # cần sua_nhap.json mới hơn nháp: verify → 4K 1 lần (hoặc chỉ --canh) →
                                                #   kiem_trong --luoi → assemble build → sm_overlay render final → khoa final
  python chang_c.py 4k   <W> --chi-ghep          # 4K đã render OK sau nháp cuối: bỏ verify + render, chạy từ kiem_trong
Mã thoát: 0 = xong · 1 = lỗi đo được (in "!!", ghi chang_c.json) → dieu_phoi in lời giao sửa cho ytbg-sua-canh · 2 = từ chối.
KHÔNG đổi gói bàn giao (bản cắt / sub chữ / ô mặt / voice). Không `npx remotion still`, không render từng cảnh bằng lệnh riêng.
Mọi file tạm ở TMP tuần (dieu_phoi truyền env). Không chạy chuẩn âm lại (sm_overlay chép nguyên tiếng).
"""
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

S = Path(__file__).resolve().parent
SK = S.parent
T = SK / "remotion" / "cong-cu"
PY = sys.executable
NODE = "node"
NPM = "npm.cmd" if os.name == "nt" else "npm"


def tu_W(p):
    p = Path(p)
    return p / "_work" if (p / "_work").is_dir() else p


def chay(cmd, cwd=None, log=None):
    t0 = time.time()
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    out = (r.stdout or "") + (r.stderr or "")
    if log:
        Path(log).write_text(out, encoding="utf-8")
    return r.returncode, out, round(time.time() - t0)


def doc_tt(W):
    f = W / "chang_c.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"buoc": []}


def ghi_tt(W, tt):
    (W / "chang_c.json").write_text(json.dumps(tt, ensure_ascii=False, indent=1), encoding="utf-8")


def buoc(tt, ten, rc, giay, ghi=""):
    tt["buoc"].append({"buoc": ten, "ma": rc, "giay": giay, "luc": datetime.now().astimezone().isoformat(timespec="seconds"),
                       "ghi": ghi[:300]})
    print(f"{'OK ' if rc == 0 else '!! '} {ten} ({giay}s){(' — ' + ghi[:160]) if ghi and rc else ''}", flush=True)


def loc(out, n=12):
    return "\n".join(x for x in out.splitlines() if x.lstrip().startswith(("!!", "?")))[-2500:] or out.strip()[-800:]


def ten_video(W):
    v = sorted(W.parent.glob("*_voice.wav"))
    return v[0].stem[: -len("_voice")] if v else W.parent.name


def tu_choi(msg):
    print(f"TỪ CHỐI: {msg}")
    sys.exit(2)


# 26/11 (Memory — mặt đè khung minh họa): LÕI KHUÔN = file cảnh KHÔNG được sửa riêng từng video. Project anim chép khuôn 1 lần
# lúc prep → video cũ / đang làm vẫn mang Stage không né ô mặt + kiểm đè chỉ cảnh SCREEN. Trước mỗi verify / nháp / 4K: chép
# lại lõi từ khuôn của skill (khác thì ghi đè, in tên) → luật "ô mặt không bao giờ đè minh họa" áp cho MỌI video.
LOI_KHUON = ("render_all.mjs", "src/verify.ts", "src/components/Stage.tsx", "src/components/Transition.tsx",
             "src/components/NewsCard.tsx", "src/lib/khung_an_toan.ts", "src/kho_giao_dien/kiem_de.tsx",
             "src/lib/chu.ts", "scripts/kiem_chu.mjs",   # 02/12: chữ trên hình sửa được (bắt buộc khi project có chu.json)
             "src/lib/phong_cach.ts")                    # 02/12: phong cách theo từng đoạn (Stage dùng)


def dong_bo_loi(P):
    K = S.parent / "remotion" / "khuon"
    doi = []
    for f in LOI_KHUON:
        a, b = K / f, P / f
        if a.exists() and (not b.exists() or a.read_bytes() != b.read_bytes()):
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(a, b); doi.append(f)
    if not (P / "phong_cach_bo.json").exists():      # project cũ: không có bộ phong cách → Stage giữ tokens.ts như cũ
        (P / "phong_cach_bo.json").write_text("{}", encoding="utf-8"); doi.append("phong_cach_bo.json ({})")
    if doi:
        print("đồng bộ LÕI KHUÔN (26/11, ô mặt không đè minh họa): " + ", ".join(doi))
    return doi


def nhap(W, canh=None):
    P = W / "anim"
    if not (W / "khoa.json").exists():
        tu_choi("gói chưa khóa (khoa.json) — chặng C chỉ chạy sau chủ kênh duyệt + chot4k + khoa.py tao")
    if not (P / "beats.json").exists():
        tu_choi("chưa có anim/beats.json (GĐ1 chưa xong)")
    tt = doc_tt(W) if canh else {"buoc": [], "bat_dau": datetime.now().astimezone().isoformat(timespec="seconds")}
    if not canh:
        rc, out, g = chay([PY, S / "anim.py", "khoa", W])
        doi = [x.strip() for x in out.splitlines() if x.startswith("!! ")]
        tt["loi_doi"] = doi
        buoc(tt, "anim.py khoa (so lời lúc viết kịch bản)", rc, g, f"{len(doi)} câu đổi" if doi else "lời không đổi")
        if rc:
            ghi_tt(W, tt); print(loc(out)); return 1
        for ten, cmd in (("retime", [PY, T / "retime.py", P]), ("frames", [PY, T / "frames.py", P])):
            rc, out, g = chay(cmd, cwd=P)
            buoc(tt, ten, rc, g, loc(out))
            if rc:
                ghi_tt(W, tt); print(loc(out)); return 1
    dong_bo_loi(P)
    for ten, cmd in (("npm run sync", [NPM, "run", "sync"]), ("npm run verify", [NPM, "run", "verify"])):
        rc, out, g = chay(cmd, cwd=P)
        buoc(tt, ten, rc, g, loc(out))
        if rc:
            tt["loi_verify"] = loc(out); ghi_tt(W, tt); print(loc(out)); return 1
    if (W / "kich_ban.json").exists():
        rc, out, g = chay([PY, S / "kich_ban.py", "soat", W])
        buoc(tt, "kich_ban soat (đúng ký hiệu)", rc, g, loc(out))
        if rc:
            tt["loi_kich_ban"] = loc(out); ghi_tt(W, tt); print(loc(out)); return 1
    chay([PY, S / "ram.py", "cho"])
    cmd = [NODE, "render_all.mjs", "--nhap"] + ([",".join(canh)] if canh else [])
    rc, out, g = chay(cmd, cwd=P, log=W / "render_nhap.log")
    luoi = [x.split("  hàng:")[0].strip() for x in out.splitlines() if "nhap_luoi_" in x and "hàng:" in x]
    tt["nhap"] = {"luc": datetime.now().astimezone().isoformat(timespec="seconds"), "canh": canh or "tất cả",
                  "luoi": [x for x in out.splitlines() if "hàng:" in x], "giay": g}
    buoc(tt, "nháp điểm 1080p" + (f" ({','.join(canh)})" if canh else ""), rc, g, loc(out))
    ghi_tt(W, tt)
    if rc:
        print(loc(out)); return 1
    print(f"NHÁP XONG — {len(luoi)} lưới (qa/nhap_luoi.txt). Câu đổi lời: {len(tt.get('loi_doi', []))}")
    for x in tt["nhap"]["luoi"]:
        print("  " + x)
    return 0


def ghi_tu_kiem(W, n_sua):
    f = W / "kiem-duyet.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"lich_su": []}
    k = sum(1 for x in d["lich_su"] if "tu_kiem_mh" in x) + 1
    d["lich_su"].append({"tu_kiem_mh": k, "loi": 0, "da_sua": n_sua, "boi": "chang_c",
                         "ghi_chu": "đo bằng script: verify · kich_ban soat · kiem_trong · assemble (nháy) · khoa final; "
                                    "mắt người: ytbg-sua-canh xem lưới nháp (sua_nhap.json)"})
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def k4(W, canh=None):
    P = W / "anim"
    tt = doc_tt(W)
    sn = W / "sua_nhap.json"
    if not (W / "khoa.json").exists():
        tu_choi("gói chưa khóa (khoa.json)")
    if not tt.get("nhap"):
        tu_choi("chưa chạy chang_c nhap")
    moc_nhap = datetime.fromisoformat(tt["nhap"]["luc"]).timestamp()
    if not sn.exists() or (sn.stat().st_mtime < moc_nhap - 1 and not canh):
        tu_choi("chưa có sua_nhap.json MỚI HƠN lần nháp cuối — agent ytbg-sua-canh phải xem lưới nháp và ghi kết quả trước")
    s = json.loads(sn.read_text(encoding="utf-8"))
    if s.get("trang_thai") != "NHÁP OK" and not canh:
        tu_choi(f"sua_nhap.json chưa 'NHÁP OK' ({s.get('trang_thai')})")
    if "--chi-ghep" in sys.argv:
        # 26/11 (Memory): 4K đã render OK sau nháp cuối, chỉ bước ghép / phủ sub / khoa final hỏng (vd lỗi skill đã sửa)
        #   → bỏ verify + render, chạy lại từ kiem_trong. Clip cũ/lệch bảng chia đoạn thì assemble vẫn chặn theo số frame.
        r4 = [b for b in tt.get("buoc", []) if b["buoc"].startswith("render 4K") and b["luc"] > tt["nhap"]["luc"]]
        if not r4 or r4[-1]["ma"] != 0:
            tu_choi("--chi-ghep: chưa có lần render 4K OK sau nháp cuối")
        rc = 0
    else:
        dong_bo_loi(P)
        rc, out, g = chay([NPM, "run", "verify"], cwd=P)
        buoc(tt, "npm run verify", rc, g, loc(out))
        if rc:
            ghi_tt(W, tt); print(loc(out)); return 1
        chay([PY, S / "ram.py", "cho"])
        cmd = [NODE, "render_all.mjs"] + ([",".join(canh)] if canh else [])
        rc, out, g = chay(cmd, cwd=P, log=W / ("render_sua.log" if canh else "render_all.log"))
        buoc(tt, "render 4K" + (f" ({','.join(canh)})" if canh else " (mọi cảnh, 1 lần)"), rc, g, loc(out))
    if rc:
        ghi_tt(W, tt); print(loc(out)); return 1
    rc, out, g = chay([PY, T / "kiem_trong.py", P, "--luoi"])
    trong = [x for x in out.splitlines() if x.startswith("!!")]
    hoi = [x for x in out.splitlines() if x.startswith("?")]
    tt["kiem_trong"] = {"loi": trong, "hoi": hoi}
    buoc(tt, "kiem_trong --luoi", rc, g, f"{len(trong)} lỗi trống, {len(hoi)} cảnh báo")
    if rc:
        ghi_tt(W, tt)
        print("\n".join(trong + hoi)); return 1
    rc, out, g = chay([PY, T / "assemble.py", "build", P, "--nen", W / "cut_16x9_enh.mp4"],
                       log=W / "assemble.log")   # 26/11: nền = bản cắt khóa → final giữ đúng màu + thẻ (không qua face.mp4 bt709)
    buoc(tt, "assemble build (+ soát nháy)", rc, g, loc(out))
    if rc:
        ghi_tt(W, tt); print(loc(out)); return 1
    fin = W.parent / f"{ten_video(W)}_16x9_final.mp4"
    st = json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")) if (W / "dieu_phoi.json").exists() else {}
    if st.get("sub") == "srt":   # 29/11 (chủ kênh chốt): không in sub — final = bản ghép chép nguyên + <tên>_sub.srt
        t0 = time.time()
        try:
            shutil.copy2(P / "out" / "final.mp4", fin)
            rc, out = 0, ""
        except OSError as ex:
            rc, out = 1, f"!! chép final lỗi: {ex}"
        if rc == 0:
            rc, out, _ = chay([PY, S / "subs.py", "srt", W])
        buoc(tt, "không phủ sub (chế độ .srt): chép bản ghép + xuất .srt", rc, round(time.time() - t0), loc(out))
    else:
        rc, out, g = chay([PY, S / "sm_overlay.py", "render", P / "out" / "final.mp4", W / "plan.json", "-o", fin],
                          log=W / "sm_overlay_final.log")
        buoc(tt, "phủ sub (sm_overlay render, chép nguyên tiếng)", rc, g, loc(out))
    if rc:
        ghi_tt(W, tt); print(loc(out)); return 1
    rc, out, g = chay([PY, S / "khoa.py", "final", W, fin])
    buoc(tt, "khoa.py final", rc, g, loc(out))
    if rc:
        ghi_tt(W, tt); print(loc(out)); return 1
    rc, out, g = chay([PY, S / "sm_overlay.py", "khung", fin, "--moi", "16", "-o", W / "qa_final", "--luoi",
                       W / "qa_final" / "luoi_final.jpg"])
    tt["final"] = str(fin)
    tt["xong"] = datetime.now().astimezone().isoformat(timespec="seconds")
    ghi_tt(W, tt)
    ghi_tu_kiem(W, len(s.get("da_sua", [])) + (len(canh) if canh else 0))
    print(f"FINAL XONG → {fin}\n  lưới khung final (không phủ lại): {W / 'qa_final' / 'luoi_final.jpg'}")
    if hoi:
        print("  cảnh báo kiem_trong (cổng 2 xem): " + " · ".join(hoi)[:600])
    return 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("nhap", "4k"):
        sys.exit(__doc__)
    W = tu_W(sys.argv[2])
    canh = sys.argv[sys.argv.index("--canh") + 1].split(",") if "--canh" in sys.argv else None
    sys.exit((nhap if sys.argv[1] == "nhap" else k4)(W, canh))


if __name__ == "__main__":
    main()
