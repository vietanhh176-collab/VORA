# VORA

**Vietnamese Offline Recognition Assistant** · [Tiếng Việt](README.md)

Created and maintained by **Vietanhtg (Hoàng Việt Anh)** · [@vietanhh176-collab](https://github.com/vietanhh176-collab)  
© 2026 Hoàng Việt Anh (Vietanhtg)

Transcribe Vietnamese speech from a microphone or a local file on Windows. After dependencies and weights are installed, recognition runs locally without an API key.

## Quick start

Use 64-bit Python 3.12 and PowerShell. Save a complete multilingual CTranslate2 Whisper model such as [large-v3 turbo](https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/tree/main) under `models/turbo`, including its vocabulary, configuration, weights and tokenizer.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest
.\.venv\Scripts\python.exe -X utf8 vora.py --model models/turbo --mic --short
.\.venv\Scripts\python.exe -X utf8 vora.py --model models/turbo --file sample.wav
```

Supply your own file. Press Ctrl+C to stop the microphone. CPU is the default. For `--device cuda`, follow the [faster-whisper GPU instructions](https://github.com/SYSTRAN/faster-whisper#gpu).

## Recognition

WebRTC VAD uses 10 ms frames with an adaptive noise threshold, pre-roll and a 520 ms pause. Segments are capped at 28 seconds. The `--short` option reduces the minimum voiced duration from 180 to 120 ms and may increase false positives.

Optional second pass: install `sherpa-onnx` in the same environment and add `--gip models/gipformer` with compatible 16 kHz transducer files (encoder, decoder and joiner ONNX files plus tokens.txt). The second result appears after ↳ when different. Review lines marked [?], especially negations and digits. Unmarked results can also be wrong.

Output goes to the terminal and may remain in its history. The program does not save recordings, execute commands, verify speakers or cancel speaker echo. Tests use synthetic data. No independent accuracy benchmark is available.

## License and release

**v0.1.0-alpha** · Run `python vora.py --version` to check the version.

VORA source code is licensed under the [Apache License 2.0](LICENSE). No model weights are bundled. Whisper Turbo is MIT licensed. Optional **Gipformer 1.5 is restricted to noncommercial use under CC BY-NC 4.0** unless separately authorized. For commercial use without separate permission, omit `--gip` and choose appropriately licensed weights.

[Third-party notices](THIRD_PARTY_NOTICES.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)
