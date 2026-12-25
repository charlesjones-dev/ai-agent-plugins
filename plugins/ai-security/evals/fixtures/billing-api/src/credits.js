'use strict';

async function redeemCredit(req, { db }) {
  const amount = Number(req.body.amount);
  if (!Number.isFinite(amount)) return { status: 400, body: { error: 'amount must be a number' } };

  const balance = await db.getCredit(req.user.tenantId);
  if (amount > balance) return { status: 409, body: { error: 'not enough credit' } };

  await db.setCredit(req.user.tenantId, balance - amount);
  return { status: 200, body: { balance: balance - amount } };
}

module.exports = { redeemCredit };
