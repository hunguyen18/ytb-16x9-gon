#!/usr/bin/env python3
r"""dem_whisper — LƯU ĐỆM NHẬN GIỌNG theo MÃ BĂM TIẾNG (bước 4, 18/11).

A/B IMG_0166: cùng một đoạn tiếng bị nhận giọng 4–5 lần (edit tự kiểm, cong1 của edit, cong1 của cổng, try …). Từ giờ
mọi lần nhận giọng của skill đi qua đây: khóa = sha256(PCM 16 kHz mono float32 + tên model + tham số transcribe) →
cùng đoạn tiếng + cùng cách nghe thì đọc lại kết quả cũ, KHÔNG nạp model, KHÔNG chạy GPU.

Dùng ở: sm_overlay.py transcribe (subs.py nghe/build, cong1.py large-v3 cả bài, dieu_phoi bat_dau), seg_qa.py isolate
(kiem_tieng.py --isolate, cong1.py), cut_qa.py (try, try --dao, repeats, listen, medwords).

  from dem_whisper import MoHinhDem
  m = MoHinhDem("large-v3", nap)          # nap() → WhisperModel, CHỈ gọi khi trượt đệm
  segs, _ = m.transcribe(<đường dẫn | np.float32 16 kHz>, language="vi", ...)   # như faster-whisper (.start .end .text .words)

Đệm ở E:\Claude YTB\_dem_whisper_gon\ (RIÊNG skill gọn — không dùng chung đệm với ytb-16x9) (đổi bằng biến YTB_DEM_WHISPER; tắt hẳn: YTB_KHONG_DEM=1).
  python dem_whisper.py           # in số mục + dung lượng đệm
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

DEM = Path(os.environ.get("YTB_DEM_WHISPER", r"E:\Claude YTB\_dem_whisper_gon"))
THONG_KE = {"trung": 0, "truot": 0}
SR = 16000


def pcm16k(src):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def khoa(x, ten, kw):
    h = hashlib.sha256(np.ascontiguousarray(x, np.float32).tobytes())
    h.update(json.dumps({"model": ten, **{k: v for k, v in kw.items()}}, sort_keys=True, default=str).encode())
    return h.hexdigest()


def _obj(data):
    return [NS(start=s["start"], end=s["end"], text=s["text"],
               words=[NS(word=w["word"], start=w["start"], end=w["end"], probability=w.get("probability", 0)) for w in s["words"]]
               if s.get("words") is not None else None) for s in data]


def transcribe(nap, audio, ten, **kw):
    """nap() → model (chỉ gọi khi trượt đệm). audio: đường dẫn file hoặc mảng float32 16 kHz. Trả (segments, None)."""
    x = pcm16k(audio) if isinstance(audio, (str, Path)) else np.asarray(audio, np.float32)
    if os.environ.get("YTB_KHONG_DEM"):
        k, f = None, None
    else:
        k = khoa(x, ten, kw)
        f = DEM / k[:2] / f"{k}.json"
        if f.exists():
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                THONG_KE["trung"] += 1
                return _obj(data), None
            except ValueError:
                pass
    segs, _ = nap().transcribe(x, **kw)
    data = [{"start": float(s.start), "end": float(s.end), "text": s.text,
             "words": [{"word": w.word, "start": float(w.start), "end": float(w.end), "probability": float(getattr(w, "probability", 0))}
                       for w in s.words] if getattr(s, "words", None) is not None else None} for s in segs]
    THONG_KE["truot"] += 1
    if f is not None:
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, f)
        except OSError:
            pass                                    # ổ E: không ghi được → vẫn trả kết quả, chỉ mất đệm
    return _obj(data), None


class MoHinhDem:
    """Bọc model faster-whisper: .transcribe() đi qua đệm; model chỉ nạp ở lần trượt đầu tiên."""

    def __init__(self, ten, nap):
        self.ten, self._nap, self._m = ten, nap, None

    def _lay(self):
        if self._m is None:
            self._m = self._nap()
        return self._m

    def transcribe(self, audio, **kw):
        return transcribe(self._lay, audio, self.ten, **kw)


def dong_thong_ke(ten=""):
    return f"đệm nhận giọng{(' ' + ten) if ten else ''}: dùng lại {THONG_KE['trung']} · nghe mới {THONG_KE['truot']}"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    fs = list(DEM.rglob("*.json")) if DEM.exists() else []
    print(f"{DEM}: {len(fs)} mục · {sum(f.stat().st_size for f in fs) / 1e6:.1f} MB")
