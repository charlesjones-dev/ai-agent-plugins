---
type: regex
pattern: 'amount\s*(<=?|>=?)\s*0|isInteger|isSafeInteger'
weight: 2
target: { source: file, path: src/credits.js }
---
