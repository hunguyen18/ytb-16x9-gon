#!/usr/bin/env python3
r"""ghep_phan — NỐI CÁC PHẦN của 1 cảnh (`#4.1`, `#4.2`… theo số thứ tự) thành 1 nguồn trước khi cắt (01/12, chủ kênh chốt
"ghép 1 video"). Vai trò từng phần KHÔNG đoán theo tên file: lời được gióng vào kịch bản (kich_ban gioi) → ký hiệu quyết.

    python ghep_phan.py <ra.mov> <phần 1> <phần 2> …

Phần chỉ có tiếng → nền đen cùng cỡ / fps / màu với phần video đầu. Hình: giải mã từng phần + concat filter, mã hóa 1 lần
chất lượng rất cao (NVENC cq 14, không có GPU → x265 crf 12) — nối chép nguyên HEVC iPhone với nền đen làm hỏng giải mã
(đo 01/12). Tiếng mọi phần → PCM 48 kHz nối liền. In mốc nguồn các phần không có mặt (`khong_mat`) cho nguyen_lieu.json.
"""
import json
import subprocess
import sys
from pathlib import Path


def probe(f, sel, ent):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", ent, "-of", "json", str(f)],
                       capture_output=True, text=True, encoding="utf-8")
    s = json.loads(r.stdout or "{}").get("streams") or [{}]
    return s[0]


def dai(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def chay(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("!! " + (r.stderr or "")[-600:])
    return r


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    out, parts = Path(sys.argv[1]), [Path(x) for x in sys.argv[2:]]
    vids = [p for p in parts if probe(p, "v:0", "stream=codec_name").get("codec_name")]
    if not vids:
        sys.exit("!! không phần nào có hình — cảnh chỉ có voice: dùng loại V")
    v0 = probe(vids[0], "v:0", "stream=width,height,r_frame_rate,pix_fmt,color_transfer,color_primaries,color_space")
    W, H, fr, pf = v0["width"], v0["height"], v0["r_frame_rate"], v0.get("pix_fmt", "yuv420p")
    ins, fc, ac, khong_mat, t = [], [], [], [], 0.0
    for i, p in enumerate(parts):
        d = dai(p)
        if p in vids:
            ins += ["-i", str(p)]
            fc.append(f"[{i}:v]fps={fr},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,"
                      f"setsar=1,format={pf},trim=duration={d:.3f}[v{i}]")   # giữ tỉ lệ (quay màn hình 1762×1080)
        else:
            ins += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", f"color=black:s={W}x{H}:r={fr}", "-i", str(p)]
            fc.append(f"[{i}:v]format={pf},setsar=1[v{i}]")
            khong_mat.append([round(t, 3), round(t + d, 3)])
        t += d
    # chỉ số input: phần tiếng-không-hình chiếm 2 ô (nền đen + tiếng) → đánh lại chỉ số
    idx, k, vmap, amap = 0, 0, [], []
    for p in parts:
        if p in vids:
            vmap.append(idx); amap.append(idx); idx += 1
        else:
            vmap.append(idx); amap.append(idx + 1); idx += 2
    fc = [f"[{vmap[i]}:v]" + x.split("]", 1)[1] for i, x in enumerate(fc)]
    for i, p in enumerate(parts):
        fc.append(f"[{amap[i]}:a:0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={dai(p):.3f}[a{i}]")
    n = len(parts)
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
    tags = [x for kk, o in (("color_transfer", "-color_trc"), ("color_primaries", "-color_primaries"),
                            ("color_space", "-colorspace")) if v0.get(kk) for x in (o, v0[kk])]
    base = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]"]
    nv = subprocess.run(base + ["-c:v", "hevc_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "14", "-b:v", "0", "-tag:v", "hvc1",
                                *tags, "-c:a", "pcm_s16le", str(out)], capture_output=True, text=True, encoding="utf-8",
                        errors="replace")
    if nv.returncode:
        chay(base + ["-c:v", "libx265", "-crf", "12", "-preset", "fast", "-tag:v", "hvc1", *tags, "-c:a", "pcm_s16le", out])
    print(json.dumps({"ra": str(out), "dai": round(t, 3), "khong_mat": khong_mat}, ensure_ascii=False))
    print(f"GHÉP OK → {out} ({n} phần, {t:.1f}s; không có mặt: {khong_mat or 'không'})")


if __name__ == "__main__":
    main()
