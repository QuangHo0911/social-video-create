# Quy Tắc Chuẩn Hóa Phát Âm Cho Gemini TTS `Bodi` (Việt–Anh Song Ngữ)

Giọng **`Bodi`** (`Quiet and intimate · Low pitch`, masculine) của Gemini TTS đọc tự nhiên cả tiếng Việt lẫn cụm từ tiếng Anh trên cùng một giọng mà không cần tách 2 giọng. Tuy nhiên, các **từ viết tắt chữ cái tiếng Anh (acronyms)** đặt cạnh chữ tiếng Việt có thể bị đọc theo âm tiếng Việt nếu không chuẩn hóa.

## 1. Bảng Chuyển Đổi Bắt Buộc (`displayText` → `ttsText`)

| Trên màn hình (`displayText`) | Trong `ttsText` gửi Gemini TTS | Ghi chú bắt buộc trong `ttsStyle` |
| :--- | :--- | :--- |
| `AI` | `A.I.` | `Pronounce 'A.I.' strictly in English as 'ay-eye' (NOT Vietnamese 'a-y').` |
| `QC` | `Q.C.` | `Pronounce 'Q.C.' strictly in English as 'kyoo-see'.` |
| `SLA` | `S.L.A.` | `Pronounce 'S.L.A.' strictly in English as 'es-el-ay'.` |
| `UI` / `UX` | `U.I.` / `U.X.` | `Pronounce 'U.I.' as 'yoo-eye' and 'U.X.' as 'yoo-eks'.` |
| `API` | `A.P.I.` | `Pronounce 'A.P.I.' in English as 'ay-pee-eye'.` |
| `B2B` / `B2C` | `B2B` / `B2C` | `Pronounce 'B2B' strictly in English as 'bee-to-bee' (NOT Vietnamese 'bê hai bê').` |
| `KPI` / `OKR` | `K.P.I.` / `O.K.R.` | `Pronounce letters cleanly in English.` |
| `%` (vd `20%`, `30%`) | `20 phần trăm`, `30 phần trăm` | Tránh đọc nhầm sang `"percent"` khi câu đang nói tiếng Việt. |

## 2. Mẫu `BASE_STYLE` Đã Kiểm Chứng

```text
Speak naturally in Vietnamese like a thoughtful product designer telling a real work story
to a friend over coffee: warm, grounded, conversational, clear pacing with natural breathing pauses
(never robotic or news-anchor). Pronounce all English words and acronyms cleanly in natural English
within the same warm voice.
```

## 3. Lưu Ý Ngắt Nhịp Nội Cảnh
- Dùng dấu gạch ngang dài `—` hoặc dấu phẩy `,` tại vị trí muốn giọng `Bodi` nghỉ ~250–400ms.
- Các vị trí nghỉ này sẽ được `video-bodi-voice-score` tự động dò bằng `find_split_pause()` để kích hoạt hoạt ảnh giữa cảnh (`vo2`, `c2`, `gap`, `p2`).
