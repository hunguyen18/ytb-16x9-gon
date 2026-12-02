#!/usr/bin/env python3
r"""chang_b — CHẶNG B (18/11, review lần 2 mục 3): phần MÁY của agent edit / agent sửa cắt gom thành MỘT lệnh. Chạy SAU khi
bản cắt đã sạch (vòng chỉ-tiếng, `kiem_tieng.py` 0 dòng !!, `xu_ly_cho_ngat.json` đủ quyết định):

  python chang_b.py <W> [--video <V>] [--tu render|enhance|subs|o_mat|phu_sub|voice|kiem]

  render  : ram.py cho → cut_edit.py render … --xem-thu (1080p, KHÔNG 4K — 4K do chot4k sau khi chủ kênh duyệt)
  enhance : enhance.py cut_16x9.mp4 → cut_16x9_enh.mp4 (1 lần, −14 LUFS)
  subs    : subs.py build (dùng lại cut_words_lv3 nếu mã cắt không đổi; dấu câu tự chép từ medium nguồn; ÁP LẠI sua_sub.json)
  o_mat   : o_mat.py → face.mp4, face_crop.json, slot.json, xem_thu_o_mat.mp4
  phu_sub : (01/12) nền theo KÝ HIỆU từng đoạn (nen_xem_thu): đoạn FACE / THE = mặt toàn khung (cut_16x9_enh), đoạn
            2D / SCREEN / 3D = ô mặt (xem_thu_o_mat) → xem_thu_tron.mp4; không minh họa = cut_16x9_enh cả cảnh
            sm_overlay.py render <nền> plan.json
            → xem_thu_cong1.mp4 --preview
            (29/11) dieu_phoi.json "sub": "srt" (mặc định video mới) → KHÔNG in sub: xem_thu_cong1.mp4 = chép nguyên hình
            (-c copy) + sau cùng `subs.py srt` → <thư mục kết quả>/<tên>_sub.srt (phụ đề YouTube)
  voice   : voice.py export <thư mục kết quả> → <tên>_voice.wav (tiếng cut_16x9.mp4, CHƯA chuẩn âm)
  kiem    : TỰ KIỂM SỐ — số khung × fps = số mẫu tiếng / sr (±25 ms, TC-00) trên enh / xem_thu_cong1 / face / voice ·
            LUFS −14 ±0,5 · sub có dấu câu (≥ 1 câu / 50 chữ) + số chữ ≈ bản nghe kỹ · có face_crop / slot
--tu: chạy lại từ bước đó (vd sửa sub → --tu subs). --video mặc định lấy từ _work\dieu_phoi.json.
Ghi <W>/chang_b.json (từng bước: giây, mã, dòng !! / ?) + in báo cáo ≤ 3 KB. Mã thoát 1 khi có !!.
Loại B/C KHÔNG dùng (render độ phân giải nguồn + final ngay — quy-trinh §5). Không bao giờ nén lại / hạ phân giải nguồn:
1080p chỉ là bản XEM THỬ.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

S = Path(__file__).resolve().parent
SK = S.parent
PY = sys.executable
BUOC = ("render", "enhance", "subs", "o_mat", "phu_sub", "voice", "kiem")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def chay(cmd):
    t0 = time.time()
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    out = (r.stdout or "") + (r.stderr or "")
    return r.returncode, out, round(time.time() - t0, 1)


def nen_xem_thu(W, st):
    """01/12 (chủ kênh: cảnh 10 W49 — đoạn không bọc = FACE mà bản xem thử lại thu mặt vào ô bo góc): hình nền của bản xem
    thử ĐÚNG KÝ HIỆU từng đoạn. Không minh họa → cut_16x9_enh (mặt toàn khung). Có kịch bản: gióng kịch bản vào bản cắt
    (kich_ban.py gioi) → đoạn FACE / THE = mặt toàn khung (cut_16x9_enh), đoạn 2D / SCREEN / 3D = ô mặt (xem_thu_o_mat)
    → ghép thành xem_thu_tron.mp4. Trả (đường dẫn, ghi chú)."""
    enh, om = W / "cut_16x9_enh.mp4", W / "xem_thu_o_mat.mp4"
    if st.get("khong_minh_hoa"):
        return enh, "mặt toàn khung cả cảnh (không minh họa)"
    if not (W / "kich_ban.json").exists():
        return om, "ô mặt cả cảnh (không có kịch bản)"
    rc, out, _ = chay([PY, S / "kich_ban.py", "gioi", W])
    f = W / "doan_kich_ban.json"
    if rc or not f.exists():
        return om, "!! gióng kịch bản lỗi → bản xem thử để ô mặt cả cảnh: " + out.strip()[-200:]
    dd = json.loads(f.read_text(encoding="utf-8"))
    mat = [i for i, d in enumerate(dd) if d.get("loai") in ("FACE", "THE")]
    if not mat:
        return om, "ô mặt cả cảnh (mọi đoạn có minh họa)"
    if len(mat) == len(dd):
        return enh, "mặt toàn khung cả cảnh (mọi đoạn FACE)"
    khoang = []                                   # đoạn i chiếm [s_i, s_{i+1}); đoạn đầu từ 0, đoạn cuối tới hết
    for i in mat:
        a = 0.0 if i == 0 else float(dd[i]["s"])
        b = 1e6 if i == len(dd) - 1 else float(dd[i + 1]["s"])
        khoang.append((a, b))
    en = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in khoang)
    ra = W / "xem_thu_tron.mp4"
    rc, out, _ = chay(["ffmpeg", "-v", "error", "-y", "-i", om, "-i", enh, "-filter_complex",
                       f"[1:v]scale=1920:1080:flags=lanczos[f];[0:v][f]overlay=0:0:enable='{en}'[v]",
                       "-map", "[v]", "-map", "0:a", "-c:v", "h264_nvenc", "-preset", "p4", "-cq", "23", "-c:a", "copy",
                       "-movflags", "+faststart", ra])
    if rc:
        return om, "!! ghép bản xem thử theo ký hiệu lỗi → để ô mặt cả cảnh: " + out.strip()[-200:]
    mo = " · ".join(f"{a:.1f}–{'hết' if b > 1e5 else f'{b:.1f}'}s" for a, b in khoang)
    return ra, f"mặt toàn khung ở đoạn FACE ({mo}), ô mặt ở đoạn minh họa"


def ffprobe(f, sel, entries):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-count_packets", "-show_entries", entries,
                        "-of", "json", str(f)], capture_output=True, text=True)
    try:
        return (json.loads(r.stdout).get("streams") or [{}])[0]
    except ValueError:
        return {}


def dai_hinh(f):
    s = ffprobe(f, "v:0", "stream=nb_read_packets,r_frame_rate")
    if not s:
        return None, None
    a, b = s["r_frame_rate"].split("/")
    n = int(s["nb_read_packets"])
    return n, n * int(b) / int(a)


def dai_tieng(f):
    """số mẫu tiếng / sr (giải mã thật, không tin trường duration)."""
    s = ffprobe(f, "a:0", "stream=sample_rate")
    if not s:
        return None, None
    sr = int(s["sample_rate"])
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:a:0", "-ac", "1", "-f", "s16le", "-"],
                       capture_output=True).stdout
    n = len(b) // 2
    return n, n / sr


def kiem(W, O):
    """→ (dòng !!/?, số đo)"""
    sys.path.insert(0, str(S))
    loi, so = [], {}
    enh = W / "cut_16x9_enh.mp4"
    nf, tv = dai_hinh(enh)
    ns, ta = dai_tieng(enh)
    so["enh"] = {"khung": nf, "giay_hinh": round(tv or 0, 3), "mau_tieng": ns, "giay_tieng": round(ta or 0, 3)}
    if tv is None or ta is None:
        loi.append(f"!! TC-00 không đọc được hình / tiếng của {enh.name}")
    elif abs(tv - ta) > 0.025:
        loi.append(f"!! TC-00 {enh.name}: {nf} khung = {tv:.3f}s ≠ tiếng {ta:.3f}s (lệch {1000 * (ta - tv):+.0f} ms)")
    for n in ("xem_thu_cong1.mp4", "face.mp4"):
        f = W / n
        if not f.exists():
            loi.append(f"!! thiếu {n}"); continue
        k, t = dai_hinh(f)
        so[n] = {"khung": k, "giay_hinh": round(t or 0, 3)}
        if nf and k != nf:
            loi.append(f"!! TC-00 {n}: {k} khung ≠ bản cắt {nf} khung")
    voi = sorted(O.glob("*_voice.wav"))
    if not voi:
        loi.append("!! thiếu <tên>_voice.wav")
    else:
        nv, tvo = dai_tieng(voi[0])
        so["voice"] = {"file": voi[0].name, "giay": round(tvo or 0, 3)}
        if ta and tvo and abs(tvo - ta) > 0.025:
            loi.append(f"!! voice {voi[0].name} dài {tvo:.3f}s ≠ bản cắt {ta:.3f}s")
    try:
        import enhance
        i, tp = enhance.measure(str(enh))[:2]
        so["lufs"], so["dinh_dbtp"] = i, tp
        if abs(i + 14) > 0.5:
            loi.append(f"!! TC-06 {enh.name}: {i:.1f} LUFS (chuẩn −14 ±0,5)")
    except Exception as ex:
        loi.append(f"!! TC-06 không đo được LUFS ({type(ex).__name__})")
    wf = W / "words_final.json"
    if not wf.exists():
        loi.append("!! thiếu words_final.json")
    else:
        from kiem_tieng import thieu_dau_cau, so_cau
        ws = json.loads(wf.read_text(encoding="utf-8"))["words"]
        med = json.loads((W / "med_words.json").read_text(encoding="utf-8"))["words"] if (W / "med_words.json").exists() else None
        so["sub"] = {"chu": len(ws), "cau": so_cau(ws), "phay": sum(1 for x in ws if x["w"][-1:] in ",;:")}
        m = thieu_dau_cau(ws, med)
        if m:
            loi.append("!! TC-sub " + m)
        lv = W / "cut_words_lv3.json"
        if lv.exists():
            n2 = len(json.loads(lv.read_text(encoding="utf-8"))["words"])
            so["sub"]["chu_nghe_ky"] = n2
            if n2 and abs(len(ws) - n2) > max(5, 0.05 * n2):
                loi.append(f"?  sub {len(ws)} chữ ≠ bản nghe kỹ {n2} chữ (> 5 %) — đọc words_final.txt")
    try:                                     # 19/11 (lần E): sửa sub bền phải còn + cấm sửa tay words_final.json
        import subs
        loi += subs.kiem_sua(W)
        h = subs.kiem_sha(W)
        if h:
            loi.append("!! TC-14 " + h)
        if (W / subs.SUA).exists():
            so.setdefault("sub", {})["sua_ben"] = len(json.loads((W / subs.SUA).read_text(encoding="utf-8")).get("muc", []))
    except Exception as ex:
        loi.append(f"!! TC-14 không kiểm được sửa sub bền ({type(ex).__name__}: {ex})")
    for n in ("face_crop.json", "slot.json"):
        if not (W / n).exists():
            loi.append(f"!! thiếu {n}")
    if (W / "face_crop.json").exists():
        so["face_crop"] = json.loads((W / "face_crop.json").read_text(encoding="utf-8"))
    return loi, so


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    W = Path(sys.argv[1])
    if (W / "_work").is_dir() and not (W / "cut.json").exists():
        W = W / "_work"
    O = W.parent
    st = json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")) if (W / "dieu_phoi.json").exists() else {}
    if st.get("loai") in ("B", "C"):
        sys.exit("!! TỪ CHỐI: chang_b chỉ cho loại A / V — loại B/C làm theo quy-trinh §5")
    V = arg("--video") or st.get("video")
    tu = arg("--tu", "render")
    if tu not in BUOC:
        sys.exit(f"!! --tu phải là một trong: {', '.join(BUOC)}")
    if tu == "render" and (not V or not Path(V).exists()):
        sys.exit("!! cần --video <video gốc> (hoặc _work\\dieu_phoi.json có 'video')")
    f = W / "chang_b.json"
    tt = json.loads(f.read_text(encoding="utf-8")) if f.exists() and tu != "render" else {}
    tt.setdefault("buoc", {})
    plan = W / "plan.json"
    if not plan.exists():
        plan.write_text((SK / "references" / "plan-sub.json").read_text(encoding="utf-8"), encoding="utf-8")
    lenh = {
        "render": [PY, S / "cut_edit.py", "render", V, W / "cut.json", "-o", W, "--xem-thu"],
        "enhance": [PY, S / "enhance.py", W / "cut_16x9.mp4", "-o", W / "cut_16x9_enh.mp4"],
        "subs": [PY, S / "subs.py", "build", W],
        "o_mat": [PY, S / "o_mat.py", W],
        # 20/11: video KHÔNG minh họa → bản xem thử = MẶT TOÀN KHUNG + sub (đúng thứ sẽ giao), không phải ô mặt
        "phu_sub": [PY, S / "sm_overlay.py", "render",
                    W / ("cut_16x9_enh.mp4" if st.get("khong_minh_hoa") else "xem_thu_o_mat.mp4"), plan,
                    "-o", W / "xem_thu_cong1.mp4", "--preview"],
        "voice": [PY, S / "voice.py", "export", O],
    }
    srt = st.get("sub") == "srt"
    if srt:   # 29/11 (chủ kênh chốt): KHÔNG in sub vào hình — xem thử = hình chép nguyên (không nén lại), sub ra file .srt
        lenh["phu_sub"] = ["ffmpeg", "-v", "error", "-y", "-i",
                           W / ("cut_16x9_enh.mp4" if st.get("khong_minh_hoa") else "xem_thu_o_mat.mp4"),
                           "-map", "0", "-c", "copy", W / "xem_thu_cong1.mp4"]
    t_all = time.time()
    dung = False
    from hang_doi import nang                    # 02/12: nhiều cảnh song song → bước nặng lần lượt từng cảnh
    _khoa = nang("chặng B (bản xem thử)", O)
    _khoa.__enter__()
    try:
        dung = _chay_buoc(W, O, st, tu, lenh, plan, srt, tt)
    finally:
        _khoa.__exit__(None, None, None)
    loi, so = ([], {}) if dung else kiem(W, O)
    _bao_cao(W, O, f, tt, t_all, dung, loi, so)


def _chay_buoc(W, O, st, tu, lenh, plan, srt, tt):
    dung = False
    for b in BUOC[BUOC.index(tu):]:
        if b == "kiem":
            break
        if b == "render":
            chay([PY, S / "ram.py", "cho"])
        print(f"chang_b: {b} …", flush=True)
        ghi_nen = ""
        if b == "phu_sub":                        # 01/12: nền bản xem thử theo ký hiệu từng đoạn (FACE = mặt toàn khung)
            nen, ghi_nen = nen_xem_thu(W, st)
            lenh[b] = (["ffmpeg", "-v", "error", "-y", "-i", nen, "-map", "0", "-c", "copy", W / "xem_thu_cong1.mp4"] if srt
                       else [PY, S / "sm_overlay.py", "render", nen, plan, "-o", W / "xem_thu_cong1.mp4", "--preview"])
            print(f"  bản xem thử: {ghi_nen}", flush=True)
        rc, out, g = chay(lenh[b])
        if ghi_nen:
            out = (("!! " if ghi_nen.startswith("!!") else "?  ") + "bản xem thử: " + ghi_nen.lstrip("! ") + "\n") + out \
                if ghi_nen.startswith("!!") or "FACE (" in ghi_nen else out
        dong = [x.strip()[:240] for x in out.splitlines() if x.lstrip().startswith(("!!", "? ", "?  "))]
        if b == "subs" and re.search(r"bù dấu câu[^\n]*→ đủ", out):     # đã tự bù đủ → dòng báo mất dấu câu không còn đúng
            dong = [x for x in dong if "MẤT DẤU CÂU" not in x]
        tt["buoc"][b] = {"ma": rc, "giay": g, "dong": dong[:12], "cuoi": out.strip().splitlines()[-1][:240] if out.strip() else ""}
        if rc:
            tt["buoc"][b]["loi"] = out[-1500:]
            print(f"!! {b} lỗi (mã {rc}, {g}s): " + (dong[0] if dong else out.strip()[-300:]))
            dung = True
            break
    if srt and not dung:
        rc, out, g = chay([PY, S / "subs.py", "srt", W])
        tt["buoc"]["srt"] = {"ma": rc, "giay": g, "dong": [], "cuoi": out.strip().splitlines()[-1][:240] if out.strip() else ""}
        if rc:
            tt["buoc"]["srt"]["loi"] = out[-1500:]
            print("!! srt lỗi: " + out.strip()[-300:])
            dung = True
    return dung


def _bao_cao(W, O, f, tt, t_all, dung, loi, so):
    tt.update(luc=time.strftime("%Y-%m-%dT%H:%M:%S"), giay=round(time.time() - t_all), kiem=loi, so_do=so,
              ket_qua="LỖI BƯỚC" if dung else ("!!" if any(x.startswith("!!") for x in loi) else "OK"))
    f.write_text(json.dumps(tt, ensure_ascii=False, indent=1), encoding="utf-8")
    # báo cáo ≤ 3 KB
    rep = [f"CHẶNG B {tt['ket_qua']} ({tt['giay']}s) — " + " · ".join(f"{k} {v['giay']}s" + ("" if not v["ma"] else " LỖI")
                                                                    for k, v in tt["buoc"].items())]
    for k, v in tt["buoc"].items():
        rep += [f"  {k}: {x}" for x in v["dong"][:4]]
    if so:
        e = so.get("enh", {})
        rep.append(f"  số đo: {e.get('khung')} khung = {e.get('giay_hinh')}s · tiếng {e.get('giay_tieng')}s · "
                   f"LUFS {so.get('lufs')} · sub {so.get('sub', {}).get('chu')} chữ / {so.get('sub', {}).get('cau')} câu / "
                   f"{so.get('sub', {}).get('phay')} phẩy")
    rep += [f"  {x}" for x in loi]
    rep.append(f"chi tiết: {f}")
    txt = "\n".join(rep)
    print(txt[:3000])
    sys.exit(1 if dung or any(x.startswith("!!") for x in loi) else 0)


if __name__ == "__main__":
    main()
