# Act 1 Dual-Ratio Storyboard Review — Every Half (`9:16` + `16:9`)

- **Engine nguồn duy nhất:** [act1-video.html](file:///Users/apple/.gemini/antigravity/scratch/social-video-create/projects/every-half-dual-ratio/renders/act1-video.html) *(tự động reflow giữa `1080×1920` và `1920×1080` theo kích thước viewport, cùng kịch bản và cùng audio `Đức Trí`)*
- **Bảng màu:** Brand DNA thật của Every Half (`#F6F6F3`, `#FFFFFF`, `#111111`, `#6E58A0` tím mận, `#F37043`, `#4A6FA5`, `#D9A441`)
- **Typography:** `Be Vietnam Pro` + `JetBrains Mono` (`tabular-nums`), 0 raw Unicode emoji, logo thật `EV/HA` RGBA.
- **Boards:**
  - `9:16` (`1080×1920`, tuân thủ Safe Zone Meta `top ≥ 269 px` / `bottom ≥ 672 px`): [act1-9x16-board.png](file:///Users/apple/.gemini/antigravity/scratch/social-video-create/projects/every-half-dual-ratio/storyboards/act1-9x16-board.png)
  - `16:9` (`1920×1080`, bố cục editorial 2 cột): [act1-16x9-board.png](file:///Users/apple/.gemini/antigravity/scratch/social-video-create/projects/every-half-dual-ratio/storyboards/act1-16x9-board.png)

## 3 Shots trong Act 1 (`41.35s @ 1.2x`)
1. **`s11` — Hook `BUT`:** Ly Every Half vector (nắp đen, sticker tròn tím `#6E58A0` + logo trắng `EV/HA`) + thang so sánh `90k–180k` vs `50k–85k` + badge `~14,75% Store EBIT`.
2. **`s12` — Chứng cứ hóa đơn:** Thẻ bill nhiệt Sala `#120244`, mã thuế `M1-26-LY0RV-00000108665`, bộ đếm `1.054 → 3.622 đơn/ngày*` + cảnh báo **`*Lệch kỳ Tết · Chưa kết luận YoY`**.
3. **`s13` — Cấu trúc 100 ₫ tại quán:** Donut SVG vẽ động 5 cấu phần (`COGS 30,5%`, `Nhân sự 18,5%`, `OpEx 30,0%`, `Khấu hao 5,75%`, **`Store EBIT 14,75%`**).

## Hậu kiểm đã sửa trước khi render MP4
- **Audio `s12`:** sửa `"Sala"` → `"Sa La"` trong `ttsText`, xóa cache riêng `s12`, gen lại và nghe lại `vo-check.mp3` — đạt chuẩn giọng miền Nam tự nhiên.
- **Tương phản / khoảng thở:** thu gọn pill cảnh báo `s12` để nằm gọn 1 dòng ở cả `16:9` lẫn `9:16`; giảm cỡ số giữa vòng donut `s13` (`38px`/`44px`) để không sát mép tím.
- **Bố cục `9:16` (sửa lỗi đè thanh progress):** phát hiện `.safe-progress-rail` ở `top: 1244px` cắt ngang `.sub-pill` ở cả 3 shot `9:16` khi soi full-res spot-check lần đầu. Đã dời thanh progress lên ngay dưới header (`top: 322px`), cô gọn `.visual-slot` (`top: 342px; height: 556px`) và đẩy `.copy-slot` lên `top: 918px` (`headline 62px`, `gap 14px`) để toàn bộ kết thúc gọn trước `y ≈ 1213px` — sạch hoàn toàn trong Safe Zone Meta `269..1248px`.
- **Tinh chỉnh `16:9` `s13`:** thêm `gap: 14px` cho `.pnl-row` (giãn `"Mặt bằng & OpEx"` khỏi `"30,0%"`) và rút gọn `.foot-note` thành 1 dòng không rớt chữ `"2/3)"`.
