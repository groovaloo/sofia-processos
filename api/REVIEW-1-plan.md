# Review of the Cline plan (reviewer: Claude), before Act mode

Good: facts match crm.py (fields, POST, signature header, 2xx = success, one retry after 1 s, the conversation never waits, CRM only adds). One file only. Assumptions flagged.

Apply these 4 corrections, then write the file:

1. **Required fields.** `evento` always sends all 9 keys; some may be empty strings. So all 9 are `required`.
   Mark `nome`, `telefone`, `assunto`, `texto` as "may be empty" (allow `""`), instead of optional.
2. **Use the OpenAPI 3.1 `webhooks` object**, not `paths` + an invented server URL. Sofia is the caller and
   the URL is whatever the workshop configures, which is exactly what `webhooks` is for. Name it `crmEvent`.
3. **`tipo` values come from the code; do not invent `pedido_novo`.** Today `tipo` is a free-text label in Portuguese.
   Values sent now: `"Pedido novo"`, `"PEDIDO DE MARCAÇÃO: falta combinar o dia e a hora."`,
   `"RECLAMAÇÃO DE UM CLIENTE."`, `"O CLIENTE PEDE MARCAÇÃO OU CONTACTO."` (notifications.py, sofia_rules.py).
   Keep `type: string`, list these in the description, and use `"Pedido novo"` in the example.
4. **`data` format.** Python `isoformat()` gives `+00:00`, not `Z` (e.g. `2026-12-13T20:45:00+00:00`). Use that in the example.

Also add a short `x-known-gaps` note at the top level (for step 5, not to be fixed now):
- no timestamp or event id in the signed body, so a captured request could be replayed;
- `tipo` is a Portuguese label, not a stable code;
- 4xx errors are retried, although a second identical request will usually fail the same way.
