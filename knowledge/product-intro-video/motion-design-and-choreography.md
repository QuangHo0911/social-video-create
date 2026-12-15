---
id: "motion-design-and-choreography"
title: "Chuyển động, Easing và Biên đạo UI (Motion Design & Choreography)"
object_type: "guide"
domain: "product-video-craft"
description: "Hướng dẫn chọn đường cong easing tự nhiên, khung thời gian 100-500 ms theo quãng di chuyển, tối ưu compositor transform/opacity và phòng tránh lỗi rối loạn tiền đình."
when:
  - "Thiết kế animation cho UI showcase, zoom/pan màn hình sản phẩm hoặc kiểm tra độ mượt và an toàn thị giác."
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "_evidence/product-intro-video-261213/sources/nng-animation-duration.txt"
    sha256: "9285fa14b7a7bc6425d402c08ac654469917482b2c46bf62d10bceaf1a452535"
  - uri: "_evidence/product-intro-video-261213/sources/nng-animation-purpose.txt"
    sha256: "e70f56c6491b50c55a25d4f1cdc100dcef61b11301efc4166021092e79abdacf"
  - uri: "_evidence/product-intro-video-261213/sources/smashing-animation-system.txt"
    sha256: "6f627a612f5927341573b80165585ec5a7817fda289988ce72070f0bb468726a"
  - uri: "_evidence/product-intro-video-261213/sources/webdev-animations-guide.txt"
    sha256: "ace307d9ded013d41a1b17c0c090b884deedd69e2e2481bcd8fed70b787ceefb"
  - uri: "_evidence/product-intro-video-261213/sources/w3c-wcag-animation.txt"
    sha256: "1e9ee9094e547b2188bfe549ac0c707d46353f63f0700e9a2bd86ab847220314"
  - uri: "_evidence/product-intro-video-261213/sources/mdn-reduced-motion.txt"
    sha256: "93ef57cae59cb97f934eaa881fcd69981832db28b6da66413c643fe9a69dfa63"
link_types:
  - link_type: "cites"
    target_id: "motion-easing-natural-physics"
  - link_type: "cites"
    target_id: "motion-duration-timing-window"
  - link_type: "cites"
    target_id: "motion-duration-scales-with-distance"
  - link_type: "cites"
    target_id: "motion-purpose-state-and-focus"
  - link_type: "cites"
    target_id: "benchmark-compositor-transform-fps"
  - link_type: "cites"
    target_id: "failure-excessive-motion-vestibular"
  - link_type: "about"
    target_id: "motion-choreography"
  - link_type: "about"
    target_id: "focal-point"
  - link_type: "about"
    target_id: "visual-hierarchy"
  - link_type: "depends-on"
    target_id: "visual-hierarchy-and-focal-point"
  - link_type: "depends-on"
    target_id: "pacing-rhythm-and-shot-duration"
---

## Purpose

Hướng dẫn thực hành thiết kế chuyển động (*motion design*), chọn đường cong tốc độ (*easing curves*), khung thời lượng (ms) và biên đạo giao diện (*choreography*) sao cho video UI/sản phẩm trông mượt mà, tự nhiên, dẫn mắt chính xác và an toàn cho thị giác người xem.

## When to Use / When NOT

- **Khi nên dùng**: Khi lập trình hoặc dựng keyframe chuyển động con trỏ, camera zoom/pan, chuyển trạng thái UI, xuất hiện chữ/thẻ thông tin trong video giới thiệu sản phẩm số.
- **Khi KHÔNG nên dùng**: Không dùng các quy chuẩn thời lượng UI tương tác (100–500 ms) để ép các chuyển động điện ảnh chậm chủ đích (*slow dolly/reveal*) cần 1,2–2,5 giây để người xem cảm nhận không gian.

## Core Knowledge Content

### 1. Đường cong gia tốc tự nhiên (*Easing*) thay cho chuyển động tuyến tính

Chuyển động tuyến tính đều tốc (*linear*) trông cứng nhắc và thiếu tự nhiên vì vật thể ngoài đời thực luôn cần gia tốc khi bắt đầu và giảm tốc trước khi dừng. Trong video UI và hệ thống thiết kế chuyển động, **ease-out** (vào nhanh, giảm tốc êm trước khi dừng) là đường cong chủ lực cho phần tử **đi vào khung hình** vì giúp mắt dự đoán được điểm dừng; **ease-in** phù hợp cho phần tử **rời khỏi khung hình**; còn **ease-in-out** dùng cho chuyển động từ điểm A sang điểm B trong cùng khung hình.

<!-- ease:claim id=motion-easing-natural-physics -->

### 2. Khung thời lượng 100–500 ms và quy luật tỷ lệ theo quãng di chuyển

Tốc độ chuyển động ảnh hưởng trực tiếp tới cảm giác cao cấp hay nặng nề của sản phẩm: phần lớn animation giao diện nên nằm trong khoảng **100–500 ms** (khoảng 100 ms cho phản hồi vi mô, 200–300 ms cho thay đổi màn hình đáng kể, và từ 500 ms trở lên bắt đầu tạo cảm giác chậm chạp/ì ạch).

<!-- ease:claim id=motion-duration-timing-window -->

Thời lượng cụ thể cần tỷ lệ thuận với độ phức tạp và diện tích/quãng đường di chuyển trên khung hình: hiệu ứng nhỏ (fade, đổi màu) dùng thời lượng ngắn, còn chuyển cảnh lớn hoặc dịch chuyển đối tượng qua vùng rộng cần thời lượng dài hơn để mắt theo kịp mượt mà.

<!-- ease:claim id=motion-duration-scales-with-distance -->

### 3. Mục đích của chuyển động và kỹ thuật render mượt 60 fps

Chuyển động tinh tế, ngắn gọn có giá trị lớn nhất khi giúp người xem xây dựng **mô hình tư duy (*mental model*)** về cách hệ thống vận hành, mối quan hệ không gian giữa các màn hình và phản hồi trạng thái — thay vì chỉ để "trang trí cho vui mắt".

<!-- ease:claim id=motion-purpose-state-and-focus -->

Khi quay hoặc render hoạt ảnh UI trực tiếp từ trình duyệt/HTML (như pipeline motion showcase), cần ưu tiên chỉ animate các thuộc tính chạy ở tầng GPU compositor (`transform` và `opacity`) để tránh tính lại layout/paint gây khựng khung hình — thử nghiệm từ web.dev cho thấy animation dùng `transform` chỉ làm rớt khoảng **1%** số khung hình.

<!-- ease:claim id=benchmark-compositor-transform-fps -->

## Failure Modes (Mandatory)

- **Lạm dụng chuyển động gây quá tải thị giác & kích hoạt rối loạn tiền đình (*Vestibular Triggers*)**: Thị giác ngoại vi con người cực kỳ nhạy với chuyển động; các hiệu ứng di chuyển vô nghĩa sẽ cướp sự chú ý khỏi nội dung chính, còn các chuyển động phóng to/thu nhỏ mạnh (*scaling*), lia màn hình diện rộng (*panning*), *parallax* hoặc nhấp nháy gấp gáp có thể gây chóng mặt, buồn nôn, đau nửa đầu cho người nhạy cảm tiền đình.

<!-- ease:claim id=failure-excessive-motion-vestibular -->

- **Dùng chuyển động linear cho con trỏ và camera zoom**: Khiến video demo mang cảm giác "robot", rẻ tiền và khó để mắt bám theo điểm kết thúc.
- **Animate quá nhiều lớp UI cùng một lúc**: Phá vỡ trật tự biên đạo (*choreography*) — khi mọi thẻ, biểu đồ và chữ đều bay vào đồng thời, mắt không biết nhìn vào đâu trước.
