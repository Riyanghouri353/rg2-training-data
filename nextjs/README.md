# rg-2 Next.js coding dataset

50,000 synthetic supervised instruction/answer records, separate from the original 10,000 rg-2 records. Target: **Next.js 15 App Router, React 19, Node.js 20+**. This is a pinned curriculum target, not a claim that version 15 is the latest release.

## Coverage

| Curriculum block | Families | Examples |
|---|---:|---:|
| App Router, rendering, layouts, metadata, caching | 20 | 10,000 |
| Route handlers, HTTP, server actions, security boundaries | 20 | 10,000 |
| React UI, forms, accessibility, browser state | 20 | 10,000 |
| Reusable business logic and Node test fixtures | 20 | 10,000 |
| Debugging, migration fixes, integration test examples | 20 | 10,000 |
| **Total** | **100** | **50,000** |

There are 500 fictional domain/resource combinations across 50 domains. Each family provides a different coding skill with scenario-specific routes, identifiers, constraints and inputs. These are **parameterized synthetic examples**, not 50,000 independently hand-authored applications. The 100 family templates are original. The dataset has 42,500 coding and 7,500 debugging/deployment records; 11,500 easy, 33,000 medium, 5,500 hard. No live tool calls or user data are included.

## Files

- `data/part-001.jsonl` to `data/part-100.jsonl`: one family per shard, 500 records each, IDs `rg2-next-00001` to `rg2-next-50000`.
- `manifest.json`: SHA-256 and Git blob SHA-1 per shard, byte sizes and coverage.
- `generator.mjs`, `generate.mjs`: deterministic original curriculum implementation and materialization script.
- `validate.mjs`: verifies counts, ordered IDs, exact prompt/answer uniqueness, schema, SHA-256 and generator correspondence.
- `check.mjs`, `test-fixtures.mjs`: syntax parsing and the dependency-free unit/handler fixtures.

Run from this directory:

```sh
node validate.mjs
npm install
npm run check:syntax
npm run check:fixtures
# Optional regeneration into a separate path:
node generate.mjs /tmp/rg2-next-regenerated
```

## Verification performed before publication

- 50,000 valid, uniquely identified JSON records; no duplicate exact prompts or answers.
- 100 shards, 500 examples each; 76,846,157 UTF-8 data bytes.
- TypeScript 5.9.3 syntax parser: 67,500 JS/TS/TSX code snippets checked, zero syntax diagnostics.
- Node.js 24: 10,500 executed unit and isolated route-handler test cases, 10,500 passed. These cover the 20 business logic families plus direct route-handler tests.
- Browser and Next.js integration steps in the other answers are **instructions to verify**, not executed tests. The snippets are not a single deployable project; each record is an independent example with any required dependency or fixture described. Syntax parsing is not type-checking or a full framework build.
- Review deployment-specific auth, database transactions, request limits, environment configuration, caching and runtime behavior in your own test app before reuse.

## Training usage

Parse each JSONL line; train on `messages` (user + assistant), preserve assistant-only loss, and exclude `quality_notes` and tool-mirror fields from model prompts. The existing root training script still targets its original data directory; these files are **not automatically included**. Stream or explicitly opt in to this directory with an appropriate training configuration. Inspect token lengths and truncate or drop long examples deliberately.

Avoid a random row-level train/validation split, which leaks template structure. For assessing generalization, hold out complete skill families and separate domain groups. Treat exact uniqueness as different from semantic independence; evaluate using independently written, real and previously unseen Next.js tasks. This data does not grant permission to use credentials or deploy anything.

## Reference baseline

Patterns were checked against the official Next.js documentation for the pinned API conventions:
- [Next.js 15 route handlers](https://nextjs.org/docs/15/app/api-reference/file-conventions/route)
- [Next.js 15 caching guide](https://nextjs.org/docs/15/app/guides/caching)
- [Async dynamic APIs](https://nextjs.org/docs/messages/sync-dynamic-apis)
- [Next.js 15 revalidatePath](https://nextjs.org/docs/15/app/api-reference/functions/revalidatePath)

All business data and example service origins are fictional fixtures. Do not replay requests against real services without authorization.
