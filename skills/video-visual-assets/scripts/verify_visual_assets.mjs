#!/usr/bin/env node
/**
 * Hard Gate Validator for video-visual-assets (Input Gate + HG-01 -> HG-06)
 */
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
};
const hasFlag = (flag) => args.includes(flag);

const HEX_RE = /^#[0-9a-fA-F]{6}$/;
const ALLOWED_TYPES = new Set(['photo', 'cutout_png', 'live_ui_capture', 'svg_icon']);
const FORBIDDEN_FONT_RE = /(Be[\s+_-]*Vietnam[\s+_-]*Pro|JetBrains[\s+_-]*Mono|\bLora\b|\bRoboto\b)/i;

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

function checkPngHasAlpha(filePath) {
  const buf = fs.readFileSync(filePath);
  if (buf.length < 26) return false;
  // PNG signature: 89 50 4E 47 0D 0A 1A 0A
  if (buf[0] !== 0x89 || buf[1] !== 0x50 || buf[2] !== 0x4e || buf[3] !== 0x47) return false;
  // IHDR color type at byte offset 25: 4 = Grayscale+Alpha, 6 = RGBA
  const colorType = buf[25];
  return colorType === 4 || colorType === 6;
}

if (hasFlag('--check-input')) {
  const scriptPath = getArg('--script');
  const scope = getArg('--scope') || 'act1';
  const errs = [];
  if (!scriptPath || !fs.existsSync(scriptPath)) errs.push(`Missing --script file: ${scriptPath}`);
  if (!['act1', 'full'].includes(scope)) errs.push(`Invalid --scope=${scope}; allowed: act1, full`);
  if (errs.length) {
    console.error('[FAIL INPUT GATE]', errs.join(' | '));
    process.exit(1);
  }
  console.log(`[PASS INPUT GATE] script=${path.basename(scriptPath)} scope=${scope}`);
  process.exit(0);
}

const manifestPath = getArg('--manifest');
const checkFiles = hasFlag('--check-files');
if (!manifestPath) {
  console.error('Usage: node verify_visual_assets.mjs --manifest <visual-assets.manifest.json> [--check-files]');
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
    // HG-01
    const meta = data.meta || {};
    if (meta.contractName !== 'visual-assets-contract' || meta.contractVersion !== '1.0.0') {
      fail('HG-01', 'meta.contractName must be "visual-assets-contract" and contractVersion "1.0.0"');
    }
    if (!meta.slug || !meta.scope) fail('HG-01', 'meta.slug and meta.scope are required');

    // HG-02: Design tokens (DS v1.2.0 Inter + #faf7f2 + #000080 enforced for new projects; fontMono optional in shared_ds)
    const dt = data.designTokens || {};
    const dsCfg = findDsConfig(baseDir);
    const mode = dt.brandOverrideMode || meta.brandOverrideMode || (dsCfg && dsCfg.brandOverrideMode) || '';
    const reason = (dt.brandOverrideReason || meta.brandOverrideReason || (dsCfg && dsCfg.brandOverrideReason) || '').trim();
    const isOverride = mode === 'respect_live_ref' && reason.length > 0;
    const enforceDs = !isOverride && Boolean(dt.dsVersion || meta.dsVersion || mode === 'shared_ds' || dsCfg);

    const pal = dt.paletteHex || {};
    const hexVals = Object.values(pal).filter((v) => typeof v === 'string' && HEX_RE.test(v));
    if (hexVals.length < 4) fail('HG-02', `designTokens.paletteHex needs >= 4 valid #RRGGBB values (got ${hexVals.length})`);
    if (enforceDs) {
      const lowerHex = new Set(hexVals.map((v) => v.toLowerCase()));
      if (!lowerHex.has('#faf7f2')) fail('HG-02', 'DS v1.2.0 requires #faf7f2 canvas in designTokens.paletteHex');
      if (!lowerHex.has('#000080')) fail('HG-02', 'DS v1.2.0 requires #000080 Navy accent in designTokens.paletteHex');
      if (!dt.fontSans || !/\binter\b/i.test(dt.fontSans)) {
        fail('HG-02', `DS v1.2.0 requires Inter in designTokens.fontSans (got "${dt.fontSans || ''}")`);
      }
      if (dt.fontSans && FORBIDDEN_FONT_RE.test(dt.fontSans)) {
        fail('HG-02', `DS v1.2.0 forbids "${dt.fontSans}" in designTokens.fontSans without explicit Brand/UI Ref Override`);
      }
      if (dt.fontMono && dt.fontMono !== 'none' && FORBIDDEN_FONT_RE.test(dt.fontMono)) {
        fail('HG-02', `DS v1.2.0 forbids "${dt.fontMono}" in designTokens.fontMono without explicit Brand/UI Ref Override`);
      }
    } else if (!dt.fontSans || !dt.fontMono) {
      fail('HG-02', 'designTokens.fontSans and fontMono are required');
    }

    // HG-03, HG-04, HG-05: Assets audit
    const assets = Array.isArray(data.assets) ? data.assets : [];
    if (assets.length < 1) fail('HG-03', 'assets[] must contain at least 1 asset');

    const coveredShots = new Set();
    for (const a of assets) {
      if (!a.assetId || !ALLOWED_TYPES.has(a.type)) {
        fail('HG-03', `Invalid assetId or type: ${JSON.stringify(a)}`);
        continue;
      }
      if (Array.isArray(a.usedInShots)) a.usedInShots.forEach((s) => coveredShots.add(s));
      if (a.type === 'svg_icon') continue;

      if (!a.path) {
        fail('HG-03', `Asset ${a.assetId} missing path`);
        continue;
      }
      const absPath = path.isAbsolute(a.path) ? a.path : path.resolve(baseDir, a.path);
      if (checkFiles) {
        if (!fs.existsSync(absPath)) {
          fail('HG-03', `Asset file missing on disk: ${absPath}`);
          continue;
        }
        const st = fs.statSync(absPath);
        if (st.size < 4096) fail('HG-03', `Asset file suspiciously small (${st.size} bytes): ${absPath}`);

        if (a.type === 'cutout_png' && !checkPngHasAlpha(absPath)) {
          fail('HG-04', `Cutout ${a.assetId} is NOT an RGBA/alpha PNG — run scripts/cutout_alpha_clean.py: ${absPath}`);
        }
      }
      if (a.type === 'live_ui_capture') {
        if (typeof a.cssRuleCount !== 'number' || a.cssRuleCount <= 10) {
          fail('HG-05', `live_ui_capture ${a.assetId} must record cssRuleCount > 10 (got ${a.cssRuleCount})`);
        }
      }
    }

    // HG-06: Script shot coverage
    if (meta.scriptManifestPath) {
      const sp = path.isAbsolute(meta.scriptManifestPath)
        ? meta.scriptManifestPath
        : path.resolve(baseDir, meta.scriptManifestPath);
      if (fs.existsSync(sp)) {
        const scriptData = JSON.parse(fs.readFileSync(sp, 'utf8'));
        const reqShots = (scriptData.shots || []).filter((s) => meta.scope === 'full' || s.actId === 'act1');
        for (const s of reqShots) {
          if (!coveredShots.has(s.shotId)) {
            fail('HG-06', `Shot ${s.shotId} in scope="${meta.scope}" has no assigned visual asset in assets[].usedInShots`);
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
console.log(`RESULT: PASS (video-visual-assets HG-01 -> HG-06, Errors: 0) -> ${path.basename(manifestPath)}`);
