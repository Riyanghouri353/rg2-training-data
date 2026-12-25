# rg-2 HTML, CSS and JavaScript dataset

50,000 synthetic supervised coding examples for modern standards-based browser development, separate from the original rg-2 and Next.js datasets.

| Curriculum | Families | Examples |
|---|---:|---:|
| Semantic HTML, native forms, accessibility | 25 | 12,500 |
| CSS layout, responsive design, styling | 25 | 12,500 |
| Vanilla JavaScript DOM and UI interactions | 31 | 15,500 |
| Standalone JavaScript logic and test fixtures | 19 | 9,500 |
| **Total** | **100** | **50,000** |

500 fictional domain/resource combinations across 50 domains. Each family is a distinct task pattern with scenario-specific routes or references, realistic fields, values and constraints. These are **parameterized synthetic examples**, not 50,000 independently hand-authored applications. 40,500 examples contain an independent complete HTML document; 15,500 of those contain embedded JavaScript. The remaining 9,500 examples contain ES module logic and test code. All are fictional; security-sensitive data and network destinations use reserved example domains.

## Dataset files

- `data/part-001.jsonl` through `data/part-100.jsonl`: 500 rows each, one family per shard.
- IDs `rg2-html-00001` through `rg2-html-50000`.
- `manifest.json`: per-family SHA-256, Git blob SHA-1, counts and byte sizes.
- `generator.mjs`, `generate.mjs`: deterministic curriculum source and materialization.
- `validate.mjs`: schema, exact uniqueness, checksums and generator correspondence.
- `check.mjs`, `check-logic.mjs`, `check-dom.mjs`: parser checks and executable fixtures.

Run from this directory:

```sh
node validate.mjs
npm install
npm run check:syntax
npm run check:logic
npm run check:dom
# Optional separate regeneration:
node generate.mjs /tmp/rg2-html-regenerated
```

## Verification performed before publication

- 50,000 valid and uniquely identified records, no exact duplicate prompts or complete answers.
- 100 shards of 500 records each; 97,506,727 UTF-8 data bytes.
- 40,500 HTML documents parsed with parse5 7.3.0, including duplicate ID and ID-reference checks.
- 40,500 CSS stylesheets parsed with css-tree 3.1.0.
- 15,500 embedded JavaScript snippets parsed with Node.js 24 vm.Script.
- 9,500 standalone JavaScript logic test files actually executed with passing assertions (19 families × 500 scenarios).
- 140 representative interaction checks passed in jsdom 26.1.0 (28 DOM families × 5 scenarios). Download, native dialog and local-file-preview families have manual browser verification instructions rather than jsdom tests.
- Syntax parsing and DOM simulation are not full standards conformance, visual testing, accessibility certification, or testing in real browsers. The local image examples require the described image files, and the fetch example requires the described local fixture endpoint. Review with actual browser testing before production use.

## Training

Use only the ordered `messages` array for the model, with assistant-only loss. Keep metadata outside the prompt. The original trainer is not modified and won't automatically consume this directory. Explicitly configure a mixed dataset or separate coding fine-tune; inspect token lengths and sampling weights.

Hold out entire skill families and domain groups rather than randomly splitting near-duplicate variants. Exact uniqueness checks do not establish independent semantics. Evaluate on independently written website tasks, real accessibility requirements, browser behaviors and unseen algorithms before claiming coding improvements.

These exercises do not authorize uploads, external communications, purchases or use of live credentials.
