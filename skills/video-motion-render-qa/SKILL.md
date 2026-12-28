---
name: video-motion-render-qa
description: >-
  Builds deterministic virtual-clock HTML motion engines (window.__seekToTime + window.__setTiming),
  renders fast native 30fps H.264+AAC MP4 videos via Playwright->FFmpeg MJPEG pipe, supports
  arbitrary playback speed variants from slower to faster (--speed 0.5..2.5 via chained atempo +
  native 30fps re-render while keeping the 1.0x master intact), and enforces 3-layer Zero-Flop QA
  (ffmpeg -v error, ebur128 -16 LUFS, 16-frame decoded contact sheet + full-res spot-check pixel
  inspection via read_file). Activates /product-designer for animation craft and validates via
  scripts/verify_motion_render.mjs.
---

# Video Motion Render & Pixel QA (`video-motion-render-qa`)

Skill chuyên **biến Storyboard tĩnh + Master Audio Đức Trí (VieNeu-TTS) thành file MP4 chuẩn phát hành**, đồng thời hỗ trợ xuất thêm biến thể tốc độ tùy ý (từ chậm hơn đến nhanh hơn, giữ nguyên bản `1.0x`) mà không bị drop-frame hay suy hao nén 2 lần.

> **Nguyên tắc Zero Duplication:** **BẮT BUỘC kích hoạt `/product-designer` (`/Users/apple/.gemini/config/skills/product-designer/SKILL.md`)** để khóa cứng Rule 3 (0 raw emoji, Phosphor/SVGL), Rule 5 (typography), và Rule 6 (`window.__seekToTime(t)` deterministic virtual clock).

> **Shared Design System v1.2.0 (Mặc định cho mọi dự án mới):** Engine `renders/full-video.html` của dự án mới phải liên kết `../design-tokens.css` (đồng bộ từ `../../design/tokens.css` + `../../design/core-palette.css` + offline `Inter` v21 trong `design/fonts/`): nền `#faf7f2`, màu nhấn Navy `#000080`, status tokens `--c-status-{info,warn,danger,success}*`, kiểu chữ **`Inter` (Vietnamese + Latin)** với heading `-0.04em`, body `0em` và **`tabular-nums`**. **KHÔNG** dùng `Be Vietnam Pro`, `JetBrains Mono`, `Lora`, hay `Roboto` trừ khi có Brand/UI Ref Override tường minh (`brandOverrideMode: "respect_live_ref"` + `brandOverrideReason`).

* Hợp đồng đầu ra JSON (`v1.0.0`): [resources/motion-render-contract.json](./resources/motion-render-contract.json)
* Hard Gate Validator (`HG-01` → `HG-07`): [scripts/verify_motion_render.mjs](./scripts/verify_motion_render.mjs) (tự kích hoạt `HG-07` DS v1.2.0 trên dự án mới có `ds-config.json`, `meta.dsVersion`, `brandOverrideMode: "shared_ds"`, hoặc `--enforce-ds`)
* Script render native `30fps` + multi-speed + contact sheet + spot-checks: [scripts/render_motion_mp4.py](./scripts/render_motion_mp4.py)
* Quy tắc chống lỗi hình ảnh & căn chỉnh xác định: [references/deterministic-engine-rules.md](./references/deterministic-engine-rules.md)
* Soft Gate Checklist (Soi Pixel 2 Tầng): [references/soft-gate-checklist.md](./references/soft-gate-checklist.md)

---

## 1. Output Contract

Xuất vào `<project>/renders/` tuân thủ **`motion-render-contract` (`v1.0.0`)**:
- `renders/<slug>-full.mp4` — bản gốc mặc định **`1.0x`** (`1920×1080` hoặc `1080×1920`, `30fps`, `libx264` `yuv420p` CRF 17 + `aac` 192k, `+faststart`).
- `renders/<slug>-full-x<speed>.mp4` — bản biến thể tốc độ (chỉ tạo khi user yêu cầu `--speed`, ví dụ `0.85`, `1.15`, `1.25` — **giữ nguyên bản `1.0x` gốc**!).
- `renders/<slug>-contact-sheet.png` — contact sheet 16 khung (4×4) giải mã trực tiếp từ MP4.
- `renders/spotchecks/*.png` — 3–5 khung full-res trích trực tiếp từ MP4 tại các cảnh có overlay/căn chỉnh phức tạp.
- `renders/render.manifest.json` — manifest kiểm định.

---

## 2. Hệ Thống Quality Gates (4 Tầng)

| Tầng Gate | Cơ chế thực thi | Quy tắc & Tiêu chí bắt buộc |
| :--- | :--- | :--- |
| **Input Gate** | `node /Users/apple/.gemini/config/skills/video-motion-render-qa/scripts/verify_motion_render.mjs --check-input --html <full-video.html> --audio <full-audio.wav> --timing <full_timing.json>` | Kiểm tra `full-video.html` có đủ `window.__seekToTime` + `window.__setTiming`, không có raw emoji, và audio/timing tồn tại. |
| **Human Gate (`HUM-05`)** | Nghiệm thu MP4 & Biến thể | Gửi link clickable MP4, contact sheet, thông số kiểm định thực tế (`ffmpeg -v error`, `ebur128 LUFS`, độ dài, dung lượng) và ghi rõ phạm vi chưa làm (vd chưa xuất `9:16`). |
| **Soft Gate (Soi Pixel 2 Tầng)** | **BẮT BUỘC dùng `read_file`** soi cả `contact-sheet.png` lẫn `spotchecks/*.png` theo [references/soft-gate-checklist.md](./references/soft-gate-checklist.md) | 0 khung trắng/đen rỗng, 0 frame-0 flash, 0 chữ bị cắt đáy, 0 viền highlight trôi khỏi chữ khi zoom, 0 rìa chữ lẻ peeking mép trái/phải, 0 thanh đáy rỗng trước click. |
| **Hard Gate (`HG-01` → `HG-07`)** | `node /Users/apple/.gemini/config/skills/video-motion-render-qa/scripts/verify_motion_render.mjs --manifest <render.manifest.json> --check-files` | `HG-01` Header contract & HTML có `window.__seekToTime` + 0 raw emoji; `HG-02` `ffmpeg -v error` trả **0 lỗi giải mã** trên mọi MP4; `HG-03` `ffprobe` khớp độ phân giải, FPS, codec (`h264`/`aac`) & thời lượng khớp `timing.duration / speed`; `HG-04` Đo trực tiếp `ebur128` đạt **`-16.0 ± 1.2 LUFS`**; `HG-05` Contact sheet & ≥ 3 khung full-res spot-check tồn tại trên đĩa; `HG-06` Ghi nhận `pixelQaPassed === true`; `HG-07` *(dự án mới / `--enforce-ds`)* Kiểm DS v1.2.0: `#faf7f2`, `#000080`, `Inter` + `tabular-nums`, 0 font cấm, 0 font CDN ngoài (trừ khi có `brandOverrideMode: "respect_live_ref"` + `brandOverrideReason`). |

---

## 3. Quy Trình Thực Thi (5 Bước)

1. **Bước 1 — Code Engine Chuyển Động Xác Định (`full-video.html`):**
   - Kích hoạt `/product-designer` và đọc [references/deterministic-engine-rules.md](./references/deterministic-engine-rules.md).
   - Cung cấp hàm thuần `window.__setTiming(cfg)` và `window.__seekToTime(t)` điều khiển mọi cảnh bằng toán học (`easeOutCubic`, `easeInOutCubic`, `springPop`); thêm `?export=1` ẩn playbar xem trước.
   - Chạy `--check-input`.
2. **Bước 2 — Render Bản Mặc Định `1.0x` (Playwright → FFmpeg MJPEG Pipe):**
   ```sh
   python3 /Users/apple/.gemini/config/skills/video-motion-render-qa/scripts/render_motion_mp4.py \
     --html "<project>/renders/full-video.html" \
     --audio "<project>/audio/full-audio.wav" \
     --timing "<project>/audio/full_timing.json" \
     --out "<project>/renders/<slug>-full.mp4" \
     --fps 30 --speed 1.0 \
     --spot-sec 10.0 --spot-sec 33.8 --spot-sec 53.5 --spot-sec 62.5
   ```
   - Chạy nhanh gấp ~10× so với pipe PNG 60fps (`jpeg quality=96` → `-vcodec mjpeg`), tự động sinh contact sheet 16 khung và các ảnh full-res spot-check.
3. **Bước 3 — Tùy Chỉnh Playback Speed (Chậm Hơn Hoặc Nhanh Hơn Khi Yêu Cầu):**
   - Giữ nguyên bản `1.0x`, chạy lại cùng script với `--speed <số>` (ví dụ `--speed 0.85` để chậm rãi hơn hoặc `--speed 1.15` / `1.25` để nhịp social nhanh hơn):
     ```sh
     python3 /Users/apple/.gemini/config/skills/video-motion-render-qa/scripts/render_motion_mp4.py \
       --html "<project>/renders/full-video.html" \
       --audio "<project>/audio/full-audio.wav" \
       --timing "<project>/audio/full_timing.json" \
       --out "<project>/renders/<slug>-full-x1.15.mp4" \
       --fps 30 --speed 1.15
     ```
   - Script tự động nối chuỗi bộ lọc `atempo` (hỗ trợ mọi tốc độ từ `0.25x` → `4.0x`, giữ nguyên cao độ giọng `Đức Trí`) và render lại **native `30fps`** (`t_orig = (i / fps) * speed`) nên 0 drop-frame và 0 nén kép H.264!
4. **Bước 4 — Soft Gate 2 Tầng (`read_file`) & Hard Gate (`HG-01` → `HG-07`):**
   - Mở `contact-sheet.png` và toàn bộ `spotchecks/*.png` bằng `read_file`. Nếu phát hiện bất kỳ lỗi căn chỉnh nào → sửa `full-video.html` và render lại ngay!
   - Cập nhật `pixelQaPassed: true` trong `render.manifest.json` và chạy:
     ```sh
     node /Users/apple/.gemini/config/skills/video-motion-render-qa/scripts/verify_motion_render.mjs \
       --manifest "<project>/renders/render.manifest.json" \
       --check-files
     ```
5. **Bước 5 — Bàn giao (`HUM-05`):**
   - Báo cáo link clickable MP4, contact sheet, thông số `ffmpeg -v error`, `ebur128 LUFS`, và nêu rõ mọi thứ chưa thực hiện (ví dụ bản dọc `9:16` nếu chưa xuất).

---

## 4. Do & Don't

### Do
- Luôn dùng `type="jpeg", quality=96` + `-vcodec mjpeg` tại `30fps` cho các video có ảnh photography full-screen.
- Luôn soi ảnh **full-res spot-check** tại các cảnh zoom UI / đặt khung highlight / command bar — thumbnail contact sheet có thể che khuất lỗi lệch 4px.
- Khi tạo bản đổi tốc độ (`--speed`), luôn giữ nguyên file gốc `1.0x` và render native `30fps`.

### Don't
- Không dùng `setpts=PTS/speed` re-encode chồng lên file MP4 cũ (gây drop-frame giật khi zoom và suy hao chất lượng nén).
- Không dùng `requestAnimationFrame` hoặc `setTimeout` làm nguồn thời gian cho animation xuất video.
- Không tuyên bố video "đẹp/xong" trước khi tự soi cả contact sheet lẫn spot-check PNG bằng `read_file`.
