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
if (!manifestPath) {
  console.error('Usage: node verify_static_storyboard.mjs --manifest <storyboard.manifest.json> [--check-files]');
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

    // HG-04 & HG-05: Act HTML emoji scan + board PNG + review MD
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
console.log(`RESULT: PASS (video-static-storyboard HG-01 -> HG-05, Errors: 0) -> ${path.basename(manifestPath)}`);
