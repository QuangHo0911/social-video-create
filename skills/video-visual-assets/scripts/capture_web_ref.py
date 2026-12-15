#!/usr/bin/env python3
"""
2x DPR Live Web UI Reference Capturer + CSS Health & DOM Landmark Measurer
Prevents broken unstyled local-HTML captures by auditing document.styleSheets rule count.
"""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    p = argparse.ArgumentParser(description="Capture 2x DPR web UI screenshot with CSS health check & optional DOM landmark coordinates.")
    p.add_argument("--url", required=True, help="Live HTTP/HTTPS URL or file:// URI")
    p.add_argument("--out", required=True, help="Output PNG path")
    p.add_argument("--width", type=int, default=1440)
    p.add_argument("--height", type=int, default=810)
    p.add_argument("--dpr", type=float, default=2.0)
    p.add_argument("--scroll-x", type=int, default=0)
    p.add_argument("--scroll-y", type=int, default=0)
    p.add_argument("--wait-ms", type=int, default=800)
    p.add_argument("--landmark-selector", action="append", default=[], help="CSS selector to measure % position")
    args = p.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": args.width, "height": args.height}, device_scale_factor=args.dpr)
        page.goto(args.url, wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(args.wait_ms)

        if args.scroll_x or args.scroll_y:
            page.evaluate("([x, y]) => window.scrollTo(x, y)", [args.scroll_x, args.scroll_y])
            page.wait_for_timeout(250)

        css_rules = page.evaluate("""() => {
            let total = 0;
            for (const s of document.styleSheets) {
                try { total += s.cssRules ? s.cssRules.length : 0; } catch (e) { total += 1; }
            }
            return total;
        }""")

        landmarks = []
        for sel in args.landmark_selector:
            rect = page.evaluate("""(s) => {
                const el = document.querySelector(s);
                if (!el) return null;
                const r = el.getBoundingClientRect();
                return { x: r.x, y: r.y, width: r.width, height: r.height };
            }""", sel)
            if rect:
                landmarks.append({
                    "selector": sel,
                    "xPct": round(100.0 * rect["x"] / args.width, 2),
                    "yPct": round(100.0 * rect["y"] / args.height, 2),
                    "widthPct": round(100.0 * rect["width"] / args.width, 2),
                    "heightPct": round(100.0 * rect["height"] / args.height, 2),
                })

        page.screenshot(path=str(out_path))
        browser.close()

    report = {
        "out": str(out_path),
        "url": args.url,
        "viewport": [args.width, args.height],
        "dpr": args.dpr,
        "cssRuleCount": css_rules,
        "landmarks": landmarks,
    }
    print(json.dumps(report, indent=2))
    if css_rules <= 10:
        raise SystemExit(f"ERROR: CSS health check failed (cssRuleCount={css_rules} <= 10). Use live URL or fix broken CSS!")


if __name__ == "__main__":
    main()
