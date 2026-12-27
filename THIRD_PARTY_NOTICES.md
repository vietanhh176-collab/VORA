# VORA · Third-party notices

Apache-2.0 covers VORA source. Dependencies and weights are installed separately and retain their own terms. No third-party wheels, binaries or weights are included in this source distribution.

## Models / Mô hình

- [OpenAI Whisper](https://github.com/openai/whisper) and the [large-v3-turbo CTranslate2 conversion](https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo) · MIT. Preserve the respective copyright and license notices if redistributing.
- [Gipformer 1.5 68M RNN-T](https://huggingface.co/g-group-ai-lab/gipformer1.5-68M-rnnt) by G-Group AI Lab · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Optional, separately obtained, noncommercial use only unless separately authorized. VORA does not modify or distribute these weights. If sharing under this license, give credit, link the license and indicate changes.
- Giấy phép Apache 2.0 không thay thế giấy phép mô hình. Không dùng Gipformer 1.5 cho mục đích thương mại khi chưa có quyền riêng. Người dùng tự kiểm tra điều khoản của phiên bản tải về.

## Runtime dependencies

| Component | License information |
| --- | --- |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT |
| [NumPy](https://numpy.org/doc/stable/license.html) | BSD-3-Clause and bundled component terms |
| [sounddevice](https://github.com/spatialaudio/python-sounddevice) | MIT |
| [webrtcvad-wheels](https://pypi.org/project/webrtcvad-wheels/) | MIT wrapper and WebRTC BSD terms |
| [PyAV](https://github.com/PyAV-Org/PyAV) | BSD-3-Clause. FFmpeg terms depend on the build |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Apache-2.0, optional |

Selected indirect dependencies include CTranslate2 and ONNX Runtime (MIT), tokenizers and huggingface_hub (Apache-2.0), and tqdm (MPL-2.0 and MIT). Check the notices shipped with the versions you install. Review all bundled components separately before distributing an installer or executable.
