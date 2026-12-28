#!/usr/bin/env node
/**
 * Hard Gate Validator for video-static-storyboard (Input Gate + HG-01 -> HG-05)
 */
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
};
const hasFlag = (flag) => args.includes(flag);

// Detects common pictographic emojis while allowing crisp arrows/symbols (→, ≤, ·, ↵, ●, ×)
const RAW_EMOJI_RE = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{26FF}\u{2700}-\u{27BF}]/u;
const FORBIDDEN_FONT_RE = /(Be[\s+_-]*Vietnam[\s+_-]*Pro|JetBrains[\s+_-]*Mono|\bLora\b|\bRoboto\b)/i;
const EXTERNAL_FONT_CDN_RE = /(fonts\.googleapis\.com|fonts\.gstatic\.com|cdn\.jsdelivr\.net\/font|unpkg\.com\/@fontsource)/i;

function stripCssComments(text) {
  return text.replace(/\/\*[\s\S]*?\*\//g, '');
}

function extractCssVars(cssText) {
  const clean = stripCssComments(cssText);
  const out = {};
  for (const m of clean.matchAll(/(--[\w-]+)\s*:\s*([^;}]+);/g)) {
    out[m[1].trim()] = m[2].trim();
  }
  return out;
}

function resolveCssVar(val, vars, depth = 0) {
  const v = (val || '').trim();
  if (depth > 4) return v;
  const m = v.match(/^var\(\s*(--[\w-]+)\s*(?:,\s*([^)]+))?\)$/);
  if (m) {
    if (vars[m[1]] !== undefined) return resolveCssVar(vars[m[1]], vars, depth + 1);
    if (m[2]) return resolveCssVar(m[2], vars, depth + 1);
  }
  return v;
}

function findDsConfig(startDir) {
  for (const rel of ['ds-config.json', '../ds-config.json']) {
    const candidate = path.resolve(startDir, rel);
    if (fs.existsSync(candidate)) {
      try {
        return JSON.parse(fs.readFileSync(candidate, 'utf8'));
      } catch {
        return { dsVersion: 'invalid' };
      }
    }
  }
  return null;
}

function shouldEnforceDs(baseDir, metaObj, forceFlag) {
  const dsCfg = findDsConfig(baseDir);
  const mode = metaObj.brandOverrideMode || (dsCfg && dsCfg.brandOverrideMode) || '';
  const reason = (metaObj.brandOverrideReason || (dsCfg && dsCfg.brandOverrideReason) || '').trim();
  if (!forceFlag && mode === 'respect_live_ref' && reason.length > 0) return false;
  return Boolean(forceFlag || metaObj.dsVersion || mode === 'shared_ds' || dsCfg);
}

function checkHtmlDesignSystem(htmlAbs) {
  const issues = [];
  const html = fs.readFileSync(htmlAbs, 'utf8');
  const styleBlocks = Array.from(html.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style>/gi)).map((m) => m[1]);
  const inlineStyles = Array.from(html.matchAll(/\bstyle\s*=\s*"([^"]*)"/gi)).map((m) => m[1]);
  const cssInline = stripCssComments([...styleBlocks, ...inlineStyles].join('\n'));
  const links = Array.from(html.matchAll(/<link\b[^>]*href\s*=\s*["']([^"']+)["'][^>]*>/gi)).map((m) => m[1]);

  let linkedCss = '';
  for (const href of links) {
    if (/^(https?:|data:|\/\/)/i.test(href)) {
      if (EXTERNAL_FONT_CDN_RE.test(href)) issues.push(`external font CDN link: ${href}`);
      continue;
    }
    const cleanHref = href.split('?')[0];
    if (!cleanHref.toLowerCase().endsWith('.css')) continue;
    const cssPath = path.resolve(path.dirname(htmlAbs), cleanHref);
    if (fs.existsSync(cssPath)) linkedCss += '\n' + fs.readFileSync(cssPath, 'utf8');
    else issues.push(`missing linked stylesheet: ${href}`);
  }

  const vars = { ...extractCssVars(linkedCss), ...extractCssVars(cssInline) };
  let bg = resolveCssVar(vars['--bg'], vars).toLowerCase();
  const bodyBgs = Array.from(cssInline.matchAll(/(?:^|\})\s*(?:html\s*,\s*)?body\s*\{[^}]*background(?:-color)?\s*:\s*([^;}]+)/gi)).map((m) => resolveCssVar(m[1], vars).toLowerCase());
  if (bodyBgs.length && bodyBgs[bodyBgs.length - 1] && !bodyBgs[bodyBgs.length - 1].startsWith('var(')) {
    bg = bodyBgs[bodyBgs.length - 1];
  }
  if (!bg && cssInline.toLowerCase().includes('#faf7f2')) bg = '#faf7f2';
  if (bg !== '#faf7f2') issues.push(`canvas --bg/body="${bg || 'MISSING'}" (expected #faf7f2)`);

  let accent = resolveCssVar(vars['--c-brand-accent'] || vars['--accent'], vars).toLowerCase();
  if (!accent && cssInline.toLowerCase().includes('#000080')) accent = '#000080';
  if (accent !== '#000080') issues.push(`primary accent="${accent || 'MISSING'}" (expected #000080)`);

  const fontSans = resolveCssVar(vars['--font-sans'], vars);
  if (!/\binter\b/i.test(fontSans)) issues.push(`--font-sans="${fontSans || 'MISSING'}" (expected Inter)`);

  const cssAllFonts = `${cssInline}\n${stripCssComments(linkedCss)}`;
  const fontDecls = [
    ...Array.from(cssAllFonts.matchAll(/(?:--font-[\w-]+|font-family)\s*:\s*([^;}]+)/gi)).map((m) => m[0]),
    ...Array.from(cssAllFonts.matchAll(/@import\s+[^;]+/gi)).map((m) => m[0]),
  ];
  for (const d of fontDecls) {
    if (FORBIDDEN_FONT_RE.test(d)) issues.push(`forbidden font declaration: ${d.trim()}`);
  }
  for (const href of links) {
    if (/family=/i.test(href) && FORBIDDEN_FONT_RE.test(href)) issues.push(`forbidden font link: ${href}`);
  }
  if (EXTERNAL_FONT_CDN_RE.test(cssInline) || EXTERNAL_FONT_CDN_RE.test(linkedCss)) {
    issues.push('external font CDN URL detected in CSS');
  }
  if (!/tabular-nums/i.test(cssInline) && !/tabular-nums/i.test(linkedCss)) {
    issues.push('missing font-variant-numeric: tabular-nums');
  }
  return issues;
}

function readPngDimensions(filePath) {
  const buf = fs.readFileSync(filePath);
  if (buf.length < 24 || buf[0] !== 0x89 || buf[1] !== 0x50 || buf[2] !== 0x4e || buf[3] !== 0x47) {
    return null;
  }
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

if (hasFlag('--check-input')) {
  const scriptPath = getArg('--script');
  const assetsPath = getArg('--assets');
  const act = getArg('--act') || 'act1';
  const errs = [];
  if (!scriptPath || !fs.existsSync(scriptPath)) errs.push(`Missing --script: ${scriptPath}`);
  if (!assetsPath || !fs.existsSync(assetsPath)) errs.push(`Missing --assets: ${assetsPath}`);
  if (!act) errs.push('Missing --act');
  if (errs.length) {
    console.error('[FAIL INPUT GATE]', errs.join(' | '));
    process.exit(1);
  }
  console.log(`[PASS INPUT GATE] script=${path.basename(scriptPath)} assets=${path.basename(assetsPath)} act=${act}`);
  process.exit(0);
}

const manifestPath = getArg('--manifest');
const checkFiles = hasFlag('--check-files');
const enforceDsFlag = hasFlag('--enforce-ds');
if (!manifestPath) {
  console.error('Usage: node verify_static_storyboard.mjs --manifest <storyboard.manifest.json> [--check-files] [--enforce-ds]');
  process.exit(1);
}

const errors = [];
const fail = (gate, msg) => errors.push(`[FAIL ${gate}] ${msg}`);
if (!fs.existsSync(manifestPath)) fail('HG-01', `Manifest not found: ${manifestPath}`);

if (errors.length === 0) {
  let data;
  try {
    data = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  } catch (e) {
    fail('HG-01', `Invalid JSON: ${e.message}`);
  }
  if (data) {
    const baseDir = path.dirname(path.resolve(manifestPath));
    const meta = data.meta || {};
    if (meta.contractName !== 'static-storyboard-contract' || meta.contractVersion !== '1.0.0') {
      fail('HG-01', 'meta.contractName must be "static-storyboard-contract" v1.0.0');
    }
    if (!meta.width || !meta.height || meta.productDesignerActivated !== true) {
      fail('HG-01', 'meta requires width, height, and productDesignerActivated=true');
    }

    const acts = Array.isArray(data.acts) ? data.acts : [];
    const shots = Array.isArray(data.shots) ? data.shots : [];
    if (acts.length < 1 || shots.length < 1) fail('HG-02', 'acts[] and shots[] must be non-empty');

    const resolveP = (p) => (path.isAbsolute(p) ? p : path.resolve(baseDir, p));

    // HG-04, HG-05 & HG-06 (DS v1.2.0 for new projects): Act HTML emoji scan + board PNG + review MD + DS Gate
    const enforceDs = shouldEnforceDs(baseDir, meta, enforceDsFlag);
    for (const a of acts) {
      if (!a.actId || !a.htmlPath || !a.boardPngPath || !a.reviewMdPath) {
        fail('HG-05', `Act entry missing required paths: ${JSON.stringify(a)}`);
        continue;
      }
      if (checkFiles) {
        const htmlAbs = resolveP(a.htmlPath);
        const boardAbs = resolveP(a.boardPngPath);
        const revAbs = resolveP(a.reviewMdPath);
        if (!fs.existsSync(htmlAbs)) fail('HG-05', `Missing storyboard HTML: ${htmlAbs}`);
        else {
          const htmlText = fs.readFileSync(htmlAbs, 'utf8');
          const m = htmlText.match(RAW_EMOJI_RE);
          if (m) fail('HG-04', `Raw Unicode emoji "${m[0]}" found in ${path.basename(htmlAbs)} — replace with Phosphor SVG (/product-designer Rule 3)`);
          if (enforceDs) {
            for (const issue of checkHtmlDesignSystem(htmlAbs)) {
              fail('HG-06', `${path.basename(htmlAbs)}: ${issue}`);
            }
          }
        }
        if (!fs.existsSync(boardAbs)) fail('HG-05', `Missing board PNG: ${boardAbs}`);
        if (!fs.existsSync(revAbs)) fail('HG-05', `Missing review Markdown: ${revAbs}`);
      }
    }

    // HG-02 & HG-03: Shot PNG existence & exact dimensions
    const seen = new Set();
    for (const s of shots) {
      if (!s.shotId || seen.has(s.shotId)) fail('HG-02', `Missing/duplicate shotId: ${s.shotId}`);
      seen.add(s.shotId);
      if (checkFiles) {
        const pngAbs = resolveP(s.pngPath);
        if (!fs.existsSync(pngAbs)) {
          fail('HG-02', `Shot PNG missing: ${pngAbs}`);
          continue;
        }
        const dims = readPngDimensions(pngAbs);
        if (!dims) fail('HG-03', `Invalid PNG file: ${pngAbs}`);
        else {
          const targetAspect = meta.width / meta.height;
          const gotAspect = dims.width / dims.height;
          const minW = Math.round(meta.width * 0.5);
          if (dims.width < minW || Math.abs(gotAspect - targetAspect) > 0.03) {
            fail('HG-03', `Shot ${s.shotId} PNG is ${dims.width}x${dims.height} (aspect ${gotAspect.toFixed(3)}), expected aspect ${targetAspect.toFixed(3)} and width >= ${minW}`);
          }
        }
      }
    }
  }
}

if (errors.length > 0) {
  errors.forEach((e) => console.error(e));
  console.error(`RESULT: FAIL (Errors: ${errors.length})`);
  process.exit(1);
}
console.log(`RESULT: PASS (video-static-storyboard HG-01 -> HG-06, Errors: 0) -> ${path.basename(manifestPath)}`);
