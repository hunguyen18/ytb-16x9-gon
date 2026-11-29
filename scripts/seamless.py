"""seamless — GHÉP LIỀN MẠCH (chủ kênh chốt 2026-11-12, video KB1): mối nối nghe như 1 câu nói liền, không lộ vết cắt.

Thay cho bước dựng của cut_edit.py khi người dùng muốn "cắt khéo", video YouTube ngang, video quay màn hình (+ khung webcam),
hoặc khi chủ kênh chê "nghe/nhìn ra chỗ cắt". Giữ nguyên quy tắc màu (colorkeep).

Nguyên tắc:
  1. Đoạn LIỀN NHAU trong nguồn (khoảng lặng < 1.0s, không có tiếng khác ở giữa) → giữ nguyên, KHÔNG cắt.
  2. Khoảng nghỉ ở mối nối theo NGHĨA câu: hết câu 0.48s · dấu phẩy 0.28s · giữa câu 0.14s (đặt "kind" từng mối —
     whisper hầu như không chấm câu nên phải đọc lời quanh mối rồi đánh tay; `plan` in sẵn lời quanh từng mối).
  3. Khoảng nghỉ lấy từ CHÍNH khoảng lặng / tiếng hít hơi thật quanh câu; thiếu → lấp bằng TIẾNG PHÒNG thật (lấy từ
     khoảng lặng êm nhất của nguồn). Cả bài có 1 lớp tiếng phòng chạy liên tục → không bao giờ có im tuyệt đối.
  4. Mép tiếng fade 25ms (hết tiếng "tách").
  5. Khẩu hình (voice thu riêng): tiếng trễ d giây so với hình → hình lấy [A0+d, A1+d] (DỊCH cả đoạn, không giữ khung
     cuối — giữ khung làm mặt "khựng" ở mọi mối nối). Chỉ giữ khung khi trong phần đệm có cú zoom tự động / đổi cảnh
     (dò bằng độ lệch so với khung mép, bắt được cả zoom chậm).
  6. Tua nhanh CHỈ ở đoạn người dùng chấp nhận là "chờ Claude chạy" ("ff_after": true) → 2s. Còn lại nối thẳng.
  7. (Tùy chọn) --webcam x0,y0: hòa hình vùng webcam 6 khung ở mỗi mối nối (mặt chuyển mềm), phần màn hình cắt gọn.
     Làm trên YUV đúng định dạng nguồn (8/10-bit). Nguồn Dolby Vision → bỏ qua bước này (giải mã thô làm mất RPU).

<work>/keep.json:
  {"segments": [{"s": 12.20, "e": 13.01,          # mốc NGUỒN (giây) của đoạn giữ (đã qua review/QA)
                 "d": 0.15,                         # tùy chọn: tiếng trễ so với hình (khớp khẩu hình voice thu riêng)
                 "kind": "comma",                   # tùy chọn: loại mối nối NGAY SAU đoạn này: end | comma | mid
                 "ff_after": false,                 # tùy chọn: sau đoạn này là đoạn chờ Claude → tua nhanh 2s
                 "keep_to": 490.95,                 # tùy chọn: coi là "lời" tới mốc này (giữ tiếng cười, cái gật đầu…)
                 "mute": [[52.0, 56.1]],            # tùy chọn: GIỮ HÌNH nhưng tắt lời trong các quãng (giây nguồn) — VD lần nói vấp trùng lúc thao tác màn hình cần cho xem
                 "tail_max": 0.08,                  # tùy chọn: đuôi (khoảng nghỉ) lấy từ đoạn này tối đa bao nhiêu giây — phần còn lại lấy từ đầu đoạn sau (VD tay đưa lên mặt cuối đoạn, biến mất ở mối)
                 "cut": true,                       # tùy chọn: ÉP cắt khoảng lặng ngắn (< 1s) trước đoạn này (mặc định gộp liền)
                 "note": "…"}]}
Cần thêm trong <work>: envelope.npy + chunks.json (cut_edit analyze) và src_words.json (mốc chữ, dùng in lời quanh mối).

python seamless.py from-cut <work> [--min-seg 0.5]      # cut.json (đã duyệt) → keep.json (giữ ghi chú, thêm "kind" trống)
python seamless.py plan     <work> <video>               # bảng nhóm + khoảng nghỉ + LỜI QUANH TỪNG MỐI (để đánh "kind")
python seamless.py render   <work> <video> [--webcam 1440,770] [--preview] [-o seamless.mkv]
      → <work>/seamless.mkv (hình + tiếng phòng + lời) + seamless_timeline.json (mốc ra của từng mảnh, dùng cho QA)
"""
import argparse, json, subprocess, sys, wave
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
import colorkeep as ck

PAUSE = {"end": 0.48, "comma": 0.28, "mid": 0.14}
FF_DUR = 2.0
FADE = 0.025
MERGE_GAP = 1.0
DISSOLVE_N = 6


class Src:
    def __init__(self, work, video):
        self.work, self.video = Path(work), str(video)
        self.env = np.load(self.work / "envelope.npy")                 # dB, 100/s (cut_edit analyze)
        cj = json.loads((self.work / "chunks.json").read_text(encoding="utf-8"))
        self.thr = cj["threshold_db"]; self.speech = self.thr + 6
        wp = self.work / "src_words.json"
        self.words = json.loads(wp.read_text(encoding="utf-8"))["words"] if wp.exists() else []
        pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate,channels",
                                        "-of", "json", self.video], capture_output=True, text=True).stdout)["streams"]
        v = next(s for s in pr if s["codec_type"] == "video"); a = next((s for s in pr if s["codec_type"] == "audio"), {})
        n, d = v["r_frame_rate"].split("/"); self.fps = round(float(n) / float(d), 3)
        self.ch = int(a.get("channels", 1)) or 1
        self.sr = 48000
        self.ci = ck.info(self.video)

    def e(self, a, b):
        return self.env[max(0, int(a * 100)):max(int(a * 100) + 1, int(b * 100))]

    def core(self, s, e):
        on = np.where(self.e(s, e) > self.speech)[0]
        return (s, e) if len(on) == 0 else (s + on[0] / 100, s + (on[-1] + 1) / 100)

    def clean_before(self, t, maxlen):
        k, i0 = 0, int(t * 100)
        while k < maxlen * 100 and i0 - k - 1 >= 0 and self.env[i0 - k - 1] <= self.speech: k += 1
        return k / 100

    def clean_after(self, t, maxlen):
        k, i0 = 0, int(t * 100)
        while k < maxlen * 100 and i0 + k < len(self.env) and self.env[i0 + k] <= self.speech: k += 1
        return k / 100

    def text(self, a, b):
        return " ".join(x["w"] for x in self.words if a - 0.05 <= x["s"] < b)

    def auto_kind(self, t):
        w = [x for x in self.words if x["s"] < t - 0.05]
        last = w[-1]["w"].strip() if w else "."
        return "end" if last.endswith((".", "?", "!")) else ("comma" if last.endswith((",", ";", ":")) else "mid")

    def audio(self, a, b):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.3f}", "-t", f"{b - a:.3f}", "-i", self.video, "-vn",
                              "-ac", str(self.ch), "-ar", str(self.sr), "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, self.ch)
        n = int(round((b - a) * self.sr)); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
        f = min(int(FADE * self.sr), n // 2)
        if f: x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        return x

    def roomtone(self, sec):
        best = None
        for t in np.arange(1, len(self.env) / 100 - 2, 0.25):
            seg = self.e(t, t + 1.5)
            if len(seg) < 150 or seg.max() > self.thr or seg.min() < -95: continue      # bỏ im tuyệt đối (số 0)
            if best is None or seg.std() < best[0]: best = (seg.std(), t)
        if best is None: return np.zeros((int(sec * self.sr), self.ch), np.float32), None
        x = self.audio(best[1], best[1] + 1.5) * 1.0
        L, xf = len(x), int(0.2 * self.sr); n = int(sec * self.sr); out = np.zeros((n + L, self.ch), np.float32)
        win = np.ones(L, np.float32); win[:xf] = np.linspace(0, 1, xf); win[-xf:] = np.linspace(1, 0, xf)
        pos = 0
        while pos < n: out[pos:pos + L] += x * win[:, None]; pos += L - xf
        return out[:n], best[1]

    def jump(self, a, b, rev=False):
        """khung đầu tiên (rev: cuối cùng) mà màn hình đã lệch hẳn so với mép (zoom tự động / đổi cảnh, kể cả zoom chậm)"""
        if b - a < 2 / self.fps: return None
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", self.video,
                              "-vf", f"fps={self.fps},scale=220:136,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        f = np.frombuffer(raw, np.uint8).reshape(-1, 136, 220).astype(np.float32)
        if len(f) < 2: return None
        f[:, 97:, 180:] = 0                                      # bỏ góc webcam (mặt cử động ≠ đổi cảnh)
        d = np.abs(f - (f[-1] if rev else f[0])).mean((1, 2)); idx = np.where(d > 2.0)[0]
        if not len(idx): return None
        return a + (idx[-1] + 1) / self.fps if rev else a + idx[0] / self.fps


def groups_of(src, keep):
    G = []
    for k in keep:
        g = G[-1] if G else None
        if (g and not g["ff_after"] and not k.get("cut") and 0 <= k["s"] - g["e"] < MERGE_GAP
                and src.e(g["e"], k["s"]).max(initial=-99) <= src.speech + 3):
            g["e"] = k["e"]; g["n"] += 1
            g["mute"] = g.get("mute", []) + k.get("mute", [])
            for f in ("ff_after", "kind", "keep_to", "tail_max"):
                if f in k: g[f] = k[f]
        else:
            g = {"s": k["s"], "e": k["e"], "d": k.get("d", 0.0), "ff_after": k.get("ff_after", False), "n": 1,
                 "mute": list(k.get("mute", []))}
            for f in ("kind", "keep_to", "tail_max"):
                if k.get(f) is not None: g[f] = k[f]
            G.append(g)
    for g in G:
        g["cs"], g["ce"] = src.core(g["s"], g["e"])
        if g.get("keep_to"): g["ce"] = max(g["ce"], g["keep_to"])
    for i, g in enumerate(G):
        if i == 0: g["lead"] = min(0.25, src.clean_before(g["cs"], 0.25))
        if i == len(G) - 1:
            g["tail"] = min(0.55, src.clean_after(g["ce"], 0.55)); g["fill"] = 0.0; g["kind"] = "last"; continue
        nx = G[i + 1]
        if g["ff_after"]:
            g["tail"] = min(0.3, src.clean_after(g["ce"], 0.3)); nx["lead"] = min(0.3, src.clean_before(nx["cs"], 0.3))
            g["fill"] = 0.0; g["kind"] = "ff"; continue
        g["auto"] = not g.get("kind")
        kind = g.get("kind") or src.auto_kind(g["ce"]); g["kind"] = kind
        P = PAUSE[kind]
        tail = min(P * 0.45, src.clean_after(g["ce"], P), g.get("tail_max", 9.0))   # tail_max: cắt đuôi hình sớm (VD tay đưa lên ở cuối đoạn)
        lead = min(P - tail, src.clean_before(nx["cs"], 0.4))
        g["tail"], nx["lead"] = tail, lead
        g["fill"] = round(max(0.0, P - tail - lead), 3)
    return G


def load_keep(work):
    keep = json.loads((Path(work) / "keep.json").read_text(encoding="utf-8"))["segments"]
    for k in keep:
        if k.get("kind") == "": k.pop("kind")
    return keep


def cmd_from_cut(a):
    import cut_edit as ce
    ce.MIN_SEG = a.min_seg
    cut = ce.load_cut(Path(a.work) / "cut.json")
    segs, _ = ce.build_segments(cut)
    keep = [{"s": round(s["s"], 3), "e": round(s["e"], 3), "kind": ""} for s in segs]
    p = Path(a.work) / "keep.json"
    if p.exists() and not a.force:
        sys.exit(f"{p} đã có — thêm --force để ghi đè (keep.json thường đã được sửa tay sau QA)")
    p.write_text(json.dumps({"segments": keep}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(keep)} đoạn → {p}  (đánh 'kind' từng mối bằng `plan`; voice thu riêng → thêm 'd')")


def cmd_plan(a):
    src = Src(a.work, a.video); G = groups_of(src, load_keep(a.work))
    print("nhóm (đoạn liền nhau gộp lại) · lời · đệm trước/sau · lấp tiếng phòng · loại mối")
    for i, g in enumerate(G):
        tag = g["kind"] + ("  (tự đoán — xem lời bên dưới, sửa 'kind' nếu sai)" if g.get("auto") else "")
        print(f"{i:2d}. {g['s']:8.2f}-{g['e']:8.2f} ×{g['n']}  lời {g['cs']:.2f}-{g['ce']:.2f}  lead {g['lead']:.2f} "
              f"tail {g['tail']:.2f} fill {g['fill']:.2f}  [{tag}]")
    print("\nLỜI QUANH TỪNG MỐI (hết câu → end · dấu phẩy / câu nối tiếp → comma · giữa cụm từ → mid):")
    for i in range(len(G) - 1):
        g, n = G[i], G[i + 1]
        print(f"{i:2d} [{g['kind']:5s}] …{src.text(g['ce'] - 1.6, g['ce'])[-48:]:>48} ‖ {src.text(n['cs'], n['cs'] + 1.4)[:42]}")


def cmd_render(a):
    src = Src(a.work, a.video); G = groups_of(src, load_keep(a.work))
    work = Path(a.work); pd = work / "seamless_pieces"; pd.mkdir(exist_ok=True)
    for f in pd.glob("*"): f.unlink()
    codec, venc = ck.encoder(src.ci, preview=a.preview)
    fps = src.fps
    lst, tl, track, t = [], [], [], 0.0

    def enc(args, out):
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + args + ["-an", *venc, "-r", str(fps), str(out)], check=True)

    def add(kind, out, aud, info):
        nonlocal t
        nf = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                                 "stream=nb_read_packets", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip())
        vlen = nf / fps; n = int(round(vlen * src.sr))
        aud = np.pad(aud, ((0, max(0, n - len(aud))), (0, 0)))[:n]
        track.append(aud); lst.append(f"file '{out.as_posix()}'")
        tl.append({**info, "kind": kind, "out": round(t, 4), "len": round(vlen, 4), "frame0": int(round(t * fps))}); t += vlen

    k = 0
    for i, g in enumerate(G):
        A0, A1, d = g["cs"] - g["lead"], g["ce"] + g["tail"], g["d"]
        V0, V1 = A0 + d, A1 + d
        hj = src.jump(V0, g["cs"] + 0.1, rev=True)
        tj = None if g["ff_after"] else src.jump(g["ce"] - 0.1, V1)
        vs = hj if (hj and hj > V0) else V0
        ve = (tj - 1 / fps) if (tj and tj < V1) else V1
        vf = []
        if vs > V0: vf.append(f"tpad=start_mode=clone:start_duration={vs - V0:.3f}")
        if ve < V1: vf.append(f"tpad=stop_mode=clone:stop_duration={V1 - ve:.3f}")
        out = pd / f"p{k:03d}.mkv"; k += 1
        enc(["-ss", f"{vs:.3f}", "-t", f"{ve - vs:.3f}", "-i", src.video] + (["-vf", ",".join(vf)] if vf else [])
            + ["-t", f"{V1 - V0:.3f}"], out)
        aud = src.audio(A0, A1)
        for ma, mb in g.get("mute", []):            # tắt lời (giữ hình) — lớp tiếng phòng vẫn chạy bên dưới
            i0, i1 = max(0, int((ma - A0) * src.sr)), min(len(aud), int((mb - A0) * src.sr))
            if i1 > i0:
                f = min(int(0.025 * src.sr), (i1 - i0) // 2)
                env = np.zeros(i1 - i0, np.float32)
                if f: env[:f] = np.linspace(1, 0, f); env[len(env) - f:] = np.linspace(0, 1, f)
                aud[i0:i1] = aud[i0:i1] * env[:, None]
        add("seg", out, aud, {"s": g["s"], "e": g["e"], "A0": round(A0, 3), "A1": round(A1, 3), "d": d,
                                            "joint": g["kind"], "hold_head": round(vs - V0, 3), "hold_tail": round(V1 - ve, 3)})
        if g["fill"] > 0:
            out = pd / f"p{k:03d}.mkv"; k += 1
            enc(["-ss", f"{max(0, ve - 1 / fps):.3f}", "-i", src.video, "-frames:v", "1", "-vf",
                 f"tpad=stop_mode=clone:stop_duration={g['fill']:.3f}", "-t", f"{g['fill']:.3f}"], out)
            add("fill", out, np.zeros((int(g["fill"] * src.sr), src.ch), np.float32), {"dur": g["fill"]})
        if g["ff_after"] and i + 1 < len(G):
            nx = G[i + 1]; fa, fb = V1, nx["cs"] - nx["lead"] + nx["d"]
            out = pd / f"p{k:03d}.mkv"; k += 1
            enc(["-ss", f"{fa:.3f}", "-t", f"{fb - fa:.3f}", "-i", src.video, "-vf", f"setpts=PTS*{FF_DUR / (fb - fa):.6f}",
                 "-t", f"{FF_DUR}"], out)
            add("ff", out, np.zeros((int(FF_DUR * src.sr), src.ch), np.float32), {"s": fa, "e": fb})

    (pd / "list.txt").write_text("\n".join(lst), encoding="utf-8")
    vid = work / "seamless_video.mkv"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(pd / "list.txt"), "-c", "copy",
                    "-strict", "unofficial", str(vid)], check=True)
    voice = np.concatenate(track)
    bed, rt = src.roomtone(len(voice) / src.sr + 1)
    mix = np.clip(voice + bed[:len(voice)], -32768, 32767).astype(np.int16)
    wav = work / "seamless_audio.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(src.ch); wf.setsampwidth(2); wf.setframerate(src.sr); wf.writeframes(mix.tobytes())
    (work / "seamless_timeline.json").write_text(json.dumps(tl, indent=1, ensure_ascii=False), encoding="utf-8")
    out = work / (a.output or "seamless.mkv")
    joints = [p["frame0"] for p in tl[1:] if p["kind"] != "fill"]
    if a.webcam and not src.ci.get("dovi"):
        x0, y0 = (int(v) for v in a.webcam.split(",")[:2])
        dissolve(src, vid, wav, out, joints, x0, y0, venc)
    else:
        if a.webcam: print("! nguồn Dolby Vision → bỏ qua hòa hình webcam (giải mã thô sẽ mất metadata RPU)")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "pcm_s16le", "-strict", "unofficial", str(out)], check=True)
    n_ff = sum(p["kind"] == "ff" for p in tl); n_hold = sum(1 for p in tl if p.get("hold_head") or p.get("hold_tail"))
    print(f"→ {out}  {t:.2f}s · {len(G)} nhóm · {len(joints)} mối nối · {n_ff} tua nhanh · {n_hold} chỗ giữ khung (zoom/đổi cảnh)"
          f" · tiếng phòng lấy từ {rt if rt is None else f'{rt:.2f}s'} · {codec}")


def dissolve(src, vid, wav, out, joints, x0, y0, venc):
    """hòa vùng webcam (góc phải dưới từ x0,y0) DISSOLVE_N khung ở mỗi mối, trên YUV đúng định dạng nguồn"""
    i = src.ci; deep = i["deep"] or bool(i["hdr"])
    pf, dt, bps = ("yuv420p10le", np.uint16, 2) if deep else ("yuv420p", np.uint8, 1)
    w, h = (int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height", "-of", "csv=p=0", str(vid)], capture_output=True,
                                           text=True).stdout.strip().split(","))
    def mask(W, H, X, Y, fe):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        return np.clip((xx - X) / fe, 0, 1) * np.clip((yy - Y) / fe, 0, 1)
    MY, MC = mask(w, h, x0, y0, 40), mask(w // 2, h // 2, x0 // 2, y0 // 2, 20)
    ys, cs = w * h, (w // 2) * (h // 2); fsz = (ys + 2 * cs) * bps; js = set(joints)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(vid), "-f", "rawvideo", "-pix_fmt", pf, "-"], stdout=subprocess.PIPE)
    # luồng thô KHÔNG có thẻ màu → ffmpeg coi là bt601 rồi tự đổi sang thẻ bt709 của bộ nén = lệch Y ~1 mức
    # (bắt được 2026-11-12, video Gioi thieu instruction 2: bản ra tối hơn gốc). Gắn thẻ nguồn cho luồng vào.
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", pf, "-s", f"{w}x{h}", "-r", str(src.fps),
                            *ck.tags(i), "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", *venc, "-c:a", "pcm_s16le", str(out)],
                           stdin=subprocess.PIPE)
    prev = hold = None; k = n = 0
    while True:
        b = dec.stdout.read(fsz)
        if len(b) < fsz: break
        f = np.frombuffer(b, dt).astype(np.float32)
        if n in js and prev is not None: hold, k = prev, 0
        if hold is not None:
            a = (k + 1) / (DISSOLVE_N + 1)
            for (o, ln, M, W_, H_) in ((0, ys, MY, w, h), (ys, cs, MC, w // 2, h // 2), (ys + cs, cs, MC, w // 2, h // 2)):
                P, Q = f[o:o + ln].reshape(H_, W_), hold[o:o + ln].reshape(H_, W_)
                wgt = M * (1 - a); P[:] = P * (1 - wgt) + Q * wgt
            k += 1
            if k >= DISSOLVE_N: hold = None
        enc.stdin.write(np.clip(np.round(f), 0, 1023 if deep else 255).astype(dt).tobytes())
        if hold is None: prev = f
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"  hòa hình webcam {len(js)} mối nối ({n} khung)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("from-cut"); p.add_argument("work"); p.add_argument("--min-seg", type=float, default=0.5)
    p.add_argument("--force", action="store_true"); p.set_defaults(f=cmd_from_cut)
    p = sp.add_parser("plan"); p.add_argument("work"); p.add_argument("video"); p.set_defaults(f=cmd_plan)
    p = sp.add_parser("render"); p.add_argument("work"); p.add_argument("video")
    p.add_argument("--webcam", help="x0,y0 góc trên-trái vùng webcam (VD 1440,770 cho khung 1762x1080)")
    p.add_argument("--preview", action="store_true"); p.add_argument("-o", "--output"); p.set_defaults(f=cmd_render)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
