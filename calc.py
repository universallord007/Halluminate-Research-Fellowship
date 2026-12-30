BASE = dict(revenue=1000, cogs_pct=0.60, opex=200, dep=30, tax=0.25,
            capex=50, wc=20, r=0.10, g=0.03, net_debt=300, price=900)

def calculate(x):
    gross = x["revenue"] * (1 - x["cogs_pct"])
    op = gross - x["opex"] - x["dep"]
    after_tax = op * (1 - x["tax"])
    fcf = after_tax + x["dep"] - x["capex"] - x["wc"]
    value = fcf * (1 + x["g"]) / (x["r"] - x["g"])
    equity = value - x["net_debt"]
    return {"gross_profit": gross, "operating_profit": op,
            "after_tax_profit": after_tax, "fcf": fcf,
            "company_value": value, "equity_value": equity,
            "decision": "BUY" if equity >= x["price"] else "REJECT"}