#!/usr/bin/env python3
"""log_buoc — ghi `_work\\log_buoc.jsonl` bằng GIỜ THẬT của máy (18/11, A/B IMG_0166 lỗi công cụ 8: agent soát tự ghi
`giay` 960 s trong khi thật 549 s; giờ cổng 2 không có múi). Agent KHÔNG tự tính giây / tự gõ giờ nữa.

  python log_buoc.py <W> bat_dau <agent> <buoc>
  python log_buoc.py <W> xong    <agent> <buoc> [--ghi-chu "…"] [--tool N] [--them khoa=giá_trị …]

`bat_dau` lưu mốc vào `<W>\\_log_mo.json`; `xong` lấy mốc đó, tính `giay` = giờ xong − giờ bắt đầu (số thật), ghi 1 dòng
{"agent","buoc","bat_dau","ket_thuc","giay","so_lan_goi_tool","ghi_chu",…} giờ ISO CÓ MÚI (+07:00). Quên `bat_dau` → dòng
ghi `"giay": null` + `"ghi_chu"` có "(không có mốc bắt đầu)" — KHÔNG đoán.
<W> = thư mục _work (hoặc thư mục kết quả có _work bên trong).
"""
import json
import sys
from datetime import datetime
from pathlib import Path


def now():
    return datetime.now().astimezone()


def work_of(p):
    p = Path(p)
    return p if p.name == "_work" or not (p / "_work").is_dir() else p / "_work"


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    if len(argv) < 4 or argv[1] not in ("bat_dau", "xong"):
        sys.exit(__doc__)
    W, cmd, agent, buoc = work_of(argv[0]), argv[1], argv[2], argv[3]
    W.mkdir(parents=True, exist_ok=True)
    mo_p = W / "_log_mo.json"
    mo = json.loads(mo_p.read_text(encoding="utf-8")) if mo_p.exists() else {}
    key = f"{agent}|{buoc}"
    if cmd == "bat_dau":
        mo[key] = now().isoformat(timespec="seconds")
        mo_p.write_text(json.dumps(mo, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"bắt đầu {key} {mo[key]}")
        return 0
    rest = argv[4:]
    opt = {"ghi_chu": "", "tool": None, "them": {}}
    i = 0
    while i < len(rest):
        a = rest[i]
        if a == "--ghi-chu" and i + 1 < len(rest):
            opt["ghi_chu"] = rest[i + 1]; i += 2
        elif a == "--tool" and i + 1 < len(rest):
            opt["tool"] = int(rest[i + 1]); i += 2
        elif a == "--them":
            i += 1
            while i < len(rest) and not rest[i].startswith("--"):
                k, _, v = rest[i].partition("=")
                try:
                    v = json.loads(v)
                except Exception:
                    pass
                opt["them"][k] = v; i += 1
        else:
            sys.exit(f"!! tham số lạ: {a}")
    t1 = now()
    t0s = mo.pop(key, None)
    if t0s:
        giay = round((t1 - datetime.fromisoformat(t0s)).total_seconds())
    else:
        giay = None
        opt["ghi_chu"] = (opt["ghi_chu"] + " (không có mốc bắt đầu)").strip()
    row = {"agent": agent, "buoc": buoc, "bat_dau": t0s, "ket_thuc": t1.isoformat(timespec="seconds"), "giay": giay,
           "so_lan_goi_tool": opt["tool"], "ghi_chu": opt["ghi_chu"], **opt["them"]}
    with open(W / "log_buoc.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    mo_p.write_text(json.dumps(mo, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"log: {agent} · {buoc} · {giay} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
