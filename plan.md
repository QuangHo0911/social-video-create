# Case Plan: `service-blueprint-social-video`

## 1. Objective & Fidelity Target
- **Source artifact**: `/Users/apple/.gemini/antigravity/scratch/service-blueprint-brainstorm/examples/service-blueprint-cafe-vn-en.html` (rendered in **English (`EN`)**).
- **Fidelity target**: 100% faithful to the live English Service Blueprint DOM, typography, light theme tokens, badges, step flows, and three dashed blueprint lines (`Line of Interaction`, `Line of Visibility`, `Line of Internal Interaction`). Zero Chromium GPU-tile compositing artifacts (2D transforms, non-sticky labels, overflow-visible layout).
- **Deliverables**:
  - `index.html` — Self-contained interactive animated preview (pure deterministic `window.__seekToTime(t)` engine + separate non-exported live scrubber/playbar hidden via `?export=1`).
  - `service-blueprint-social-video.mp4` — `1920×1080`, `60 fps`, H.264 (`libx264`, `yuv420p`, `crf 17`, `+faststart`).
  - `contact-sheet.png` + `proofs/*.png` — Decoded directly from the encoded MP4 for visual acceptance.

## 2. Motion Feel & Physics Curves
- **Pure deterministic time function**: One pure `window.__seekToTime(t)` computes all camera, cursor, focus-line, scrim, and active-row state directly from `t` with zero frame-to-frame drift.
- **Cursor travel**: Curved quadratic Bezier arc with damped spring response ($\zeta = 0.78$) so the pointer feels natural and intentional rather than linear/robotic.
- **S1 right-line draw-on**: Luminous `#2563eb` focus line draws smoothly vertically from the cursor contact point along the entire right edge of column `S1`, paired with a delicate focus-lock pulse.
- **Focus zoom & spotlight**: Weighted spring-damped zoom ($\zeta = 0.80$) into `scale = 2.45`, centering the two columns (`Stage` + `S1`) while softly veiling `S2–S7` (`rgba(248, 250, 252, 0.88)`) so viewer attention stays locked exclusively on `Stage` and `S1`.
- **Row-by-row scroll**: Minimum-jerk quintic glides (`0.65s–1.05s` proportional to distance) with **1.0s reading pauses** at every row (including split stops for Scenario A and Scenario B in the tall `Customer Actions` row, with gentle in-row label tracking so `Customer Actions` stays aligned beside Scenario B).

## 3. Choreography & Timeline (~25.2s)
1. **0.00s – 0.90s**: Full English Service Blueprint overview hold.
2. **0.90s – 2.00s**: Cursor glides smoothly along an arc to the right vertical border line of column `S1`.
3. **1.65s – 2.35s**: Right vertical line of `S1` draws on and illuminates; subtle focus-lock ring pulses at cursor tip.
4. **2.35s – 3.65s**: Focus Zoom In (`scale → 2.45`) locking onto the 2 columns `Stage` and `S1`, softly veiling `S2–S7`.
5. **3.65s – ~22.3s**: Maintain Focus Zoom In and scroll slowly row by row, pausing **1.0s** at each row to read:
   - `Stage & Duration` (`S1: Discovery & Decision`) — 1.0s
   - `Physical Evidence` — 1.0s
   - `Digital Evidence` — 1.0s
   - `Customer Goal` — 1.0s
   - `Customer Actions (Scenario A: Online Search)` — 1.0s
   - `Customer Actions (Scenario B: Walk-in)` — 1.0s
   - `Line of Interaction` + `Frontstage Actions` — 1.0s
   - `Line of Visibility` + `Backstage Actions` — 1.0s
   - `Line of Internal Interaction` + `Support Processes` — 1.0s
   - `Required Inventory` (final stop) — 1.2s
6. **~22.3s – ~23.8s**: Smooth Zoom Out back to full overview while fading out veil, focus line, and cursor.
7. **~23.8s – ~25.0s**: Clean final overview hold and end.
