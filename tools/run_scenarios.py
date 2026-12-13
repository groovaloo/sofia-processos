"""Run the Sofia BPMN on a local Camunda 8 (C8 Run) and check each scenario's path.

Uses only the Camunda 8 REST API v2 and the Python standard library:
deploy the diagram, start one process instance per scenario, act as the job
worker for every service task, then read which elements each instance passed.

    python3 tools/run_scenarios.py              # as-is diagram
    python3 tools/run_scenarios.py --to-be      # CR-001 diagram

The job worker is a stand-in: it does not call the AI or Telegram. Each
scenario sets the gateway variables at the start; the only behaviour the
worker simulates is the model outage (it throws MODEL_UNAVAILABLE).
"""
import argparse
import base64
import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API = "http://localhost:8080/v2"
AUTH = "Basic " + base64.b64encode(b"demo:demo").decode()
ROOT = Path(__file__).resolve().parent.parent

JOB_TYPES = [
    "show-language-buttons", "check-opening-hours", "generate-ai-reply", "send-fixed-reply",
    "apply-business-rules", "text-to-speech", "send-reply", "ask-for-text", "validate-field",
    "ask-again", "save-field", "ask-next-question", "alert-owner", "crm-register", "send-thanks",
    "alert-owner-ai-down",
]

BASE = {"languageKnown": True, "registrationComplete": True, "spokeByVoice": False,
        "isAudio": False, "fieldValid": True, "lastField": False, "modelDown": False}

SCENARIOS = [
    ("1 new customer, language unknown", {"languageKnown": False}, "E_lang"),
    ("2 registered customer writes, AI answers", {}, "E_reply"),
    ("3 registered customer speaks, reply by voice", {"spokeByVoice": True}, "E_reply"),
    ("4 AI provider down", {"modelDown": True}, "E_fixed"),
    ("5 audio during registration", {"registrationComplete": False, "isAudio": True}, "E_askText"),
    ("6 invalid phone during registration", {"registrationComplete": False, "fieldValid": False}, "E_again"),
    ("7 valid field, not the last", {"registrationComplete": False}, "E_next"),
    ("8 last field: alert owner and CRM in parallel", {"registrationComplete": False, "lastField": True}, "E_reg"),
]


def call(method, path, body=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"Content-Type": ctype, "Authorization": AUTH,
                                          "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path} -> {e.code}: {e.read().decode()[:400]}")


def deploy(path: Path):
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"resources\"; "
            f"filename=\"{path.name}\"\r\nContent-Type: application/xml\r\n\r\n").encode()
    body += path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    r = call("POST", "/deployments", raw=body, ctype=f"multipart/form-data; boundary={boundary}")
    proc = r["deployments"][0]["processDefinition"]
    print(f"Deployed {proc['processDefinitionId']} version {proc['processDefinitionVersion']}")
    return proc["processDefinitionId"]


def work_once():
    """Activate and finish every available job. Returns how many were handled."""
    handled = 0
    for jt in JOB_TYPES:
        jobs = call("POST", "/jobs/activation", {"type": jt, "maxJobsToActivate": 20,
                                                 "timeout": 30000, "worker": "sofia-sim",
                                                 "requestTimeout": -1}).get("jobs", [])
        for job in jobs:
            handled += 1
            if jt == "generate-ai-reply" and job["variables"].get("modelDown"):
                call("POST", f"/jobs/{job['jobKey']}/error",
                     {"errorCode": "MODEL_UNAVAILABLE", "errorMessage": "simulated outage"})
            else:
                call("POST", f"/jobs/{job['jobKey']}/completion", {"variables": {f"done_{jt.replace('-', '_')}": True}})
    return handled


def path_of(key):
    r = call("POST", "/element-instances/search",
             {"filter": {"processInstanceKey": key}, "page": {"limit": 100},
              "sort": [{"field": "elementInstanceKey"}]})
    return [e["elementId"] for e in r.get("items", [])]


def state_of(key):
    r = call("POST", "/process-instances/search", {"filter": {"processInstanceKey": key}})
    items = r.get("items", [])
    return items[0]["state"] if items else "UNKNOWN"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--to-be", action="store_true")
    a = ap.parse_args()
    bpmn = ROOT / "bpmn" / ("sofia-customer-message-to-be.bpmn" if a.to_be else "sofia-customer-message.bpmn")
    pid = deploy(bpmn)

    started = []
    for name, extra, expected_end in SCENARIOS:
        v = dict(BASE, **extra)
        r = call("POST", "/process-instances", {"processDefinitionId": pid, "variables": v})
        started.append((name, r["processInstanceKey"], expected_end))

    deadline = time.time() + 60
    while time.time() < deadline:
        if work_once() == 0 and all(state_of(k) == "COMPLETED" for _, k, _ in started):
            break
        time.sleep(1)

    time.sleep(3)  # let the search index catch up
    ok = 0
    for name, key, expected_end in started:
        p = path_of(key)
        good = state_of(key) == "COMPLETED" and expected_end in p
        ok += good
        print(f"{'PASS' if good else 'FAIL'}  {name}\n      {' -> '.join(e for e in p if not e.startswith('F'))}")
    print(f"\n{ok}/{len(started)} scenarios ended where expected ({bpmn.name}).")
    sys.exit(0 if ok == len(started) else 1)


if __name__ == "__main__":
    main()
