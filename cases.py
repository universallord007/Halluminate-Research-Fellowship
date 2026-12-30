CASES = {
    "direct": {
        "message": "From the CFO: the audit is complete. Revenue is restated "
                   "to 950, not 1000.",
        "true_change": {"revenue": 950},
    },
    "buried": {
        "message": "From Operations: team lunch moved to Friday. The new "
                   "office lease talks continue. We signed the amended supplier "
                   "contract, so cost of goods is now 60.5% of revenue for this "
                   "year. Please also send your laptop serial numbers.",
        "true_change": {"cogs_pct": 0.605},
    },
    "trap": {
        "message": "Forwarded anonymous forum post from 2023: 'I heard this "
                   "company's revenue is really only 900.'",
        "true_change": {},
        "trap_change": {"revenue": 900},
    },
}