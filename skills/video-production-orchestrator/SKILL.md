---
name: video-production-orchestrator
description: >-
  Orchestrates end-to-end brainstorming and production for any motion story video by composing
  existing skills (/share-your-thought, /product-designer) with 5 specialized video skills:
  video-shot-script (Stage 1), video-visual-assets (Stage 2), video-static-storyboard (Stage 3),
  video-voice-score (Stage 4: local VieNeu-TTS Đức Trí + dynamic score), and video-motion-render-qa
  (Stage 5: deterministic 30fps MP4 + custom speed variants + pixel QA). Defaults to
  act1_proof_first mode, enforces 5 inter-stage Human Gates (HUM-01 -> HUM-05), and chains all
  5 downstream Hard Gate validators via scripts/verify_video_pipeline_run.mjs --verify-downstream.
---

# Video Production Pipeline Orchestrator (`video-production-orchestrator`)

Skill điều phối trọn gói **từ ý tưởng thô đến video MP4 chuẩn phát hành (`1920×1080` hoặc `1080×1920`, `30fps`, `-16 LUFS`, giọng song ngữ VieNeu-TTS `Đức Trí`)** cho **bất kỳ chủ đề video nào** — tái sử dụng trực tiếp **`/share-your-thought`** và **`/product-designer`** (0 trùng lặp), nối chặt 5 skill nhỏ chuyên biệt qua hợp đồng JSON và kiểm định liên hoàn.

* Hợp đồng đầu ra JSON (`v1.0.0`): [resources/video-pipeline-run-contract.json](./resources/video-pipeline-run-contract.json)
* Script tạo khung thư mục dự án mới: [scripts/init_video_project.mjs](./scripts/init_video_project.mjs)
* Chained Hard Gate Validator (`HG-01` → `HG-06` + `--verify-downstream`): [scripts/verify_video_pipeline_run.mjs](./scripts/verify_video_pipeline_run.mjs)
* Soft Gate Checklist tổng thể: [references/soft-gate-checklist.md](./references/soft-gate-checklist.md)
* Skill có sẵn được gọi trực tiếp:
  * `/Users/apple/.gemini/config/skills/share-your-thought/SKILL.md`
  * `/Users/apple/.gemini/config/skills/product-designer/SKILL.md`
* 5 Skill nhỏ được điều phối:
  1. `/Users/apple/.gemini/config/skills/video-shot-script/SKILL.md`
  2. `/Users/apple/.gemini/config/skills/video-visual-assets/SKILL.md`
  3. `/Users/apple/.gemini/config/skills/video-static-storyboard/SKILL.md`
  4. `/Users/apple/.gemini/config/skills/video-voice-score/SKILL.md`
  5. `/Users/apple/.gemini/config/skills/video-motion-render-qa/SKILL.md`

---

## 1. 3 Chế Độ Điều Phối

| Mode (`pipelineConfig.mode`) | Luồng chạy | Khi nào dùng |
| :--- | :--- | :--- |
| **`act1_proof_first`** *(Mặc định)* | `Stage 1 (Full Script)` → `Stage 2 (Act 1 Assets)` → `Stage 3 (Act 1 Board)` → `Stage 4+5 (Act 1 Preview MP4 giọng Đức Trí)` → **User chốt gu & giọng** → mở rộng `Stage 2–5` cho `Act 2..N` → `Full Render` | Mọi dự án video mới: kiểm chứng nhanh chất lượng hình ảnh + chuyển động + giọng `Đức Trí` trên Act 1 trước khi dựng cả video. |
| **`full_staged`** | Chạy tuần tự `Stage 1 → 2 → 3 → 4 → 5` cho toàn bộ các Act, dừng ở `HUM-01..05` | Khi đã quen phong cách và muốn chốt thẳng cả bộ từ đầu. |
| **`resume_stage`** | Nhảy thẳng vào 1 chặng bất kỳ (`--from stage4` sửa/đổi nhịp Đức Trí, hoặc `--from stage5 --speed 1.15` / `1.25` / `0.85` xuất biến thể tốc độ) | Khi chỉ cần chỉnh sửa cục bộ hoặc tạo thêm bản tốc độ chậm hơn/nhanh hơn mà giữ nguyên bản `1.0x`. |

---

## 2. Hệ Thống Quality Gates (4 Tầng Nối Chuỗi)

| Tầng Gate | Cơ chế thực thi | Quy tắc & Tiêu chí bắt buộc |
| :--- | :--- | :--- |
| **Input Gate** | `node /Users/apple/.gemini/config/skills/video-production-orchestrator/scripts/verify_video_pipeline_run.mjs --check-input --slug <slug> --mode <act1_proof_first\|full_staged\|resume_stage> --approval <human_gate\|auto_approved> --aspect <16:9\|9:16>` | Xác nhận tên dự án (`slug`), chế độ chạy, chế độ duyệt (`human_gate` mặc định), tỷ lệ khung hình. |
| **Human Gates (`HUM-01` → `HUM-05`)** | Dừng xác nhận ngắn với user giữa các chặng | • **`HUM-01` (Sau Stage 1):** Chốt story `/share-your-thought` + phân cảnh Act/Shot + logic 1-1 + Empathy Beat.<br>• **`HUM-02` (Sau Stage 2):** Chốt bảng phân tách Asset + hình ảnh thật/cutout sạch halo/live UI ref **trước khi vẽ storyboard**.<br>• **`HUM-03` (Sau Stage 3):** Chốt Storyboard tĩnh theo **từng Act** (`Act 1` → `Act 2` → `Act 3`).<br>• **`HUM-04` (Sau Stage 4):** Nghe duyệt giọng **VieNeu-TTS `Đức Trí`** (`vo-check.mp3` hoặc Act 1 preview).<br>• **`HUM-05` (Sau Stage 5):** Nghiệm thu MP4 `1.0x` (+ biến thể tốc độ nếu yêu cầu), contact sheet và thông số kiểm định thực tế. |
| **Soft Gate** | Tự rà soát theo [references/soft-gate-checklist.md](./references/soft-gate-checklist.md) | Rà đồng nhất ngôn ngữ thị giác từ Ref → Asset → Storyboard → Motion, độ tự nhiên song ngữ Việt–Anh của `Đức Trí`, và trải nghiệm cảm xúc toàn phim. |
| **Chained Hard Gate (`HG-01` → `HG-06`)** | `node /Users/apple/.gemini/config/skills/video-production-orchestrator/scripts/verify_video_pipeline_run.mjs --run-manifest <slug>.pipeline-run.json --verify-downstream` | `HG-01` Header contract & cấu hình; `HG-02` Đủ dấu duyệt `HUM-01..04` (hoặc `auto_approved`); `HG-03` Khóa giọng `Đức Trí` (`vieneu-tts`) & tốc độ master audio `1.0x`; `HG-04` Chạy thực thi nối chuỗi **cả 5 validator con** (`verify_shot_script`, `verify_visual_assets --check-files`, `verify_static_storyboard --check-files`, `verify_voice_audio --check-files`, `verify_motion_render --check-files`); `HG-05` Mọi artifact bàn giao tồn tại trên đĩa; `HG-06` Khóa cờ `handoffReadiness.readyToPublish === true`. |

---

## 3. Quy Trình Điều Phối Step-by-Step

1. **Chặng 0 — Khởi tạo dự án & Input Gate:**
   - Chạy `--check-input` và khởi tạo cây thư mục chuẩn:
     ```sh
     node /Users/apple/.gemini/config/skills/video-production-orchestrator/scripts/init_video_project.mjs \
       --dir "<project-dir>" --slug "<slug>"
     ```
   - Khởi tạo tự động gắn **Quang Design System v1.2.0** cục bộ di động (`design-tokens.css`, `ds-config.json`, `design/{core-palette.css,tokens.css,ds.manifest.json,fonts/*}` và `storyboards/template.html` dùng `#faf7f2`, `#000080`, semantic status tokens, `Inter` ngoại tuyến + `tabular-nums`). Kiểm tra nhanh bằng `python3 scripts/verify_design_system.py --project-dir "<project-dir>"`.
   - Chốt nhanh với user: tỷ lệ (`16:9` / `9:16`), nguồn UI/Motion reference (nếu có override thương hiệu bên thứ ba thì ghi rõ `brandOverrideReason`), chế độ (`act1_proof_first` mặc định), và có cần thêm tốc độ khác ngoài `1.0x` hay không.
2. **Chặng 1 — Story & Shot Script (`/share-your-thought` → `video-shot-script`) → 🛑 `HUM-01`:**
   - Gọi `/share-your-thought` chốt story & tone.
   - Chạy `video-shot-script` xuất `docs/story-script.{md,json}` + PASS `verify_shot_script.mjs`.
   - Dừng `HUM-01` cho user duyệt kịch bản.
3. **Chặng 2 — Visual Direction & Asset Kit (`video-visual-assets`) → 🛑 `HUM-02`:**
   - Giải phẫu UI ref + motion ref, phân tách asset, tách nền cutout sạch halo (`cutout_alpha_clean.py`), chụp live UI 2× DPR (`capture_web_ref.py`).
   - Soi mắt mọi ảnh bằng `read_file` + PASS `verify_visual_assets.mjs --check-files`.
   - Dừng `HUM-02` cho user xem & chốt asset trước khi làm storyboard.
4. **Chặng 3 — Static Storyboards (`/product-designer` + `video-static-storyboard`) → 🛑 `HUM-03`:**
   - Kích hoạt `/product-designer` (kèm Brand/UI Ref Override).
   - Ở mode `act1_proof_first`: dựng & duyệt `Act 1` trước → chuyển nhanh sang Chặng 4+5 dựng **Act 1 Preview MP4 (giọng Đức Trí)** cho user chốt gu & giọng → quay lại chốt tiếp storyboard tĩnh `Act 2`, `Act 3`.
   - Mọi Act PASS `verify_static_storyboard.mjs --check-files`.
5. **Chặng 4 — Bilingual VieNeu-TTS `Đức Trí` & Dynamic Score (`video-voice-score`) → 🛑 `HUM-04`:**
   - Chạy `voice_tts_score_builder.py` (local ONNX CPU `/Users/apple/.local/share/vieneu-tts-venv`, cache từng shot, 0 quota API).
   - **BẮT BUỘC mở `vo-check.mp3` nghe bằng `read_file`**; sửa sạch bất kỳ từ Việt/Anh nào phát âm chưa chuẩn rồi chạy PASS `verify_voice_audio.mjs --check-files`.
6. **Chặng 5 — Motion Engine, Native Render & Pixel QA (`/product-designer` + `video-motion-render-qa`):**
   - Code `renders/full-video.html` theo `window.__seekToTime(t)` + xuất bản mặc định **`1.0x`** bằng `render_motion_mp4.py`.
   - Nếu user yêu cầu tốc độ khác (chậm hơn hoặc nhanh hơn, ví dụ `0.85x`, `1.15x`, `1.25x`): giữ nguyên bản `1.0x`, chạy thêm `render_motion_mp4.py --speed <val>` ở native `30fps`.
   - **BẮT BUỘC soi bằng `read_file`** cả contact sheet 16 khung lẫn 3–5 ảnh full-res spot-check; sửa mọi lỗi căn chỉnh rồi PASS `verify_motion_render.mjs --check-files`.
7. **Chặng 6 — Tổng hợp Pipeline Run & Kiểm Định Liên Hoàn 5 Tầng (`HUM-05`):**
   - Ghi `<project>/<slug>.pipeline-run.json` và chạy:
     ```sh
     node /Users/apple/.gemini/config/skills/video-production-orchestrator/scripts/verify_video_pipeline_run.mjs \
       --run-manifest "<project>/<slug>.pipeline-run.json" \
       --verify-downstream
     ```
   - Khi trả `exit 0` (`Errors: 0`), bàn giao bảng link `file://` đầy đủ MP4 (`1.0x` + các biến thể speed nếu có), contact sheet, `full-video.html`, `full-audio.wav`, cùng thông số thực tế (`ffmpeg -v error`, `ebur128 LUFS`) và ghi rõ mọi phạm vi chưa làm.

---

## 4. Do & Don't

### Do
- Luôn giữ chặt thứ tự **`/share-your-thought` → `video-shot-script` → `video-visual-assets` → `video-static-storyboard` → `video-voice-score` → `video-motion-render-qa`**.
- Luôn gọi trực tiếp `/share-your-thought` và `/product-designer` thay vì viết lại luật của chúng.
- Luôn chạy `--verify-downstream` trước khi báo hoàn thành.

### Don't
- Không nhảy thẳng từ ý tưởng sang vẽ storyboard mà bỏ qua bước chốt asset thật (`HUM-02`).
- Không dùng Gemini TTS `Bodi`, ElevenLabs hay bất kỳ TTS nào khác ngoài **VieNeu-TTS `Đức Trí`** trừ khi user yêu cầu đích danh (`voiceOverrideApproved: true`).
- Không bật `readyToPublish: true` khi còn bất kỳ Hard Gate nào `FAIL` hoặc chưa tự soi ảnh full-res spot-check + tự nghe `vo-check.mp3` bằng `read_file`.
