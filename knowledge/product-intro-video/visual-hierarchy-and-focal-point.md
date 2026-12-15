---
id: "visual-hierarchy-and-focal-point"
title: "Phân cấp thị giác và điểm nhấn (Visual Hierarchy & Focal Point)"
object_type: "concept"
domain: "product-video-craft"
description: "Nguyên lý tạo 1 focal point rõ ràng qua tương phản sắc độ/bão hòa, giới hạn 3 mức tương phản, hiệu ứng Von Restorff, quy luật Proximity và kiểm tra bằng Squint Test."
when:
  - "Bố cục khung hình demo sản phẩm, nổi bật vùng UI trọng tâm và loại bỏ nhiễu thị giác cạnh tranh."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/product-intro-video-261213/sources/nng-visual-hierarchy.txt"
    sha256: "d728be310aaf307212b6dcfa6ea619b2e619a10917fbd897272368ce7a4a07b8"
  - uri: "_evidence/product-intro-video-261213/sources/lawsofux-von-restorff.txt"
    sha256: "54fea864139d26e1f3e5283cd49b614d2495f54552bca76653716fb1a015c7cf"
  - uri: "_evidence/product-intro-video-261213/sources/lawsofux-proximity.txt"
    sha256: "809c4728723bbc1b7901c31a1aae03d4e0d195df2f019406635cb6f38d1cd76d"
  - uri: "_evidence/product-intro-video-261213/sources/google-abcd-framework.txt"
    sha256: "b42ba2ffcc212cc578315e8bf0bb60d7cf79777a82525a25a75888810004c0c1"
link_types:
  - link_type: "cites"
    target_id: "focal-point-single-emphasis"
  - link_type: "cites"
    target_id: "visual-hierarchy-scale-and-contrast-limits"
  - link_type: "cites"
    target_id: "gestalt-proximity-grouping"
  - link_type: "cites"
    target_id: "failure-competing-focal-points"
  - link_type: "about"
    target_id: "visual-hierarchy"
  - link_type: "about"
    target_id: "focal-point"
---

## Purpose

Hệ thống hóa các nguyên lý thị giác tạo nên một **focal point** (điểm nhấn duy nhất) rõ ràng và **visual hierarchy** (phân cấp thị giác) mạch lạc trong từng khung hình video giới thiệu sản phẩm, giúp mắt người xem lập tức đọc đúng thứ tự ưu tiên mà không bị rối.

## When to Use / When NOT

- **Khi nên dùng**: Khi dàn bố cục cảnh quay UI, làm mờ/phủ màn nền (*scrim/veil*), chọn kích cỡ chữ overlay, màu nhấn (*accent color*) hoặc thiết kế khung hình dừng (*keyframe*) cho video demo SaaS/app.
- **Khi KHÔNG nên dùng**: Không nên cắt giảm bối cảnh quá mức trong cảnh toàn cảnh thiết lập không gian (*establishing overview shot*) khi mục tiêu của cảnh đó là cho thấy toàn bộ cấu trúc hệ thống trước khi zoom vào điểm nhấn.

## Core Knowledge Content

### 1. Quy tắc một điểm nhấn (*Focal Point*) và Hiệu ứng cô lập Von Restorff

Trong một khung hình chứa nhiều thành phần UI tương đồng, thành phần khác biệt rõ rệt nhất về tương phản, kích thước hoặc trạng thái sẽ tự động thu hút ánh nhìn và được ghi nhớ tốt nhất (*Von Restorff / Isolation Effect*). Phân cấp thị giác tốt tổ chức các yếu tố bằng **màu sắc/tương phản sắc độ–bão hòa**, **tỷ lệ kích thước (scale)** và **gom nhóm (grouping)** để mắt người xem tiêu thụ thông tin đúng theo thứ tự quan trọng chủ đích.

<!-- ease:claim id=focal-point-single-emphasis -->

### 2. Giới hạn mức tương phản và giữ độ sáng cao cho mọi màn hình

Một khung hình "bắt mắt" không đến từ việc nhồi thật nhiều màu rực, mà từ sự tiết chế có kỷ luật: chỉ nên dùng **tối đa 3 mức biến thiên tương phản** (vì nếu mọi thứ đều tương phản mạnh thì cuối cùng không gì nổi bật cả), kết hợp nền/chủ thể sáng rõ, tương phản cao để dễ đọc trên cả màn hình điện thoại lẫn desktop và tránh để chữ/đồ họa phụ tranh chấp với chủ thể chính.

<!-- ease:claim id=visual-hierarchy-scale-and-contrast-limits -->

### 3. Gom nhóm thị giác bằng Luật Gần nhau (*Law of Proximity*)

Các đối tượng đặt gần nhau trong không gian khung hình sẽ được não bộ tự động hiểu là thuộc cùng một nhóm chức năng hoặc ý nghĩa, giúp người xem quét và giải mã một giao diện phức tạp nhanh hơn nhiều so với các thành phần rời rạc thiếu khoảng thở (*breathing room*).

<!-- ease:claim id=gestalt-proximity-grouping -->

## Failure Modes (Mandatory)

- **Nhiều điểm nhấn cạnh tranh nhau (*Competing Focal Points*) & Nhiễu thị giác (*Visual Clutter*)**: Khi quá nhiều nút bấm, thẻ thông tin, tiêu đề in hoa hoặc nhãn màu rực có kích thước và độ bão hòa ngang nhau chen chúc thiếu khoảng trống, không có thành phần nào thắng thế làm điểm neo ánh nhìn; người xem hoặc bỏ cuộc không muốn đọc, hoặc vô thức coi các vùng quá sặc sỡ như quảng cáo rác (*banner blindness*).

<!-- ease:claim id=failure-competing-focal-points -->

- **Chỉ dùng màu sắc đơn thuần để phân cấp**: Dễ gãy phân cấp với người xem khiếm khuyết thị giác màu hoặc trên màn hình điện thoại ngoài trời; luôn cần kết hợp thêm kích thước, độ đậm nét chữ (*font weight*) hoặc vùng sáng/mờ nền.
