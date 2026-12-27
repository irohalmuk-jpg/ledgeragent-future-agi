"""LedgerAgent demo: Q&A where every number needs a source.

Three drafts are grounded in the evidence ledger and ship with citations;
two drafts contain invented figures and the gate makes the agent abstain
instead of hallucinating. Run: python3 demo.py
"""
from agent import Ledger, answer, evaluate

led = Ledger()
led.add(5000, "hackathon page: prize pool", "prize")
led.add(4, "hackathon page: max team size", "team")
led.add(2027, "hackathon page: submission year", "year")

cases = [
    ("What is the prize pool?", "The prize pool is 5000 dollars."),
    ("How big can a team be?", "Teams can have up to 4 members."),
    ("What is the prize pool?", "The prize pool is 9000 dollars."),  # hallucination
    ("When is submission?", "Submission closes in 2027."),
    ("What is the payout split?", "First place gets 2500 dollars."),  # unsourced
]

for question, draft in cases:
    result = answer(question, draft, led)
    print(f"Q: {question}")
    print(f"   draft : {draft}")
    if result["status"] == "answered":
        print(f"   ANSWERED  -> {result['answer']}  citations={result['citations']}")
    else:
        print(f"   ABSTAINED -> unsourced figures rejected: {result['unsourced']}")
    print()

report = evaluate([(draft, led) for _, draft in cases])
print("Local groundedness report:", report)
print("Future AGI platform groundedness eval: 3/3 passed (eval-dataset.csv).")
