---
name: video-shot-script
description: >-
  Converts an approved story from /share-your-thought into a structured multi-act, shot-by-shot
  video script (story-script.md + story-script.json) ready for visual production and VieNeu-TTS
  Đức Trí bilingual (Vietnamese + English) voiceover. Enforces 1-to-1 Challenge-to-Action logic audit,
  optional empathy beats, dual displayText vs Đức Trí phonetic ttsText/ttsStyle normalization, silence
  drop rhythm cues, and 5 deterministic Hard Gates via scripts/verify_shot_script.mjs.
---

# Video Shot Script (`video-shot-script`)

Skill mỏng chuyên chuyển hóa cốt truyện đã chốt từ **`/share-your-thought`** thành **bản phân cảnh chi tiết theo Act/Shot + kịch bản đọc thoại song ngữ chuẩn hóa cho VieNeu-TTS `Đức Trí`** cho **bất kỳ video nào** (case study, product launch, demo, tutorial, social storytelling).

> **Nguyên tắc Zero Duplication:** KHÔNG tự bịa lại 24 công thức kể chuyện. Nếu người dùng chưa chốt cốt truyện gốc, **BẮT BUỘC kích hoạt `/share-your-thought` (`/Users/apple/.gemini/config/skills/share-your-thought/SKILL.md`) ở Bước 1** để chốt mạch chuyện & tone trước khi chạy skill này.

* Hợp đồng đầu ra JSON (`v1.0.0`): [resources/shot-script-contract.json](./resources/shot-script-contract.json)
* Hard Gate Validator (`HG-01` → `HG-05`): [scripts/verify_shot_script.mjs](./scripts/verify_shot_script.mjs)
* Soft Gate Checklist: [references/soft-gate-checklist.md](./references/soft-gate-checklist.md)
* Quy tắc phiên âm viết tắt/tên riêng cho VieNeu-TTS `Đức Trí`: [references/vieneu-pronunciation-rules.md](./references/vieneu-pronunciation-rules.md)

---

## 1. Output Contract

Xuất cặp file `<project>/docs/story-script.md` và `<project>/docs/story-script.json` theo hợp đồng **`shot-script-contract` (`v1.0.0`)** gồm 6 cụm khóa bắt buộc: `meta`, `sourceStory`, `logicAudit`, `empathyBeats`, `acts`, và `shots`.

Mỗi phần tử trong `shots[]` bắt buộc tách bạch 2 lớp chữ:
1. **`displayText`**: chữ sạch hiển thị trên hình (`Service Blueprint`, `AI`, `QC`, `B2B`, `SLA`).
2. **`ttsText` + `ttsStyle`**: bản đọc chuẩn hóa cho **VieNeu-TTS `Đức Trí`** — xử lý từ viết tắt dễ bị đọc theo âm Việt (`A.I.`, `Q.C.`, `S.L.A.`, `U.I.`, `A.P.I.`), chữ cái đơn trước tên riêng (`M Village` → `Em Village`), `USD` viết trần không chấm, kèm ghi chú sắc thái & điểm cần nghe kiểm định trong `ttsStyle`.

---

## 2. Hệ Thống Quality Gates (4 Tầng)

| Tầng Gate | Cơ chế thực thi | Quy tắc & Tiêu chí bắt buộc |
| :--- | :--- | :--- |
| **Input Gate** | `node /Users/apple/.gemini/config/skills/video-shot-script/scripts/verify_shot_script.mjs --check-input --slug <slug> --aspect <16:9\|9:16> --language <vi_en_bilingual\|vi_only\|en_only> --formula <CAR\|SCQA\|ABT\|PAS\|STAR\|OTHER>` | Xác nhận có `slug`, tỷ lệ khung hình, chế độ ngôn ngữ và công thức cốt truyện từ `/share-your-thought`. **Thiếu → DỪNG NGAY**, hỏi lại user. |
| **Human Gate (`HUM-01`)** | Dừng xác nhận ngắn với user | Trình bày bảng phân cảnh Act/Shot, kiểm chứng 1-1 *Challenge ↔ Action*, các điểm dữ liệu thật (`proofFacts`) và vị trí *Empathy Beat* + *Silence Drop* để user duyệt trước khi sang `video-visual-assets`. |
| **Soft Gate** | Tự rà soát theo [references/soft-gate-checklist.md](./references/soft-gate-checklist.md) | Kiểm tra không mâu thuẫn nhân quả, không bịa số liệu, độ dài thoại vừa 1 hơi thở (`10–35` từ/shot), có điểm thở thị giác giữa các cảnh. |
| **Hard Gate (`HG-01` → `HG-05`)** | `node /Users/apple/.gemini/config/skills/video-shot-script/scripts/verify_shot_script.mjs --manifest <story-script.json> --markdown <story-script.md>` | `HG-01` Header contract, `targetVoice === "Đức Trí"` (trừ khi `voiceOverrideApproved=true`) & 0 placeholder; `HG-02` Đủ Acts/Shots liên kết khớp `actId` & `shotId` duy nhất; `HG-03` Khóa `logicAudit.challengeActionAligned === true` & không bịa dữ liệu; `HG-04` Mọi shot có đủ `displayText`, `ttsText`, `ttsStyle`, `audioCue` và đã chuẩn hóa acronym cho `Đức Trí` khi `vi_en_bilingual`; `HG-05` Có ít nhất 1 nhịp chuyển `silence_drop` hoặc `contrast_cut` và file Markdown chứa đủ mọi `shotId`. |

---

## 3. Quy Trình Thực Thi (5 Bước)

1. **Bước 1 — Chốt cốt truyện gốc bằng `/share-your-thought`:**
   - Nếu user chỉ mới đưa ý tưởng thô, kích hoạt `/share-your-thought` để chọn công thức (CAR/SCQA/ABT/PAS...), bổ sung thông tin thiếu và chốt đoạn story gốc.
   - Chạy `--check-input` trên `scripts/verify_shot_script.mjs`.
2. **Bước 2 — Kiểm lỗi logic 1-1 & Chèn Empathy Beat:**
   - Soi đối xứng *Challenge ↔ Action*: Action phải giải quyết **đúng nút thắt** đã nêu ở Challenge (ví dụ: không viết *"gặp người thật thì rời rạc"* rồi Action lại là *"đi gặp người thật"* — phải tách rõ nút thắt là *"tự ghi chép, tổng hợp thủ công"*).
   - Hỏi nhanh user có muốn thêm 1 **Empathy Beat** (góc nhìn đồng cảm con người/hậu trường) trước kết luận hay không.
3. **Bước 3 — Chia Act/Shot & Tách 2 Cột Song Ngữ (`displayText` vs `ttsText`):**
   - Chia thành `2–4` Acts (phổ biến nhất là 3 Acts: *Act 1 Hook/Tension → Act 2 Turn/Proof → Act 3 Insight/Empathy/Resolution*), mỗi Act `2–5` shots (`s11`, `s12`, ...).
   - Chọn ít nhất 1 điểm **Hard Silence Drop** (`audioCue: "silence_drop"`) ngay trước cú chuyển sang giải pháp để tạo tương phản mạnh.
   - Áp quy tắc [references/vieneu-pronunciation-rules.md](./references/vieneu-pronunciation-rules.md) để chuẩn hóa `ttsText` và `ttsStyle` cho giọng **VieNeu-TTS `Đức Trí`**.
4. **Bước 4 — Chạy Soft Gate & Hard Gate (`HG-01` → `HG-05`):**
   ```sh
   node /Users/apple/.gemini/config/skills/video-shot-script/scripts/verify_shot_script.mjs \
     --manifest "<project>/docs/story-script.json" \
     --markdown "<project>/docs/story-script.md"
   ```
   Sửa hết mọi `[FAIL HG-XX]` cho tới khi `Errors: 0`.
5. **Bước 5 — Bàn giao & Chốt duyệt (`HUM-01`):**
   - Gửi link `file://` tới `story-script.md` và `story-script.json`, bảng tóm tắt các Act/Shot, và kết quả `PASS` để user duyệt trước khi sang `video-visual-assets`.

---

## 4. Do & Don't

### Do
- Luôn gọi `/share-your-thought` trước khi viết phân cảnh nếu câu chuyện chưa chốt rõ công thức và tone.
- Luôn ghi rõ `proofFacts[]` bằng dữ liệu thật user cung cấp; mọi phần còn thiếu phải đánh dấu rõ là chưa có dữ liệu.
- Tách riêng `displayText` (đẹp mắt trên hình) và `ttsText` (chuẩn phát âm cho `Đức Trí`).

### Don't
- Không tự sao chép lại 24 công thức của `/share-your-thought` vào file kết quả.
- Không nhồi quá 40 từ vào một shot (sẽ làm khung hình bị chật chữ và kéo dài nhịp cắt quá chậm).
- Không để từ viết tắt dễ đọc nhầm tiếng Việt (`AI`, `QC`, `SLA`, `UI`) nguyên trần trong `ttsText` mà thiếu hướng dẫn phát âm ở `ttsStyle`.
