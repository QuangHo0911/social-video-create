# Soft Gate Checklist — `video-voice-score`

**BẮT BUỘC mở `vo-check.mp3` bằng `read_file` và nghe trực tiếp** trước khi đánh dấu `listeningAuditPassed: true`:

1. [ ] **Phát âm tiếng Việt tự nhiên:** Đúng 6 thanh điệu, màu giọng miền Nam kể chuyện trầm ấm của **Đức Trí (VieNeu-TTS v3 Turbo)**, ngắt hơi tự nhiên, không bị cụt chữ hay âm máy.
2. [ ] **Phát âm tiếng Anh & tên riêng/viết tắt chuẩn:** Mọi từ tiếng Anh (`USD`, `specialty`, `Every Half`, `flagship`, `Service Blueprint`...), tên riêng (`Em Village` thay vì `M Village`), và viết tắt (`A.I.`, `Q.C.`, `B2B`, `S.L.A.`) đều đọc trơn tru trên cùng một giọng **Đức Trí**.
3. [ ] **Nhất quán âm sắc & âm lượng giữa mọi shot:** Không có shot nào tụt âm lượng hoặc đổi nhịp đột ngột (đã chuẩn hóa RMS + fade 8ms đầu/cuối).
4. [ ] **Nhạc nền & Hard Silence Drop đúng cảm xúc:** Nhạc nền không lấn giọng đọc, cắt im hoàn toàn tại mốc `silence_drop` để tạo cú bật trước khi lộ giải pháp, và tắt mượt trên End-Card.
5. [ ] **Sạch tiếng ồn / cắt cụp:** Không có tiếng click/pop ở đầu hoặc cuối câu.
6. [ ] **Độ lớn chuẩn `-16.0 LUFS`:** Đã kiểm chứng qua `ffmpeg -af ebur128` (`-16.0 ± 1.2 LUFS`).
