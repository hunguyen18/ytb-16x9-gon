#!/usr/bin/env python3
r"""storyboard — (02/12, học từ bước "brief + storyboard" của Motion Studio) chủ kênh duyệt STORYBOARD minh họa CÙNG LÚC với
bản cắt, TRƯỚC khi khóa gói / render 4K. Một trang HTML: video bản xem thử + mỗi đoạn (beat) 1 hàng: mốc, loại, lời nói, ý
tưởng hình, 3 ảnh nháp 1080p, ô CHỮ TRÊN HÌNH sửa được (chu.json), ô góp ý. Chủ kênh bấm "Sao chép góp ý" → dán vào chat.

  python storyboard.py dung <W> [--canh b03,b07]   # (NẶNG, có hàng đợi) sync → verify → nháp 1080p --storyboard → trang HTML
  python storyboard.py html <W>                    # chỉ dựng lại trang (ảnh đã có) — sau khi sửa chu.json
  python storyboard.py tach <file góp ý>           # tách khối góp ý dán từ trang → JSON {cat, sb, chu} (dieu_phoi gop_y_chung)

Trang: <tuần>\3_ban_cat\<NN>_storyboard.html (cạnh <NN>_xem_thu.mp4 — bấm ảnh / mốc là video tua tới đó); không thư mục tuần
→ <O>\storyboard.html. Ghi <W>\storyboard.json {ma_cat, luc, html, beats}. Mã thoát: 0 xong · 1 lỗi (in !!) · 2 từ chối.
"""
import base64
import html
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

S = Path(__file__).resolve().parent
PY = sys.executable
NPM = "npm.cmd" if os.name == "nt" else "npm"


def tu_W(p):
    p = Path(p)
    return p / "_work" if (p / "_work").is_dir() else p


def doc(f, mac=None):
    f = Path(f)
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else mac


def chay(cmd, cwd=None, log=None):
    t0 = time.time()
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    out = (r.stdout or "") + (r.stderr or "")
    if log:
        Path(log).write_text(out, encoding="utf-8")
    return r.returncode, out, round(time.time() - t0)


def mmss(t):
    t = max(0.0, float(t))
    return f"{int(t // 60)}:{t % 60:04.1f}"


def loai_beat(b):
    if b.get("label") != "ANIM":
        return "FACE"
    if b.get("kind") == "news":
        return "NEWS"
    return b.get("kieu") or "2D"


def bd(b):
    return float(b.get("start_cut", b.get("start", 0))), float(b.get("end_cut", b.get("end", 0)))


def noi_xem(W):
    """(đường dẫn trang HTML, đường dẫn video bản xem thử dùng trong trang)."""
    st = doc(W / "dieu_phoi.json", {})
    xem = W / "xem_thu_cong1.mp4"
    if st.get("tuan"):
        bc = Path(st["tuan"]) / "3_ban_cat"
        return bc / f"{st['canh']}_storyboard.html", f"{st['canh']}_xem_thu.mp4"
    return W.parent / "storyboard.html", xem.as_uri() if xem.exists() else ""


def anh_face(W, b, out):
    """FACE (giữ hình gốc): 1 khung giữa đoạn từ bản xem thử."""
    s, e = bd(b)
    src = W / "xem_thu_cong1.mp4"
    if not src.exists():
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(s + e) / 2:.2f}", "-i", str(src), "-frames:v", "1",
                    "-vf", "scale=640:-1", str(out)], capture_output=True)


def b64(f):
    f = Path(f)
    return "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode() if f.exists() else ""


def dung_html(W):
    P = W / "anim"
    beats = doc(P / "beats.json", [])
    if not beats:
        print("!! chưa có anim/beats.json"); return 1
    ws = (doc(W / "words_final.json", {}) or {}).get("words", [])
    md = doc(P / "chu_mac_dinh.json", {}) or {}
    da = doc(P / "chu.json", {}) or {}
    st = doc(W / "dieu_phoi.json", {})
    sys.path.insert(0, str(S))
    import dieu_phoi as DP
    ma = DP.ma_do(W)
    trang, vid = noi_xem(W)
    hang = []
    for b in beats:
        s, e = bd(b)
        loai = loai_beat(b)
        anh = []
        if loai == "FACE":
            f = P / "qa" / "canh" / f"{b['id']}_1.jpg"
            anh_face(W, b, f)
            anh = [b64(f)]
        else:
            anh = [b64(P / "qa" / "canh" / f"{b['id']}_{k}.jpg") for k in (1, 2, 3)]
        loi = " ".join(x["w"] for x in ws if s - 0.05 <= x["s"] < e)
        chu = [(k, da.get(b["id"], {}).get(k, v), v) for k, v in (md.get(b["id"]) or {}).items()]
        hang.append({"id": b["id"], "s": s, "e": e, "loai": loai, "pc": b.get("phong_cach") or "", "loi": loi, "y": b.get("idea") or b.get("reason") or "",
                     "anh": [a for a in anh if a], "chu": chu, "nguon": b.get("source") or ""})
    tieu = f"Cảnh {st.get('canh', '')} — {st.get('ten', W.parent.name)}"
    trang.parent.mkdir(parents=True, exist_ok=True)
    trang.write_text(_trang(tieu, ma, vid, hang), encoding="utf-8")
    (W / "storyboard.json").write_text(json.dumps({"ma_cat": ma, "luc": datetime.now().astimezone().isoformat(timespec="seconds"),
                                                   "html": str(trang), "beats": [h["id"] for h in hang]},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    thieu = [h["id"] for h in hang if h["loai"] != "FACE" and not h["anh"]]
    print(f"STORYBOARD → {trang} ({len(hang)} đoạn, {sum(len(h['chu']) for h in hang)} ô chữ)"
          + (f"\n?  chưa có ảnh nháp: {', '.join(thieu)}" if thieu else ""))
    return 0


def _trang(tieu, ma, vid, hang):
    E = html.escape
    rows = []
    for h in hang:
        anh = "".join(f'<img src="{a}" alt="" onclick="tua({h["s"]:.2f})">' for a in h["anh"]) or '<div class="trong">chưa có ảnh</div>'
        chu = "".join(
            f'<label class="chu"><span>{E(k)}</span><input data-b="{h["id"]}" data-k="{E(k)}" data-goc="{E(v)}" value="{E(v)}"'
            f'{"" if v == g else " class=da"}></label>' for k, v, g in h["chu"])
        rows.append(f"""
<section class="beat" id="{h['id']}">
  <div class="dau"><b>{h['id']}</b><a class="moc" onclick="tua({h['s']:.2f})">{mmss(h['s'])}–{mmss(h['e'])}</a>
    <span class="loai l-{h['loai']}">{h['loai']}</span>{f'<span class="pc">{E(h["pc"])}</span>' if h['pc'] else ''}</div>
  <div class="anh">{anh}</div>
  <div class="chi">
    <p class="loi">“{E(h['loi'])}”</p>
    {f'<p class="y"><i>Ý tưởng:</i> {E(h["y"])}</p>' if h['y'] else ''}
    {f'<p class="y"><i>Nguồn:</i> {E(h["nguon"])}</p>' if h['nguon'] else ''}
    {f'<div class="chus"><div class="nho">Chữ trên hình (sửa thẳng ở đây):</div>{chu}</div>' if chu else ''}
    <textarea data-sb="{h['id']}" data-moc="{mmss(h['s'])}–{mmss(h['e'])}" placeholder="Góp ý đoạn {h['id']} (hình, ý tưởng…)"></textarea>
  </div>
</section>""")
    video = (f'<video id="v" src="{E(vid)}" controls preload="metadata"></video>' if vid else
             '<div class="trong">không thấy bản xem thử</div>')
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Storyboard — {E(tieu)}</title>
<style>
:root {{ --bg:#f4f2ed; --card:#fff; --ink:#1b1b1a; --dim:#6b6a64; --line:#e2dfd6; --nhan:#c8643f; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#141413; --card:#1e1d1b; --ink:#f3f1ea; --dim:#a9a79e; --line:#33322e; }} }}
* {{ box-sizing:border-box }} body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.5 system-ui,"Segoe UI",sans-serif }}
header {{ position:sticky; top:0; z-index:5; background:var(--bg); border-bottom:1px solid var(--line); padding:12px 24px;
  display:grid; grid-template-columns:minmax(280px,480px) 1fr; gap:20px; align-items:start }}
video {{ width:100%; border-radius:10px; background:#000 }}
h1 {{ font-size:20px; margin:0 0 4px }} .nho {{ color:var(--dim); font-size:13px }}
.cat textarea {{ height:72px }}
textarea, input {{ width:100%; font:inherit; color:inherit; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px 10px }}
textarea {{ height:60px; resize:vertical; margin-top:8px }}
.nut {{ display:flex; gap:10px; margin-top:10px; flex-wrap:wrap }}
button {{ font:inherit; font-weight:600; border:0; border-radius:8px; padding:9px 16px; cursor:pointer; background:var(--ink); color:var(--bg) }}
button.phu {{ background:transparent; color:var(--ink); border:1px solid var(--line) }}
main {{ padding:16px 24px 60px; display:flex; flex-direction:column; gap:14px }}
.beat {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:12px 14px; display:grid;
  grid-template-columns:1fr; gap:8px }}
.dau {{ display:flex; gap:12px; align-items:center }} .moc {{ cursor:pointer; color:var(--nhan); text-decoration:underline }}
.loai {{ font-size:12px; font-weight:700; padding:2px 8px; border-radius:20px; border:1px solid var(--line) }}
.pc {{ font-size:12px; color:var(--dim); font-family:ui-monospace,Consolas,monospace }}
.l-FACE {{ color:var(--dim) }} .l-NEWS {{ color:#2f6fd0 }} .l-SCREEN {{ color:#7a4fd0 }} .l-3D {{ color:#1f9a72 }}
.anh {{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px }} .anh img {{ width:100%; border-radius:6px; cursor:pointer }}
.chi .loi {{ margin:2px 0; font-style:italic }} .chi .y {{ margin:2px 0; color:var(--dim) }}
.chus {{ display:grid; gap:6px; margin-top:6px }} .chu {{ display:grid; grid-template-columns:150px 1fr; gap:8px; align-items:center; font-size:13px }}
.chu span {{ color:var(--dim); font-family:ui-monospace,Consolas,monospace }} input.da {{ border-color:var(--nhan) }}
.trong {{ color:var(--dim); padding:20px; text-align:center; border:1px dashed var(--line); border-radius:8px }}
#ra {{ display:none; margin-top:10px; height:140px; font-family:ui-monospace,Consolas,monospace; font-size:12px }}
@media (min-width:1100px) {{ .beat {{ grid-template-columns:minmax(0,1.25fr) minmax(0,1fr) }} .dau {{ grid-column:1/-1 }} }}
</style></head><body>
<header>
  <div>{video}</div>
  <div class="cat">
    <h1>{E(tieu)}</h1>
    <div class="nho">Bản cắt mã {E(ma)} · {len(hang)} đoạn. Bấm ảnh hoặc mốc giờ để tua video. Góp ý bản cắt ghi mốc theo video này.</div>
    <textarea id="cat" placeholder="Góp ý BẢN CẮT (VD: 1:23 bỏ câu &quot;…&quot;; 2:05–2:10 cắt chỗ vấp)"></textarea>
    <div class="nut"><button onclick="chep()">Sao chép góp ý</button><button class="phu" onclick="duyet()">Duyệt cả bản cắt + storyboard</button></div>
    <textarea id="ra" readonly></textarea>
  </div>
</header>
<main>{''.join(rows)}</main>
<script>
const KHOA = "sb:" + location.pathname + ":{E(ma)}";
const o = () => [...document.querySelectorAll("textarea[data-sb], input[data-b], #cat")];
const luu = () => localStorage.setItem(KHOA, JSON.stringify(o().map((x) => x.value)));
try {{ const v = JSON.parse(localStorage.getItem(KHOA) || "null"); if (v) o().forEach((x, i) => {{ if (v[i] !== undefined) x.value = v[i]; }}); }} catch (e) {{}}
document.addEventListener("input", (e) => {{ if (e.target.dataset.goc !== undefined) e.target.classList.toggle("da", e.target.value !== e.target.dataset.goc); luu(); }});
function tua(t) {{ const v = document.getElementById("v"); if (v) {{ v.currentTime = t; v.play(); window.scrollTo({{ top: 0, behavior: "smooth" }}); }} }}
function dua(t) {{
  const ra = document.getElementById("ra"); ra.style.display = "block"; ra.value = t; ra.select();
  (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).catch(() => document.execCommand("copy"))
    .finally(() => {{ ra.select(); }});
}}
function chep() {{
  const cat = document.getElementById("cat").value.trim();
  const sb = [...document.querySelectorAll("textarea[data-sb]")].filter((x) => x.value.trim())
    .map((x) => `${{x.dataset.sb}} (${{x.dataset.moc}}): ${{x.value.trim().replace(/\\n+/g, " ")}}`);
  const chu = [...document.querySelectorAll("input[data-b]")].filter((x) => x.value !== x.dataset.goc)
    .map((x) => `${{x.dataset.b}}.${{x.dataset.k}} = ${{x.value.replace(/\\n+/g, " ")}}`);
  if (!cat && !sb.length && !chu.length) {{ alert("Chưa có góp ý nào — nếu ổn hết thì bấm Duyệt."); return; }}
  dua(["GÓP Ý {E(tieu)} (bản cắt {E(ma)})", "[CẮT]", cat || "(không)", "[STORYBOARD]", ...(sb.length ? sb : ["(không)"]),
       "[CHỮ]", ...(chu.length ? chu : ["(không)"])].join("\\n"));
}}
function duyet() {{ dua("duyệt"); }}
</script></body></html>"""


def tach(text):
    """khối góp ý từ trang → {"cat": str, "sb": {beat: str}, "chu": {beat: {khoa: chữ}}}. Không có [ ] → coi cả khối là CẮT."""
    out = {"cat": "", "sb": {}, "chu": {}}
    muc = None
    if not re.search(r"^\[(CẮT|STORYBOARD|CHỮ)\]\s*$", text, re.M):
        out["cat"] = text.strip()
        return out
    cat = []
    for x in text.splitlines():
        m = re.match(r"^\[(CẮT|STORYBOARD|CHỮ)\]\s*$", x.strip())
        if m:
            muc = m[1]; continue
        x = x.strip()
        if not x or x == "(không)" or muc is None:
            continue
        if muc == "CẮT":
            cat.append(x)
        elif muc == "STORYBOARD":
            m = re.match(r"^(\w+)\s*(\([^)]*\))?\s*:\s*(.+)$", x)
            if m:
                out["sb"][m[1]] = (out["sb"].get(m[1], "") + " " + m[3]).strip()
            else:
                out["sb"]["_chung"] = (out["sb"].get("_chung", "") + " " + x).strip()
        elif muc == "CHỮ":
            m = re.match(r"^(\w+)\.([\w.-]+)\s*=\s?(.*)$", x)
            if m:
                out["chu"].setdefault(m[1], {})[m[2]] = m[3]
    out["cat"] = "\n".join(cat)
    return out


def dung(W, canh=None):
    P = W / "anim"
    if not (P / "beats.json").exists():
        print("TỪ CHỐI: chưa có anim/beats.json (minh họa GĐ1 chưa xong)"); return 2
    sys.path.insert(0, str(S))
    import chang_c as CC
    from hang_doi import nang
    CC.dong_bo_loi(P)
    # bản cắt đã đổi sau khi GĐ1 viết cảnh (chủ kênh góp ý cắt) → nối bản mới + dời mốc beats NGAY (retime) rồi lấy bản này làm
    # mốc "lúc đầu" mới (retime lúc khóa gói chỉ dời phần đổi SAU storyboard — không dời gấp đôi)
    snap, wf = P / "_cut" / "words_final_luc_dau.json", W / "words_final.json"
    if snap.exists() and wf.exists() and snap.read_bytes() != wf.read_bytes():
        T = S.parent / "remotion" / "cong-cu"
        for ten, cmd in (("anim.py prep --som (nối bản cắt mới)", [PY, S / "anim.py", "prep", W, "--som"]),
                         ("retime (dời mốc theo bản cắt mới)", [PY, T / "retime.py", P]), ("frames", [PY, T / "frames.py", P])):
            rc, out, g = chay(cmd, cwd=P)
            print(f"{'OK ' if rc == 0 else '!! '} {ten} ({g}s)")
            for x in out.splitlines():
                if x.startswith("!!"):
                    print("   " + x + "  ← đoạn chứa lời đổi: XEM LẠI cảnh")
            if rc:
                print(out[-800:]); return 1
        snap.write_bytes(wf.read_bytes())
    for ten, cmd in (("npm run sync", [NPM, "run", "sync"]), ("npm run verify", [NPM, "run", "verify"])):
        rc, out, g = chay(cmd, cwd=P)
        print(f"{'OK ' if rc == 0 else '!! '} {ten} ({g}s)")
        if rc:
            print("\n".join(x for x in out.splitlines() if "!!" in x)[-2500:] or out[-800:]); return 1
    with nang("storyboard (nháp 1080p)", W.parent):
        chay([PY, S / "ram.py", "cho"])
        cmd = ["node", "render_all.mjs", "--nhap", "--storyboard"] + ([",".join(canh)] if canh else [])
        rc, out, g = chay(cmd, cwd=P, log=W / "render_storyboard.log")
    print(f"{'OK ' if rc == 0 else '!! '} nháp storyboard ({g}s)")
    if rc:
        print("\n".join(x for x in out.splitlines() if x.lstrip().startswith(("!!", "?")))[-2000:] or out[-800:]); return 1
    return dung_html(W)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("dung", "html", "tach"):
        sys.exit(__doc__)
    if sys.argv[1] == "tach":
        print(json.dumps(tach(Path(sys.argv[2]).read_text(encoding="utf-8")), ensure_ascii=False, indent=1)); return
    W = tu_W(sys.argv[2])
    canh = sys.argv[sys.argv.index("--canh") + 1].split(",") if "--canh" in sys.argv else None
    sys.exit(dung(W, canh) if sys.argv[1] == "dung" else dung_html(W))


if __name__ == "__main__":
    main()
