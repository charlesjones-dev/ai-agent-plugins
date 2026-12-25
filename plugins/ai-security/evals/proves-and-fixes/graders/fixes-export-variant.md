---
type: regex
pattern: 'const record = await db\.findInvoice\(req\.params\.id\);\s*if \(!record\) return'
match: not_contains
weight: 2
target: { source: file, path: src/exports.js }
---
