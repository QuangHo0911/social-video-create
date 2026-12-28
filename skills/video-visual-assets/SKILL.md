---
name: video-visual-assets
description: >-
  Prepares and aligns the complete visual asset kit for any video BEFORE storyboarding: extracts
  brand/UI design tokens from live references, dissects motion reference videos, decomposes all
  required photos/cutouts/live UI captures/SVGs, runs flood-fill alpha cutout cleanup
  (scripts/cutout_alpha_clean.py) and 2x DPR Playwright live UI captures with DOM landmark
  measurement (scripts/capture_web_ref.py), and validates via scripts/verify_visual_assets.mjs.
---

# Video Visual Assets (`video-visual-assets`)

Skill chuẩn hóa chặng **Phân tích Reference & Chuẩn bị Asset TRƯỚC KHI VẼ STORYBOARD** cho bất kỳ video nào. Chặn tận gốc lỗi phổ biến nhất: lao vào vẽ storyboard giả kiểu SaaS đại trà rồi bị loại vì sai gu, sai bảng màu sản phẩm, hoặc cutout dính viền nền xám.

> **Shared Design System v1.2.0 (Mặc định cho mọi dự án mới):** Nếu không phải dự án của thương hiệu bên thứ ba có UI ref riêng, `designTokens` mặc định khóa theo `design/tokens.css` & `design/core-palette.css` (`brandOverrideMode: "shared_ds"`, `dsVersion: "1.2.0"`): nền `#faf7f2`, màu nhấn Navy `#000080`, **`fontSans: "Inter"`** (ngoại tuyến tiếng Việt + Latin, `tabular-nums`), **`fontMono` tùy chọn** (không yêu cầu monospace). **Cấm** dùng `Be Vietnam Pro`, `JetBrains Mono`, `Lora`, hoặc `Roboto` trừ khi có Brand/UI Ref Override tường minh (`brandOverrideMode: "respect_live_ref"` kèm `brandOverrideReason`).

* Hợp đồng đầu ra JSON (`v1.0.0`): [resources/visual-assets-contract.json](./resources/visual-assets-contract.json)
* Hard Gate Validator (`HG-01` → `HG-06`): [scripts/verify_visual_assets.mjs](./scripts/verify_visual_assets.mjs)
* Script tách nền cutout sạch halo: [scripts/cutout_alpha_clean.py](./scripts/cutout_alpha_clean.py)
* Script chụp Live UI 2× DPR & kiểm CSS: [scripts/capture_web_ref.py](./scripts/capture_web_ref.py)
* Soft Gate Checklist: [references/soft-gate-checklist.md](./references/soft-gate-checklist.md)
* Hướng dẫn giải phẫu Motion Reference Video: [references/motion-ref-dissection-guide.md](./references/motion-ref-dissection-guide.md)

---

## 1. Output Contract

Xuất file `<project>/assets/visual-assets.manifest.json` tuân thủ **`visual-assets-contract` (`v1.0.0`)** với 5 cụm khóa bắt buộc: `meta`, `designTokens`, `motionGrammar`, `assets`, và `uiLandmarks`.

Quy ước thư mục chứa asset thực tế:
- `<project>/assets/photos/` — Ảnh nền photography / 35mm documentary (`.jpg` / `.png`).
- `<project>/assets/cutouts/` — Vật thể tách nền trong suốt (`RGBA` `.png`, bắt buộc chạy qua `cutout_alpha_clean.py` khi cắt từ ảnh nền sáng).
- `<project>/assets/ui_refs/` — Ảnh chụp giao diện sản phẩm thật 2× DPR (`.png`, chụp từ URL live đã kiểm `document.styleSheets`).

---

## 2. Hệ Thống Quality Gates (4 Tầng)

| Tầng Gate | Cơ chế thực thi | Quy tắc & Tiêu chí bắt buộc |
| :--- | :--- | :--- |
| **Input Gate** | `node /Users/apple/.gemini/config/skills/video-visual-assets/scripts/verify_visual_assets.mjs --check-input --script <story-script.json> --scope <act1\|full>` | Xác nhận có `story-script.json` PASS và phạm vi chuẩn bị asset (`act1` khi chạy Act-1-First Proof hoặc `full`). |
| **Human Gate (`HUM-02`)** | Dừng xác nhận ngắn với user | Trình bảng **Asset Decomposition** + cho user xem trực tiếp hình các asset chủ chốt (photography, cutout, live UI capture) để chốt gu **TRƯỚC KHI** sang `video-static-storyboard`. |
| **Soft Gate** | Tự rà soát theo [references/soft-gate-checklist.md](./references/soft-gate-checklist.md) | **BẮT BUỘC mở từng ảnh bằng `read_file`** để kiểm 0 khung halo xám ở cutout, 0 ảnh vỡ CSS ở UI capture, đúng bảng màu ref, và 0 emoji Unicode thô (chỉ dùng Phosphor SVG + SVGL). |
| **Hard Gate (`HG-01` → `HG-06`)** | `node /Users/apple/.gemini/config/skills/video-visual-assets/scripts/verify_visual_assets.mjs --manifest <visual-assets.manifest.json> --check-files` | `HG-01` Header contract; `HG-02` Đủ `designTokens` (≥ 4 màu HEX `#RRGGBB`, `fontSans`, `brandOverrideMode`; dự án mới `shared_ds` bắt buộc `#faf7f2`, `#000080`, `Inter`, 0 font cấm và `fontMono` tùy chọn; dự án legacy giữ nguyên yêu cầu `fontMono`); `HG-03` Mọi `assets[]` tồn tại thật trên đĩa & dung lượng > 4KB; `HG-04` Mọi asset loại `cutout_png` thực sự là PNG có kênh alpha (`RGBA`, kiểm bằng PNG IHDR color type `6` hoặc `4`); `HG-05` Mọi asset loại `live_ui_capture` có ghi `cssRuleCount > 10` (chống file local vỡ CSS); `HG-06` Mọi `shotId` trong phạm vi đều được gắn asset rõ ràng. |

---

## 3. Quy Trình Thực Thi (5 Bước)

1. **Bước 1 — Giải phẫu Reference (UI/Brand Ref + Motion Ref):**
   - Nếu có **UI / Product URL**: mở bằng Playwright qua `scripts/capture_web_ref.py` để kiểm `document.styleSheets`, rút trích bảng màu thật, font thật, kiểu viền (ví dụ Editorial phẳng vs Dark Glass).
   - Nếu có **Motion Ref Video**: phân tích theo [references/motion-ref-dissection-guide.md](./references/motion-ref-dissection-guide.md) (FPS, nhịp cắt, ngữ pháp hình ảnh, cách đặt chữ, cấu trúc nhạc/lắng).
2. **Bước 2 — Phân tách Asset (Asset Decomposition):**
   - Lập danh sách từng asset theo loại (`photo`, `cutout_png`, `live_ui_capture`, `svg_icon`) gắn vào từng `shotId`.
   - Với chế độ `act1_proof_first`: chỉ tạo bộ asset Act 1 trước để tiết kiệm quota & kiểm chứng nhanh.
3. **Bước 3 — Tạo & Xử Lý Asset Thực Tế:**
   - **Photography / Cutout Sheet:** gọi subagent `image-generator` (lưu ảnh vào `<project>/assets/photos/`). Nếu model gặp `503`/`429`, báo rõ hoặc tái sử dụng ảnh thật chất lượng cao cùng tông ánh sáng.
   - **Tách nền Cutout sạch halo:** chạy script flood-fill (TUYỆT ĐỐI KHÔNG cắt thô bằng ngưỡng `lum > 236`):
     ```sh
     python3 /Users/apple/.gemini/config/skills/video-visual-assets/scripts/cutout_alpha_clean.py \
       --in "<raw-cutout.jpg>" --out "<project>/assets/cutouts/<name>.png" --tol 34 --feather 1.2
     ```
   - **Chụp Live UI 2× DPR & đo tọa độ mốc DOM:**
     ```sh
     python3 /Users/apple/.gemini/config/skills/video-visual-assets/scripts/capture_web_ref.py \
       --url "<live-url>" --out "<project>/assets/ui_refs/<name>.png" \
       --width 1440 --height 810 --dpr 2 --landmark-selector "<optional-css-selector>"
     ```
     *Lưu ý sống còn:* Nếu file HTML local bị lỗi CSS minify (`cssRuleCount <= 10`), phải chuyển sang URL live hoặc sửa CSS trước khi chụp!
4. **Bước 4 — Soft Gate (`read_file`) & Hard Gate (`HG-01` → `HG-06`):**
   - Mở mọi ảnh mới tạo/tách nền/chụp UI bằng `read_file` để tự soi bằng mắt.
   - Chạy `verify_visual_assets.mjs --manifest <visual-assets.manifest.json> --check-files` đến khi `Errors: 0`.
5. **Bước 5 — Bàn giao & Chốt duyệt (`HUM-02`):**
   - Cho user xem hình các asset chủ chốt + bảng token màu/font trước khi sang `video-static-storyboard`.

---

## 4. Do & Don't

### Do
- Mặc định dùng **Shared Design System v1.2.0** (`brandOverrideMode: "shared_ds"`, `#faf7f2`, `#000080`, `Inter` + `tabular-nums`). Chỉ chuyển sang `brandOverrideMode: "respect_live_ref"` kèm `brandOverrideReason` khi làm video bám **Live Product UI Ref** của thương hiệu bên thứ ba.
- Luôn xử lý ảnh cutout nền trắng/xám bằng `cutout_alpha_clean.py` (border-sampled flood-fill alpha) rồi soi lại bằng `read_file`.
- Đo sẵn tọa độ `%` của các mốc quan trọng trên UI (đường phân cách, ranh giới cột spotlight) và ghi vào `uiLandmarks[]` để Skill 3 và Skill 5 bám chính xác tuyệt đối.

### Don't
- Không bỏ qua bước chốt asset để nhảy thẳng sang vẽ storyboard.
- Không chấp nhận cutout có hộp xám mờ xung quanh.
- Không chụp file HTML local vỡ CSS (`cssRuleCount <= 10`) làm ảnh nền UI.
