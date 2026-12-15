#!/usr/bin/env python3
"""
Service Blueprint Social Video — Interactive Page Builder & Deterministic Virtual-Clock Exporter
Case: service-blueprint-social-video
Source: /Users/apple/.gemini/antigravity/scratch/service-blueprint-brainstorm/examples/service-blueprint-cafe-vn-en.html (EN)
"""

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SOURCE_HTML = Path("/Users/apple/.gemini/antigravity/scratch/service-blueprint-brainstorm/examples/service-blueprint-cafe-vn-en.html")
OUT_DIR = Path("/Users/apple/.gemini/antigravity/scratch/service-blueprint-social-video")
INDEX_HTML = OUT_DIR / "index.html"
MP4_PATH = OUT_DIR / "service-blueprint-social-video.mp4"
CONTACT_SHEET_PATH = OUT_DIR / "contact-sheet.png"
PROOFS_DIR = OUT_DIR / "proofs"

WIDTH = 1920
HEIGHT = 1080
FPS = 60

ANIMATION_STYLE = r"""
  <style id="social-video-motion-styles">
    /* Crisp glitch-free 2D camera composition: disable sticky/overflow traps */
    html, body {
      width: 100%;
      height: 100%;
      overflow: hidden !important;
      margin: 0 !important;
      padding: 0 !important;
      background-color: #f8fafc !important;
    }

    #viewport-frame {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      overflow: hidden;
      background: #f8fafc;
    }

    #camera-stage {
      position: relative;
      width: 1920px;
      padding: 24px;
      transform-origin: 0 0;
      /* Intentionally NO will-change: transform and NO translate3d to avoid Chromium GPU tile corruption */
    }

    .lane-label {
      position: static !important;
      box-shadow: none !important;
    }

    .blueprint-scroll,
    .matrix-card {
      overflow: visible !important;
    }

    /* Soft light spotlight veil covering everything to the right of S1 during focus zoom */
    #focus-veil-right {
      position: absolute;
      pointer-events: none;
      z-index: 8000;
      opacity: 0;
      background: linear-gradient(
        to right,
        rgba(248, 250, 252, 0.74) 0px,
        rgba(248, 250, 252, 0.90) 44px,
        rgba(248, 250, 252, 0.95) 140px
      );
    }

    /* Subtle veil over header / chrome above blueprint grid during focus zoom */
    #focus-veil-top {
      position: absolute;
      pointer-events: none;
      z-index: 8000;
      opacity: 0;
      background: rgba(248, 250, 252, 0.84);
    }

    /* Subtle veil below Required Inventory (hiding Stage Inspector during focus zoom) */
    #focus-veil-bottom {
      position: absolute;
      pointer-events: none;
      z-index: 8000;
      opacity: 0;
      background: linear-gradient(
        to bottom,
        rgba(248, 250, 252, 0.85) 0px,
        rgba(248, 250, 252, 0.97) 40px
      );
    }

    /* Crisp elevated outline around the focused Stage + S1 two-column strip */
    #focus-band-shadow {
      position: absolute;
      pointer-events: none;
      z-index: 7900;
      opacity: 0;
      border-radius: 10px;
      box-shadow:
        0 18px 44px -10px rgba(15, 23, 42, 0.14),
        0 0 0 1px rgba(37, 99, 235, 0.22);
    }

    /* Luminous right vertical border line of column S1 (draw-on animated) */
    #s1-right-line-highlight {
      position: absolute;
      width: 3.5px;
      background: linear-gradient(180deg, #1d4ed8 0%, #2563eb 50%, #3b82f6 100%);
      box-shadow: 0 0 14px rgba(37, 99, 235, 0.65), 0 0 4px rgba(37, 99, 235, 0.9);
      border-radius: 999px;
      pointer-events: none;
      z-index: 9000;
      opacity: 0;
    }

    /* Subtle active-row reading highlight spanning Stage + S1 */
    #active-row-highlight {
      position: absolute;
      border: 2px solid rgba(37, 99, 235, 0.48);
      background: rgba(37, 99, 235, 0.035);
      border-radius: 8px;
      pointer-events: none;
      z-index: 8600;
      opacity: 0;
      box-shadow: 0 4px 16px -4px rgba(37, 99, 235, 0.14);
    }

    /* Focus-lock ripple ring at cursor hover point on S1 right line */
    #cursor-ripple {
      position: fixed;
      left: 0;
      top: 0;
      width: 44px;
      height: 44px;
      margin-left: -22px;
      margin-top: -22px;
      border-radius: 999px;
      border: 2.5px solid #2563eb;
      background: rgba(37, 99, 235, 0.12);
      pointer-events: none;
      z-index: 99990;
      opacity: 0;
    }

    /* Crisp macOS pointer cursor (viewport space) */
    #virtual-cursor {
      position: fixed;
      left: 0;
      top: 0;
      width: 34px;
      height: 34px;
      pointer-events: none;
      z-index: 99999;
      transform-origin: 4px 2.5px;
      filter: drop-shadow(0 4px 8px rgba(15, 23, 42, 0.34));
      opacity: 0;
    }

    /* Non-exported live preview HUD (hidden when ?export=1) */
    #live-player-hud {
      position: fixed;
      left: 50%;
      bottom: 20px;
      transform: translateX(-50%);
      z-index: 100000;
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 8px 14px;
      border-radius: 999px;
      background: rgba(15, 23, 42, 0.88);
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif;
      font-size: 12.5px;
      box-shadow: 0 10px 30px rgba(15, 23, 42, 0.28);
      backdrop-filter: blur(8px);
    }
    #live-player-hud button {
      background: #2563eb;
      color: #ffffff;
      border: none;
      border-radius: 999px;
      padding: 5px 12px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    #live-player-hud button:hover { background: #1d4ed8; }
    #live-player-hud input[type="range"] {
      width: 260px;
      accent-color: #3b82f6;
      cursor: pointer;
    }
    #live-player-hud .hud-time {
      font-variant-numeric: tabular-nums;
      min-width: 96px;
      text-align: right;
      color: #cbd5e1;
    }
    #live-player-hud .hud-label {
      color: #93c5fd;
      font-weight: 600;
      min-width: 170px;
    }
    body.is-export #live-player-hud { display: none !important; }
  </style>
"""

ANIMATION_SCRIPT = r"""
  <script id="social-video-motion-engine">
  (() => {
    const params = new URLSearchParams(window.location.search);
    const isExport = params.get("export") === "1";
    if (isExport) {
      document.body.classList.add("is-export");
    }

    // Force English dataset cleanly via the page's own button
    const enBtn = document.getElementById("btn-lang-en");
    if (enBtn) enBtn.click();

    // Wrap page contents inside #viewport-frame > #camera-stage
    const viewportFrame = document.createElement("div");
    viewportFrame.id = "viewport-frame";

    const stage = document.createElement("div");
    stage.id = "camera-stage";
    while (document.body.firstChild) {
      stage.appendChild(document.body.firstChild);
    }
    viewportFrame.appendChild(stage);
    document.body.appendChild(viewportFrame);

    // Create focus visual layers inside stage (world coordinates)
    const focusBandShadow = document.createElement("div");
    focusBandShadow.id = "focus-band-shadow";
    stage.appendChild(focusBandShadow);

    const veilRight = document.createElement("div");
    veilRight.id = "focus-veil-right";
    stage.appendChild(veilRight);

    const veilTop = document.createElement("div");
    veilTop.id = "focus-veil-top";
    stage.appendChild(veilTop);

    const veilBottom = document.createElement("div");
    veilBottom.id = "focus-veil-bottom";
    stage.appendChild(veilBottom);

    const rowHighlight = document.createElement("div");
    rowHighlight.id = "active-row-highlight";
    stage.appendChild(rowHighlight);

    const s1Line = document.createElement("div");
    s1Line.id = "s1-right-line-highlight";
    stage.appendChild(s1Line);

    // Create ripple & cursor overlays in viewport coordinates
    const ripple = document.createElement("div");
    ripple.id = "cursor-ripple";
    document.body.appendChild(ripple);

    const cursor = document.createElement("div");
    cursor.id = "virtual-cursor";
    cursor.innerHTML = `
      <svg width="34" height="34" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M4 2.5L4 23.5L9.6 18.1L13.5 25.5L16.7 23.9L12.8 16.5L20.5 16.5L4 2.5Z"
              fill="#0F172A" stroke="#FFFFFF" stroke-width="2.1" stroke-linejoin="round"/>
      </svg>
    `;
    document.body.appendChild(cursor);

    // Measure exact DOM geometry in unscaled stage coordinates
    const stageRect = stage.getBoundingClientRect();
    const grid = document.getElementById("blueprint-grid");
    const gridRect = grid.getBoundingClientRect();
    const rows = Array.from(grid.querySelectorAll(".bp-row"));
    const dividers = Array.from(grid.querySelectorAll(".bp-divider"));

    const headerRow = rows[0];
    const col0Rect = headerRow.children[0].getBoundingClientRect();
    const col1Rect = headerRow.children[1].getBoundingClientRect();

    const colLeftX = col0Rect.left - stageRect.left;
    const s1RightX = col1Rect.right - stageRect.left;
    const twoColsWidth = s1RightX - colLeftX;
    const gridTop = gridRect.top - stageRect.top;
    const gridBottom = gridRect.bottom - stageRect.top;
    const gridRight = gridRect.right - stageRect.left;
    const stageFullW = 1920;
    const stageFullH = stage.scrollHeight;

    // Position static focus layers
    focusBandShadow.style.left = (colLeftX - 4) + "px";
    focusBandShadow.style.top = (gridTop - 4) + "px";
    focusBandShadow.style.width = (twoColsWidth + 8) + "px";
    focusBandShadow.style.height = (gridBottom - gridTop + 8) + "px";

    veilRight.style.left = (s1RightX + 2) + "px";
    veilRight.style.top = (gridTop - 16) + "px";
    veilRight.style.width = Math.max(1400, stageFullW - s1RightX + 400) + "px";
    veilRight.style.height = (gridBottom - gridTop + 32) + "px";

    veilTop.style.left = "0px";
    veilTop.style.top = "0px";
    veilTop.style.width = stageFullW + "px";
    veilTop.style.height = Math.max(0, gridTop - 8) + "px";

    veilBottom.style.left = "0px";
    veilBottom.style.top = (gridBottom + 4) + "px";
    veilBottom.style.width = stageFullW + "px";
    veilBottom.style.height = Math.max(800, stageFullH - gridBottom + 400) + "px";

    // Helper: measure actual S1 cell content bottom inside a row
    function measureRow(rowEl) {
      const rr = rowEl.getBoundingClientRect();
      const s1Cell = rowEl.children[1];
      let contentBottom = rr.top;
      Array.from(s1Cell.children).forEach(ch => {
        const cr = ch.getBoundingClientRect();
        if (cr.bottom > contentBottom) contentBottom = cr.bottom;
      });
      const label = rowEl.querySelector(".lane-label")?.innerText?.split("\n")[0]?.trim() || "";
      const top = rr.top - stageRect.top;
      const bottom = rr.bottom - stageRect.top;
      const s1Bottom = Math.min(bottom, contentBottom - stageRect.top + 12);
      return { el: rowEl, label, top, bottom, height: bottom - top, s1Bottom, s1Height: s1Bottom - top };
    }

    const rowData = rows.map(measureRow);
    const dividerData = dividers.map(d => {
      const dr = d.getBoundingClientRect();
      return { top: dr.top - stageRect.top, bottom: dr.bottom - stageRect.top, height: dr.height };
    });

    // Measure Customer Actions Scenario A & Scenario B inside Row 4
    const custRow = rows[4];
    const custLabel = custRow.querySelector(".lane-label");
    const custLabelInner = document.createElement("div");
    custLabelInner.style.display = "flex";
    custLabelInner.style.flexDirection = "column";
    custLabelInner.style.gap = "2px";
    while (custLabel.firstChild) custLabelInner.appendChild(custLabel.firstChild);
    custLabel.appendChild(custLabelInner);

    const scenarioBoxes = Array.from(custRow.children[1].querySelectorAll(".scenario-box")).map(el => {
      const r = el.getBoundingClientRect();
      return { top: r.top - stageRect.top, bottom: r.bottom - stageRect.top, height: r.height };
    });

    // Reference canvas dimensions (1920x1080) with responsive scaling for live browser preview
    const REF_W = 1920;
    const REF_H = 1080;

    // Overview camera: full English blueprint nicely centered at top
    const overviewScale = 1.0;
    const overviewX = 0;
    const overviewY = 0;

    // Zoomed-in camera: frame ONLY Stage + S1 cleanly centered at scale 2.45
    const zoomScale = 2.45;
    const visibleH = REF_H / zoomScale; // ~440.8px in world units
    const zoomCenterX = colLeftX + twoColsWidth / 2;
    const zoomX = REF_W / 2 - zoomCenterX * zoomScale;

    // Build reading stops from Stage Header down to Required Inventory
    // Each stop specifies:
    //   label: name for debug/HUD
    //   camY: world Y at top of viewport
    //   hlTop / hlBottom: world Y span for active reading highlight
    //   cursorY: world Y along S1 right line where cursor rests
    //   pauseDur: reading pause duration (1.0s for rows, 1.2s for final Required Inventory)
    //   custLabelShiftY: optional in-row shift for Customer Actions label during Scenario B
    function centeredCamY(blockTop, blockBottom, bias = 0.50) {
      const mid = (blockTop + blockBottom) / 2;
      const desired = mid - visibleH * bias;
      // Never scroll past bottom of Required Inventory + breathing margin
      const maxCamY = (gridBottom + 44) - visibleH;
      return Math.max(0, Math.min(maxCamY, desired));
    }

    const stops = [
      {
        id: "stage",
        label: "Stage & S1 Header",
        camY: Math.max(0, rowData[0].top - 28),
        hlTop: rowData[0].top,
        hlBottom: rowData[0].bottom,
        cursorY: (rowData[0].top + rowData[0].bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: 0
      },
      {
        id: "physical",
        label: "Physical Evidence",
        camY: centeredCamY(rowData[1].top, rowData[1].s1Bottom, 0.46),
        hlTop: rowData[1].top,
        hlBottom: rowData[1].s1Bottom,
        cursorY: (rowData[1].top + rowData[1].s1Bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: 0
      },
      {
        id: "digital",
        label: "Digital Evidence",
        camY: centeredCamY(rowData[2].top, rowData[2].s1Bottom, 0.48),
        hlTop: rowData[2].top,
        hlBottom: rowData[2].s1Bottom,
        cursorY: (rowData[2].top + rowData[2].s1Bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: 0
      },
      {
        id: "goal",
        label: "Customer Goal",
        camY: centeredCamY(rowData[3].top, rowData[3].s1Bottom, 0.50),
        hlTop: rowData[3].top,
        hlBottom: rowData[3].s1Bottom,
        cursorY: (rowData[3].top + rowData[3].s1Bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: 0
      },
      {
        id: "customer-a",
        label: "Customer Actions — Scenario A",
        camY: centeredCamY(scenarioBoxes[0].top - 10, scenarioBoxes[0].bottom + 10, 0.50),
        hlTop: rowData[4].top,
        hlBottom: scenarioBoxes[0].bottom + 10,
        cursorY: (scenarioBoxes[0].top + scenarioBoxes[0].bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: 0
      },
      {
        id: "customer-b",
        label: "Customer Actions — Scenario B",
        camY: centeredCamY(scenarioBoxes[1].top - 24, scenarioBoxes[1].bottom + 14, 0.50),
        hlTop: scenarioBoxes[1].top - 6,
        hlBottom: scenarioBoxes[1].bottom + 10,
        cursorY: (scenarioBoxes[1].top + scenarioBoxes[1].bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: Math.max(0, scenarioBoxes[1].top - rowData[4].top - 4)
      },
      {
        id: "frontstage",
        label: "Frontstage Actions",
        camY: centeredCamY(dividerData[0].top, rowData[5].s1Bottom, 0.48),
        hlTop: rowData[5].top,
        hlBottom: rowData[5].s1Bottom,
        cursorY: (rowData[5].top + rowData[5].s1Bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: 0
      },
      {
        id: "backstage",
        label: "Backstage Actions",
        camY: centeredCamY(dividerData[1].top, rowData[6].s1Bottom, 0.49),
        hlTop: rowData[6].top,
        hlBottom: rowData[6].s1Bottom,
        cursorY: (rowData[6].top + rowData[6].s1Bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: 0
      },
      {
        id: "support",
        label: "Support Processes",
        camY: centeredCamY(dividerData[2].top, rowData[7].s1Bottom, 0.48),
        hlTop: rowData[7].top,
        hlBottom: rowData[7].s1Bottom,
        cursorY: (rowData[7].top + rowData[7].s1Bottom) / 2,
        pauseDur: 1.0,
        custLabelShiftY: 0
      },
      {
        id: "inventory",
        label: "Required Inventory",
        camY: centeredCamY(rowData[8].top, rowData[8].s1Bottom, 0.54),
        hlTop: rowData[8].top,
        hlBottom: rowData[8].s1Bottom,
        cursorY: (rowData[8].top + rowData[8].s1Bottom) / 2,
        pauseDur: 1.2,
        custLabelShiftY: 0
      }
    ];

    // Physics & smooth motion curves (pure functions of u in [0, 1])
    const clamp01 = v => Math.max(0, Math.min(1, v));
    const lerp = (a, b, u) => a + (b - a) * u;

    // Quintic minimum-jerk S-curve: zero velocity & zero acceleration at endpoints
    function minJerk(u) {
      const x = clamp01(u);
      return x * x * x * (x * (6 * x - 15) + 10);
    }

    // Analytical underdamped second-order spring step response (zeta in [0.65, 0.85]),
    // normalized so springEase(0) = 0 and springEase(1) = 1 cleanly.
    function springEase(u, zeta = 0.78, omega = 8.2) {
      const x = clamp01(u);
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      const wd = omega * Math.sqrt(Math.max(0.001, 1 - zeta * zeta));
      const raw = t => 1 - Math.exp(-zeta * omega * t) * (Math.cos(wd * t) + (zeta * omega / wd) * Math.sin(wd * t));
      const endVal = raw(1);
      return raw(x) / endVal;
    }

    // Smooth ease-out cubic
    function easeOutCubic(u) {
      const x = clamp01(u);
      return 1 - Math.pow(1 - x, 3);
    }

    // Build deterministic timeline timestamps
    const T_OVERVIEW_END = 0.90;
    const T_CURSOR_MOVE_END = 2.00;   // cursor glides to right border of S1
    const T_LINE_DRAW_START = 1.65;   // S1 right line draws on as cursor arrives
    const T_LINE_DRAW_END = 2.30;
    const T_ZOOM_IN_START = 2.35;
    const T_ZOOM_IN_END = 3.65;

    // Scroll phase segments
    const scrollSegments = [];
    let curT = T_ZOOM_IN_END;

    // Stop 0 pause (Stage & S1 Header)
    scrollSegments.push({
      type: "pause",
      stopIdx: 0,
      fromIdx: 0,
      toIdx: 0,
      t0: curT,
      t1: curT + stops[0].pauseDur
    });
    curT += stops[0].pauseDur;

    for (let i = 1; i < stops.length; i++) {
      const dy = Math.abs(stops[i].camY - stops[i - 1].camY);
      // Smooth slow scroll: 0.68s min, up to 1.05s for longer jumps
      const moveDur = Math.max(0.68, Math.min(1.05, dy / 300));
      scrollSegments.push({
        type: "move",
        stopIdx: i,
        fromIdx: i - 1,
        toIdx: i,
        t0: curT,
        t1: curT + moveDur
      });
      curT += moveDur;

      scrollSegments.push({
        type: "pause",
        stopIdx: i,
        fromIdx: i,
        toIdx: i,
        t0: curT,
        t1: curT + stops[i].pauseDur
      });
      curT += stops[i].pauseDur;
    }

    const T_SCROLL_END = curT;
    const T_ZOOM_OUT_START = T_SCROLL_END;
    const T_ZOOM_OUT_END = T_ZOOM_OUT_START + 1.50;
    const T_TOTAL = T_ZOOM_OUT_END + 1.20;

    // Keyframe timestamps for proof verification
    const proofTimes = {
      "01_overview": 0.45,
      "02_cursor_s1_line": 2.18,
      "03_zoomed_stage_s1": T_ZOOM_IN_END + 0.50,
      "04_physical_evidence": scrollSegments.find(s => s.type === "pause" && s.stopIdx === 1).t0 + 0.50,
      "05_customer_actions_a": scrollSegments.find(s => s.type === "pause" && s.stopIdx === 4).t0 + 0.50,
      "06_customer_actions_b": scrollSegments.find(s => s.type === "pause" && s.stopIdx === 5).t0 + 0.50,
      "07_frontstage": scrollSegments.find(s => s.type === "pause" && s.stopIdx === 6).t0 + 0.50,
      "08_backstage": scrollSegments.find(s => s.type === "pause" && s.stopIdx === 7).t0 + 0.50,
      "09_required_inventory": scrollSegments.find(s => s.type === "pause" && s.stopIdx === 9).t0 + 0.60,
      "10_zoom_out_end": T_TOTAL - 0.30
    };

    window.__ANIM_META = {
      totalDuration: T_TOTAL,
      zoomScale,
      stopCount: stops.length,
      stops: stops.map(s => s.label),
      scrollStartT: T_ZOOM_IN_END,
      scrollEndT: T_SCROLL_END,
      zoomOutEndT: T_ZOOM_OUT_END,
      proofTimes
    };

    // Initial cursor world coords & landing point on S1 right line
    const cursorStartX = 1480;
    const cursorStartY = 700;
    const cursorCtrlX = 980;
    const cursorCtrlY = 310;
    const cursorTargetX = s1RightX + 2;
    const cursorTargetY = stops[0].cursorY + 6;

    // Pure deterministic frame evaluator: t in [0, T_TOTAL]
    window.__seekToTime = (rawT) => {
      const t = Math.max(0, Math.min(T_TOTAL, rawT));

      // Responsive viewport fit factor for interactive browser preview (1.0 at 1920x1080)
      const vw = window.innerWidth;
      const vh = window.innerHeight;
      const fitScale = Math.min(vw / REF_W, vh / REF_H);
      const fitOffX = (vw - REF_W * fitScale) / 2;
      const fitOffY = (vh - REF_H * fitScale) / 2;

      let scale = overviewScale;
      let tx = overviewX;
      let ty = overviewY;

      let lineOpacity = 0;
      let lineDrawProgress = 0;
      let veilOpacity = 0;
      let bandShadowOpacity = 0;

      let hlOpacity = 0;
      let hlTop = stops[0].hlTop;
      let hlBottom = stops[0].hlBottom;
      let custLabelShift = 0;

      let curRefX = cursorStartX;
      let curRefY = cursorStartY;
      let curOpacity = 0;
      let curScale = 1.0;

      let rippleOpacity = 0;
      let rippleScale = 0.4;
      let rippleRefX = 0;
      let rippleRefY = 0;

      let phaseLabel = "Overview";

      if (t < T_OVERVIEW_END) {
        phaseLabel = "Overview";
        curOpacity = clamp01((t - 0.35) / 0.45);
      } else if (t < T_ZOOM_IN_START) {
        phaseLabel = "Hover S1 Right Line";
        curOpacity = 1;
        // Curved quadratic Bezier glide to right border of S1
        const uMove = clamp01((t - T_OVERVIEW_END) / (T_CURSOR_MOVE_END - T_OVERVIEW_END));
        const p = springEase(uMove, 0.80, 7.6);
        const inv = 1 - p;
        curRefX = inv * inv * cursorStartX + 2 * inv * p * cursorCtrlX + p * p * cursorTargetX;
        curRefY = inv * inv * cursorStartY + 2 * inv * p * cursorCtrlY + p * p * cursorTargetY;

        // S1 right vertical focus line draws outward from cursor contact point
        if (t >= T_LINE_DRAW_START) {
          const uDraw = clamp01((t - T_LINE_DRAW_START) / (T_LINE_DRAW_END - T_LINE_DRAW_START));
          lineDrawProgress = easeOutCubic(uDraw);
          lineOpacity = clamp01(uDraw * 2.2);
        }

        // Subtle focus-lock click press & ripple at 2.02s -> 2.35s
        if (t >= 2.02) {
          const uRip = clamp01((t - 2.02) / 0.36);
          rippleOpacity = (1 - uRip) * 0.85;
          rippleScale = 0.35 + easeOutCubic(uRip) * 1.15;
          rippleRefX = cursorTargetX;
          rippleRefY = cursorTargetY;
          curScale = 1 - 0.10 * Math.sin(Math.min(1, uRip * 2.2) * Math.PI);
        }
      } else if (t < T_ZOOM_IN_END) {
        phaseLabel = "Focus Zoom In (Stage + S1)";
        const uZoom = clamp01((t - T_ZOOM_IN_START) / (T_ZOOM_IN_END - T_ZOOM_IN_START));
        const p = minJerk(uZoom);
        scale = lerp(overviewScale, zoomScale, p);
        tx = lerp(overviewX, zoomX, p);
        ty = lerp(overviewY, -stops[0].camY * zoomScale, p);

        lineDrawProgress = 1;
        lineOpacity = 1;
        veilOpacity = clamp01((uZoom - 0.15) / 0.70);
        bandShadowOpacity = veilOpacity;

        curOpacity = 1;
        curRefX = tx + (s1RightX + 5) * scale;
        curRefY = ty + stops[0].cursorY * scale;

        hlTop = stops[0].hlTop;
        hlBottom = stops[0].hlBottom;
        hlOpacity = clamp01((uZoom - 0.72) / 0.28);
      } else if (t < T_SCROLL_END) {
        scale = zoomScale;
        tx = zoomX;
        lineDrawProgress = 1;
        lineOpacity = 1;
        veilOpacity = 1;
        bandShadowOpacity = 1;
        curOpacity = 1;

        let activeSeg = scrollSegments[scrollSegments.length - 1];
        for (let i = 0; i < scrollSegments.length; i++) {
          if (t >= scrollSegments[i].t0 && t <= scrollSegments[i].t1) {
            activeSeg = scrollSegments[i];
            break;
          }
        }

        const fromStop = stops[activeSeg.fromIdx];
        const toStop = stops[activeSeg.toIdx];
        phaseLabel = toStop.label;

        let camY = toStop.camY;
        let curWorldY = toStop.cursorY;

        if (activeSeg.type === "move") {
          const u = clamp01((t - activeSeg.t0) / (activeSeg.t1 - activeSeg.t0));
          const p = minJerk(u);
          // Slight organic cursor lead/settle relative to camera scroll
          const pCur = springEase(u, 0.84, 7.8);
          camY = lerp(fromStop.camY, toStop.camY, p);
          curWorldY = lerp(fromStop.cursorY, toStop.cursorY, pCur);
          hlTop = lerp(fromStop.hlTop, toStop.hlTop, p);
          hlBottom = lerp(fromStop.hlBottom, toStop.hlBottom, p);
          custLabelShift = lerp(fromStop.custLabelShiftY, toStop.custLabelShiftY, p);
          hlOpacity = lerp(0.95, 0.45, Math.sin(u * Math.PI));
        } else {
          const uPause = clamp01((t - activeSeg.t0) / (activeSeg.t1 - activeSeg.t0));
          camY = toStop.camY;
          curWorldY = toStop.cursorY;
          hlTop = toStop.hlTop;
          hlBottom = toStop.hlBottom;
          custLabelShift = toStop.custLabelShiftY;
          // Gentle breathing presence on highlight during 1s reading pause
          hlOpacity = 0.88 + 0.12 * Math.sin(uPause * Math.PI);
        }

        ty = -camY * scale;
        curRefX = tx + (s1RightX + 5) * scale;
        curRefY = ty + curWorldY * scale;
      } else if (t < T_ZOOM_OUT_END) {
        phaseLabel = "Zoom Out";
        const uOut = clamp01((t - T_ZOOM_OUT_START) / (T_ZOOM_OUT_END - T_ZOOM_OUT_START));
        const p = minJerk(uOut);
        const lastStop = stops[stops.length - 1];

        scale = lerp(zoomScale, overviewScale, p);
        tx = lerp(zoomX, overviewX, p);
        ty = lerp(-lastStop.camY * zoomScale, overviewY, p);

        lineDrawProgress = 1;
        lineOpacity = clamp01(1 - uOut * 1.4);
        veilOpacity = clamp01(1 - uOut * 1.5);
        bandShadowOpacity = veilOpacity;
        hlOpacity = clamp01(1 - uOut * 3.0);
        hlTop = lastStop.hlTop;
        hlBottom = lastStop.hlBottom;

        curRefX = tx + (s1RightX + 5) * scale;
        curRefY = ty + lastStop.cursorY * scale;
        curOpacity = clamp01(1 - (uOut - 0.35) / 0.50);
      } else {
        phaseLabel = "Overview (End)";
        scale = overviewScale;
        tx = overviewX;
        ty = overviewY;
        lineOpacity = 0;
        veilOpacity = 0;
        bandShadowOpacity = 0;
        hlOpacity = 0;
        curOpacity = 0;
      }

      // Apply 2D transform (zero translate3d / GPU tiling bugs)
      const finalScale = scale * fitScale;
      const finalTx = fitOffX + tx * fitScale;
      const finalTy = fitOffY + ty * fitScale;
      stage.style.transform = `translate(${finalTx.toFixed(2)}px, ${finalTy.toFixed(2)}px) scale(${finalScale.toFixed(6)})`;

      // Apply Customer Actions label in-row tracking
      custLabelInner.style.transform = custLabelShift > 0.1 ? `translateY(${custLabelShift.toFixed(2)}px)` : "";

      // Apply S1 right border draw-on geometry (expands smoothly from cursor landing point)
      if (lineOpacity > 0.005) {
        const anchorY = cursorTargetY;
        const topY = lerp(anchorY, gridTop, lineDrawProgress);
        const botY = lerp(anchorY, gridBottom, lineDrawProgress);
        s1Line.style.left = (s1RightX - 1.75) + "px";
        s1Line.style.top = topY.toFixed(2) + "px";
        s1Line.style.height = Math.max(4, botY - topY).toFixed(2) + "px";
        s1Line.style.opacity = lineOpacity.toFixed(3);
      } else {
        s1Line.style.opacity = "0";
      }

      // Apply focus veils & band shadow
      veilRight.style.opacity = veilOpacity.toFixed(3);
      veilTop.style.opacity = veilOpacity.toFixed(3);
      veilBottom.style.opacity = veilOpacity.toFixed(3);
      focusBandShadow.style.opacity = bandShadowOpacity.toFixed(3);

      // Apply active reading row highlight (strictly spanning Stage + S1)
      if (hlOpacity > 0.005) {
        rowHighlight.style.left = (colLeftX - 3) + "px";
        rowHighlight.style.top = (hlTop - 2) + "px";
        rowHighlight.style.width = (twoColsWidth + 5) + "px";
        rowHighlight.style.height = Math.max(20, hlBottom - hlTop + 4) + "px";
        rowHighlight.style.opacity = hlOpacity.toFixed(3);
      } else {
        rowHighlight.style.opacity = "0";
      }

      // Apply cursor in viewport space
      const curVx = fitOffX + curRefX * fitScale;
      const curVy = fitOffY + curRefY * fitScale;
      cursor.style.transform = `translate(${curVx.toFixed(2)}px, ${curVy.toFixed(2)}px) scale(${(curScale * fitScale).toFixed(4)})`;
      cursor.style.opacity = curOpacity.toFixed(3);

      // Apply click/focus ripple
      if (rippleOpacity > 0.005) {
        const ripVx = fitOffX + rippleRefX * fitScale;
        const ripVy = fitOffY + rippleRefY * fitScale;
        ripple.style.transform = `translate(${ripVx.toFixed(2)}px, ${ripVy.toFixed(2)}px) scale(${(rippleScale * fitScale).toFixed(4)})`;
        ripple.style.opacity = rippleOpacity.toFixed(3);
      } else {
        ripple.style.opacity = "0";
      }

      return phaseLabel;
    };

    // Initial render at t = 0
    window.__seekToTime(0);

    // Separate live-preview playback controls (never exported when ?export=1)
    if (!isExport) {
      const hud = document.createElement("div");
      hud.id = "live-player-hud";
      hud.innerHTML = `
        <button id="hud-play">Pause</button>
        <input id="hud-scrub" type="range" min="0" max="${T_TOTAL.toFixed(3)}" step="0.01" value="0" />
        <span id="hud-phase" class="hud-label">Overview</span>
        <span id="hud-time" class="hud-time">0.00s / ${T_TOTAL.toFixed(2)}s</span>
      `;
      document.body.appendChild(hud);

      const playBtn = document.getElementById("hud-play");
      const scrub = document.getElementById("hud-scrub");
      const phaseEl = document.getElementById("hud-phase");
      const timeEl = document.getElementById("hud-time");

      let playing = true;
      let simT = 0;
      let lastTs = performance.now();

      function syncHud(t, label) {
        scrub.value = t.toFixed(3);
        phaseEl.textContent = label;
        timeEl.textContent = `${t.toFixed(2)}s / ${T_TOTAL.toFixed(2)}s`;
      }

      playBtn.addEventListener("click", () => {
        playing = !playing;
        playBtn.textContent = playing ? "Pause" : "Play";
        if (playing) {
          if (simT >= T_TOTAL - 0.02) simT = 0;
          lastTs = performance.now();
        }
      });

      scrub.addEventListener("input", () => {
        playing = false;
        playBtn.textContent = "Play";
        simT = parseFloat(scrub.value);
        syncHud(simT, window.__seekToTime(simT));
      });

      function tick(now) {
        const dt = Math.min(0.05, (now - lastTs) / 1000);
        lastTs = now;
        if (playing) {
          simT += dt;
          if (simT > T_TOTAL) simT = 0;
          syncHud(simT, window.__seekToTime(simT));
        }
        requestAnimationFrame(tick);
      }
      requestAnimationFrame(tick);
      window.addEventListener("resize", () => window.__seekToTime(simT));
    }
  })();
  </script>
"""


def build_interactive_html() -> Path:
    """Build self-contained index.html from the original Service Blueprint HTML."""
    src = SOURCE_HTML.read_text(encoding="utf-8")
    if "</head>" not in src or "</body>" not in src:
        raise RuntimeError("Unexpected source HTML structure")

    out = src.replace("</head>", ANIMATION_STYLE + "\n</head>", 1)
    out = out.replace("</body>", ANIMATION_SCRIPT + "\n</body>", 1)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_HTML.write_text(out, encoding="utf-8")
    print(f"Built interactive page: {INDEX_HTML}")
    return INDEX_HTML


def export_video():
    """Render MP4 frame-by-frame via virtual clock, then decode contact sheet + keyframe proofs from the MP4."""
    build_interactive_html()

    # Clear stale proofs before exporting
    if PROOFS_DIR.exists():
        shutil.rmtree(PROOFS_DIR)
    PROOFS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in (MP4_PATH, CONTACT_SHEET_PATH):
        if stale.exists():
            stale.unlink()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page.goto(f"file://{INDEX_HTML}?export=1", wait_until="networkidle")
        page.wait_for_timeout(150)

        meta = page.evaluate("() => window.__ANIM_META")
        total_duration = float(meta["totalDuration"])
        total_frames = int(math.ceil(total_duration * FPS))
        print(
            f"Exporting {total_duration:.2f}s ({total_frames} frames @ {FPS}fps) | "
            f"zoomScale={meta['zoomScale']:.2f} | stops={meta['stopCount']}"
        )
        print("Stops:", " -> ".join(meta["stops"]))

        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe",
            "-vcodec", "png",
            "-r", str(FPS),
            "-i", "-",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "17",
            "-preset", "medium",
            "-movflags", "+faststart",
            str(MP4_PATH)
        ]
        proc = subprocess.Popen(
            ffmpeg_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE
        )

        for frame_idx in range(total_frames):
            t = frame_idx / FPS
            page.evaluate("(t) => window.__seekToTime(t)", t)
            png_bytes = page.screenshot(type="png")
            proc.stdin.write(png_bytes)
            if frame_idx % 120 == 0 or frame_idx == total_frames - 1:
                print(f"  Frame {frame_idx + 1}/{total_frames} (t={t:.2f}s)", flush=True)

        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace")
        ret = proc.wait()
        browser.close()

        if ret != 0:
            print("ffmpeg failed:", stderr, file=sys.stderr)
            sys.exit(1)

    # Decode 4x3 (12-frame) contact sheet directly from the encoded MP4 with clean tile borders
    cs_cmd = [
        "ffmpeg", "-y",
        "-i", str(MP4_PATH),
        "-vf", f"fps=12/{total_duration:.3f},scale=640:-1,tile=4x3:padding=12:margin=12:color=0xcbd5e1",
        "-frames:v", "1",
        str(CONTACT_SHEET_PATH)
    ]
    subprocess.run(cs_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Decode exact keyframe proofs from the encoded MP4 for visual inspection
    proof_times = meta["proofTimes"]
    for name, ts in proof_times.items():
        proof_path = PROOFS_DIR / f"{name}.png"
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-ss", f"{ts:.3f}",
                "-i", str(MP4_PATH),
                "-frames:v", "1",
                str(proof_path)
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

    size_mb = MP4_PATH.stat().st_size / (1024 * 1024)
    print(f"Done! MP4: {MP4_PATH} ({size_mb:.2f} MB, {total_duration:.2f}s @ {FPS}fps)")
    print(f"Contact sheet: {CONTACT_SHEET_PATH}")
    print(f"Proofs ({len(proof_times)}): {PROOFS_DIR}")


if __name__ == "__main__":
    export_video()
