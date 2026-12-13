# Step 4: run the diagrams on Camunda 8

**Done 13/12/2026.** Camunda 8 Run 8.10.13 (the official single-machine package, Linux, 940 MB) on my own computer, no cloud account.

## How
```bash
# download (GitHub release camunda/camunda 8.10.13) and unpack to ~/camunda8
cd ~/camunda8/c8run-8.10.13 && ./start.sh        # stop with ./shutdown.sh
python3 tools/run_scenarios.py                   # as-is diagram
python3 tools/run_scenarios.py --to-be           # CR-001 diagram
```
Web tools while it runs: Operate (watch instances) http://localhost:8080/operate, Tasklist, login `demo` / `demo`.

## What the script does
Uses only the Camunda REST API v2 and the Python standard library:
1. **Deploy** the .bpmn file.
2. **Start one process instance per scenario**, with the gateway variables of that scenario (`languageKnown`, `registrationComplete`, `isAudio`, ...).
3. **Act as the job worker** for every service task: pick up the job, complete it. For "Generate AI reply" with `modelDown=true` it throws the BPMN error `MODEL_UNAVAILABLE`, to test the boundary event.
4. **Read the path** of each instance and compare with the expected end event.

## Result: 8 of 8 scenarios on both diagrams
| # | Scenario | Ends at |
|---|---|---|
| 1 | new customer, language unknown | Waiting for language |
| 2 | registered customer writes | Reply sent |
| 3 | registered customer speaks | Reply sent (through text-to-speech) |
| 4 | AI provider down | AI unavailable |
| 5 | audio during registration | Waiting for text |
| 6 | invalid phone | Waiting for correction |
| 7 | valid field, not last | Waiting for next field |
| 8 | last field | Customer registered (alert + CRM in parallel) |

**The only difference between the diagrams is scenario 4**, as CR-001 says:
- as-is: `T_ai -> B_err -> T_fixed -> E_fixed`
- to-be: `T_ai -> B_err -> T_fixed -> T_alertAI -> E_fixed`

## What this proves, and what it does not
- Proves: the BPMN is valid for Camunda 8, every FEEL condition and the error event work, the parallel gateway splits and joins.
- Does not prove: the real behaviour of Sofia. The workers here are stand-ins (no AI, no Telegram). In a real project, each job type would be a worker calling Sofia's code.

## Lesson learned
My first run hung for 2 minutes: the job-activation call long-polls by default. Fix: `requestTimeout: -1` (no waiting). Worth knowing when a worker "does nothing".
