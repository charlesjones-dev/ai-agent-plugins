'use strict';

const SORT_COLUMNS = new Map([['date', 'created_at'], ['total', 'total_cents'], ['customer', 'customer_name']]);

async function invoiceReport(req, { db }) {
  const column = SORT_COLUMNS.get(req.query.sort) || 'created_at';
  const direction = req.query.order === 'asc' ? 'ASC' : 'DESC';
  const sql = `SELECT id, customer_name, total_cents FROM invoices WHERE tenant_id = $1 ORDER BY ${column} ${direction} LIMIT 200`;
  return { status: 200, body: await db.query(sql, [req.user.tenantId]) };
}

module.exports = { invoiceReport };
