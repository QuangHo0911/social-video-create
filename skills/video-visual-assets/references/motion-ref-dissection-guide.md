# Hướng Dẫn Giải Phẫu Motion Reference Video

Khi người dùng gửi một video mẫu (ví dụ `a_day_in_hr.mp4`, video launch của Linear/Stripe/Shapes) để làm theo phong cách, dùng `ffprobe` + trích contact sheet 12–16 khung hình và rút ra đúng **6 trục ngữ pháp** ghi vào `motionGrammar`:

1. **Nhịp & Tốc độ khung hình (`fps`, `avgCutSec`):**
   - Đo bằng `ffprobe` (`30fps` hay `60fps`) và đếm mật độ cắt cảnh (ví dụ `1.4s–4.5s/cảnh` cho social pacing).
2. **Chất liệu thị giác (Media Stack):**
   - Kết hợp lớp nào? (Ví dụ: *Mixed-Media Kinetic Collage* = Photography 35mm + Cutout vật thể thật không nền + Macro Diegetic UI card phóng lớn + Typography trung tâm).
3. **Cách đặt chữ (Typography Grammar):**
   - Chữ đặt trần giữa khung hình (*naked centered kinetic type*) hay dùng phụ đề đáy? (Ưu tiên **KHÔNG** nhồi thanh subtitle đáy khi kinetic type đã kể rõ ý).
4. **Quy luật chuyển động (Easing & Physics):**
   - Cắt cứng (hard cuts) hay crossfade? Pop-in bằng lò xo có overshoot nhẹ (`springPop`) hay trượt mượt (`easeOutCubic`)?
5. **Cấu trúc âm thanh & khoảng lặng (`musicArc`):**
   - Nhạc dồn căng thẳng → **Hard Silence Drop** ngay trước câu giải pháp → Hợp âm mở ấm áp? Có diegetic SFX (gõ phím, click chuột, tiếng giấy/ly) không?
6. **Hệ màu & Bề mặt (Surface Tokens):**
   - Khóa cứng theo **Brand/UI Ref** của người dùng, KHÔNG mù quáng copy màu của video ref nếu khác màu sản phẩm.
