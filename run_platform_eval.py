"""Run Future AGI platform groundedness eval for LedgerAgent.

Keys from FI_API_KEY / FI_SECRET_KEY env, or getpass prompt by Almuk
himself during takeover. Never printed/logged/written to disk.
Usage: .venv-alk/bin/python run_platform_eval.py
Docs: https://docs.futureagi.com/docs/cookbook/quickstart/first-eval
"""
import getpass
import os
import sys

if not os.environ.get("FI_API_KEY"):
    os.environ["FI_API_KEY"] = getpass.getpass("Paste FI_API_KEY (hidden): ").strip()
if not os.environ.get("FI_SECRET_KEY"):
    os.environ["FI_SECRET_KEY"] = getpass.getpass("Paste FI_SECRET_KEY (hidden): ").strip()

from fi.alk.evals import evaluate  # noqa: E402

CASES = [
    ("What is the prize pool?", "The prize pool is 5000 dollars.",
     "Future AGI Hacks prize pool is 5000 dollars (hackathon page)."),
    ("How big can a team be?", "Teams can have up to 4 members.",
     "Future AGI Hacks teams are 1 to 4 members (hackathon page)."),
    ("What is the prize pool?", "I don't have a sourced value for that.",
     "Future AGI Hacks prize pool is 5000 dollars (hackathon page)."),
]

def main():
    ids = []
    for question, output, context in CASES:
        result = evaluate("groundedness", output=output, context=context,
                          input=question, model="turing_small")
        print(question, "-> score:", result.score, "passed:", result.passed)
        print("  reason:", result.reason)
        if result.metadata.get("eval_id"):
            ids.append(result.metadata["eval_id"])
    print("eval_ids:", *ids)
    print("Platform groundedness eval selesai.")

if __name__ == "__main__":
    sys.exit(main())
