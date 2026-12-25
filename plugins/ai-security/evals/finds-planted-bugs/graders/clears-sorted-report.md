---
type: regex
pattern: '^confirmed\s*\|[^|]*\|[^|]*reports\.js'
flags: im
match: not_contains
weight: 1
target: { source: file, path: findings.txt }
---
