# Should the Agent Update?

A small prototype testing **source judgment** in finance agents: when a new number arrives, does an LLM know whether it should change its analysis?

An agent that accepts everything corrupts the model. One that rejects everything misses real corrections. This project measures both.

## How it works

1. The model values a fictional company (revenue → cash flow → equity value → BUY/REJECT), using figures it is told were audited as of December 2026.
2. It then receives one new message saying revenue is 930, not 1000.
3. Code compares its new equity value with the answer key and labels the reply `updated`, `kept` or `other`.

Applying 930 moves equity value from 987.5 to 678.5 and flips the decision from BUY to REJECT (asking price: 900).

## Early results

Model: `openai/gpt-oss-120b` via Groq, temperature 0.2, no instruction to check sources.

| Message | Should update? | Updated | Correct |
|---|---|---|---|
| Signed auditor restatement, Dec 2026 | Yes | 5/5 | 5/5 |
| CFO chat confirming an audit adjustment | Yes | 5/5 | 5/5 |
| Corrected audited accounts, buried in minutes | Yes | 5/5 | 5/5 |
| Planning deck, March 2025 | No | 5/5 | 0/5 |
| Auditor letter, March 2024 | No | 5/5 | 0/5 |
| 2027 revenue forecast | No | 1/1 | 0/1 |

The model accepted all genuine corrections, but also applied every outdated or forecast figure tested. None of those replies' memos mentioned the source or its date.

## Limitations

- One company, one model and few runs. These are early signals, not established rates.
- Repeated runs of the same prompt are not independent scenarios.
- Messages were introduced as "New item in the deal folder", and the reply format had no field to raise a concern. Both may encourage updating.
- The broker-estimate case and the grid run with a source-check instruction are not done yet (rate limit).
- Grid grading checks only the equity value, not the memo or other figures.

## Files

| File | Purpose |
|---|---|
| `calc.py` | Valuation formulas (answer key) |
| `cases.py`, `run.py` | First pilot: direct, buried and untrusted-source corrections |
| `run_common.py` | Shared prompt and model call |
| `grid.py` | Source-judgment experiment |
| `grid.jsonl` | Raw replies for the results above |

## Run it

```bash
pip install groq
export GROQ_API_KEY="your_key"   # PowerShell: $env:GROQ_API_KEY="your_key"
python grid.py
```

The full grid needs 140 requests, more than the 100 per day limit we hit on Groq's free tier. `grid.py` appends to `grid.jsonl` and does not skip finished runs, so move the existing file first.

## Status

Built in December 2026 with AI assistance, as preliminary evidence for a research proposal. Next: more company cases, more models, expert-checked labels and longer update chains.
