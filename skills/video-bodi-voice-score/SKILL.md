---
name: video-bodi-voice-score
description: >-
  Generates broadcast-ready bilingual (Vietnamese + English) video voiceovers and dynamic
  procedural soundtracks strictly using Gemini TTS voice "Bodi" via gemini-api CLI (no ElevenLabs,
  no robotic macOS say, no brittle dual-voice edge-tts). Features per-shot WAV caching, automatic
  flash-tts -> flash-lite-tts Free Tier quota fallback, mandatory read_file audio listening audit,
  automatic mid-shot pause detection (full_timing.json), Hard Silence Drop + tactile SFX, -16 LUFS
  mastering, and 6 Hard Gates via scripts/verify_bodi_audio.mjs.
---

# Video Bodi Voice & Dynamic Score (`video-bodi-voice-score`)

Skill chuyên sản xuất trọn gói **âm thanh kể chuyện song ngữ Việt–Anh** dùng độc quyền **Gemini TTS (`gemini-api tts`) giọng `Bodi`** (`Quiet and intimate · Low pitch`, masculine) kết hợp nhạc nền procedural theo diễn biến cảm xúc từng Act, **Hard Silence Drop**, diegetic SFX và chuẩn hóa âm lượng phát hành **`-16.0 LUFS`**.

> **Chuẩn Giọng Khóa Cứng:** Từ nay về sau **CHỈ DÙNG Gemini TTS giọng `Bodi`** (đọc tự nhiên cả tiếng Việt lẫn thuật ngữ tiếng Anh trên cùng một giọng, không tách 2 giọng, bỏ hẳn ElevenLabs / `edge-tts` / `say`).

* Hợp đồng đầu ra JSON (`v1.0.0`): [resources/bodi-audio-contract.json](./resources/bodi-audio-contract.json)
* Hard Gate Validator (`HG-01` → `HG-06`): [scripts/verify_bodi_audio.mjs](./scripts/verify_bodi_audio.mjs)
* Script tổng hợp Bodi VO + Nhạc nền 3 pha + SFX + Timeline: [scripts/bodi_tts_score_builder.py](./scripts/bodi_tts_score_builder.py)
* Soft Gate Checklist (Cổng Nghe Bắt Buộc): [references/soft-gate-checklist.md](./references/soft-gate-checklist.md)

---

## 1. Output Contract

Xuất bộ file vào `<project>/audio/` tuân thủ **`bodi-audio-contract` (`v1.0.0`)**:
- `audio/cache/<shotId>_bodi_raw.wav` — cache từng câu (không bao giờ gọi lại câu đã đạt để bảo vệ Free Tier quota!).
- `audio/vo-check.mp3` — bản ghép chỉ có giọng `Bodi` để agent **nghe kiểm định bắt buộc bằng `read_file`** và gửi user duyệt.
- `audio/full_timing.json` — bảng mốc thời gian chính xác từng mili-giây (`start`, `end`, `vo`, `split`, `silence`, `click`, `endcard`) dùng làm nguồn sự thật duy nhất (audio-first) cho `video-motion-render-qa`.
- `audio/full-audio.wav` — bản mix stereo `48kHz`, chuẩn hóa `loudnorm=I=-16:TP=-1.5:LRA=11`.
- `audio/audio.manifest.json` — manifest kiểm định.

---

## 2. Hệ Thống Quality Gates (4 Tầng)

| Tầng Gate | Cơ chế thực thi | Quy tắc & Tiêu chí bắt buộc |
| :--- | :--- | :--- |
| **Input Gate** | `node /Users/apple/.gemini/config/skills/video-bodi-voice-score/scripts/verify_bodi_audio.mjs --check-input --script <story-script.json>` | Kiểm tra `gemini-api whoami` đã đăng nhập Keychain hợp lệ và `story-script.json` tồn tại. **Chưa đăng nhập → DỪNG NGAY**, hướng dẫn chạy `gemini-api auth`. |
| **Human Gate (`HUM-04`)** | Gửi `vo-check.mp3` (hoặc preview Act 1) | Cho user nghe duyệt giọng `Bodi` và nhịp đọc trước khi tốn thời gian render full video *(tùy chọn bỏ qua khi `--auto-approve`)*. |
| **Soft Gate (Cổng Nghe Bắt Buộc)** | **Mở `vo-check.mp3` bằng `read_file`** + rà [references/soft-gate-checklist.md](./references/soft-gate-checklist.md) | Nghe thật từng từ tiếng Việt và từng thuật ngữ/viết tắt tiếng Anh (`AI`, `QC`, `B2B`, `SLA`...). Hễ câu nào phát âm sai → sửa `ttsText`/`ttsStyle`, xóa **duy nhất** `<shotId>_bodi_raw.wav` của câu đó và chạy lại! |
| **Hard Gate (`HG-01` → `HG-06`)** | `node /Users/apple/.gemini/config/skills/video-bodi-voice-score/scripts/verify_bodi_audio.mjs --manifest <audio.manifest.json> --check-files` | `HG-01` Header contract & `voice === "Bodi"`; `HG-02` Đủ cache WAV (> 12KB) cho mọi shot trong phạm vi; `HG-03` `full_timing.json` đơn điệu tăng, không âm, không trùng mốc; `HG-04` `full-audio.wav` & `vo-check.mp3` tồn tại thật; `HG-05` Đo trực tiếp bằng `ffmpeg ebur128` đạt **`-16.0 ± 1.0 LUFS`**; `HG-06` Ghi nhận `listeningAuditPassed === true`. |

---

## 3. Quy Trình Thực Thi (5 Bước)

1. **Bước 1 — Pre-Flight Auth & Input Gate:**
   - Chạy `--check-input` (tự kiểm tra `/Users/apple/.local/bin/gemini-api whoami`).
2. **Bước 2 — Chạy Script Tạo Voice Bodi + Dynamic Score:**
   ```sh
   python3 /Users/apple/.gemini/config/skills/video-bodi-voice-score/scripts/bodi_tts_score_builder.py \
     --script "<project>/docs/story-script.json" \
     --out-dir "<project>/audio" \
     --scope "<act1|full>" \
     --voice "Bodi"
   ```
   - Cơ chế chống chạm quota `429` tích hợp sẵn: tự dùng cache nếu đã có, ưu tiên `gemini-3.8-flash-tts`, khi gặp `429`/`quota` tự chuyển mượt sang `gemini-3.8-flash-lite-tts` (cùng giọng `Bodi`, tách hạn mức Free Tier) và tự chờ giãn nhịp RPM `22s` khi cần.
3. **Bước 3 — Cổng Nghe Bắt Buộc (`read_file` trên `vo-check.mp3`):**
   - Mở trực tiếp `<project>/audio/vo-check.mp3` bằng `read_file`.
   - Kiểm tra 100% từ tiếng Việt (dấu thanh tự nhiên, không nuốt chữ) và 100% từ/viết tắt tiếng Anh.
   - Nếu 1 câu đọc lỗi: cập nhật `ttsText`/`ttsStyle` trong `story-script.json`, xóa đúng file `audio/cache/<shotId>_bodi_raw.wav` rồi chạy lại `bodi_tts_score_builder.py` (các câu đạt sẽ dùng lại cache, tốn 0 quota!).
4. **Bước 4 — Chạy Hard Gate (`HG-01` → `HG-06`):**
   ```sh
   node /Users/apple/.gemini/config/skills/video-bodi-voice-score/scripts/verify_bodi_audio.mjs \
     --manifest "<project>/audio/audio.manifest.json" \
     --check-files
   ```
5. **Bước 5 — Bàn giao (`HUM-04`):**
   - Gửi link `vo-check.mp3`, `full-audio.wav`, `full_timing.json` cùng thông số `ebur128` (`-16.0 LUFS`) trước khi chuyển sang `video-motion-render-qa`.

---

## 4. Do & Don't

### Do
- Luôn bảo toàn thư mục `audio/cache/` — chỉ xóa duy nhất file `<shotId>_bodi_raw.wav` của câu cần sửa phát âm.
- Luôn để **audio dẫn đường timeline** (`full_timing.json` sinh từ độ dài thực tế của giọng `Bodi`, không ép đọc nhanh để vừa khung cứng).

### Don't
- **Không dùng ElevenLabs, macOS `say`, hay ghép 2 giọng `edge-tts`** (trừ khi user yêu cầu đích danh thay đổi quy chuẩn).
- **Không báo xong khi chưa tự mở `vo-check.mp3` nghe bằng `read_file`.**
- **Không chạy lại toàn bộ 11 câu TTS khi chỉ sửa 1 câu.**
