---
id: "channel-style-selection-matrix"
title: "Ma trận rubric chấm điểm & checklist chọn style thực chiến"
object_type: "guide"
domain: "business-video-style"
description: "Bảng điểm 5 tiêu chí giúp chấm nhanh một bài viết case study cụ thể để chọn style chính (primary) và lớp bổ trợ (secondary), kèm các lỗi chết người cần tránh."
when:
  - "Mỗi khi bắt đầu một tập case study mới và cần chốt nhanh template visual trước khi storyboard."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/business-case-video-style-261228/sources/brame-effective-videos-pmc.txt"
    sha256: "7582973b0f358a4cf33a7d0c2629026823c932bda99d0fa0700e02de23b6ec47"
  - uri: "_evidence/business-case-video-style-261228/sources/google-abcd-support.txt"
    sha256: "6e3ff9d0ae6731632822da0f7372710571672bd7f025e7ff43790a345e00c48e"
  - uri: "_evidence/business-case-video-style-261228/sources/nng-visual-hierarchy.txt"
    sha256: "d3dc8fae16534f3ececccfc39be6f25c03ad2bb53a9ba160e9ada51e8ecd9bee"
  - uri: "_evidence/business-case-video-style-261228/sources/nng-video-details.txt"
    sha256: "2810eb8ca64ddf8fa61df852098291efee7ce8a29b73964cdda2d32a0cca5e11"
  - uri: "_evidence/business-case-video-style-261228/sources/shotstack-safezone.txt"
    sha256: "94ee4186acc5cb170c5c98d04bf3b4a153ac6a1e8e5d50a2b9e907f4a30680da"
  - uri: "_evidence/business-case-video-style-261228/sources/pmc-redundancy-review.txt"
    sha256: "5e3bb8a47cc997b5681389ca5f8639c0f6c6a46e585b802ef71a7ef46abeb7c3"
link_types:
  - link_type: "cites"
    target_id: "vertical-916-safe-zone-meta"
  - link_type: "cites"
    target_id: "nng-max-three-contrast-levels"
  - link_type: "cites"
    target_id: "von-restorff-focal-isolation"
  - link_type: "cites"
    target_id: "hicks-law-frame-complexity"
  - link_type: "cites"
    target_id: "contradiction-verbal-redundancy-boundary"
  - link_type: "cites"
    target_id: "failure-extraneous-seductive-details"
  - link_type: "cites"
    target_id: "failure-small-video-details-distract"
  - link_type: "about"
    target_id: "minimalist-single-illustration"
  - link_type: "about"
    target_id: "diagram-whiteboard-data"
  - link_type: "about"
    target_id: "motion-doc-mixed-media"
  - link_type: "about"
    target_id: "talking-head-broll"
  - link_type: "about"
    target_id: "hybrid-character-animation"
  - link_type: "depends-on"
    target_id: "video-style-selection-framework"
  - link_type: "cites"
    target_id: "dual-ratio-render-specs"
---

## Purpose

Cung cấp **bảng chấm điểm thực chiến (Rubric 5 tiêu chí)** và **checklist kiểm tra trước khi render** để bạn chốt nhanh style cho từng bài viết case study business cụ thể, đồng thời chặn sớm các lỗi thiết kế phổ biến nhất.

## When to Use / When NOT

- **Khi nên dùng**: Dùng mỗi khi chuyển 1 bài viết phân tích business mới sang storyboard cho cả `9:16` và `16:9`.
- **Khi KHÔNG nên dùng**: Không dùng để đánh giá độ chính xác tài chính của bài viết (phải kiểm chứng nguồn số liệu gốc riêng).

## Core Knowledge Content

### 1. Ma trận chấm điểm nhanh (1–3 điểm / tiêu chí, chọn style có tổng cao nhất)

| Tiêu chí | `minimalist-single-illustration` | `diagram-whiteboard-data` | `motion-doc-mixed-media` | `talking-head-broll` | `hybrid-character-animation` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Giải thích cơ chế/số liệu trừu tượng** | 2 | **3** | 2 | 1 | **3** |
| **2. Chuyển đổi song song `9:16 ↔ 16:9` cùng kịch bản** | **3** | **3** | 2 | 2 | 1 |
| **3. Tốc độ sản xuất & sửa số liệu solo** | **3** | **3** | 2 | 2 | 1 |
| **4. Xây niềm tin cá nhân / cảm xúc người thật** | 1 | 1 | 2 | **3** | 2 |
| **5. Sức hút thị giác khi xem không bật tiếng** | **3** | **3** | **3** | 2 | **3** |
| **Tổng điểm (tối đa 15)** | **12** | **13** | 11 | 10 | 10 |

<!-- ease:claim id=dual-ratio-render-specs -->

> *Gợi ý đọc điểm:* **`diagram-whiteboard-data` (13/15)** và **`minimalist-single-illustration` (12/15)** là bộ đôi tối ưu nhất cho ràng buộc **1 nội dung → 2 tỉ lệ (`9:16` + `16:9`) → dễ làm bền vững**. Chỉ cộng thêm lớp `talking-head-broll` (nếu muốn tăng điểm tiêu chí 4) hoặc ảnh/video tư liệu `motion-doc` ở những beat cần chứng cứ thực tế.

<!-- ease:claim id=dual-ratio-render-specs -->

### 2. Checklist QA thị giác cho cả `9:16` và `16:9`

1. **Kiểm tra vùng an toàn `9:16`**: Mọi chữ to, số liệu và điểm nhấn cốt lõi trên khung `1080 × 1920` đã tránh **top `269 px`**, **bottom `672 px`**, **`65 px` hai bên** chưa (đủ an toàn cho Meta, và chừa rộng hơn góc phải cho YouTube Shorts/TikTok)?

<!-- ease:claim id=vertical-916-safe-zone-meta -->

2. **Kiểm tra phân cấp tương phản (≤3 mức)**: Khung hình có giới hạn tối đa 3 mức tương phản và 1 màu nhấn rõ rệt thay vì tô rực khắp nơi không?

<!-- ease:claim id=nng-max-three-contrast-levels -->

3. **Kiểm tra 1 điểm neo duy nhất (Von Restorff)**: Khi nheo mắt nhìn 1 giây (*squint test*), có đúng **1 hình hoặc 1 con số** thắng thế rõ ràng không?

<!-- ease:claim id=von-restorff-focal-isolation -->

4. **Kiểm tra tải lựa chọn (Hick's Law)**: Nếu một sơ đồ có nhiều hơn 3–4 nhánh hoặc con số mới, đã tách ra hiện lần lượt từng bước (*progressive reveal*) thay vì ném cả bảng ra cùng một lúc chưa?

<!-- ease:claim id=hicks-law-frame-complexity -->

5. **Kiểm tra *chữ to* tránh bẫy Redundancy**: Nếu video có voiceover, chữ to trên màn hình đã cô đọng thành **từ khóa/cụm ngắn chốt nghĩa** thay vì bê nguyên câu văn dài song song với lời đọc chưa?

<!-- ease:claim id=contradiction-verbal-redundancy-boundary -->

## Failure Modes (Mandatory)

- **Bê nguyên hiệu ứng trang trí bắt mắt nhưng vô nghĩa**: Mọi icon động, hạt sáng hay ảnh minh họa không gắn với ý kinh doanh đang nói đều là *seductive details* gây giảm khả năng hiểu và nhớ.

<!-- ease:claim id=failure-extraneous-seductive-details -->

- **Bối cảnh lộn xộn / chi tiết lỗi nhỏ**: Với cả cảnh quay thật lẫn hình minh họa, các chi tiết thừa nhỏ (vật thể nền, lỗi chính tả số liệu, logo lệch) dễ hút chú ý khỏi thông điệp chính của case study.

<!-- ease:claim id=failure-small-video-details-distract -->
