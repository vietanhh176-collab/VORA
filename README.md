# VORA

**Vietnamese Offline Recognition Assistant** · [English](README.en.md)

Tác giả và người duy trì **Vietanhtg (Hoàng Việt Anh)** · [@vietanhh176-collab](https://github.com/vietanhh176-collab)  
© 2026 Hoàng Việt Anh (Vietanhtg)

VORA chuyển lời nói tiếng Việt thành văn bản trên Windows. Bạn có thể đọc từ mic hoặc tệp âm thanh. Sau khi cài thư viện và tải mô hình, VORA chạy trên máy, không cần khóa API.

## Cài đặt

Dùng Python 3.12 64-bit. Mở PowerShell trong thư mục chứa `vora.py`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest
```

Chuẩn bị mô hình Whisper đa ngôn ngữ định dạng CTranslate2, ví dụ [Whisper large-v3 turbo](https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/tree/main). Tải trọn thư mục mô hình vào `models/turbo`, gồm cả từ vựng, cấu hình, `model.bin` và `tokenizer.json`. Mô hình không đi kèm mã nguồn. Có thể dùng mô hình nhỏ hơn trên CPU bằng cách đổi đường dẫn.

## Chạy thử

```powershell
.\.venv\Scripts\python.exe -X utf8 vora.py --model models/turbo --mic --short
.\.venv\Scripts\python.exe -X utf8 vora.py --model models/turbo --file sample.wav
```

Tự chuẩn bị tệp âm thanh hoặc cho phép Windows truy cập mic. Nhấn Ctrl+C để dừng. VORA đọc kênh âm thanh đầu tiên của tệp. Mặc định chạy CPU. Dùng `--device cuda` nếu đã cấu hình [CUDA và cuDNN phù hợp với faster-whisper](https://github.com/SYSTRAN/faster-whisper#gpu).

## Cách xử lý

- Tách lời nói thành khung 10 ms ở 16 kHz, điều chỉnh ngưỡng theo tiếng nền và giữ âm đầu.
- Chờ 520 ms khi ngắt lời. Mỗi đoạn dài tối đa 28 giây. `--short` giảm ngưỡng từ 180 xuống 120 ms lời nói, có thể nhận thêm tiếng nền.
- Lọc đoạn ít tin cậy, chuẩn hóa dấu tiếng Việt theo Unicode NFC. Dấu `[?]` báo cần kiểm tra lại, đặc biệt với từ phủ định và chữ số. Các lỗi khác vẫn có thể xảy ra.

### Đối chiếu bằng Gipformer (tùy chọn)

Cài thêm `.\.venv\Scripts\python.exe -m pip install sherpa-onnx`. Chuẩn bị mô hình transducer tương thích [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) với `encoder.onnx`, `decoder.onnx`, `joiner.onnx`, `tokens.txt`. Thêm `--gip models/gipformer` vào lệnh chạy. Dòng ↳ hiển thị bản chép thứ hai khi có khác biệt. Chế độ này dùng thêm RAM và thời gian.

## Phạm vi và quyền riêng tư

VORA in văn bản ra terminal, không tự lưu bản ghi hay điều khiển máy. Lịch sử terminal có thể còn chứa nội dung đã nói. Không có nhận diện chủ giọng, từ đánh thức hoặc chống vọng loa. Kiểm thử tự động dùng dữ liệu giả. Chưa có đánh giá độ chính xác độc lập.

## Giấy phép và phiên bản

**v0.1.0-alpha** · Kiểm tra bằng lệnh `python vora.py --version`.

Mã nguồn VORA được phát hành theo [Apache License 2.0](LICENSE). Kho này không chứa trọng số mô hình. Whisper Turbo dùng giấy phép MIT. **Gipformer 1.5 chỉ dành cho mục đích phi thương mại theo CC BY-NC 4.0**, trừ khi được cấp quyền riêng. Tham số `--gip` là tùy chọn. Để dùng thương mại mà không có quyền riêng với Gipformer, hãy bỏ tham số này và chọn mô hình được cấp phép phù hợp.

[Giấy phép bên thứ ba](THIRD_PARTY_NOTICES.md) · [Đóng góp](CONTRIBUTING.md) · [Bảo mật](SECURITY.md)
