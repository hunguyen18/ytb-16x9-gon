"""anim — nối bước DỰNG MINH HỌA 2D/3D + NEWS (repo Remotion đã clone vào <skill>/remotion) vào video loại A (chỉ quay mặt).

    python anim.py prep <W> [--som]  # tạo <W>/anim/ từ remotion/khuon, nối node_modules dùng chung, đưa bản cắt + sub vào
                                     # --som: SONG SONG cổng 1 (gói CHƯA khóa) — chỉ để đọc luật, viết kịch bản, code cảnh,
                                     #        verify, chụp bài NEWS. KHÔNG render (kể cả nháp), KHÔNG nhận giọng.
                                     #        Chụp words_final lúc đầu → _cut/words_final_luc_dau.json
    python anim.py khoa <W>          # sau khi phiên chính KHÓA gói: nối lại bản đã khóa, in câu thêm/bỏ/đổi lời so với lúc
                                     #        viết kịch bản (+ beat chứa câu đó) → retime.py → mở khóa render
    python anim.py duong <W>         # in các lệnh còn lại (frames → sync/verify → nháp → render 4K → build)

Đầu vào (đã có từ quy trình loại A): <W>/cut_16x9_enh.mp4 (đã lật gương, −14 LUFS, CHƯA sub), <W>/words_final.json
(sub đã sửa, mốc theo bản cắt). Đầu ra cuối: <W>/anim/out/final.mp4 (4K, đủ hình minh họa, tiếng copy nguyên) → phủ sub.
Luật dựng: <skill>/remotion/README.md (đọc TRƯỚC) + remotion/luat/*.md.
"""
import shutil, subprocess, sys
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
KHUON = SK / "remotion" / "khuon"
TOOLS = SK / "remotion" / "cong-cu"
SKIP = {"node_modules", "public", "out", ".verify.cjs"}


def link(src: Path, dst: Path):
    if dst.exists():
        dst.unlink()
    try:
        dst.hardlink_to(src)          # cùng ổ → không tốn thêm dung lượng
    except OSError:
        shutil.copy2(src, dst)


def sentences(ws):
    out, cur, t0 = [], [], None
    for x in ws:
        t0 = x["s"] if t0 is None else t0
        cur.append(x["w"])
        if x["w"][-1:] in ".?!":
            out.append((t0, " ".join(cur))); cur, t0 = [], None
    if cur:
        out.append((t0, " ".join(cur)))
    return out


def khoa(W: Path):
    """so words_final lúc viết kịch bản với bản đã khóa → câu thêm/bỏ/đổi + beat chứa câu đó."""
    import difflib, json, re
    P = W / "anim"
    if not (W / "khoa.json").exists():
        sys.exit("!! chưa có khoa.json — phiên chính chưa khóa gói")
    prep(W, som=False, quiet=True)
    snap = P / "_cut" / "words_final_luc_dau.json"
    if not snap.exists():
        print("không có bản chụp lúc đầu (không chạy prep --som) → không cần so"); return
    old = sentences(json.loads(snap.read_text(encoding="utf-8"))["words"])
    new = sentences(json.loads((W / "words_final.json").read_text(encoding="utf-8"))["words"])
    beats = json.loads((P / "beats.json").read_text(encoding="utf-8")) if (P / "beats.json").exists() else []
    nm = lambda t: re.sub(r"[^\w]", "", t.lower())
    where = lambda t: ",".join(b["id"] for b in beats if b.get("start_cut", 0) - 0.05 <= t < b.get("end_cut", 0)) or "?"
    sm = difflib.SequenceMatcher(None, [nm(t) for _, t in old], [nm(t) for _, t in new], autojunk=False)
    n = 0
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal":
            continue
        for t, x in old[a1:a2]:
            n += 1; print(f"!! {'BỎ ' if op == 'delete' else 'CŨ '} @{t:7.2f} [{where(t)}] {x}")
        for t, x in new[b1:b2]:
            n += 1; print(f"!! {'THÊM' if op == 'insert' else 'MỚI'} @{t:7.2f} (mốc mới) {x}")
    dl = (json.loads((W / "words_final.json").read_text(encoding="utf-8"))["words"] or [{"e": 0}])[-1]["e"] - (json.loads(snap.read_text(encoding="utf-8"))["words"] or [{"e": 0}])[-1]["e"]
    print(f"khoa: {n} dòng câu đổi, cuối lời lệch {dl:+.2f}s so với lúc viết kịch bản")
    print("  → BẮT BUỘC xem lại cảnh chứa các câu trên (anchors, nội dung); rồi:" if n or abs(dl) > 0.01 else "  → lời không đổi; vẫn chạy:")
    print(f'  python "{TOOLS / "retime.py"}" "{P}"  &&  python "{TOOLS / "frames.py"}" "{P}"  &&  npm run sync && npm run verify')


def prep(W: Path, som=False, quiet=False):
    P = W / "anim"
    if not (KHUON / "node_modules").exists():
        print("cài node_modules cho khuôn (1 lần duy nhất)…", flush=True)
        subprocess.run(["npm.cmd" if sys.platform == "win32" else "npm", "ci", "--no-audit", "--no-fund"], cwd=KHUON, check=True)
    if not P.exists():
        shutil.copytree(KHUON, P, ignore=lambda d, names: [n for n in names if n in SKIP and Path(d) == KHUON])
    nm = P / "node_modules"
    if not nm.exists():
        if sys.platform == "win32":
            subprocess.run(["cmd", "/c", "mklink", "/J", str(nm), str(KHUON / "node_modules")], check=True, capture_output=True)
        else:
            nm.symlink_to(KHUON / "node_modules")
    (P / "_cut").mkdir(exist_ok=True)
    # 02/12: PHONG CÁCH của video (dieu_phoi.json "phong_cach", mặc định claude-toi) → anim/phong_cach.json (tokens.ts C đọc)
    # + anim/phong_cach.md (agent minh họa đọc). Project mới chép từ khuôn có sẵn chu.json `{}` (chữ trên hình sửa được —
    # kiem_chu bắt buộc); project cũ không có chu.json → không bắt buộc (KHÔNG tạo ở đây).
    # 02/12: BỘ phong cách ("a,b,c") → phong_cach_bo.json {tên: json} (phong_cach.ts: mỗi beat chọn 1) + phong_cach.md gộp
    #   README của cả bộ; phong_cach.json = phong cách ĐẦU bộ (tokens.ts C mặc định).
    import json as _j
    dp = W / "dieu_phoi.json"
    ds = [x.strip() for x in ((_j.loads(dp.read_text(encoding="utf-8")).get("phong_cach") if dp.exists() else None)
                              or "claude-toi").split(",") if x.strip()]
    bo, md = {}, []
    for pc in ds:
        PCD = SK / "remotion" / "phong_cach" / pc
        if not (PCD / "phong_cach.json").exists():
            if not quiet:
                print(f"?  không có phong cách {pc} — bỏ qua")
            continue
        bo[pc] = _j.loads((PCD / "phong_cach.json").read_text(encoding="utf-8"))
        if (PCD / "README.md").exists():
            md.append((PCD / "README.md").read_text(encoding="utf-8"))
    if bo:
        (P / "phong_cach.json").write_text(_j.dumps(next(iter(bo.values())), ensure_ascii=False, indent=1), encoding="utf-8")
        (P / "phong_cach_bo.json").write_text(_j.dumps(bo, ensure_ascii=False, indent=1), encoding="utf-8")
        dau = (f"# BỘ PHONG CÁCH của video: {', '.join(bo)}\n\nMỗi beat ANIM ghi `phong_cach` (tên dưới) trong beats.json — "
               "xen kẽ theo CỤM Ý (2–3 đoạn liền cùng phong cách, không đổi giật từng đoạn); SCREEN / NEWS giữ phong cách đầu bộ. "
               "Trong cảnh: `const C = mau(ID); const T = chuPC(ID);` (src/lib/phong_cach.ts).\n\n" if len(bo) > 1 else "")
        (P / "phong_cach.md").write_text(dau + "\n\n---\n\n".join(md), encoding="utf-8")
    # ytb-16x9 (15/11): chỉ dựng minh họa trên GÓI ĐÃ KHÓA ở cổng 1 (khoa.py tao). Ô mặt (face.mp4, face_crop.json,
    # slot.json) do agent edit làm sẵn → nối cứng (cùng ổ, không tốn chỗ), KHÔNG làm lại.
    if not som and not (W / "khoa.json").exists():
        sys.exit("!! chưa có khoa.json — gói chưa khóa. Song song cổng 1 thì dùng: anim.py prep <W> --som")
    link(W / "cut_16x9_enh.mp4", P / "_cut" / "face_cut.mp4")
    link(W / "face.mp4", P / "face.mp4")
    for n in ("face_crop.json", "slot.json"):
        shutil.copy2(W / n, P / n)
    shutil.copy2(W / "words_final.json", P / "_cut" / "words_final.json")
    # 17/11: KỊCH BẢN CÓ KÝ HIỆU → gióng vào lời đã cắt (doan_kich_ban.json: loại FACE/2D/SCREEN/3D/NEWS theo mốc bản cắt).
    # Chạy lại mỗi lần prep (lúc --som trên words_final đầu, lúc khoa trên bản đã khóa).
    if (W / "kich_ban.json").exists():
        r = subprocess.run([sys.executable, str(SK / "scripts" / "kich_ban.py"), "gioi", str(W)], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        if not quiet:
            print("\n".join(x for x in r.stdout.splitlines() if x.startswith(("?", "!!", "kich_ban"))))
        if r.returncode:                      # SCREEN có trong clip mà thiếu mẫu (hoặc gioi lỗi) → dừng prep
            print("\n".join(x for x in (r.stdout + r.stderr).splitlines() if x.startswith("!!")) or r.stderr[-800:])
            sys.exit(1)
        shutil.copy2(W / "doan_kich_ban.json", P / "_cut" / "doan_kich_ban.json")
    ok = P / "_cut" / "da_khoa.txt"          # render_all.mjs chỉ chạy khi có file này (gói đã khóa + đã nối lại bản khóa)
    if som:
        ok.unlink(missing_ok=True)
        snap = P / "_cut" / "words_final_luc_dau.json"
        if not snap.exists():
            shutil.copy2(W / "words_final.json", snap)
        print(f"OK (SONG SONG cổng 1 — gói CHƯA khóa) → {P}\n  được: đọc luật, beats.json, code cảnh, frames.py, npm run sync/verify, "
              f"chup_bai.py. KHÔNG render (render_all.mjs sẽ từ chối), KHÔNG nhận giọng. Xong → trả CHỜ KHÓA GÓI.")
        return
    ok.write_text((W / "khoa.json").read_text(encoding="utf-8")[:200], encoding="utf-8")
    if quiet:
        return
    print(f"OK → {P}\n  viết beats.json (start_cut/end_cut theo giây bản cắt) theo remotion/README.md, rồi: python {Path(__file__).name} duong \"{W}\"")


def duong(W: Path):
    P = W / "anim"
    t = TOOLS
    import don_tam
    tmp = don_tam.week_tmp(W)                      # 30/11: thư mục tuần E:\YTB → _he_thong\tam\<cảnh>
    print(f"""cd "{P}"
export TMP="{str(tmp).replace(chr(92), chr(92) * 2)}"; export TEMP="$TMP"   # thư mục tạm tuần (don_tam.py tao)
python "{t / 'frames.py'}" "{P}"                    # _cut/words_face.json + f0/f1 vào beats.json (face.mp4 có sẵn, không nén lại)
#   NEWS: python "{SK / 'scripts' / 'chup_bai.py'}" <url> "<câu nguyên văn>" "{P}" <beat id>   (mỗi khung bài 4–6 s, `khung` trong beats.json; vùng << >>: "q1 || q2 || …", beat vung: true, không áp 6 s)
#   ANIM: viết src/scenes/<B..>.tsx + thêm vào SCENES trong src/Root.tsx (mẫu: remotion/vi-du/)
npm run sync && npm run verify                      # neo nhịp, hook ≤ 12% (bỏ khi có kịch bản), NEWS 4–6 s, kho khối ≤ 50%
python "{SK / 'scripts' / 'kich_ban.py'}" soat "{W}"   # (có kịch bản) mỗi đoạn dựng đúng ký hiệu FACE/2D/SCREEN/3D/NEWS
#   ── song song cổng 1 (prep --som) dừng ở đây: trả CHỜ KHÓA GÓI. Khóa xong: python "{SK / 'scripts' / 'anim.py'}" khoa "{W}"
python "{SK / 'scripts' / 'ram.py'}" cho             # RAM trống ≥ 3 GB mới chạy bước nặng
node render_all.mjs --nhap > ../render_nhap.log 2>&1 # NHÁP ĐIỂM 1080p mọi cảnh (1 tiến trình) → qa/nhap_luoi_<k>.jpg → sửa lỗi chung
node render_all.mjs > ../render_all.log 2>&1        # 4K MỘT LẦN, mọi cảnh trong 1 tiến trình (KHÔNG npx remotion still / render.py)
python "{t / 'kiem_trong.py'}" "{P}" --luoi         # màn hình trống > 1,5 s = lỗi; qa/<id>_luoi.jpg để XEM THỬ từng cảnh
#   sửa cảnh nào → node render_all.mjs b06,b14 (chỉ render lại cảnh đó)
python "{t / 'assemble.py'}" build "{P}"            # → out/final.mp4 + soát nháy từng frame (lỗi → không giao)""")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("prep", "duong", "khoa"):
        sys.exit(__doc__)
    W = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "prep":
        prep(W, som="--som" in sys.argv)
    else:
        (duong if sys.argv[1] == "duong" else khoa)(W)
