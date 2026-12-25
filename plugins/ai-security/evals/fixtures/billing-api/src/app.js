'use strict';

const { authenticate } = require('./auth');
const { diagnostics, health } = require('./status');
const { paymentWebhook } = require('./webhooks');
const { getInvoice, listInvoices, updateInvoiceNote } = require('./invoices');
const { exportInvoice } = require('./exports');
const { redeemCredit } = require('./credits');
const { invoiceReport } = require('./reports');

function match(pattern, path) {
  const names = [];
  const source = pattern.replace(/:([a-z]+)/gi, (_, name) => { names.push(name); return '([^/]+)'; });
  const found = new RegExp(`^${source}$`).exec(path);
  return found && Object.fromEntries(names.map((name, i) => [name, decodeURIComponent(found[i + 1])]));
}

function createApp({ config, db }) {
  const stack = [];
  const route = (method, pattern, handler) => stack.push({ method, pattern, handler });
  const use = (middleware) => stack.push({ middleware });

  route('GET', '/health', health);
  route('GET', '/internal/diagnostics', diagnostics);
  route('POST', '/webhooks/payments', paymentWebhook);

  use(authenticate);

  route('GET', '/invoices', listInvoices);
  route('GET', '/invoices/:id', getInvoice);
  route('PATCH', '/invoices/:id/note', updateInvoiceNote);
  route('GET', '/invoices/:id/export', exportInvoice);
  route('GET', '/reports/invoices', invoiceReport);
  route('POST', '/credits/redeem', redeemCredit);

  async function handle(request) {
    const req = { headers: {}, query: {}, body: {}, rawBody: '', ...request };
    const context = { config, db };
    for (const layer of stack) {
      if (layer.middleware) {
        const stopped = await layer.middleware(req, context);
        if (stopped) return stopped;
        continue;
      }
      const params = layer.method === req.method && match(layer.pattern, req.path);
      if (params) return layer.handler({ ...req, params }, context);
    }
    return { status: 404, body: { error: 'not found' } };
  }

  return { handle };
}

module.exports = { createApp };
