---
id: "video-style-selection-framework"
title: "Framework quyết định chọn style video case study (9:16 + 16:9)"
object_type: "decision-record"
domain: "business-video-style"
description: "Quyết định kiến trúc chọn style tối ưu theo 4 trục: độ trừu tượng của cơ chế kinh doanh, khả năng re-flow 9:16↔16:9 cùng nội dung, mục tiêu tin cậy/tò mò và nguồn lực sản xuất."
when:
  - "Trước khi sản xuất hàng loạt series video phân tích tại sao các doanh nghiệp thành công."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/business-case-video-style-261228/sources/brame-effective-videos-pmc.txt"
    sha256: "7582973b0f358a4cf33a7d0c2629026823c932bda99d0fa0700e02de23b6ec47"
  - uri: "_evidence/business-case-video-style-261228/sources/pmc-anim-old.txt"
    sha256: "6e3ab34d67c4f29139790b4695a18ca0c6141889dd51d3f4d60df62f7b06b378"
  - uri: "_evidence/business-case-video-style-261228/sources/eduvoice-whiteboard.txt"
    sha256: "b893ee54d33dd09c67ce6924e1746aabb2240fbab6391c7f10ff6163b056d533"
  - uri: "_evidence/business-case-video-style-261228/sources/shotstack-safezone.txt"
    sha256: "94ee4186acc5cb170c5c98d04bf3b4a153ac6a1e8e5d50a2b9e907f4a30680da"
  - uri: "_evidence/business-case-video-style-261228/sources/google-abcd-support.txt"
    sha256: "6e3ff9d0ae6731632822da0f7372710571672bd7f025e7ff43790a345e00c48e"
  - uri: "_evidence/business-case-video-style-261228/sources/hbs-data-storytelling.txt"
    sha256: "741bc4801499d289c36ed79c7a4c09bdb43d767a423a447110430745c83cde7f"
link_types:
  - link_type: "cites"
    target_id: "matching-modality-to-content"
  - link_type: "cites"
    target_id: "animation-advantage-procedural-knowledge"
  - link_type: "cites"
    target_id: "talkinghead-trust-vs-animation-maintainability"
  - link_type: "cites"
    target_id: "dual-ratio-render-specs"
  - link_type: "cites"
    target_id: "google-abcd-tight-framing-no-clutter"
  - link_type: "cites"
    target_id: "video-three-element-framework"
  - link_type: "cites"
    target_id: "hbs-data-storytelling-triad"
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
    target_id: "cognitive-multimedia-learning-principles"
  - link_type: "depends-on"
    target_id: "cross-ratio-retention-and-packaging"
  - link_type: "depends-on"
    target_id: "business-storytelling-narrative-arcs"
  - link_type: "depends-on"
    target_id: "style-archetypes-comparison"
---

## Purpose

Quyết định một **framework chọn style video** có căn cứ khoa học cho series kể case study phân tích business thành công, đáp ứng ràng buộc đặc thù: **cùng 1 nội dung, cùng 1 độ dài (theo bài viết), xuất song song cả `9:16` (mobile-first) lẫn `16:9` (desktop)**.

## When to Use / When NOT

- **Khi nên dùng**: Khi chốt **style chuẩn (core visual system)** cho kênh hoặc series case study mới trước khi đổ công làm template và sản xuất hàng loạt.
- **Khi KHÔNG nên dùng**: Không dùng cho các video phóng sự hiện trường thuần túy (nơi cảnh quay gốc chính là bằng chứng không thể thay bằng đồ họa).

## Core Knowledge Content

### 1. Quyết định kiến trúc đề xuất (Recommended Default)

Dựa trên giao điểm của 4 trục đánh giá — *(1) quản lý tải nhận thức, (2) khớp phương thức với cơ chế kinh doanh, (3) khả năng reflow `9:16↔16:9`, và (4) chi phí bảo trì cho solo/nhóm nhỏ* — cấu hình thắng lợi nhất cho series phân tích business song song hai tỉ lệ là **mô hình lai nhẹ 2 lớp (`Vector-First Dual-Ratio Core`)**:

<!-- ease:claim id=video-three-element-framework -->

- **Lớp chính (`diagram-whiteboard-data` + `minimalist-single-illustration`)**: Dựng bằng vector/HTML/SVG mô-đun — giữ **1 hình minh họa trung tâm / 1 sơ đồ biến đổi trạng thái** ở lõi an toàn và tách rời **khối chữ to từ khóa** để tự động dàn lại giữa `9:16` (trên–dưới) và `16:9` (trái–phải).

<!-- ease:claim id=dual-ratio-render-specs -->

- **Lớp gia vị tùy bài (`talking-head-broll` hoặc `motion-doc-mixed-media`)**: Chỉ chèn ngắn 1–2 beat ảnh thật/logo/tài liệu gốc để tăng độ xác thực số liệu hoặc gương mặt ở đoạn mở/kết khi muốn xây thương hiệu cá nhân.

<!-- ease:claim id=talkinghead-trust-vs-animation-maintainability -->

### 2. Cây quyết định 4 bước dựa trên bằng chứng

1. **Bước 1 — Phân loại bản chất bài viết (*Matching Modality*)**: Khớp loại hình ảnh với nội dung cốt lõi thay vì dùng chung một vỏ bọc cho mọi ý.

<!-- ease:claim id=matching-modality-to-content -->

   - Nếu bài viết phân tích **cơ chế vận hành / dòng tiền / flywheel / unit economics** → ưu tiên **`diagram-whiteboard-data`**, vì animation vượt trội nhất ở kiến thức quy trình và quan hệ biến đổi.

<!-- ease:claim id=animation-advantage-procedural-knowledge -->

   - Nếu bài viết phân tích **triết lý thương hiệu / định vị / tâm lý giá** → ưu tiên **`minimalist-single-illustration`** (ẩn dụ rõ + chữ to chốt nghĩa).

<!-- ease:claim id=matching-modality-to-content -->

   - Nếu bài viết kể **sự kiện / thương vụ kịch tính có tư liệu báo chí** → thêm cảnh **`motion-doc-mixed-media`** có cắt gọn tight-framing.

<!-- ease:claim id=google-abcd-tight-framing-no-clutter -->

2. **Bước 2 — Kiểm tra mục tiêu uy tín cá nhân vs khả năng bảo trì**: Nếu muốn khán giả nhớ mặt người phân tích và xây niềm tin nhanh, đưa **`talking-head-broll`** làm host ở hook/kết; nếu ưu tiên kênh faceless dễ sửa số liệu và tái sử dụng đa ngôn ngữ, giữ **`diagram` / `illustration`**.

<!-- ease:claim id=talkinghead-trust-vs-animation-maintainability -->

3. **Bước 3 — Kiểm tra khả năng xuất song song `9:16` và `16:9` cùng kịch bản**: Mọi tài sản visual phải xuất được hai bản chuẩn `1080×1920` (TikTok/Shorts/Reels) và `1920×1080` (YouTube/Facebook ngang) mà không phải dựng lại nội dung từ đầu.

<!-- ease:claim id=dual-ratio-render-specs -->

   - Thiết kế **khung hình chặt (*tight framing*)**, ít lớp trang trí cạnh tranh để rõ ngay cả trên màn hình điện thoại nhỏ lẫn màn hình desktop (theo Google ABCD).

<!-- ease:claim id=google-abcd-tight-framing-no-clutter -->

4. **Bước 4 — Khóa 3 trụ cột chất lượng video**: Với mọi độ dài bài viết, đảm bảo cân bằng *tải nhận thức — gắn kết — kích thích tư duy chủ động* (Brame, 2016) và gắn mọi con số với mạch *Data Storytelling* (bối cảnh → xung đột → cơ chế → kết quả).

<!-- ease:claim id=video-three-element-framework -->

<!-- ease:claim id=hbs-data-storytelling-triad -->

## Failure Modes (Mandatory)

- **Dùng 1 layout `16:9` cố định rồi chèn viền mờ/cắt mép sang `9:16`**: Gây vỡ bố cục, cắt cụt sơ đồ và làm giảm trải nghiệm mobile-first; cần tách lớp `stage-visual` và `stage-headline` từ đầu thay vì cắt ảnh phẳng.
- **Nhầm lẫn "style đẹp" với "nội dung đúng nhịp"**: Chọn *hybrid-character-animation* hoặc *motion-doc* quá cầu kỳ khi chưa kiểm chứng được kịch bản ABT sẽ làm kiệt sức sản xuất trước khi kênh kịp tích lũy dữ liệu khán giả.
