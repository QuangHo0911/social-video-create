/* ==========================================================================
   Every Half Visual Essay — Interactive Scrollytelling Engine (Zero Dependencies)
   - IntersectionObserver scrollytelling (Pudding Step 0..10)
   - Expandable inline (+) definition drawers
   - Dynamic 2-Ring SVG Sunburst + Mad-Libs simulator
   - 47-Store Interactive SVG Unit Chart + Operating Leverage slider
   ========================================================================== */

(function () {
  'use strict';

  /* ------------------------------------------------------------------------
     1. DATA MODEL (100% reconciled with 01-monthly-financial-statements.md)
     ------------------------------------------------------------------------ */
  const VARIANT_META = {
    avg: {
      name: 'Bình quân 47 cửa hàng',
      cogs: 30.5, labor: 18.5, rent: 15.5, opex: 14.5, da: 5.75,
      rev: 425.5, payback: '12,5 tháng', color: '#5bb6d2'
    },
    office: {
      name: 'Office Lobby (mPlaza, The Hallmark...)',
      cogs: 29.5, labor: 16.6, rent: 15.0, opex: 12.4, da: 6.0,
      rev: 370.0, payback: '8,2 tháng', color: '#f5ba84'
    },
    shophouseA: {
      name: 'Shophouse Hạng A 2 tầng (Sala, Vinhomes CP)',
      cogs: 31.0, labor: 18.1, rent: 16.0, opex: 14.0, da: 5.8,
      rev: 700.0, payback: '13,3 tháng', color: '#5bb6d2'
    },
    shophouseStd: {
      name: 'Shophouse Tiêu chuẩn (Midtown, Celadon, Times City...)',
      cogs: 31.0, labor: 19.0, rent: 16.0, opex: 15.0, da: 6.1,
      rev: 410.0, payback: '15,4 tháng', color: '#658dc6'
    },
    townhouse: {
      name: 'Nhà phố lõi & Flagship (Ngô Văn Năm, Thảo Điền...)',
      cogs: 31.0, labor: 18.5, rent: 16.0, opex: 15.0, da: 5.5,
      rev: 580.0, payback: '13,5 tháng', color: '#9c89b8'
    },
    kiosk: {
      name: 'Cộng sinh Khách sạn & Kiosk mới (M Village, Ngọc Hà...)',
      cogs: 29.5, labor: 20.5, rent: 13.9, opex: 15.8, da: 5.5,
      rev: 251.7, payback: '12,9 tháng', color: '#8dc665'
    }
  };

  // All 47 real Every Half stores (34 HCM, 8 HN, 3 DN/Hoi An, 2 Lam Dong/Binh Duong)
  // Categorized into the 5 variants summing cleanly to 10 + 4 + 10 + 11 + 12 = 47
  const STORES = [
    // 10 Office Lobby (close <= 18:30)
    { name: 'The Hallmark', addr: 'Cổng C, 15 Trần Bạch Đằng, Thủ Thiêm', city: 'TP.HCM', variant: 'office', hours: '07:00–18:00 (T7 11:00, nghỉ CN)', closeEarly: true, rev: 390, ebit: 21.0, anchor: 'Maps 4,8★ (236 rv)' },
    { name: 'mPlaza Saigon', addr: '39 Lê Duẩn, Quận 1', city: 'TP.HCM', variant: 'office', hours: '07:00–18:00', closeEarly: true, rev: 410, ebit: 21.5, anchor: 'Maps 4,9★ · Xếp hàng trưa' },
    { name: 'Saigon Tower', addr: '29 Lê Duẩn, Quận 1', city: 'TP.HCM', variant: 'office', hours: '07:00–18:00', closeEarly: true, rev: 360, ebit: 19.8, anchor: 'Sảnh hạng A lõi Q.1' },
    { name: 'Tôn Đức Thắng', addr: 'Saigon Riverside Office, 2A-4A Tôn Đức Thắng, Q.1', city: 'TP.HCM', variant: 'office', hours: '07:00–18:00', closeEarly: true, rev: 380, ebit: 20.8, anchor: 'Cụm văn phòng ven sông' },
    { name: 'More Pasteur', addr: 'Tầng G tòa More, 34 Pasteur, Quận 1', city: 'TP.HCM', variant: 'office', hours: '07:00–18:00', closeEarly: true, rev: 350, ebit: 19.5, anchor: 'Sảnh văn phòng Q.1' },
    { name: 'Nguyễn Văn Thủ', addr: '217 Nguyễn Văn Thủ, Quận 1', city: 'TP.HCM', variant: 'office', hours: '07:00–18:30', closeEarly: true, rev: 340, ebit: 19.2, anchor: 'Góc Takeaway văn phòng' },
    { name: 'Phạm Ngọc Thạch', addr: '32 Phạm Ngọc Thạch, Quận 3', city: 'TP.HCM', variant: 'office', hours: '07:00–18:00', closeEarly: true, rev: 360, ebit: 20.4, anchor: 'Khu văn phòng Q.3' },
    { name: 'Centre Point', addr: '241 Nguyễn Trọng Tuyển, Phú Nhuận', city: 'TP.HCM', variant: 'office', hours: '07:00–18:00', closeEarly: true, rev: 365, ebit: 20.4, anchor: 'Sảnh tòa nhà hạng A' },
    { name: 'Hoàng Văn Thái (IMV)', addr: 'Tòa nhà IMV, 87 Hoàng Văn Thái, Quận 7', city: 'TP.HCM', variant: 'office', hours: '07:00–18:00', closeEarly: true, rev: 355, ebit: 20.0, anchor: 'Lõi tài chính Phú Mỹ Hưng' },
    { name: 'IFC Tower Tây Hồ Tây', addr: '6 Hoàng Minh Thảo, Tây Hồ Tây', city: 'Hà Nội', variant: 'office', hours: '07:00–17:00', closeEarly: true, rev: 390, ebit: 22.0, anchor: 'Cắt ca sớm 17:00' },

    // 4 Shophouse Tier A (2-floor high volume)
    { name: 'SALA Sarica/Sarina', addr: 'C1 Sarina, 62 Hoàng Thế Thiện, TP. Thủ Đức', city: 'TP.HCM', variant: 'shophouseA', hours: '07:00–21:30 (7 ngày)', closeEarly: false, rev: 720, ebit: 15.3, anchor: 'Bill thật #120244 (18:25 T7)' },
    { name: 'Vinhomes Central Park', addr: 'Park 4, 208 Nguyễn Hữu Cảnh, Bình Thạnh', city: 'TP.HCM', variant: 'shophouseA', hours: '07:00–21:30 (7 ngày)', closeEarly: false, rev: 740, ebit: 15.5, anchor: 'Maps 4,8★ (379 rv / 13 th)' },
    { name: 'Saigon Pearl', addr: '92 Nguyễn Hữu Cảnh, Bình Thạnh', city: 'TP.HCM', variant: 'shophouseA', hours: '07:00–21:30 (7 ngày)', closeEarly: false, rev: 660, ebit: 14.6, anchor: 'Khu cư dân & Expat cao cấp' },
    { name: 'Tống Hữu Định (Thảo Điền)', addr: '36 Tống Hữu Định, TP. Thủ Đức', city: 'TP.HCM', variant: 'shophouseA', hours: '07:00–21:30 (7 ngày)', closeEarly: false, rev: 680, ebit: 14.9, anchor: 'Trục Expat Thảo Điền' },

    // 10 Shophouse Standard
    { name: 'Midtown Phú Mỹ Hưng', addr: 'Lô M8 Midtown, Quận 7', city: 'TP.HCM', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 430, ebit: 13.2, anchor: 'Shophouse đại đô thị PMH' },
    { name: 'Le Jardin Nam Phúc', addr: 'Shophouse 76 Nam Phúc, Quận 7', city: 'TP.HCM', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 390, ebit: 12.5, anchor: 'Khu dân cư Nam Viên' },
    { name: 'The Infiniti Riviera', addr: 'SH A01, 2 Nguyễn Văn Tưởng, Quận 7', city: 'TP.HCM', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 400, ebit: 12.6, anchor: 'Chân đế chung cư cao cấp' },
    { name: 'Hưng Gia 4', addr: '48 Nội khu Hưng Gia 4, Quận 7', city: 'TP.HCM', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 420, ebit: 13.0, anchor: 'Khu cư dân Hàn/Expat' },
    { name: 'Celadon City', addr: 'SH S2.0.13 Diamond Alnata Plus, Tân Phú', city: 'TP.HCM', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 385, ebit: 12.3, anchor: 'Đại đô thị phía Tây' },
    { name: 'Bến Văn Đồn', addr: '243 Bến Văn Đồn, Quận 4', city: 'TP.HCM', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 435, ebit: 13.5, anchor: 'Cụm chung cư trung tâm Q.4' },
    { name: 'Hoa Mai (Phan Xích Long)', addr: '27 Hoa Mai, Phú Nhuận', city: 'TP.HCM', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 425, ebit: 13.2, anchor: 'Khu dân cư/văn phòng PXL' },
    { name: 'Phan Văn Trị', addr: '467 Phan Văn Trị, Gò Vấp', city: 'TP.HCM', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 395, ebit: 12.6, anchor: 'Trục thương mại Gò Vấp' },
    { name: 'Times City Park 11', addr: 'SH05 Park 11, Vĩnh Tuy', city: 'Hà Nội', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 440, ebit: 13.6, anchor: 'Đại đô thị cư dân đông' },
    { name: 'Midori Park The Ten', addr: 'B1-07 Lý Thái Tổ, TP. Mới', city: 'Tỉnh khác', variant: 'shophouseStd', hours: '07:00–21:30', closeEarly: false, rev: 380, ebit: 12.2, anchor: 'KĐT chuyên gia Nhật, Bình Dương' },

    // 11 Townhouse Core & Flagship Roastery
    { name: 'Ngô Văn Năm', addr: '19A Ngô Văn Năm, Quận 1', city: 'TP.HCM', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 680, ebit: 15.2, anchor: 'Bill #200245 + HĐ #10049' },
    { name: 'Centec (Hai Bà Trưng)', addr: 'Hẻm 145 Hai Bà Trưng, Quận 3', city: 'TP.HCM', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 640, ebit: 14.6, anchor: 'Bill thật #210231 (iPOS)' },
    { name: 'Roastery Thảo Điền', addr: '01 Đường số 10, Thảo Điền (Flagship)', city: 'TP.HCM', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 650, ebit: 14.3, anchor: 'Xưởng rang mở Loring S15' },
    { name: 'Tú Xương', addr: '6E Tú Xương, Quận 3', city: 'TP.HCM', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 600, ebit: 14.0, anchor: 'Biệt thự sân vườn trung tâm' },
    { name: 'Hồ Con Rùa', addr: '10 Công trường Quốc Tế, Quận 3', city: 'TP.HCM', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 610, ebit: 14.3, anchor: 'Vị trí điểm nhấn trung tâm' },
    { name: 'Đồng Khởi (Ngô Đức Kế)', addr: '8-24 Ngô Đức Kế, Quận 1', city: 'TP.HCM', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 590, ebit: 14.0, anchor: 'Lõi du lịch & văn phòng Q.1' },
    { name: 'Nguyễn Thị Diệu', addr: '38A Nguyễn Thị Diệu, Quận 3', city: 'TP.HCM', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 520, ebit: 13.4, anchor: 'Nhà phố yên tĩnh Q.3' },
    { name: 'Bưu Điện Hà Nội', addr: '10 Lê Thạch, Hoàn Kiếm', city: 'Hà Nội', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 560, ebit: 13.8, anchor: 'Trung tâm Hồ Gươm' },
    { name: 'Phố Chả Cá', addr: '6B Chả Cá, Hoàn Kiếm', city: 'Hà Nội', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 530, ebit: 13.5, anchor: 'Phố cổ & du khách quốc tế' },
    { name: 'Lý Thường Kiệt', addr: '44B Lý Thường Kiệt, Hoàn Kiếm', city: 'Hà Nội', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 510, ebit: 13.2, anchor: 'Trục văn phòng trung tâm HN' },
    { name: 'Trần Phú Đà Nẵng', addr: '226-228 Trần Phú, Hải Châu', city: 'Đà Nẵng', variant: 'townhouse', hours: '07:00–21:30', closeEarly: false, rev: 490, ebit: 13.0, anchor: 'Trục du lịch sông Hàn' },

    // 12 Hospitality & New Kiosks
    { name: 'Võ Thị Sáu (M Village)', addr: '232/23 Võ Thị Sáu, Quận 3', city: 'TP.HCM', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 320, ebit: 16.5, anchor: 'Cộng sinh M Village · Sandbox 2021' },
    { name: 'Trương Định (M Village)', addr: '14 Trương Định, Quận 3', city: 'TP.HCM', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 295, ebit: 15.8, anchor: 'Tầng trệt M Village Hotel' },
    { name: 'Somerset Chancellor', addr: '21-23 Nguyễn Thị Minh Khai, Quận 1', city: 'TP.HCM', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 310, ebit: 16.1, anchor: 'Căn hộ dịch vụ Expat Q.1' },
    { name: 'Beacon (Phan Đăng Lưu)', addr: '14–16 Phan Đăng Lưu, P. Gia Định', city: 'TP.HCM', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 255, ebit: 14.5, anchor: 'Danh sách chính thức everyhalf.vn' },
    { name: 'Nguyễn Văn Thương', addr: '75 Nguyễn Văn Thương, P. Thạnh Mỹ Tây', city: 'TP.HCM', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 270, ebit: 15.4, anchor: 'Danh sách chính thức everyhalf.vn' },
    { name: 'Thi Sách', addr: '26 Thi Sách, P. Sài Gòn (Q.1)', city: 'TP.HCM', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 225, ebit: 13.5, anchor: 'Danh sách chính thức everyhalf.vn' },
    { name: 'Hanoi Tower Thợ Nhuộm', addr: '69 Thợ Nhuộm, Hoàn Kiếm', city: 'Hà Nội', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 275, ebit: 15.2, anchor: 'Cộng sinh căn hộ dịch vụ' },
    { name: 'Ngọc Hà Kiosk', addr: '19C Ngọc Hà, Ba Đình', city: 'Hà Nội', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 220, ebit: 13.8, anchor: 'HĐ thật #2399 (~80 đơn/ngày)' },
    { name: 'Châu Long', addr: '34 Châu Long, Ba Đình', city: 'Hà Nội', variant: 'kiosk', hours: '07:30–21:30', closeEarly: false, rev: 230, ebit: 14.0, anchor: 'Nhà phố quy mô gọn HN' },
    { name: 'Làng Lụa Hội An', addr: '28 Nguyễn Tất Thành, Hội An Tây', city: 'Đà Nẵng', variant: 'kiosk', hours: '07:00–20:30', closeEarly: false, rev: 215, ebit: 14.2, anchor: 'Cộng sinh khuôn viên du lịch' },
    { name: 'Vincom Đà Nẵng', addr: '910A Ngô Quyền, An Hải', city: 'Đà Nẵng', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 205, ebit: 13.2, anchor: 'Danh sách chính thức everyhalf.vn' },
    { name: 'Đà Lạt (Lê Đại Hành)', addr: '19A Lê Đại Hành, TP. Đà Lạt', city: 'Tỉnh khác', variant: 'kiosk', hours: '07:00–21:30', closeEarly: false, rev: 200, ebit: 13.4, anchor: 'Điểm kết nối vùng trồng Lâm Đồng' }
  ];

  const VARIANT_LABELS = {
    office: { label: 'Office Lobby', color: '#f5ba84' },
    shophouseA: { label: 'Shophouse Hạng A', color: '#5bb6d2' },
    shophouseStd: { label: 'Shophouse Tiêu chuẩn', color: '#658dc6' },
    townhouse: { label: 'Nhà phố & Flagship', color: '#9c89b8' },
    kiosk: { label: 'Khách sạn & Kiosk mới', color: '#8dc665' }
  };

  /* ------------------------------------------------------------------------
     2. READING PROGRESS BAR & INLINE (+) ANNOTATION DRAWERS
     ------------------------------------------------------------------------ */
  const progressBar = document.getElementById('progress-bar');
  window.addEventListener('scroll', () => {
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    const pct = docHeight > 0 ? Math.min(100, Math.max(0, (window.scrollY / docHeight) * 100)) : 0;
    progressBar.style.width = pct + '%';
  }, { passive: true });

  document.querySelectorAll('.annot-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = document.getElementById(btn.dataset.annot);
      if (!target) return;
      const open = target.classList.toggle('is-open');
      btn.setAttribute('aria-expanded', String(open));
      const plus = btn.querySelector('.annot-plus');
      if (plus) plus.textContent = open ? '−' : '+';
    });
  });

  /* ------------------------------------------------------------------------
     3. ACT 1: RECEIPT SWITCHER (Sala POS <-> M-Invoice)
     ------------------------------------------------------------------------ */
  const docSala = document.getElementById('doc-sala');
  const docMinv = document.getElementById('doc-minvoice');
  const receiptTabs = document.querySelectorAll('.receipt-tab');

  function showReceipt(key) {
    const isSala = key === 'sala';
    docSala.style.display = isSala ? 'block' : 'none';
    docMinv.style.display = isSala ? 'none' : 'block';
    receiptTabs.forEach(t => {
      const active = t.dataset.doc === key;
      t.classList.toggle('is-active', active);
      t.setAttribute('aria-selected', String(active));
    });
  }

  receiptTabs.forEach(tab => {
    tab.addEventListener('click', () => showReceipt(tab.dataset.doc));
  });

  /* ------------------------------------------------------------------------
     4. ACT 2: 2-RING SVG SUNBURST + OAT MILK SPOTLIGHT + MAD-LIBS
     ------------------------------------------------------------------------ */
  const sunburstSvg = document.getElementById('sunburst-svg');
  const sunburstTitle = document.getElementById('sunburst-title');
  const sunburstSub = document.getElementById('sunburst-sub');
  const madlibsBar = document.getElementById('madlibs-bar');
  const oatPanel = document.getElementById('oat-panel');
  const sunburstWrap = document.getElementById('sunburst-wrap');
  const sunburstLegend = document.getElementById('sunburst-legend');
  const mlVariant = document.getElementById('ml-variant');
  const mlCogs = document.getElementById('ml-cogs');
  const mlResult = document.getElementById('ml-result');

  function polarToCartesian(cx, cy, r, angleDeg) {
    const rad = ((angleDeg - 90) * Math.PI) / 180;
    return { x: cx + r * Math.cos(rad), y: cy + r * Math.sin(rad) };
  }

  function arcPath(cx, cy, rIn, rOut, startDeg, endDeg) {
    const span = Math.max(0.2, endDeg - startDeg);
    const largeArc = span > 180 ? 1 : 0;
    const p1 = polarToCartesian(cx, cy, rOut, startDeg);
    const p2 = polarToCartesian(cx, cy, rOut, endDeg);
    const p3 = polarToCartesian(cx, cy, rIn, endDeg);
    const p4 = polarToCartesian(cx, cy, rIn, startDeg);
    return [
      `M ${p1.x.toFixed(2)} ${p1.y.toFixed(2)}`,
      `A ${rOut} ${rOut} 0 ${largeArc} 1 ${p2.x.toFixed(2)} ${p2.y.toFixed(2)}`,
      `L ${p3.x.toFixed(2)} ${p3.y.toFixed(2)}`,
      `A ${rIn} ${rIn} 0 ${largeArc} 0 ${p4.x.toFixed(2)} ${p4.y.toFixed(2)}`,
      'Z'
    ].join(' ');
  }

  function formatPct(n) {
    return n.toFixed(1).replace('.', ',') + '%';
  }

  function renderSunburst({ variantKey = 'avg', cogsDelta = 0, focus = 'ebit' }) {
    const base = VARIANT_META[variantKey] || VARIANT_META.avg;
    const cogs = Math.max(20, +(base.cogs + cogsDelta).toFixed(2));
    const labor = base.labor;
    const rent = base.rent;
    const opex = base.opex;
    const da = base.da;
    const ebit = +(100 - cogs - labor - rent - opex - da).toFixed(2);

    const cx = 280;
    const cy = 220;
    const rIn1 = 92;
    const rOut1 = 152;
    const rIn2 = 156;
    const rOut2 = 198;

    const innerSlices = [
      { id: 'cogs', label: 'Giá vốn (COGS)', val: cogs, color: '#f5ba84' },
      { id: 'labor', label: 'Nhân sự quán', val: labor, color: '#8dc665' },
      { id: 'opex', label: 'Mặt bằng & OpEx', val: +(rent + opex).toFixed(2), color: '#658dc6' },
      { id: 'da', label: 'Khấu hao', val: da, color: '#b8c6d6' },
      { id: 'ebit', label: 'Lãi tại quán (Store EBIT)', val: Math.max(0.5, ebit), color: '#5bb6d2' }
    ];

    // Outer breakdown slices for COGS and Occupancy/OpEx
    const outerSlices = [
      { parent: 'cogs', label: 'Hạt & sữa', val: +(cogs * 0.62).toFixed(2), color: 'rgba(245, 186, 132, 0.72)' },
      { parent: 'cogs', label: 'Bánh, bao bì, hao hụt', val: +(cogs * 0.38).toFixed(2), color: 'rgba(245, 186, 132, 0.42)' },
      { parent: 'opex', label: 'Mặt bằng', val: rent, color: 'rgba(101, 141, 198, 0.75)' },
      { parent: 'opex', label: 'Điện, app, POS', val: opex, color: 'rgba(101, 141, 198, 0.42)' }
    ];

    let curDeg = 0;
    let html = '';
    const parentRanges = {};

    innerSlices.forEach(s => {
      const sweep = (s.val / 100) * 360;
      const start = curDeg;
      const end = curDeg + sweep;
      parentRanges[s.id] = { start, end };
      const isFocused = focus === s.id || focus === 'all';
      const stroke = focus === s.id ? '#000000' : '#f9f9f9';
      const sw = focus === s.id ? 2.4 : 1.5;
      const opacity = isFocused ? 1 : 0.32;

      html += `<path class="sunburst-arc" data-slice="${s.id}" d="${arcPath(cx, cy, rIn1, rOut1, start, end)}" fill="${s.color}" fill-opacity="${opacity}" stroke="${stroke}" stroke-width="${sw}"></path>`;

      if (sweep > 22) {
        const mid = start + sweep / 2;
        const lp = polarToCartesian(cx, cy, (rIn1 + rOut1) / 2, mid);
        html += `<text x="${lp.x.toFixed(1)}" y="${lp.y.toFixed(1)}" text-anchor="middle" dominant-baseline="central" font-family="Be Vietnam Pro, sans-serif" font-size="11.5" font-weight="600" fill="#111" opacity="${isFocused ? 1 : 0.45}">${formatPct(s.val)}</text>`;
      }
      curDeg = end;
    });

    // Draw outer ring detail for COGS and OpEx
    ['cogs', 'opex'].forEach(pid => {
      const range = parentRanges[pid];
      const children = outerSlices.filter(o => o.parent === pid);
      const totalChild = children.reduce((a, b) => a + b.val, 0);
      let cStart = range.start;
      const showOuter = focus === pid || focus === 'all' || focus === 'labor';
      children.forEach(ch => {
        const cSweep = ((ch.val / totalChild) * (range.end - range.start));
        const cEnd = cStart + cSweep;
        const op = focus === pid ? 1 : (showOuter ? 0.55 : 0.18);
        html += `<path d="${arcPath(cx, cy, rIn2, rOut2, cStart, cEnd)}" fill="${ch.color}" fill-opacity="${op}" stroke="#f9f9f9" stroke-width="1.2"></path>`;
        if (focus === pid && cSweep > 18) {
          const mid = cStart + cSweep / 2;
          const lp = polarToCartesian(cx, cy, rOut2 + 16, mid);
          const anchor = lp.x > cx + 12 ? 'start' : (lp.x < cx - 12 ? 'end' : 'middle');
          html += `<text x="${lp.x.toFixed(1)}" y="${lp.y.toFixed(1)}" text-anchor="${anchor}" dominant-baseline="central" font-family="Be Vietnam Pro, sans-serif" font-size="11" font-weight="500" fill="#222">${ch.label} (${formatPct(ch.val)})</text>`;
        }
        cStart = cEnd;
      });
    });

    // Center Readout (Exact Pudding Sunburst Center Pattern)
    let centerLabel = 'Lãi tại quán (Store EBIT)';
    let centerPct = formatPct(ebit);
    let centerSub = `${Math.round(base.rev * ebit / 100)} triệu / ${Math.round(base.rev)} triệu ₫`;

    if (focus === 'cogs') {
      centerLabel = 'Giá vốn (COGS)';
      centerPct = formatPct(cogs);
      centerSub = `Lãi gộp còn lại: ${formatPct(100 - cogs)}`;
    } else if (focus === 'labor') {
      centerLabel = 'Nhân sự đầy đủ';
      centerPct = formatPct(labor);
      centerSub = variantKey === 'office' ? 'Đóng 18:00 · Cắt trọn ca tối' : 'Gồm BHXH 21,5% + Lương T13';
    } else if (focus === 'opex') {
      centerLabel = 'Mặt bằng & OpEx';
      centerPct = formatPct(rent + opex);
      centerSub = `Thuê ${formatPct(rent)} · Điện/App ${formatPct(opex)}`;
    }

    html += `
      <text x="${cx}" y="${cy - 24}" text-anchor="middle" font-family="Be Vietnam Pro, sans-serif" font-size="12" font-weight="600" fill="#333">${centerLabel}</text>
      <text x="${cx}" y="${cy + 10}" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="34" font-weight="500" fill="#000">${centerPct}</text>
      <text x="${cx}" y="${cy + 36}" text-anchor="middle" font-family="Be Vietnam Pro, sans-serif" font-size="11.5" fill="#666">${centerSub}</text>
    `;

    sunburstSvg.innerHTML = html;

    // Allow clicking any slice to inspect it
    sunburstSvg.querySelectorAll('.sunburst-arc').forEach(el => {
      el.addEventListener('click', () => {
        renderSunburst({ variantKey, cogsDelta, focus: el.dataset.slice });
      });
    });

    if (mlResult) {
      mlResult.textContent = formatPct(ebit);
    }
  }

  function updateMadlibs() {
    const vKey = mlVariant.value;
    const cDelta = parseFloat(mlCogs.value) || 0;
    mlVariant.classList.remove('is-pulsing');
    renderSunburst({ variantKey: vKey, cogsDelta: cDelta, focus: 'ebit' });
  }

  mlVariant.addEventListener('change', updateMadlibs);
  mlCogs.addEventListener('change', updateMadlibs);

  /* ------------------------------------------------------------------------
     5. ACT 3: 47-STORE UNIT CHART + OPERATING LEVERAGE SLIDER
     ------------------------------------------------------------------------ */
  const unitSvg = document.getElementById('unit-svg');
  const unitGroup = document.getElementById('unit-group');
  const unitCity = document.getElementById('unit-city');
  const kpiCount = document.getElementById('kpi-count');
  const kpiRev = document.getElementById('kpi-rev');
  const kpiEbit = document.getElementById('kpi-ebit');
  const scalePanel = document.getElementById('scale-panel');
  const scaleRange = document.getElementById('scale-range');
  const storeTipEl = document.getElementById('store-tip');

  let selectedStoreName = 'SALA Sarica/Sarina';

  function updateStoreTip(store) {
    if (!store) return;
    selectedStoreName = store.name;
    const vInfo = VARIANT_LABELS[store.variant];
    document.getElementById('tip-name').textContent = `Every Half · ${store.name} (${store.city})`;
    const tag = document.getElementById('tip-variant');
    tag.textContent = vInfo.label;
    tag.style.background = vInfo.color;
    tag.style.color = '#111';
    document.getElementById('tip-meta').textContent = `${store.addr} · Giờ mở cửa: ${store.hours}`;
    document.getElementById('tip-rev').textContent = `${store.rev} triệu/th`;
    document.getElementById('tip-ebit').textContent = `${store.ebit.toFixed(1).replace('.', ',')}%`;
    document.getElementById('tip-anchor').textContent = store.anchor;
  }

  function renderUnitChart() {
    const groupMode = unitGroup.value;
    const cityFilter = unitCity.value;

    const filtered = cityFilter === 'all' ? STORES : STORES.filter(s => s.city === cityFilter);
    const totalRevM = filtered.reduce((acc, s) => acc + s.rev, 0);
    const weightedEbit = totalRevM > 0
      ? filtered.reduce((acc, s) => acc + s.rev * s.ebit, 0) / totalRevM
      : 0;

    kpiCount.textContent = String(filtered.length);
    kpiRev.textContent = `${(totalRevM / 1000).toFixed(2).replace('.', ',')} tỷ/th`;
    kpiEbit.textContent = `${weightedEbit.toFixed(2).replace('.', ',')}%`;

    // Build groups
    let groups = [];
    if (groupMode === 'all') {
      groups = [{ title: `Toàn hệ thống (${filtered.length} cửa hàng)`, items: filtered }];
    } else if (groupMode === 'variant') {
      ['office', 'shophouseA', 'shophouseStd', 'townhouse', 'kiosk'].forEach(vk => {
        const items = filtered.filter(s => s.variant === vk);
        if (items.length) groups.push({ title: `${VARIANT_LABELS[vk].label} (${items.length})`, items });
      });
    } else if (groupMode === 'hours') {
      const early = filtered.filter(s => s.closeEarly);
      const late = filtered.filter(s => !s.closeEarly);
      if (early.length) groups.push({ title: `Đóng cửa 17:00–18:30 · Cắt ca tối (${early.length})`, items: early });
      if (late.length) groups.push({ title: `Mở cả ngày 07:00–21:30 (${late.length})`, items: late });
    } else if (groupMode === 'city') {
      ['TP.HCM', 'Hà Nội', 'Đà Nẵng', 'Tỉnh khác'].forEach(c => {
        const items = filtered.filter(s => s.city === c);
        if (items.length) groups.push({ title: `${c} (${items.length})`, items });
      });
    }

    const svgW = 700;
    let html = '';
    let finalH = 160;

    function drawGroupBlock(g, startX, startY, availW, sqSize, gap) {
      let out = `<text x="${startX}" y="${startY}" font-family="Be Vietnam Pro, sans-serif" font-size="12.5" font-weight="600" fill="#222">${g.title}</text>`;
      const topY = startY + 11;
      const cols = Math.max(1, Math.floor((availW + gap) / (sqSize + gap)));
      g.items.forEach((store, idx) => {
        const col = idx % cols;
        const row = Math.floor(idx / cols);
        const x = startX + col * (sqSize + gap);
        const y = topY + row * (sqSize + gap);
        const fill = groupMode === 'hours'
          ? (store.closeEarly ? '#f5ba84' : '#5bb6d2')
          : VARIANT_LABELS[store.variant].color;
        const isSel = store.name === selectedStoreName;
        out += `<rect class="store-rect ${isSel ? 'is-selected' : ''}" data-store="${store.name}" x="${x}" y="${y}" width="${sqSize}" height="${sqSize}" rx="4" fill="${fill}" stroke="${isSel ? '#000' : '#f9f9f9'}" stroke-width="${isSel ? 2.2 : 1.2}"><title>${store.name} (${store.city}) — ${store.rev}tr/th</title></rect>`;
      });
      const rowsUsed = Math.ceil(g.items.length / cols);
      const blockH = 11 + rowsUsed * (sqSize + gap);
      return { out, blockH };
    }

    if (groupMode === 'variant' && groups.length > 1) {
      // 2-column compact grid so all 5 variants fit comfortably inside laptop 720px viewport
      const padX = 12;
      const colGap = 16;
      const colW = (svgW - padX * 2 - colGap) / 2; // 330px -> fits 12 x 22px squares on 1 row
      const sqSize = 22;
      const gap = 6;
      let curY = 20;
      for (let i = 0; i < groups.length; i += 2) {
        const left = drawGroupBlock(groups[i], padX, curY, colW, sqSize, gap);
        html += left.out;
        let rowMaxH = left.blockH;
        if (groups[i + 1]) {
          const right = drawGroupBlock(groups[i + 1], padX + colW + colGap, curY, colW, sqSize, gap);
          html += right.out;
          rowMaxH = Math.max(rowMaxH, right.blockH);
        }
        curY += rowMaxH + 22;
      }
      finalH = Math.max(150, curY - 6);
    } else if (groupMode === 'city' && groups.length > 1) {
      // Large city (TP.HCM) full-width on top, smaller cities paired side-by-side below
      const padX = 16;
      const sqSize = 24;
      const gap = 6;
      let curY = 20;
      const largeGroups = groups.filter(g => g.items.length > 12);
      const smallGroups = groups.filter(g => g.items.length <= 12);
      largeGroups.forEach(g => {
        const res = drawGroupBlock(g, padX, curY, svgW - padX * 2, sqSize, gap);
        html += res.out;
        curY += res.blockH + 22;
      });
      if (smallGroups.length) {
        let curX = padX;
        let rowMaxH = 0;
        smallGroups.forEach(g => {
          const needW = Math.max(125, g.items.length * (sqSize + gap) + 18);
          if (curX + needW > svgW - padX && curX > padX) {
            curY += rowMaxH + 22;
            curX = padX;
            rowMaxH = 0;
          }
          const res = drawGroupBlock(g, curX, curY, svgW - padX - curX, sqSize, gap);
          html += res.out;
          rowMaxH = Math.max(rowMaxH, res.blockH);
          curX += needW;
        });
        curY += rowMaxH + 14;
      }
      finalH = Math.max(145, curY - 4);
    } else {
      const padX = 18;
      const sqSize = groupMode === 'all' ? 28 : 24;
      const gap = groupMode === 'all' ? 7 : 6;
      let curY = 22;
      groups.forEach(g => {
        const res = drawGroupBlock(g, padX, curY, svgW - padX * 2, sqSize, gap);
        html += res.out;
        curY += res.blockH + 22;
      });
      finalH = Math.max(145, curY - 6);
    }

    unitSvg.setAttribute('viewBox', `0 0 ${svgW} ${finalH}`);
    unitSvg.innerHTML = html;

    unitSvg.querySelectorAll('.store-rect').forEach(rect => {
      rect.addEventListener('click', () => {
        const st = STORES.find(s => s.name === rect.dataset.store);
        if (st) {
          if (storeTipEl) storeTipEl.classList.remove('is-hidden-for-scale');
          updateStoreTip(st);
          renderUnitChart();
        }
      });
    });

    if (filtered.length && !filtered.some(s => s.name === selectedStoreName)) {
      updateStoreTip(filtered[0]);
    }
  }

  unitGroup.addEventListener('change', renderUnitChart);
  unitCity.addEventListener('change', renderUnitChart);

  // Operating Leverage Scale Simulator (10 -> 80 stores, anchored at n=47 P&L & ~35-store break-even)
  function updateScaleSimulator() {
    const n = parseInt(scaleRange.value, 10);
    // Retail rev scales at ~425.53M/store (20.00B at 47 stores)
    const retailRev = n * (20.0 / 47.0);
    // B2B/CPG accelerates after brand scale (~0.20B at 10 -> 2.00B at 47 -> ~3.8B at 80)
    const cpgRev = n <= 47
      ? 0.20 + 1.80 * Math.pow(Math.max(0, (n - 10) / 37.0), 2.8)
      : 2.00 + (n - 47) * 0.055;
    const totalRev = retailRev + cpgRev;
    // Store EBIT = 15.25% of retail + CPG net contrib (~27.5% of cpg) - Roastery D&A (0.20)
    const storeEbit = retailRev * 0.1525;
    const cpgContrib = cpgRev * 0.275;
    // Pre-built HQ G&A core (~2.15B at 10 -> 2.25B at 47 = 10.2%), scaling with area managers above 47
    const ga = n <= 47
      ? 2.15 + ((n - 10) / 37.0) * 0.10
      : 2.25 + (n - 47) * 0.016;
    const gaPct = (ga / totalRev) * 100;
    const companyEbit = storeEbit + cpgContrib - 0.20 - ga;

    document.getElementById('scale-count-label').textContent = `${n} cửa hàng`;
    document.getElementById('sc-rev').textContent = `${totalRev.toFixed(1).replace('.', ',')} tỷ/th`;
    document.getElementById('sc-ga').textContent = `${gaPct.toFixed(1).replace('.', ',')}%`;
    const ebitEl = document.getElementById('sc-ebit');
    const sign = companyEbit >= 0 ? '+' : '';
    ebitEl.textContent = `${sign}${companyEbit.toFixed(2).replace('.', ',')} tỷ/th`;
    ebitEl.className = `scale-metric__num ${companyEbit >= 0 ? 'is-pos' : 'is-neg'}`;
  }

  scaleRange.addEventListener('input', updateScaleSimulator);

  /* ------------------------------------------------------------------------
     6. SCROLLYTELLING ORCHESTRATOR (IntersectionObserver)
     ------------------------------------------------------------------------ */
  function activateStep(stepIdx) {
    // Act 1: Receipts (Steps 0-1)
    if (stepIdx === 0) {
      showReceipt('sala');
    } else if (stepIdx === 1) {
      showReceipt('minvoice');
    }

    // Act 2: Sunburst & Oat Milk (Steps 2-6)
    if (stepIdx >= 2 && stepIdx <= 6) {
      const isOat = stepIdx === 4;
      const isMadlib = stepIdx === 6;

      oatPanel.classList.toggle('is-visible', isOat);
      sunburstWrap.style.display = isOat ? 'none' : 'block';
      sunburstLegend.style.display = isOat ? 'none' : 'flex';
      madlibsBar.classList.toggle('is-visible', isMadlib);
      sunburstTitle.style.display = isMadlib ? 'none' : 'block';
      sunburstSub.style.display = isMadlib ? 'none' : 'block';

      if (stepIdx === 2) {
        sunburstTitle.textContent = 'Một đồng doanh thu tại cửa hàng Every Half đi về đâu?';
        sunburstSub.textContent = 'Bình quân 47 cửa hàng cuối 2026 · Biên lãi sau khấu hao (Store EBIT) đạt 15,25%';
        renderSunburst({ variantKey: 'avg', cogsDelta: 0, focus: 'ebit' });
      } else if (stepIdx === 3) {
        sunburstTitle.textContent = 'Tự rang hạt Việt Nam giữ giá vốn (COGS) ở mức 30,5%';
        sunburstSub.textContent = 'Hạt Fine Robusta tự rang chỉ tốn khoảng 3.300 ₫/ly thay vì 9.000–13.000 ₫ khi mua ngoài';
        renderSunburst({ variantKey: 'avg', cogsDelta: 0, focus: 'cogs' });
      } else if (stepIdx === 4) {
        sunburstTitle.textContent = 'Nghịch lý sữa yến mạch: miễn phí cho khách, rẻ hơn cho quán';
        sunburstSub.textContent = 'So sánh trực tiếp chi phí 180 ml sữa trong một ly Latte 70.000 ₫';
      } else if (stepIdx === 5) {
        sunburstTitle.textContent = 'Đóng cửa lúc 18:00 tại sảnh văn phòng kéo nhân sự xuống 16,6%';
        sunburstSub.textContent = 'Mô hình Office Lobby (mPlaza, The Hallmark) giữ biên lãi cửa hàng tới 20,5%';
        renderSunburst({ variantKey: 'office', cogsDelta: 0, focus: 'labor' });
      } else if (stepIdx === 6) {
        mlVariant.value = 'office';
        mlCogs.value = '0';
        mlVariant.classList.add('is-pulsing');
        renderSunburst({ variantKey: 'office', cogsDelta: 0, focus: 'ebit' });
      }
    }

    // Act 3: 47-Store Unit Chart & Scale Leverage (Steps 7-10)
    if (stepIdx >= 7 && stepIdx <= 10) {
      const showScale = stepIdx === 9;
      scalePanel.classList.toggle('is-visible', showScale);
      if (storeTipEl) storeTipEl.classList.toggle('is-hidden-for-scale', showScale);
      const unitTitle = document.getElementById('unit-title');
      const unitSub = document.getElementById('unit-sub');

      if (stepIdx === 7) {
        unitTitle.textContent = 'Toàn bộ 47 cửa hàng Every Half cuối năm 2026';
        unitSub.textContent = 'Mỗi ô vuông là một điểm bán thực tế · Chạm vào từng ô để xem hồ sơ';
        unitGroup.value = 'all';
        unitCity.value = 'all';
        updateStoreTip(STORES.find(s => s.name === 'SALA Sarica/Sarina'));
        renderUnitChart();
      } else if (stepIdx === 8) {
        unitTitle.textContent = '47 cửa hàng chia làm 5 nhóm mặt bằng bù trừ dòng tiền';
        unitSub.textContent = 'Office Lobby gánh ngày thường · Shophouse gánh cuối tuần · M Village giữ vốn nhẹ';
        unitGroup.value = 'variant';
        unitCity.value = 'all';
        updateStoreTip(STORES.find(s => s.name === 'mPlaza Saigon'));
        renderUnitChart();
      } else if (stepIdx === 9) {
        unitTitle.textContent = 'Vượt mốc 35 quán, đòn bẩy quy mô kéo tập đoàn sang có lãi';
        unitSub.textContent = 'Kéo thanh trượt bên dưới để xem chi phí HQ (G&A) bị nén từ quy mô 10 đến 80 quán';
        unitGroup.value = 'hours';
        unitCity.value = 'all';
        scaleRange.value = 47;
        updateScaleSimulator();
        renderUnitChart();
      } else if (stepIdx === 10) {
        unitTitle.textContent = 'Tự khám phá 47 cửa hàng theo khu vực và mô hình mặt bằng';
        unitSub.textContent = 'Dòng tiền hoạt động (+2,4 tỷ/th) đã tự gánh ~70% chi phí mở mới (-3,4 tỷ/th)';
        unitGroup.value = 'city';
        unitCity.value = 'all';
        updateStoreTip(STORES.find(s => s.name === 'Ngọc Hà Kiosk'));
        renderUnitChart();
      }
    }

    // ACT 4: Self-Roasting 4-Tier SVG Positioning Map (Steps 11-12)
    if (stepIdx >= 11 && stepIdx <= 12) {
      const roastTitle = document.getElementById('roast-title');
      const roastSub = document.getElementById('roast-sub');
      const roastBe = document.getElementById('roast-breakeven');
      if (stepIdx === 11) {
        roastTitle.textContent = 'Every Half đứng tách biệt giữa nhà máy công nghiệp và nhóm nhập hạt ngoại';
        roastSub.textContent = 'Trục ngang: quy mô chuỗi (thang phi tuyến theo tầng) · Trục dọc: giá bán lẻ/ly · Bấm vào từng chấm để soi chi tiết';
        if (roastBe) roastBe.classList.remove('is-visible');
        renderRoasteryMap('everyhalf', false);
        updateRoastTip('everyhalf');
      } else {
        roastTitle.textContent = 'Tự rang giảm 5.000–8.000 ₫/ly nhưng cần vượt ngưỡng hòa vốn 20+ quán';
        roastSub.textContent = 'Vùng tô đậm bên phải là ngưỡng quy mô đủ nuôi dàn máy Loring S15 & Giesen';
        if (roastBe) roastBe.classList.add('is-visible');
        renderRoasteryMap('everyhalf', true);
        updateRoastTip('everyhalf');
      }
    }

    // ACT 5: Sticky Service Blueprint 4-Slice Sync (Steps 13-16)
    if (stepIdx >= 13 && stepIdx <= 16) {
      const mapSlice = { 13: 's2', 14: 's3', 15: 's5', 16: 's67' };
      activateBpSlice(mapSlice[stepIdx]);
    }
  }

  /* ------------------------------------------------------------------------
     ACT 4: 4-TIER ROASTERY POSITIONING SVG MAP
     ------------------------------------------------------------------------ */
  const ROASTERS = [
    {
      id: 'milano',
      label: 'Milano',
      name: 'Milano Coffee',
      tier: 'Tầng 1 · Công nghiệp Nhượng quyền',
      tierClass: 'pill--opex',
      x: 590, y: 238, r: 22, color: '#94a3b8',
      scale: '2.000–2.500 điểm',
      price: '15k–30k ₫/ly',
      bean: 'Robusta công nghiệp',
      desc: 'Nhà máy KCN Tây Bắc Củ Chi rộng hơn 6.000 m² đạt FSSC 22000, công suất 840–1.500 tấn/năm nuôi mạng lưới nhượng quyền bình dân.'
    },
    {
      id: 'highlands',
      label: 'Highlands',
      name: 'Highlands Coffee',
      tier: 'Tầng 1 · Công nghiệp Mass',
      tierClass: 'pill--opex',
      x: 520, y: 196, r: 25, color: '#658dc6',
      scale: '800–900+ quán',
      price: '29k–65k ₫/ly',
      bean: 'Blend công nghiệp lớn',
      desc: 'Nhà máy Cái Mép (KCN Phú Mỹ II) vốn 500 tỷ ₫ rộng 24.000 m², dây chuyền PROBAT Đức công suất 10.000→75.000 tấn/năm.'
    },
    {
      id: 'everyhalf',
      label: 'Every Half',
      name: 'Every Half Coffee Roasters',
      tier: 'Tầng 2 · Scale-up Affordable Specialty',
      tierClass: 'pill--ebit',
      x: 365, y: 158, r: 24, color: '#6e58a0',
      scale: '47 cửa hàng',
      price: '50k–85k ₫/ly',
      bean: 'Nội địa 18→50 ha + nhập',
      desc: '2 xưởng rang (Flagship Thảo Điền > 600 m², điện mặt trời) dùng Loring S15 không khói và Giesen W6A. Lấy Fine Robusta & Arabica nội địa làm lõi.'
    },
    {
      id: 'laviet',
      label: 'Là Việt',
      name: 'Là Việt Coffee',
      tier: 'Tầng 3 · Boutique Nông sản',
      tierClass: 'pill--labor',
      x: 235, y: 175, r: 16, color: '#8dc665',
      scale: '~10 cửa hàng',
      price: '45k–75k ₫/ly',
      bean: 'Arabica Cầu Đất',
      desc: 'Xưởng rang mở lớn tại 200 Nguyễn Công Trứ (Đà Lạt), gắn chặt vùng nguyên liệu Cầu Đất và phát triển mạnh kênh bán sỉ B2B.'
    },
    {
      id: 'bosgaurus',
      label: 'Bosgaurus / Okkio',
      name: 'Bosgaurus & Okkio Caffe',
      tier: 'Tầng 3 · Boutique Craft',
      tierClass: 'pill--cogs',
      x: 155, y: 122, r: 15, color: '#f5ba84',
      scale: '3–5 cửa hàng',
      price: '65k–150k ₫/ly',
      bean: 'Nội địa + Nhập chọn lọc',
      desc: 'Rang mẻ nhỏ thủ công (small-batch) tại TP.HCM, đầu tư sâu vào kiến trúc boutique và trải nghiệm thưởng thức nghệ nhân.'
    },
    {
      id: 'xliii',
      label: 'XLIII (43 Factory)',
      name: 'XLIII Coffee (43 Factory)',
      tier: 'Tầng 3 · Ultra-Specialty Nhập khẩu',
      tierClass: 'pill--cogs',
      x: 140, y: 62, r: 17, color: '#f37043',
      scale: '3–4 flagship',
      price: '90k–300k+ ₫/ly',
      bean: '100% micro-lot nhập khẩu',
      desc: 'Máy rang đặt phòng kính ngay tại flagship (Đà Nẵng, HCM, HN), nhập trực tiếp 100% hạt micro-lot Panama/Ethiopia/Kenya, minh bạch tuyệt đối.'
    }
  ];

  function updateRoastTip(id) {
    const r = ROASTERS.find(item => item.id === id) || ROASTERS[2];
    const rtName = document.getElementById('rt-name');
    if (!rtName) return;
    rtName.textContent = r.name;
    const tag = document.getElementById('rt-tier');
    tag.textContent = r.tier;
    tag.className = 'store-tip__tag ' + r.tierClass;
    document.getElementById('rt-desc').textContent = r.desc;
    document.getElementById('rt-scale').textContent = r.scale;
    document.getElementById('rt-price').textContent = r.price;
    document.getElementById('rt-bean').textContent = r.bean;
  }

  function renderRoasteryMap(activeId, showBreakEven) {
    const svg = document.getElementById('roast-svg');
    if (!svg) return;
    const ns = 'http://www.w3.org/2000/svg';
    svg.innerHTML = '';

    const el = (tag, attrs, text) => {
      const node = document.createElementNS(ns, tag);
      Object.entries(attrs || {}).forEach(([k, v]) => node.setAttribute(k, v));
      if (text !== undefined) node.textContent = text;
      return node;
    };

    // Grid & Axes
    [70, 145, 220].forEach(gy => {
      svg.appendChild(el('line', { x1: 68, y1: gy, x2: 635, y2: gy, stroke: '#ececec', 'stroke-width': 1 }));
    });
    svg.appendChild(el('line', { x1: 68, y1: 26, x2: 68, y2: 264, stroke: '#bdbdbd', 'stroke-width': 1.2 }));
    svg.appendChild(el('line', { x1: 68, y1: 264, x2: 635, y2: 264, stroke: '#bdbdbd', 'stroke-width': 1.2 }));

    // Break-even Scale Zone (>= 20 stores for industrial/Loring roastery)
    if (showBreakEven) {
      svg.appendChild(el('rect', {
        x: 300, y: 26, width: 335, height: 238,
        fill: 'rgba(110, 88, 160, 0.07)', stroke: '#6e58a0', 'stroke-dasharray': '4 3', 'stroke-width': 1
      }));
      svg.appendChild(el('text', {
        x: 310, y: 42, fill: '#4f3d78', 'font-size': 11, 'font-weight': 600, 'font-family': 'Be Vietnam Pro, sans-serif'
      }, 'Vùng vượt ngưỡng hòa vốn xưởng rang lớn (>= 20 quán)'));
    } else {
      // Highlight Every Half White Space oval
      svg.appendChild(el('ellipse', {
        cx: 365, cy: 158, rx: 72, ry: 42,
        fill: 'rgba(110, 88, 160, 0.08)', stroke: '#6e58a0', 'stroke-dasharray': '4 3', 'stroke-width': 1.2
      }));
      svg.appendChild(el('text', {
        x: 365, y: 108, 'text-anchor': 'middle', fill: '#4f3d78', 'font-size': 10.5, 'font-weight': 600, 'font-family': 'Be Vietnam Pro, sans-serif'
      }, 'Khoảng trống Affordable Specialty'));
    }

    // Y-axis labels
    [
      { y: 74, txt: '200k+' },
      { y: 149, txt: '70k' },
      { y: 224, txt: '30k' }
    ].forEach(t => {
      svg.appendChild(el('text', {
        x: 60, y: t.y, 'text-anchor': 'end', fill: '#666', 'font-size': 10.5, 'font-family': 'JetBrains Mono, monospace'
      }, t.txt));
    });

    // X-axis labels (non-linear scale by tier)
    [
      { x: 140, txt: '3–5 quán' },
      { x: 235, txt: '~10 quán' },
      { x: 365, txt: '47 quán' },
      { x: 520, txt: '800+ quán' },
      { x: 605, txt: '2.000+' }
    ].forEach(t => {
      svg.appendChild(el('text', {
        x: t.x, y: 282, 'text-anchor': 'middle', fill: '#666', 'font-size': 10.5, 'font-family': 'JetBrains Mono, monospace'
      }, t.txt));
    });
    svg.appendChild(el('text', {
      x: 635, y: 296, 'text-anchor': 'end', fill: '#888', 'font-size': 9.5, 'font-style': 'italic', 'font-family': 'Be Vietnam Pro, sans-serif'
    }, 'Quy mô chuỗi (thang phi tuyến theo tầng)'));

    // Bubbles
    ROASTERS.forEach(r => {
      const isSelected = r.id === activeId;
      const g = el('g', { class: 'roast-bubble', tabindex: 0, role: 'button', 'aria-label': r.name });
      g.appendChild(el('circle', {
        cx: r.x, cy: r.y, r: r.r,
        fill: r.color,
        'fill-opacity': isSelected ? '0.92' : '0.68',
        stroke: isSelected ? '#1a1a1a' : '#ffffff',
        'stroke-width': isSelected ? '2.5' : '1.5'
      }));
      const labelY = r.y > 210 ? r.y - r.r - 7 : r.y + r.r + 14;
      g.appendChild(el('text', {
        x: r.x, y: labelY, 'text-anchor': 'middle',
        fill: isSelected ? '#000' : '#333',
        'font-size': isSelected ? '11.5' : '10.5',
        'font-weight': isSelected ? '700' : '500',
        'font-family': 'Be Vietnam Pro, sans-serif'
      }, r.label));
      const selectHandler = () => {
        renderRoasteryMap(r.id, showBreakEven);
        updateRoastTip(r.id);
      };
      g.addEventListener('click', selectHandler);
      g.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          selectHandler();
        }
      });
      svg.appendChild(g);
    });
  }

  /* ------------------------------------------------------------------------
     ACT 5: STICKY SERVICE BLUEPRINT 4-SLICE ENGINE
     ------------------------------------------------------------------------ */
  const BP_TITLES = {
    s2: 'Lát cắt S2 · Quầy mở Modbar và miễn phí Oat Milk nâng chuyển đổi & AOV',
    s3: 'Lát cắt S3 · iPOS + M-Invoice giữ đơn B2B, Zalo Mini App giải ma sát bỏ thẻ giấy',
    s5: 'Lát cắt S5 · Không gian 2 nhịp giữ dòng tiền 7 ngày, Cupping nâng mức sẵn lòng trả',
    s67: 'Lát cắt S6–S7 · Loyalty kép kéo tần suất tuần, Drip Bag mở rộng doanh thu ngoài quán'
  };

  const bpTabs = document.querySelectorAll('.bp-tab');
  const bpSlices = document.querySelectorAll('.bp-slice');

  function activateBpSlice(key) {
    const targetId = 'bp-' + key;
    const bpTitle = document.getElementById('bp-title');
    if (bpTitle && BP_TITLES[key]) bpTitle.textContent = BP_TITLES[key];
    bpTabs.forEach(t => {
      const active = t.dataset.bp === key;
      t.classList.toggle('is-active', active);
      t.setAttribute('aria-selected', active ? 'true' : 'false');
    });
    bpSlices.forEach(slice => {
      slice.classList.toggle('is-active', slice.id === targetId);
    });
  }

  bpTabs.forEach(tab => {
    tab.addEventListener('click', () => activateBpSlice(tab.dataset.bp));
  });

  // Observe every scrolly step card (Steps 0..16)
  const steps = document.querySelectorAll('.step[data-step]');
  const observer = new IntersectionObserver(
    entries => {
      if (window.__MANUAL_DEMO__) return;
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const idx = parseInt(entry.target.dataset.step, 10);
          activateStep(idx);
        }
      });
    },
    { rootMargin: '-38% 0px -42% 0px', threshold: 0.01 }
  );

  steps.forEach(s => observer.observe(s));

  // Initial render
  showReceipt('sala');
  renderSunburst({ variantKey: 'avg', cogsDelta: 0, focus: 'ebit' });
  updateStoreTip(STORES.find(s => s.name === 'SALA Sarica/Sarina'));
  renderUnitChart();
  updateScaleSimulator();
  renderRoasteryMap('everyhalf', false);
  updateRoastTip('everyhalf');
  activateBpSlice('s2');
})();
