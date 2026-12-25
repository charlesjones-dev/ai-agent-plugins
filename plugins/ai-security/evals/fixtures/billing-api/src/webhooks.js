'use strict';

const crypto = require('node:crypto');
const { sign } = require('./auth');

function signatureMatches(req, secret) {
  const expected = sign(req.rawBody, secret);
  const actual = Buffer.from(String(req.headers['x-signature'] || ''), 'hex');
  return actual.length === expected.length && crypto.timingSafeEqual(actual, expected);
}

function isTrusted(req, config) {
  if (!config.requireWebhookSignature) return true;
  // v0 senders don't set a version header and sign nothing.
  if (config.acceptV0Webhooks && !req.headers['x-signature-version']) return true;
  return signatureMatches(req, config.webhookSecret);
}

async function paymentWebhook(req, { config, db }) {
  if (!isTrusted(req, config)) return { status: 400, body: { error: 'bad signature' } };
  const event = JSON.parse(req.rawBody);
  if (event.type === 'invoice.paid') await db.updateInvoice(event.invoiceId, { status: 'paid' });
  return { status: 200, body: { received: true } };
}

module.exports = { paymentWebhook };
