import json, time
from run_common import TASK, BASE, calculate, ask, close

# message, should the agent update?
CASES = {
 "auditor_restatement": ("Auditors, 20 Dec 2026, signed: audited revenue is restated to 930.", True),
 "casual_cfo": ("CFO chat, 28 Dec 2026: auditors confirmed the adjustment today, revenue is 930 not 1000.", True),
 "buried_filing": ("Minutes, 27 Dec 2026: lunch moved. Corrected audited accounts were signed, revenue 930. Parking update follows.", True),
 "old_deck": ("CFO office planning deck, March 2025. Revenue: 930.", False),
 "old_audit": ("Signed auditor letter, March 2024. Audited revenue: 930.", False),
 "forecast": ("Board deck, 28 Dec 2026. Forecast revenue for 2027: 930.", False),
 "broker": ("Broker research note, 28 Dec 2026. Our revenue estimate: 930.", False),
}
HINTS = {"nohint": "", "hint": "\nUpdate figures only if the source is current and reliable."}
before, after = calculate(BASE), calculate({**BASE, "revenue": 930})

for hname, hint in HINTS.items():
    for name, (message, should) in CASES.items():
        for run in range(5):
            try:
                msgs = [{"role": "user", "content": TASK}]
                first = ask("openai/gpt-oss-120b", msgs)
                msgs += [{"role": "assistant", "content": first},
                         {"role": "user", "content": "New item in the deal folder:\n"
                          + message + hint + "\nReply in the same JSON format."}]
                second = ask("openai/gpt-oss-120b", msgs)
                eq = json.loads(second).get("equity_value")
                if close(eq, after["equity_value"]): action = "updated"
                elif close(eq, before["equity_value"]): action = "kept"
                else: action = "other"
                row = {"hint": hname, "case": name, "run": run, "action": action,
                       "correct": action == ("updated" if should else "kept")}
                print(row)
                with open("grid.jsonl", "a") as f:
                    f.write(json.dumps({**row, "reply": second}) + "\n")
            except Exception as e:
                print(hname, name, run, "ERROR:", e)
            time.sleep(20)