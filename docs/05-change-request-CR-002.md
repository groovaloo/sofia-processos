# CR-002: CRM webhook with event id and signed timestamp

| | |
|---|---|
| Status | Proposed |
| Source | `x-known-gaps` in `api/crm-handoff.openapi.yaml`; review `api/REVIEW-2-draft.md` item 4 |
| Contract | `api/crm-handoff.openapi.yaml` → version 0.2.0 |
| Breaking change | **Yes** for receivers that check the signature (the signed text changes). Needs a transition period. |

## 1. Problem
- **Replay:** the signature covers only the body. Anyone who captures one request can send it again later and it still verifies.
- **Duplicates:** if the first attempt reaches the CRM but the answer is lost or times out, Sofia retries and the CRM creates the same note twice. The receiver cannot tell a retry from a new event.

## 2. To-be (contract)
Two new headers and one new body field:

| Where | Name | Value |
|---|---|---|
| Body | `evento_id` | UUID v4, created once per event; **the same on the retry** |
| Header | `X-Sofia-Timestamp` | Unix time in seconds when the request is sent (changes on retry) |
| Header | `X-Sofia-Assinatura` | `v2=` + HMAC-SHA256 of `"{timestamp}.{raw body}"` with the workshop secret |

Draft of the contract change (OpenAPI 3.1):

```yaml
components:
  schemas:
    CrmEvent:
      required: [evento_id, oficina, tipo, canal, data, nome, telefone, idioma, assunto, texto]
      properties:
        evento_id:
          type: string
          format: uuid
          description: Unique per event. A retry keeps the same value, so receivers can ignore repeats.
  parameters:
    SofiaTimestamp:
      name: X-Sofia-Timestamp
      in: header
      required: true
      schema: {type: integer, examples: [1797199500]}
      description: Unix seconds when the request was sent. Receivers reject requests older than 5 minutes.
```

## 3. Business rules
- **BR-1** `evento_id` is created when the event is created, not when it is sent. Retries reuse it.
- **BR-2** The receiver accepts a request only if `|now − timestamp| ≤ 300 s` and the `v2` signature matches.
- **BR-3** The receiver keeps the `evento_id`s it has seen for at least 24 h and answers **2xx without acting** on a repeat.
- **BR-4** Transition: for 30 days Sofia sends both signatures (`v1=` old, `v2=` new) in the same header, comma-separated. Then `v1` is removed.
- **BR-5** 4xx responses are **not** retried any more (a second identical request fails the same way); 5xx and network errors keep one retry.

## 4. Acceptance criteria
- **AC-1** *Given* a new event, *when* Sofia sends it, *then* the body has a UUID `evento_id` and the headers carry a timestamp and a `v2=` signature that a reference receiver verifies.
- **AC-2** *Given* the first attempt timed out, *when* Sofia retries, *then* the `evento_id` is the same and the timestamp and signature are new.
- **AC-3** *Given* a captured request, *when* it is replayed 10 minutes later, *then* the reference receiver rejects it (timestamp too old).
- **AC-4** *Given* the CRM already processed an `evento_id`, *when* the same event arrives again, *then* it answers 2xx and creates no second note.
- **AC-5** *Given* the CRM answers 400, *when* Sofia gets it, *then* she does **not** retry and logs a warning.
- **AC-6** *Given* the transition period, *when* an old receiver checks `v1`, *then* it still verifies.

## 5. Edge cases
- **E-1** Server clocks out of sync: 5 minutes of tolerance; document that Sofia's server uses NTP.
- **E-2** Timestamp and body must be signed exactly as sent: the receiver must not re-serialise the JSON before checking.
- **E-3** HubSpot integration (not webhook): add `evento_id` to the note text, so duplicates can at least be spotted. Full de-duplication there is out of scope.

## 6. Tasks
| # | Task | Who |
|---|---|---|
| T1 | Contract: bump to 0.2.0 with the fields above; mark `v1` as deprecated | Analyst |
| T2 | `crm.py`: create `evento_id` in `evento()`; sign `"{ts}.{body}"`; send both signatures during transition; no retry on 4xx | Developer |
| T3 | Reference receiver (n8n flow or 30-line script) that checks time, signature and duplicates | Developer |
| T4 | Tests for AC-1 to AC-6 | Developer + QA |
| T5 | Notify workshops that use the webhook: new headers, 30-day transition, example code | Analyst |
| T6 | After 30 days: remove `v1` | Developer |
