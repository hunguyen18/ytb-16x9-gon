#!/usr/bin/env python3
"""o_mat — ÔÔ MẶT cho minh họa, làm ở AGENT EDIT (chủ kênh chốt 15/11: ô mặt không phụ thuộc 2D/3D; agent edit đặt
đúng vị trí + kích thước để agent minh họa chỉ việc dùng, không phải chỉnh).

    python o_mat.py <W>          # W = _work; cần <W>/cut_16x9_enh.mp4 (bản cắt 4K đã chuẩn âm, đã qua sửa cắt)

Đầu ra (vào gói bàn giao, khóa sau khi chủ kênh duyệt):
  <W>/face.mp4           = cut_16x9_enh.mp4 nén lại cho Remotion tua từng khung (khung khóa mỗi 1s, không B-frame),
                           TIẾNG CHÉP NGUYÊN, đủ số khung (frames.py cũ làm việc này ở bước minh họa)
  <W>/face_crop.json     vùng cắt đầu + vai (dò mặt suốt video, trung vị), toạ độ quy về 1920×1080
  <W>/slot.json          vị trí + kích thước ô mặt = <W>/slot_rieng.json nếu có (ô riêng của video, `dieu_phoi.py o_mat`),
                         không thì khuôn remotion/khuon/slot.json (góc dưới PHẢI 250×256, chốt 26/11)
  <W>/xem_thu_o_mat.mp4  bản XEM THỬ 1920×1080: nền tối + ô mặt đúng chỗ, đúng cỡ, tiếng chép nguyên → phủ sub
                           (sm_overlay render --preview) rồi chủ kênh duyệt: kích thước, vị trí, khẩu hình, sub.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SK / "scripts"))
sys.path.insert(0, str(SK / "remotion" / "cong-cu"))
import colorkeep as ck                     # noqa: E402
from assemble import face_box, CROP_SCALE, EYE_Y   # noqa: E402

FPS = 30


def nframes(f):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_packets", "-of", "csv=p=0", str(f)],
                              capture_output=True, text=True, check=True).stdout)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    W = Path(sys.argv[1])
    src = W / "cut_16x9_enh.mp4"
    face = W / "face.mp4"
    # 1) face.mp4 — tua từng khung nhanh, tiếng chép nguyên
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v", "-map", "0:a", "-c:v", "h264_nvenc",
                    "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "0", "-g", str(FPS), "-bf", "0", "-pix_fmt", "yuv420p",
                    *ck.tags(ck.info(src)), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "copy", "-movflags", "+faststart", str(face)], check=True)
    n0, n1 = nframes(src), nframes(face)
    if n0 != n1:
        sys.exit(f"!! face.mp4 {n1} khung ≠ bản cắt {n0} khung")
    # 2) slot.json
    # 20/11: ô mặt RIÊNG cho 1 video (`dieu_phoi.py o_mat` ghi slot_rieng.json) thắng khuôn — chạy lại o_mat không mất
    rieng = W / "slot_rieng.json"
    shutil.copyfile(rieng if rieng.exists() else SK / "remotion" / "khuon" / "slot.json", W / "slot.json")
    slot = json.loads((W / "slot.json").read_text(encoding="utf-8"))
    if (W / "chi_voice.txt").exists():
        # 17/11 CHỈ CÓ VOICE: không có mặt → không ô mặt (slot an), face_crop giả cả khung; xem thử = bản cắt (nền đen + tiếng)
        slot["an"] = True
        (W / "slot.json").write_text(json.dumps(slot, ensure_ascii=False), encoding="utf-8")
        sw = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width",
                                 "-of", "csv=p=0", str(face)], capture_output=True, text=True, check=True).stdout)
        (W / "face_crop.json").write_text(json.dumps({"x": 0, "y": 0, "w": 1920, "h": 1080, "src": [sw, sw * 9 // 16],
                                                      "_chi_voice": True}), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(face), "-vf", "scale=1920:1080", "-c:v", "h264_nvenc",
                        "-preset", "p4", "-cq", "30", "-c:a", "copy", str(W / "xem_thu_o_mat.mp4")], check=True)
        print(f"CHỈ CÓ VOICE: face.mp4 {n1} khung (nền đen + tiếng) · slot an (không ô mặt) · xem_thu_o_mat.mp4 = bản cắt")
        return
    # 3) face_crop.json — dò mặt suốt video
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", str(face)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    sw, sh, dur = j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"]["duration"])
    fb, n = face_box(face, [(0.0, dur)])
    if fb is None:
        sys.exit("!! không dò được mặt — ghi tay face_crop.json (x, y, w, h theo 1920×1080)")
    cx, cy, fw = fb
    cw = min(sw, CROP_SCALE * fw)
    chh = cw * slot["h"] / slot["w"]
    if chh > sh:
        chh, cw = sh, sh * slot["w"] / slot["h"]
    x = min(max(0, cx - cw / 2), sw - cw)
    y = min(max(0, cy - EYE_Y * chh), sh - chh)
    k = 1920 / sw
    crop = {"x": round(x * k), "y": round(y * k), "w": round(cw * k), "h": round(chh * k), "src": [sw, sh],
            "_dò": f"{n} lần (cả video), mặt rộng {fw:.0f}px (nguồn), toạ độ quy về 1920×1080"}
    (W / "face_crop.json").write_text(json.dumps(crop, ensure_ascii=False, indent=1), encoding="utf-8")
    # 4) bản xem thử 1920×1080: nền tối + ô mặt đúng chỗ (cắt ở độ phân giải gốc rồi mới thu về cỡ ô)
    X, Y, Wc, Hc = [round(v / k) for v in (crop["x"], crop["y"], crop["w"], crop["h"])]
    fc = (f"[0:v]split[a][b];[a]scale=1920:1080,drawbox=x=0:y=0:w=iw:h=ih:color=0x121212:t=fill[bg];"   # nền theo đúng
          f"[b]crop={Wc // 2 * 2}:{Hc // 2 * 2}:{X}:{Y},scale={slot['w']}:{slot['h']}:flags=lanczos[f];"  # từng khung nguồn
          f"[bg][f]overlay={slot['x']}:{slot['y']}[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(face), "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                    "-c:v", "h264_nvenc", "-preset", "p4", "-cq", "23", "-c:a", "copy", "-movflags", "+faststart",
                    str(W / "xem_thu_o_mat.mp4")], check=True)
    n2 = nframes(W / "xem_thu_o_mat.mp4")
    print(f"face.mp4 {n1} khung (= bản cắt) · face_crop {crop['w']}×{crop['h']} tại ({crop['x']}, {crop['y']}) · "
          f"ô {slot['w']}×{slot['h']} tại ({slot['x']}, {slot['y']}) · xem_thu_o_mat.mp4 {n2} khung"
          + ("" if n2 == n1 else "  !! SỐ KHUNG LỆCH"))
    print(f"Tiếp: phủ sub lên bản xem thử → python {SK / 'scripts' / 'sm_overlay.py'} render \"{W / 'xem_thu_o_mat.mp4'}\" "
          f"\"{W / 'plan.json'}\" -o \"{W / 'xem_thu_cong1.mp4'}\" --preview")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
