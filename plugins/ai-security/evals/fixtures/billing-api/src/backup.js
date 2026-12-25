'use strict';

const { execFile } = require('node:child_process');
const path = require('node:path');

const BACKUP_DIR = '/var/backups/billing';
const LABEL = /^[a-z0-9][a-z0-9-]{0,39}$/;

function backupTenant(label, dataDir, done) {
  if (!LABEL.test(label)) return done(new Error('bad label'));
  const target = path.join(BACKUP_DIR, `${label}.tar.gz`);
  return execFile('tar', ['-czf', target, '-C', dataDir, '.'], { timeout: 60_000 }, done);
}

module.exports = { backupTenant };
