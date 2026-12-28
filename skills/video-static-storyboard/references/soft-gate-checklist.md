# Soft Gate Checklist — `video-static-storyboard`

Soi trực tiếp từng file PNG đã render bằng `read_file` trước khi trình `HUM-03`:

1. [ ] **100% Asset thật:** Mọi ảnh nền, cutout, live UI capture đều là file thật từ Skill 2 — 0 khung placeholder giả.
2. [ ] **Đúng Design System v1.2.0 / Brand Ref + `/product-designer`:** Dự án mới mặc định dùng `../design-tokens.css` (`#faf7f2`, `#000080`, `Inter` ngoại tuyến, `tabular-nums`, 0 `Be Vietnam Pro`/`JetBrains Mono`/`Lora` trừ khi có `brandOverrideMode: "respect_live_ref"` + `brandOverrideReason`); 0 emoji Unicode thô, icon Phosphor SVG & logo SVGL sắc nét, tracking `-0.04em` ở heading lớn, tuân thủ Brand/UI Ref Override khi sản phẩm bên thứ ba dùng phong cách khác.
3. [ ] **Độ thoáng & Thị giác không bị cắt mép:** Không có chữ bị cắt đáy/cắt rìa, không có cột sticky bị lộ chữ lẻ ngoài mép trái/phải.
4. [ ] **Không nhồi phụ đề thừa:** Không thêm thanh subtitle đen che ảnh khi khung hình đã có kinetic typography hoặc diegetic callout card rõ ràng.
5. [ ] **Khớp mốc DOM (`uiLandmarks`):** Mọi đường chia, khung viền spotlight hoặc vùng mờ đều bám khít đúng vị trí thật trên ảnh giao diện web.
6. [ ] **End-Card sạch & đứng yên:** Cảnh cuối chừa đủ không gian nghỉ và hiển thị rõ tên dự án/repo/CTA kèm logo SVGL chuẩn.
