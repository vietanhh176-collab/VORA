# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Hoàng Việt Anh (Vietanhtg)
# VORA - Vietnamese Offline Recognition Assistant
# Author: Vietanhtg (Hoàng Việt Anh)
# GitHub: https://github.com/vietanhh176-collab
"""Offline Vietnamese transcription. No assistant actions or persistent audio."""
import argparse
from collections import deque
from dataclasses import dataclass
import os
from pathlib import Path
import queue
import re
import sys
import unicodedata

import numpy as np
import webrtcvad

__version__ = "0.1.0-alpha"
RATE = 16000
FRAME = 160
NEG = re.compile(r"\b(không|đừng|khỏi|chớ|khoan|thôi|hủy|cấm)\b", re.I)


class Segment:
    """10 ms mono PCM16 frames, adaptive noise floor and pre-roll."""

    def __init__(self, short=False):
        self.vad = webrtcvad.Vad(2)
        self.pre = deque(maxlen=80)
        self.frames = []
        self.floor = .0007
        self.quiet = self.voiced = 0
        self.minimum = 12 if short else 18

    def feed(self, raw):
        if len(raw) != FRAME * 2:
            raise ValueError("Expected 160 PCM16 samples")
        x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
        rms = float(np.sqrt(np.mean(x * x)))
        speech = self.vad.is_speech(raw, RATE) and rms > max(.0014, self.floor * 1.9)
        if not speech and not self.frames:
            self.floor = .97 * self.floor + .03 * min(.015, rms)
            self.pre.append(x)
            return None
        if speech:
            if not self.frames:
                look = list(self.pre)
                start = max(0, len(look) - 22)
                while start and np.max(np.abs(look[start - 1])) > .003:
                    start -= 1
                self.frames.extend(look[start:])
                self.pre.clear()
            self.voiced += 1
            self.quiet = 0
        else:
            self.quiet += 1
        self.frames.append(x)
        if self.quiet >= 52 or len(self.frames) >= 2800:
            trim = max(0, self.quiet - 12)
            result = None
            if self.voiced >= self.minimum:
                result = np.concatenate(self.frames[:len(self.frames) - trim])
            self.frames.clear()
            self.voiced = self.quiet = 0
            return result
        return None


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


@dataclass(frozen=True)
class Transcript:
    text: str
    alternative: str = ""
    review: bool = False


def reconcile(rows, alternative=""):
    raw = normalize(" ".join(r.text for r in rows))
    text = normalize(" ".join(r.text for r in rows
                              if r.no_speech_prob < .6 and r.avg_logprob > -1.15))
    alt = normalize(alternative)
    def neg(s):
        return NEG.findall(s.casefold())

    review = neg(raw) != neg(text) or bool(raw and not text)
    if alt:
        def numbers(s):
            return re.findall(r'\d+', s)

        review |= neg(alt) != neg(text) or numbers(alt) != numbers(text)
    if text.casefold().strip(" .,!") == "cảm ơn các bạn đã theo dõi":
        review = True
    return Transcript(text or alt, alt, review or bool(alt and not text))


def require(folder, files):
    for name in files:
        if not (folder / name).is_file():
            raise FileNotFoundError("Thiếu tệp mô hình " + name)


class Engine:
    def __init__(self, model, device="cpu", gip=None):
        from faster_whisper import WhisperModel
        folder = Path(model).resolve()
        require(folder, ["model.bin", "config.json", "tokenizer.json"])
        if device == "cuda" and os.name == "nt":
            for component in ("cublas", "cudnn"):
                lib = Path(sys.prefix) / "Lib/site-packages/nvidia" / component / "bin"
                if lib.is_dir():
                    os.environ["PATH"] = str(lib) + os.pathsep + os.environ["PATH"]
        self.model = WhisperModel(str(folder), device=device, local_files_only=True,
                                  compute_type="int8" if device == "cpu" else "int8_float16",
                                  cpu_threads=4)
        self.second = None
        if gip:
            import sherpa_onnx
            root = Path(gip)
            files = dict(encoder="encoder.onnx", decoder="decoder.onnx",
                         joiner="joiner.onnx", tokens="tokens.txt")
            require(root, files.values())
            self.second = sherpa_onnx.OfflineRecognizer.from_transducer(
                **{key: str(root / name) for key, name in files.items()},
                provider="cpu", num_threads=2, feature_dim=80, sample_rate=RATE,
                decoding_method="greedy_search")

    def listen(self, samples):
        x = np.ascontiguousarray(samples, dtype=np.float32)
        if x.ndim != 1 or not np.isfinite(x).all():
            raise ValueError("Expected finite mono float samples at 16 kHz")
        if x.size < FRAME or np.sqrt(np.mean(x*x)) < .0014:
            return Transcript("")
        rows, _ = self.model.transcribe(x, language="vi", beam_size=5,
            condition_on_previous_text=False, temperature=0,
            compression_ratio_threshold=2.1, log_prob_threshold=None,
            no_speech_threshold=None, vad_filter=False)
        alt = ""
        if self.second:
            stream = self.second.create_stream()
            stream.accept_waveform(RATE, x)
            self.second.decode_stream(stream)
            alt = stream.result.text
        return reconcile(list(rows), alt)


def file_frames(path):
    import av
    if not path.is_file():
        raise FileNotFoundError("Không tìm thấy tệp âm thanh")
    resampler = av.AudioResampler(format="s16", layout="mono", rate=RATE)
    pending = b""
    with path.open("rb") as source, av.open(source) as media:
        if not media.streams.audio:
            raise ValueError("Tệp không chứa âm thanh")
        from itertools import chain
        for frame in chain(media.decode(audio=0), [None]):
            if frame is not None:
                frame.pts = None
            for block in resampler.resample(frame):
                pcm = pending + block.to_ndarray().astype("<i2").tobytes()
                end = len(pcm) - len(pcm) % (FRAME * 2)
                for i in range(0, end, FRAME * 2):
                    yield pcm[i:i + FRAME * 2]
                pending = pcm[end:]
    if pending:
        yield pending.ljust(FRAME * 2, b"\0")
    for _ in range(80):
        yield bytes(FRAME * 2)


def mic_frames():
    import sounddevice as sd
    frames = queue.Queue(maxsize=1500)
    lost = False

    def callback(data, count, timing, status):
        nonlocal lost
        if status or frames.full():
            lost = True
        else:
            frames.put_nowait(bytes(data))

    with sd.RawInputStream(samplerate=RATE, channels=1, dtype="int16",
                           blocksize=FRAME, callback=callback):
        while True:
            if lost:
                raise RuntimeError("Mất mẫu mic. Hãy thử mô hình nhỏ hơn.")
            try:
                yield frames.get(timeout=.25)
            except queue.Empty:
                continue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="VORA " + __version__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--gip", type=Path)
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--short", action="store_true")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--mic", action="store_true")
    source.add_argument("--file", type=Path)
    args = parser.parse_args()
    engine = Engine(args.model, args.device, args.gip)
    segment = Segment(args.short)
    frames = mic_frames() if args.mic else file_frames(args.file)
    if args.mic:
        print("Đang nghe. Ctrl+C để dừng.", file=sys.stderr)
    for frame in frames:
        sample = segment.feed(frame)
        if sample is not None:
            result = engine.listen(sample)
            if result.text:
                print(("[?] " if result.review else "") + result.text, flush=True)
                if result.alternative and result.alternative != result.text:
                    print("  ↳", result.alternative, flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
