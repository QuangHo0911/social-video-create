# Soft Gate Checklist — `video-bodi-voice-score`

**BẮT BUỘC mở `vo-check.mp3` bằng `read_file` và nghe trực tiếp** trước khi đánh dấu `listeningAuditPassed: true`:

1. [ ] **Phát âm tiếng Việt tự nhiên:** Đúng 6 thanh điệu, ngắt hơi tự nhiên kiểu kể chuyện gần gũi, không bị âm giọng máy hay đọc sai từ ghép.
2. [ ] **Phát âm tiếng Anh & từ viết tắt chuẩn:** Mọi từ tiếng Anh (`Service Blueprint`, `capture`, `skill`, `buffer`, `Line of Visibility`, `Back Office`...) và mọi viết tắt (`A.I.`, `Q.C.`, `B2B`, `S.L.A.`) đều phát âm chuẩn tiếng Anh trên cùng một giọng **Bodi** liền mạch.
3. [ ] **Đồng nhất màu giọng giữa 2 model Free Tier:** Nếu có câu dùng `gemini-3.8-flash-tts` và câu dùng `gemini-3.8-flash-lite-tts`, độ liền mạch âm sắc và âm lượng khớp nhau.
4. [ ] **Nhạc nền & Hard Silence Drop đúng cảm xúc:** Nhạc nền không lấn giọng đọc, cắt im hoàn toàn tại mốc `silence_drop` để tạo cú bật trước khi lộ giải pháp, và tắt mượt trên End-Card.
5. [ ] **Sạch tiếng ồn / cắt cụp:** Không có tiếng click/pop ở đầu hoặc cuối câu (đã áp fade 8ms và RMS chuẩn).
6. [ ] **Độ lớn chuẩn `-16.0 LUFS`:** Đã kiểm chứng qua `ffmpeg -af ebur128`.
