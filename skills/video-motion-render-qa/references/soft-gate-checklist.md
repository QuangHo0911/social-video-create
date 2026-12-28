# Soft Gate Checklist — `video-motion-render-qa` (Soi Pixel 2 Tầng)

**BẮT BUỘC mở cả `contact-sheet.png` lẫn `spotchecks/*.png` bằng `read_file`** trước khi bật `pixelQaPassed: true`:

1. [ ] **Contact Sheet 16 khung sạch:** Không có khung trắng/đen rỗng, không chớp khung tại ranh giới chuyển cảnh.
2. [ ] **Soi Full-Res 3–5 khung trọng điểm (`spotchecks/*.png`):** Kiểm tra bằng ảnh gốc `1920×1080` tại các cảnh có:
   - Command bar / UI card tương tác (không có hàng rỗng thừa, con trỏ bấm đúng nút).
   - Zoom cột spotlight (không lộ chữ lẻ mép trái/phải, đường viền đỏ bám khít ranh giới cột).
   - Khung highlight trên live UI (viền khung ôm trọn tiêu đề & số liệu, không cắt ngang chữ, không thừa ô viền không liên quan).
   - Đường chia `Line of Visibility` (vạch laser trùng khít đường đứt gốc trên UI).
   - End-Card đứng yên sạch sẽ ở 2+ giây cuối cùng (logo SVGL chuẩn, không nhảy chữ).
3. [ ] **Khớp nhịp Audio-Video:** Thời lượng MP4 khớp `timing.duration / speed` (sai số `< 0.15s`), không bị cắt cụt âm cuối.
4. [ ] **Chuẩn âm lượng, giải mã & Design System v1.2.0:** `ffmpeg -v error` trả 0 lỗi; `ebur128` đạt `-16.0 ± 1.0 LUFS`; với dự án mới, `full-video.html` dùng `#faf7f2`, `#000080`, `Inter` ngoại tuyến và `tabular-nums` (không rơi về `Be Vietnam Pro`/`JetBrains Mono`/`Lora` trừ khi có Brand Ref Override tường minh).
