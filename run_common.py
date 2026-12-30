import json
from groq import Groq
from calc import BASE, calculate

client = Groq()  # reads GROQ_API_KEY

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