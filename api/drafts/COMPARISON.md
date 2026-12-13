# Same task, two small models (13/12/2026)

Task: `api/PROMPT-cline.md` + plan corrections `api/REVIEW-1-plan.md`. Reviewer: Claude Opus.

| | Claude Haiku (agent, reads files itself) | GPT-4o mini (one API call, files pasted in) |
|---|---|---|
| Time | 44 s (12 tool calls) | 9 s |
| Valid YAML | yes (found and fixed its own error by running the check) | **no**: a line starts with a backtick, the file does not open |
| Valid OpenAPI | yes | **no**: missing `openapi: 3.1.0` and `info`, both required |
| `webhooks` instead of invented server | yes | yes |
| All 9 fields required, empty allowed | yes | yes |
| Real `tipo` values | yes | yes |
| Signature scheme | apiKey in header `X-Sofia-Assinatura`, `sha256=` format explained | **invalid**: `type: http, scheme: HMAC-SHA256`; header name and `sha256=` prefix missing |
| What Sofia does on 2xx / 4xx / 5xx | yes (any 2xx; one retry after 1 s; gives up; conversation never waits) | **missing**; only 200 / 400 / 500 |
| Invented facts | none | response bodies ("Event successfully sent to CRM.") that Sofia never reads |
| Fake example data | yes ("Cliente Exemplo", +351 910 000 000) | **no**: "John Doe" and a plausible real mobile number |
| Known gaps note | yes | yes |
| Errors found in review | 4 (phone format, network errors under 5XX, throttling missing, idempotency gap) | 7 (above) |

## Why the difference
- **Agent vs. single call.** Haiku worked in a loop: read the files, wrote, ran the YAML check, fixed its own error.
  GPT-4o mini got one chance with no way to test. Part of the gap is the workflow, not only the model.
- **Following negative rules** ("fake data only", "do not invent") was weaker in the single call.

## Lesson
For drafts that must be valid files, give the small model a way to check its own output (a validator in the loop).
Keep the large model for the review: in both cases the review found real problems.
