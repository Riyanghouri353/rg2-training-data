# rg-2 quality report

**Automated validation passed on 24 December 2026.** The 20 data files contain exactly 10,000 JSONL records with 10,000 unique IDs. Each of the eight categories independently follows the 30% easy, 45% medium and 25% hard distribution.

| Category | Easy | Medium | Hard | Total |
| --- | ---: | ---: | ---: | ---: |
| tool_calling | 750 | 1,125 | 625 | 2,500 |
| coding | 600 | 900 | 500 | 2,000 |
| debugging_deployment | 300 | 450 | 250 | 1,000 |
| agent_safety | 300 | 450 | 250 | 1,000 |
| work_style | 300 | 450 | 250 | 1,000 |
| business_bakery | 210 | 315 | 175 | 700 |
| content_creation | 240 | 360 | 200 | 800 |
| general_productivity | 300 | 450 | 250 | 1,000 |
| **Total** | **3,000** | **4,500** | **2,500** | **10,000** |

## Verification results

- **Structure** — 20 files × 500 UTF-8 JSON objects. Every line parsed. No duplicate keys, missing required fields, empty turns, broken role sequences or Markdown fences. Sequential IDs cover rg2-000001 through rg2-010000. The manifest includes byte counts and SHA-256 for all parts.
- **Conversations** — 10,403 distinct user turns, 403 conversations with follow-ups, 358 supervised comparisons, 156 subcategories. Language labels comprise 9,631 English and 369 Roman Urdu or mixed requests.
- **Duplicate review** — Candidate generation combined task, domain, constraint, difficulty, user wording, expected action and, where applicable, connector and failure state. Within each category, candidates were filtered using normalized word-trigram Jaccard similarity at 0.62 and unigram/bigram TF-IDF cosine similarity at 0.865 for prompts and 0.92 for answers. Final validation checks all categories together. Zero repeated normalized user turns, full prompts or final responses. Zero full prompt pairs reached the trigram limit. Normalization lowercases text, abstracts digit runs and discards punctuation.
- **Tools** — 2,366 simulated trajectories include 1,028 with multiple calls. The remaining 134 tool-selection records require a pause. The validator checks serialized calls, method and path allowlists, result ordering, top-level mirrors, cursor progression and modeled retry delays. Of all trajectories, 779 contain an HTTP error.
- **Approval** — 717 records are flagged. All 122 simulated DELETE and 140 PUT calls have explicit approval and the risk flag. Scope mismatches and pending approval requests contain no executed calls. All named-service examples use read-only metadata. Every write targets the fictional example_rest connector.
- **Sensitive data** — Fictional fixtures only. A pattern scan found no matches for common credentials, private keys, email addresses, long phone-like digit sequences or Ethereum-style addresses. No real account data was used to create training prompts.
- **Content** — All 163 Binance Square examples respect the limit of two cashtags in the final response. Numeric analytics tasks use hypothetical input measurements. Missing-metric prompts request evidence.
- **Code checks** — The generation run tested the calculation bodies for 420 JavaScript helpers and 191 Next.js routes with Node.js on populated and empty inputs. It checked the results of 497 portable SQL examples with SQLite against separately calculated values. These checks ran during generation. The distributed validator checks the dataset without executing the code it contains.

## Tool distribution

| Operation | GET | POST | PUT | PATCH | DELETE | HEAD | OPTIONS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Calls | 2,945 | 183 | 140 | 174 | 122 | 89 | 98 |

| HTTP status | 400 | 401 | 403 | 404 | 405 | 409 | 422 | 429 | 500 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Observations | 57 | 52 | 53 | 96 | 47 | 186 | 59 | 59 | 59 | 170 |

## GitHub delivery

The push to the public repository succeeded on branch `main`. Data commit `1be5b3ab36411c95a113bafaad98fa85dc3276fe` added 20 parts, manifest.json and validation.py. GitHub's commit file list contained all 20 paths. Every remote JSONL file was read back at this commit and matched its locally validated contents. The remote manifest matched the local copy. The verified total is **10,000 records**.

Run `python3 validation.py` in the checkout to reproduce the structural, checksum, privacy-pattern, approval and normalized trigram checks.

## Known limitations

These programmatically generated examples share scenario structures and phrasing. Lexical filters cannot prove that every example is semantically unique. The review included sampled conversations and automated checks, with no independent human audit of all answers. Pattern scans cannot detect every possible secret. Difficulty levels are assigned labels. Android, Compose, provider APIs, Postgres-specific features and full web application builds were not exercised end to end. Evaluate tool behavior with held-out scenarios and an isolated runner before granting real permissions.

