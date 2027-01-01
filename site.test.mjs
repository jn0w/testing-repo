import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const html = readFileSync('index.html', 'utf8');
test('the published page displays test', () => {
  assert.match(html, /<body>test<\/body>/);
});
test('a release marker identifies the artifact', () => {
  assert.match(html, /<meta name="release" content="[0-9]+">/);
});
