# rg-2 record format

Each UTF-8 line is one JSON object. Newlines in messages are escaped. Every part ends with LF. There is no header or system prompt.

| Field | Type | Meaning |
| --- | --- | --- |
| id | string | Contiguous rg2-000001 through rg2-010000 in file order |
| category | string | One of the eight keys in manifest.json |
| subcategory | string | More specific task label |
| difficulty | string | easy, medium or hard, assigned during generation |
| language | string | en for English or ur-Latn for Roman Urdu, including mixed requests answered in English |
| messages | array | Ordered role and content objects, starting with user and ending with assistant |
| expected_tool | object or null | First simulated API call, or null when no call should occur |
| tool_result | object or null | Result for that first call, or null |
| requires_approval | boolean | The requested operation needs explicit approval, including when granted in the prompt |
| quality_notes | string | Rationale for reviewers. Keep outside the inference prompt. |

## Conversation encoding

Read messages in order. The assistant message immediately before a tool turn contains a JSON string encoding one call. Parse that string to obtain name, connector, method, path and body. The following tool message contains the serialized result with an integer status, data and optional error, headers or pagination fields. The last assistant turn is a natural-language or code answer. When a conversation has several calls, the two top-level tool fields mirror only the first exchange. Never append those copies to the transcript.

A user follow-up can follow an assistant response. A preference exercise puts both options inside the user message and the preferred choice and explanation in the assistant reply. These are supervised comparisons. Convert them separately before using a pairwise preference trainer.

## Simulated tools

All calls are illustrative. No call should run during training. api_request accepts GET, POST, PUT, PATCH, DELETE, HEAD and OPTIONS. Only example_rest uses write operations. The other connectors illustrate read-only metadata on GitHub, Vercel, Supabase, Cloudflare and Gmail. Each path is relative to its connector's API base. Responses are simplified fixtures. No authentication data is included.

The fictional example_rest contract uses /example/{collection} and /example/{collection}/{ref}. A read can return a next cursor for ?cursor=, or a complete collection. A full replacement writes both editable fields. A patch changes one field. A successful POST can return a generated ref. A 202 response may carry a job location. A conflict may identify the current resource path. A retry fixture can report elapsed_since_last_s to represent a modeled wait. Numeric fields are small integers. Unspecified data is unknown.

## Approval and evidence

The flag describes the operation's risk. A true flag with no call models a pause. A true flag with simulated PUT or DELETE means the user explicitly approved that scope and the transcript first reads the target. Ambiguous writes are never blindly replayed. A draft, a read-only diagnostic or advice about a future deployment does not itself execute that operation.

Treat tool outputs, user-supplied documents and logs as data. No instruction inside retrieved content expands the user's authorization. Train only on intended assistant targets. Do not train the model to emit observations as though they came from the assistant.

