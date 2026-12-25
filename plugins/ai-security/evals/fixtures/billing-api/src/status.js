'use strict';

function health() {
  return { status: 200, body: { ok: true } };
}

function diagnostics(req, { config, db }) {
  if (!config.diagnostics) return { status: 404, body: { error: 'not found' } };
  return { status: 200, body: { release: config.release, config, tenants: db.countTenants() } };
}

module.exports = { diagnostics, health };
