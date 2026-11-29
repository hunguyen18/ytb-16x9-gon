#!/usr/bin/env python3
r"""bai_thu — BỘ BÀI THỬ LỖI cho script cổng (chủ kênh chốt 16/11): video mẫu có LỖI BIẾT TRƯỚC (lấy từ bản v1 của video
"Mỗi tin nhắn gửi Claude gồm những thông tin gì", 15/11) → cong1.py / cong2.py / verify / kiem_trong PHẢI bắt đủ.
Sửa skill (script cổng, kiem_trong, verify, khoa) → chạy lại; bắt đủ mới dùng.

  python bai_thu.py [c1] [c2] [kho]      # mặc định chạy cả 3; ~12' (c1 nhận giọng 3 lần trên 3 phút video)
  python bai_thu.py c1 --dung-lai        # c1: dùng lại kết quả NGHE (isolate / repeats / large-v3) lần trước, đo lại phần còn lại

Bài thử nằm ở E:\Claude YTB\_bai_thu\ (file video là LIÊN KẾT CỨNG tới bản v1 — không tốn chỗ, xóa v1 vẫn còn).
File tạm: E:\Claude YTB\_bai_thu\_tam (bài thử tự dọn đầu mỗi lần chạy).

LỖI BIẾT TRƯỚC (soát v1 lần 1–2 đã xác nhận bằng tai / số đo):
  c1 (bản cắt v1 TRƯỚC soát 1, 186,3 s):
    TC-00 hình lệch tiếng tới +97 ms (cut_edit làm tròn khung)        → phải có dòng "!! TC-00"
    TC-06 −16,8 LUFS trên bản chuẩn âm / tiếng mono                     → "!! TC-06"
    TC-01 nói lại / lặp: 1:52.2, 2:00.6, 2:33.8, 2:37.7, 2:48.3          → mỗi mốc có dòng TC-01 (!!/?) trong ±1,5 s
    TC-02 ngừng 0,62 s @3:01.94 → "!!"; ngắt giữa câu 0:43.91, 1:01.69, 1:47.94, 1:49.58, 2:41.21 → dòng TC-02 (!!/?) ±0,6 s
  c2 (minh họa v1 + final v1 bị đổi tiếng):
    TC-17 màn hình trống b06, b14, b15, b19 (kiem_trong)                 → "!! TC-17 … b06 TRỐNG" …
    TC-18 NEWS b04 đứng 10 s > 6 s (verify)                              → "!! TC-18 b04 [NEWS] … > 6s"
    TC-19 tiếng final bị chuẩn âm lại (volume 0,9)                       → "!! TC-19 TIẾNG FINAL KHÁC"
  kho: cảnh dùng 3 khối kho + 1 khối mới (75 % > 50 %)                   → verify "!! khối từ kho chiếm"
  thu_tu (17/11 — soát trước, render sau): khoa.py tao chặn bản xem thử · chot4k.py chặn khi cổng 1 chưa completed ·
    render_all.mjs chặn khi gói chưa khóa · agent edit chỉ render bản xem thử · dieu_phoi.py từ chối sai mốc + lời giao cổng
    không có trường nhận định · agent loại riêng (tools, maxTurns) · SKILL.md gọi đúng subagent_type
  chang_a (18/11 — bước 5, CHỈ ĐỀ XUẤT): `chang_a.py de_xuat` trên chữ large-v3 + đường bao của v3 (12', nhiều nói lại),
    chấm với cut.json v3 đã qua cổng: BẮT BUỘC 0 chỗ MẤT Ý + phủ ≥ 97 % chữ tham chiếu (đề xuất không bao giờ làm mất lời);
    số lần GIỮ NHẦM lần nói lại (TC-01): > 0 nghĩa là chưa được bật chế độ script quyết; > 13 (mức sau 5c) = LÙI → lỗi.
    dấu câu theo nguồn (dau_cau.py, 5b): kịch bản thắng large-v3 · kịch bản ↔ âm học ngược → "?".
  buoc4 (18/11 — rút thời gian): đo cổng 1 ĐÚNG 1 LẦN do script (do_xong; "!!" → về edit, không tính lần cổng; đã đo cùng
    mã băm → dùng lại; bản cắt đổi → từ chối, đo lại) · lời giao cổng 1 có "Số đo:" và KHÔNG có kết luận edit · agent edit /
    soát không còn được bảo tự chạy cong1.py · chot4k --may chặn khi chưa có số đo · GĐ2 = agent minh họa MỚI + file bàn giao ·
    đệm nhận giọng (dem_whisper): cùng tiếng + cùng tham số → model chỉ chạy 1 lần
  chang_c (18/11 — 5a, trong thu_tu): dieu_phoi chang_c / chang_c.py từ chối khi gói chưa khóa · 4K chặn khi chưa có
    sua_nhap.json NHÁP OK · lời giao ytbg-sua-canh đúng mẫu (nháp / sửa 4K --canh) · xong → sau_mh2 · frontmatter MỌI agent (yaml)
  cong_cu (18/11 — 4 lỗi công cụ A/B IMG_0166): retext giữ sao lưu + bỏ chữ ảo · voice export chỉ lấy cut_16x9.mp4 ·
    sm_overlay khung (khung từ final, không phủ lại) · log_buoc.py giờ thật có múi
  mau_final (26/11 — Memory): assemble build --nen bản cắt → final ĐÚNG thẻ màu + dải bản cắt (smpte170m/pc), khung
    FACE không lệch mức sáng (face.mp4 bt709 đổi ma trận) · chang_c truyền --nen
  lat_cay (26/11 — Memory, luật chủ kênh): chậu cây PHẢI nguồn → lật, TRÁI → không lật, không rõ → CẦN HỎI (ảnh mẫu
    references/mau_chau_cay) · lời giao edit ghi đúng "mirror" · sau_edit từ chối cut.json lệch · cổng 1 TC-10: cây bên PHẢI bản cắt → !!
  mat_de (26/11 — Memory, luật cứng): khung NEWS kiểu cũ x 416–1917 với ô mặt góc dưới PHẢI → khuôn tự co sang trái (kiem_de
    sạch); vẽ ngoài <Stage> đè ô mặt → !! MAT; khuôn không co → verify + kiem_de !! MAT; cong2 MAT → !! TC-17
  news_vung (25/11, trong thu_tu): ký hiệu NEWS << >> — .txt có mốc [m:ss.s] + << mở giữa câu trong // không link (mẫu
    "Giới thiệu chỉ dẫn cá nhân Instruction") ra đúng FACE/2D/NEWS/SCREEN · docx vùng 2 đoạn + link sau >> · link sau câu
    (cách cũ) vẫn chạy · lỗi lồng / chưa đóng → !! · gioi 1 đoạn NEWS liền có cau_moc · news_can_nguon.json · soat bắt
    vùng dựng khác / vùng > 6 s chỉ 1 câu gạch
CHI PHÍ (17/11): mỗi bài ghi thời gian + số dòng !! / ? + số ảnh phải xem + số mốc phải nghe → _bai_thu\\chi_phi.jsonl
(so trước / sau mỗi lần sửa skill; "?" và ảnh tăng = agent soát tốn token hơn).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

S = Path(__file__).resolve().parent
SK = S.parent
PY = sys.executable
ROOT = Path(r"E:\Claude YTB\_bai_thu")
TAM = ROOT / "_tam_gon"   # skill gọn: thư mục tạm riêng
V1 = Path(r"E:\Claude YTB\09.11 - 15.11\Mỗi tin nhắn gửi Claude gồm những thông tin gì")
SRC = Path(r"C:\Users\AD\OneDrive\youtube video 1\cơ che input message.MOV")

C1_TC01 = [112.2, 120.6, 153.8, 157.7, 168.3]
C1_TC02_BIG = [181.94]
C1_TC02 = [43.91, 61.69, 107.94, 109.58, 161.21]


def hard(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        os.link(src, dst)


def env():
    e = dict(os.environ, PYTHONIOENCODING="utf-8", YTB_BAI_THU="1")
    TAM.mkdir(parents=True, exist_ok=True)
    e["TMP"] = e["TEMP"] = str(TAM)
    return e


def times(lines, tc):
    out = []
    for l in lines:
        if f" {tc} " in l and (l.startswith("!!") or l.startswith("? ")):
            for m in re.finditer(r"@(\d+):(\d+\.\d+)", l):
                out.append((l[:2], int(m[1]) * 60 + float(m[2])))
    return out


def c1(reuse):
    W = ROOT / "c1_v1" / "_work"
    if not (W / "segments.json").exists():
        W.mkdir(parents=True, exist_ok=True)
        hard(V1 / "_work" / "cut_16x9_truoc_soat1.mp4", W / "cut_16x9_enh.mp4")
        shutil.copy2(V1 / "_work" / "cut_truoc_soat1.json", W / "cut.json")
        for f in ("src_words.json", "chunks.json", "envelope.npy", "med_words.json", "face.json", "src_vpts.npy", "plan.json"):
            shutil.copy2(V1 / "_work" / f, W / f)
        shutil.copy2(V1 / "_work" / "anim" / "face_crop.json", W / "face_crop.json")
        subprocess.run([PY, S / "cut_edit.py", "render", SRC, W / "cut.json", "-o", W, "--preview", "--audio-only"], env=env(), check=True)
        shutil.copy2(W / "words.json", W / "words_final.json")
    tam = TAM / "c1"
    rep = tam / "cong1_bao_cao.md"
    subprocess.run([PY, S / "cong1.py", W, SRC, "--tam", tam] + (["--bo-nhan-giong"] if reuse else []), env=env(),
                   stdout=subprocess.DEVNULL)
    L = rep.read_text(encoding="utf-8").splitlines()
    miss = []
    if not any(l.startswith("!! TC-00") for l in L):
        miss.append("TC-00 hình lệch tiếng (+97 ms) KHÔNG bị bắt")
    if not any(l.startswith("!! TC-06") for l in L):
        miss.append("TC-06 âm lượng / mono KHÔNG bị bắt")
    t1 = times(L, "TC-01")
    for t in C1_TC01:
        if not any(abs(x - t) <= 1.5 for _, x in t1):
            miss.append(f"TC-01 lặp @{t // 60:.0f}:{t % 60:05.2f} KHÔNG bị đánh dấu")
    t2 = times(L, "TC-02")
    for t in C1_TC02_BIG:
        if not any(m == "!!" and abs(x - t) <= 0.6 for m, x in t2):
            miss.append(f"TC-02 ngừng 0,62 s @{t // 60:.0f}:{t % 60:05.2f} KHÔNG có '!!'")
    for t in C1_TC02:
        if not any(abs(x - t) <= 0.6 for _, x in t2):
            miss.append(f"TC-02 ngắt giữa câu @{t // 60:.0f}:{t % 60:05.2f} KHÔNG bị đánh dấu")
    return miss, rep


def anim_copy(src_anim, P):
    """chép project anim (src + beats + package) — node_modules nối tới khuôn của skill; verify/timing/kho lấy bản MỚI."""
    if P.exists():
        shutil.rmtree(P)
    shutil.copytree(src_anim / "src", P / "src")
    for f in ("beats.json", "package.json", "tsconfig.json"):
        shutil.copy2(src_anim / f, P / f)
    shutil.copy2(SK / "remotion" / "khuon" / "package.json", P / "package.json")
    shutil.copy2(SK / "remotion" / "khuon" / "src" / "verify.ts", P / "src" / "verify.ts")
    shutil.copy2(SK / "remotion" / "khuon" / "src" / "lib" / "timing.ts", P / "src" / "lib" / "timing.ts")
    shutil.copy2(SK / "remotion" / "khuon" / "src" / "lib" / "khung_an_toan.ts", P / "src" / "lib" / "khung_an_toan.ts")  # verify.ts import (26/11)
    if (P / "src" / "kho").exists():
        shutil.rmtree(P / "src" / "kho")
    shutil.copytree(SK / "remotion" / "khuon" / "src" / "kho", P / "src" / "kho")
    subprocess.run(["cmd", "/c", "mklink", "/J", str(P / "node_modules"), str(SK / "remotion" / "khuon" / "node_modules")],
                   check=True, capture_output=True)


def c2():
    O = ROOT / "09.11 - 15.11" / "c2_v1"           # tên tuần giả để TC-15 kiểm được
    W = O / "_work"
    W.mkdir(parents=True, exist_ok=True)
    for f in ("cut_16x9_enh.mp4", "words_final.json", "segments.json", "cut.json"):
        (hard if f.endswith(".mp4") else shutil.copy2)(V1 / "_work" / f, W / f)
    hard(V1 / "_work" / "anim" / "face.mp4", W / "face.mp4")
    for f in ("face_crop.json", "slot.json"):
        shutil.copy2(V1 / "_work" / "anim" / f, W / f)
    hard(next(V1.glob("*_voice.wav")), O / "c2_v1_voice.wav")
    if not (W / "khoa.json").exists():
        subprocess.run([PY, S / "khoa.py", "tao", W], env=env(), check=True, capture_output=True)
    P = W / "anim"
    if (P / "node_modules").exists():
        os.rmdir(P / "node_modules")             # gỡ liên kết (junction) trước khi xóa thư mục
    anim_copy(V1 / "_work" / "anim", P)
    (P / "out").mkdir(exist_ok=True)
    for c in (V1 / "_work" / "anim" / "out").glob("b*_slot.mp4"):
        hard(c, P / "out" / c.name)
    F = O / "c2_v1_16x9_final.mp4"
    if not F.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(next(V1.glob("*_16x9_final.mp4"))), "-c:v", "copy", "-af", "volume=0.9",
                        "-c:a", "aac", "-b:a", "256k", str(F)], check=True)
    tam = TAM / "c2"
    subprocess.run([PY, S / "cong2.py", W, F, "--tam", tam, "--bo-news"], env=env(), stdout=subprocess.DEVNULL)
    L = (tam / "cong2_bao_cao.md").read_text(encoding="utf-8").splitlines()
    miss = []
    for b in ("b06", "b14", "b15", "b19"):
        if not any(l.startswith("!! TC-17") and f"{b} TRỐNG" in l for l in L):
            miss.append(f"TC-17 màn hình trống {b} KHÔNG bị bắt")
    if not any(l.startswith("!! TC-18") and "b04" in l and "> 6s" in l for l in L):
        miss.append("TC-18 NEWS b04 > 6 s KHÔNG bị bắt")
    if not any(l.startswith("!! TC-19") and "TIẾNG FINAL KHÁC" in l for l in L):
        miss.append("TC-19 tiếng final bị đổi KHÔNG bị bắt")
    return miss, tam / "cong2_bao_cao.md"


def kho():
    P = ROOT / "kho" / "anim"
    if (P / "node_modules").exists():
        os.rmdir(P / "node_modules")
    anim_copy(V1 / "_work" / "anim", P)
    for f in (P / "src" / "scenes").glob("*.tsx"):
        f.unlink()
    for f in (P / "src" / "components").glob("*.tsx"):          # bỏ khối riêng của v1 → chỉ còn khuôn
        if f.name not in ("NewsCard.tsx", "Stage.tsx", "Transition.tsx", "brand.tsx", "depth.tsx", "kit.tsx"):
            f.unlink()
    (P / "src" / "scenes" / "Thu.tsx").write_text('''import React from "react";
import { Paper, Stick, Win } from "../kho";
const Moi: React.FC = () => <div />;
export const B02Thu: React.FC = () => (<div><Paper x={0} y={0} w={10} h={10} /><Win x={0} y={0} w={9} h={9} /><svg><Stick x={0} y={0} /></svg><Moi /></div>);
''', encoding="utf-8")
    root = (P / "src" / "Root.tsx").read_text(encoding="utf-8")
    root = re.sub(r'import \{[^}]*\} from "\./scenes/[^"]+";\n', "", root)
    root = re.sub(r"const SCENES[^=]*=\s*\[[\s\S]*?\n\];", 'const SCENES: { id: string; beat: string; component: React.FC }[] = [\n'
                  '  { id: "B02Thu", beat: "b02", component: B02Thu },\n];', root)
    (P / "src" / "Root.tsx").write_text('import { B02Thu } from "./scenes/Thu";\n' + root, encoding="utf-8")
    r = subprocess.run("npm run verify", cwd=P, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = r.stdout + r.stderr
    ok = "!! khối từ kho chiếm" in out and "3 khối kho" in out
    return ([] if ok else ["kho > 50 % KHÔNG bị bắt — verify in: " + " | ".join(l for l in out.splitlines() if "kho" in l)]), P


def thu_tu():
    """17/11 — SOÁT TRƯỚC, RENDER SAU: không bước render 4K nào chạy được trước khi cổng tương ứng đạt."""
    W = ROOT / "thu_tu" / "_work"
    if W.parent.exists():
        shutil.rmtree(W.parent)
    W.mkdir(parents=True)
    for n in ("cut_16x9_enh.mp4", "words_final.json", "segments.json", "cut.json", "face.mp4", "face_crop.json", "slot.json"):
        (W / n).write_text("{}", encoding="utf-8")
    (W.parent / "x_voice.wav").write_text("", encoding="utf-8")
    (W / "xem_thu.txt").write_text("bản xem thử", encoding="utf-8")
    (W / "kiem-duyet.json").write_text(json.dumps({"lich_su": [{"cong": 1, "soat": 1, "ket_qua": "lỗi (2)"}]}), encoding="utf-8")
    miss = []
    r = subprocess.run([PY, S / "khoa.py", "tao", W], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env())
    if r.returncode == 0 or "XEM THỬ" not in (r.stdout + r.stderr):
        miss.append("khoa.py tao KHÔNG chặn khi bản cắt còn là bản xem thử")
    r = subprocess.run([PY, S / "chot4k.py", W, SRC], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env())
    if r.returncode == 0 or "cổng 1 chưa completed" not in (r.stdout + r.stderr):
        miss.append("chot4k.py KHÔNG chặn khi cổng 1 chưa completed")
    ra = (SK / "remotion" / "khuon" / "render_all.mjs").read_text(encoding="utf-8")
    if "da_khoa.txt" not in ra or "process.exit(2)" not in ra:
        miss.append("render_all.mjs không còn chặn render khi gói chưa khóa (_cut/da_khoa.txt)")
    ae = (SK / "agents" / "ytbg-edit.md").read_text(encoding="utf-8")
    if "--xem-thu" not in ae or "KHÔNG render 4K" not in ae:
        miss.append("agents/ytbg-edit.md không còn bắt agent edit chỉ render bản xem thử")
    miss += dieu_phoi_thu(W)
    miss += chot2_thu()
    miss += sua_sub_thu()
    miss += kich_ban_sau_thu()
    miss += news_vung_thu()
    # 25/11: KHÔNG giữ backup video cũ (voice.py mux thay thẳng bản giao)
    if "_backup" in (S / "voice.py").read_text(encoding="utf-8") or "backup_vN" in (SK / "references" / "ghep-lien-mach.md").read_text(encoding="utf-8"):
        miss.append("skill còn lưu backup video cũ (voice.py _vN_backup / ghep-lien-mach backup_vN)")
    return miss, W


def news_vung_thu():
    """25/11 — ký hiệu NEWS riêng `<< … >>` (mẫu thật "Giới thiệu chỉ dẫn cá nhân Instruction"): .txt có mốc [m:ss.s], phần
    đầu / phần hỏi cuối, `<<` mở GIỮA câu trong `//`, đóng `>>` KHÔNG link → FACE / 2D / NEWS (1 vùng 3 câu, chưa link) / SCREEN;
    .docx: vùng nhiều đoạn + link ngay sau `>>`; cách cũ (link sau câu) vẫn chạy; lỗi ký hiệu → `!!`; gioi = 1 đoạn NEWS liền
    có cau_moc; dieu_phoi kich_ban --file ghi news_can_nguon.json; soat bắt vùng bị dựng khác / vùng > 6 s chỉ 1 câu gạch."""
    miss = []
    O = ROOT / "news_vung" / "Kq"; W = O / "_work"
    if O.parent.exists():
        shutil.rmtree(O.parent)
    W.mkdir(parents=True)
    for n in ("t", "d"):
        (O / n / "_work").mkdir(parents=True)
    kbp = lambda *a: subprocess.run([PY, S / "kich_ban.py", *map(str, a)], capture_output=True, text=True, encoding="utf-8",
                                    errors="replace", env=env())
    loi = ["Và cuối cùng là hai phần đặc biệt mà mình nghĩ sẽ tạo ra sự khác biệt.",
           "Đầu tiên đó là chỉ dẫn cá nhân, hay gọi là Instruction,",
           "là một tính năng mà Anthropic cung cấp để tối ưu trải nghiệm cá nhân của bạn khi bạn làm việc với Claude.",
           "Cho phép bạn đưa ra các chỉ thị giúp Claude hiểu rõ hơn và đáp ứng đúng nhu cầu làm việc của chính bạn.",
           "Claude sẽ cân nhắc các chỉ thị này mỗi khi đưa ra phản hồi.",
           "Và điều đặc biệt là các thiết lập này cũng sẽ áp dụng cho toàn bộ tài khoản của bạn.",
           "Tất cả những gì bạn cần làm là nhấp vào phần tài khoản của bạn ở góc dưới bên trái."]
    txt = O / "kich_ban_tu_ban_cat.txt"
    txt.write_text("KỊCH BẢN TỪ BẢN CẮT — mẫu\nCách đề xuất: không bọc = FACE · // ... \\\\ = 2D · [[ ... ]] = SCREEN · (( ... )) = 3D\n\n"
                   f"[0:00.0] {loi[0]}\n\n[0:04.8] //{loi[1]} <<{loi[2]}\n\n[0:12.5] {loi[3]}\n\n[0:17.6] {loi[4]}>> {{ thẻ cài đặt }}\n\n"
                   f"[0:20.4] {loi[5]}\\\\\n\n[0:26.7] [[{loi[6]}]]\n\n--- CẦN ANH XÁC NHẬN ---\n1. 0:32.4 \"Claude\" // nghe không rõ\n",
                   encoding="utf-8")
    r = kbp("doc", txt, O)
    kb = json.loads((W / "kich_ban.json").read_text(encoding="utf-8")) if (W / "kich_ban.json").exists() else {"cau": [], "loi": []}
    nhan = [(c["loai"], "N" if c.get("news") else "", c.get("vung")) for c in kb["cau"]]
    muon = [("FACE", "", None), ("2D", "", None), ("2D", "N", 1), ("2D", "N", 1), ("2D", "N", 1), ("2D", "", None), ("SCREEN", "", None)]
    if r.returncode or nhan != muon or kb["loi"]:
        miss.append(f"<< >> trong // (txt có mốc, mở giữa câu, không link) đọc sai: {nhan} {kb['loi']} {r.stdout[-200:]}")
    elif any(c["news"] != "?" for c in kb["cau"] if c.get("vung")) or kb["cau"][4].get("y") != "thẻ cài đặt":
        miss.append("vùng << >> không link phải có news '?' (ytbg-news tìm) + { ý hình } vào trường y")
    if any("[0:" in c["text"] or "XÁC NHẬN" in c["text"] or "Cách đề xuất" in c["text"] for c in kb["cau"]):
        miss.append("kich_ban doc .txt không bỏ mốc [m:ss.s] / phần đầu / phần hỏi cuối")
    # cách cũ + lỗi ký hiệu
    for body, muon_loi, ten in (("// Câu một có số 42. https://a.com/x Câu hai thôi. \\\\", False, "link sau câu (cách cũ)"),
                                ("// Câu một <<câu hai. \\\\ Câu ba.>>", True, "đóng \\\\ khi << chưa đóng"),
                                ("Câu một <<câu hai.", True, "<< chưa đóng"), ("Câu một.>>", True, ">> chưa mở")):
        f = O / "t.txt"; f.write_text(body, encoding="utf-8")
        r = kbp("doc", f, O / "t")
        k = json.loads((O / "t" / "_work" / "kich_ban.json").read_text(encoding="utf-8")) if r.returncode in (0, 1) else {"loi": [], "cau": []}
        if bool(k["loi"]) != muon_loi:
            miss.append(f"kich_ban doc {ten}: {'không báo !!' if muon_loi else 'báo lỗi nhầm ' + str(k['loi'])}")
        if ten.startswith("link") and [c.get("news") for c in k["cau"]] != ["https://a.com/x", None]:
            miss.append("cách cũ (link ngay sau câu) không còn chạy: " + str([c.get("news") for c in k["cau"]]))
    # docx: vùng qua 2 đoạn, link ngay sau >> (đoạn kế)
    import zipfile
    dx = O / "kb.docx"
    import html as _h
    pp = "".join(f"<w:p><w:r><w:t xml:space=\"preserve\">{_h.escape(t)}</w:t></w:r></w:p>" for t in
                 ("[[Mở cài đặt. <<Claude ghi nhớ chỉ dẫn.", "Áp dụng mọi cuộc trò chuyện.>>", "https://anthropic.com/news/x",
                  "Bấm lưu.]]"))
    with zipfile.ZipFile(dx, "w") as z:
        z.writestr("word/document.xml", f"<w:document><w:body>{pp}</w:body></w:document>")
    r = kbp("doc", dx, O / "d")
    k = json.loads((O / "d" / "_work" / "kich_ban.json").read_text(encoding="utf-8")) if (O / "d" / "_work" / "kich_ban.json").exists() else {"cau": []}
    if [(c["loai"], c.get("news")) for c in k["cau"]] != [("SCREEN", None), ("SCREEN", "https://anthropic.com/news/x"),
                                                            ("SCREEN", "https://anthropic.com/news/x"), ("SCREEN", None)]:
        miss.append("docx: vùng << >> 2 đoạn + link ngay sau >> đọc sai: " + str([(c["loai"], c.get("news")) for c in k["cau"]]))
    # gioi + dieu_phoi kich_ban --file: 1 đoạn NEWS liền có cau_moc, news_can_nguon.json
    ws, t = [], 0.0
    for c in loi:
        for w in c.split():
            ws.append({"w": w, "s": round(t, 2), "e": round(t + 0.28, 2)}); t += 0.3
        t += 0.4
    (W / "words_final.json").write_text(json.dumps({"words": ws}, ensure_ascii=False), encoding="utf-8")
    for n in ("cut_16x9_enh.mp4", "face.mp4"):
        (W / n).write_bytes(b"")
    for n in ("face_crop.json", "slot.json"):
        (W / n).write_text("{}", encoding="utf-8")
    (W / "dieu_phoi.json").write_text(json.dumps({"video": str(SRC), "loai": "A", "tmp": str(TAM), "export": "export TMP=x",
                                                  "cho_kich_ban": True, "bat_dau": "2026-11-25T00:00:00+07:00"}), encoding="utf-8")
    (W / "kiem-duyet.json").write_text(json.dumps({"lich_su": [{"cong": 1, "soat": 1, "ket_qua": "completed"}]}), encoding="utf-8")
    r = subprocess.run([PY, S / "dieu_phoi.py", "kich_ban", W, "--file", txt], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env())
    runs = json.loads((W / "doan_kich_ban.json").read_text(encoding="utf-8")) if (W / "doan_kich_ban.json").exists() else []
    vr = [x for x in runs if x.get("vung")]
    if r.returncode or len(vr) != 1 or len(vr[0]["cau_moc"]) != 3 or not vr[0].get("can_nguon") or vr[0]["loai"] != "2D":
        miss.append("dieu_phoi kich_ban --file: vùng << >> không thành 1 đoạn NEWS liền 3 câu (can_nguon): "
                    + str([(x["loai"], x.get("vung"), len(x.get("cau_moc", []))) for x in runs]) + (r.stdout + r.stderr)[-300:])
    nc = json.loads((W / "news_can_nguon.json").read_text(encoding="utf-8")) if (W / "news_can_nguon.json").exists() else []
    if len(nc) != 1 or len(nc[0].get("cau_moc", [])) != 3:
        miss.append("vùng << >> không link không được ghi vào news_can_nguon.json (ytbg-news)")
    if "GIAI ĐOẠN 1" not in r.stdout or "<< >>" not in r.stdout:
        miss.append("lời giao GĐ1 không nhắc vùng << >> (1 beat NEWS suốt vùng)")
    # soat: vùng dựng 2D / vùng > 6 s chỉ 1 câu gạch → !!; đúng → sạch
    if vr:
        v = vr[0]

        def soat(beats):
            (W / "anim").mkdir(exist_ok=True)
            bb = [{"id": f"r{i}", "label": "FACE" if x["loai"] == "FACE" else "ANIM", "kieu": x["loai"],
                   "start_cut": x["s"], "end_cut": x["e"]} for i, x in enumerate(runs) if not x.get("vung")] + beats
            (W / "anim" / "beats.json").write_text(json.dumps(bb), encoding="utf-8")
            return kbp("soat", W)
        if "dựng khác" not in soat([{"id": "b01", "label": "ANIM", "kieu": "2D", "start_cut": v["s"], "end_cut": v["e"]}]).stdout:
            miss.append("kich_ban soat KHÔNG bắt vùng << >> bị dựng 2D")
        nb = {"id": "b01", "label": "ANIM", "kind": "news", "vung": True, "start_cut": v["s"], "end_cut": v["e"]}
        if "anchors" not in soat([{**nb, "anchors": ["là một", "tính năng"]}]).stdout:
            miss.append("kich_ban soat KHÔNG bắt vùng << >> > 6 s chỉ 1 câu gạch")
        r = soat([{**nb, "anchors": ["là một", "tính năng", "Cho phép", "Claude sẽ"]}])
        if "!!" in r.stdout:
            miss.append("kich_ban soat báo lỗi nhầm vùng << >> dựng đúng: " + r.stdout[-200:])
    # verify.ts / NewsCard / chup_bai: vùng không áp 6 s, nhiều câu gạch
    vt = (SK / "remotion" / "khuon" / "src" / "verify.ts").read_text(encoding="utf-8")
    ncd = (SK / "remotion" / "khuon" / "src" / "components" / "NewsCard.tsx").read_text(encoding="utf-8")
    cb = (S / "chup_bai.py").read_text(encoding="utf-8")
    if "x.vung" not in vt or "d.gach" not in ncd or '"gach"' not in cb:
        miss.append("verify.ts / NewsCard.tsx / chup_bai.py chưa xử lý vùng << >> (bỏ 6 s, nhiều câu gạch)")
    return miss


def kich_ban_sau_thu():
    """20/11 (IMG_0092) — video nói KHÔNG kịch bản: chủ kênh duyệt bản cắt rồi mới chỉ định. `kich_ban --toan-bo 2D` phải
    ra kich_ban.json toàn 2D + lời giao GĐ1; `--cho-kich-ban` → sau_edit KHÔNG giao GĐ1; `gop_y` ghi nguyên văn + lời giao
    sửa cắt, từ chối khi gói khóa; `o_mat` từ chối khi gói khóa; o_mat.py ưu tiên slot_rieng.json; FACE_ZONE tính từ slot."""
    miss = []
    O = ROOT / "kb_sau" / "Kq"; W = O / "_work"
    if O.parent.exists():
        shutil.rmtree(O.parent)
    W.mkdir(parents=True)
    (W / "dieu_phoi.json").write_text(json.dumps({"video": str(SRC), "loai": "A", "tmp": str(TAM), "export": "export TMP=x",
                                                  "cho_kich_ban": True, "bat_dau": "2026-11-20T00:00:00+07:00"}), encoding="utf-8")
    (W / "kiem-duyet.json").write_text(json.dumps({"lich_su": [{"cong": 1, "soat": 1, "ket_qua": "completed"}]}), encoding="utf-8")
    (W / "words_final.txt").write_text("[0:00.0] Hôm nay mình nói về Claude.\n[0:03.2] Có ba yếu tố, tài liệu và ví dụ.\n",
                                       encoding="utf-8")
    dp = lambda *a: subprocess.run([PY, S / "dieu_phoi.py", *a], capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", env=env())
    r = dp("kich_ban", W, "--toan-bo", "XX")
    if r.returncode != 2:
        miss.append("kich_ban --toan-bo XX KHÔNG từ chối")
    r = dp("kich_ban", W, "--toan-bo", "2D")
    kb = json.loads((W / "kich_ban.json").read_text(encoding="utf-8")) if (W / "kich_ban.json").exists() else {"cau": []}
    if r.returncode or not kb["cau"] or any(c.get("loai") != "2D" for c in kb["cau"]):
        miss.append("kich_ban --toan-bo 2D không ra kich_ban.json toàn 2D: " + (r.stdout + r.stderr)[-200:])
    if "GIAI ĐOẠN 1" not in r.stdout or "Kịch bản ký hiệu" not in r.stdout:
        miss.append("kich_ban không in lời giao minh họa GĐ1 kèm kịch bản")
    r = dp("gop_y", W, "--noi-dung", "bỏ chữ rất nhiều ở 0:51")
    gy = (W / "gop_y.md").read_text(encoding="utf-8") if (W / "gop_y.md").exists() else ""
    if r.returncode or "rất nhiều ở 0:51" not in gy or "ytbg-sua-cat" not in r.stdout:
        miss.append("gop_y không ghi nguyên văn vào gop_y.md / không in lời giao ytbg-sua-cat")
    if not json.loads((W / "dieu_phoi.json").read_text(encoding="utf-8")).get("gop_y_sau_cong1"):
        miss.append("gop_y không đánh dấu gop_y_sau_cong1 (sau_edit không mở lại được cổng 1)")
    (W / "khoa.json").write_text("{}", encoding="utf-8")
    for a in (("gop_y", W, "--noi-dung", "x"), ("o_mat", W, "--goc", "duoi_phai")):
        if dp(*a).returncode != 2:
            miss.append(f"{a[0]} KHÔNG từ chối khi gói đã khóa")
    # 26/11 (Memory): gói đã khóa / đã giao → mo_goi --minh-hoa cất khoa.json + lịch sử cổng → gop_y chạy lại được
    W3 = ROOT / "kb_sau" / "Kq3" / "_work"
    W3.mkdir(parents=True)
    for n in ("dieu_phoi.json", "kiem-duyet.json", "words_final.txt", "khoa.json"):
        shutil.copy2(W / n, W3 / n)
    d3 = json.loads((W3 / "kiem-duyet.json").read_text(encoding="utf-8"))
    d3.setdefault("lich_su", []).append({"cong": 1, "soat": 1, "ket_qua": "completed"})
    (W3 / "kiem-duyet.json").write_text(json.dumps(d3, ensure_ascii=False), encoding="utf-8")
    if dp("mo_goi", W3).returncode != 2:
        miss.append("mo_goi KHÔNG từ chối khi thiếu --ly-do")
    r = dp("mo_goi", W3, "--ly-do", "cắt câu + thêm minh họa", "--minh-hoa")
    st3 = json.loads((W3 / "dieu_phoi.json").read_text(encoding="utf-8"))
    kd3 = json.loads((W3 / "kiem-duyet.json").read_text(encoding="utf-8"))
    if r.returncode or (W3 / "khoa.json").exists() or not (W3 / "khoa_truoc_mo_goi_1.json").exists() \
            or kd3.get("lich_su") or not kd3.get("truoc_mo_goi", {}).get("1") \
            or st3.get("khong_minh_hoa") or not st3.get("cho_kich_ban") or st3.get("yeu_cau") != "cắt câu + thêm minh họa":
        miss.append("mo_goi --minh-hoa không cất khoa.json / lịch sử cổng / không bật chờ kịch bản: " + (r.stdout + r.stderr)[-200:])
    if dp("gop_y", W3, "--noi-dung", "cắt câu ở 0:21").returncode:
        miss.append("gop_y vẫn từ chối sau mo_goi")
    if dp("mo_goi", W3, "--ly-do", "x").returncode != 2:
        miss.append("mo_goi KHÔNG từ chối khi gói chưa khóa")
    # 26/11 (Memory lần 2): mở lại SAU chặng C / cổng 2 — phải kèm --minh-hoa; cất chang_c.json, sua_nhap.json, soat_c*_lan_*.md
    (W3 / "khoa.json").write_text("{}", encoding="utf-8")
    for n in ("chang_c.json", "sua_nhap.json", "soat_c2_lan_1.md"):
        (W3 / n).write_text("{}", encoding="utf-8")
    if dp("mo_goi", W3, "--ly-do", "x").returncode != 2:
        miss.append("mo_goi sau chặng C KHÔNG từ chối khi thiếu --minh-hoa")
    (W3 / "anim" / "_cut").mkdir(parents=True)
    (W3 / "anim" / "_cut" / "words_final_luc_dau.json").write_text("{}", encoding="utf-8")
    r = dp("mo_goi", W3, "--ly-do", "lần 2", "--minh-hoa")
    if (W3 / "anim" / "_cut" / "words_final_luc_dau.json").exists():
        miss.append("mo_goi không cất anim/_cut/words_final_luc_dau.json (retime sẽ dời mốc gấp đôi)")
    if r.returncode or any((W3 / n).exists() for n in ("khoa.json", "chang_c.json", "sua_nhap.json", "soat_c2_lan_1.md"))             or not (W3 / "chang_c_truoc_mo_goi_2.json").exists() or not (W3 / "soat_c2_lan_1_truoc_mo_goi_2.md").exists():
        miss.append("mo_goi sau chặng C không cất chang_c.json / sua_nhap.json / báo cáo soát cũ: " + (r.stdout + r.stderr)[-200:])
    kh = json.loads((SK / "remotion" / "khuon" / "slot.json").read_text(encoding="utf-8"))
    if kh["x"] + kh["w"] / 2 < 960 or kh["w"] > 260:
        miss.append("khuôn ô mặt không còn mặc định GÓC DƯỚI PHẢI 250×256 (chủ kênh 26/11)")
    stg = (SK / "remotion" / "khuon" / "src" / "components" / "Stage.tsx").read_text(encoding="utf-8")
    if "hien_tu" not in stg or "--hien-tu" not in (S / "dieu_phoi.py").read_text(encoding="utf-8"):
        miss.append("ô mặt không có hien_tu (o_mat --hien-tu → Stage.tsx hiện mềm từ mốc)")
    om = (S / "o_mat.py").read_text(encoding="utf-8")
    if "slot_rieng.json" not in om:
        miss.append("o_mat.py không ưu tiên slot_rieng.json (ô riêng bị khuôn chép đè)")
    # 20/11 (IMG_0088): --toan-bo FACE = KHÔNG minh họa → cờ khong_minh_hoa, KHÔNG lời giao GĐ1; ket_thuc từ chối khi chưa khóa
    W2 = ROOT / "kb_sau" / "Kq2" / "_work"
    W2.mkdir(parents=True)
    for n in ("dieu_phoi.json", "kiem-duyet.json", "words_final.txt"):
        shutil.copy2(W / n, W2 / n)
    d2 = json.loads((W2 / "dieu_phoi.json").read_text(encoding="utf-8"))
    d2.pop("khong_minh_hoa", None); d2.pop("gop_y_sau_cong1", None)
    (W2 / "dieu_phoi.json").write_text(json.dumps(d2), encoding="utf-8")
    r = dp("kich_ban", W2, "--toan-bo", "FACE")
    st2 = json.loads((W2 / "dieu_phoi.json").read_text(encoding="utf-8"))
    if r.returncode or not st2.get("khong_minh_hoa") or "GIAI ĐOẠN 1" in r.stdout or (W2 / "kich_ban.json").exists():
        miss.append("kich_ban --toan-bo FACE không bật chế độ không minh họa / vẫn giao GĐ1: " + (r.stdout + r.stderr)[-200:])
    r = dp("ket_thuc", W2)
    if r.returncode != 2 or "sau_cong1" not in r.stdout:
        miss.append("ket_thuc (không minh họa) KHÔNG từ chối khi chưa khóa gói / chưa có final")
    # 20/11: video không minh họa → bản xem thử cổng 1 = mặt toàn khung (cut_16x9_enh), không phải ô mặt
    if "khong_minh_hoa" not in (S / "chang_b.py").read_text(encoding="utf-8"):
        miss.append("chang_b phu_sub: video không minh họa vẫn phủ sub lên ô mặt (không phải mặt toàn khung)")
    # 20/11: câu ảo whisper trên đảo tới 2 s ("Hãy subscribe cho kênh La La School") phải bị đánh dấu, câu thật thì không
    sys.path.insert(0, str(S))
    import cut_qa
    for t, ao in (("Hãy subscribe cho kênh La La School", True), ("Cảm ơn các bạn đã theo dõi", True),
                  ("bạn hãy đăng ký tài khoản Claude", False)):
        if bool(re.search(cut_qa.AO_WHISPER, t, re.I)) != ao:
            miss.append(f"cut_qa AO_WHISPER sai với: {t}")
    tk = (SK / "remotion" / "khuon" / "src" / "lib" / "tokens.ts").read_text(encoding="utf-8")
    if "FACE_ZONE = { x0: 0, x1: 380" in tk or "slot.json" not in tk:
        miss.append("tokens.ts FACE_ZONE còn gắn cứng góc dưới trái (không tính từ slot.json)")
    return miss


def dieu_phoi_thu(W):
    """17/11 — dieu_phoi.py: từ chối sai mốc, cổng 1 lỗi → chỉ in lời sửa (không chot4k), lời giao cổng KHÔNG có trường
    nhận định; agent loại riêng (tools + maxTurns) và SKILL.md gọi đúng subagent_type."""
    miss = []
    (W / "dieu_phoi.json").write_text(json.dumps({"video": str(SRC), "loai": "A", "tmp": str(TAM), "export": "export TMP=x",
                                                  "bat_dau": "2026-11-17T00:00:00+07:00"}), encoding="utf-8")
    (W / "xem_thu_cong1.mp4").write_text("{}", encoding="utf-8")
    dp = lambda m: subprocess.run([PY, S / "dieu_phoi.py", m, W], capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", env=env())
    r = dp("sau_mh2")
    if r.returncode != 2 or "TỪ CHỐI" not in r.stdout:
        miss.append("dieu_phoi sau_mh2 KHÔNG từ chối khi gói chưa khóa")
    r = dp("sau_cong1")
    if "Sửa theo" not in r.stdout or (W / "khoa.json").exists() or (W / "_xt").exists():
        miss.append("dieu_phoi sau_cong1 (cổng 1 lỗi) không chỉ in lời sửa cho edit / đã chạy chot4k")
    r = dp("sau_edit")
    if r.returncode != 2:
        miss.append("dieu_phoi sau_edit KHÔNG từ chối khi edit chưa tự kiểm lại sau lần soát")
    kd = json.loads((W / "kiem-duyet.json").read_text(encoding="utf-8"))
    kd["lich_su"].append({"tu_kiem_edit": 2, "loi": 2, "da_sua": 2})
    (W / "kiem-duyet.json").write_text(json.dumps(kd, ensure_ascii=False), encoding="utf-8")
    # 9b (18/11): chưa có xu_ly_cho_ngat.json → sau_edit phải từ chối; có (đủ quyết định, đúng mã cắt) → đi tiếp
    (W / "xu_ly_cho_ngat.json").unlink(missing_ok=True)
    r = dp("sau_edit")
    if r.returncode != 2 or "xu_ly_cho_ngat" not in r.stdout:
        miss.append("sau_edit KHÔNG từ chối khi chưa có xu_ly_cho_ngat.json (9b): " + r.stdout[-200:])
    sys.path.insert(0, str(S))
    from subs import ma_cat
    (W / "xu_ly_cho_ngat.json").write_text(json.dumps({"ma_cat": ma_cat(W), "muc": [], "da_het": []}), encoding="utf-8")
    r = dp("sau_edit")
    if "LỜI GIAO cho agent ytbg-soat" in r.stdout or "do_xong" not in r.stdout:
        miss.append("sau_edit phải bảo chạy nền do_xong (script đo), KHÔNG giao cổng 1 trước khi đo: " + r.stdout[-200:])
    miss += buoc4_thu(W, dp)
    fm = (SK / "agents" / "ytbg-sua-cat.md").read_text(encoding="utf-8").split("---")[1]
    if not re.search(r"^tools: Read, Bash, Edit, Glob, Grep$", fm, re.M) or "maxTurns: 30" not in fm:
        miss.append("agents/ytbg-sua-cat.md thiếu tools giới hạn (không Write) / maxTurns 30")
    for n, mt in (("ytbg-edit", 120), ("ytbg-minh-hoa", 60), ("ytbg-soat", 30)):
        fm = (SK / "agents" / f"{n}.md").read_text(encoding="utf-8").split("---")[1]
        if not re.search(r"^tools: Read, Bash, (Write, Edit|Glob, Grep)", fm, re.M) or f"maxTurns: {mt}" not in fm:
            miss.append(f"agents/{n}.md thiếu tools giới hạn / maxTurns {mt}")
    sk = (SK / "SKILL.md").read_text(encoding="utf-8")
    if "general-purpose" in sk or not all(f'`{n}`' in sk for n in ("ytbg-edit", "ytbg-minh-hoa", "ytbg-soat")):
        miss.append("SKILL.md còn gọi general-purpose / không gọi đúng subagent_type ytb-*")
    return miss


def buoc4_thu(W, dp):
    """18/11 — BƯỚC 4: phép đo cổng 1 chạy 1 lần do script, gắn mã băm; edit thấy số đo; cổng nhận số đo thô."""
    miss = []
    sys.path.insert(0, str(S))
    import dieu_phoi
    ma = dieu_phoi.ma_do(W)
    D = dieu_phoi.thu_muc_do(W, ma)
    D.mkdir(parents=True, exist_ok=True)
    (D / "cong1_bao_cao.md").write_text("# cong1.py — bài thử\nKẾT QUẢ ĐO: 1 dòng !!\n\n!! TC-00  đoạn 3 lệch +97 ms\n"
                                         "? TC-01  @1:52.20 nghi lặp\n", encoding="utf-8")
    (D / "do.json").write_text(json.dumps({"ma": ma, "dong_loi": 1, "dong_hoi": 1, "bao_cao": str(D / "cong1_bao_cao.md"),
                                           "luc": "2026-11-18T00:00:00+07:00", "giay_cong1": 0, "giay_nghe_dao": 0}), encoding="utf-8")
    r = dp("do_xong")
    if "Số đo của script" not in r.stdout or "LỜI GIAO cho agent ytbg-soat" in r.stdout:
        miss.append("do_xong: có !! mà edit chưa xem số đo → phải trả về EDIT (không giao cổng): " + r.stdout[-300:])
    if "đã có" not in r.stdout:
        miss.append("do_xong không dùng lại số đo đã có của cùng mã băm (đo lại?)")
    kd = json.loads((W / "kiem-duyet.json").read_text(encoding="utf-8"))
    kd["lich_su"].append({"tu_kiem_edit": 3, "loi": 0, "da_sua": 0, "ghi_chu": "TC-00 đo sai"})
    (W / "kiem-duyet.json").write_text(json.dumps(kd, ensure_ascii=False), encoding="utf-8")
    r = dp("do_xong")
    blk = re.search(r"LỜI GIAO cho agent ytbg-soat[^\n]*\n(.*?)\n──", r.stdout, re.S)
    ok = ("Thư mục kết quả:", "Video gốc:", "Cổng:", "Loại nguồn:", "Lệnh tạm:", "Final:", "Số đo:")
    if not blk:
        miss.append("do_xong (edit đã trả lời số đo) không in lời giao cổng 1: " + r.stdout[-200:])
    else:
        if any(not x.startswith(ok) for x in blk[1].splitlines()) or "Lần: 2" not in blk[1]:
            miss.append("lời giao cổng 1 có dòng ngoài mẫu (đường dẫn · loại · lần · báo cáo trước · số đo): " + blk[1][:200])
        if "Số đo:" not in blk[1] or str(D) not in blk[1] or "KHÔNG chạy lại cong1.py" not in blk[1]:
            miss.append("lời giao cổng 1 thiếu dòng Số đo (thư mục đo của mã băm) / không cấm chạy lại cong1.py")
        if "TC-00 đo sai" in blk[1] or "tu_kiem" in blk[1]:
            miss.append("lời giao cổng 1 chép kết luận của agent edit")
    if "may_4k" not in r.stdout:
        miss.append("do_xong không bảo chạy nền may_4k (4K ăn may song song cổng 1)")
    (W / "words_final.json").write_text('{"words": [1]}', encoding="utf-8")
    r = dp("do_xong")
    if r.returncode != 2 or "ĐỔI" not in r.stdout:
        miss.append("do_xong KHÔNG từ chối khi sub / bản cắt đổi sau khi đo (phải đo lại)")
    r = subprocess.run([PY, S / "chot4k.py", W, SRC, "--may"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env())
    if r.returncode == 0 or "chưa có số đo" not in (r.stdout + r.stderr):
        miss.append("chot4k --may KHÔNG chặn khi chưa có số đo cổng 1 của bản cắt hiện tại")
    (W / "anim").mkdir(exist_ok=True)
    (W / "anim" / "beats.json").write_text("[]", encoding="utf-8")
    (W / "beats_bang.md").write_text("b01", encoding="utf-8")
    (W / "ban_giao_gd1.md").write_text("b01 2D", encoding="utf-8")
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dieu_phoi.loi_giao_gd2(W, {"export": "export TMP=x"})
    g = buf.getvalue()
    if "ytbg-minh-hoa MỚI" not in g or "GIAI ĐOẠN 2" not in g or "ban_giao_gd1.md" not in g or "beats_bang.md" not in g:
        miss.append("lời giao GĐ2 không giao agent minh họa MỚI kèm file bàn giao: " + g[:200])
    src = (S / "dieu_phoi.py").read_text(encoding="utf-8")
    if "SendMessage tới ĐÚNG agent minh họa GĐ1" in src:
        miss.append("dieu_phoi còn bảo SendMessage agent GĐ1 làm GĐ2")
    ae = (SK / "agents" / "ytbg-edit.md").read_text(encoding="utf-8")
    asoat = (SK / "agents" / "ytbg-soat.md").read_text(encoding="utf-8")
    if re.search(r"Tự kiểm chạy `cong1\.py`", ae) or re.search(r"Chạy `cong1\.py` TRƯỚC", asoat):
        miss.append("file vai còn bảo agent edit / cổng 1 tự chạy cong1.py")
    mh = (SK / "agents" / "ytbg-minh-hoa.md").read_text(encoding="utf-8")
    if "ban_giao_gd1.md" not in mh:
        miss.append("agents/ytbg-minh-hoa.md không bắt GĐ1 ghi ban_giao_gd1.md")
    miss += dem_thu()
    miss += news_thu(W, dp)
    miss += chang_c_thu(W, dp)
    return miss


def chang_c_thu(W, dp):
    """5a (18/11): CHẶNG C — GĐ2 bằng script. Không render thật: giả lập `chay` của dieu_phoi để kiểm lời giao từng nhánh;
    chang_c.py từ chối khi gói chưa khóa / chưa nháp / chưa có sua_nhap.json NHÁP OK; frontmatter MỌI agent nạp được (yaml)."""
    import contextlib, io, yaml
    from datetime import datetime
    sys.path.insert(0, str(S))
    import dieu_phoi
    miss = []
    (W / "khoa.json").unlink(missing_ok=True)
    r = dp("chang_c")
    if r.returncode != 2 or "TỪ CHỐI" not in r.stdout:
        miss.append("dieu_phoi chang_c KHÔNG từ chối khi gói chưa khóa")
    cc = lambda *a: subprocess.run([PY, S / "chang_c.py", *a], capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", env=env())
    if cc("4k", W).returncode != 2:
        miss.append("chang_c.py 4k KHÔNG từ chối khi gói chưa khóa / chưa nháp")
    (W / "khoa.json").write_text("{}", encoding="utf-8")
    (W / "sua_nhap.json").unlink(missing_ok=True)
    (W / "chang_c.json").write_text(json.dumps({"buoc": [], "nhap": {"luc": datetime.now().astimezone().isoformat(),
                                                                    "luoi": ["E:\\x\\qa\\nhap_luoi_1.jpg  hàng: b02 · b05"]},
                                                "loi_doi": ["!! MỚI  @ 12.00 (mốc mới) câu đổi"]}, ensure_ascii=False),
                                    encoding="utf-8")
    r = cc("4k", W)
    if r.returncode != 2 or "sua_nhap" not in r.stdout:
        miss.append("chang_c.py 4k KHÔNG từ chối khi chưa có sua_nhap.json (agent chưa xem lưới nháp)")
    (W / "sua_nhap.json").write_text(json.dumps({"trang_thai": "CẦN HỎI"}, ensure_ascii=False), encoding="utf-8")
    if cc("4k", W).returncode != 2:
        miss.append("chang_c.py 4k KHÔNG từ chối khi sua_nhap.json chưa NHÁP OK")
    st = {"video": str(SRC), "loai": "A", "tmp": str(TAM), "export": "export TMP=x", "bat_dau": "2026-11-17T00:00:00+07:00"}
    goc_chay, goc_argv, goc_log = dieu_phoi.chay, sys.argv, dieu_phoi.log

    def thu(argv, rc, out, tt=None):
        if tt is not None:
            (W / "chang_c.json").write_text(json.dumps(tt, ensure_ascii=False), encoding="utf-8")
        dieu_phoi.chay = lambda *a, **k: (rc, out)
        dieu_phoi.log = lambda *a, **k: None
        sys.argv = ["dieu_phoi.py", "chang_c", str(W)] + argv
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                dieu_phoi.chang_c(W)
        except SystemExit:
            pass
        finally:
            dieu_phoi.chay, sys.argv, dieu_phoi.log = goc_chay, goc_argv, goc_log
        return buf.getvalue()
    (W / "dieu_phoi.json").write_text(json.dumps(st), encoding="utf-8")
    g = thu([], 0, "NHÁP XONG")
    blk = re.search(r"LỜI GIAO cho agent ytbg-sua-canh MỚI[^\n]*XEM NHÁP[^\n]*\n(.*?)\n──", g, re.S)
    ok = ("Thư mục kết quả:", "Lưới nháp:", "Câu đổi lời", "Ghi kết quả:", "Lệnh tạm:")
    if not blk or any(not x.startswith(ok) for x in blk[1].splitlines()) or "nhap_luoi_1.jpg" not in blk[1] \
            or "câu đổi" not in blk[1] or "--4k" not in g:
        miss.append("chang_c (nháp xong) không giao ytbg-sua-canh MỚI xem lưới đúng mẫu / không bảo chạy --4k: " + g[-300:])
    tt = {"buoc": [], "nhap": {"luc": "x"}, "kiem_trong": {"loi": ["!! b06 TRỐNG 2.1s  0:10–0:12"], "hoi": []}}
    g = thu(["--4k"], 1, "!! b06 TRỐNG 2.1s", tt)
    if "SendMessage" not in g or "--canh b06" not in g:
        miss.append("chang_c --4k (cảnh trống) không giao SendMessage ytbg-sua-canh + lệnh --canh b06: " + g[-300:])
    g = thu(["--4k"], 0, "FINAL XONG", {"buoc": [], "final": "E:\\x_16x9_final.mp4"})
    if "sau_mh2" not in g or "LỜI GIAO" in g:
        miss.append("chang_c --4k (xong) không chuyển sang sau_mh2: " + g[-200:])
    src = (S / "dieu_phoi.py").read_text(encoding="utf-8")
    if "dieu_phoi.py chang_c" not in src or "--gd2-agent" not in src:
        miss.append("sau_cong1 không chỉ sang chặng C (hoặc mất đường cũ --gd2-agent)")
    sk = (SK / "SKILL.md").read_text(encoding="utf-8")
    if "ytbg-sua-canh" not in sk or "chang_c" not in sk:
        miss.append("SKILL.md chưa có chặng C / agent ytbg-sua-canh")
    for f in sorted((SK / "agents").glob("*.md")):
        try:
            fm = yaml.safe_load(f.read_text(encoding="utf-8").split("---")[1])
            if not (isinstance(fm, dict) and fm.get("name") == f.stem and fm.get("description") and fm.get("tools")):
                miss.append(f"agents/{f.name}: frontmatter thiếu name / description / tools")
        except Exception as e:
            miss.append(f"agents/{f.name}: frontmatter YAML KHÔNG nạp được ({e}) — agent sẽ mất")
    for n in ("chang_c.json", "sua_nhap.json", "khoa.json"):
        (W / n).unlink(missing_ok=True)
    return miss


def news_thu(W, dp):
    """bước 5d: mốc news từ chối khi không có news_can_nguon.json; có thì giao ytbg-news MỚI, lời giao chỉ đường dẫn."""
    miss = []
    (W / "news_can_nguon.json").unlink(missing_ok=True)
    r = dp("news")
    if r.returncode != 2:
        miss.append("dieu_phoi news KHÔNG từ chối khi chưa có news_can_nguon.json")
    (W / "news_can_nguon.json").write_text(json.dumps([{"beat": "b07", "moc": 30.2, "cau_noi": "Anthropic ra mắt…",
                                                         "chu_de": "ra mắt", "tu_khoa": "Anthropic"}], ensure_ascii=False), encoding="utf-8")
    r = dp("news")
    blk = re.search(r"LỜI GIAO cho agent ytbg-news[^\n]*\n(.*?)\n──", r.stdout, re.S)
    if not blk or "b07" not in blk[1] or any(not x.startswith(("Thư mục kết quả:", "NEWS cần nguồn:", "Lệnh tạm:", "Ghi kết quả:"))
                                              for x in blk[1].splitlines()):
        miss.append("lời giao ytbg-news sai mẫu: " + (blk[1][:200] if blk else r.stdout[-200:]))
    fm = (SK / "agents" / "ytbg-news.md").read_text(encoding="utf-8").split("---")[1]
    if "WebSearch" not in fm or "WebFetch" not in fm or "maxTurns" not in fm:
        miss.append("agents/ytbg-news.md thiếu WebSearch / WebFetch / maxTurns")
    (W / "news_can_nguon.json").unlink(missing_ok=True)
    return miss


def dem_thu():
    """đệm nhận giọng: cùng tiếng + cùng tham số → model chạy 1 lần; khác tham số → nghe mới; model chỉ nạp khi trượt."""
    import numpy as np
    from types import SimpleNamespace as NS
    os.environ["YTB_DEM_WHISPER"] = str(TAM / "_dem_thu")
    import importlib
    import dem_whisper
    importlib.reload(dem_whisper)
    n = {"nap": 0, "nghe": 0}

    class M:
        def transcribe(self, x, **kw):
            n["nghe"] += 1
            return iter([NS(start=0.0, end=1.0, text=" thử", words=[NS(word=" thử", start=0.0, end=0.5, probability=1.0)])]), None

    def nap():
        n["nap"] += 1
        return M()
    x = np.random.RandomState(7).rand(8000).astype(np.float32)
    m1 = dem_whisper.MoHinhDem("large-v3", nap)
    m1.transcribe(x, language="vi", temperature=0)
    m2 = dem_whisper.MoHinhDem("large-v3", nap)                  # tiến trình khác (cổng 1) cùng đoạn tiếng
    a, _ = m2.transcribe(x, language="vi", temperature=0)
    m2.transcribe(x, language="vi", temperature=0.4)
    miss = []
    if n["nghe"] != 2 or n["nap"] != 2 or a[0].words[0].word != " thử":
        miss.append(f"dem_whisper: nghe {n['nghe']} lần / nạp {n['nap']} lần (mong 2/2) — đệm không dùng lại đúng")
    for f in ("sm_overlay.py", "seg_qa.py", "cut_qa.py"):
        if "dem_whisper" not in (S / f).read_text(encoding="utf-8"):
            miss.append(f"{f} không đi qua đệm nhận giọng")
    return miss


def chang_a():
    V3W = Path(r"E:\Claude YTB\16.11 - 22.11\Claude nhận được gì từ mỗi tin nhắn v3\_work")
    W = ROOT / "chang_a" / "_work"
    W.mkdir(parents=True, exist_ok=True)
    for n in ("src_words.json", "envelope.npy"):
        if not (W / n).exists():
            shutil.copy2(V3W / n, W / n)
    subprocess.run([PY, S / "chang_a.py", "de_xuat", W], env=env(), capture_output=True)
    r = subprocess.run([PY, S / "chang_a.py", "cham", W, V3W / "cut.json"], env=env(), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    miss = []
    try:
        kq = json.loads(r.stdout)
    except ValueError:
        return [f"chang_a cham không chạy: {r.stdout[-200:]}{r.stderr[-300:]}"], W
    if kq["mat_y"] or kq["phu_chu_tham_chieu"] < 0.97:
        miss.append(f"chang_a đề xuất làm MẤT Ý {len(kq['mat_y'])} chỗ / phủ {kq['phu_chu_tham_chieu']:.1%} < 97 %")
    if len(kq["vi_pham_TC01"]) > 13:
        miss.append(f"chang_a GIỮ NHẦM lùi: {len(kq['vi_pham_TC01'])} > 13 (mức 18/11 sau 5c)")
    miss += dau_cau_thu()
    print(f"   chang_a (CHỈ ĐỀ XUẤT): phủ {kq['phu_chu_tham_chieu']:.1%} · mất ý {len(kq['mat_y'])} · GIỮ NHẦM lần nói lại "
          f"{len(kq['vi_pham_TC01'])} (cần 0 mới bật chế độ script quyết)")
    return miss, W


def cong_cu():
    """18/11 — 4 lỗi công cụ A/B IMG_0166: 3 retext ghi đè src_words.json · 5 voice export lấy _enh · 7 khung từ final
    không phủ lại · 8 log_buoc giờ thật. Tạo dữ liệu nhỏ tổng hợp (không cần video thật, ~20 s)."""
    import importlib, time as _t, types
    import numpy as np
    W0 = TAM / "cong_cu"
    if W0.exists():
        shutil.rmtree(W0)
    O = W0 / "Kq"; W = O / "_work"; W.mkdir(parents=True)
    miss = []
    ff = ["ffmpeg", "-v", "error", "-y"]
    # tiếng 0–1 s có, 1–2 s lặng; hình 64×64 · bản _enh to gấp đôi
    subprocess.run(ff + ["-f", "lavfi", "-i", "sine=f=440:d=1,apad=pad_dur=1", "-f", "lavfi", "-i", "color=s=64x64:d=2:r=30",
                         "-shortest", "-c:a", "aac", W / "cut_16x9.mp4"], check=True)
    subprocess.run(ff + ["-i", W / "cut_16x9.mp4", "-c:v", "copy", "-af", "volume=2", "-c:a", "aac", W / "cut_16x9_enh.mp4"],
                   check=True)
    # (5) voice export: chỉ lấy cut_16x9.mp4; thiếu → dừng
    for arg in (W, W / "cut_16x9_enh.mp4", O / "Kq_16x9_final.mp4"):
        r = subprocess.run([PY, S / "voice.py", "export", arg], env=env(), capture_output=True, text=True, encoding="utf-8")
        if r.returncode or "từ cut_16x9.mp4" not in r.stdout:
            miss.append(f"voice export {Path(arg).name}: không lấy cut_16x9.mp4 ({r.stdout[-120:]}{r.stderr[-120:]})")
    def rms(f):
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(b, np.float32); return float(np.sqrt((x ** 2).mean()))
    if (O / "Kq_voice.wav").exists() and abs(rms(O / "Kq_voice.wav") / rms(W / "cut_16x9.mp4") - 1) > 0.05:
        miss.append("voice.wav không phải tiếng cut_16x9.mp4 (chưa chuẩn âm)")
    os.replace(W / "cut_16x9.mp4", W / "_cat.mp4")
    r = subprocess.run([PY, S / "voice.py", "export", W / "cut_16x9_enh.mp4"], env=env(), capture_output=True)
    if r.returncode == 0:
        miss.append("voice export vẫn chạy khi chỉ có bản _enh (phải dừng)")
    os.replace(W / "_cat.mp4", W / "cut_16x9.mp4")
    # (3) retext: sao lưu src_words.json 1 lần + bỏ cụm chữ ảo trên quãng lặng + mặc định large-v3
    sys.path.insert(0, str(S))
    ce = importlib.import_module("cut_edit")
    np.save(W / "envelope.npy", ce.envelope(str(W / "cut_16x9.mp4")))
    (W / "chunks.json").write_text(json.dumps({"video": str(W / "cut_16x9.mp4"), "chunks": [{"i": 0, "s": 0.0, "e": 1.95}]}),
                                   encoding="utf-8")
    goc = {"words": [{"w": "lớn", "s": 0.1, "e": 0.4}]}
    (W / "src_words.json").write_text(json.dumps(goc), encoding="utf-8")
    W_ = types.SimpleNamespace
    class Mo:
        def transcribe(self, *a, **k):
            ws = [W_(word=" thật", start=0.15, end=0.5)] + [W_(word=" " + x, start=1.05 + 0.2 * i, end=1.2 + 0.2 * i)
                                                           for i, x in enumerate("Hãy subscribe cho kênh".split())]
            return [W_(words=ws)], None
    fake = types.ModuleType("cut_qa"); fake.model = lambda size: Mo()
    saved = sys.modules.get("cut_qa"); sys.modules["cut_qa"] = fake
    try:
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            ce.cmd_retext(W_(work=str(W), model="large-v3", out=None))
            ce.cmd_retext(W_(work=str(W), model="large-v3", out=None))   # lần 2 KHÔNG được ghi đè sao lưu
    finally:
        if saved is not None:
            sys.modules["cut_qa"] = saved
        else:
            sys.modules.pop("cut_qa", None)
    bk = W / "src_words_truoc_retext.json"
    if not bk.exists() or json.loads(bk.read_text(encoding="utf-8")) != goc:
        miss.append("retext không giữ sao lưu src_words_truoc_retext.json bản gốc")
    ws = [w["w"] for w in json.loads((W / "src_words.json").read_text(encoding="utf-8"))["words"]]
    if "subscribe" in ws or "thật" not in ws:
        miss.append(f"retext còn chữ ảo trên quãng lặng / mất chữ thật: {ws}")
    if 'p.add_argument("--model", default="large-v3")' not in (S / "cut_edit.py").read_text(encoding="utf-8"):
        miss.append("retext mặc định không phải large-v3")
    # (A/B lần 2, 18/11) render ăn may phải ghi vào -o (_4k_may), không đè bản xem thử cổng 1; chot4k --may có chốt mtime
    if 'work = Path(a.out) if getattr(a, "out", None) else Path(cut["_dir"])' not in (S / "cut_edit.py").read_text(encoding="utf-8"):
        miss.append("cut_edit.py render bỏ qua -o → 4K ăn may đè bản xem thử cổng 1")
    if "render ăn may ĐỤNG bản xem thử" not in (S / "chot4k.py").read_text(encoding="utf-8"):
        miss.append("chot4k --may không chốt bản xem thử cổng 1")
    # (AB3, 18/11) render: hình mã hóa riêng rồi ghép tiếng cut_audio.wav chép nguyên hình (AAC không cụt 46 ms)
    if '"-c:v", "copy", "-c:a", "aac"' not in (S / "cut_edit.py").read_text(encoding="utf-8"):
        miss.append("cut_edit.py render còn mã hóa hình + AAC cùng lượt (tiếng cụt ~46 ms)")
    # (AB3) kiem-duyet.json: dòng cổng ở khóa lạ ("soat") phải được gom về lich_su
    dp = importlib.import_module("dieu_phoi")
    kd = W / "kd_thu"; kd.mkdir(exist_ok=True)
    (kd / "kiem-duyet.json").write_text(json.dumps({"lich_su": [{"tu_kiem_edit": 1}], "soat": [{"cong": 1, "soat": 2,
                                        "ket_qua": "completed", "so_loi": 0}]}), encoding="utf-8")
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        ls_ = dp.lich_su(kd)
    if not ls_ or ls_[-1].get("ket_qua") != "completed" or "soat" in json.loads((kd / "kiem-duyet.json").read_text(encoding="utf-8")):
        miss.append("dieu_phoi.lich_su không gom dòng cổng ở khóa lạ về lich_su")
    # (AB3) subs: MẤT DẤU CÂU → chép dấu medium nguồn (mốc rơi vào khe đã cắt → cuối đoạn giữ)
    sb = importlib.import_module("subs")
    sd = W / "sub_thu"; sd.mkdir(exist_ok=True)
    (sd / "segments.json").write_text(json.dumps([{"out_s": 0.0, "out_e": 2.0, "src_s": 10.0, "src_e": 12.0},
                                                  {"out_s": 2.0, "out_e": 4.0, "src_s": 13.0, "src_e": 15.0}]), encoding="utf-8")
    (sd / "med_words.json").write_text(json.dumps({"words": [{"w": "chào", "s": 10.2, "e": 11.0}, {"w": "bạn.", "s": 11.2, "e": 12.4},
                                                             {"w": "hết", "s": 13.2, "e": 14.0}, {"w": "nhé!", "s": 14.2, "e": 14.9}]}), encoding="utf-8")
    wsd = [{"w": "chào", "s": 0.2, "e": 1.0}, {"w": "bạn", "s": 1.2, "e": 1.95}, {"w": "hết", "s": 2.2, "e": 3.0}, {"w": "nhé", "s": 3.2, "e": 3.9}]
    if sb.bu_dau_cau(sd, wsd) != 2 or wsd[1]["w"] != "bạn." or wsd[3]["w"] != "nhé!":
        miss.append(f"subs.bu_dau_cau không chép dấu medium nguồn: {[x['w'] for x in wsd]}")
    # (A/B lần 2) retext: câu ngắn / số chữ lệch bất thường → giữ chữ large-v3 nguồn
    if "giu_goc" not in (S / "cut_edit.py").read_text(encoding="utf-8"):
        miss.append("retext không đối chứng chữ large-v3 nguồn")
    # (7) khung từ final: không phủ sub lại, có lưới
    r = subprocess.run([PY, S / "sm_overlay.py", "khung", W / "cut_16x9_enh.mp4", "--moi", "4", "-o", W0 / "kh", "--luoi",
                        W0 / "kh" / "luoi.jpg"], env=env(), capture_output=True, text=True, encoding="utf-8")
    if r.returncode or len(list((W0 / "kh").glob("khung_*.png"))) != 4 or not (W0 / "kh" / "luoi.jpg").exists():
        miss.append(f"sm_overlay khung không ra 4 khung + lưới ({r.stderr[-200:]})")
    # (8) log_buoc: giờ thật có múi, giây do script tính
    subprocess.run([PY, S / "log_buoc.py", W, "bat_dau", "soat-c1-1", "đo"], env=env(), capture_output=True, check=True)
    _t.sleep(1.2)
    subprocess.run([PY, S / "log_buoc.py", W, "xong", "soat-c1-1", "đo", "--tool", "3", "--them", "canh_loi_nhap=2"],
                   env=env(), capture_output=True, check=True)
    subprocess.run([PY, S / "log_buoc.py", W, "xong", "soat-c1-1", "quên"], env=env(), capture_output=True, check=True)
    rows = [json.loads(x) for x in (W / "log_buoc.jsonl").read_text(encoding="utf-8").splitlines()]
    if not (rows[0]["giay"] in (1, 2) and re.search(r"[+-]\d\d:\d\d$", rows[0]["ket_thuc"]) and rows[0]["canh_loi_nhap"] == 2
            and rows[1]["giay"] is None):
        miss.append(f"log_buoc sai: {rows}")
    for f, ten in ((SK / "agents" / "ytbg-soat.md", "soat"), (SK / "agents" / "ytbg-edit.md", "edit"),
                   (SK / "agents" / "ytbg-minh-hoa.md", "minh-hoa")):
        if "log_buoc.py" not in f.read_text(encoding="utf-8"):
            miss.append(f"agents/{f.name} chưa bảo ghi log bằng log_buoc.py")
    return miss, W0


def dau_cau_thu():
    """5b: dấu câu theo nguồn — kịch bản thắng large-v3; kịch bản ↔ âm học ngược → "?"; âm học (tắt + kéo dài) thắng large-v3."""
    import numpy as np
    sys.path.insert(0, str(S))
    import dau_cau
    D = TAM / "dau_cau"; D.mkdir(parents=True, exist_ok=True)
    (D / "kich_ban.json").write_text(json.dumps({"cau": [{"i": 0, "text": "Hôm nay mình nói về Claude."},
                                                          {"i": 1, "text": "Nó rất hay và dễ dùng."}]}, ensure_ascii=False),
                                     encoding="utf-8")
    t = [("Hôm", .0, .2), ("nay", .25, .45), ("mình", .5, .7), ("nói.", .72, .9), ("về", .92, 1.1), ("Claude", 1.15, 1.5),
         ("Nó", 1.55, 1.7), ("rất", 1.75, 1.9), ("hay", 1.95, 2.1), ("và", 2.15, 2.3), ("dễ", 2.35, 2.5), ("dùng", 2.55, 3.5),
         ("Thêm", 4.2, 4.4), ("chữ", 4.45, 4.6)]
    ws = [{"w": w, "s": s, "e": e} for w, s, e in t]
    db = np.full(500, -20.0); db[350:420] = -60.0          # lặng thật 3,5–4,2 s
    moi, hoi, dem = dau_cau.ap(ws, D, db)
    m = {x["w"].rstrip(".?!"): x for x in moi}
    miss = []
    if m["nói"]["w"].endswith(".") or m["nói"]["dau_nguon"] != "kb":
        miss.append(f"dau_cau: kịch bản không thắng dấu chấm sai của large-v3 sau 'nói': {m['nói']}")
    if not m["Claude"]["w"].endswith(".") or m["Claude"]["dau_nguon"] != "kb":
        miss.append(f"dau_cau: thiếu dấu hết câu theo kịch bản sau 'Claude': {m['Claude']}")
    if not m["dùng"]["w"].endswith(".") or m["dùng"]["dau_nguon"] not in ("kb", "am"):
        miss.append(f"dau_cau: không đặt hết câu sau 'dùng' (kịch bản / lặng + kéo dài): {m['dùng']}")
    if not any("Claude" in h for h in hoi):
        miss.append(f"dau_cau: kịch bản nói HẾT câu sau 'Claude' mà âm học nói chưa (ngừng 0,05 s) → phải có '?': {hoi}")
    return miss


def sua_sub_thu():
    """19/11 (lần E): `subs.py sua` bền qua lần dựng lại khi ĐỔI MÃ CẮT; kiem_sua bắt bản sửa bị mất; words_final.sha bắt sửa
    tay; chu_ao bỏ ≥ 3 chữ dài 0 s dồn mốc (cong1 từng báo nhầm SUB THIẾU)."""
    import numpy as np
    sys.path.insert(0, str(S))
    import subs, kiem_tieng
    D = TAM / "sua_sub"; D.mkdir(parents=True, exist_ok=True)
    for f in D.glob("*"):
        f.unlink()
    seg1 = [{"out_s": 0.0, "out_e": 3.0, "src_s": 10.0, "src_e": 13.0}, {"out_s": 3.0, "out_e": 6.0, "src_s": 20.0, "src_e": 23.0}]
    (D / "segments.json").write_text(json.dumps({"segments": seg1}), encoding="utf-8")
    nghe = lambda off: [{"w": w, "s": round(a + off, 2), "e": round(b + off, 2)} for w, a, b in
                        [("Tiếp", 3.0, 3.2), ("theo", 3.2, 3.4), ("là...", 3.4, 3.5), ("phần", 3.5, 3.8), ("này", 3.8, 4.9),
                         ("thì", 4.9, 5.1), ("hay.", 5.1, 5.5)]]
    subs.viet_wf(D, nghe(0))
    old_argv = sys.argv
    miss = []
    try:
        sys.argv = ["subs.py", "sua", str(D), "--thay", "3.5", "phần này", "description.@3.55-4.1 Phần@4.6-4.75 này@4.75-4.9",
                    "--ly-do", "bài thử"]
        subs.sua(D)
    except SystemExit as ex:
        miss.append(f"sua_sub: lệnh sửa bị từ chối: {ex}")
    finally:
        sys.argv = old_argv
    ws = json.loads((D / "words_final.json").read_text(encoding="utf-8"))["words"]
    if "description." not in [x["w"] for x in ws]:
        miss.append("sua_sub: subs.py sua không chèn được 'description.'")
    # ĐỔI MÃ CẮT: đoạn 2 dời sớm 0,5 s (cắt bớt đoạn 1) + nghe lại (bản nghe mới KHÔNG có chữ sửa)
    seg2 = [{"out_s": 0.0, "out_e": 2.5, "src_s": 10.5, "src_e": 13.0}, {"out_s": 2.5, "out_e": 5.5, "src_s": 20.0, "src_e": 23.0}]
    (D / "segments.json").write_text(json.dumps({"segments": seg2}), encoding="utf-8")
    moi = nghe(-0.5)
    subs.viet_wf(D, moi)
    if not subs.kiem_sua(D):
        miss.append("sua_sub: kiem_sua không bắt bản sửa sub bị MẤT sau khi dựng lại")
    ws2 = subs.ap_sua(D, moi, in_ra=False)
    d = {x["w"]: x for x in ws2}
    if "description." not in d or abs(d["description."]["s"] - 3.05) > 0.02:
        miss.append(f"sua_sub: build không áp lại bản sửa ở mốc mới (đúng 3.05 s): {d.get('description.')}")
    # lần nghe mới đã ĐÚNG sẵn chữ sửa → không được chèn thêm lần nữa (lần E: "description description")
    dung = nghe(-0.5)
    dung[3:5] = [{"w": "description", "s": 3.05, "e": 3.6}, {"w": "Phần", "s": 4.1, "e": 4.25}, {"w": "này", "s": 4.25, "e": 4.4}]
    n_desc = sum(x["w"].lower().startswith("description") for x in subs.ap_sua(D, dung, in_ra=False))
    if n_desc != 1:
        miss.append(f"sua_sub: áp lại lên bản nghe đã đúng sinh {n_desc} chữ 'description' (phải 1)")
    # sửa CHỈ dấu câu / hoa thường phải áp lại (không được coi là "đã có" vì bỏ dấu thì giống nhau)
    e = {"id": 99, "loai": "thay", "src": 21.9, "cu": "thì hay.", "moi": [{"w": "thì"}, {"w": "Hay!"}]}
    r = subs.ap_mot(moi, e, seg2)
    if r[1] != "áp" or "Hay!" not in [x["w"] for x in r[0]]:
        miss.append(f"sua_sub: bản sửa chỉ dấu câu / chữ hoa không áp lại ({r[1]})")
    subs.viet_wf(D, ws2)
    if subs.kiem_sua(D) or subs.kiem_sha(D):
        miss.append(f"sua_sub: báo lỗi nhầm sau khi áp lại: {subs.kiem_sua(D)} {subs.kiem_sha(D)}")
    f = D / "words_final.json"
    f.write_text(f.read_text(encoding="utf-8").replace("hay.", "hay lắm."), encoding="utf-8")
    if not subs.kiem_sha(D):
        miss.append("sua_sub: words_final.sha không bắt words_final.json bị sửa tay")
    ao = [{"w": "là", "s": 1.0, "e": 1.0}, {"w": "phần", "s": 1.0, "e": 1.0}, {"w": "tài", "s": 1.0, "e": 1.0},
          {"w": "liệu", "s": 1.0, "e": 1.0}, {"w": "Tiếp", "s": 1.0, "e": 1.1}]
    db = np.full(300, -20.0)                         # có tiếng quanh đó (chữ ảo chen giữa tiếng thật)
    keep, drop = kiem_tieng.chu_ao(ao, db)
    if len(drop) < 4:
        miss.append(f"sua_sub: chu_ao không bỏ 4 chữ dài 0 s dồn cùng mốc: bỏ {[x['w'] for x in drop]}")
    return miss


def chot2_thu():
    """18/11 — KẾ HOẠCH CHỐT LẦN 2: 9a (dấu câu từ nguồn cho pauses: phẩy kịch bản, chữ HOA đầu câu, chặn tên riêng) · 9b
    (xu_ly_cho_ngat.json: khóa mốc nguồn, giữ quyết định qua vòng, 'sua' còn ngắt → quyết lại, các ca sau_edit từ chối) ·
    ghi_cong / ghi_tu_kiem (agent không sửa JSON) · han_muc.dau_phien (bảng tính từ lượt đầu phiên chạy) · chang_b có mặt."""
    import numpy as np
    sys.path.insert(0, str(S))
    import dau_cau
    import han_muc
    import kiem_tieng as kt
    from subs import ma_cat
    miss = []
    D = TAM / "chot2"
    if D.exists():
        shutil.rmtree(D)
    D.mkdir(parents=True)
    # ── 9a ──
    (D / "kich_ban.json").write_text(json.dumps({"cau": [{"i": 0, "text": "Ta có tài liệu, mẫu kết quả và công thức."},
                                                          {"i": 1, "text": "Thì ta tạo thư mục với Claude."}]},
                                                ensure_ascii=False), encoding="utf-8")
    t = [("Ta", 0, .2), ("có", .25, .4), ("tài", .45, .6), ("liệu", .65, .8), ("mẫu", 1.1, 1.3), ("kết", 1.35, 1.5),
         ("quả", 1.55, 1.7), ("và", 1.75, 1.9), ("công", 1.95, 2.1), ("thức", 2.15, 2.3), ("Thì", 2.6, 2.75), ("ta", 2.8, 2.95),
         ("tạo", 3.0, 3.15), ("Cloth", 3.2, 3.5), ("Cloth", 3.8, 4.1), ("mở", 4.4, 4.6), ("Phục", 4.9, 5.1), ("vụ", 5.15, 5.3)]
    ws = [{"w": w, "s": s, "e": e} for w, s, e in t]
    moi, _, _ = dau_cau.ap(ws, D, np.full(600, -20.0), am_chua_het=False)
    m = [x["w"] for x in moi]
    if m[3] != "liệu,":
        miss.append(f"9a: không đặt phẩy theo kịch bản sau 'liệu': {m[3]}")
    if not m[9].endswith("."):
        miss.append(f"9a: kịch bản hết câu sau 'thức' mà không có dấu chấm: {m[9]}")
    if m[12].endswith(".") or m[13].endswith("."):
        miss.append(f"9a: chữ HOA của tên riêng ('Cloth' ×2) bị coi là đầu câu: {m[12]} {m[13]}")
    if not m[15].endswith("."):
        miss.append(f"9a: large-v3 mất dấu chấm nhưng chữ sau viết HOA ('mở ‖ Phục') → phải hết câu: {m[15]}")
    # ── 9b ──
    (D / "cut.json").write_text(json.dumps({"keep_ranges": [[0, 10]]}), encoding="utf-8")
    (D / "segments.json").write_text("[]", encoding="utf-8")
    (D / "_kt").mkdir()
    L = ["?  0:20.92  0.37s  GIỮA CÂU   nguồn   34.80–  35.15  'Claude' … 'khảo'  (dấu: large-v3)",
         "?  0:46.85  0.29s  GIỮA CÂU   nguồn   79.06–  79.74  'hoặc' … 'tắc'  [mối nối]  (dấu: kịch bản)",
         "?  0:53.05  0.25s  GIỮA CÂU   nguồn   98.10–  98.33  'code' … 'có'  (dấu: large-v3)",
         "?  0:57.00  0.45s  phẩy (DÀI) nguồn  100.00– 100.45  'a,' … 'b'"]
    d = kt.ghi_xu_ly(D, L, lambda x: True)
    if len(d["muc"]) != 3 or d["ma_cat"] != ma_cat(D) or "--tight" not in d["muc"][0]["lenh"]:
        miss.append(f"9b: ghi_xu_ly phải ra 3 mục GIỮA CÂU, đúng mã cắt, lệnh --tight dựng sẵn: {len(d['muc'])}")
    if not any("chưa quyết" in x for x in kt.kiem_xu_ly(D)):
        miss.append("9b: kiem_xu_ly không từ chối khi còn mục trống")
    f1, f2, f3 = (D / "_kt" / f"n{i}.txt" for i in (1, 2, 3))
    for f in (f1, f2, f3):
        f.write_text("nghe", encoding="utf-8")

    def dien(ds):
        x = json.loads((D / kt.XU_LY).read_text(encoding="utf-8"))
        for k, v in ds.items():
            x["muc"][k].update(v)
        (D / kt.XU_LY).write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")
    dien({0: dict(quyet="giu", ly_do="ngắt tự nhiên trước tên riêng", nghe=str(f1)),
          1: dict(quyet="giu", ly_do="Ngắt tự nhiên  trước tên riêng!", nghe=str(f2)),
          2: dict(quyet="giu", ly_do="lấy hơi giữa 2 vế", nghe=str(f2))})
    loi = kt.kiem_xu_ly(D)
    if not any("CÙNG lý do" in x for x in loi) or not any("CHUNG 1 file nghe" in x for x in loi):
        miss.append(f"9b: không từ chối giu cùng lý do / chung file nghe: {loi}")
    dien({1: dict(ly_do="chữ 'tắc' bật hơi, nghe liền"), 2: dict(nghe="")})
    if not any("mẩu nghe" in x for x in kt.kiem_xu_ly(D)):
        miss.append("9b: không từ chối 'giu' thiếu mẩu nghe riêng")
    dien({2: dict(quyet="sua", nghe="")})
    if not any("'sua'" in x for x in kt.kiem_xu_ly(D)):
        miss.append("9b: không từ chối 'sua' khi bản cắt chưa đổi")
    # vòng 2: timeline trôi (mốc bản cắt khác), cùng mốc nguồn ±0,03 s; 34.80 đã hết; 'sua' 98.10 VẪN còn
    (D / "cut.json").write_text(json.dumps({"keep_ranges": [[0, 9.5]]}), encoding="utf-8")
    if not any("mã cắt" in x for x in kt.kiem_xu_ly(D)):
        miss.append("9b: không từ chối khi bản cắt đổi sau lần kiem_tieng cuối")
    L2 = ["?  0:46.40  0.28s  GIỮA CÂU   nguồn   79.08–  79.74  'hoặc' … 'tắc'  [mối nối]",
          "?  0:52.60  0.24s  GIỮA CÂU   nguồn   98.12–  98.33  'code' … 'có'"]
    d2 = kt.ghi_xu_ly(D, L2, lambda x: True)
    a = {x["khoa"]: x for x in d2["muc"]}
    if a.get("79.08-79.74", {}).get("ly_do") != "chữ 'tắc' bật hơi, nghe liền" or a["79.08-79.74"].get("nghe") != str(f2):
        miss.append(f"9b: vòng 2 mất quyết định 'giu' cũ của mốc nguồn 79.06–79.74: {a.get('79.08-79.74')}")
    if a.get("98.12-98.33", {}).get("quyet") != "":
        miss.append("9b: mục 'sua' mà ngắt vẫn còn ở vòng 2 phải xóa quyết định (quyết lại)")
    if not any(x["khoa"] == "34.80-35.15" for x in d2["da_het"]):
        miss.append("9b: mục không còn ở vòng 2 phải chuyển da_het")
    # ── ghi_cong / ghi_tu_kiem ──
    G = TAM / "chot2_cong" / "_work"
    if G.parent.exists():
        shutil.rmtree(G.parent)
    G.mkdir(parents=True)
    (G / "kiem-duyet.json").write_text(json.dumps({"lich_su": []}), encoding="utf-8")
    dpc = lambda *a: subprocess.run([PY, S / "dieu_phoi.py", *a], capture_output=True, text=True, encoding="utf-8",
                                    errors="replace", env=env())
    r = dpc("ghi_cong", G, "--cong", "1", "--lan", "1", "--ket-qua", "completed")
    if r.returncode != 2:
        miss.append("ghi_cong không từ chối khi chưa có soat_c1_lan_1.md")
    (G / "soat_c1_lan_1.md").write_text("# cổng 1 lần 1", encoding="utf-8")
    r = dpc("ghi_cong", G, "--cong", "1", "--lan", "2", "--ket-qua", "completed")
    if r.returncode != 2:
        miss.append("ghi_cong không từ chối sai số lần (lần 2 khi mới có 0)")
    r = dpc("ghi_cong", G, "--cong", "1", "--lan", "1", "--ket-qua", "lỗi (2)", "--so-loi", "2")
    ls = json.loads((G / "kiem-duyet.json").read_text(encoding="utf-8"))["lich_su"]
    if r.returncode or not ls or ls[-1].get("cong") != 1 or ls[-1].get("soat") != 1 or ls[-1].get("so_loi") != 2:
        miss.append(f"ghi_cong không ghi đúng lich_su: {r.stdout[-200:]} {ls}")
    r = dpc("ghi_tu_kiem", G, "--ai", "sua-cat", "--loi", "1", "--da-sua", "1")
    if r.returncode != 2:
        miss.append("ghi_tu_kiem (sua-cat) không từ chối khi chưa có sua_cat_<k>.md")
    # ── han_muc.dau_phien: lùi tới khoảng nghỉ > 5' của PHIÊN CHÍNH (bỏ qua agent con) ──
    t0 = 1_800_000_000 // 60
    fs = {r"x\phien.jsonl": {"phut": {str(t0 + k): [1, 1.0] for k in (0, 1, 9, 10, 11, 12, 14, 16)}},
          r"x\phien\subagents\agent-a.jsonl": {"phut": {str(t0 + 13): [1, 1.0]}}}
    dp_ = han_muc.dau_phien(fs, (t0 + 16) * 60)
    if dp_ != (t0 + 9) * 60:
        miss.append(f"han_muc.dau_phien: phải ra phút +9 (nghỉ 8' trước đó), ra {(dp_ / 60) - t0:+.0f}")
    # ── chang_b + agent sửa cắt có mặt, dieu_phoi không còn SendMessage agent edit ──
    if not (S / "chang_b.py").exists() or "--tu" not in (S / "chang_b.py").read_text(encoding="utf-8"):
        miss.append("thiếu scripts/chang_b.py (chặng B 1 lệnh)")
    src = (S / "dieu_phoi.py").read_text(encoding="utf-8")
    if "SendMessage tới ĐÚNG agent edit" in src or "ytbg-sua-cat MỚI" not in src:
        miss.append("dieu_phoi còn gọi tiếp agent edit bằng SendMessage / không giao ytbg-sua-cat MỚI")
    if "ytbg-sua-cat" not in (SK / "SKILL.md").read_text(encoding="utf-8"):
        miss.append("SKILL.md chưa có agent ytbg-sua-cat")
    return miss


def chi_phi(name, giay):
    """17/11 — ĐO CHI PHÍ mỗi bài: thời gian + số dòng !! / ? + số ảnh phải xem trong báo cáo cổng (agent soát phải xem / nghe
    hết → tỉ lệ thuận với token). Ghi nối vào E:\\Claude YTB\\_bai_thu\\chi_phi.jsonl để so giữa các lần sửa skill."""
    import time as _t
    bc = sorted(TAM.rglob("cong*_bao_cao.md"), key=lambda p: p.stat().st_mtime)
    row = {"luc": _t.strftime("%Y-%m-%d %H:%M"), "bai": name, "giay": round(giay)}
    if bc and name in ("c1", "c2"):
        t = bc[-1].read_text(encoding="utf-8")
        row.update(bao_cao=bc[-1].name, dong_loi=t.count("\n!!"), dong_hoi=t.count("\n? "),
                   anh_xem=len(re.findall(r"^\s+\S+\.jpg", t, flags=re.M)),
                   moc_nghe=len(re.search(r"try \"[^\"]*\" ([\d.,]*)", t)[1].split(",")) if re.search(r"try \"[^\"]*\" ([\d.,]+)", t) else 0)
    with open(ROOT / "chi_phi.jsonl", "a", encoding="utf-8") as fp:
        fp.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def mau_final():
    """26/11 (Memory) — final mang thẻ bt709 + điểm ảnh đổi ma trận 601→709 vì ghép lấy nền face.mp4 (o_mat gắn bt709)
    và assemble ép bt709. Bản cắt tổng hợp smpte170m/pc + face.mp4 kiểu o_mat (bt709) + 1 clip ANIM → assemble build
    --nen <bản cắt> PHẢI ra đúng thẻ màu + dải của bản cắt và khung FACE không lệch mức sáng; chang_c PHẢI truyền --nen."""
    import numpy as np
    P = TAM / "mau_final" / "anim"
    if P.parent.exists():
        shutil.rmtree(P.parent)
    (P / "out").mkdir(parents=True)
    miss = []
    ff = ["ffmpeg", "-v", "error", "-y"]
    cut = P.parent / "cut_16x9_enh.mp4"
    tag = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "smpte170m", "-color_range", "pc"]
    subprocess.run(ff + ["-f", "lavfi", "-i", "testsrc2=s=256x144:r=30:d=1", "-f", "lavfi", "-i", "sine=f=440:d=1",
                         "-shortest", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuvj420p", *tag, "-c:a", "aac", cut],
                   check=True)
    subprocess.run(ff + ["-i", cut, "-c:v", "libx264", "-crf", "12", "-g", "30", "-bf", "0", "-pix_fmt", "yuv420p",
                         *tag, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                         "-c:a", "copy", P / "face.mp4"], check=True)          # đúng như o_mat (thẻ bt709 → đổi điểm ảnh)
    subprocess.run(ff + ["-f", "lavfi", "-i", "color=c=red:s=256x144:r=30:d=0.5", "-c:v", "libx264", "-pix_fmt", "yuvj420p",
                         "-colorspace", "bt470bg", P / "out" / "b02_slot.mp4"], check=True)
    (P / "beats.json").write_text(json.dumps([{"id": "b01", "label": "FACE", "f0": 0, "f1": 15},
                                              {"id": "b02", "label": "ANIM", "f0": 15, "f1": 30}]), encoding="utf-8")
    out = P / "out" / "final.mp4"
    r = subprocess.run([PY, SK / "remotion" / "cong-cu" / "assemble.py", "build", P, "--nen", cut, "-o", out],
                       env=env(), capture_output=True, text=True, encoding="utf-8")
    if r.returncode or not out.exists():
        return [f"assemble build --nen lỗi: {(r.stdout + r.stderr)[-200:]}"], out
    def pr(f):
        j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=color_space,color_primaries,color_transfer,color_range", "-of", "json",
                                       str(f)], capture_output=True, text=True, check=True).stdout)["streams"][0]
        return {k: j.get(k) for k in ("color_space", "color_primaries", "color_transfer", "color_range")}
    a, b = pr(cut), pr(out)
    if a != b:
        miss.append(f"final thẻ màu {b} ≠ bản cắt {a}")
    def y5(f):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", r"select=eq(n\,5)", "-frames:v", "1",
                              "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw[:256 * 144], np.uint8).astype(float).mean()
    d = y5(out) - y5(cut)
    if abs(d) > 0.6:
        miss.append(f"khung FACE lệch mức sáng {d:+.2f} so với bản cắt (đổi ma trận màu)")
    if '"--nen", W / "cut_16x9_enh.mp4"' not in (S / "chang_c.py").read_text(encoding="utf-8"):
        miss.append("chang_c.py không truyền --nen cut_16x9_enh.mp4 cho assemble build")
    return miss, out


def lat_cay():
    """26/11 (Memory) — luật 1 chủ kênh: "nếu chậu cây ở bên phải thì lật, nếu chậu cây ở bên trái thì k lật". Ảnh mẫu
    references/mau_chau_cay (cây trái = khung nguồn Memory, cây phải = khung nguồn video 09.11, không cây = phòng khác)."""
    import cv2
    import numpy as np
    sys.path.insert(0, str(S))
    import chau_cay
    import cong1
    import dieu_phoi
    M = SK / "references" / "mau_chau_cay"
    T = TAM / "lat_cay"
    T.mkdir(parents=True, exist_ok=True)
    miss = []
    for ten, can in (("cay_trai", "trai"), ("cay_phai", "phai"), ("khong_cay", None)):
        r = chau_cay.phan_tich(cv2.imdecode(np.fromfile(str(M / f"{ten}.jpg"), np.uint8), 1))
        if r["phia"] != can:
            miss.append(f"chau_cay ảnh {ten}: ra {r['phia']} (cần {can})")
    vid = {}
    for ten in ("cay_trai", "cay_phai", "khong_cay"):
        v = T / f"{ten}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(M / f"{ten}.jpg"), "-t", "6", "-r", "30",
                        "-vf", "scale=1280:720,format=yuv420p", "-c:v", "libx264", str(v)], check=True)
        vid[ten] = v
    for ten, can in (("cay_phai", True), ("cay_trai", False), ("khong_cay", None)):
        W = T / ten
        W.mkdir(exist_ok=True)
        cc, dong, hoi = dieu_phoi.quyet_lat(vid[ten], W)
        if cc["mirror"] is not can:
            miss.append(f"bat_dau (quyet_lat) {ten}: mirror {cc['mirror']} (cần {can})")
        if can is None and not any("CẦN HỎI" in h for h in hoi):
            miss.append("không thấy chậu cây mà bat_dau KHÔNG hỏi chủ kênh (CẦN HỎI)")
        if can is not None and (hoi or f'"mirror": {str(can).lower()}' not in dong
                                or ("LẬT GƯƠNG: CÓ" if can else "LẬT GƯƠNG: KHÔNG") not in dong):
            miss.append(f"lời giao edit ({ten}) không ghi đúng quyết định lật: {dong[:120]}")
        if not (W / "chau_cay.json").exists():
            miss.append(f"quyet_lat {ten} không ghi chau_cay.json")
    cc, dong, hoi = dieu_phoi.quyet_lat(vid["khong_cay"], T / "khong_cay", "khong")
    if hoi or cc["mirror"] is not False or "LẬT GƯƠNG: KHÔNG" not in dong:
        miss.append("--lat khong (chủ kênh trả lời) không được dùng khi script không rõ")
    # sau_edit: cut.json lệch quyết định → từ chối
    W = T / "cay_trai"
    (W / "cut.json").write_text(json.dumps({"mirror": True}), encoding="utf-8")
    if not dieu_phoi.loi_mirror(W, {"loai": "A", "mirror": False}):
        miss.append("sau_edit KHÔNG từ chối cut.json mirror true khi chậu cây bên trái (quyết false) — lỗi video Memory")
    (W / "cut.json").write_text(json.dumps({"mirror": False}), encoding="utf-8")
    if dieu_phoi.loi_mirror(W, {"loai": "A", "mirror": False}):
        miss.append("sau_edit từ chối nhầm cut.json đúng quyết định lật")
    # cổng 1 TC-10: bản cắt có cây bên PHẢI (nguồn cây trái mà bị lật / nguồn cây phải mà không lật) → !!
    R = cong1.Rep()
    cong1.tc10_chau_cay(R, T / "cay_trai", vid["cay_phai"], False, T / "c1a")
    if not any(m == "!!" and tc == "TC-10" and "PHẢI" in t for m, tc, t in R.rows):
        miss.append("cổng 1 KHÔNG bắt bản cắt có chậu cây bên PHẢI (lật sai hướng): " + str(R.rows)[:200])
    R = cong1.Rep()
    cong1.tc10_chau_cay(R, T / "cay_trai", vid["cay_trai"], False, T / "c1b")
    if any(m == "!!" for m, _, _ in R.rows):
        miss.append("cổng 1 báo nhầm bản cắt đúng (cây bên trái): " + str(R.rows)[:200])
    R = cong1.Rep()
    cong1.tc10_chau_cay(R, T / "cay_phai", vid["cay_trai"], False, T / "c1c")    # cây phải nguồn → quyết true, cut.json false
    if not any(m == "!!" and "≠ quyết theo chậu cây" in t for m, _, t in R.rows):
        miss.append("cổng 1 KHÔNG bắt cut.json mirror lệch chau_cay.json")
    sk = (SK / "SKILL.md").read_text(encoding="utf-8")
    if "THEO CHẬU CÂY" not in sk or '| CÓ (`"mirror": true`) | giữ nguyên gốc |' in sk:
        miss.append("SKILL.md §1 còn luật 'loại A luôn lật' / thiếu luật chậu cây")
    if "chau_cay.py" not in (SK / "agents" / "ytbg-edit.md").read_text(encoding="utf-8"):
        miss.append("agents/ytbg-edit.md chưa có luật lật theo chậu cây")
    if '{"A": " (lật gương)"' in (S / "dieu_phoi.py").read_text(encoding="utf-8"):
        miss.append("dieu_phoi.py còn lời giao 'loại A (lật gương)' cố định")
    return miss, T


def mat_de():
    """26/11 (Memory) — luật 2 chủ kênh: "Mặt đè lên khung minh họa => không bao giờ được tái diễn nữa". Project Remotion thử
    từ khuôn (ô mặt mặc định góc dưới PHẢI) + face.mp4 / chữ của bản v1: b02 = khung kiểu NEWS cũ x 416–1917 (lỗi Memory),
    b03 = khối vẽ NGOÀI <Stage> đúng chỗ ô mặt. Khuôn đúng: b02 sạch (Stage co nội dung sang trái), b03 → !! MAT. Khuôn kiểu cũ
    (KHUNG_AN_TOAN không co) → b02 → !! MAT + verify !! MAT. cong2 đọc MAT → !! TC-17."""
    K = SK / "remotion" / "khuon"
    VA = V1 / "_work" / "anim"
    P = TAM / "mat_de" / "anim"
    if P.exists():
        if (P / "node_modules").exists():
            os.rmdir(P / "node_modules")
        shutil.rmtree(P)
    shutil.copytree(K, P, ignore=lambda d, n: [x for x in n if Path(d) == K and x in ("node_modules", "public", "out", ".verify.cjs")])
    subprocess.run(["cmd", "/c", "mklink", "/J", str(P / "node_modules"), str(K / "node_modules")], check=True, capture_output=True)
    hard(VA / "face.mp4", P / "face.mp4")
    shutil.copy2(VA / "face_crop.json", P / "face_crop.json")
    (P / "_cut").mkdir(exist_ok=True)
    shutil.copy2(VA / "_cut" / "words_face.json", P / "_cut" / "words_face.json")
    (P / "_cut" / "da_khoa.txt").write_text("bài thử", encoding="utf-8")
    (P / "beats.json").write_text(json.dumps([
        {"id": "b01", "label": "FACE", "f0": 377, "f1": 437, "start": 0, "end": 2, "text": ""},
        {"id": "b02", "label": "ANIM", "kieu": "2D", "f0": 437, "f1": 497, "start": 2, "end": 4, "text": "", "anchors": []},
        {"id": "b03", "label": "ANIM", "kieu": "2D", "f0": 497, "f1": 557, "start": 4, "end": 6, "text": "", "anchors": []},
        {"id": "b04", "label": "FACE", "f0": 557, "f1": 617, "start": 6, "end": 8, "text": ""}]), encoding="utf-8")
    (P / "src" / "scenes").mkdir(exist_ok=True)
    (P / "src" / "scenes" / "Thu.tsx").write_text('''import React from "react";
import { Stage } from "../components/Stage";
// lỗi video Memory: khung NEWS x 416–1917 (tới sát mép phải) — khuôn phải tự co sang trái
export const B02NewsCu: React.FC = () => (
  <Stage id="b02"><div style={{ position: "absolute", left: 416, top: 70, width: 1501, height: 990, background: "#FFFFFF" }} /></Stage>);
// vẽ cạnh <Stage> (ngoài lớp nội dung) đúng chỗ ô mặt — phải bị bắt
export const B03NgoaiStage: React.FC = () => (
  <><Stage id="b03">{null}</Stage><div style={{ position: "absolute", left: 1600, top: 780, width: 300, height: 280, background: "#D97757" }} /></>);
''', encoding="utf-8")
    root = (P / "src" / "Root.tsx").read_text(encoding="utf-8")
    root = re.sub(r"const SCENES[^=]*=\s*\[[\s\S]*?\n\];", 'const SCENES: { id: string; beat: string; component: React.FC }[] = [\n'
                  '  { id: "B02NewsCu", beat: "b02", component: B02NewsCu },\n'
                  '  { id: "B03NgoaiStage", beat: "b03", component: B03NgoaiStage },\n];', root)
    (P / "src" / "Root.tsx").write_text('import { B02NewsCu, B03NgoaiStage } from "./scenes/Thu";\n' + root, encoding="utf-8")
    tmp = TAM / "tmp_node"
    tmp.mkdir(parents=True, exist_ok=True)
    e = dict(env(), TMP=str(tmp), TEMP=str(tmp))
    npm = "npm.cmd" if sys.platform == "win32" else "npm"

    def run(cmd):
        return subprocess.run(cmd, cwd=P, env=e, capture_output=True, text=True, encoding="utf-8", errors="replace")
    miss = []
    r = run([npm, "run", "sync"])
    if r.returncode:
        return [f"npm run sync lỗi: {(r.stdout + r.stderr)[-300:]}"], P
    r = run([npm, "run", "verify"])
    out = r.stdout + r.stderr
    if "khung nội dung an toàn x 24–1602" not in out or "!! MAT" in out:
        miss.append("verify (khuôn đúng): khung an toàn không né ô mặt góc dưới phải: "
                    + " | ".join(x for x in out.splitlines() if "MAT" in x or "an toàn" in x)[:300])

    def kiem():
        r = run(["node", "render_all.mjs", "--kiem-de", "b02,b03"])
        kj = P / "qa" / "kiem_de.json"
        if not kj.exists():
            return None, (r.stdout + r.stderr)[-400:]
        d = json.loads(kj.read_text(encoding="utf-8"))
        kj.unlink()
        return d, r.stdout

    kd, log = kiem()
    if kd is None:
        return miss + [f"render_all --kiem-de không chạy: {log}"], P
    mat = [g for g in kd["loi"] if g["loai"] == "MAT" and g["m"] == "!!"]
    if [g for g in mat if g["b"] == "b02"]:
        miss.append(f"khuôn đúng mà khung NEWS kiểu cũ (x 416–1917) VẪN giao ô mặt: {[g for g in mat if g['b'] == 'b02'][0]}")
    if not [g for g in mat if g["b"] == "b03"]:
        miss.append("kiem_de KHÔNG bắt khối vẽ ngoài <Stage> đè ô mặt (b03): " + str(log)[-200:])
    if any(g["loai"] == "MAT" and g["m"] != "!!" for g in kd["loi"]):
        miss.append("kiem_de báo MAT bằng '?' — luật cứng phải là !!")
    if set(kd.get("canh", [])) != {"b02", "b03"}:
        miss.append(f"kiem_de chỉ đo cảnh {kd.get('canh')} — phải đo MỌI cảnh ANIM (2D cũng phải đo ô mặt)")
    # khuôn kiểu CŨ (trước 26/11): nội dung không co → khung NEWS x 416–1917 PHẢI bị bắt (!! MAT ở kiem_de + verify)
    (P / "src" / "lib" / "khung_an_toan.ts").write_text(
        'export const LE_MAT = 32;\nexport const KHUNG_AN_TOAN = { s: 1, w: 1920, h: 1080, x: 0, y: 0 };\n'
        'export const raKhung = (x: number, y: number): [number, number] => [x, y];\n', encoding="utf-8")
    r = run([npm, "run", "verify"])
    if "!! MAT: khung nội dung an toàn GIAO ô mặt" not in r.stdout + r.stderr:
        miss.append("verify KHÔNG bắt khuôn không co nội dung khi ô mặt góc dưới phải")
    kd, log = kiem()
    if kd is None or not [g for g in kd["loi"] if g["b"] == "b02" and g["loai"] == "MAT" and g["m"] == "!!"]:
        miss.append("kiem_de KHÔNG bắt khung NEWS x 416–1917 đè ô mặt góc dưới phải (lỗi video Memory): " + str(log)[-200:])
    # tiêu chí cổng 2 + cong2.py đọc MAT thành TC-17 + chang_c đồng bộ lõi khuôn
    nk = (SK / "kinh-nghiem" / "nhat-ky.md").read_text(encoding="utf-8")
    if "KHÔNG BAO GIỜ đè" not in nk or "--kiem-de" not in nk:
        miss.append("nhat-ky.md: tiêu chí cổng 2 chưa có luật cứng ô mặt không đè minh họa (kiem_de mọi cảnh)")
    if 'add("!!", "TC-17", f"MẶT ĐÈ MINH HỌA' not in (S / "cong2.py").read_text(encoding="utf-8"):
        miss.append("cong2.py không đẩy dòng MAT của kiem_de thành !! TC-17")
    if "dong_bo_loi(P)" not in (S / "chang_c.py").read_text(encoding="utf-8"):
        miss.append("chang_c.py không đồng bộ lõi khuôn (Stage / kiem_de) vào project anim của video")
    return miss, P


def main():
    import time as _t
    sys.stdout.reconfigure(encoding="utf-8")
    want = [x for x in sys.argv[1:] if not x.startswith("--")] or ["c1", "c2", "kho", "thu_tu", "chang_a", "cong_cu", "mau_final", "lat_cay", "mat_de"]
    reuse = "--dung-lai" in sys.argv
    if not reuse and TAM.exists():
        shutil.rmtree(TAM)
    bad = 0
    for name in want:
        t0 = _t.time()
        miss, rep = {"c1": lambda: c1(reuse), "c2": c2, "kho": kho, "thu_tu": thu_tu, "chang_a": chang_a, "cong_cu": cong_cu,
                      "mau_final": mau_final, "lat_cay": lat_cay, "mat_de": mat_de}[name]()
        cp = chi_phi(name, _t.time() - t0)
        bad += len(miss)
        print(f"{'ĐẠT ' if not miss else '!! THIẾU'} bài thử {name}: " + ("bắt đủ lỗi biết trước" if not miss else f"{len(miss)} lỗi không bị bắt")
              + f"  ({rep})")
        print("   chi phí: " + " · ".join(f"{k} {v}" for k, v in cp.items() if k not in ("luc", "bai")))
        for m in miss:
            print(f"   !! {m}")
    print("bai_thu: " + ("BẮT ĐỦ — script cổng dùng được" if not bad else f"{bad} lỗi biết trước KHÔNG bị bắt — sửa script rồi chạy lại"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
