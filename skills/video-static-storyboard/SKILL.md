---
name: video-static-storyboard
description: >-
  Builds Act-by-Act high-resolution static video storyboards (1920x1080 or 1080x1920 HTML +
  Playwright PNG per shot + composite board PNG + review doc) directly from approved Stage 2 real
  assets. Activates /product-designer as Design Architect Gate with Brand/UI Ref Override rules,
  enforces Act-by-Act Human Gate approval before animation, and validates via
  scripts/verify_static_storyboard.mjs.
---

# Video Static Storyboard (`video-static-storyboard`)

Skill dựng **Storyboard tĩnh độ phân giải đầy đủ theo từng Act** từ bộ asset thật đã duyệt ở `video-visual-assets` — giúp chốt bố cục, tỷ lệ chữ, vùng spotlight và End-Card trước khi tốn công code motion hay chạy render.

> **Nguyên tắc Zero Duplication:** **BẮT BUỘC kích hoạt `/product-designer` (`/Users/apple/.gemini/config/skills/product-designer/SKILL.md`)** trước khi viết HTML storyboard để áp dụng luật 0 raw emoji, Phosphor SVG + SVGL brand logo, typography discipline.
> **Shared Design System v1.2.0 (Mặc định cho mọi dự án mới):** Mọi storyboard mới khởi tạo từ `init_video_project.mjs` mặc định dùng `../design-tokens.css` (bản cục bộ di động đồng bộ từ `../../design/tokens.css` + `../../design/core-palette.css` + offline `Inter` v21 trong `design/fonts/`): nền giấy ấm `#faf7f2`, màu nhấn Navy `#000080` (+ dải `--navy-50..950` và status tokens `--c-status-{info,warn,danger,success}*`), kiểu chữ **`Inter` (Vietnamese + Latin)** với heading `-0.04em`, body `0em` và **`tabular-nums`**. **KHÔNG** dùng `Be Vietnam Pro`, `JetBrains Mono`, `Lora`, hay `Roboto` — chỉ được phép đổi khi dự án là video của thương hiệu bên thứ ba và khai báo rõ `brandOverrideMode: "respect_live_ref"` kèm `brandOverrideReason`.
> **Brand/UI Ref Override:** Nếu `visual-assets.manifest.json` ghi `brandOverrideMode: "respect_live_ref"` kèm lý do cụ thể (`brandOverrideReason`) cho sản phẩm bên thứ ba (ví dụ Editorial Monochrome phẳng, viền sắc `1px–2.5px`, 0 gradient, 0 bóng nặng), hãy **ưu tiên hệ thiết kế thật của sản phẩm** thay vì ép bảng màu mặc định.

* Hợp đồng đầu ra JSON (`v1.0.0`): [resources/static-storyboard-contract.json](./resources/static-storyboard-contract.json)
* Hard Gate Validator (`HG-01` → `HG-06`): [scripts/verify_static_storyboard.mjs](./scripts/verify_static_storyboard.mjs) (tự động kích hoạt `HG-06` DS v1.2.0 khi có `ds-config.json`, `meta.dsVersion`, `brandOverrideMode: "shared_ds"`, hoặc `--enforce-ds`)
* Repo DS Hard Gate: `scripts/verify_design_system.py`
* Script xuất PNG từng cảnh & ghép board tổng hợp: [scripts/render_storyboard_pngs.py](./scripts/render_storyboard_pngs.py)
* Soft Gate Checklist: [references/soft-gate-checklist.md](./references/soft-gate-checklist.md)

---

## 1. Output Contract

Xuất bộ file theo từng Act và manifest tổng `<project>/storyboards/storyboard.manifest.json` (`static-storyboard-contract v1.0.0`):
- `<project>/storyboards/act<N>-storyboard.html` — mỗi shot bọc trong `<section class="shot-frame" data-shot-id="<shotId>">` kích thước đúng chuẩn (`1920×1080` cho `16:9` hoặc `1080×1920` cho `9:16`).
- `<project>/storyboards/act<N>-shot-<shotId>.png` — ảnh tĩnh từng shot.
- `<project>/storyboards/act<N>-board.png` — bảng ghép tất cả shot của Act để duyệt tổng quan nhanh.
- `<project>/storyboards/act<N>-review.md` — tài liệu review có nhúng ảnh (lưu ý: nếu tạo artifact review trong thư mục artifact của Antigravity, luôn copy ảnh PNG vào thư mục artifact trước khi nhúng).

---

## 2. Hệ Thống Quality Gates (4 Tầng)

| Tầng Gate | Cơ chế thực thi | Quy tắc & Tiêu chí bắt buộc |
| :--- | :--- | :--- |
| **Input Gate** | `node /Users/apple/.gemini/config/skills/video-static-storyboard/scripts/verify_static_storyboard.mjs --check-input --script <story-script.json> --assets <visual-assets.manifest.json> --act <act1\|act2\|all>` | Xác nhận cả Skill 1 và Skill 2 đều tồn tại file manifest hợp lệ. |
| **Human Gate (`HUM-03`)** | Dừng xác nhận theo **từng Act** | Trình board ảnh tĩnh của Act hiện tại (`Act 1` chốt trước → sau đó mới sang `Act 2`, `Act 3`) để user chỉnh bố cục/tỷ lệ chữ ngay trên hình tĩnh trước khi làm motion. |
| **Soft Gate** | Tự soi mọi PNG bằng `read_file` theo [references/soft-gate-checklist.md](./references/soft-gate-checklist.md) | 0 hộp giả placeholder, 0 cắt chữ ở rìa, 0 thanh phụ đề đáy dư thừa khi kinetic typography đã gánh ý, căn khớp `uiLandmarks`, End-Card rõ nguồn & logo SVGL. |
| **Hard Gate (`HG-01` → `HG-06`)** | `node /Users/apple/.gemini/config/skills/video-static-storyboard/scripts/verify_static_storyboard.mjs --manifest <storyboard.manifest.json> --check-files` | `HG-01` Header contract; `HG-02` Khớp 1-1 `shotId` trong phạm vi với PNG thật trên đĩa; `HG-03` Mọi PNG đúng kích thước `width×height` (đọc trực tiếp từ PNG IHDR); `HG-04` Mọi file `act*-storyboard.html` chứa **0 raw Unicode emoji**; `HG-05` Tồn tại đủ board PNG tổng hợp và file review Markdown cho từng Act; `HG-06` *(dự án mới / `--enforce-ds`)* Kiểm DS v1.2.0: `#faf7f2`, `#000080`, `Inter` + `tabular-nums`, 0 font cấm (`Be Vietnam Pro`/`JetBrains Mono`/`Lora`/`Roboto`), 0 font CDN ngoài (miễn trừ khi có `brandOverrideMode: "respect_live_ref"` + `brandOverrideReason`). |

---

## 3. Quy Trình Thực Thi (5 Bước)

1. **Bước 1 — Kích hoạt `/product-designer` & Chạy Input Gate:**
   - Đọc `designTokens` và `uiLandmarks` từ `visual-assets.manifest.json`.
   - Chạy `--check-input`.
2. **Bước 2 — Code `act<N>-storyboard.html` Từ `storyboards/template.html` & 100% Asset Thật:**
   - Bắt đầu từ `storyboards/template.html` (đã nối `../design-tokens.css` của DS v1.2.0: `#faf7f2`, `#000080`, `Inter` ngoại tuyến, `tabular-nums`), trừ khi có `Brand/UI Ref Override` hợp lệ.
   - Dùng trực tiếp các đường dẫn ảnh thật từ `assets/{photos,cutouts,ui_refs}/`.
   - Gắn `data-shot-id="<shotId>"` cho từng khung `<section class="shot-frame">` để script xuất PNG tự động đọc.
3. **Bước 3 — Chụp PNG Từng Shot & Ghép Board Tổng Hợp:**
   ```sh
   python3 /Users/apple/.gemini/config/skills/video-static-storyboard/scripts/render_storyboard_pngs.py \
     --html "<project>/storyboards/act1-storyboard.html" \
     --out-dir "<project>/storyboards" \
     --prefix "act1" --width 1920 --height 1080
   ```
4. **Bước 4 — Soft Gate (`read_file`) & Hard Gate (`HG-01` → `HG-06`):**
   - **BẮT BUỘC mở từng PNG và board PNG bằng `read_file`** để kiểm tra lỗi cắt chữ, lệch viền spotlight, hay nền cutout.
   - Ghi/cập nhật `storyboard.manifest.json` và chạy `verify_static_storyboard.mjs --manifest <storyboard.manifest.json> --check-files` (kèm `python3 scripts/verify_design_system.py --project-dir "<project>"` cho dự án mới).
5. **Bước 5 — Trình Duyệt Theo Từng Act (`HUM-03`):**
   - Trình bày board + giải thích ngắn ý đồ từng shot để user duyệt trước khi sang `video-voice-score` hoặc Act kế tiếp.

---

## 4. Do & Don't

### Do
- Luôn duyệt xong **Act 1** trước khi tốn công thiết kế Act 2 & Act 3.
- Bám chặt tọa độ `%` trong `uiLandmarks` khi đặt đường laser, vùng mờ (veil) hay hộp highlight lên ảnh live UI.

### Don't
- Không bao giờ dùng ô xám "Image goes here" hay mockup giả khi asset thật đã có ở Skill 2.
- Không nhồi thêm thanh phụ đề đáy che ảnh nền nếu khung hình đã dùng kinetic typography trung tâm.
