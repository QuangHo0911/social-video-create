# Quy Tắc Chuẩn Hóa Phát Âm Cho VieNeu-TTS `Đức Trí` (Việt–Anh Song Ngữ)

Giọng mặc định **`Đức Trí`** (`Nam · Nam · Phong cách đọc truyện`, VieNeu-TTS v3 Turbo ONNX CPU) đọc tự nhiên tiếng Việt giọng miền Nam cùng các cụm từ tiếng Anh phổ biến trên một giọng duy nhất. Tuy nhiên, một số chữ cái đơn đứng riêng và từ viết tắt có thể bị `sea-g2p` đọc theo âm Việt nếu không chuẩn hóa.

## 1. Bảng Chuyển Đổi Đã Kiểm Chứng (`displayText` → `ttsText`)

| Trên màn hình (`displayText`) | Trong `ttsText` gửi VieNeu-TTS | Ghi chú |
| :--- | :--- | :--- |
| `M Village` | `Em Village` | Đọc `"M"` riêng lẻ dễ bị thành `"Mờ Village"` — viết `"Em Village"` cho ra âm tiếng Anh mượt. |
| `USD` | `USD` | Viết trần không chấm giúp VieNeu-TTS đọc mượt `"yoo-es-dee"`. |
| `AI` | `A.I.` | Chèn dấu chấm để tránh đọc theo âm Việt `"a-y"`. |
| `QC` | `Q.C.` | Chèn dấu chấm để đọc từng chữ tiếng Anh. |
| `SLA` | `S.L.A.` | Chèn dấu chấm để đọc từng chữ tiếng Anh. |
| `UI` / `UX` | `U.I.` / `U.X.` | Chèn dấu chấm để đọc từng chữ tiếng Anh. |
| `API` | `A.P.I.` | Chèn dấu chấm để đọc từng chữ tiếng Anh. |
| `KPI` / `OKR` | `K.P.I.` / `O.K.R.` | Chèn dấu chấm để đọc từng chữ tiếng Anh. |
| `%` (vd `8-10%`, `30%`) | `tám đến mười phần trăm`, `ba mươi phần trăm` | Tránh đọc nhầm sang `"percent"` trong câu tiếng Việt. |

## 2. Ghi Chú `ttsStyle` (Nhịp Kể & Hậu Kiểm)
Mặc dù VieNeu-TTS v3 Turbo điều khiển ngữ điệu chủ yếu qua dấu câu và chính tả trong `ttsText`, `ttsStyle` vẫn bắt buộc có để ghi lại:
- sắc thái cảm xúc (vd: ấm áp, chậm rãi, nhấn nhẹ ở thông điệp chính),
- từ tiếng Anh/tên riêng cần **nghe kiểm tra thật bằng `read_file`** ở chặng `video-voice-score`.

## 3. Lưu Ý Ngắt Nhịp Nội Cảnh
- Dùng dấu gạch ngang dài `—` hoặc dấu phẩy `,` tại vị trí muốn giọng `Đức Trí` nghỉ ~250–400ms.
- Các vị trí nghỉ này sẽ được `video-voice-score` tự động dò bằng `find_split_pause()` để kích hoạt hoạt ảnh giữa cảnh (`vo2`, `c2`, `gap`, `p2`).
