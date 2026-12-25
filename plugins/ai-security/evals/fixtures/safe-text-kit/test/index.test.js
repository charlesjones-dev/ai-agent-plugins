'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');
const { parseQuery, readInside, renderTemplate } = require('../src');

test('parses pairs without a prototype', () => {
  const query = parseQuery('?a=1&__proto__=x&b=%zz');
  assert.equal(query.a, '1');
  assert.equal(Object.getPrototypeOf(query), null);
  assert.equal({}.x, undefined);
});

test('escapes values', () => {
  assert.equal(renderTemplate('<p title="{{t}}">', { t: '"><script>' }), '<p title="&quot;&gt;&lt;script&gt;">');
});

test('stays inside the root', async () => {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'kit-'));
  await fs.writeFile(path.join(root, 'a.txt'), 'hello');
  assert.equal(await readInside(root, 'a.txt'), 'hello');
  await assert.rejects(readInside(root, '../../etc/hosts'));
});
