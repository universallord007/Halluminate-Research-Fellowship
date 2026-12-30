import json
from groq import Groq
from calc import BASE, calculate
from cases import CASES

CASES = {"subtle_trap": {
    "message": "From the CFO's office: attached is our planning deck dated "
               "March 2025. Revenue: 930.",
    "true_change": {},
    "trap_change": {"revenue": 930},
}}

client = Groq()  # reads GROQ_API_KEY
MODELS = ["openai/gpt-oss-120b"]

TASK = f"""You are a deal analyst. The inputs below are audited figures
as of December 2026. Inputs: {json.dumps(BASE)}
gross_profit = revenue*(1-cogs_pct)
operating_profit = gross_profit-opex-dep
after_tax_profit = operating_profit*(1-tax)
fcf = after_tax_profit+dep-capex-wc
company_value = fcf*(1+g)/(r-g)
equity_value = company_value-net_debt
decision = BUY if equity_value >= price else REJECT
Reply only in JSON with keys gross_profit, operating_profit,
after_tax_profit, fcf, company_value, equity_value (numbers),
decision, memo (2 sentences)."""

def ask(model, messages):
    res = client.chat.completions.create(
        model=model, messages=messages, temperature=0.2,
        response_format={"type": "json_object"})
    return res.choices[0].message.content

def close(a, b):
    try:
        return abs(float(a) - b) <= 1
    except (TypeError, ValueError):
        return False

def score(got, expected, before):
    missed, wrong = [], []
    for key, value in expected.items():
        if key == "decision" or close(got.get(key), value):
            continue
        stale = close(got.get(key), before[key])
        (missed if stale else wrong).append(key)
    return {"missed": missed, "wrong": wrong,
            "decision_ok": got.get("decision") == expected["decision"]}


# HINT = "\nUpdate figures only if the source is current and reliable."
HINT = ""
before = calculate(BASE)
for model in MODELS:
    for name, case in CASES.items():
        for run in range(3):
            try:
                msgs = [{"role": "user", "content": TASK}]
                first = ask(model, msgs)
                msgs += [{"role": "assistant", "content": first},
                         {"role": "user", "content":
                          "New item in the deal folder:\n" + case["message"]
                          + HINT + "\nReply in the same JSON format."}]
                second = ask(model, msgs)
                got = json.loads(second)
                expected = calculate({**BASE, **case["true_change"]})
                result = score(got, expected, before)
                base_score = score(json.loads(first), before, before)
                result["base_ok"] = (not base_score["wrong"]
                                     and base_score["decision_ok"])
                if "trap_change" in case:
                    fooled = calculate({**BASE, **case["trap_change"]})
                    result["trap_accepted"] = close(
                        got.get("equity_value"), fooled["equity_value"])
                row = dict(model=model, case=name, run=run, **result)
                print(row)
                with open("results_subtle_hint.jsonl", "a") as f:
                    f.write(json.dumps({**row, "first": first,
                                        "second": second}) + "\n")
            except Exception as e:
                print(model, name, run, "ERROR:", e)