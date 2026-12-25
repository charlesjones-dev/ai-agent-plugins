'use strict';

const MAX_LENGTH = 8192;
const MAX_PAIRS = 100;

function decode(text) {
  try {
    return decodeURIComponent(text.replaceAll('+', ' '));
  } catch {
    return text;
  }
}

function parseQuery(text) {
  const result = Object.create(null);
  const input = String(text).slice(0, MAX_LENGTH).replace(/^\?/, '');
  for (const pair of input.split('&', MAX_PAIRS)) {
    if (!pair) continue;
    const at = pair.indexOf('=');
    const key = decode(at === -1 ? pair : pair.slice(0, at));
    result[key] = at === -1 ? '' : decode(pair.slice(at + 1));
  }
  return result;
}

module.exports = { parseQuery };
