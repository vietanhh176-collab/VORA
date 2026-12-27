# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Hoàng Việt Anh (Vietanhtg)
# VORA - Vietnamese Offline Recognition Assistant
# Author: Vietanhtg (Hoàng Việt Anh)
# GitHub: https://github.com/vietanhh176-collab
import tempfile
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
from vora import Engine, Segment, file_frames, normalize, reconcile, require


def row(text, probability=0.01):
    return SimpleNamespace(text=text, no_speech_prob=probability, avg_logprob=-.25)


class Tests(unittest.TestCase):
    def test_unicode(self):
        self.assertEqual(normalize("  tie\u0302\u0301ng   Việt "), "tiếng Việt")

    def test_negation(self):
        result = reconcile([row("đừng", .95), row("mở cửa")])
        self.assertTrue(result.review)

    def test_numbers(self):
        self.assertTrue(reconcile([row("5 phút")], "15 phút").review)
        self.assertFalse(reconcile([row("5 phút")], "5 phút").review)

    def test_silence(self):
        engine = Engine.__new__(Engine)
        self.assertFalse(engine.listen(np.zeros(16000)).text)
        segment = Segment()
        for _ in range(150):
            self.assertIsNone(segment.feed(bytes(320)))

    def test_frame(self):
        with self.assertRaises(ValueError):
            Segment().feed(bytes(319))

    def test_pause(self):
        seg = Segment(short=True)
        seg.vad = Mock()
        seg.vad.is_speech.return_value = True
        voice = np.full(160, 1800, dtype="<i2").tobytes()
        for f in [voice]*7 + [bytes(320)]*40 + [voice]*7 + [bytes(320)]*51:
            self.assertIsNone(seg.feed(f))
        self.assertIsNotNone(seg.feed(bytes(320)))

    def test_local_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "silence.wav"
            with wave.open(str(path), "wb") as f:
                f.setparams((1, 2, 16000, 0, "NONE", "NONE"))
                f.writeframes(bytes(3200))
            self.assertEqual(len(list(file_frames(path))), 90)

    def test_no_download(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                require(Path(tmp), ["tokenizer.json"])
