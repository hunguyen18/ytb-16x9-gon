"""colorkeep — GIỮ NGUYÊN MÀU GỐC cho mọi bước render của vtool-01 (chủ kênh chốt 2026-11-10).

Skill KHÔNG chỉnh màu (không LUT, không eq/curves, không làm mịn da). Màu bị lệch trước đây chỉ do pipeline:
  • OpenCV đọc video 8-bit → video HDR iPhone (HLG / Dolby Vision 10-bit, bt2020) bị bạc màu;
  • xuất H.264 8-bit KHÔNG gắn thẻ màu → trình phát đoán sai hệ màu.
Module này:
  info(video)              → hệ màu nguồn (HDR?, 10-bit?, primaries/trc/matrix/range, góc xoay)
  encoder(info, preview)   → tham số ffmpeg nén GIỮ hệ màu nguồn (HDR → HEVC 10-bit + thẻ HLG/PQ; SDR → H.264 + thẻ)
  raw_decode(...)/raw_in() → đọc/ghi khung thô đúng ma trận màu (10-bit → rgb48le, 8-bit → bgr24)
  burn_vf(info, chain)     → bọc bộ lọc vẽ chữ (ass) để chạy trên khung RGB đúng ma trận, ra đúng định dạng
  convert_ass(path, info)  → đổi mã màu chữ trong .ass (thiết kế cho SDR) sang HLG/PQ — trắng SDR = trắng tham chiếu HDR
  sdr_to_src_vf(info)      → chuyển footage SDR sang hệ màu HDR của video chính (chèn B-roll)
  rotate_vf(rot)           → xoay khung thô (bỏ qua cờ xoay của file) — 90 / 180 / 270
"""
import json
import math
import os
import re
import subprocess
import sys

HDR_TRC = {"arib-std-b67": "hlg", "smpte2084": "pq"}
REF_WHITE = 203.0          # nits — trắng tham chiếu (ITU-R BT.2408) cho chữ/đồ họa trên nền HDR


def info(video):
    j = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,pix_fmt,color_range,color_space,color_transfer,color_primaries"
         ":stream_side_data=rotation,side_data_type", "-of", "json", str(video)],
        capture_output=True, text=True, check=True).stdout)["streams"][0]
    pf = j.get("pix_fmt", "yuv420p")
    rot, dovi = 0, False
    for sd in j.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(round(float(sd["rotation"])))
        if "DOVI" in sd.get("side_data_type", ""):
            dovi = True
    trc = j.get("color_transfer") or "unknown"
    d = {
        "w": j["width"], "h": j["height"], "pix_fmt": pf,
        "deep": any(x in pf for x in ("10", "12", "16")),
        "trc": trc, "prim": j.get("color_primaries") or "unknown",
        "space": j.get("color_space") or "unknown", "range": j.get("color_range") or "tv",
        "rotation": rot,                     # góc trong display matrix (ffmpeg tự xoay khi giải mã)
        "dovi": dovi,                        # Dolby Vision (iPhone: profile 8.4 = nền HLG + metadata động RPU)
    }
    d["hdr"] = HDR_TRC.get(trc)              # "hlg" | "pq" | None
    if d["range"] not in ("tv", "pc"):
        d["range"] = "tv"
    return d


def matrix(i):
    """tên ma trận cho bộ lọc scale (in_/out_color_matrix)."""
    return "bt2020" if i["space"].startswith("bt2020") else ("bt601" if i["space"] in ("smpte170m", "bt470bg") else "bt709")


def tags(i):
    """thẻ màu gắn vào file ra = ĐÚNG như nguồn. Nguồn không có thẻ nào → cũng không gắn (trình phát hiểu y như
    file gốc; tự gắn bt709 có thể làm đổi màu trên vài trình phát)."""
    out = []
    for opt, val in (("-color_primaries", i["prim"]), ("-color_trc", i["trc"]), ("-colorspace", i["space"])):
        if val and val != "unknown":
            out += [opt, val]
    return out + ["-color_range", i["range"]]


def _ok(*args):
    return subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1", *args,
                           "-f", "null", "-"], capture_output=True).returncode == 0


_CACHE = {}


def encoder(i, preview=False, cpu=False, mac_vt=None):
    """→ (tên bộ nén, tham số ffmpeg gồm cả -pix_fmt và thẻ màu). Giữ độ sâu bit + hệ màu của nguồn."""
    cpu = cpu or bool(os.environ.get("HMT_CPU"))
    if i.get("dovi") and not preview:
        # Dolby Vision (iPhone): chỉ libx265 ghi lại được metadata RPU (ffmpeg chuyển theo từng khung, tự chỉnh khi
        # crop/scale). Bỏ RPU thì trình phát có Dolby Vision hiển thị KHÁC HẲN tông màu gốc → bắt buộc giữ.
        # Chậm hơn NVENC (CPU) — bản preview vẫn dùng NVENC.
        return "libx265+dolbyvision", ["-c:v", "libx265", "-preset", "fast", "-crf", "16",
                                       "-maxrate", "60M", "-bufsize", "120M", "-dolbyvision", "1",
                                       "-pix_fmt", "yuv420p10le", "-x265-params", "log-level=error",
                                       *tags(i), "-tag:v", "hvc1", "-strict", "unofficial"]
    if i["hdr"] or i["deep"]:
        key = ("hevc", cpu)
        if key not in _CACHE:
            if not cpu and _ok("-pix_fmt", "p010le", "-c:v", "hevc_nvenc", "-profile:v", "main10"):
                _CACHE[key] = "hevc_nvenc"
            elif not cpu and sys.platform == "darwin" and _ok("-pix_fmt", "p010le", "-c:v", "hevc_videotoolbox", "-profile:v", "main10"):
                _CACHE[key] = "hevc_videotoolbox"
            else:
                _CACHE[key] = "libx265"
        c = _CACHE[key]
        if c == "hevc_nvenc":
            q = ["-preset", "p4" if preview else "p6", "-profile:v", "main10", "-rc", "vbr",
                 "-cq", "24" if preview else "18", "-b:v", "0", "-pix_fmt", "p010le"]
        elif c == "hevc_videotoolbox":
            q = ["-profile:v", "main10", "-q:v", "55" if preview else "75", "-pix_fmt", "p010le"]
        else:
            q = ["-preset", "veryfast" if preview else "medium", "-crf", "24" if preview else "17",
                 "-pix_fmt", "yuv420p10le", "-x265-params", "log-level=error"]
        return c, ["-c:v", c, *q, *tags(i), "-tag:v", "hvc1"]
    key = ("h264", cpu)
    if key not in _CACHE:
        _CACHE[key] = "h264_nvenc" if not cpu and _ok("-c:v", "h264_nvenc") else None
    if _CACHE[key]:
        q = ["-preset", "p4" if preview else "p6", "-rc", "vbr", "-cq", "23" if preview else "17", "-b:v", "0"]
        return "h264_nvenc", ["-c:v", "h264_nvenc", *q, "-pix_fmt", "yuv420p", *tags(i)]
    vt = None if cpu or mac_vt is None else mac_vt(preview)
    if vt:
        return vt[1], [*vt, "-pix_fmt", "yuv420p", *tags(i)]
    q = ["-preset", "veryfast", "-crf", "23"] if preview else ["-preset", "slow", "-crf", "16"]
    return "libx264", ["-c:v", "libx264", *q, "-pix_fmt", "yuv420p", *tags(i)]


# ───────── khung thô (crop/scale bằng numpy/OpenCV mà KHÔNG đổi màu) ─────────
def raw_fmt(i):
    return ("rgb48le", 6) if (i["hdr"] or i["deep"]) else ("bgr24", 3)


def punch_vf(pf, i, fps, t0=0.0):
    """zoompan (hiệu ứng zoom punch) tạo khung MỚI → mất thẻ màu + metadata Dolby Vision từng khung. Với nguồn
    HDR/10-bit đổi sang perspective (giữ nguyên khung, chỉ phóng quanh tâm) — cùng đường cong zoom.
    t0: thời điểm của khung đầu tiên (snap 1 khung tại t)."""
    if not pf or not (i["hdr"] or i["deep"]):
        return pf
    m = re.search(r"zoompan=z='(.*?)':x=", pf)
    if not m:
        return pf
    Z = "(" + re.sub(r"\bit\b", f"(in/{fps:.4f}+{t0:.4f})", m.group(1)) + ")"
    xs, ys = f"W/2-W/2/{Z}", f"H/2-H/2/{Z}"
    xe, ye = f"W/2+W/2/{Z}", f"H/2+H/2/{Z}"
    return (f"perspective=x0='{xs}':y0='{ys}':x1='{xe}':y1='{ys}':x2='{xs}':y2='{ye}':x3='{xe}':y3='{ye}'"
            f":interpolation=cubic:eval=frame,")


def input_args(rot):
    """tham số đặt TRƯỚC -i. rot=None: để ffmpeg tự xoay theo cờ của file. Số độ: bỏ cờ xoay (không chép sang file
    ra) — khung được xoay bằng rotate_vf(rot)."""
    return [] if rot is None else ["-noautorotate", "-display_rotation", "0"]


def rotate_vf(rot):
    rot = int(rot) % 360
    return {90: "transpose=1", 180: "hflip,vflip", 270: "transpose=2"}.get(rot, "")


def raw_decode(video, i, rotate=None, extra_vf=""):
    """Popen giải mã ra khung thô đúng ma trận màu nguồn. rotate=None: theo cờ xoay của file (như trình phát);
    rotate=0/90/180/270: BỎ cờ xoay, xoay khung gốc đúng số độ đó (chiều kim đồng hồ)."""
    fmt, _ = raw_fmt(i)
    pre = [] if rotate is None else ["-noautorotate"]
    vf = ",".join(x for x in (rotate_vf(rotate) if rotate is not None else "",
                              f"scale=in_color_matrix={matrix(i)}:in_range={i['range']}:flags=accurate_rnd+full_chroma_int",
                              extra_vf, f"format={fmt}") if x)
    return subprocess.Popen(["ffmpeg", "-v", "error", *pre, "-i", str(video), "-an", "-vf", vf,
                             "-f", "rawvideo", "-pix_fmt", fmt, "-"], stdout=subprocess.PIPE)


def display_size(i, rotate=None):
    """kích thước khung sau khi xoay (theo cờ xoay của file hoặc theo rotate ép)."""
    r = i["rotation"] if rotate is None else int(rotate)
    return (i["h"], i["w"]) if abs(r) % 180 == 90 else (i["w"], i["h"])


def raw_in(i, w, h, fps):
    """tham số ffmpeg nhận khung thô từ stdin (đúng ma trận khi đổi về YUV)."""
    fmt, _ = raw_fmt(i)
    return ["-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-"]


def raw_out_vf(i):
    return f"scale=out_color_matrix={matrix(i)}:out_range={i['range']}:flags=accurate_rnd+full_chroma_int"


# ───────── vẽ chữ trên video HDR ─────────
def burn_vf(i, chain):
    """chain = chuỗi bộ lọc vẽ chữ (VD 'ass=o.ass:fontsdir=fonts'). HDR/10-bit: chạy trên RGB 10-bit đúng ma trận;
    SDR: giữ nguyên như cũ."""
    if not (i["hdr"] or i["deep"]):
        return chain
    m = matrix(i)
    return (f"scale=in_color_matrix={m}:in_range={i['range']},format=gbrp10le,{chain},"
            f"scale=out_color_matrix={m}:out_range={i['range']},format=p010le")


_M709_2020 = [[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]]


def _lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _hlg(L):        # L: ánh sáng tuyến tính, 1.0 = trắng SDR → tín hiệu HLG (trắng ≈ 0.75)
    E = max(L * REF_WHITE / 1000.0, 0) ** (1 / 1.2)          # bỏ OOTF (gamma hệ thống 1.2, màn 1000 nit)
    return math.sqrt(3 * E) if E <= 1 / 12 else 0.17883277 * math.log(12 * E - 0.28466892) + 0.55991073


def _pq(L):
    Y = max(L * REF_WHITE / 10000.0, 0)
    m1, m2, c1, c2, c3 = 0.1593017578125, 78.84375, 0.8359375, 18.8515625, 18.6875
    return ((c1 + c2 * Y ** m1) / (1 + c3 * Y ** m1)) ** m2


def sdr_rgb_to_src(r, g, b, i):
    """màu SDR (sRGB 0–255) → mã màu cùng cảm nhận trên video nguồn (HDR: đổi gam 709→2020 + HLG/PQ)."""
    if not i["hdr"]:
        return r, g, b
    l = [_lin(r), _lin(g), _lin(b)]
    if i["prim"] == "bt2020":
        l = [sum(_M709_2020[k][j] * l[j] for j in range(3)) for k in range(3)]
    f = _hlg if i["hdr"] == "hlg" else _pq
    return tuple(max(0, min(255, round(f(x) * 255))) for x in l)


def convert_ass(path, i):
    """đổi mọi mã màu &H..BBGGRR trong file .ass sang hệ màu nguồn (không đụng mã alpha &HAA&)."""
    if not i["hdr"]:
        return
    s = open(path, encoding="utf-8-sig").read()

    def rep(mm):
        h = mm.group(1); al = ""
        if len(h) == 8:
            al, h = h[:2], h[2:]
        b, g, r = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        R, G, B = sdr_rgb_to_src(r, g, b, i)
        return f"&H{al}{B:02X}{G:02X}{R:02X}"
    s = re.sub(r"(?<![0-9a-z]a)&H([0-9A-Fa-f]{8}|[0-9A-Fa-f]{6})(?=&|,)", rep, s)
    open(path, "w", encoding="utf-8").write(s)


def layer_lut(i):
    """bộ lọc lutrgb đổi lớp đồ họa RGBA (thiết kế SDR) sang mã HDR của nguồn — dùng khi ghép lớp chữ/minh họa."""
    if not i["hdr"]:
        return ""
    L = "if(lte(val/255\\,0.04045)\\,val/255/12.92\\,pow((val/255+0.055)/1.055\\,2.4))"
    if i["hdr"] == "hlg":
        E = f"pow({L}*{REF_WHITE / 1000.0}\\,{1 / 1.2:.5f})"
        X = f"255*if(lte({E}\\,0.0833333)\\,sqrt(3*{E})\\,0.17883277*log(12*{E}-0.28466892)+0.55991073)"
    else:
        Y = f"pow({L}*{REF_WHITE / 10000.0}\\,0.1593017578125)"
        X = f"255*pow((0.8359375+18.8515625*{Y})/(1+18.6875*{Y})\\,78.84375)"
    return f"lutrgb=r='{X}':g='{X}':b='{X}'"


def sdr_to_src_vf(foot, i):
    """footage (B-roll) → hệ màu video chính. Cùng loại (cả SDR / cả HDR cùng chuẩn) → không đổi gì."""
    if not i["hdr"] or foot["hdr"] == i["hdr"]:
        return ""
    if foot["hdr"]:        # HLG ↔ PQ: hiếm, để ffmpeg tự gắn thẻ
        return ""
    t = "arib-std-b67" if i["hdr"] == "hlg" else "smpte2084"
    return (f"zscale=tin=bt709:min=bt709:pin=bt709:rin=tv:t=linear:npl={REF_WHITE:.0f},format=gbrpf32le,"
            f"zscale=p=bt2020,zscale=t={t}:m=bt2020nc:r=tv:npl={REF_WHITE:.0f},format=yuv420p10le")


if __name__ == "__main__":
    for v in sys.argv[1:]:
        print(v, json.dumps(info(v)))
