"""up4k — nâng video QUAY MÀN HÌNH lên 4K 16:9 (chủ kênh chốt 2026-11-15).

Video quay mặt (iPhone) đã sẵn 4K → KHÔNG chạy script này (tự bỏ qua nếu nguồn đã ≥ 3840×2160).
Video quay màn hình (VD 1762×1080, tỉ lệ ~1.63) → phóng to giữ tỉ lệ (lanczos) cho cao 2160, rồi thêm nền 2 bên cho đủ
3840×2160. Không cắt mất phần nào của màn hình. Giữ hệ màu nguồn (colorkeep). Tiếng chép nguyên.

Chạy NGAY SAU bước dựng (seamless / cut_edit render), TRƯỚC khi làm sub → sub vẽ ở độ phân giải 4K, nét.

    python up4k.py <vào.mp4|mkv> <ra.mp4> [--nen black]
"""
import subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import colorkeep as ck

W, H = 3840, 2160


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    nen = sys.argv[sys.argv.index("--nen") + 1] if "--nen" in sys.argv else "black"
    i = ck.info(src)
    if i["w"] >= W and i["h"] >= H:
        print(f"nguồn đã {i['w']}×{i['h']} → không cần nâng 4K (bỏ qua)")
        return
    m = ck.matrix(i)
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos:in_color_matrix={m}:out_color_matrix={m},"
          f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={nen},setsar=1")
    _, venc = ck.encoder(i)
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", "-i", str(src), "-map", "0:v", "-map", "0:a?",
                    "-vf", vf, *venc, "-c:a", "copy", str(out)], check=True)
    o = ck.info(out)
    print(f"{i['w']}×{i['h']} → {o['w']}×{o['h']} · màu {o['prim']}/{o['trc']} → {out}")


if __name__ == "__main__":
    main()
