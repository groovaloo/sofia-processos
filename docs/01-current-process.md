# 1. Current process: customer contact with Sofia

Source: mecano-ia, main branch (commit fa14dc6). File references in brackets.
Scope: one customer message, from arrival on any channel to the reply and the hand-offs. The owner's own menu is out of scope.

## 1.1 Actors and systems
| Actor / system | Role |
|---|---|
| Customer | Writes or speaks on Telegram, WhatsApp or phone |
| Channel adapter | Receives the message, shows the replies; no business rules [`main.py`, `whatsapp.py`, `telefone.py`] |
| Sofia core | Language choice, data collection, AI conversation, guard rules [`atendimento.py`, `conversa.py`] |
| LLM service | Generates the free-text reply (OpenAI or a local model) [`sofia_brain.py`, `modelo.py`] |
| Workshop owner | Receives alerts on Telegram and calls the customer back |
| n8n / CRM (premium) | Receives the same alerts; the CRM only gets new contacts and notes [`notifications.py`, `crm.py`] |

## 1.2 Main flow (happy path)
1. **Message arrives.** The channel passes the text (or audio) and a customer id. The id prefix tells the channel (`wa…` WhatsApp, `tel…` phone, otherwise Telegram) [`crm.py: canal`].
2. **Language known?** If not, Sofia shows two buttons, Portuguese / English, and stops [`atendimento.py: atender`, step 1].
3. **Registration complete?** Sofia needs three fields, collected in a fixed order, **without AI** [`deterministic_flow.py`]:
   name → phone → reason for contact.
4. **Registration finished** → owner alert "NEW REQUEST" with the three fields, and a "new request" event to n8n and the CRM [`notifications.py: avisar_pedido_novo`].
5. **Free conversation.** Language detected again from the text; the message goes to the AI with the last 6 messages and the context *open / closed now* [`conversa.py: responder`, `horario.py`].
6. **Guard rules** on the AI reply before it is sent [`sofia_rules.py: aplica_regras_finas`] (see 1.4).
7. **Reply sent**: as text, or as voice if the customer spoke.

## 1.3 Decision points (future BPMN gateways)
| # | Question | Yes | No |
|---|---|---|---|
| G1 | Language stored for this customer? | continue | show language buttons, end |
| G2 | Name, phone and reason all stored? | free conversation | next registration question |
| G3 | Message is audio during registration? | ask for text, end | validate the field |
| G4 | Field valid? (name ≥ 3 chars; phone ≥ 9 digits) | save, next question | ask again |
| G5 | Workshop open now? (weekly hours, national holidays incl. Easter, municipal holiday) | context OPEN | context CLOSED |
| G6 | AI model available? | AI reply | fixed message with the workshop phone |
| G7 | Customer spoke by voice and text-to-speech available? | voice reply | text reply |

## 1.4 Business rules applied to every AI reply (customer side only)
Checked in this order; the first that matches decides the reply.
1. **No invented prices.** If the reply contains an amount (e.g. "100 €", "from 50", "between 80 and 120"), it is replaced by: prices depend on the vehicle, call the workshop.
2. **No bookings.** If the reply claims a booking was made, it is replaced by "I cannot confirm appointments; the team will contact you", and the owner gets a "BOOKING REQUEST" alert.
3. **Alerts.** Complaint words → "COMPLAINT" alert; booking or "call me" words → "CONTACT REQUEST" alert. The reply itself is not changed.
4. **No promise of a call without contact data.** If the reply promises a call and name or phone are missing, it is replaced by a request for the missing data.
5. **Address.** If the customer asks where the workshop is, the reply is the stored address.
6. Markdown is stripped from every reply (channels show plain text).

**Alert throttling:** at most one conversation alert per customer every 12 hours; the "new request" alert also starts that 12-hour window [`notifications.py`].

## 1.5 Exceptions and error handling
| Situation | Current behaviour |
|---|---|
| Audio cannot be transcribed | "I couldn't understand the audio, please repeat" |
| Speech-to-text not configured | "Right now I can only answer written messages" |
| Empty message | Fixed reply "No message received" |
| AI provider down / no network | Fixed reply with the workshop phone; error logged [`conversa.py`] |
| n8n unreachable | 2 attempts, 1 s apart; never stops the conversation; customer text not logged |
| CRM unreachable | Logged; never stops the conversation; CRM only receives, never reads or deletes |
| Owner's Telegram not configured | Alert not sent; error logged |

## 1.6 Gaps found (questions an analyst would raise)
1. **AI down is silent for the owner.** The customer gets the phone number, but no alert is sent, so the owner does not know customers are being turned away. *Proposal: alert once per hour while the model is unavailable.*
2. **The 12-hour alert window lives in memory.** A restart resets it, so a customer can trigger a second alert after a deploy. Acceptable today; must be stated.
3. **Rule 4 false positive.** The word "contacto" (contact) also appears in harmless replies ("our contact is…"), which can wrongly replace the reply with a request for data.
4. **Rule order hides the address.** If a reply promises a call and data are missing, rule 4 wins over rule 5, so a customer asking for the address may get a data request instead.
5. **Phone validation is minimal.** Any 9 digits pass; no country code check, no duplicate check (the CRM de-duplicates later, only in the premium plan).
6. **Price rule is all-or-nothing.** Any amount in the reply replaces the whole reply, even a harmless one (e.g. "parking costs 2 euros").
7. **Alerts are always in Portuguese**, also for English-speaking customers (owner-facing, so probably fine; to confirm with the business).

These gaps feed step 5 (change request).
