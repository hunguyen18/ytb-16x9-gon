"""cai_agent — cài các agent (ytbg-edit, ytbg-minh-hoa, ytbg-soat, ytbg-news, ytbg-sua-canh, ytbg-sua-cat) của skill vào ~/.claude/agents (Claude Code chỉ nạp agent ở đó).
Bản GỐC nằm trong <skill>/agents/ (có git). Sửa agent → sửa bản gốc → chạy lại script này.

    python cai_agent.py          # chép agents/*.md → ~/.claude/agents/
    python cai_agent.py --check  # báo bản cài đặt có khác bản gốc không
"""
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "agents"
DST = Path.home() / ".claude" / "agents"

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    DST.mkdir(parents=True, exist_ok=True)
    for f in sorted(SRC.glob("*.md")):
        d = DST / f.name
        same = d.exists() and d.read_bytes() == f.read_bytes()
        if "--check" in sys.argv:
            print(f"{f.name}: {'khớp' if same else 'KHÁC / chưa cài → chạy cai_agent.py'}")
        elif not same:
            d.write_bytes(f.read_bytes())
            print(f"đã cài {f.name} → {d}")
        else:
            print(f"{f.name}: đã khớp")
