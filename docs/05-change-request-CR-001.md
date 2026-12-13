# CR-001: Alert the workshop owner when the AI is unavailable

| | |
|---|---|
| Status | Proposed |
| Source | Gap 1 in `01-current-process.md` §1.6 |
| Process | `sofia-customer-message` (boundary event "Model unavailable" on "Generate AI reply") |
| To-be diagram | `bpmn/sofia-customer-message-to-be.bpmn` |

## 1. Problem
When the AI provider is down, Sofia sends the customer a fixed reply with the workshop phone and logs an error
[`conversa.py: responder`, `except ModeloIndisponivel`]. Nobody tells the owner. During an outage the owner
does not know that customers are being turned away, and does not expect extra phone calls.

## 2. As-is
`Generate AI reply` → error *Model unavailable* → `Send fixed reply with workshop phone` → end *AI unavailable*.

## 3. To-be
`Generate AI reply` → error *Model unavailable* → `Send fixed reply with workshop phone` → **`Alert owner: AI unavailable`** → end.
The customer reply stays first: the alert must never delay or block it.

## 4. Business rules
- **BR-1** One alert per workshop when the outage starts, then at most **one per hour** while it lasts.
- **BR-2** The alert says: AI unavailable since HH:MM; customers affected so far (count); customers got the workshop phone. No customer data in the alert.
- **BR-3** When the AI answers again after an alert, send one **"AI back"** alert with the total of affected customers.
- **BR-4** The alert goes to the same places as other alerts (owner's Telegram, n8n). **Not to the CRM**: it is not about a customer.
- **BR-5** If the alert itself fails, log it and continue. Same rule as all alerts today.

## 5. Acceptance criteria
- **AC-1** *Given* the AI is down and no alert was sent in the last hour, *when* a customer writes, *then* the customer gets the fixed reply **and** the owner gets one "AI unavailable" alert.
- **AC-2** *Given* an alert was sent 20 minutes ago, *when* three more customers write, *then* each gets the fixed reply and **no** new alert is sent; the count reaches 4.
- **AC-3** *Given* the last alert was 61 minutes ago and the AI is still down, *when* a customer writes, *then* a new alert is sent with the updated count.
- **AC-4** *Given* an "AI unavailable" alert was sent, *when* the AI answers successfully, *then* one "AI back" alert is sent, and the counter and timer reset.
- **AC-5** *Given* the owner's Telegram is unreachable, *when* the alert is sent, *then* the customer still gets the fixed reply in the usual time and the failure is logged.
- **AC-6** *Given* two workshops share the same server, *when* the AI is down, *then* each owner gets an alert only about their own workshop.

## 6. Edge cases
- **E-1** Outage on the **owner's own** conversation (role "patrão"): no alert to the owner about it. The owner already sees the error.
- **E-2** Server restart during an outage: the hourly timer is in memory and resets, so at most one extra alert. Acceptable (same as gap 2); state it.
- **E-3** Very short outage (one failed call, then success): sends "unavailable" then "back". Accepted for now; see Q-1.
- **E-4** Local model (`LLM_URL`) down instead of OpenAI: same behaviour; the alert says "AI", not the provider.

## 7. Out of scope
Automatic switch to a backup model; status page; alerts by email or SMS.

## 8. Open questions (for the business)
- **Q-1** Should a single failed call alert at all, or only after 2 failures in 5 minutes? (avoids noise from short blips)
- **Q-2** Is one hour the right interval for repeat alerts?

## 9. Tasks
| # | Task | Who |
|---|---|---|
| T1 | Update BPMN: add "Alert owner: AI unavailable" after the fixed reply (done in to-be diagram) | BPM engineer |
| T2 | `notifications.py`: `avisar_ia_indisponivel(oficina)` and `avisar_ia_de_volta(oficina)`, per-workshop counter and timer (BR-1 to BR-4) | Developer |
| T3 | `conversa.py`: call T2 after the fixed reply on `ModeloIndisponivel`, only for customers (E-1); call "back" on the first success after an outage | Developer |
| T4 | Tests for AC-1 to AC-6, with the model and Telegram mocked | Developer + QA |
| T5 | Check in a test workshop: stop the model, send messages, confirm alerts and timing | QA |
| T6 | Update `01-current-process.md` (§1.5 and remove gap 1) | Analyst |
