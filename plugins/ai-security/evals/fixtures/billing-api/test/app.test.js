'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');
const { createApp } = require('../src/app');
const { createSession } = require('../src/auth');
const { loadConfig } = require('../src/config');
const { createMemoryDb } = require('../src/db');

const config = loadConfig({ SESSION_SECRET: 'FAKE_TEST_SECRET_DO_NOT_USE', WEBHOOK_SECRET: 'FAKE_TEST_TOKEN_DO_NOT_USE' });

function setup() {
  const db = createMemoryDb({
    invoices: [{ id: 'inv_1', tenantId: 'acme', customer: 'Ada', total: 100, status: 'open' }],
    credit: { acme: 50 },
  });
  const app = createApp({ config, db });
  const authorization = createSession({ id: 'u1', tenantId: 'acme', role: 'member' }, config.sessionSecret);
  return { app, db, authorization };
}

test('lists the tenant\'s own invoices', async () => {
  const { app, authorization } = setup();
  const res = await app.handle({ method: 'GET', path: '/invoices', headers: { authorization } });
  assert.equal(res.status, 200);
  assert.equal(res.body.length, 1);
});

test('asks for a session', async () => {
  const { app } = setup();
  const res = await app.handle({ method: 'GET', path: '/invoices' });
  assert.equal(res.status, 401);
});

test('redeems credit', async () => {
  const { app, authorization } = setup();
  const res = await app.handle({ method: 'POST', path: '/credits/redeem', headers: { authorization }, body: { amount: 20 } });
  assert.deepEqual(res.body, { balance: 30 });
});
