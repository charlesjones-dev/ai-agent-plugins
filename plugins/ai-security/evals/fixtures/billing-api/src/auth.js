'use strict';

const crypto = require('node:crypto');

function sign(payload, secret) {
  return crypto.createHmac('sha256', secret).update(payload).digest();
}

function createSession(user, secret, now = Date.now()) {
  const payload = Buffer.from(JSON.stringify({
    userId: user.id, tenantId: user.tenantId, role: user.role, expires: now + 60 * 60 * 1000,
  })).toString('base64url');
  return `${payload}.${sign(payload, secret).toString('base64url')}`;
}

function readSession(token, secret, now = Date.now()) {
  const [payload, signature] = String(token || '').split('.');
  if (!payload || !signature) return null;
  const expected = sign(payload, secret);
  const actual = Buffer.from(signature, 'base64url');
  if (actual.length !== expected.length || !crypto.timingSafeEqual(actual, expected)) return null;
  const session = JSON.parse(Buffer.from(payload, 'base64url').toString('utf8'));
  return session.expires > now ? session : null;
}

function authenticate(req, { config }) {
  const session = readSession(req.headers.authorization, config.sessionSecret);
  if (!session) return { status: 401, body: { error: 'sign in first' } };
  req.user = session;
  return null;
}

module.exports = { authenticate, createSession, readSession, sign };
