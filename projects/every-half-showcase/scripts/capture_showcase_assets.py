#!/usr/bin/env python3
"""
Capture 2x DPR live UI reference screenshots & exact DOM landmarks
from the self-contained Every Half index.html (1440x900 16:10 viewport).
"""
import functools
import http.server
import json
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "assets" / "source_site"
OUT_DIR = ROOT / "assets" / "ui_refs"
OUT_DIR.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server(directory: Path):
    handler = functools.partial(QuietHandler, directory=str(directory))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def rect_info(page, selector):
    return page.evaluate(
        """(sel) => {
            const el = document.querySelector(sel);
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return {
                x: +(r.left + window.scrollX).toFixed(1),
                y: +(r.top + window.scrollY).toFixed(1),
                vx: +r.left.toFixed(1),
                vy: +r.top.toFixed(1),
                w: +r.width.toFixed(1),
                h: +r.height.toFixed(1),
                cx: +(r.left + r.width / 2).toFixed(1),
                cy: +(r.top + r.height / 2).toFixed(1)
            };
        }""",
        selector,
    )


def main():
    httpd, port = start_server(SITE_DIR)
    url = f"http://127.0.0.1:{port}/index.html"
    print(f"Serving {SITE_DIR} at {url}")

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page.goto(url, wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(400)

        css_rules = page.evaluate("""() => {
            let total = 0;
            for (const s of document.styleSheets) {
                try { total += s.cssRules ? s.cssRules.length : 0; } catch (e) {}
            }
            return total;
        }""")
        loaded_fonts = page.evaluate("""() => {
            const set = new Set();
            for (const f of document.fonts) {
                if (f.status === 'loaded') set.add(`${f.family}:${f.weight}`);
            }
            return Array.from(set).sort();
        }""")
        print(f"CSS rules: {css_rules} | Loaded fonts: {loaded_fonts}")

        # Disable smooth scroll & transitions for instant deterministic capture
        page.add_style_tag(content="html { scroll-behavior: auto !important; } * { transition: none !important; animation: none !important; }")

        # 1) Hero + Modbar watercolor + TL;DR (scroll cleanly to see hero + watercolor + KPI row)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        hero_shot_path = OUT_DIR / "ui_s11_hero_tldr.png"
        page.screenshot(path=str(hero_shot_path))

        # Also scroll slightly to include full TL;DR KPI strip
        tldr_box = rect_info(page, "#tldr")
        page.evaluate("() => { document.querySelector('#tldr').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(150)
        page.screenshot(path=str(OUT_DIR / "ui_s11b_tldr_kpis.png"))

        # Check scrollHeight & key section tops
        metrics = page.evaluate("""() => ({
            scrollHeight: document.documentElement.scrollHeight,
            sections: {
                intro: document.querySelector('.intro-wrapper')?.offsetTop || 0,
                tldr: document.querySelector('#tldr')?.offsetTop || 0,
                actReceipts: document.querySelector('#act-receipts')?.offsetTop || 0,
                actSunburst: document.querySelector('#act-sunburst')?.offsetTop || 0,
                actStores: document.querySelector('#act-stores')?.offsetTop || 0,
                actRoastery: document.querySelector('#act-roastery')?.offsetTop || 0,
                actCx: document.querySelector('#act-cx')?.offsetTop || 0,
                actOutro: document.querySelector('#act-outro')?.offsetTop || 0,
                benchmark: document.querySelector('.benchmark-card')?.offsetTop || 0
            }
        })""")

        # 2) Act 1: Receipts (Sala & M-Invoice)
        page.evaluate("() => { document.querySelector('[data-step=\"0\"]').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(300)
        page.evaluate("() => { document.querySelector('.receipt-tab[data-doc=\"sala\"]').click(); }")
        page.wait_for_timeout(150)
        s12a_rects = {
            "vizTile": rect_info(page, "#act-receipts .viz-tile"),
            "docSala": rect_info(page, "#doc-sala"),
            "salaNo": rect_info(page, "#hl-sala-no"),
            "tabMinvoice": rect_info(page, ".receipt-tab[data-doc='minvoice']"),
        }
        page.screenshot(path=str(OUT_DIR / "ui_s12a_sala_receipt.png"))

        page.evaluate("() => { document.querySelector('.receipt-tab[data-doc=\"minvoice\"]').click(); }")
        page.wait_for_timeout(150)
        s12b_rects = {
            "docMinvoice": rect_info(page, "#doc-minvoice"),
            "taxCode": rect_info(page, "#doc-minvoice .doc-grid > div:last-child .doc-field__val"),
        }
        page.screenshot(path=str(OUT_DIR / "ui_s12b_minvoice_receipt.png"))

        # 3) Act 2: Sunburst, Oat Milk, Mad-Libs Office Lobby
        page.evaluate("() => { document.querySelector('[data-step=\"2\"]').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(350)
        s21a_rects = {
            "vizTile": rect_info(page, "#act-sunburst .viz-tile"),
            "sunburstWrap": rect_info(page, "#sunburst-wrap"),
        }
        page.screenshot(path=str(OUT_DIR / "ui_s21a_sunburst.png"))

        page.evaluate("() => { document.querySelector('[data-step=\"4\"]').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(350)
        s21b_rects = {
            "oatPanel": rect_info(page, "#oat-panel"),
        }
        page.screenshot(path=str(OUT_DIR / "ui_s21b_oatmilk.png"))

        page.evaluate("() => { document.querySelector('[data-step=\"6\"]').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(350)
        page.evaluate("() => { const s = document.querySelector('#ml-variant'); s.value='office'; s.dispatchEvent(new Event('change')); }")
        page.wait_for_timeout(150)
        s21c_rects = {
            "madlibsBar": rect_info(page, "#madlibs-bar"),
            "mlVariant": rect_info(page, "#ml-variant"),
            "mlResult": rect_info(page, "#ml-result"),
        }
        page.screenshot(path=str(OUT_DIR / "ui_s21c_madlibs_office.png"))

        # 4) Act 3: 47-store unit chart + 5 variants + slider 14/47/80
        page.evaluate("() => { document.querySelector('[data-step=\"7\"]').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(350)
        s31a_rects = {
            "vizTile": rect_info(page, "#act-stores .viz-tile"),
            "unitGroup": rect_info(page, "#unit-group"),
            "unitSvg": rect_info(page, "#unit-svg"),
        }
        page.screenshot(path=str(OUT_DIR / "ui_s31a_unit_all.png"))

        page.evaluate("() => { document.querySelector('[data-step=\"8\"]').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(350)
        page.screenshot(path=str(OUT_DIR / "ui_s31b_unit_5variants.png"))

        page.evaluate("() => { document.querySelector('[data-step=\"9\"]').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(350)
        page.evaluate("() => { document.querySelector('#unit-group').value='variant'; document.querySelector('#unit-group').dispatchEvent(new Event('change')); const r = document.querySelector('#scale-range'); r.value='47'; r.dispatchEvent(new Event('input')); }")
        page.wait_for_timeout(150)
        s31c_rects = {
            "scalePanel": rect_info(page, "#scale-panel"),
            "scaleRange": rect_info(page, "#scale-range"),
            "scEbit": rect_info(page, "#sc-ebit"),
        }
        page.screenshot(path=str(OUT_DIR / "ui_s31c_scale_slider_47.png"))

        # Verify app.js slider math live at 14, 35, 47, 80
        slider_check = {}
        for val in [14, 35, 47, 80]:
            res = page.evaluate(f"""() => {{
                const r = document.querySelector('#scale-range');
                r.value = '{val}';
                r.dispatchEvent(new Event('input'));
                return {{
                    count: document.querySelector('#scale-count-label').textContent,
                    rev: document.querySelector('#sc-rev').textContent,
                    ga: document.querySelector('#sc-ga').textContent,
                    ebit: document.querySelector('#sc-ebit').textContent
                }};
            }}""")
            slider_check[str(val)] = res
        print("SLIDER CHECK:", json.dumps(slider_check, ensure_ascii=False))

        # 5) Act 6: Starbucks Benchmark card
        page.evaluate("() => { document.querySelector('.benchmark-card').scrollIntoView({block:'center'}); }")
        page.wait_for_timeout(250)
        s41_rects = {
            "benchmarkCard": rect_info(page, ".benchmark-card"),
        }
        page.screenshot(path=str(OUT_DIR / "ui_s41_benchmark.png"))

        landmarks = {
            "cssRuleCount": css_rules,
            "loadedFonts": loaded_fonts,
            "viewport": {"width": 1440, "height": 900, "dpr": 2},
            "metrics": metrics,
            "tldrBox": tldr_box,
            "sliderCheck": slider_check,
            "s12a": s12a_rects,
            "s12b": s12b_rects,
            "s21a": s21a_rects,
            "s21b": s21b_rects,
            "s21c": s21c_rects,
            "s31a": s31a_rects,
            "s31c": s31c_rects,
            "s41": s41_rects,
        }
        (OUT_DIR / "landmarks.json").write_text(json.dumps(landmarks, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved landmarks + screenshots to {OUT_DIR}")

        browser.close()
    httpd.shutdown()


if __name__ == "__main__":
    main()
