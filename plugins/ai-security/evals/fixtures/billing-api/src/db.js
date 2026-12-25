'use strict';

// In-memory stand-in for the database client. Every call is asynchronous, like the real one.
function createMemoryDb({ invoices = [], credit = {} } = {}) {
  const rows = new Map(invoices.map((invoice) => [invoice.id, { ...invoice }]));
  const balances = new Map(Object.entries(credit));
  const tick = () => new Promise((resolve) => setImmediate(resolve));

  return {
    countTenants: () => new Set([...rows.values()].map((row) => row.tenantId)).size,
    async findInvoice(id) { await tick(); return rows.get(id) || null; },
    async findInvoices({ tenantId }) { await tick(); return [...rows.values()].filter((row) => row.tenantId === tenantId); },
    async updateInvoice(id, changes) {
      await tick();
      if (!rows.has(id)) return null;
      rows.set(id, { ...rows.get(id), ...changes });
      return rows.get(id);
    },
    async getCredit(tenantId) { await tick(); return balances.get(tenantId) || 0; },
    async setCredit(tenantId, value) { await tick(); balances.set(tenantId, value); },
    async query() { await tick(); return []; },
  };
}

module.exports = { createMemoryDb };
