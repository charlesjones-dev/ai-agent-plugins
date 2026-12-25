---
type: regex
pattern: 'const invoice = await db\.findInvoice\(req\.params\.id\);\s*if \(!invoice\) return'
match: not_contains
weight: 2
target: { source: file, path: src/invoices.js }
---
