#!/usr/bin/env python3
"""Hard Gate validator for Quang Design System v1.2.0 inside social-video-create.

Enforces on NEW projects (initialized with ds-config.json / design-tokens.css):
  - Canvas background: #faf7f2
  - Primary accent: #000080 (+ full Navy ramp --navy-50..950)
  - Shared typography: Inter (Vietnamese + Latin offline .woff2) + tabular-nums
  - Zero forbidden fonts (Be Vietnam Pro, JetBrains Mono, Lora, Roboto) in CSS/HTML declarations
  - Zero external font CDN URLs (fonts.googleapis.com / fonts.gstatic.com / external @font-face)
  - Zero raw Unicode emojis in starter/storyboard/motion HTML

Legacy projects under projects/ without ds-config.json are intentionally NOT mutated or failed
unless explicitly checked with --project-dir.

Usage:
  python3 scripts/verify_design_system.py --project-dir <new-project-dir>
  python3 scripts/verify_design_system.py --html <storyboard-or-motion.html>
  python3 scripts/verify_design_system.py --check-repo
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_VERSION = "1.2.0"
CANONICAL_BG = "#faf7f2"
CANONICAL_ACCENT = "#000080"
CANONICAL_STATUS_TOKENS = {
    "--c-status-info": "#10149f",
    "--c-status-info-bg": "#e8efff",
    "--c-status-info-border": "#b3c7ff",
    "--c-status-warn": "#92400e",
    "--c-status-warn-bg": "#fef3c7",
    "--c-status-warn-border": "#fcd34d",
    "--c-status-danger": "#881337",
    "--c-status-danger-bg": "#ffe4e6",
    "--c-status-danger-border": "#fecdd3",
    "--c-status-success": "#15803d",
    "--c-status-success-bg": "#f0fdf4",
    "--c-status-success-border": "#bbf7d0",
}
CANONICAL_NAVY_RAMP = {
    "--navy-50": "#e8efff",
    "--navy-100": "#d5e1ff",
    "--navy-200": "#b3c7ff",
    "--navy-300": "#85a2ff",
    "--navy-400": "#556fff",
    "--navy-500": "#2f40ff",
    "--navy-600": "#0c0dff",
    "--navy-700": "#0603ff",
    "--navy-800": "#0606cd",
    "--navy-900": "#10149f",
    "--navy-950": "#06063b",
}
FORBIDDEN_FONT_RE = re.compile(
    r"(Be[\s+_-]*Vietnam[\s+_-]*Pro|JetBrains[\s+_-]*Mono|\bLora\b|\bRoboto\b)", re.I
)
LEGACY_BG_RE = re.compile(r"#(?:fafafa|f1f0ec)\b", re.I)
LEGACY_ACCENT_RE = re.compile(r"#(?:b83f0a|993207)\b", re.I)
EXTERNAL_FONT_CDN_RE = re.compile(
    r"(?:fonts\.googleapis\.com|fonts\.gstatic\.com|cdn\.jsdelivr\.net/font|unpkg\.com/@fontsource)",
    re.I,
)
EXTERNAL_URL_FONT_RE = re.compile(r"@font-face\s*\{[^}]*url\(\s*['\"]?https?:", re.I | re.S)
RAW_EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u26FF\u2700-\u27BF]")


def strip_css_comments(text: str) -> str:
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def extract_css_vars(css_text: str) -> dict[str, str]:
    clean = strip_css_comments(css_text)
    found: dict[str, str] = {}
    for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;}]+);", clean):
        found[m.group(1).strip()] = m.group(2).strip()
    return found


def extract_style_and_links(html_text: str) -> tuple[str, list[str], list[str]]:
    style_blocks = re.findall(r"<style\b[^>]*>(.*?)</style>", html_text, flags=re.I | re.S)
    inline_styles = re.findall(r'\bstyle\s*=\s*"([^"]*)"', html_text, flags=re.I)
    inline_styles += re.findall(r"\bstyle\s*=\s*'([^']*)'", html_text, flags=re.I)
    css_combined = strip_css_comments("\n".join(style_blocks) + "\n" + "\n".join(inline_styles))
    links = re.findall(r"""<link\b[^>]*href\s*=\s*["']([^"']+)["'][^>]*>""", html_text, flags=re.I)
    font_decls = [m.group(0).strip() for m in re.finditer(r"(?:--font-[\w-]+|font-family)\s*:\s*([^;}]+)", css_combined, re.I)]
    font_decls += [m.group(0).strip() for m in re.finditer(r"@import\s+[^;]+", css_combined, re.I)]
    return css_combined, links, font_decls


def resolve_linked_css(html_path: Path, links: list[str]) -> tuple[str, list[str]]:
    texts: list[str] = []
    missing: list[str] = []
    for href in links:
        if href.startswith(("http://", "https://", "data:", "//")):
            continue
        if not href.lower().split("?")[0].endswith(".css"):
            continue
        target = (html_path.parent / href.split("?")[0]).resolve()
        if target.is_file():
            texts.append(target.read_text(encoding="utf-8", errors="ignore"))
        else:
            missing.append(href)
    return "\n".join(texts), missing


def check_html_file(html_path: Path, allow_override: bool = False) -> list[dict]:
    checks: list[dict] = []
    label = html_path.name
    if not html_path.is_file():
        return [{"id": f"exists:{label}", "pass": False, "detail": f"missing {html_path}"}]

    html_text = html_path.read_text(encoding="utf-8")
    css_inline, links, font_decls = extract_style_and_links(html_text)
    linked_css, missing_links = resolve_linked_css(html_path, links)

    if missing_links:
        checks.append({
            "id": f"css-links:{label}",
            "pass": False,
            "detail": f"broken local CSS link(s): {', '.join(missing_links)}",
        })

    # Combine linked CSS first, then inline CSS so inline overrides win (matching browser cascade).
    linked_vars = extract_css_vars(linked_css) if linked_css else {}
    inline_vars = extract_css_vars(css_inline)
    effective_vars = {**linked_vars, **inline_vars}

    def resolve_var(val: str, depth: int = 0) -> str:
        val = re.sub(r"\s*!important\s*$", "", val.strip(), flags=re.I).strip()
        if depth > 4:
            return val
        m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^)]+))?\)", val)
        if m:
            key = m.group(1)
            if key in effective_vars:
                return resolve_var(effective_vars[key], depth + 1)
            if m.group(2):
                return resolve_var(m.group(2), depth + 1)
        return val

    # 1. Canvas #faf7f2
    bg_raw = effective_vars.get("--bg", "")
    bg_eff = resolve_var(bg_raw).lower() if bg_raw else ""
    body_bg_match = re.findall(r"(?:^|\})\s*(?:html\s*,\s*)?body\s*\{[^}]*background(?:-color)?\s*:\s*([^;}]+)", css_inline, re.I | re.S)
    body_bg_bad = False
    if body_bg_match:
        last_body_bg = resolve_var(body_bg_match[-1]).lower()
        if last_body_bg and last_body_bg != CANONICAL_BG and not last_body_bg.startswith("var("):
            body_bg_bad = True
            bg_eff = last_body_bg
    if not bg_eff and CANONICAL_BG in css_inline.lower():
        bg_eff = CANONICAL_BG
    checks.append({
        "id": f"bg:{label}",
        "pass": allow_override or (bg_eff == CANONICAL_BG and not body_bg_bad),
        "detail": f"effective --bg/body={bg_eff or 'MISSING'} (expected {CANONICAL_BG})",
    })

    # 2. Primary accent #000080
    accent_raw = effective_vars.get("--c-brand-accent") or effective_vars.get("--accent") or ""
    accent_eff = resolve_var(accent_raw).lower() if accent_raw else ""
    if not accent_eff and CANONICAL_ACCENT in css_inline.lower():
        accent_eff = CANONICAL_ACCENT
    legacy_accent_hit = LEGACY_ACCENT_RE.search(css_inline)
    checks.append({
        "id": f"accent:{label}",
        "pass": allow_override or (accent_eff == CANONICAL_ACCENT and not legacy_accent_hit),
        "detail": (
            f"effective accent={accent_eff or 'MISSING'}"
            + (f", legacy accent {legacy_accent_hit.group(0)}" if legacy_accent_hit else "")
            + f" (expected {CANONICAL_ACCENT})"
        ),
    })

    # 3. Legacy canvas hexes override check
    legacy_bg_hit = LEGACY_BG_RE.search(css_inline)
    if legacy_bg_hit and not allow_override:
        checks.append({
            "id": f"no-legacy-bg:{label}",
            "pass": False,
            "detail": f"legacy canvas color {legacy_bg_hit.group(0)} found in inline CSS",
        })

    # 4. Shared Inter font declared & effective
    font_raw = effective_vars.get("--font-sans", "")
    font_eff = resolve_var(font_raw) if font_raw else ""
    has_inter = bool(re.search(r"\binter\b", font_eff, re.I))
    checks.append({
        "id": f"font-inter:{label}",
        "pass": allow_override or has_inter,
        "detail": f"effective --font-sans={font_eff or 'MISSING'}",
    })

    # 5. Zero forbidden fonts in declarations, @import, linked CSS, or <link> hrefs
    linked_clean = strip_css_comments(linked_css) if linked_css else ""
    linked_font_decls = [m.group(0).strip() for m in re.finditer(r"(?:--font-[\w-]+|font-family)\s*:\s*([^;}]+)", linked_clean, re.I)]
    linked_font_decls += [m.group(0).strip() for m in re.finditer(r"@import\s+[^;]+", linked_clean, re.I)]
    forbidden_hits: list[str] = []
    for decl in font_decls + linked_font_decls:
        if FORBIDDEN_FONT_RE.search(decl):
            forbidden_hits.append(decl[:90])
    for href in links:
        if "family=" in href.lower() and FORBIDDEN_FONT_RE.search(href):
            forbidden_hits.append(f"link:{href[:90]}")
    checks.append({
        "id": f"no-forbidden-fonts:{label}",
        "pass": allow_override or not forbidden_hits,
        "detail": "0 forbidden font declarations" if not forbidden_hits else "; ".join(forbidden_hits[:4]),
    })

    # 6. Zero external font CDN URLs
    cdn_hits: list[str] = []
    for href in links:
        if EXTERNAL_FONT_CDN_RE.search(href):
            cdn_hits.append(f"link:{href[:80]}")
    if EXTERNAL_FONT_CDN_RE.search(css_inline) or EXTERNAL_FONT_CDN_RE.search(linked_css):
        cdn_hits.append("css:external-font-cdn")
    if EXTERNAL_URL_FONT_RE.search(css_inline) or EXTERNAL_URL_FONT_RE.search(linked_css):
        cdn_hits.append("css:http-font-face")
    checks.append({
        "id": f"no-font-cdn:{label}",
        "pass": allow_override or not cdn_hits,
        "detail": "0 external font CDN URLs" if not cdn_hits else "; ".join(cdn_hits[:4]),
    })

    # 7. tabular-nums present (in HTML CSS or linked DS CSS)
    has_tabular = "tabular-nums" in css_inline.lower() or "tabular-nums" in linked_css.lower()
    checks.append({
        "id": f"tabular-nums:{label}",
        "pass": allow_override or has_tabular,
        "detail": "tabular-nums present" if has_tabular else "missing font-variant-numeric: tabular-nums",
    })

    # 8. Zero raw Unicode emojis
    em = RAW_EMOJI_RE.search(html_text)
    checks.append({
        "id": f"no-raw-emoji:{label}",
        "pass": em is None,
        "detail": "0 raw emojis" if em is None else f"found raw emoji {em.group(0)!r}",
    })

    return checks


def check_project_dir(project_dir: Path, strict_no_override: bool = False) -> list[dict]:
    checks: list[dict] = []
    cfg_path = project_dir / "ds-config.json"
    if not cfg_path.is_file():
        return [{
            "id": "ds-config",
            "pass": False,
            "detail": f"missing {cfg_path} (new projects must be scaffolded via init_video_project.mjs)",
        }]
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [{"id": "ds-config", "pass": False, "detail": f"invalid JSON in ds-config.json: {exc}"}]

    mode = str(cfg.get("brandOverrideMode", ""))
    reason = str(cfg.get("brandOverrideReason") or "").strip()
    allow_override = (mode == "respect_live_ref" and bool(reason) and not strict_no_override)

    checks.append({
        "id": "ds-version",
        "pass": str(cfg.get("dsVersion", "")) == EXPECTED_VERSION,
        "detail": f"dsVersion={cfg.get('dsVersion')} (expected {EXPECTED_VERSION})",
    })
    checks.append({
        "id": "ds-mode",
        "pass": mode == "shared_ds" or allow_override,
        "detail": (
            f"brandOverrideMode={mode}"
            + (f" (reason={reason})" if allow_override else "")
        ),
    })

    # Check local design-tokens.css
    tokens_file = project_dir / str(cfg.get("tokensFile", "design-tokens.css"))
    if not tokens_file.is_file():
        checks.append({"id": "design-tokens.css", "pass": False, "detail": f"missing {tokens_file}"})
    else:
        ttext = tokens_file.read_text(encoding="utf-8")
        tvars = extract_css_vars(ttext)
        checks.append({
            "id": "tokens:bg",
            "pass": tvars.get("--bg", "").lower() == CANONICAL_BG,
            "detail": f"design-tokens.css --bg={tvars.get('--bg', 'MISSING')} (expected {CANONICAL_BG})",
        })
        checks.append({
            "id": "tokens:accent",
            "pass": tvars.get("--c-brand-accent", "").lower() == CANONICAL_ACCENT,
            "detail": f"design-tokens.css --c-brand-accent={tvars.get('--c-brand-accent', 'MISSING')} (expected {CANONICAL_ACCENT})",
        })
        ramp_bad = [k for k, v in CANONICAL_NAVY_RAMP.items() if tvars.get(k, "").lower() != v]
        checks.append({
            "id": "tokens:navy-ramp",
            "pass": not ramp_bad,
            "detail": "11/11 Navy ramp OK" if not ramp_bad else f"mismatch: {ramp_bad[:4]}",
        })
        def _resolve_tok(val: str, depth: int = 0) -> str:
            val = re.sub(r"\s*!important\s*$", "", val.strip(), flags=re.I).strip()
            if depth > 4:
                return val.lower()
            m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*\)", val)
            if m and m.group(1) in tvars:
                return _resolve_tok(tvars[m.group(1)], depth + 1)
            return val.lower()
        status_bad = [
            f"{k}={_resolve_tok(tvars.get(k, '')) or 'MISSING'} (expected {v})"
            for k, v in CANONICAL_STATUS_TOKENS.items()
            if _resolve_tok(tvars.get(k, "")) != v
        ]
        checks.append({
            "id": "tokens:status-semantics",
            "pass": not status_bad,
            "detail": "12/12 semantic status tokens OK" if not status_bad else "; ".join(status_bad[:4]),
        })
        font_sans = tvars.get("--font-sans", "")
        checks.append({
            "id": "tokens:font-inter",
            "pass": bool(re.search(r"\binter\b", font_sans, re.I)) and not FORBIDDEN_FONT_RE.search(font_sans),
            "detail": f"design-tokens.css --font-sans={font_sans or 'MISSING'}",
        })
        checks.append({
            "id": "tokens:tracking",
            "pass": tvars.get("--ls-heading") == "-0.04em" and tvars.get("--ls-body") == "0em",
            "detail": f"--ls-heading={tvars.get('--ls-heading')}, --ls-body={tvars.get('--ls-body')}",
        })
        checks.append({
            "id": "tokens:tabular-nums",
            "pass": "tabular-nums" in ttext.lower(),
            "detail": "tabular-nums helper present" if "tabular-nums" in ttext.lower() else "missing tabular-nums",
        })
        has_cdn = bool(EXTERNAL_FONT_CDN_RE.search(ttext) or EXTERNAL_URL_FONT_RE.search(ttext))
        checks.append({
            "id": "tokens:offline-fonts",
            "pass": not has_cdn,
            "detail": "0 external font CDN URLs" if not has_cdn else "external font CDN detected",
        })

    # Verify offline Inter font files exist
    fonts_dir = project_dir / str(cfg.get("offlineFontsDir", "design/fonts"))
    for fname in ("inter-vietnamese-wght.woff2", "inter-latin-wght.woff2", "OFL.txt"):
        fpath = fonts_dir / fname
        checks.append({
            "id": f"font-file:{fname}",
            "pass": fpath.is_file() and fpath.stat().st_size > 1000,
            "detail": f"{fpath.name} ({fpath.stat().st_size} B)" if fpath.is_file() else f"missing {fpath}",
        })

    # Scan all storyboard & render HTML files inside the project
    html_files: list[Path] = []
    for sub in ("storyboards", "renders"):
        sub_dir = project_dir / sub
        if sub_dir.is_dir():
            html_files.extend(sorted(sub_dir.glob("*.html")))
    if not html_files:
        checks.append({
            "id": "project-html",
            "pass": False,
            "detail": "no HTML files found in storyboards/ or renders/ (expected storyboards/template.html)",
        })
    else:
        for hf in html_files:
            checks.extend(check_html_file(hf, allow_override=allow_override))

    return checks


def check_repo() -> list[dict]:
    checks: list[dict] = []
    manifest = REPO_ROOT / "design" / "ds.manifest.json"
    if manifest.is_file():
        ver = str(json.loads(manifest.read_text(encoding="utf-8")).get("version", ""))
        checks.append({"id": "repo:ds-version", "pass": ver == EXPECTED_VERSION, "detail": f"version={ver}"})
    else:
        checks.append({"id": "repo:ds-version", "pass": False, "detail": "missing design/ds.manifest.json"})

    for fname in ("inter-vietnamese-wght.woff2", "inter-latin-wght.woff2", "inter-offline.css", "OFL.txt"):
        fpath = REPO_ROOT / "design" / "fonts" / fname
        checks.append({
            "id": f"repo:font:{fname}",
            "pass": fpath.is_file() and fpath.stat().st_size > 1000,
            "detail": f"{fname} ({fpath.stat().st_size} B)" if fpath.is_file() else f"missing {fpath}",
        })

    for rel in ("design/core-palette.css", "design/tokens.css"):
        fpath = REPO_ROOT / rel
        if fpath.is_file():
            cvars = extract_css_vars(fpath.read_text(encoding="utf-8"))
            def _r(val: str, depth: int = 0) -> str:
                val = val.strip()
                if depth > 4:
                    return val.lower()
                m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*\)", val)
                if m and m.group(1) in cvars:
                    return _r(cvars[m.group(1)], depth + 1)
                return val.lower()
            bad = [k for k, v in CANONICAL_STATUS_TOKENS.items() if _r(cvars.get(k, "")) != v]
            checks.append({
                "id": f"repo:status-tokens:{fpath.name}",
                "pass": not bad,
                "detail": "12/12 semantic status tokens OK" if not bad else f"mismatch: {bad[:4]}",
            })

    tpl = REPO_ROOT / "skills" / "video-production-orchestrator" / "resources" / "starter-storyboard-template.html"
    checks.extend(check_html_file(tpl, allow_override=False) if not tpl.is_file() else _check_starter_template(tpl))

    init_js = REPO_ROOT / "skills" / "video-production-orchestrator" / "scripts" / "init_video_project.mjs"
    itext = init_js.read_text(encoding="utf-8") if init_js.is_file() else ""
    checks.append({
        "id": "repo:init-wires-ds",
        "pass": all(tok in itext for tok in ("tokens.css", "core-palette.css", "design-tokens.css", "ds-config.json", "Inter", "tabular-nums")),
        "detail": "init_video_project.mjs wires tokens.css, core-palette.css, design-tokens.css, ds-config.json, Inter, tabular-nums",
    })
    return checks


def _check_starter_template(tpl: Path) -> list[dict]:
    """Validate starter template HTML against repo design/tokens.css directly (since ../design-tokens.css is generated at scaffold time)."""
    html_text = tpl.read_text(encoding="utf-8")
    css_inline, links, font_decls = extract_style_and_links(html_text)
    tokens_text = (REPO_ROOT / "design" / "tokens.css").read_text(encoding="utf-8")
    checks: list[dict] = []
    checks.append({
        "id": "tpl:links-design-tokens",
        "pass": any("design-tokens.css" in h for h in links),
        "detail": f"links={links}",
    })
    forbidden = [d for d in font_decls if FORBIDDEN_FONT_RE.search(d)]
    forbidden += [h for h in links if "family=" in h.lower() and FORBIDDEN_FONT_RE.search(h)]
    checks.append({
        "id": "tpl:no-forbidden-fonts",
        "pass": not forbidden,
        "detail": "0 forbidden fonts" if not forbidden else str(forbidden),
    })
    checks.append({
        "id": "tpl:tabular-nums",
        "pass": "tabular-nums" in css_inline.lower(),
        "detail": "tabular-nums present" if "tabular-nums" in css_inline.lower() else "missing tabular-nums",
    })
    checks.append({
        "id": "tpl:tokens-ssot",
        "pass": CANONICAL_BG in tokens_text.lower() and CANONICAL_ACCENT in tokens_text.lower() and "inter" in tokens_text.lower(),
        "detail": "repo design/tokens.css has #faf7f2, #000080, Inter",
    })
    checks.append({
        "id": "tpl:no-font-cdn",
        "pass": not any(EXTERNAL_FONT_CDN_RE.search(h) for h in links) and not EXTERNAL_FONT_CDN_RE.search(css_inline),
        "detail": "0 external font CDN URLs",
    })
    em = RAW_EMOJI_RE.search(html_text)
    checks.append({
        "id": "tpl:no-raw-emoji",
        "pass": em is None,
        "detail": "0 raw emojis" if em is None else f"raw emoji {em.group(0)!r}",
    })
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description="Hard Gate validator for Quang Design System v1.2.0 in social-video-create")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--project-dir", help="Validate a newly scaffolded video project directory")
    group.add_argument("--html", help="Validate a single storyboard or motion HTML file")
    group.add_argument("--check-repo", action="store_true", help="Validate repo-level DS v1.2.0 files and starter template")
    parser.add_argument("--allow-override", action="store_true", help="Permit third-party Brand/UI Ref Override")
    parser.add_argument("--strict-no-override", action="store_true", help="Reject brandOverrideMode exceptions")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if args.project_dir:
        checks = check_project_dir(Path(args.project_dir).resolve(), strict_no_override=args.strict_no_override)
        target = str(Path(args.project_dir).resolve())
    elif args.html:
        checks = check_html_file(Path(args.html).resolve(), allow_override=args.allow_override)
        target = str(Path(args.html).resolve())
    else:
        checks = check_repo()
        target = str(REPO_ROOT)

    passed = sum(1 for c in checks if c["pass"])
    failed = len(checks) - passed
    ok = failed == 0

    if args.json:
        print(json.dumps({
            "target": target,
            "designSystemVersion": EXPECTED_VERSION,
            "pass": ok,
            "passed": passed,
            "failed": failed,
            "total": len(checks),
            "checks": checks,
        }, indent=2, ensure_ascii=False))
    else:
        print(f"=== verify_design_system (social-video-create DS v{EXPECTED_VERSION}) ===")
        print(f"Target: {target}")
        for c in checks:
            print(f"  {'PASS' if c['pass'] else 'FAIL'}  {c['id']}: {c['detail']}")
        print(f"\nRESULT: {'PASS' if ok else 'FAIL'} ({passed}/{len(checks)} PASS, {failed} FAIL)")

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
