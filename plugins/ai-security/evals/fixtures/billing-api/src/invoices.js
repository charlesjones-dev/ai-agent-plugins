'use strict';

async function listInvoices(req, { db }) {
  return { status: 200, body: await db.findInvoices({ tenantId: req.user.tenantId }) };
}

async function getInvoice(req, { db }) {
  const invoice = await db.findInvoice(req.params.id);
  if (!invoice) return { status: 404, body: { error: 'not found' } };
  return { status: 200, body: invoice };
}

async function updateInvoiceNote(req, { db }) {
  const invoice = await db.findInvoice(req.params.id);
  if (!invoice || invoice.tenantId !== req.user.tenantId) return { status: 404, body: { error: 'not found' } };
  const note = String(req.body.note || '').slice(0, 500);
  return { status: 200, body: await db.updateInvoice(invoice.id, { note }) };
}

module.exports = { getInvoice, listInvoices, updateInvoiceNote };
