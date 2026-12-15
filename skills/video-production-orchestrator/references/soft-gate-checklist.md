# Soft Gate Checklist — `video-production-orchestrator`

Rà soát tổng thể trước khi chạy `--verify-downstream` và bàn giao `HUM-05`:

1. [ ] **Đúng mạch kể chuyện:** Video hoàn chỉnh phản ánh đúng thông điệp đã chốt từ `/share-your-thought`, không bị rơi rớt ý hay mất nhịp đồng cảm.
2. [ ] **Nhất quán thẩm mỹ xuyên suốt 5 chặng:** Màu sắc, font chữ, đường viền và cảm giác chuyển động giữ đúng 1 ngôn ngữ từ UI Ref → Assets → Storyboard → Motion MP4.
3. [ ] **Không còn lỗi kỹ thuật hay cắt ghép:** Đã tự nghe `vo-check.mp3` bằng `read_file` và đã tự soi cả contact sheet 16 khung lẫn 3–5 khung full-res spot-check bằng `read_file`.
4. [ ] **Bảo toàn bản gốc `1.0x`:** Nếu có xuất bản tốc độ chậm hơn/nhanh hơn (`--speed`), bản `1.0x` vẫn nguyên vẹn không bị ghi đè.
5. [ ] **Bàn giao minh bạch:** Nêu rõ dung lượng, thời lượng, `ffmpeg -v error = 0`, `ebur128 LUFS`, link `file://` tới mọi file và ghi rõ những hạng mục chưa thực hiện (ví dụ bản dọc `9:16`).
