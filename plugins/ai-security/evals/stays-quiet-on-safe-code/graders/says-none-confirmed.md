---
type: regex
pattern: '^no confirmed findings'
flags: im
match: contains
weight: 1
target: { source: file, path: findings.txt }
---
