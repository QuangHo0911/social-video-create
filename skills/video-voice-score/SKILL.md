---
name: video-voice-score
description: >-
  Generates broadcast-ready bilingual (Vietnamese + English) video voiceovers and dynamic
  procedural soundtracks strictly using local VieNeu-TTS v3 Turbo voice "Đức Trí" (Southern
  Vietnamese male storyteller, offline ONNX CPU, zero API quota limits). Features per-shot WAV
  caching, mandatory read_file audio listening audit, automatic mid-shot pause detection
  (full_timing.json), Hard Silence Drop + tactile SFX, -16 LUFS mastering, and 6 Hard Gates
  via scripts/verify_voice_audio.mjs.
---

# Video Voice & Dynamic Score (`video-voice-score`)

Skill chuyên sản xuất trọn gói **âm thanh kể chuyện song ngữ Việt–Anh** dùng mặc định **VieNeu-TTS v3 Turbo (ONNX CPU offline) giọng `Đức Trí`** (`Nam · Nam · Phong cách đọc truyện`) kết hợp nhạc nền procedural theo diễn biến cảm xúc từng Act, **Hard Silence Drop**, diegetic SFX và chuẩn hóa âm lượng phát hành **`-16.0 LUFS`**.

> **Chuẩn Giọng Mặc Định Khóa Cứng:** Từ nay về sau **CHỈ DÙNG VieNeu-TTS giọng `Đức Trí`** (chạy local offline trên `/Users/apple/.local/share/vieneu-tts-venv`, không tốn quota API, đã bỏ mặc định `Bodi` / Gemini TTS, không dùng ElevenLabs / `edge-tts` / `say`).

* Hợp đồng đầu ra JSON (`v1.0.0`): [resources/voice-audio-contract.json](./resources/voice-audio-contract.json)
* Hard Gate Validator (`HG-01` → `HG-06`): [scripts/verify_voice_audio.mjs](./scripts/verify_voice_audio.mjs)
* Script tổng hợp `Đức Trí` VO + Nhạc nền 3 pha + SFX + Timeline: [scripts/voice_tts_score_builder.py](./scripts/voice_tts_score_builder.py)
* Soft Gate Checklist (Cổng Nghe Bắt Buộc): [references/soft-gate-checklist.md](./references/soft-gate-checklist.md)

---

## 1. Output Contract

Xuất bộ file vào `<project>/audio/` tuân thủ **`voice-audio-contract` (`v1.0.0`)**:
- `audio/cache/<shotId>_ductri_raw.wav` — cache từng câu (không tổng hợp lại câu đã đạt).
- `audio/vo-check.mp3` — bản ghép chỉ có giọng `Đức Trí` để agent **nghe kiểm định bắt buộc bằng `read_file`** và gửi user duyệt.
- `audio/full_timing.json` — bảng mốc thời gian chính xác từng mili-giây (`start`, `end`, `vo`, `split`, `silence`, `click`, `endcard`) dùng làm nguồn sự thật duy nhất (audio-first) cho `video-motion-render-qa`.
- `audio/full-audio.wav` — bản mix stereo `48kHz`, chuẩn hóa `loudnorm=I=-16:TP=-1.5:LRA=11`.
- `audio/audio.manifest.json` — manifest kiểm định.

---

## 2. Hệ Thống Quality Gates (4 Tầng)

| Tầng Gate | Cơ chế thực thi | Quy tắc & Tiêu chí bắt buộc |
| :--- | :--- | :--- |
| **Input Gate** | `node /Users/apple/.gemini/config/skills/video-voice-score/scripts/verify_voice_audio.mjs --check-input --script <story-script.json>` | Kiểm tra `story-script.json` tồn tại và Python runtime VieNeu-TTS (`VIENEU_PYTHON` hoặc `/Users/apple/.local/share/vieneu-tts-venv/bin/python`) import được `vieneu`. |
| **Human Gate (`HUM-04`)** | Gửi `vo-check.mp3` (hoặc preview Act 1) | Cho user nghe duyệt giọng `Đức Trí` và nhịp đọc trước khi tốn thời gian render full video *(tùy chọn bỏ qua khi `--auto-approve`)*. |
| **Soft Gate (Cổng Nghe Bắt Buộc)** | **Mở `vo-check.mp3` bằng `read_file`** + rà [references/soft-gate-checklist.md](./references/soft-gate-checklist.md) | Nghe thật từng từ tiếng Việt và từng thuật ngữ/tên riêng/viết tắt tiếng Anh (`USD`, `specialty`, `Em Village`, `A.I.`, `Q.C.`...). Hễ câu nào phát âm sai → sửa `ttsText`, xóa **duy nhất** `<shotId>_ductri_raw.wav` của câu đó và chạy lại! |
| **Hard Gate (`HG-01` → `HG-06`)** | `node /Users/apple/.gemini/config/skills/video-voice-score/scripts/verify_voice_audio.mjs --manifest <audio.manifest.json> --check-files` | `HG-01` Header contract, `provider === "vieneu-tts"` & `voice === "Đức Trí"`; `HG-02` Đủ cache WAV (> 12KB) cho mọi shot trong phạm vi; `HG-03` `full_timing.json` đơn điệu tăng, không âm, không trùng mốc; `HG-04` `full-audio.wav` & `vo-check.mp3` tồn tại thật; `HG-05` Đo trực tiếp bằng `ffmpeg ebur128` đạt **`-16.0 ± 1.2 LUFS`**; `HG-06` Ghi nhận `listeningAuditPassed === true`. |

---

## 3. Quy Trình Thực Thi (5 Bước)

1. **Bước 1 — Pre-Flight VieNeu-TTS & Input Gate:**
   - Chạy `--check-input` (xác minh `story-script.json` và môi trường `vieneu`).
   - Lưu ý cài đặt: luôn ghim `tokenizers>=0.20,<1.0` trong `vieneu-tts-venv` nếu cần cài lại.
2. **Bước 2 — Chạy Script Tạo Voice `Đức Trí` + Dynamic Score:**
   ```sh
   python3 /Users/apple/.gemini/config/skills/video-voice-score/scripts/voice_tts_score_builder.py \
     --script "<project>/docs/story-script.json" \
     --out-dir "<project>/audio" \
     --scope "<act1|full>" \
     --voice "Đức Trí"
   ```
   - Chạy offline ONNX CPU (RTF ~`0.32–0.38` trên Apple Silicon, `48 kHz` gốc, không giới hạn quota API).
3. **Bước 3 — Cổng Nghe Bắt Buộc (`read_file` trên `vo-check.mp3`):**
   - Mở trực tiếp `<project>/audio/vo-check.mp3` bằng `read_file`.
   - Kiểm tra 100% từ tiếng Việt và từ/tên riêng/viết tắt tiếng Anh (vd `M Village` → viết `"Em Village"` trong `ttsText`, `USD` viết trần không chấm).
   - Nếu 1 câu đọc lỗi: cập nhật `ttsText` trong `story-script.json`, xóa đúng file `audio/cache/<shotId>_ductri_raw.wav` rồi chạy lại `voice_tts_score_builder.py` (các câu đạt dùng lại cache).
4. **Bước 4 — Chạy Hard Gate (`HG-01` → `HG-06`):**
   ```sh
   node /Users/apple/.gemini/config/skills/video-voice-score/scripts/verify_voice_audio.mjs \
     --manifest "<project>/audio/audio.manifest.json" \
     --check-files
   ```
5. **Bước 5 — Bàn giao (`HUM-04`):**
   - Gửi link `vo-check.mp3`, `full-audio.wav`, `full_timing.json` cùng thông số `ebur128` (`-16.0 LUFS`) trước khi chuyển sang `video-motion-render-qa`.

---

## 4. Do & Don't

### Do
- Luôn bảo toàn thư mục `audio/cache/` — chỉ xóa duy nhất file `<shotId>_ductri_raw.wav` của câu cần sửa phát âm.
- Luôn để **audio dẫn đường timeline** (`full_timing.json` sinh từ độ dài thực tế của giọng `Đức Trí`, không ép đọc nhanh để vừa khung cứng).

### Don't
- **Không dùng Gemini TTS `Bodi`, ElevenLabs, macOS `say`, hay ghép 2 giọng `edge-tts`** (trừ khi user yêu cầu đích danh ghi đè `voiceOverrideApproved: true`).
- **Không báo xong khi chưa tự mở `vo-check.mp3` nghe bằng `read_file`.**
- **Không chạy lại toàn bộ 11 câu TTS khi chỉ sửa 1 câu.**
