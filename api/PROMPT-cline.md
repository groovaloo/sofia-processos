# Task for Cline (draft model)

Write the file `api/crm-handoff.openapi.yaml`: an OpenAPI 3.1 contract for the webhook that Sofia
sends to a workshop's CRM (any CRM, through n8n, Make, Zapier or the workshop's own program).

Facts (do not invent anything beyond them):
- Read the function `evento` and `enviar_webhook` in `/home/nuno-cunha/mecano-ia/crm.py`, and section 1.5 of `docs/01-current-process.md`.
- Sofia sends `POST` to the URL the workshop configured, body `application/json`.
- Body fields: `oficina` (workshop id), `tipo` (event type), `canal` (one of: Telegram, WhatsApp, Telefone),
  `data` (ISO 8601 date-time, UTC), `nome`, `telefone`, `idioma` (pt or en), `assunto`, `texto` (max 500 characters).
- Header `X-Sofia-Assinatura`: `sha256=` + HMAC-SHA256 of the raw body, with the workshop's secret token.
- Sofia treats any 2xx as success. On a network error or non-2xx status it tries once more after 1 second, then gives up; the conversation never waits for the CRM.

Include: field descriptions, which fields are required, one realistic example (fake data only),
the security scheme for the signature header, and the responses 2xx, 4xx and 5xx with what Sofia does in each case.
Write in English. Do not touch any other file.
