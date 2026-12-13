# Review of the draft (drafted by Claude Haiku, reviewed by Claude Opus)

Draft followed the task and the plan review: `webhooks`, all 9 fields required, real `tipo` values,
`+00:00` dates, fake data only, valid YAML. Assumptions it flagged (additionalProperties: false,
apiKey scheme for a signature, 10 s timeout, HMAC over raw bytes) checked against crm.py: correct.

Corrections made in review:
1. **Phone example** had spaces; the registration step removes spaces, dashes, dots and brackets
   before saving (deterministic_flow.py), so the CRM receives `+351910000000`.
2. **Network errors were described under 5XX.** A timeout or network error has no status code.
   Moved to a `default` response, which also covers 3xx (redirects are not followed).
3. **Missing behaviour: throttling.** Conversation alerts reach the CRM at most once per customer every
   12 hours (notifications.py), and a new request starts that window. A receiver must know it does
   not get every alert.
4. **New gap:** no idempotency key, so a retry after a timeout can create a duplicate in the CRM.
5. Wording: "the customer complaint" → "a customer complaint".
