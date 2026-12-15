# Quy Tắc Chống Lỗi Cho Engine Chuyển Động Xác Định (`full-video.html`)

Đúc kết trực tiếp từ các lỗi thực chiến đã phát hiện và xử lý triệt để:

1. **Chống chớp trắng 1 frame tại điểm cắt cảnh (Frame-0 Flash):**
   - Tại `lt = 0` (đầu mỗi shot), KHÔNG đặt phần tử chính `opacity: 0` chờ trễ `0.15s` mới hiện. Khởi tạo ít nhất `opacity: 0.35–1.0` hoặc nền/khung xuất hiện ngay ở `lt = 0` để mọi hard cut đều chắc tay.
2. **Chống cắt đáy container (`max-height` Clipping):**
   - Khi animate mở rộng chiều cao thẻ kết quả (như bảng kết quả AI hoặc dropdown), luôn cấp dư `max-height` thêm ít nhất `+80px` so với chiều cao thật để không bao giờ bị xén mất dòng footer.
3. **Chống khung highlight trôi khỏi chữ khi zoom nền UI (Anchor-Safe Overlays):**
   - **KHÔNG** zoom ảnh nền giao diện quanh `transform-origin: center center` trong khi hộp highlight đỏ đặt tọa độ `%` tĩnh bên ngoài — chữ sẽ trôi lên trên và cắt ngang đường viền!
   - **Cách đúng:** Hoặc bọc chung `<img>` và các `.hl-box` trong cùng 1 container zoom, hoặc khóa `transform-origin` tại đúng vùng neo (vd `50% 6%`) với biên độ zoom rất nhỏ (`1.00 → 1.012`).
4. **Che sạch mép cột sticky bị lộ chữ lẻ:**
   - Khi phóng to một cột ở giữa bảng cuộn ngang (như cột `S5 QC`), luôn đặt 1 dải mask trắng sạch (`width: 3.4%–3.8%`, `background: #ffffff`) ở rìa trái để che các ký tự lẻ ló ra sau cột sticky.
5. **Không để thanh đáy rỗng kéo dài trước cú click:**
   - Với command bar / card có thanh footer chứa chips (như `Ma trận 7×5 · Vật tư 32`), cho chips xuất hiện ngay sau khi card ổn định (`lt ~ 0.7s`) rồi đổi sang trạng thái highlight khi con trỏ click `Chạy ↵` — tránh để khoảng trắng trống trơn suốt 5–6 giây.
6. **Chế độ Export sạch (`?export=1`):**
   - Ẩn hoàn toàn thanh playbar xem trước khi URL có `?export=1` (`body.is-export #preview-bar { display: none !important; }`).
