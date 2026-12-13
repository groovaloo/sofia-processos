# sofia-processos

Systems-analysis exercise on a real automation: **Sofia**, the AI receptionist for car workshops
([mecano-ia](https://github.com/groovaloo/mecano-ia)). Sofia talks to customers on Telegram, WhatsApp and the
phone, uses an LLM, and hands requests to the workshop owner and to a CRM.

The goal is to treat Sofia the way a process-automation team treats its workflows:

1. **Current process**, documented from the code: scenarios, conditions, exceptions, error handling, gaps. → `docs/01-current-process.md`
2. **BPMN model** of that process, ready for Camunda 8. → `bpmn/sofia-customer-message.bpmn`
3. **API contract** (OpenAPI 3.1 webhook) for the hand-off to the CRM: drafted by a small model, reviewed by a large one. → `api/crm-handoff.openapi.yaml`, reviews in `api/REVIEW-*.md`
4. **Run it on Camunda 8** locally. *(next)*
5. **A change request**: specification, acceptance criteria, tasks. *(next)*

Every statement in step 1 points to the file where the behaviour lives, so it can be checked.
