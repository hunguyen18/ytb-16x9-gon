#!/usr/bin/env python3
"""cong2 — chạy HẾT phép đo của CỔNG 2 (soát việc agent minh họa), in 1 báo cáo gọn (chủ kênh chốt 16/11).

  python cong2.py <W> <final.mp4> --tam <thư mục tạm của agent soát> [--bo-news]

Đo (không chấm lại phần chủ kênh đã duyệt):
  TC-00/19 khoa.py final (tiếng trùng từng mẫu, số khung / 4K / màu, mặt trong ô đúng khung, gói không bị đổi)
  TC-17    npm run verify (hook ≤ 12 %, không FACE sau hook, khung NEWS 4–6 s / vùng << >> mỗi câu 1 câu gạch, kho khối ≤ 50 %) + kiem_trong.py --luoi
           (TRỐNG = lỗi; CHỈ TIÊU ĐỀ / MỐI TỐI = "?")
  TC-18    mỗi NEWS: chup_bai.py chạy lại vào --tam (mã 2 = câu không có thật = lỗi); in lời ↔ câu gạch để agent TỰ so
  TC-19    lưới quanh mọi mối FACE ↔ ANIM + mối ANIM ↔ ANIM trên FINAL (nháy mặt, khung đen)
  TC-13    lưới giữa mỗi đoạn ANIM trên FINAL (sub không đè nội dung minh họa)
  TC-15    thư mục đúng tuần, đủ 2 file
  TC-21    (có kịch bản) mỗi đoạn dựng đúng ký hiệu: không bọc = FACE · // = 2D · [[ ]] = SCREEN · (( )) = 3D · link = NEWS
           + MỌI cảnh ANIM (26/11): anim/qa/kiem_de.json (render_all --kiem-de) — 0 phần tử nội dung giao ô mặt (!! TC-17);
             SCREEN: 0 chữ / lớp nổi bị đè, 0 nội dung chính dưới sub; đo sau lần sửa cuối
Lưới từng cảnh gộp 4 cảnh / tấm (17/11 — bớt token xem ảnh).
Agent soát chỉ xem / kết luận chỗ bị đánh dấu + phần BẮT BUỘC: xem MỌI ảnh lưới, so từng câu gạch NEWS với lời nói.
Mã thoát 1 khi có "!!".
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

S = Path(__file__).resolve().parent
SK = S.parent
PY = sys.executable
FPS = 30


def run(cmd, cwd=None, shell=False):
    return subprocess.run(cmd if shell else [str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", cwd=cwd, shell=shell)


def mmss(t):
    m, s = divmod(max(0.0, t), 60)
    return f"{int(m)}:{s:05.2f}"


def frames_at(f, times, outdir, tag):
    outdir.mkdir(parents=True, exist_ok=True)
    ps = []
    for i, t in enumerate(times):
        p = outdir / f"{tag}_{i:03d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", str(f), "-frames:v", "1", "-vf",
                        "scale=480:-2", str(p)], capture_output=True)
        if p.exists():
            ps.append(p)
    return ps


def luoi(rows, out, w=240):
    from PIL import Image
    rr = []
    for r in rows:
        ims = [Image.open(p).resize((w, int(w * 9 / 16))) for p in r]
        row = Image.new("RGB", (w * len(ims) + 4 * (len(ims) - 1), ims[0].height), "white")
        for i, im in enumerate(ims):
            row.paste(im, (i * (w + 4), 0))
        rr.append(row)
    img = Image.new("RGB", (max(r.width for r in rr), sum(r.height for r in rr) + 4 * (len(rr) - 1)), "white")
    y = 0
    for r in rr:
        img.paste(r, (0, y)); y += r.height + 4
    img.save(out, quality=85)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("W"); ap.add_argument("final"); ap.add_argument("--tam", required=True)
    ap.add_argument("--bo-news", action="store_true", help="(bài thử) không chụp lại NEWS")
    a = ap.parse_args()
    W, F, tam = Path(a.W), Path(a.final), Path(a.tam)
    if (W / "_work").is_dir() and not (W / "cut.json").exists():   # nhận cả thư mục kết quả (17/11)
        W = W / "_work"
    srt = (W / "dieu_phoi.json").exists() and json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")).get("sub") == "srt"   # 29/11: sub ra .srt
    tam.mkdir(parents=True, exist_ok=True)
    P = W / "anim"
    T0 = time.time()
    rows, xem = [], []
    add = lambda m, tc, t: rows.append((m, tc, t))

    # TC-00 / TC-19: chuẩn còn nguyên
    if (W / "khoa.json").exists():
        r = run([PY, S / "khoa.py", "final", W, F])
        for line in r.stdout.splitlines():
            if line.startswith("!!"):
                add("!!", "TC-19" if "MẶT" not in line else "TC-00", line[3:].strip()[:220])
        if r.returncode == 0:
            add("  ", "TC-19", "khoa final: chuẩn còn nguyên (tiếng trùng từng mẫu, khung, mặt trong ô)")
    else:
        add("!!", "TC-19", "không có khoa.json — gói chưa khóa")

    beats = json.loads((P / "beats.json").read_text(encoding="utf-8")) if (P / "beats.json").exists() else []
    # TC-17: verify + kiem_trong
    if P.exists():
        r = run("npm run verify", cwd=P, shell=True)
        out = r.stdout + r.stderr
        for line in out.splitlines():
            s = line.strip()
            if s.startswith("!!"):
                add("!!", "TC-18" if "[NEWS]" in s else "TC-17", s[3:].strip()[:220])
            elif s.startswith("hook ") or s.startswith("kho khối"):
                add("  ", "TC-17", s[:200])
        if r.returncode == 0:
            add("  ", "TC-17", "npm run verify: OK")
        r = run([PY, SK / "remotion" / "cong-cu" / "kiem_trong.py", P, "--luoi"])
        for line in r.stdout.splitlines():
            if line.startswith("!!"):
                add("!!", "TC-17", line[3:].strip()[:220])
            elif line.startswith("?"):
                add("? ", "TC-17", line[2:].strip()[:220])
            elif line.startswith("kiem_trong:"):
                add("  ", "TC-17", line.strip())
        # 17/11: GỘP lưới từng cảnh thành tấm 2×2 (v3: 25 ảnh riêng + 8 ảnh khác → 163k token chỉ để xem ảnh)
        ql = [(b, P / "qa" / f"{b['id']}_luoi.jpg") for b in beats if b.get("label") == "ANIM"]
        ql = [(b, p) for b, p in ql if p.exists()]
        if ql:
            from PIL import Image, ImageDraw
            for k in range(0, len(ql), 4):
                part = ql[k:k + 4]
                ims = [Image.open(p).convert("RGB") for _, p in part]
                cw = 960
                ims = [im.resize((cw, int(cw * im.height / im.width))) for im in ims]
                ch = max(im.height for im in ims)
                sheet = Image.new("RGB", (cw * 2 + 8, ch * 2 + 8), "white")
                d = ImageDraw.Draw(sheet)
                for i, im in enumerate(ims):
                    x, y = (i % 2) * (cw + 8), (i // 2) * (ch + 8)
                    sheet.paste(im, (x, y))
                    d.rectangle((x, y, x + 110, y + 34), fill="black")
                    d.text((x + 8, y + 8), part[i][0]["id"], fill="yellow")
                out = tam / f"luoi_canh_{k // 4 + 1}.jpg"
                sheet.save(out, quality=85)
                xem.append(f"{out} — {', '.join(b['id'] + ' ' + mmss(b.get('start', 0)) for b, _ in part)}: một ý, không trống, "
                           "không đè ô mặt / dải sub, chữ đủ dấu; SCREEN: giống ảnh mẫu, con trỏ đúng nút, dữ liệu mô phỏng")
        if (W / "beats_bang.md").exists():
            xem.append(f"{W / 'beats_bang.md'} — đọc bảng beat (ý tưởng, lý do; NEWS 'chờ duyệt')")
    else:
        add("!!", "TC-17", f"không có {P}")

    # TC-18: NEWS
    words = json.loads((W / "words_final.json").read_text(encoding="utf-8"))["words"]
    for b in beats:
        if b.get("kind") != "news":
            continue
        say = " ".join(w["w"] for w in words if b.get("start", 0) <= w["s"] < b.get("end", 0))
        add("? ", "TC-18", f"{b['id']} {mmss(b.get('start', 0))} bậc {b.get('bac', '?')} · nguồn {b.get('source', '?')}\n"
                           f"        lời : {say[:260]}\n        gạch: {b.get('quote', '')[:260]}\n        → TỰ so chủ thể · sự kiện · con số")
        if b.get("loai") == "kenh" or a.bo_news or not b.get("source") or not b.get("quote"):
            continue
        r = run([PY, S / "chup_bai.py", b["source"], b["quote"], tam / "news", b["id"]])
        if r.returncode == 2:
            add("!!", "TC-18", f"{b['id']}: câu gạch KHÔNG có thật trên trang {b['source']}")
        elif r.returncode != 0:
            add("? ", "TC-18", f"{b['id']}: chụp lại không được (mã {r.returncode}) — {r.stdout.strip()[-150:]} {r.stderr.strip()[-150:]}")
        else:
            png = next((tam / "news").rglob(f"{b['id']}.png"), None)
            if png:
                xem.append(f"{png} — ảnh chụp lại bài {b['id']}: so với khung NEWS trong final")

    # TC-21 (17/11): mỗi đoạn dựng ĐÚNG KÝ HIỆU kịch bản (FACE / 2D / SCREEN / 3D / NEWS)
    if (W / "doan_kich_ban.json").exists():
        r = run([PY, S / "kich_ban.py", "soat", W])
        for line in r.stdout.splitlines():
            if line[:2] in ("!!", "? "):
                add(line[:2], "TC-21", line[3:].strip()[:220])
            elif line.startswith("kich_ban soat:"):
                add("  ", "TC-21", line.strip())

    # TC-21 (19/11): cảnh SCREEN không có component đè chồng (render_all --kiem-de, chạy trong chang_c nhap) — số đo gần nhất
    #   phải mới hơn mọi file cảnh; chỉ đọc kết quả, không dựng lại.
    # 26/11 (LUẬT CỨNG, Memory): ô mặt KHÔNG BAO GIỜ đè minh họa → kiểm đè phải phủ MỌI cảnh ANIM (2D / 3D / NEWS / SCREEN)
    #   khi có ô mặt; dòng MAT = !! TC-17 (không bao giờ là ?).
    co_mat = not json.loads((P / "slot.json").read_text(encoding="utf-8")).get("an") if (P / "slot.json").exists() else True
    man_hinh = [b["id"] for b in beats if b.get("label") == "ANIM" and (co_mat or b.get("kieu") == "SCREEN")]
    if man_hinh:
        kj = P / "qa" / "kiem_de.json"
        moi_nhat = max((f.stat().st_mtime for f in (P / "src").rglob("*.tsx")), default=0)
        if not kj.exists():
            add("!!", "TC-17", f"chưa có số đo kiểm đè ({', '.join(man_hinh)}) — chang_c nhap chưa chạy render_all --kiem-de")
        else:
            kd = json.loads(kj.read_text(encoding="utf-8"))
            thieu = [x for x in man_hinh if x not in kd.get("canh", [])]
            if thieu:
                add("!!", "TC-17", f"kiểm đè (ô mặt + chữ đè) thiếu cảnh: {', '.join(thieu)} — chạy render_all --kiem-de <cảnh> (lõi khuôn 26/11)")
            if kj.stat().st_mtime < moi_nhat - 1:
                add("!!", "TC-21", "file cảnh .tsx sửa SAU lần kiểm đè gần nhất — chạy lại render_all --kiem-de <cảnh đã sửa>")
            nang = [g for g in kd.get("loi", []) if g.get("m") == "!!"] + [{"b": "?", "loai": "lỗi đo", "chu": x} for x in kd.get("loiJs", [])]
            for g in [x for x in nang if x.get("loai") == "MAT"][:10]:
                add("!!", "TC-17", f"MẶT ĐÈ MINH HỌA (luật cứng 26/11) {g['b']}: {str(g['chu'])[:70]}{(' ← ' + g['boi'][:80]) if g.get('boi') else ''}")
            for g in [x for x in nang if x.get("loai") != "MAT"][:10]:
                add("!!", "TC-21", f"kiểm đè {g['b']} {g['loai']}: \"{str(g['chu'])[:50]}\"{(' ← ' + g['boi'][:80]) if g.get('boi') else ''}")
            nhe = [g for g in kd.get("loi", []) if g.get("m") == "?"]
            for g in nhe[:6]:
                add("? ", "TC-21", f"kiểm đè {g['b']} lớp nổi phủ chữ \"{g['chu'][:40]}\" khung {g['f0']}–{g['f1']} — xem có che chỗ đang nói")
            if not nang:
                add("  ", "TC-21", f"kiểm đè {len(kd.get('canh', []))} cảnh: 0 phần tử nội dung giao ô mặt, 0 chữ / lớp nổi bị đè, 0 nội dung chính dưới sub"
                    f"{f' · {len(nhe)} dòng ?' if nhe else ''}")

    # TC-19 / TC-13: lưới trên FINAL
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", F]).stdout or 0)
    joints = [(beats[i - 1], beats[i]) for i in range(1, len(beats))]
    jr = []
    for p, q in joints:
        t = q.get("start", q.get("f0", 0) / FPS)
        jr.append(frames_at(F, [t - 10 / FPS, t - 2 / FPS, t + 2 / FPS, t + 12 / FPS], tam / "khung", f"j_{q['id']}"))
    for k in range(0, len(jr), 8):
        luoi(jr[k:k + 8], tam / f"luoi_moi_{k // 8 + 1}.jpg", w=240)
        xem.append(f"{tam / f'luoi_moi_{k // 8 + 1}.jpg'} — mối {', '.join(q['id'] for _, q in joints[k:k + 8])} (−10, −2, +2, +12 khung): "
                   "không nháy mặt toàn khung, không khung đen, chuyển cảnh mượt")
    mids = [((b.get("start", 0) + b.get("end", 0)) / 2) for b in beats if b.get("label") == "ANIM"]
    ps = frames_at(F, mids, tam / "khung", "mid")
    if ps:
        for k in range(0, len(ps), 24):
            part = ps[k:k + 24]
            luoi([part[i:i + 6] for i in range(0, len(part), 6)], tam / f"luoi_final_{k // 24 + 1}.jpg", w=300)
            xem.append(f"{tam / f'luoi_final_{k // 24 + 1}.jpg'} — giữa mỗi đoạn ANIM trên FINAL: "
                       + ("nội dung minh họa đủ, đúng ý (sub ra .srt, không in hình — TC-13 không áp dụng)" if srt
                          else "sub không đè nội dung minh họa (TC-13)"))

    # TC-15: thư mục giao
    O = W.parent
    wk = O.parent.name
    ok15 = bool(re.fullmatch(r"\d\d\.\d\d - \d\d\.\d\d", wk)) and F.parent == O and F.name.endswith("_16x9_final.mp4") \
        and any(O.glob("*_voice.wav"))
    if srt and not any(O.glob("*_sub.srt")):
        add("!!", "TC-15", f"chế độ sub .srt mà thiếu <tên>_sub.srt trong {O}")
    add("  " if ok15 else "!!", "TC-15", f"thư mục {O} · tuần '{wk}' · final {F.name} · voice {'có' if any(O.glob('*_voice.wav')) else 'THIẾU'}")
    if dur:
        add("  ", "TC-15", f"final dài {dur:.2f}s")

    order = {"!!": 0, "? ": 1, "  ": 2}
    rows.sort(key=lambda r: (order[r[0]], r[1]))
    nb, ns = sum(r[0] == "!!" for r in rows), sum(r[0] == "? " for r in rows)
    L = [f"# cong2.py — {O.name}  ({time.time() - T0:.0f}s)", f"KẾT QUẢ ĐO: {nb} dòng !! · {ns} dòng ? · {sum(r[0] == '  ' for r in rows)} đạt", ""]
    L += [f"{m} {tc}  {t}" for m, tc, t in rows]
    L += ["", "XEM (bắt buộc, mọi ảnh):"] + [f"  {x}" for x in xem]
    L += ["", "BẮT BUỘC TỰ LÀM: xem mọi ảnh trên; với mỗi NEWS tự kết luận câu gạch có CHỨNG MINH đúng lời nói không "
          "(lệch ý / chỉ 'liên quan' = lỗi TC-18); tư duy người xem → mục Nghi ngờ, không tính lỗi."]
    (tam / "cong2_bao_cao.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"→ {tam / 'cong2_bao_cao.md'}")
    sys.exit(1 if nb else 0)


if __name__ == "__main__":
    main()
