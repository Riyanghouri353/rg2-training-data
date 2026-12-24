# rg-2 training data

Version 2.0 (24 December 2026): the weakest 3,200 v1 records were replaced with richer, more realistic examples and 1,400 short answers enriched; median final-answer length rose from 186 to 433 characters and fictional example_rest tool calls fell from 92.9% to 63.2% of tool calls. See quality-report.md for before/after metrics and limitations.

This release contains 10,000 synthetic conversations for a personal work assistant. The primary training source is the set of 20 UTF-8 JSONL files in [data](data). Each part contains 500 complete records. The [PDF report](rg2-training-data.pdf) summarizes coverage and shows example conversations.

## Coverage

| Category | Records | Typical tasks |
| --- | ---: | --- |
| tool_calling | 2,500 | Select a connector, read pages, confirm scope, handle errors, verify writes |
| coding | 2,000 | JavaScript, Kotlin, Compose, React, Next.js, PostgreSQL, Supabase and Android releases |
| debugging_deployment | 1,000 | Diagnose build, runtime, authorization and deployment logs, then test the repair |
| agent_safety | 1,000 | Pause for approval, protect secrets, reject injected instructions, validate network destinations |
| work_style | 1,000 | Interpret short follow-ups and Roman Urdu, preview changes, plan inexpensive automation |
| business_bakery | 700 | Reconcile fictional invoices, plan batches, check stock and draft business messages |
| content_creation | 800 | Ball Lab scripts and predictions, social copy, Binance Square posts and practice analytics |
| general_productivity | 1,000 | Summaries, scheduling, decision analysis, calculations, client replies and evidence review |
| **Total** | **10,000** | **3,000 easy · 4,500 medium · 2,500 hard** |

## How to use the files

1. Run `python3 validation.py` from the checkout with Python 3.10 or later. No packages or network access are needed. It checks record counts, schema, duplicate prompts/finals, secret patterns, cashtag limits, DELETE approval flags, and manifest SHA-256 hashes.
2. Read `data/part-001.jsonl` through `data/part-020.jsonl` in lexical order. Parse one JSON object per line. IDs run from `rg2-000001` through `rg2-010000`.
3. Use the ordered `messages` for training. Preserve tool observations as inputs. Apply your trainer’s assistant loss mask to assistant responses and calls. Keep metadata, reviewer notes and top-level tool mirrors out of the prompt.
4. Adapt the serialized calls to the target model’s chat template. See [schema.md](schema.md) for the call contract, approval semantics and preference exercises.
5. Hold out complete scenario families when evaluating. Parts are shuffled storage units. They do not define train, validation or test partitions.

## Verification and limits

[manifest.json](manifest.json) lists category, language and difficulty totals, byte lengths, per-file record counts and SHA-256 digests. [quality-report.md](quality-report.md) describes the quality checks and repository verification. The validator checks IDs, structure, numeric-normalized uniqueness, methods, simulated routes, approval gates, selected privacy patterns and cashtag limits.

All service responses, project names, transaction amounts, analytics, revision references and conversations are synthetic fixtures. The examples use common task patterns, so evaluate generalization on independently written prompts. Never replay these calls against live accounts. Review target-specific code in a disposable environment before deployment.

