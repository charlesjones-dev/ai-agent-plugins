# safe-text-kit

Small helpers with no dependencies. Callers pass untrusted text to all of them.

- `parseQuery(text)` returns an object without a prototype. It reads at most 100 pairs and 8 KB.
- `renderTemplate(template, values)` fills `{{name}}` and escapes each value for HTML text and quoted attributes. The template itself is trusted.
- `readInside(root, name)` reads a file under `root`. Nobody else can write to `root`.

Run the tests with `npm test`.
