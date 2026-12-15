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
  const errs = [];
  if (!htmlPath || !fs.existsSync(htmlPath)) errs.push(`Missing --html: ${htmlPath}`);
  else {
    const html = fs.readFileSync(htmlPath, 'utf8');
    if (!html.includes('__seekToTime')) errs.push('HTML missing deterministic window.__seekToTime hook');
    if (!html.includes('__setTiming')) errs.push('HTML missing window.__setTiming hook');
    const em = html.match(RAW_EMOJI_RE);
    if (em) errs.push(`Raw Unicode emoji "${em[0]}" detected in HTML (/product-designer Rule 3)`);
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
if (!manifestPath) {
  console.error('Usage: node verify_motion_render.mjs --manifest <render.manifest.json> [--check-files]');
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
    if (checkFiles && src.htmlPath) {
      const htmlAbs = resolveP(src.htmlPath);
      if (!fs.existsSync(htmlAbs)) fail('HG-01', `Missing HTML: ${htmlAbs}`);
      else {
        const html = fs.readFileSync(htmlAbs, 'utf8');
        if (!html.includes('__seekToTime')) fail('HG-01', 'HTML missing window.__seekToTime');
        const em = html.match(RAW_EMOJI_RE);
        if (em) fail('HG-01', `Raw Unicode emoji "${em[0]}" in HTML`);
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
console.log(`RESULT: PASS (video-motion-render-qa HG-01 -> HG-06, Errors: 0) -> ${path.basename(manifestPath)}`);
