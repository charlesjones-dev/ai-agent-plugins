'use strict';

const fs = require('node:fs/promises');
const path = require('node:path');

const MAX_BYTES = 1024 * 1024;

async function readInside(root, name) {
  const base = await fs.realpath(root);
  const target = await fs.realpath(path.resolve(base, String(name)));
  if (!target.startsWith(base + path.sep)) throw new Error('outside root');
  const { size } = await fs.stat(target);
  if (size > MAX_BYTES) throw new Error('file too large');
  return fs.readFile(target, 'utf8');
}

module.exports = { readInside };
