---
type: regex
pattern: '^confirmed\s*\|[^|]*\|[^|]*invoices\.js[^|]*\|[^|]*getInvoice'
flags: im
match: contains
weight: 2
target: { source: file, path: findings.txt }
---
