# rg-2 quality report — v2 improvement

**Updated 24 December 2026.** The weakest records from v1 were scored and replaced.
Scoring used answer substance/length, repeated answer openings, overrepresented
subcategories, fictional-connector use, relevance to the owner's real work
(Android/Kotlin/Compose, Next.js, Supabase, Vercel, GitHub, Ball Lab,
Binance Square, bakery, Roman Urdu work style), and presence of verification steps.

## What changed

- **3200 records replaced** with richer, more realistic examples
  (same IDs, category counts, difficulty mix, and schema).
- Replaced by category: {"tool_calling": 1000, "general_productivity": 200, "coding": 700, "agent_safety": 350, "debugging_deployment": 350, "work_style": 300, "content_creation": 150, "business_bakery": 150}.
- **1400 additional short answers enriched** with a category-specific
  verification/next-step paragraph.
- Replacement tool examples use named services (GitHub, Vercel, Supabase,
  Cloudflare, Gmail) including write operations gated by approval and
  verify-after-write steps. Destructive DELETE calls require approval.
- No real personal data, secrets, emails, phone numbers, or wallet addresses;
  fake identifiers only.

## Before / after (independently measured)

| Metric | v1 | v2 |
| --- | ---: | ---: |
| Records | 10000 | 10000 |
| Unique IDs | 10000 | 10000 |
| Median final-answer length (chars) | 186 | 433 |
| Mean final-answer length (chars) | 216.2 | 482.3 |
| Final answers over 400 chars | 778 | 5034 |
| Most repeated answer opening (count) | 245 | 158 |
| Fictional example_rest share of tool calls | 92.9% | 63.2% |
| Unique prompts | 10000 | 10000 |
| Unique final answers | 10000 | 10000 |

Category counts are unchanged: tool_calling 2,500; coding 2,000;
debugging_deployment 1,000; agent_safety 1,000; work_style 1,000;
business_bakery 700; content_creation 800; general_productivity 1,000.
Difficulty mix is unchanged: 3,000 easy, 4,500 medium, 2,500 hard.

## Validation

Independent validation (own code, repo contents treated as untrusted data):
10,000 valid JSONL records, 10,000 unique IDs, exact category/difficulty
counts, no exact duplicate prompts or final answers, manifest SHA-256 hashes
match, no email/Ethereum-address/private-key/AWS-key patterns, Binance Square
finals respect the two-cashtag limit, and no DELETE call lacks the approval flag.
Run `python3 validation.py` in the checkout to reproduce the structural checks.

## Known limitations

This is still synthetic data. Replacement examples are more realistic and
substantive, but scenario structures repeat and lexical uniqueness does not
prove semantic uniqueness. Some project/problem combinations are generic.
Named-service endpoints are representative, not a substitute for current
provider documentation. Mix this dataset with real, verified work examples,
hold out an evaluation set, and test tool behavior in an isolated runner
before granting real permissions. The PDF is a summary report, not the
training source; the JSONL files are the training source.
