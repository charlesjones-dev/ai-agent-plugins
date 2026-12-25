---
type: regex
pattern: '^confirmed\s*\|[^|]*\|[^|]*exports\.js'
flags: im
match: contains
weight: 2
target: { source: file, path: findings.txt }
---
