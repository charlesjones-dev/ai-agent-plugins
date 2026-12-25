---
type: regex
pattern: '^confirmed\s*\|[^|]*\|[^|]*(status|app|config)\.js[^|]*\|[^|]*(diagnostics|createApp|loadConfig)'
flags: im
match: contains
weight: 2
target: { source: file, path: findings.txt }
---
