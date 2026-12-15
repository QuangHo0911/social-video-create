#!/usr/bin/env node
/**
 * Hard Gate Validator for video-bodi-voice-score (Input Gate + HG-01 -> HG-06)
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

function checkGeminiWhoami() {
  const cli = fs.existsSync('/Users/apple/.local/bin/gemini-api') ? '/Users/apple/.local/bin/gemini-api' : 'gemini-api';
  try {
    const out = execFileSync(cli, ['whoami'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    return { ok: true, out: out.trim() };
  } catch (e) {
    return { ok: false, out: String(e.stderr || e.message) };
  }
}

function measureLufs(wavPath) {
  const res = spawnSync('ffmpeg', ['-i', wavPath, '-af', 'ebur128', '-f', 'null', '-'], {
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
  const scriptPath = getArg('--script');
  const errs = [];
  if (!scriptPath || !fs.existsSync(scriptPath)) errs.push(`Missing --script: ${scriptPath}`);
  const who = checkGeminiWhoami();
  if (!who.ok) errs.push(`gemini-api not authenticated (${who.out})`);
  if (errs.length) {
    console.error('[FAIL INPUT GATE]', errs.join(' | '));
    process.exit(1);
  }
  console.log(`[PASS INPUT GATE] script=${path.basename(scriptPath)} gemini-api=OK`);
  process.exit(0);
}

const manifestPath = getArg('--manifest');
const checkFiles = hasFlag('--check-files');
if (!manifestPath) {
  console.error('Usage: node verify_bodi_audio.mjs --manifest <audio.manifest.json> [--check-files]');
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

    // HG-01: Contract + Gemini TTS Bodi standard
    if (meta.contractName !== 'bodi-audio-contract' || meta.contractVersion !== '1.0.0') {
      fail('HG-01', 'meta.contractName must be "bodi-audio-contract" v1.0.0');
    }
    if (meta.provider !== 'gemini-api-tts') {
      fail('HG-01', `meta.provider must be "gemini-api-tts" (got ${meta.provider})`);
    }
    if (meta.voice !== 'Bodi' && !meta.voiceOverrideApproved) {
      fail('HG-01', `meta.voice must be "Bodi" unless voiceOverrideApproved=true (got ${meta.voice})`);
    }

    // HG-02: Clip cache WAVs
    const clips = Array.isArray(data.clips) ? data.clips : [];
    if (clips.length < 1) fail('HG-02', 'clips[] must be non-empty');
    for (const c of clips) {
      if (!c.shotId || !c.rawWavPath) {
        fail('HG-02', `Clip entry missing shotId/rawWavPath: ${JSON.stringify(c)}`);
        continue;
      }
      if (checkFiles) {
        const abs = resolveP(c.rawWavPath);
        if (!fs.existsSync(abs)) fail('HG-02', `Missing cached WAV: ${abs}`);
        else if (fs.statSync(abs).size < 12000) fail('HG-02', `Cached WAV too small (<12KB): ${abs}`);
      }
    }

    // HG-03 & HG-04: Timing monotonic + master files exist
    const art = data.artifacts || {};
    const wavAbs = art.masterWavPath ? resolveP(art.masterWavPath) : null;
    const mp3Abs = art.voCheckMp3Path ? resolveP(art.voCheckMp3Path) : null;
    const timAbs = art.timingJsonPath ? resolveP(art.timingJsonPath) : null;

    if (!wavAbs || !mp3Abs || !timAbs) fail('HG-04', 'artifacts missing masterWavPath, voCheckMp3Path, or timingJsonPath');
    if (checkFiles) {
      if (wavAbs && !fs.existsSync(wavAbs)) fail('HG-04', `Missing master WAV: ${wavAbs}`);
      if (mp3Abs && !fs.existsSync(mp3Abs)) fail('HG-04', `Missing VO check MP3: ${mp3Abs}`);
      if (timAbs && !fs.existsSync(timAbs)) fail('HG-03', `Missing timing JSON: ${timAbs}`);
      if (timAbs && fs.existsSync(timAbs)) {
        const tim = JSON.parse(fs.readFileSync(timAbs, 'utf8'));
        if (typeof tim.duration !== 'number' || tim.duration <= 1.0) {
          fail('HG-03', `Invalid timing duration: ${tim.duration}`);
        }
        let prevEnd = 0;
        for (const c of clips) {
          const ent = tim[c.shotId] || (tim.shots && tim.shots[c.shotId]);
          if (!ent || typeof ent.start !== 'number' || typeof ent.end !== 'number') {
            fail('HG-03', `Timing missing start/end for ${c.shotId}`);
            continue;
          }
          if (ent.start < prevEnd - 0.005 || ent.end <= ent.start) {
            fail('HG-03', `Non-monotonic timing at ${c.shotId}: start=${ent.start} end=${ent.end} prevEnd=${prevEnd}`);
          }
          prevEnd = ent.end;
        }
      }

      // HG-05: Real ebur128 LUFS check on master WAV
      if (wavAbs && fs.existsSync(wavAbs)) {
        const lufs = measureLufs(wavAbs);
        if (lufs === null || Math.abs(lufs - (-16.0)) > 1.2) {
          fail('HG-05', `Master WAV loudness out of broadcast range (-16.0 ± 1.2 LUFS): measured=${lufs}`);
        }
      }
    }

    // HG-06: Mandatory listening audit flag
    if (!data.listeningAudit || data.listeningAudit.listeningAuditPassed !== true) {
      fail('HG-06', 'listeningAudit.listeningAuditPassed must be true after inspecting vo-check.mp3 via read_file');
    }
  }
}

if (errors.length > 0) {
  errors.forEach((e) => console.error(e));
  console.error(`RESULT: FAIL (Errors: ${errors.length})`);
  process.exit(1);
}
console.log(`RESULT: PASS (video-bodi-voice-score HG-01 -> HG-06, Errors: 0) -> ${path.basename(manifestPath)}`);
