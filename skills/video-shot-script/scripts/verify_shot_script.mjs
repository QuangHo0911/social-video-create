#!/usr/bin/env node
/**
 * Hard Gate Validator for video-shot-script (Input Gate + HG-01 -> HG-05)
 */
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
};
const hasFlag = (flag) => args.includes(flag);

const ALLOWED_ASPECTS = new Set(['16:9', '9:16', '1:1']);
const ALLOWED_LANGS = new Set(['vi_en_bilingual', 'vi_only', 'en_only']);
const ALLOWED_CUES = new Set([
  'tension_pulse', 'steady_groove', 'silence_drop', 'warm_reveal',
  'empathy_stillness', 'clean_resolve', 'contrast_cut'
]);
const BARE_ACRONYM_RE = /\b(AI|QC|SLA|UI|UX|API|KPI|OKR)\b/;
const PLACEHOLDER_RE = /\b(TBD|TODO|FIXME|LOREM IPSUM|\[figure\]|\[placeholder\])\b/i;

if (hasFlag('--check-input')) {
  const slug = getArg('--slug');
  const aspect = getArg('--aspect');
  const language = getArg('--language');
  const formula = getArg('--formula');
  const errs = [];
  if (!slug || !/^[a-z0-9][a-z0-9_-]{1,63}$/.test(slug)) errs.push('Invalid or missing --slug (use kebab-case/snake_case)');
  if (!aspect || !ALLOWED_ASPECTS.has(aspect)) errs.push(`Invalid --aspect (${aspect}); allowed: 16:9, 9:16, 1:1`);
  if (!language || !ALLOWED_LANGS.has(language)) errs.push(`Invalid --language (${language}); allowed: vi_en_bilingual, vi_only, en_only`);
  if (!formula || formula.trim().length < 2) errs.push('Missing --formula from /share-your-thought (e.g. CAR, SCQA, ABT, PAS)');
  if (errs.length) {
    console.error('[FAIL INPUT GATE]', errs.join(' | '));
    process.exit(1);
  }
  console.log(`[PASS INPUT GATE] slug=${slug} aspect=${aspect} language=${language} formula=${formula}`);
  process.exit(0);
}

const manifestPath = getArg('--manifest');
const markdownPath = getArg('--markdown');
if (!manifestPath || !markdownPath) {
  console.error('Usage: node verify_shot_script.mjs --manifest <story-script.json> --markdown <story-script.md>');
  process.exit(1);
}

const errors = [];
const fail = (gate, msg) => errors.push(`[FAIL ${gate}] ${msg}`);

if (!fs.existsSync(manifestPath)) fail('HG-01', `Manifest not found: ${manifestPath}`);
if (!fs.existsSync(markdownPath)) fail('HG-01', `Markdown not found: ${markdownPath}`);

if (errors.length === 0) {
  let data;
  try {
    data = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  } catch (e) {
    fail('HG-01', `Invalid JSON: ${e.message}`);
  }
  const md = fs.readFileSync(markdownPath, 'utf8');

  if (data) {
    // HG-01: Header & no placeholders
    const meta = data.meta || {};
    if (meta.contractName !== 'shot-script-contract' || meta.contractVersion !== '1.0.0') {
      fail('HG-01', 'meta.contractName must be "shot-script-contract" and contractVersion "1.0.0"');
    }
    if (!meta.slug || !ALLOWED_ASPECTS.has(meta.aspectRatio) || !ALLOWED_LANGS.has(meta.languageMode)) {
      fail('HG-01', 'meta missing valid slug, aspectRatio, or languageMode');
    }
    if (meta.targetVoice !== 'Đức Trí' && !meta.voiceOverrideApproved) {
      fail('HG-01', 'meta.targetVoice must be "Đức Trí" (unless voiceOverrideApproved=true)');
    }
    if (PLACEHOLDER_RE.test(JSON.stringify(data)) || PLACEHOLDER_RE.test(md)) {
      fail('HG-01', 'Placeholder text (TBD/TODO/[figure]) detected in script or markdown');
    }

    // HG-02: Acts & Shots integrity
    const acts = Array.isArray(data.acts) ? data.acts : [];
    const shots = Array.isArray(data.shots) ? data.shots : [];
    if (acts.length < 1 || shots.length < 2) {
      fail('HG-02', `Expected >=1 act and >=2 shots (got acts=${acts.length}, shots=${shots.length})`);
    }
    const actIds = new Set(acts.map((a) => a.actId));
    const seenShotIds = new Set();
    for (const s of shots) {
      if (!s.shotId || seenShotIds.has(s.shotId)) fail('HG-02', `Missing or duplicate shotId: ${s.shotId}`);
      seenShotIds.add(s.shotId);
      if (!actIds.has(s.actId)) fail('HG-02', `Shot ${s.shotId} references unknown actId=${s.actId}`);
    }

    // HG-03: Challenge-Action Logic Audit & zero fabrication
    const la = data.logicAudit || {};
    if (la.challengeActionAligned !== true) fail('HG-03', 'logicAudit.challengeActionAligned must be true');
    if (typeof la.fabricatedDataCount !== 'number' || la.fabricatedDataCount !== 0) {
      fail('HG-03', 'logicAudit.fabricatedDataCount must be 0');
    }

    // HG-04: Dual displayText vs VieNeu-TTS Đức Trí ttsText + ttsStyle + acronym check
    const isBilingual = meta.languageMode === 'vi_en_bilingual';
    for (const s of shots) {
      if (!s.displayText || !s.ttsText || !s.ttsStyle) {
        fail('HG-04', `Shot ${s.shotId} missing displayText, ttsText, or ttsStyle`);
      }
      if (!ALLOWED_CUES.has(s.audioCue)) {
        fail('HG-04', `Shot ${s.shotId} has invalid audioCue=${s.audioCue}`);
      }
      if (isBilingual && s.ttsText && BARE_ACRONYM_RE.test(s.ttsText)) {
        const m = s.ttsText.match(BARE_ACRONYM_RE);
        fail('HG-04', `Shot ${s.shotId} has un-dotted acronym "${m[0]}" in ttsText — use dotted form (e.g. A.I., Q.C., S.L.A.) for VieNeu-TTS Đức Trí`);
      }
      if (isBilingual && s.ttsText && /\d+%/.test(s.ttsText)) {
        fail('HG-04', `Shot ${s.shotId} uses raw "%" in Vietnamese ttsText — spell out "phần trăm"`);
      }
    }

    // HG-05: Dynamic contrast cue + Markdown coverage
    const hasContrast = shots.some((s) => s.audioCue === 'silence_drop' || s.audioCue === 'contrast_cut');
    if (!hasContrast) {
      fail('HG-05', 'Script must include at least one "silence_drop" or "contrast_cut" shot for rhythmic contrast');
    }
    for (const s of shots) {
      if (!md.includes(s.shotId)) {
        fail('HG-05', `Markdown file does not reference shotId=${s.shotId}`);
      }
    }
  }
}

if (errors.length > 0) {
  errors.forEach((e) => console.error(e));
  console.error(`RESULT: FAIL (Errors: ${errors.length})`);
  process.exit(1);
}
console.log(`RESULT: PASS (video-shot-script HG-01 -> HG-05, Errors: 0) -> ${path.basename(manifestPath)}`);
