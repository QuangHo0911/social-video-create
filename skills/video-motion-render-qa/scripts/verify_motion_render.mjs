#!/usr/bin/env node
/**
 * Hard Gate Validator for video-motion-render-qa (Input Gate + HG-01 -> HG-06)
 */
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';

const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
};
const hasFlag = (flag) => args.includes(flag);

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

function probeMp4(mp4Path) {
  const raw = execFileSync('ffprobe', [
    '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', mp4Path
  ], { encoding: 'utf8' });
  return JSON.parse(raw);
}

function checkDecodeZeroErrors(mp4Path) {
  const res = spawnSync('ffmpeg', ['-v', 'error', '-i', mp4Path, '-f', 'null', '-'], {
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe']
  });
  return res.status === 0 && (res.stderr || '').trim().length === 0;
}

function measureLufs(mp4Path) {
  const res = spawnSync('ffmpeg', ['-i', mp4Path, '-af', 'ebur128', '-f', 'null', '-'], {
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe']
  });
  const text = `${res.stdout || ''}\n${res.stderr || ''}`;
  const sum = text.match(/Integrated loudness:[\s\S]*?I:\s*(-?\d+(?:\.\d+)?)\s*LUFS/);
  if (sum) return parseFloat(sum[1]);
  const all = Array.from(text.matchAll(/I:\s*(-?\d+(?:\.\d+)?)\s*LUFS/g));
  return all.length ? parseFloat(all[all.length - 1][1]) : null;
}

if (hasFlag('--check-input')) {
  const htmlPath = getArg('--html');
  const audioPath = getArg('--audio');
  const timingPath = getArg('--timing');
  const enforceDsFlag = hasFlag('--enforce-ds');
  const errs = [];
  if (!htmlPath || !fs.existsSync(htmlPath)) errs.push(`Missing --html: ${htmlPath}`);
  else {
    const htmlAbs = path.resolve(htmlPath);
    const html = fs.readFileSync(htmlAbs, 'utf8');
    if (!html.includes('__seekToTime')) errs.push('HTML missing deterministic window.__seekToTime hook');
    if (!html.includes('__setTiming')) errs.push('HTML missing window.__setTiming hook');
    const em = html.match(RAW_EMOJI_RE);
    if (em) errs.push(`Raw Unicode emoji "${em[0]}" detected in HTML (/product-designer Rule 3)`);
    if (shouldEnforceDs(path.dirname(htmlAbs), {}, enforceDsFlag)) {
      for (const issue of checkHtmlDesignSystem(htmlAbs)) {
        errs.push(`DS v1.2.0 violation in ${path.basename(htmlAbs)}: ${issue}`);
      }
    }
  }
  if (!audioPath || !fs.existsSync(audioPath)) errs.push(`Missing --audio: ${audioPath}`);
  if (!timingPath || !fs.existsSync(timingPath)) errs.push(`Missing --timing: ${timingPath}`);
  if (errs.length) {
    console.error('[FAIL INPUT GATE]', errs.join(' | '));
    process.exit(1);
  }
  console.log(`[PASS INPUT GATE] html=${path.basename(htmlPath)} deterministic=OK`);
  process.exit(0);
}

const manifestPath = getArg('--manifest');
const checkFiles = hasFlag('--check-files');
const enforceDsFlag = hasFlag('--enforce-ds');
if (!manifestPath) {
  console.error('Usage: node verify_motion_render.mjs --manifest <render.manifest.json> [--check-files] [--enforce-ds]');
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
    const resolveP = (p) => (path.isAbsolute(p) ? p : path.resolve(baseDir, p));
    const meta = data.meta || {};
    const src = data.sources || {};

    // HG-01: Contract + deterministic HTML + 0 emoji
    if (meta.contractName !== 'motion-render-contract' || meta.contractVersion !== '1.0.0') {
      fail('HG-01', 'meta.contractName must be "motion-render-contract" v1.0.0');
    }
    if (meta.productDesignerActivated !== true) {
      fail('HG-01', 'meta.productDesignerActivated must be true');
    }
    if (!src.htmlPath || !src.timingJsonPath) fail('HG-01', 'sources.htmlPath and sources.timingJsonPath required');

    let origDur = null;
    const enforceDs = shouldEnforceDs(baseDir, meta, enforceDsFlag);
    if (checkFiles && src.htmlPath) {
      const htmlAbs = resolveP(src.htmlPath);
      if (!fs.existsSync(htmlAbs)) fail('HG-01', `Missing HTML: ${htmlAbs}`);
      else {
        const html = fs.readFileSync(htmlAbs, 'utf8');
        if (!html.includes('__seekToTime')) fail('HG-01', 'HTML missing window.__seekToTime');
        const em = html.match(RAW_EMOJI_RE);
        if (em) fail('HG-01', `Raw Unicode emoji "${em[0]}" in HTML`);
        if (enforceDs) {
          for (const issue of checkHtmlDesignSystem(htmlAbs)) {
            fail('HG-07', `${path.basename(htmlAbs)}: ${issue}`);
          }
        }
      }
    }
    if (checkFiles && src.timingJsonPath) {
      const timAbs = resolveP(src.timingJsonPath);
      if (fs.existsSync(timAbs)) {
        origDur = JSON.parse(fs.readFileSync(timAbs, 'utf8')).duration;
      }
    }

    // HG-02, HG-03, HG-04, HG-05: Outputs audit
    const outputs = Array.isArray(data.outputs) ? data.outputs : [];
    if (outputs.length < 1) fail('HG-02', 'outputs[] must contain at least one MP4 variant');

    for (const o of outputs) {
      if (!o.variantId || !o.mp4Path || !o.contactSheetPath) {
        fail('HG-02', `Output variant missing fields: ${JSON.stringify(o)}`);
        continue;
      }
      const speed = typeof o.speed === 'number' ? o.speed : 1.0;
      if (speed < 0.25 || speed > 4.0) fail('HG-03', `Variant ${o.variantId} speed out of range: ${speed}`);

      if (checkFiles) {
        const mp4Abs = resolveP(o.mp4Path);
        const csAbs = resolveP(o.contactSheetPath);
        if (!fs.existsSync(mp4Abs)) {
          fail('HG-02', `MP4 missing: ${mp4Abs}`);
          continue;
        }
        if (!checkDecodeZeroErrors(mp4Abs)) {
          fail('HG-02', `ffmpeg -v error reported decode errors on ${mp4Abs}`);
        }
        const info = probeMp4(mp4Abs);
        const vStream = (info.streams || []).find((s) => s.codec_type === 'video');
        const aStream = (info.streams || []).find((s) => s.codec_type === 'audio');
        if (!vStream || vStream.codec_name !== 'h264') fail('HG-03', `${o.variantId} video codec must be h264`);
        if (!aStream || aStream.codec_name !== 'aac') fail('HG-03', `${o.variantId} audio codec must be aac`);
        if (vStream && (vStream.width !== meta.width || vStream.height !== meta.height)) {
          fail('HG-03', `${o.variantId} dimensions ${vStream.width}x${vStream.height} != expected ${meta.width}x${meta.height}`);
        }
        const durMp4 = parseFloat(info.format?.duration || '0');
        if (origDur) {
          const expectedDur = origDur / speed;
          if (Math.abs(durMp4 - expectedDur) > 0.35) {
            fail('HG-03', `${o.variantId} duration ${durMp4.toFixed(2)}s mismatches expected ${expectedDur.toFixed(2)}s (speed=${speed})`);
          }
        }
        const lufs = measureLufs(mp4Abs);
        if (lufs === null || Math.abs(lufs - (-16.0)) > 1.2) {
          fail('HG-04', `${o.variantId} loudness out of broadcast range (-16.0 ± 1.2 LUFS): measured=${lufs}`);
        }
        if (!fs.existsSync(csAbs)) fail('HG-05', `Contact sheet missing: ${csAbs}`);
      }
    }

    // HG-05: Spot-checks & HG-06: Pixel QA flag
    const qa = data.qaEvidence || {};
    const spots = Array.isArray(qa.spotCheckPaths) ? qa.spotCheckPaths : [];
    if (spots.length < 3) fail('HG-05', `qaEvidence.spotCheckPaths requires >= 3 full-res spot-check PNGs (got ${spots.length})`);
    if (checkFiles) {
      for (const sp of spots) {
        const abs = resolveP(sp);
        if (!fs.existsSync(abs)) fail('HG-05', `Spot-check PNG missing: ${abs}`);
      }
    }
    if (qa.pixelQaPassed !== true) {
      fail('HG-06', 'qaEvidence.pixelQaPassed must be true after inspecting contact sheet + full-res spot-checks via read_file');
    }
  }
}

if (errors.length > 0) {
  errors.forEach((e) => console.error(e));
  console.error(`RESULT: FAIL (Errors: ${errors.length})`);
  process.exit(1);
}
console.log(`RESULT: PASS (video-motion-render-qa HG-01 -> HG-07, Errors: 0) -> ${path.basename(manifestPath)}`);
