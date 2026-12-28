#!/usr/bin/env node
/**
 * Hard Gate Validator: TTS-Text-Only On-Screen Main Copy (TT-01 -> TT-05)
 *
 * Enforces:
 *   "Trong video chỉ hiện text nội dung chính là nội dung mà giọng sẽ đọc (ttsText)."
 *
 * Zero external dependencies (Node.js 18+ ESM).
 *
 * Gates:
 *   TT-01: Every scene (data-shot-id) in HTML maps to a shot with non-empty ttsText in story-script.json.
 *   TT-02: Main text shown in each scene (.copy-slot / [data-tts-main] / .headline) matches shot.ttsText
 *          (--match exact: must equal ttsText verbatim; --match substring: every visible chunk must be a
 *          verbatim substring of ttsText, useful for word-by-word kinetic captions).
 *   TT-03: Zero extra unspoken text nodes allowed inside the gated scope:
 *          --scope main   (default): checks all visible text inside main text slots (.copy-slot, [data-tts-main],
 *                                    .headline, .eyebrow-tag, .sub-pill, .foot-note, .caption, .subtitle)
 *          --scope scene           : checks ALL visible text inside each .scene (including cards & SVG <text>)
 *   TT-04: Audits <script> blocks for hardcoded JS writes (.textContent / .innerText / .innerHTML) targeting
 *          main text element IDs/classes so unspoken copy cannot be injected dynamically at runtime.
 *   TT-05: (with --check-script) Verifies every shot.displayText in story-script.json matches shot.ttsText.
 *   TT-06: Bans em-dash character "—" (\u2014) in ALL displayed video text (static HTML scenes AND
 *          JS runtime string literals rendered into kinetic beats/captions).
 *
 * Usage:
 *   node scripts/verify_tts_text_only.mjs \
 *     --script projects/<slug>/docs/story-script.json \
 *     --html projects/<slug>/renders/act1-video.html \
 *     [--scope main|scene] \
 *     [--match exact|substring] \
 *     [--ignore-punct] \
 *     [--check-script] \
 *     [--allow-selector .some-class]
 *
 *   node scripts/verify_tts_text_only.mjs --self-test
 */

import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
};
const getArgsMulti = (flag) => {
  const out = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i] === flag && i + 1 < args.length) out.push(args[i + 1]);
  }
  return out;
};
const hasFlag = (flag) => args.includes(flag);

const MAIN_CLASSES = new Set([
  'copy-slot',
  'headline',
  'eyebrow-tag',
  'sub-pill',
  'foot-note',
  'caption',
  'subtitle',
  'tts-main',
]);

const VOID_TAGS = new Set([
  'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
  'link', 'meta', 'param', 'source', 'track', 'wbr',
]);

function decodeEntities(str) {
  return str
    .replace(/&nbsp;/gi, ' ')
    .replace(/&amp;/gi, '&')
    .replace(/&lt;/gi, '<')
    .replace(/&gt;/gi, '>')
    .replace(/&quot;/gi, '"')
    .replace(/&#39;|&apos;/gi, "'")
    .replace(/&#x([0-9a-f]+);/gi, (_, hex) => String.fromCodePoint(parseInt(hex, 16)))
    .replace(/&#(\d+);/g, (_, dec) => String.fromCodePoint(parseInt(dec, 10)));
}

function normalizeText(raw, { ignorePunct = false } = {}) {
  let s = decodeEntities(String(raw || '')).normalize('NFC');
  // Convert typographic whitespace to regular space
  s = s.replace(/[\u00A0\u2000-\u200B\u202F\u205F\u3000]+/g, ' ');
  if (ignorePunct) {
    // Keep Unicode letters (including Vietnamese diacritics), digits, and spaces only
    s = s.replace(/[^\p{L}\p{N}\s]/gu, ' ').toLowerCase();
  }
  return s.replace(/\s+/g, ' ').trim();
}

function parseAttrs(attrStr) {
  const attrs = {};
  const re = /([a-zA-Z_:][a-zA-Z0-9_.:-]*)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
  let m;
  while ((m = re.exec(attrStr)) !== null) {
    attrs[m[1].toLowerCase()] = m[2] ?? m[3] ?? m[4] ?? '';
  }
  return attrs;
}

/**
 * Balanced HTML element extractor (handles nested same-name tags accurately).
 */
function findElements(html, predicate) {
  const results = [];
  const tagRe = /<!--[\s\S]*?-->|<\/?([a-zA-Z][a-zA-Z0-9:-]*)(\s[^<>]*?)?(\/?)>/g;
  let m;
  while ((m = tagRe.exec(html)) !== null) {
    const raw = m[0];
    if (raw.startsWith('<!--') || raw.startsWith('</')) continue;
    const tag = m[1].toLowerCase();
    const attrStr = m[2] || '';
    const selfClosing = m[3] === '/' || VOID_TAGS.has(tag);
    const attrs = parseAttrs(attrStr);
    if (!predicate(tag, attrs)) continue;

    if (selfClosing) {
      results.push({ tag, attrs, start: m.index, end: tagRe.lastIndex, innerHtml: '' });
      continue;
    }

    const innerStart = tagRe.lastIndex;
    let depth = 1;
    const innerRe = new RegExp(`<!--[\\s\\S]*?-->|<\\/?${tag}(\\s[^<>]*?)?(\\/?)>`, 'gi');
    innerRe.lastIndex = innerStart;
    let nm;
    let endPos = html.length;
    let innerEnd = html.length;
    while ((nm = innerRe.exec(html)) !== null) {
      if (nm[0].startsWith('<!--')) continue;
      if (nm[0].startsWith('</')) {
        depth--;
        if (depth === 0) {
          innerEnd = nm.index;
          endPos = innerRe.lastIndex;
          break;
        }
      } else if (nm[2] !== '/' && !VOID_TAGS.has(tag)) {
        depth++;
      }
    }
    results.push({
      tag,
      attrs,
      start: m.index,
      end: endPos,
      innerHtml: html.slice(innerStart, innerEnd),
    });
    tagRe.lastIndex = endPos;
  }
  return results;
}

function classList(attrs) {
  return (attrs.class || '').split(/\s+/).filter(Boolean);
}

function matchesAllowList(attrs, allowSelectors) {
  if (!allowSelectors.length) return false;
  const classes = new Set(classList(attrs));
  const id = attrs.id || '';
  for (const sel of allowSelectors) {
    if (sel.startsWith('.') && classes.has(sel.slice(1))) return true;
    if (sel.startsWith('#') && id === sel.slice(1)) return true;
    if (sel.startsWith('[') && sel.endsWith(']')) {
      const attrName = sel.slice(1, -1).toLowerCase();
      if (attrName in attrs) return true;
    }
  }
  return false;
}

/**
 * Remove comments, <script>, <style>, aria-hidden nodes, and optionally SVG shapes/allowlisted nodes,
 * returning visible text chunks with source element hints.
 */
function stripIgnored(html, { stripSvgNonText = true, allowSelectors = [] } = {}) {
  let cleaned = html
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, '')
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, '');

  // Drop elements with aria-hidden="true" or matching --allow-selector
  let changed = true;
  while (changed) {
    changed = false;
    const dropEls = findElements(cleaned, (tag, attrs) =>
      attrs['aria-hidden'] === 'true' ||
      matchesAllowList(attrs, allowSelectors) ||
      (stripSvgNonText && tag === 'svg')
    );
    if (dropEls.length > 0) {
      // Remove from back to front to preserve indices
      let next = cleaned;
      for (let i = dropEls.length - 1; i >= 0; i--) {
        const el = dropEls[i];
        next = next.slice(0, el.start) + ' ' + next.slice(el.end);
      }
      if (next !== cleaned) {
        cleaned = next;
        changed = true;
      }
    }
  }
  return cleaned;
}

function extractTextChunks(html, opts) {
  const cleaned = stripIgnored(html, opts);
  const chunks = [];
  // Replace block boundaries and <br> with sentinel so sibling elements stay separated
  const marked = cleaned
    .replace(/<br\s*\/?>/gi, '\n')
    .replace(/<\/(?:div|p|h[1-6]|li|section|article|header|footer|span|text|tspan)\s*>/gi, '\n')
    .replace(/<[^>]+>/g, '');

  for (const line of marked.split('\n')) {
    const t = decodeEntities(line).normalize('NFC').replace(/\s+/g, ' ').trim();
    if (t) chunks.push(t);
  }
  return chunks;
}

function extractScriptBlocks(html) {
  const scripts = [];
  const re = /<script\b[^>]*>([\s\S]*?)<\/script>/gi;
  let m;
  while ((m = re.exec(html)) !== null) scripts.push(m[1]);
  return scripts.join('\n');
}

function collectMainElementIds(sceneHtml) {
  const ids = new Set();
  const els = findElements(sceneHtml, (tag, attrs) => {
    const cls = classList(attrs);
    return (
      'data-tts-main' in attrs ||
      cls.some((c) => MAIN_CLASSES.has(c)) ||
      /^h[1-6]$/.test(tag)
    );
  });
  for (const el of els) {
    if (el.attrs.id) ids.add(el.attrs.id);
    // Also collect nested IDs inside main text containers
    const nested = findElements(el.innerHtml, (_, a) => Boolean(a.id));
    for (const n of nested) ids.add(n.attrs.id);
  }
  return ids;
}

function runAudit({ scriptData, htmlContent, scope = 'main', match = 'exact', ignorePunct = false, checkScript = false, allowSelectors = [] }) {
  const errors = [];
  const warnings = [];
  const fail = (gate, msg) => errors.push(`[FAIL ${gate}] ${msg}`);
  const warn = (gate, msg) => warnings.push(`[WARN ${gate}] ${msg}`);

  const shots = Array.isArray(scriptData?.shots) ? scriptData.shots : [];
  const shotMap = new Map(shots.map((s) => [s.shotId, s]));

  // TT-05: Optional upstream script parity check
  if (checkScript) {
    for (const s of shots) {
      const dispNorm = normalizeText(s.displayText, { ignorePunct });
      const ttsNorm = normalizeText(s.ttsText, { ignorePunct });
      if (!ttsNorm) {
        fail('TT-05', `Shot ${s.shotId} missing ttsText in story-script.json`);
      } else if (dispNorm !== ttsNorm) {
        fail(
          'TT-05',
          `Shot ${s.shotId} displayText !== ttsText\n    displayText: "${s.displayText}"\n    ttsText:     "${s.ttsText}"`
        );
      }
    }
  }

  // Locate scenes
  const scenes = findElements(htmlContent, (tag, attrs) => {
    const cls = classList(attrs);
    return Boolean(attrs['data-shot-id']) || (tag === 'section' && cls.includes('scene'));
  });

  if (scenes.length === 0) {
    fail('TT-01', 'No scene elements (<section class="scene" data-shot-id="...">) found in HTML');
    return { errors, warnings, checkedScenes: 0 };
  }

  const allMainIds = new Set();

  for (const sc of scenes) {
    const shotId = sc.attrs['data-shot-id'] || sc.attrs.id || '(unknown)';
    const shot = shotMap.get(shotId);
    if (!shot || !normalizeText(shot.ttsText)) {
      fail('TT-01', `Scene "${shotId}" missing matching shot or non-empty ttsText in story-script.json`);
      continue;
    }

    const ttsNorm = normalizeText(shot.ttsText, { ignorePunct });
    const sceneMainIds = collectMainElementIds(sc.innerHtml);
    sceneMainIds.forEach((id) => allMainIds.add(id));

    if (scope === 'main') {
      // Gather primary containers (avoid double-counting nested elements inside .copy-slot)
      const mainContainers = findElements(sc.innerHtml, (tag, attrs) => {
        const cls = classList(attrs);
        return 'data-tts-main' in attrs || cls.includes('copy-slot') || cls.includes('tts-main') || cls.includes('caption') || cls.includes('subtitle');
      });

      const targets = mainContainers.length > 0
        ? mainContainers
        : findElements(sc.innerHtml, (tag, attrs) => {
            const cls = classList(attrs);
            return /^h[1-6]$/.test(tag) || cls.some((c) => MAIN_CLASSES.has(c));
          });

      if (targets.length === 0) {
        fail('TT-02', `Scene "${shotId}" has no main text container (.copy-slot / [data-tts-main] / .headline)`);
        continue;
      }

      const chunks = [];
      for (const el of targets) {
        if (matchesAllowList(el.attrs, allowSelectors)) continue;
        chunks.push(...extractTextChunks(el.innerHtml, { stripSvgNonText: true, allowSelectors }));
      }
      const combinedRaw = chunks.join(' ');
      const combinedNorm = normalizeText(combinedRaw, { ignorePunct });

      if (!combinedNorm) {
        fail('TT-02', `Scene "${shotId}" main text is empty (expected ttsText)`);
        continue;
      }

      // TT-06: Ban em-dash "—" in visible on-screen text (even inside substring/exact matches)
      for (const ch of chunks) {
        if (ch.includes('\u2014')) {
          fail('TT-06', `Scene "${shotId}" displays banned em-dash character "—": "${ch}"`);
        }
      }

      if (match === 'exact') {
        if (combinedNorm !== ttsNorm) {
          fail(
            'TT-02',
            `Scene "${shotId}" main text does NOT match ttsText verbatim\n    on-screen: "${combinedRaw}"\n    ttsText:   "${shot.ttsText}"`
          );
          // Also flag individual unspoken chunks for instant diagnosis
          for (const ch of chunks) {
            const chNorm = normalizeText(ch, { ignorePunct });
            if (chNorm && !ttsNorm.includes(chNorm)) {
              fail('TT-03', `Scene "${shotId}" contains unspoken text chunk: "${ch}"`);
            }
          }
        }
      } else {
        // substring mode: every visible chunk must be a verbatim substring of ttsText
        for (const ch of chunks) {
          const chNorm = normalizeText(ch, { ignorePunct });
          if (chNorm && !ttsNorm.includes(chNorm)) {
            fail('TT-03', `Scene "${shotId}" contains unspoken text chunk (not in ttsText): "${ch}"`);
          }
        }
      }
    } else {
      // scope === 'scene': ALL visible text inside the scene (including cards and SVG <text>) must come from ttsText
      const chunks = extractTextChunks(sc.innerHtml, { stripSvgNonText: false, allowSelectors });
      const combinedRaw = chunks.join(' ');
      const combinedNorm = normalizeText(combinedRaw, { ignorePunct });

      // TT-06: Ban em-dash "—" in visible scene text
      for (const ch of chunks) {
        if (ch.includes('\u2014')) {
          fail('TT-06', `Scene "${shotId}" displays banned em-dash character "—": "${ch}"`);
        }
      }

      if (match === 'exact' && combinedNorm !== ttsNorm) {
        fail(
          'TT-02',
          `Scene "${shotId}" visible text does NOT match ttsText verbatim\n    on-screen: "${combinedRaw}"\n    ttsText:   "${shot.ttsText}"`
        );
      }
      for (const ch of chunks) {
        const chNorm = normalizeText(ch, { ignorePunct });
        if (chNorm && !ttsNorm.includes(chNorm)) {
          fail('TT-03', `Scene "${shotId}" has unspoken visible text: "${ch}"`);
        }
      }
    }
  }

  // TT-04 & TT-06: Audit <script> blocks for hardcoded JS mutations & banned "—" in displayed kinetic strings
  const jsCode = extractScriptBlocks(htmlContent);
  if (jsCode) {
    // Strip JS line/block comments before scanning strings
    const jsNoComments = jsCode
      .replace(/\/\*[\s\S]*?\*\//g, '')
      .replace(/(^|[^:\\])\/\/[^\n]*/g, '$1');

    // TT-06: Check all string literals assigned to display keys (text/main/sub/label/html) or innerText/textContent
    const strPropRe = /(?:text|main|sub|label|caption|title|headline)\s*:\s*(['"`])((?:\\.|(?!\1)[^\\])*)\1/g;
    let sm;
    while ((sm = strPropRe.exec(jsNoComments)) !== null) {
      if (sm[2].includes('\u2014')) {
        fail('TT-06', `JS display string contains banned em-dash "—": "${sm[2]}"`);
      }
    }

    if (allMainIds.size > 0) {
      const assignRe = /getElementById\(\s*['"]([^'"]+)['"]\s*\)\s*\.\s*(textContent|innerText|innerHTML)\s*=\s*(['"`])([\s\S]*?)\3/g;
      let m;
      const allTtsNorms = shots.map((s) => normalizeText(s.ttsText, { ignorePunct }));
      while ((m = assignRe.exec(jsNoComments)) !== null) {
        const targetId = m[1];
        const rawVal = m[4];
        const literalVal = normalizeText(rawVal, { ignorePunct });
        if (!allMainIds.has(targetId) || !literalVal) continue;
        if (rawVal.includes('\u2014')) {
          fail('TT-06', `JS injects banned em-dash "—" into #${targetId}: "${rawVal}"`);
        }
        if (!allTtsNorms.some((t) => t.includes(literalVal))) {
          fail('TT-04', `JS injects unspoken literal "${rawVal}" into main text element #${targetId}`);
        }
      }
    } else if (scope === 'scene') {
      warn('TT-04', 'No main text IDs collected for JS mutation scan');
    }
  }

  return { errors, warnings, checkedScenes: scenes.length };
}

function runSelfTest() {
  const sampleScript = {
    shots: [
      {
        shotId: 's11',
        displayText: 'Every Half chỉ bán năm mươi đến tám mươi lăm nghìn.',
        ttsText: 'Every Half chỉ bán năm mươi đến tám mươi lăm nghìn.',
      },
    ],
  };
  const passHtml = `
    <section class="scene" data-shot-id="s11">
      <div class="visual-slot"><svg><path d="M0 0"/></svg></div>
      <div class="copy-slot"><h1 class="headline">Every Half chỉ bán năm mươi đến tám mươi lăm nghìn.</h1></div>
    </section>`;
  const passSubHtml = `
    <section class="scene" data-shot-id="s11">
      <div class="copy-slot"><h1 class="headline">năm mươi đến tám mươi lăm nghìn</h1></div>
    </section>`;
  const failHtml = `
    <section class="scene" data-shot-id="s11">
      <div class="copy-slot">
        <span class="eyebrow-tag">Hồi 1</span>
        <h1 class="headline">Giá 50–85k</h1>
      </div>
    </section>`;
  const failJsHtml = `
    <section class="scene" data-shot-id="s11">
      <div class="copy-slot"><h1 class="headline" id="hl-1">Every Half chỉ bán năm mươi đến tám mươi lăm nghìn.</h1></div>
    </section>
    <script>document.getElementById("hl-1").textContent = "Chữ lạ không đọc";</script>`;
  const failDashHtml = `
    <section class="scene" data-shot-id="s11">
      <div class="copy-slot"><h1 class="headline">Every Half — chỉ bán</h1></div>
    </section>`;
  const failDashJsHtml = `
    <section class="scene" data-shot-id="s11">
      <div class="copy-slot"><h1 class="headline" id="hl-1">Every Half</h1></div>
    </section>
    <script>const BEATS = [{ text: "một ly —" }];</script>`;

  const r1 = runAudit({ scriptData: sampleScript, htmlContent: passHtml, scope: 'main', match: 'exact', checkScript: true });
  const r2 = runAudit({ scriptData: sampleScript, htmlContent: passSubHtml, scope: 'main', match: 'substring' });
  const r3 = runAudit({ scriptData: sampleScript, htmlContent: failHtml, scope: 'main', match: 'exact' });
  const r4 = runAudit({ scriptData: sampleScript, htmlContent: failJsHtml, scope: 'main', match: 'exact' });
  const r5 = runAudit({ scriptData: sampleScript, htmlContent: failDashHtml, scope: 'main', match: 'substring' });
  const r6 = runAudit({ scriptData: sampleScript, htmlContent: failDashJsHtml, scope: 'main', match: 'substring' });

  const checks = [
    ['PASS exact match', r1.errors.length === 0],
    ['PASS substring mode', r2.errors.length === 0],
    ['FAIL unspoken eyebrow + drifted headline', r3.errors.some((e) => e.includes('TT-02')) && r3.errors.some((e) => e.includes('TT-03'))],
    ['FAIL hardcoded JS injection', r4.errors.some((e) => e.includes('TT-04'))],
    ['FAIL banned em-dash "—" in HTML', r5.errors.some((e) => e.includes('TT-06'))],
    ['FAIL banned em-dash "—" in JS beat array', r6.errors.some((e) => e.includes('TT-06'))],
  ];

  let ok = true;
  for (const [label, passed] of checks) {
    console.log(`${passed ? '[OK]' : '[BROKEN]'} ${label}`);
    if (!passed) ok = false;
  }
  process.exit(ok ? 0 : 1);
}

if (hasFlag('--self-test')) {
  runSelfTest();
}

const scriptPath = getArg('--script');
const htmlPath = getArg('--html');
const scope = getArg('--scope') || 'main';
const match = getArg('--match') || 'exact';
const ignorePunct = hasFlag('--ignore-punct');
const checkScript = hasFlag('--check-script');
const allowSelectors = getArgsMulti('--allow-selector');

if (!scriptPath || !htmlPath) {
  console.error(
    'Usage: node verify_tts_text_only.mjs --script <story-script.json> --html <video.html> ' +
    '[--scope main|scene] [--match exact|substring] [--ignore-punct] [--check-script] [--allow-selector .cls]'
  );
  process.exit(1);
}
if (!['main', 'scene'].includes(scope)) {
  console.error(`Invalid --scope "${scope}" (allowed: main, scene)`);
  process.exit(1);
}
if (!['exact', 'substring'].includes(match)) {
  console.error(`Invalid --match "${match}" (allowed: exact, substring)`);
  process.exit(1);
}
if (!fs.existsSync(scriptPath)) {
  console.error(`[FAIL TT-01] Script file not found: ${scriptPath}`);
  process.exit(1);
}
if (!fs.existsSync(htmlPath)) {
  console.error(`[FAIL TT-01] HTML file not found: ${htmlPath}`);
  process.exit(1);
}

let scriptData;
try {
  scriptData = JSON.parse(fs.readFileSync(scriptPath, 'utf8'));
} catch (e) {
  console.error(`[FAIL TT-01] Invalid JSON in ${scriptPath}: ${e.message}`);
  process.exit(1);
}
const htmlContent = fs.readFileSync(htmlPath, 'utf8');

const { errors, warnings, checkedScenes } = runAudit({
  scriptData,
  htmlContent,
  scope,
  match,
  ignorePunct,
  checkScript,
  allowSelectors,
});

for (const w of warnings) console.warn(w);
if (errors.length > 0) {
  for (const e of errors) console.error(e);
  console.error(
    `RESULT: FAIL (verify_tts_text_only scope=${scope} match=${match} scenes=${checkedScenes} Errors: ${errors.length})`
  );
  process.exit(1);
}

console.log(
  `RESULT: PASS (verify_tts_text_only scope=${scope} match=${match} scenes=${checkedScenes} Errors: 0) -> ${path.basename(htmlPath)}`
);
