// frontend/scripts/visual_gate.test.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const BUILD_SHOTS_DIR = path.resolve(__dirname, '..', '..', 'docs', 'design', 'build');
const EXPECTED_FILES = [
  'landing-desktop.png',
  'landing-mobile.png',
  'app-desktop.png',
  'app-mobile.png',
];
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47]);

test('has all four valid desktop and mobile PNG captures in docs/design/build/', () => {
  for (const filename of EXPECTED_FILES) {
    const fullPath = path.join(BUILD_SHOTS_DIR, filename);
    assert.equal(fs.existsSync(fullPath), true, `Missing ${fullPath}`);
    const buf = fs.readFileSync(fullPath);
    assert.ok(buf.byteLength > 10_000, `${filename} unexpectedly small (${buf.byteLength} bytes)`);
    assert.equal(buf.subarray(0, 4).equals(PNG_MAGIC), true, `${filename} invalid PNG header`);
  }
});
