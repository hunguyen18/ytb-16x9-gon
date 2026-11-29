#!/usr/bin/env python3
r"""han_muc — ƯỚC TÍNH % HẠN MỨC (khung 5 giờ · tuần) + token QUY ĐỔI, cộng MỌI phiên Claude Code trên máy (chốt 17/11).

  python han_muc.py                         # 1 dòng: % khung 5 giờ · % tuần · quy đổi từ đầu khung
  python han_muc.py --tu "2026-11-17 17:33" # + quy đổi từ mốc đó tới giờ
  python han_muc.py --bang "2026-11-17 17:33" [--den "…"]   # bảng theo từng phiên / agent trong khoảng (báo cáo A/B)
  python han_muc.py --dau-phien             # giờ lượt đầu của phiên chạy hiện tại (để bảng không mất lượt trước bat_dau)
  python han_muc.py --that 54 81            # NEO: số thật của app (get_usage) lúc này: % khung 5 giờ, % tuần

MỨC NỀN KHÔNG ƯỚC ĐƯỢC (A/B IMG_0166 17/11): ước 88 % / 91 % trong khi app 54 % / 81 % — kể cả lấy đúng đầu khung 20:50
vẫn ước 68 %. Nhưng MỨC TĂNG thì khớp (ước +22 điểm, thật +24). Vì vậy: neo số thật của app (--that, hoặc
`dieu_phoi.py … --that <5h> <tuần>`) → in "app lúc HH:MM + tăng ước". Chưa neo → in "ƯỚC THÔ, số thật xem app" và
KHÔNG dùng % đó để dừng luồng; ngưỡng dừng luôn theo số của app (get_usage).

Thước đo (đã kiểm trên 2 lần chạy, 6 khoảng — file chốt KE_HOACH_CHOT_TOI_UU_17_11.md):
  quy đổi = token mới ×1 + ghi đệm 5' ×1,25 + ghi đệm 1 giờ ×2 + đọc đệm ×0,1 + output ×5
  1 % khung 5 giờ ≈ 105–150k quy đổi (dùng 127,5k) · 1 % tuần ≈ 1,2 triệu (IMG_0166: ~47 % khung ≈ ~5 % tuần)
"Token trong thông báo hoàn tất" của agent chỉ là ngữ cảnh lượt cuối — KHÔNG phải chi phí; dùng số ở đây.
Khung 5 giờ: bắt đầu ở giờ tròn của tin đầu tiên sau khi khung trước hết (ước tính). Tuần: 7 ngày lăn.
Đọc ~/.claude/projects/**/*.jsonl (cả agent con); đệm ở E:\Claude YTB\_han_muc\dem.json (chỉ đọc phần mới thêm).
"""
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJ = Path.home() / ".claude" / "projects"
DEM = Path(r"E:\Claude YTB\_han_muc_gon\dem.json")   # skill gọn: đệm riêng
NEO = Path(r"E:\Claude YTB\_han_muc\neo_app.json")      # {"luc": epoch, "k5": %, "tuan": %} — số thật của app
VN = timezone(timedelta(hours=7))
K5H, K5H_LO, K5H_HI = 127_500, 105_000, 150_000
KTUAN = 1_200_000
PHUT = 60


def quy_doi(u):
    cc = u.get("cache_creation") or {}
    w5, w1 = cc.get("ephemeral_5m_input_tokens", 0), cc.get("ephemeral_1h_input_tokens", 0)
    if not cc and u.get("cache_creation_input_tokens"):
        w5 = u["cache_creation_input_tokens"]
    return (u.get("input_tokens", 0) + 1.25 * w5 + 2 * w1 + 0.1 * u.get("cache_read_input_tokens", 0)
            + 5 * u.get("output_tokens", 0))


def _ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def doc_file(p, st):
    """Đọc phần MỚI của 1 file jsonl → cộng quy đổi theo phút vào st['phut'] (epoch phút → [lượt, quy đổi])."""
    size = p.stat().st_size
    if st.get("size", 0) > size:            # file bị ghi lại → đọc từ đầu
        st.clear()
    st.setdefault("phut", {})
    off = st.get("off", 0)
    last = st.get("ids", [])
    with open(p, "rb") as f:
        f.seek(off)
        data = f.read()
    cut = data.rfind(b"\n") + 1               # chỉ lấy dòng đã ghi trọn
    for raw in data[:cut].splitlines():
        if b'"usage"' not in raw or b'"assistant"' not in raw:
            continue
        try:
            m = json.loads(raw)
        except ValueError:
            continue
        if m.get("type") != "assistant" or not m.get("timestamp"):
            continue
        msg = m.get("message") or {}
        u, i = msg.get("usage"), msg.get("id")
        if not u or i in last:
            continue
        last = (last + [i])[-60:]
        k = str(int(_ts(m["timestamp"]) // PHUT))
        r = st["phut"].setdefault(k, [0, 0.0])
        r[0] += 1
        r[1] += quy_doi(u)
    st.update(off=off + cut, size=size, ids=last)


def nap(tuoi_ngay=8):
    dem = {}
    if DEM.exists():
        try:
            dem = json.loads(DEM.read_text(encoding="utf-8"))
        except ValueError:
            dem = {}
    moc = time.time() - tuoi_ngay * 86400
    files = {}
    for p in PROJ.rglob("*.jsonl"):
        try:
            if p.stat().st_mtime < moc:
                continue
        except OSError:
            continue
        key = str(p)
        st = dem.get(key, {})
        try:
            doc_file(p, st)
        except OSError:
            continue
        files[key] = st
    # bỏ phút quá cũ cho đệm gọn
    cu = int(moc // PHUT)
    for st in files.values():
        st["phut"] = {k: v for k, v in st.get("phut", {}).items() if int(k) >= cu}
    try:
        DEM.parent.mkdir(parents=True, exist_ok=True)
        DEM.write_text(json.dumps(files), encoding="utf-8")
    except OSError:
        pass
    return files


def cong(files, a, b, loc=None):
    luot, q = 0, 0.0
    for key, st in files.items():
        if loc and not loc(key):
            continue
        for k, (n, w) in st.get("phut", {}).items():
            t = int(k) * PHUT
            if a <= t < b:
                luot += n
                q += w
    return luot, q


def dau_khung(files, now):
    """Mốc bắt đầu khung 5 giờ hiện tại (giờ tròn của tin đầu tiên sau khi khung trước hết), None nếu đang ngoài khung."""
    ts = sorted({int(k) * PHUT for st in files.values() for k in st.get("phut", {}) if int(k) * PHUT >= now - 86400})
    start = None
    for t in ts:
        if start is None or t >= start + 5 * 3600:
            start = t                       # 17/11: app tính từ phút tin đầu (đặt lại 01:50 → đầu 20:50), không làm tròn giờ
    return start if start is not None and now < start + 5 * 3600 else None


def la_phien_chinh(key):
    return Path(key).parent.name != "subagents"


def dau_phien(files, luc, nghi=300, toi_da=1800):
    """18/11 (mục 5 review lần 2): mốc LƯỢT ĐẦU của phiên chạy quanh thời điểm `luc` — phiên chính (không phải agent con) có
    lượt gần `luc` nhất; lùi từng phút có lượt tới khi gặp khoảng nghỉ > `nghi` giây (5') hoặc quá `toi_da` giây (30') trước `luc`
    (AB3: phiên chạy nối đuôi phiên AB2, nghỉ 07:36→07:44 → đầu luồng 07:44).
    AB3: bảng tính từ lúc gọi bat_dau → mất các lượt chuẩn bị của phiên chạy (55 lượt / 1 215k mà báo 41 / 870k)."""
    best, bt = None, -1
    for key, st in files.items():
        if not la_phien_chinh(key):
            continue
        ts = [int(k) * PHUT for k in st.get("phut", {}) if int(k) * PHUT <= luc + 120]
        if ts and max(ts) > bt:
            best, bt = sorted(ts), max(ts)
    if not best or luc - bt > 900:
        return luc
    dau = bt
    for t in reversed(best):
        if dau - t > nghi or luc - t > toi_da:
            break
        dau = t
    return min(dau, luc)


def dat_neo(k5, tuan):
    NEO.parent.mkdir(parents=True, exist_ok=True)
    NEO.write_text(json.dumps({"luc": time.time(), "k5": float(k5), "tuan": float(tuan)}), encoding="utf-8")


def doc_neo(now):
    """Neo còn dùng được: trong 5 giờ (khung 5 giờ của app có thể đặt lại sau đó → hết hạn, cần neo lại)."""
    try:
        n = json.loads(NEO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return n if 0 <= now - n.get("luc", 0) < 5 * 3600 else None


def mot_dong(files=None, tu=None):
    files = files if files is not None else nap()
    now = time.time()
    p = lambda q, k: q / k              # K* = quy đổi cho 1 %
    neo = doc_neo(now)
    if neo:
        _, qn = cong(files, neo["luc"], now)
        k5, tt = neo["k5"] + p(qn, K5H), neo["tuan"] + p(qn, KTUAN)
        line = (f"hạn mức: khung 5 giờ ≈{k5:.0f}% ({neo['k5'] + p(qn, K5H_HI):.0f}–{neo['k5'] + p(qn, K5H_LO):.0f}%) · "
                f"tuần ≈{tt:.1f}% = số app lúc {datetime.fromtimestamp(neo['luc'], VN):%H:%M} ({neo['k5']:.0f}% / "
                f"{neo['tuan']:.0f}%) + tăng ước {p(qn, K5H):.1f} điểm — mốc dừng: hỏi lại app (get_usage)")
    else:
        s = dau_khung(files, now)
        _, q5 = cong(files, s, now) if s else (0, 0.0)
        _, qt = cong(files, now - 7 * 86400, now)
        k5, tt = p(q5, K5H), p(qt, KTUAN)
        line = (f"hạn mức ƯỚC THÔ (lệch tới ±35 điểm — số thật xem app / get_usage, rồi neo: han_muc.py --that <5h> <tuần>): "
                f"khung 5 giờ ~{k5:.0f}%" + (f" (từ {datetime.fromtimestamp(s, VN):%H:%M})" if s else " (chưa mở khung)")
                + f" · tuần ~{tt:.0f}%")
    if tu is not None:
        n, q = cong(files, tu, now)
        line += f" · khoảng vừa qua +{p(q, K5H):.1f} điểm khung ({q / 1e3:.0f}k quy đổi, {n} lượt)"
    return line, {"khung5h_pt": round(k5, 1), "tuan_pt": round(tt, 2), "co_neo_app": bool(neo),
                  "khoang_quy_doi": round(cong(files, tu, now)[1]) if tu is not None else None}


def _ten(key):
    p = Path(key)
    if p.parent.name == "subagents":
        meta = p.with_suffix(".meta.json")
        try:
            m = json.loads(meta.read_text(encoding="utf-8"))
            return f"agent {m.get('agentType', '?')} · {m.get('description', '')[:40]}"
        except (OSError, ValueError):
            return f"agent {p.stem[:14]}"
    return f"phiên {p.parent.name[:28]}/{p.stem[:8]}"


def chi_tiet(key, a, b):
    """lượt đầu (ngữ cảnh), số lượt, lệnh lặp lại (làm lại), số lần đọc mã nguồn skill — cho báo cáo A/B."""
    ctx0, lenh, doc_ma = None, {}, 0
    try:
        fh = open(key, encoding="utf-8")
    except OSError:
        return {}
    with fh:
        for line in fh:
            if '"assistant"' not in line:
                continue
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if m.get("type") != "assistant" or not m.get("timestamp") or not a <= _ts(m["timestamp"]) < b:
                continue
            msg = m.get("message") or {}
            u = msg.get("usage") or {}
            if ctx0 is None and u:
                ctx0 = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
            for c in msg.get("content") or []:
                if not isinstance(c, dict) or c.get("type") != "tool_use":
                    continue
                inp = c.get("input") or {}
                cmd = inp.get("command") or ""
                fp = inp.get("file_path") or ""
                if cmd:
                    lenh[cmd] = lenh.get(cmd, 0) + 1
                if (c.get("name") == "Read" and "skills" in fp and re.search(r"\.(py|ts|tsx|mjs)$", fp)) or \
                        re.search(r"\b(cat|sed -n|head|tail)\b[^|]*skills[^|]*\.(py|ts|tsx|mjs)", cmd):
                    doc_ma += 1
    return {"ngu_canh_luot_dau": ctx0, "lam_lai": sum(v - 1 for v in lenh.values() if v > 1), "doc_ma_nguon": doc_ma}


def bang(a, b):
    """Bảng chi phí: cộng MỌI lượt của MỌI phiên (phiên chính + agent con) có giờ trong [a, b) — cùng logic tatca.py của phiên
    review (kiểm khớp app: AB3 07:40–08:40 = phiên chạy 55 lượt 1 215k, tổng 3 679k)."""
    files = nap()
    rows = []
    for key in files:
        n, q = cong(files, a, b, loc=lambda k, key=key: k == key)
        if n:
            rows.append((q, n, key))
    rows.sort(reverse=True)
    tong = sum(r[0] for r in rows)
    out = [f"Khoảng {datetime.fromtimestamp(a, VN):%d/%m %H:%M}–{datetime.fromtimestamp(b, VN):%H:%M} (mọi lượt, mọi phiên)", "",
           f"| Ai | Lượt | Quy đổi | % khung 5 giờ | % tuần | Ngữ cảnh lượt đầu | Lượt làm lại | Đọc mã nguồn |",
           "|---|---|---|---|---|---|---|---|"]
    for q, n, key in rows:
        d = chi_tiet(key, a, b)
        out.append(f"| {_ten(key)} | {n} | {q / 1e3:.0f}k | {q / K5H:.1f}% | {q / KTUAN:.2f}% | "
                   f"{(d.get('ngu_canh_luot_dau') or 0) / 1e3:.0f}k | {d.get('lam_lai', 0)} | {d.get('doc_ma_nguon', 0)} |")
    out.append(f"| **TỔNG** | {sum(r[1] for r in rows)} | {tong / 1e3:.0f}k | {tong / K5H:.1f}% "
               f"({tong / K5H_HI:.0f}–{tong / K5H_LO:.0f}%) | {tong / KTUAN:.2f}% | | | |")
    return "\n".join(out)


def _moc(s):
    return datetime.fromisoformat(s.strip().replace(" ", "T")).replace(tzinfo=None).replace(tzinfo=VN).timestamp() \
        if "+" not in s[10:] else datetime.fromisoformat(s.strip().replace(" ", "T")).timestamp()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--that" in sys.argv:
        i = sys.argv.index("--that")
        dat_neo(sys.argv[i + 1], sys.argv[i + 2])
    if "--dau-phien" in sys.argv:
        print(f"{datetime.fromtimestamp(dau_phien(nap(), time.time()), VN):%Y-%m-%d %H:%M}")
    elif "--bang" in sys.argv:
        a = _moc(sys.argv[sys.argv.index("--bang") + 1])
        b = _moc(sys.argv[sys.argv.index("--den") + 1]) if "--den" in sys.argv else time.time()
        print(bang(a, b))
    else:
        tu = _moc(sys.argv[sys.argv.index("--tu") + 1]) if "--tu" in sys.argv else None
        print(mot_dong(tu=tu)[0])
