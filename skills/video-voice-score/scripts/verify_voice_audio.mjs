#!/usr/bin/env node
/**
 * Hard Gate Validator for video-voice-score (Input Gate + HG-01 -> HG-06)
 * Default engine: VieNeu-TTS v3 Turbo (local ONNX CPU), default voice: "Đức Trí"
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const DEFAULT_VIENEU_PYTHON = '/Users/apple/.local/share/vieneu-tts-venv/bin/python';
const DEFAULT_VOICE = 'Đức Trí';
const DEFAULT_PROVIDER = 'vieneu-tts';

const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
};
const hasFlag = (flag) => args.includes(flag);

function resolveVieneuPython() {
  const cands = [
    process.env.VIENEU_PYTHON,
    DEFAULT_VIENEU_PYTHON,
    'python3',
  ].filter(Boolean);
  for (const py of cands) {
    if (py.includes('/') && !fs.existsSync(py)) continue;
    const res = spawnSync(py, ['-c', 'import vieneu; print(getattr(vieneu, "__file__", "ok"))'], {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'pipe'],
    });
    if (res.status === 0) return { ok: true, python: py, out: (res.stdout || '').trim() };
  }
  return {
    ok: false,
    python: null,
    out: `vieneu not importable. Checked VIENEU_PYTHON, ${DEFAULT_VIENEU_PYTHON}, python3`,
  };
}

function measureLufs(wavPath) {
  const res = spawnSync('ffmpeg', ['-i', wavPath, '-af', 'ebur128', '-f', 'null', '-'], {
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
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
  const rt = resolveVieneuPython();
  if (!rt.ok) errs.push(rt.out);
  if (errs.length) {
    console.error('[FAIL INPUT GATE]', errs.join(' | '));
    process.exit(1);
  }
  console.log(`[PASS INPUT GATE] script=${path.basename(scriptPath)} vieneu-python=${rt.python}`);
  process.exit(0);
}

const manifestPath = getArg('--manifest');
const checkFiles = hasFlag('--check-files');
if (!manifestPath) {
  console.error('Usage: node verify_voice_audio.mjs --manifest <audio.manifest.json> [--check-files]');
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

    // HG-01: Contract + VieNeu-TTS Đức Trí standard
    if (meta.contractName !== 'voice-audio-contract' || meta.contractVersion !== '1.0.0') {
      fail('HG-01', 'meta.contractName must be "voice-audio-contract" v1.0.0');
    }
    if (meta.provider !== DEFAULT_PROVIDER && !meta.voiceOverrideApproved) {
      fail('HG-01', `meta.provider must be "${DEFAULT_PROVIDER}" unless voiceOverrideApproved=true (got ${meta.provider})`);
    }
    if (meta.voice !== DEFAULT_VOICE && !meta.voiceOverrideApproved) {
      fail('HG-01', `meta.voice must be "${DEFAULT_VOICE}" unless voiceOverrideApproved=true (got ${meta.voice})`);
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
console.log(`RESULT: PASS (video-voice-score HG-01 -> HG-06, Errors: 0) -> ${path.basename(manifestPath)}`);
