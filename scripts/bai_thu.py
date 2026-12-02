#!/usr/bin/env python3
r"""bai_thu — BỘ BÀI THỬ của skill ytb-16x9-gon (viết lại 02/12: TỰ TẠO dữ liệu thử, không cần video mẫu bên ngoài).
Sửa script điều phối / khuôn Remotion / verify / storyboard / phong cách / agent → chạy lại; "BẮT ĐỦ" mới dùng.

  python bai_thu.py                 # chạy đủ (~1–2 phút)
  python bai_thu.py sach dieu_phoi  # chỉ các bài nêu tên: cu_phap · sach · agent · dieu_phoi · storyboard · verify · render_all
                                    #   · hang_doi · phong_cach

Mỗi bài in "OK" hoặc "!! <điều sai>". Mã thoát 0 = BẮT ĐỦ, 1 = có bài hỏng.
  cu_phap    mọi .py biên dịch được, mọi .mjs qua `node --check`
  sach       file ĐANG DÙNG (SKILL.md, agents, scripts, khuôn, luật, references) KHÔNG còn dấu vết phần đã bỏ: cổng soát bản cắt,
             agent sửa cắt, lệnh do_xong / may_4k / sau_cong1 / sua_nhanh / can_edit, lật gương theo chậu cây, 4K "ăn may"
  agent      agents/*.md có frontmatter đúng (name = tên file, tools); mọi agent SKILL.md / dieu_phoi nhắc tới đều có file;
             bản cài ở ~/.claude/agents khớp (cai_agent.py --check)
  dieu_phoi  chặn sai mốc (duyet trước khi gửi duyệt, storyboard trước GĐ1, chang_c trước khóa, cổng 1, lệnh đã bỏ); chia góp
             ý CẮT / STORYBOARD / CHỮ; sua_chu ghi chu.json; trang_thai đọc đúng mốc
  storyboard tách khối góp ý; dựng trang HTML từ dữ liệu giả (có video, ảnh, ô chữ, ô góp ý)
  verify     dự án Remotion giả: SẠCH → verify OK; cài lỗi → bắt đủ !! (kho > 50 %, NEWS > 6 s, CHU viết thẳng, PC tên sai /
             thiếu mau(ID) / không dùng bộ component của phong cách)
  render_all chặn render khi gói chưa khóa (trừ --nhap --storyboard), chặn thư mục tạm không an toàn
  hang_doi   lấy / nhả khóa; khóa của tiến trình đã chết tự gỡ
  phong_cach mọi phong cách qua `phong_cach.py kiem`; component README nhắc tới đều có trong file bộ component
Dữ liệu thử ở E:\YTB\_he_thong\tam\bai_thu\ (tạo lại mỗi lần chạy; node_modules là liên kết tới khuôn — gỡ bằng rmdir).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

S = Path(__file__).resolve().parent
SK = S.parent
K = SK / "remotion" / "khuon"
PY = sys.executable
T = Path(r"E:\YTB\_he_thong\tam\bai_thu")
NODE = "node"
LOI = []


def ghi(bai, ok, msg=""):
    print(f"  {'OK' if ok else '!!'} {bai}{(' — ' + msg) if msg and not ok else ''}", flush=True)
    if not ok:
        LOI.append(f"{bai}: {msg}")


def chay(cmd, cwd=None, env=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8", **(env or {})))
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def go_lien_ket(p):
    """gỡ junction node_modules (chỉ xóa liên kết, không đụng khuôn)."""
    if p.exists() or os.path.islink(p):
        subprocess.run(["cmd", "/c", "rmdir", str(p)], capture_output=True)
    if p.exists():
        raise SystemExit(f"!! không gỡ được liên kết {p} — DỪNG để không xóa nhầm node_modules của khuôn")


def don_T():
    if T.exists():
        for nm in list(T.rglob("node_modules")):
            go_lien_ket(nm)
        shutil.rmtree(T, ignore_errors=True)
    T.mkdir(parents=True, exist_ok=True)


# ───────────── cu_phap ─────────────
def cu_phap():
    xau = []
    for f in sorted(list(S.glob("*.py")) + list((SK / "remotion" / "cong-cu").glob("*.py")) + list((SK / "edit" / "scripts").glob("*.py"))):
        rc, out = chay([PY, "-m", "py_compile", f])
        if rc:
            xau.append(f"{f.name}: {out.strip().splitlines()[-1][:120]}")
    for f in [K / "render_all.mjs", *sorted((K / "scripts").glob("*.mjs"))]:
        rc, out = chay([NODE, "--check", f])
        if rc:
            xau.append(f"{f.name}: {out.strip()[:120]}")
    ghi("cú pháp .py + .mjs", not xau, " | ".join(xau[:5]))
    # tùy chọn ffmpeg đã bị bỏ ở bản mới trên máy (ffmpeg 7+: dùng "-/filter_complex <file>") — 02/12 nhan_capcut hỏng vì nó
    cu = [f"{f.name}" for f in S.glob("*.py") if f.name != "bai_thu.py" and "-filter_complex_script" in f.read_text(encoding="utf-8")]
    ghi("không dùng tùy chọn ffmpeg đã bỏ (-filter_complex_script)", not cu, ", ".join(cu))


# ───────────── sach ─────────────
CAM = [r"ytbg?-sua-cat", r"\bsua-cat\b", r"\bdo_xong\b", r"\bmay_4k\b", r"_4k_may", r"\bsau_cong1\b", r"\bsua_nhanh\b", r"\bcan_edit\b",
       r"cong1\.py", r"chau_cay", r"chậu cây", r"giu-cong1", r"gd2-agent", r"--bo-kiem-cong", r"--soat\b", r"ăn may",
       r"[Cc]ổng 1\b", r"CỔNG 1\b", r"--lat\b"]


def file_dang_dung():
    ds = [SK / "SKILL.md", *sorted((SK / "agents").glob("*.md")), SK / "remotion" / "luat-gon.md", SK / "remotion" / "README.md",
          *sorted((SK / "references").glob("*.md")), *sorted(S.glob("*.py")), *sorted((SK / "remotion" / "cong-cu").glob("*.py")),
          K / "render_all.mjs", *sorted((K / "scripts").glob("*.mjs")), *sorted((K / "src").rglob("*.ts*")),
          *sorted((SK / "remotion" / "phong_cach").rglob("*.md"))]
    return [p for p in ds if p.is_file() and p.name != "bai_thu.py"]


def sach():
    thay = []
    for p in file_dang_dung():
        for i, dong in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in CAM:
                if re.search(m, dong):
                    thay.append(f"{p.relative_to(SK)}:{i} «{m}»")
    ghi("không còn dấu vết phần đã bỏ trong file đang dùng", not thay, f"{len(thay)} chỗ: " + " | ".join(thay[:8]))


# ───────────── agent ─────────────
def agent():
    co, xau = {}, []
    for f in sorted((SK / "agents").glob("*.md")):
        t = f.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---", t, re.S)
        fm = dict(re.findall(r"^(\w+):\s*(.+)$", m.group(1), re.M)) if m else {}
        if fm.get("name") != f.stem or "tools" not in fm or "description" not in fm:
            xau.append(f"{f.name}: frontmatter thiếu / sai name")
        # 02/12: giá trị YAML không ngoặc mà có ": " → frontmatter hỏng → Claude Code KHÔNG nạp agent (ytbg-minh-hoa biến mất)
        for k, v in fm.items():
            if ": " in v and not (v.startswith('"') or v.startswith("'")):
                xau.append(f"{f.name}: '{k}' có \": \" mà không đặt trong ngoặc kép — YAML hỏng, agent không được nạp")
        co[f.stem] = fm
    sk, dp = (SK / "SKILL.md").read_text(encoding="utf-8"), (S / "dieu_phoi.py").read_text(encoding="utf-8")
    goi = set(re.findall(r"\b(ytbg-[a-z]+(?:-[a-z]+)*)\b", sk + dp))
    thieu = sorted(g for g in goi if g not in co)
    if thieu:
        xau.append("nhắc tới mà không có file agent: " + ", ".join(thieu))
    rc, out = chay([PY, S / "cai_agent.py", "--check"])
    khac = [x for x in out.splitlines() if "KHÁC" in x]
    if khac:
        xau.append("bản cài ~/.claude/agents chưa khớp (chạy cai_agent.py): " + ", ".join(x.split(":")[0] for x in khac))
    ghi(f"agent ({len(co)} file, {len(goi)} tên được nhắc)", not xau, " | ".join(xau))


# ───────────── dieu_phoi ─────────────
def _W(ten, st, them=None):
    W = T / ten / "_work"
    W.mkdir(parents=True, exist_ok=True)
    (W / "kiem-duyet.json").write_text(json.dumps({"lich_su": []}), encoding="utf-8")
    (W / "dieu_phoi.json").write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    for k, v in (them or {}).items():
        p = W / k
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False), encoding="utf-8")
    return W


def _dp(*a):
    return chay([PY, S / "dieu_phoi.py", *a])


def dieu_phoi():
    st0 = {"loai": "A", "ten": "Thử", "canh": "02", "video": "x.mov", "export": "export TMP=x", "mirror": False}
    W = _W("dp_chan", st0)
    for ten, args in [("duyet trước khi gửi duyệt", ["duyet", W]), ("storyboard trước GĐ1", ["storyboard", W]),
                      ("chang_c trước khi khóa gói", ["chang_c", W]),
                      ("ghi_cong cổng 1", ["ghi_cong", W, "--cong", "1", "--lan", "1", "--ket-qua", "completed"])]:
        rc, out = _dp(*args)
        ghi(f"dieu_phoi chặn: {ten}", rc == 2, f"mã {rc}: {out.strip()[-160:]}")
    for bo in ("do_xong", "may_4k", "sau_cong1", "sua_nhanh", "can_edit"):
        rc, out = _dp(bo, W)
        ghi(f"lệnh đã bỏ `{bo}` không chạy", rc != 0 and "LUỒNG" in out, f"mã {rc}")
    st = dict(st0, gd1_da_giao=True, gd1_som=True, cho_duyet=True)
    W = _W("dp_gopy", st, {"gd1_kiem.json": {"ok": True}, "anim/chu_mac_dinh.json": {"b02": {"tieu_de": "Claude đọc"}}, "anim/chu.json": {},
                           "gop_y_trang.txt": "GÓP Ý\n[CẮT]\n0:05 bỏ chữ \"à\"\n[STORYBOARD]\nb02 (0:04–0:09): cho tệp bay vào\n"
                                              "[CHỮ]\nb02.tieu_de = Claude đọc nhanh\n"})
    rc, out = _dp("gop_y_chung", W, "--file", W / "gop_y_trang.txt")
    s2 = json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8"))
    chu = json.loads((W / "anim" / "chu.json").read_text(encoding="utf-8"))
    ok = rc == 0 and sorted(s2.get("dang_sua", [])) == ["cat", "sb"] and chu.get("b02", {}).get("tieu_de") == "Claude đọc nhanh" \
        and "ytbg-edit" in out and "ytbg-minh-hoa" in out and not s2.get("cho_duyet")
    ghi("gop_y_chung chia CẮT → edit · STORYBOARD → minh họa · CHỮ → chu.json", ok, f"mã {rc}, dang_sua={s2.get('dang_sua')}, chu={chu}")
    rc, out = _dp("storyboard", W)
    ghi("storyboard từ chối khi còn agent đang sửa", rc == 2 and "còn chờ" in out, out.strip()[-120:])
    rc, out = _dp("trang_thai", W)
    ghi("trang_thai: đang sửa theo góp ý", "đang sửa" in out and "ytbg-edit" in out, out.strip()[-160:])
    rc, out = _dp("sua_chu", W, "--noi-dung", "b02.tieu_de = Claude đọc")
    chu = json.loads((W / "anim" / "chu.json").read_text(encoding="utf-8"))
    ghi("sua_chu về đúng mặc định → xóa khỏi chu.json", rc == 0 and "b02" not in chu, f"chu={chu}")


# ───────────── storyboard ─────────────
def storyboard():
    sys.path.insert(0, str(S))
    import storyboard as SB
    t = SB.tach("X\n[CẮT]\n1:02 bỏ\n[STORYBOARD]\nb03 (0:01–0:02): đổi hình\n_chung: tối hơn\n[CHỮ]\nb03.tieu_de = A = B\n")
    ok = t["cat"] == "1:02 bỏ" and t["sb"].get("b03") == "đổi hình" and t["chu"] == {"b03": {"tieu_de": "A = B"}}
    ghi("storyboard.tach đọc đủ 3 phần", ok, json.dumps(t, ensure_ascii=False))
    t2 = SB.tach("chỉ góp ý tay không có mục")
    ghi("storyboard.tach: khối không mục = góp ý cắt", t2["cat"] == "chỉ góp ý tay không có mục" and not t2["sb"])
    W = _W("sb", {"loai": "A", "ten": "Thử SB", "canh": "02"}, {
        "words_final.json": {"words": [{"w": "Xin", "s": 0.1, "e": 0.3}, {"w": "chào.", "s": 0.3, "e": 0.6}, {"w": "Claude", "s": 4.2, "e": 4.6}]},
        "anim/beats.json": [{"id": "b01", "label": "FACE", "start_cut": 0, "end_cut": 4},
                            {"id": "b02", "label": "ANIM", "start_cut": 4, "end_cut": 9, "idea": "cửa sổ chat", "phong_cach": "dem-cam"}],
        "anim/chu_mac_dinh.json": {"b02": {"tieu_de": "Claude đọc"}}, "anim/chu.json": {}})
    rc, out = chay([PY, S / "storyboard.py", "html", W])
    f = W.parent / "storyboard.html"
    h = f.read_text(encoding="utf-8") if f.exists() else ""
    ok = rc == 0 and all(x in h for x in ('data-sb="b02"', 'data-k="tieu_de"', "Sao chép góp ý", "dem-cam", "b01"))
    ghi("storyboard.py html dựng trang đủ phần", ok, out.strip()[-160:])


# ───────────── verify (dự án Remotion giả) ─────────────
def _du_an(ten, beats, canh, kho_thua=False):
    P = T / ten
    P.mkdir(parents=True)
    for x in ("src", "scripts", "package.json", "tsconfig.json", "chu.json", "slot.json"):
        a = K / x
        (shutil.copytree if a.is_dir() else shutil.copy2)(a, P / x)
    subprocess.run(["cmd", "/c", "mklink", "/J", str(P / "node_modules"), str(K / "node_modules")], capture_output=True)
    bo = {t: json.loads((SK / "remotion" / "phong_cach" / t / "phong_cach.json").read_text(encoding="utf-8"))
          for t in ("so-tay-ho-phach", "mau-khoi-nhip", "dem-cam")}
    (P / "phong_cach_bo.json").write_text(json.dumps(bo, ensure_ascii=False), encoding="utf-8")
    (P / "phong_cach.json").write_text(json.dumps(bo["so-tay-ho-phach"], ensure_ascii=False), encoding="utf-8")
    D = P / "src" / "data"
    D.mkdir(parents=True, exist_ok=True)
    shutil.copy2(K / "slot.json", D / "slot.json")
    (D / "face_crop.json").write_text(json.dumps({"x": 700, "y": 200, "w": 520, "h": 600}), encoding="utf-8")
    ws = []
    for b in beats:
        for i, w in enumerate(b.pop("_loi")):
            ws.append({"w": w, "s": b["start"] + 0.5 + i * 0.5, "e": b["start"] + 0.9 + i * 0.5})
    (D / "words.json").write_text(json.dumps({"words": ws}, ensure_ascii=False), encoding="utf-8")
    (D / "beats.json").write_text(json.dumps(beats, ensure_ascii=False), encoding="utf-8")
    sc = P / "src" / "scenes"
    sc.mkdir(exist_ok=True)
    for n, code in canh.items():
        (sc / n).write_text(code, encoding="utf-8")
    if kho_thua:
        (sc / "Kho.tsx").write_text('import { Paper, Bubble, Win, Cursor, LockBadge, ClaudeNode } from "../kho";\nexport const KhoA = () => <>'
                                    '<Paper x={0} y={0} w={1} h={1} /><Bubble x={0} y={0}>{null}</Bubble><Win x={0} y={0} w={1} h={1} />'
                                    '<Cursor x={0} y={0} /><LockBadge x={0} y={0} /><ClaudeNode x={0} y={0} /></>;\n', encoding="utf-8")
    return P


def _beat(i, pc, loi, dai=5.0, **k):
    s = (i - 1) * 5.0
    return dict(id=f"b{i:02d}", label="ANIM", start=s, end=s + dai, start_cut=s, end_cut=s + dai, f0=round(s * 30), f1=round((s + dai) * 30),
                text=" ".join(loi), anchors=[" ".join(loi[:2]), " ".join(loi[4:6])], phong_cach=pc, _loi=list(loi), **k)


CANH_TOT = '''import React from "react";
import {{ useCurrentFrame }} from "remotion";
import {{ mau, chuPC }} from "../lib/phong_cach";
import {{ chu }} from "../lib/chu";
import {{ {comp} }} from "../phong_cach/{kit}";
const ID = "{id}";
export const {ten}: React.FC = () => {{
  const f = useCurrentFrame(); const C = mau(ID, f); const T = chuPC(ID);
  return <div style={{{{ color: C.text, fontFamily: T.sans }}}}>{{chu(ID, "tieu_de", "Tiêu đề")}}<{comp} {props} /></div>;
}};
'''


def _verify(P):
    rc, out = chay([NODE, P / "node_modules" / "esbuild" / "bin" / "esbuild", "src/verify.ts", "--bundle", "--platform=node",
                    "--outfile=.verify.cjs", "--log-level=error"], cwd=P)
    if rc:
        return rc, "esbuild lỗi: " + out[-400:]
    return chay([NODE, ".verify.cjs"], cwd=P)


def verify():
    loi = ["xin", "chào", "các", "bạn", "hôm", "nay", "mình", "nói"]
    beats = [_beat(1, "so-tay-ho-phach", loi), _beat(2, "mau-khoi-nhip", loi), _beat(3, "dem-cam", loi)]
    canh = {
        "B01.tsx": CANH_TOT.format(comp="NhanChuong", kit="so_tay", id="b01", ten="B01", props='f={0} id={ID} so="01" ten={chu(ID, "chuong", "Chương")}'),
        "B02.tsx": CANH_TOT.format(comp="MotChuMotNhip", kit="mau_khoi", id="b02", ten="B02", props='f={f} id={ID} ds={[{ chu: chu(ID, "c1", "MỖI"), t: 0 }]}'),
        "B03.tsx": CANH_TOT.format(comp="CauLon", kit="dem_cam", id="b03", ten="B03", props='f={f} id={ID} t0={0} truoc={chu(ID, "cau", "Câu lớn")}'),
    }
    try:
        P = _du_an("vf_sach", [dict(b) for b in beats], canh)
        rc, out = _verify(P)
        ghi("verify: dự án SẠCH → verify: OK", rc == 0 and "verify: OK" in out, "\n    " + "\n    ".join(x for x in out.splitlines() if "!!" in x)[:700])
        bx = [dict(b, _loi=list(loi)) for b in beats]
        bx[0]["phong_cach"] = "khong-co"
        bx.append(_beat(4, "so-tay-ho-phach", loi, dai=10.0, kind="news", khung=[]))
        canh_x = dict(canh)
        canh_x["B02.tsx"] = (canh["B02.tsx"].replace("const C = mau(ID, f);", 'const C = { text: "#fff" };')
                             .replace('from "../phong_cach/mau_khoi"', 'from "../phong_cach/so_tay"')
                             .replace("MotChuMotNhip", "NhanChuong").replace('ds={[{ chu: chu(ID, "c1", "MỖI"), t: 0 }]}', 'so="1" ten={chu(ID, "t", "x")}'))
        canh_x["B03.tsx"] = canh["B03.tsx"].replace('{chu(ID, "tieu_de", "Tiêu đề")}', "Chữ viết thẳng")
        P = _du_an("vf_loi", bx, canh_x, kho_thua=True)
        rc, out = _verify(P)
        can = {"PC tên sai": r"!! PC b01: phong_cach \"khong-co\"", "PC thiếu mau(ID)": r"!! PC B02\.tsx .*mau\(ID",
               "PC không dùng bộ component": r"!! PC B02\.tsx .*mau_khoi", "CHU viết thẳng": r"!! CHU .*B03\.tsx",
               "NEWS > 6 s": r"!! b04 \[NEWS\] .*> 6s", "kho > 50 %": r"!! khối từ kho chiếm"}
        for ten, m in can.items():
            ghi(f"verify bắt: {ten}", re.search(m, out) is not None, "không thấy dòng !! tương ứng")
        ghi("verify có lỗi → mã thoát ≠ 0", rc != 0, f"mã {rc}")
    finally:
        for p in T.glob("vf_*"):
            go_lien_ket(p / "node_modules")


# ───────────── render_all ─────────────
def render_all():
    P = T / "ra"
    (P / "_cut").mkdir(parents=True, exist_ok=True)
    shutil.copy2(K / "render_all.mjs", P / "render_all.mjs")
    subprocess.run(["cmd", "/c", "mklink", "/J", str(P / "node_modules"), str(K / "node_modules")], capture_output=True)
    tam = T / "ra_tmp"
    tam.mkdir(exist_ok=True)
    e = {"TMP": str(tam), "TEMP": str(tam)}
    rc, out = chay([NODE, "render_all.mjs"], cwd=P, env=e)
    ghi("render_all chặn 4K khi gói chưa khóa", rc == 2 and "chưa khóa" in out, f"mã {rc}: {out.strip()[-120:]}")
    rc, out = chay([NODE, "render_all.mjs", "--nhap"], cwd=P, env=e)
    ghi("render_all chặn nháp chặng C khi gói chưa khóa", rc == 2 and "chưa khóa" in out, f"mã {rc}")
    src = (K / "render_all.mjs").read_text(encoding="utf-8")
    ghi("render_all cho --nhap --storyboard trước khi khóa", 'process.argv.includes("--storyboard") && process.argv.includes("--nhap")' in src
        and "if (!SB && !fs.existsSync" in src)
    rc, out = chay([NODE, "render_all.mjs"], cwd=P, env={"TMP": r"C:\Windows\Temp", "TEMP": r"C:\Windows\Temp"})
    ghi("render_all chặn thư mục tạm ở ổ C:", rc == 2 and "ổ C" in out, f"mã {rc}")


# ───────────── hang_doi ─────────────
def hang_doi():
    sys.path.insert(0, str(S))
    import hang_doi as HD
    cu = HD.KHOA
    HD.KHOA = T / "khoa_thu.json"
    try:
        with HD.nang("thử", "cảnh thử"):
            k = HD.doc()
            ok1 = bool(k) and k.get("pid") == os.getpid()
        ghi("hang_doi lấy khóa rồi nhả", ok1 and not HD.KHOA.exists())
        HD.KHOA.write_text(json.dumps({"pid": 999999, "viec": "chết", "canh": "x", "luc": "x"}), encoding="utf-8")
        t0 = time.time()
        with HD.nang("thử 2", "cảnh thử"):
            pass
        ghi("hang_doi gỡ khóa của tiến trình đã chết", time.time() - t0 < 30 and not HD.KHOA.exists())
    finally:
        HD.KHOA = cu


# ───────────── phong_cach ─────────────
def phong_cach():
    for d in sorted((SK / "remotion" / "phong_cach").iterdir()):
        if (d / "phong_cach.json").exists():
            rc, out = chay([PY, S / "phong_cach.py", "kiem", d.name])
            ghi(f"phong cách {d.name} hợp lệ", rc == 0, out.strip()[-160:])
    KIT = {"so-tay-ho-phach": "so_tay", "mau-khoi-nhip": "mau_khoi", "dem-cam": "dem_cam"}
    for ten, kit in KIT.items():
        src = (K / "src" / "phong_cach" / f"{kit}.tsx").read_text(encoding="utf-8")
        co = set(re.findall(r"export const (\w+)", src))
        md = (SK / "remotion" / "phong_cach" / ten / "README.md").read_text(encoding="utf-8")
        dong = next((x for x in md.splitlines() if x.startswith("`import {")), "")
        nhac = set(re.findall(r"\b([A-Z][A-Za-z]+)\b", dong.split("—", 1)[-1]))
        thieu = sorted(n for n in nhac if n not in co)
        ghi(f"README {ten}: component nhắc tới đều có trong {kit}.tsx", bool(nhac) and not thieu, ", ".join(thieu) or "không đọc được dòng import")


BAI = {"cu_phap": cu_phap, "sach": sach, "agent": agent, "dieu_phoi": dieu_phoi, "storyboard": storyboard, "verify": verify,
       "render_all": render_all, "hang_doi": hang_doi, "phong_cach": phong_cach}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sai = [a for a in sys.argv[1:] if a not in BAI]
    if sai:
        sys.exit(f"không có bài: {', '.join(sai)} — có: {', '.join(BAI)}")
    chon = sys.argv[1:] or list(BAI)
    don_T()
    t0 = time.time()
    for b in chon:
        print(f"[{b}]", flush=True)
        try:
            BAI[b]()
        except Exception as e:                      # bài tự hỏng = lỗi, không dừng cả bộ
            ghi(f"{b} chạy lỗi", False, f"{type(e).__name__}: {e}")
    try:
        don_T()
    except SystemExit as e:
        print(e)
    print(f"\n{'BẮT ĐỦ' if not LOI else f'!! {len(LOI)} BÀI HỎNG'} ({time.time() - t0:.0f}s)")
    for x in LOI:
        print("  - " + x[:400])
    sys.exit(1 if LOI else 0)


if __name__ == "__main__":
    main()
