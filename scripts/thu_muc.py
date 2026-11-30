r"""thu_muc — thư mục kết quả theo TUẦN (chủ kênh chốt 2026-11-15):
    E:\Claude YTB\<dd.mm thứ 2> - <dd.mm chủ nhật>\<tên cảnh quay>\
Windows không cho dấu "/" trong tên thư mục → ngày/tháng viết bằng dấu chấm (VD "09.11 - 15.11").

Tên cảnh quay do AGENT TỰ CHỐT sau khi nghe lời trong video (chủ kênh chốt 15/11): tiếng Việt, đọc là hiểu ngay video nói gì,
ngắn gọn, TỐI ĐA 10 TỪ. Lúc nhận việc chưa biết nội dung → tạo thư mục TẠM theo tên file gốc, nhận giọng xong thì đổi tên.

    python thu_muc.py tao "<tên tạm = tên file gốc>" [--date YYYY-MM-DD]   # tạo <thư mục>\_work, in đường dẫn
    python thu_muc.py doi "<đường dẫn thư mục tạm>" "<tên cảnh quay ≤ 10 từ>" # đổi tên (cùng tuần), in đường dẫn mới
"""
import re, sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(r"E:\Claude YTB")
MAX_TU = 10
DUOI = " (gon)"   # skill ytb-16x9-gon: hậu tố để không đụng thư mục của skill ytb-16x9 cũ khi làm cùng video
CAM = r'[<>:"/\\|?*]'   # ký tự Windows không cho trong tên thư mục


def week_dir(d):
    mon = d - timedelta(days=d.weekday())
    sun = mon + timedelta(days=6)
    return f"{mon:%d.%m} - {sun:%d.%m}"


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("tao", "doi"):
        sys.exit(__doc__)
    if sys.argv[1] == "tao":
        d = datetime.strptime(sys.argv[sys.argv.index("--date") + 1], "%Y-%m-%d").date() if "--date" in sys.argv else date.today()
        out = ROOT / week_dir(d) / (sys.argv[2] + DUOI)
        (out / "_work").mkdir(parents=True, exist_ok=True)
        print(out)
        return
    old, ten = Path(sys.argv[2]), " ".join(sys.argv[3].split())
    import tuan                                   # 30/11: cảnh trong thư mục tuần E:\YTB — tên cố định, KHÔNG đổi
    if tuan.la_tuan(old):
        print(old)
        return
    n = len(ten.split())
    if n > MAX_TU:
        sys.exit(f"!! tên dài {n} từ > {MAX_TU} — rút gọn lại")
    if re.search(CAM, ten):
        sys.exit(f"!! tên có ký tự Windows không cho ({CAM}) — bỏ đi")
    new = old.parent / (ten + DUOI)
    if new.exists() and new != old:
        sys.exit(f"!! đã có thư mục cùng tên: {new}")
    old.rename(new)
    print(new)


if __name__ == "__main__":
    main()
