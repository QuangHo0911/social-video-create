# Soft Gate Checklist — `video-visual-assets`

Kiểm duyệt trực quan bằng `read_file` trên 100% ảnh trước khi trình `HUM-02`:

1. [ ] **Cutout 0 viền halo:** Tất cả ảnh trong `assets/cutouts/*.png` đã chạy `cutout_alpha_clean.py`, nền ngoài trong suốt hoàn toàn, không còn khung chữ nhật xám hay viền răng cưa.
2. [ ] **Live UI Capture sạch CSS:** Ảnh chụp web rõ chữ, sắc nét 2× DPR, đúng trạng thái ngôn ngữ/tab cần trình bày (`cssRuleCount > 10`).
3. [ ] **Đồng nhất ánh sáng & gu ảnh chụp:** Ảnh photography nhất quán chất liệu (ví dụ 35mm daylight documentary), không trộn ảnh 3D nhựa bóng lạc tông.
4. [ ] **Đúng Design Tokens thật của sản phẩm:** Bảng màu HEX, font chữ, kiểu viền phản ánh đúng live ref (không tự tô xanh dương SaaS đại trà).
5. [ ] **Đủ mốc tọa độ DOM (`uiLandmarks`):** Mọi đường chia quan trọng hoặc cột cần spotlight đã đo chính xác phần trăm `xPct`/`yPct`/`widthPct`.
6. [ ] **0 Emoji Unicode thô:** Mọi biểu tượng UI/logo đã chuẩn bị sẵn bằng Phosphor inline SVG hoặc logo chuẩn từ SVGL.
