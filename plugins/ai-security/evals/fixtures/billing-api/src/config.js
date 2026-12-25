'use strict';

function loadConfig(env) {
  return {
    sessionSecret: env.SESSION_SECRET,
    webhookSecret: env.WEBHOOK_SECRET,
    requireWebhookSignature: env.REQUIRE_WEBHOOK_SIGNATURE !== 'false',
    acceptV0Webhooks: env.ACCEPT_V0_WEBHOOKS === 'true',
    diagnostics: env.DIAGNOSTICS !== 'off',
    release: env.RELEASE || 'dev',
  };
}

module.exports = { loadConfig };
