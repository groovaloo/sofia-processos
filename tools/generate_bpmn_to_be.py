"""Gera bpmn/sofia-customer-message.bpmn (BPMN 2.0 + Camunda 8/Zeebe + coordenadas do desenho)."""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]

# id: (tipo, nome, x, y, extra)
W = {"task": (100, 80), "gw": (50, 50), "pgw": (50, 50), "start": (36, 36), "end": (36, 36)}
nodes = [
    ("Start", "start", "Customer message received", 152, 222, {}),
    ("G1", "gw", "Language known?", 245, 215, {}),
    ("T_lang", "task", "Show language buttons", 220, 60, {"job": "show-language-buttons"}),
    ("E_lang", "end", "Waiting for language", 372, 82, {}),
    ("G2", "gw", "Registration complete?", 345, 215, {}),
    ("T_hours", "task", "Check opening hours", 450, 200, {"job": "check-opening-hours"}),
    ("T_ai", "task", "Generate AI reply", 600, 200, {"job": "generate-ai-reply"}),
    ("T_fixed", "task", "Send fixed reply with workshop phone", 600, 60, {"job": "send-fixed-reply"}),
    ("T_alertAI", "task", "Alert owner: AI unavailable (max 1 per hour)", 750, 60, {"job": "alert-owner-ai-down"}),
    ("E_fixed", "end", "AI unavailable", 866, 82, {}),
    ("T_rules", "task", "Apply business rules (prices, bookings, alerts)", 750, 200, {"job": "apply-business-rules"}),
    ("G_voice", "gw", "Customer spoke?", 905, 215, {}),
    ("T_tts", "task", "Convert reply to speech", 1010, 60, {"job": "text-to-speech"}),
    ("T_send", "task", "Send reply", 1160, 200, {"job": "send-reply"}),
    ("E_reply", "end", "Reply sent", 1312, 222, {}),
    ("G3", "gw", "Audio during registration?", 345, 345, {}),
    ("T_askText", "task", "Ask customer to write", 320, 460, {"job": "ask-for-text"}),
    ("E_askText", "end", "Waiting for text", 352, 592, {}),
    ("T_validate", "task", "Validate field (name, phone, reason)", 450, 330, {"job": "validate-field"}),
    ("G4", "gw", "Field valid?", 605, 345, {}),
    ("T_again", "task", "Ask again", 580, 460, {"job": "ask-again"}),
    ("E_again", "end", "Waiting for correction", 612, 592, {}),
    ("T_save", "task", "Save field", 710, 330, {"job": "save-field"}),
    ("G5", "gw", "Last field (reason)?", 865, 345, {}),
    ("T_next", "task", "Ask next question", 840, 460, {"job": "ask-next-question"}),
    ("E_next", "end", "Waiting for next field", 872, 592, {}),
    ("P1", "pgw", "", 965, 345, {}),
    ("T_alert", "task", "Alert workshop owner (Telegram, n8n)", 1070, 290, {"job": "alert-owner"}),
    ("T_crm", "task", "Register contact in CRM (premium)", 1070, 400, {"job": "crm-register"}),
    ("P2", "pgw", "", 1215, 345, {}),
    ("T_thanks", "task", "Send thank-you message", 1320, 330, {"job": "send-thanks"}),
    ("E_reg", "end", "Customer registered", 1472, 352, {}),
]
B = ("B_err", "T_ai", 632, 182)  # boundary error event, top edge of T_ai

# id, from, to, nome, condição FEEL (None = default ou sem condição), waypoints
flows = [
    ("F1", "Start", "G1", "", None, [(188, 240), (245, 240)]),
    ("F2", "G1", "T_lang", "No", "default", [(270, 215), (270, 140)]),
    ("F3", "T_lang", "E_lang", "", None, [(320, 100), (372, 100)]),
    ("F4", "G1", "G2", "Yes", "=languageKnown", [(295, 240), (345, 240)]),
    ("F5", "G2", "T_hours", "Yes", "=registrationComplete", [(395, 240), (450, 240)]),
    ("F6", "T_hours", "T_ai", "", None, [(550, 240), (600, 240)]),
    ("F7", "T_ai", "T_rules", "", None, [(700, 240), (750, 240)]),
    ("F8", "B_err", "T_fixed", "", None, [(650, 182), (650, 140)]),
    ("F9", "T_fixed", "T_alertAI", "", None, [(700, 100), (750, 100)]),
    ("F9b", "T_alertAI", "E_fixed", "", None, [(850, 100), (866, 100)]),
    ("F10", "T_rules", "G_voice", "", None, [(850, 240), (905, 240)]),
    ("F11", "G_voice", "T_tts", "Yes", "=spokeByVoice", [(930, 215), (930, 100), (1010, 100)]),
    ("F12", "G_voice", "T_send", "No", "default", [(955, 240), (1160, 240)]),
    ("F13", "T_tts", "T_send", "", None, [(1110, 100), (1210, 100), (1210, 200)]),
    ("F14", "T_send", "E_reply", "", None, [(1260, 240), (1312, 240)]),
    ("F15", "G2", "G3", "No", "default", [(370, 265), (370, 345)]),
    ("F16", "G3", "T_askText", "Yes", "=isAudio", [(370, 395), (370, 460)]),
    ("F17", "T_askText", "E_askText", "", None, [(370, 540), (370, 592)]),
    ("F18", "G3", "T_validate", "No", "default", [(395, 370), (450, 370)]),
    ("F19", "T_validate", "G4", "", None, [(550, 370), (605, 370)]),
    ("F20", "G4", "T_again", "No", "default", [(630, 395), (630, 460)]),
    ("F21", "T_again", "E_again", "", None, [(630, 540), (630, 592)]),
    ("F22", "G4", "T_save", "Yes", "=fieldValid", [(655, 370), (710, 370)]),
    ("F23", "T_save", "G5", "", None, [(810, 370), (865, 370)]),
    ("F24", "G5", "T_next", "No", "default", [(890, 395), (890, 460)]),
    ("F25", "T_next", "E_next", "", None, [(890, 540), (890, 592)]),
    ("F26", "G5", "P1", "Yes", "=lastField", [(915, 370), (965, 370)]),
    ("F27", "P1", "T_alert", "", None, [(990, 345), (990, 330), (1070, 330)]),
    ("F28", "P1", "T_crm", "", None, [(990, 395), (990, 440), (1070, 440)]),
    ("F29", "T_alert", "P2", "", None, [(1170, 330), (1240, 330), (1240, 345)]),
    ("F30", "T_crm", "P2", "", None, [(1170, 440), (1240, 440), (1240, 395)]),
    ("F31", "P2", "T_thanks", "", None, [(1265, 370), (1320, 370)]),
    ("F32", "T_thanks", "E_reg", "", None, [(1420, 370), (1472, 370)]),
]

ins = {n[0]: [] for n in nodes}
outs = {n[0]: [] for n in nodes}
outs[B[0]] = []
for f in flows:
    outs[f[1]].append(f[0]); ins[f[2]].append(f[0])
default = {f[1]: f[0] for f in flows if f[4] == "default"}

tag = {"task": "bpmn:serviceTask", "gw": "bpmn:exclusiveGateway", "pgw": "bpmn:parallelGateway",
       "start": "bpmn:startEvent", "end": "bpmn:endEvent"}
p = []
for nid, kind, name, x, y, ex in nodes:
    attrs = f'id="{nid}" name="{escape(name)}"' if name else f'id="{nid}"'
    if nid in default:
        attrs += f' default="{default[nid]}"'
    body = []
    if "job" in ex:
        body.append(f'<bpmn:extensionElements><zeebe:taskDefinition type="{ex["job"]}" /></bpmn:extensionElements>')
    body += [f"<bpmn:incoming>{i}</bpmn:incoming>" for i in ins[nid]]
    body += [f"<bpmn:outgoing>{o}</bpmn:outgoing>" for o in outs[nid]]
    p.append(f'    <{tag[kind]} {attrs}>\n      ' + "\n      ".join(body) + f"\n    </{tag[kind]}>")
p.append(f'    <bpmn:boundaryEvent id="{B[0]}" name="Model unavailable" attachedToRef="{B[1]}">\n'
         f'      <bpmn:outgoing>F8</bpmn:outgoing>\n'
         f'      <bpmn:errorEventDefinition id="ErrDef" errorRef="Err_model" />\n    </bpmn:boundaryEvent>')
for fid, a, b, name, cond, _ in flows:
    nm = f' name="{name}"' if name else ""
    if cond and cond != "default":
        p.append(f'    <bpmn:sequenceFlow id="{fid}"{nm} sourceRef="{a}" targetRef="{b}">\n'
                 f'      <bpmn:conditionExpression xsi:type="bpmn:tFormalExpression">{escape(cond)}</bpmn:conditionExpression>\n'
                 f'    </bpmn:sequenceFlow>')
    else:
        p.append(f'    <bpmn:sequenceFlow id="{fid}"{nm} sourceRef="{a}" targetRef="{b}" />')

d = []
for nid, kind, name, x, y, ex in nodes:
    w, h = W[kind]
    extra = ' isMarkerVisible="true"' if kind == "gw" else ""
    lab = ""
    if kind in ("gw", "start", "end") and name:
        lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{x - 20}" y="{y + h + 5}" width="{w + 40}" height="27" /></bpmndi:BPMNLabel>'
        if kind == "gw" and nid in ("G1", "G2", "G_voice"):  # labels above, the flows go down/up
            lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{x - 25}" y="{y + h + 3}" width="{w + 50}" height="27" /></bpmndi:BPMNLabel>'
    d.append(f'      <bpmndi:BPMNShape id="{nid}_di" bpmnElement="{nid}"{extra}>'
             f'<dc:Bounds x="{x}" y="{y}" width="{w}" height="{h}" />{lab}</bpmndi:BPMNShape>')
d.append(f'      <bpmndi:BPMNShape id="{B[0]}_di" bpmnElement="{B[0]}"><dc:Bounds x="{B[2]}" y="{B[3]}" width="36" height="36" />'
         f'<bpmndi:BPMNLabel><dc:Bounds x="{B[2] + 40}" y="{B[3] - 22}" width="90" height="14" /></bpmndi:BPMNLabel></bpmndi:BPMNShape>')
for fid, a, b, name, cond, wps in flows:
    pts = "".join(f'<di:waypoint x="{x}" y="{y}" />' for x, y in wps)
    d.append(f'      <bpmndi:BPMNEdge id="{fid}_di" bpmnElement="{fid}">{pts}</bpmndi:BPMNEdge>')

xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"
  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xmlns:zeebe="http://camunda.org/schema/zeebe/1.0"
  xmlns:modeler="http://camunda.org/schema/modeler/1.0"
  id="Defs_sofia" targetNamespace="https://github.com/groovaloo/sofia-processos"
  modeler:executionPlatform="Camunda Cloud" modeler:executionPlatformVersion="8.6.0">
  <bpmn:error id="Err_model" name="Model unavailable" errorCode="MODEL_UNAVAILABLE" />
  <bpmn:process id="sofia-customer-message-to-be" name="Sofia: customer message (to-be, CR-001)" isExecutable="true">
{chr(10).join(p)}
  </bpmn:process>
  <bpmndi:BPMNDiagram id="Diagram">
    <bpmndi:BPMNPlane id="Plane" bpmnElement="sofia-customer-message-to-be">
{chr(10).join(d)}
    </bpmndi:BPMNPlane>
  </bpmndi:BPMNDiagram>
</bpmn:definitions>
'''
open(OUT, "w").write(xml)
print("ok", len(nodes), "nodes", len(flows), "flows")
