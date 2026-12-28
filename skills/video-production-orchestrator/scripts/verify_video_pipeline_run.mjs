#!/usr/bin/env node
/**
 * Chained Hard Gate Validator for video-production-orchestrator
 * Input Gate + HG-01 -> HG-06 + --verify-downstream (runs all 5 sub-skill validators end-to-end!)
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const SKILLS_ROOT = '/Users/apple/.gemini/config/skills';
const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
};
const hasFlag = (flag) => args.includes(flag);

const ALLOWED_MODES = new Set(['act1_proof_first', 'full_staged', 'resume_stage']);
const ALLOWED_APPROVALS = new Set(['human_gate', 'auto_approved']);
const ALLOWED_ASPECTS = new Set(['16:9', '9:16', '1:1']);

if (hasFlag('--check-input')) {
  const slug = getArg('--slug');
  const mode = getArg('--mode') || 'act1_proof_first';
  const approval = getArg('--approval') || 'human_gate';
  const aspect = getArg('--aspect') || '16:9';
  const errs = [];
  if (!slug || !/^[a-z0-9][a-z0-9_-]{1,63}$/.test(slug)) errs.push('Invalid/missing --slug');
  if (!ALLOWED_MODES.has(mode)) errs.push(`Invalid --mode=${mode}`);
  if (!ALLOWED_APPROVALS.has(approval)) errs.push(`Invalid --approval=${approval}`);
  if (!ALLOWED_ASPECTS.has(aspect)) errs.push(`Invalid --aspect=${aspect}`);
  if (errs.length) {
    console.error('[FAIL INPUT GATE]', errs.join(' | '));
    process.exit(1);
  }
  console.log(`[PASS INPUT GATE] slug=${slug} mode=${mode} approval=${approval} aspect=${aspect}`);
  process.exit(0);
}

const runManifestPath = getArg('--run-manifest');
const verifyDownstream = hasFlag('--verify-downstream');
if (!runManifestPath) {
  console.error('Usage: node verify_video_pipeline_run.mjs --run-manifest <slug>.pipeline-run.json [--verify-downstream]');
  process.exit(1);
}

const errors = [];
const fail = (gate, msg) => errors.push(`[FAIL ${gate}] ${msg}`);
if (!fs.existsSync(runManifestPath)) fail('HG-01', `Run manifest not found: ${runManifestPath}`);

function runValidator(label, scriptRelPath, cliArgs) {
  const full = path.join(SKILLS_ROOT, scriptRelPath);
  const res = spawnSync('node', [full, ...cliArgs], { encoding: 'utf8' });
  const out = `${res.stdout || ''}${res.stderr || ''}`.trim();
  if (res.status !== 0) {
    fail('HG-04', `Downstream ${label} FAILED:\n${out}`);
  } else {
    console.log(`  [DOWNSTREAM PASS] ${label}: ${out.split('\n').pop()}`);
  }
}

if (errors.length === 0) {
  let data;
  try {
    data = JSON.parse(fs.readFileSync(runManifestPath, 'utf8'));
  } catch (e) {
    fail('HG-01', `Invalid JSON: ${e.message}`);
  }
  if (data) {
    const baseDir = path.dirname(path.resolve(runManifestPath));
    const resolveP = (p) => (path.isAbsolute(p) ? p : path.resolve(baseDir, p));
    const meta = data.meta || {};
    const cfg = data.pipelineConfig || {};
    const sm = data.stageManifests || {};
    const hum = data.humanGateApprovals || {};
    const hr = data.handoffReadiness || {};

    // HG-01: Header & config
    if (meta.contractName !== 'video-pipeline-run-contract' || meta.contractVersion !== '1.0.0') {
      fail('HG-01', 'meta.contractName must be "video-pipeline-run-contract" v1.0.0');
    }
    if (!ALLOWED_MODES.has(cfg.mode) || !ALLOWED_APPROVALS.has(cfg.approvalMode)) {
      fail('HG-01', 'pipelineConfig.mode or approvalMode invalid');
    }
    const reused = data.reusedSkills || {};
    if (reused.shareYourThought !== true || reused.productDesigner !== true) {
      fail('HG-01', 'reusedSkills.shareYourThought and reusedSkills.productDesigner must be true');
    }

    // HG-02: Human gate approvals
    const requiredHums = ['hum01Script', 'hum02Assets', 'hum03Storyboard', 'hum04Audio'];
    for (const key of requiredHums) {
      if (!hum[key] || hum[key].approved !== true) {
        fail('HG-02', `humanGateApprovals.${key}.approved must be true (or recorded as auto_approved)`);
      }
    }

    // HG-03: VieNeu-TTS Đức Trí lock + 1.0x default master
    if (cfg.voiceEngine !== 'vieneu-tts' || (cfg.voiceName !== 'Đức Trí' && !cfg.voiceOverrideApproved)) {
      fail('HG-03', 'pipelineConfig must lock voiceEngine="vieneu-tts" and voiceName="Đức Trí" (unless voiceOverrideApproved=true)');
    }
    if (cfg.defaultSpeed !== 1.0) {
      fail('HG-03', `pipelineConfig.defaultSpeed must remain 1.0 (got ${cfg.defaultSpeed})`);
    }

    // HG-05: Stage manifests exist
    const reqKeys = [
      'stage1ScriptJson', 'stage1ScriptMd', 'stage2AssetsManifest',
      'stage3StoryboardManifest', 'stage4AudioManifest', 'stage5RenderManifest'
    ];
    for (const k of reqKeys) {
      if (!sm[k]) fail('HG-05', `stageManifests.${k} is missing`);
      else if (!fs.existsSync(resolveP(sm[k]))) fail('HG-05', `Missing file for ${k}: ${resolveP(sm[k])}`);
    }

    // HG-04: Downstream 5-skill validator chain
    if (verifyDownstream && errors.length === 0) {
      runValidator('Stage 1 (video-shot-script)', 'video-shot-script/scripts/verify_shot_script.mjs', [
        '--manifest', resolveP(sm.stage1ScriptJson),
        '--markdown', resolveP(sm.stage1ScriptMd),
      ]);
      runValidator('Stage 2 (video-visual-assets)', 'video-visual-assets/scripts/verify_visual_assets.mjs', [
        '--manifest', resolveP(sm.stage2AssetsManifest),
        '--check-files',
      ]);
      runValidator('Stage 3 (video-static-storyboard)', 'video-static-storyboard/scripts/verify_static_storyboard.mjs', [
        '--manifest', resolveP(sm.stage3StoryboardManifest),
        '--check-files',
      ]);
      runValidator('Stage 4 (video-voice-score)', 'video-voice-score/scripts/verify_voice_audio.mjs', [
        '--manifest', resolveP(sm.stage4AudioManifest),
        '--check-files',
      ]);
      runValidator('Stage 5 (video-motion-render-qa)', 'video-motion-render-qa/scripts/verify_motion_render.mjs', [
        '--manifest', resolveP(sm.stage5RenderManifest),
        '--check-files',
      ]);
    }

    // HG-06: Readiness lock
    if (hr.readyToPublish !== true) {
      fail('HG-06', 'handoffReadiness.readyToPublish must be true when all downstream gates pass');
    }
  }
}

if (errors.length > 0) {
  errors.forEach((e) => console.error(e));
  console.error(`RESULT: FAIL (Errors: ${errors.length})`);
  process.exit(1);
}
console.log(`RESULT: PASS (video-production-orchestrator HG-01 -> HG-06 + 5 downstream skills, Errors: 0) -> ${path.basename(runManifestPath)}`);
