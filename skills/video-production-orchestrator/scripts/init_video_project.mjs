#!/usr/bin/env node
/**
 * Workspace Scaffolder for Any New Video Production Project
 */
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
};

const dir = getArg('--dir');
const slug = getArg('--slug');
if (!dir || !slug) {
  console.error('Usage: node init_video_project.mjs --dir <project-dir> --slug <slug>');
  process.exit(1);
}

const root = path.resolve(dir);
const folders = [
  'docs',
  'assets/photos',
  'assets/cutouts',
  'assets/ui_refs',
  'storyboards',
  'audio/cache',
  'renders/spotchecks',
];

for (const f of folders) {
  fs.mkdirSync(path.join(root, f), { recursive: true });
}

console.log(`SCAFFOLD OK: ${root} (slug=${slug})`);
console.log('Folders:', folders.join(', '));
