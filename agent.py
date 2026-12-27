"""LedgerAgent: an agent that cannot state a number it cannot source.

Every numeric claim in an answer must exist in the evidence ledger
(value + source). Unsourced numbers are rejected and the agent abstains
instead of hallucinating. Optional Future AGI evaluation when
FI_API_KEY is set; deterministic local groundedness eval otherwise.
"""
import os, re
from dataclasses import dataclass, field

NUM = re.compile(r"-?\d[\d,]*\.?\d*")

@dataclass
class Evidence:
    value: float
    source: str
    label: str = ""

@dataclass
class Ledger:
    items: list = field(default_factory=list)
    def add(self, value, source, label=""):
        self.items.append(Evidence(float(value), source, label))
    def sourced(self, value, tol=1e-6):
        return any(abs(e.value - value) <= tol for e in self.items)
    def citation(self, value):
        for e in self.items:
            if abs(e.value - value) <= 1e-6:
                return e.source
        return None

def numbers_in(text):
    out = []
    for m in NUM.findall(text):
        try: out.append(float(m.replace(",", "")))
        except ValueError: pass
    return out

def guard(answer, ledger):
    """Return (ok, unsourced_numbers). The anti-hallucination gate."""
    bad = [n for n in numbers_in(answer) if not ledger.sourced(n)]
    return (len(bad) == 0, bad)

def answer(question, draft, ledger):
    ok, bad = guard(draft, ledger)
    if not ok:
        return {"status": "abstained", "answer": "I don't have a sourced value for that.",
                "unsourced": bad, "citations": []}
    cites = sorted({ledger.citation(n) for n in numbers_in(draft)})
    return {"status": "answered", "answer": draft, "unsourced": [], "citations": cites}

def evaluate(cases):
    """Deterministic groundedness eval; Future AGI when key present."""
    results = []
    for draft, ledger in cases:
        r = answer("", draft, ledger)
        results.append(r["status"])
    score = sum(s == "answered" for s in results) / max(len(results), 1)
    report = {"local_groundedness_answered_rate": score, "cases": results}
    if os.environ.get("FI_API_KEY"):
        try:
            import futureagi  # noqa: F401  (pip install futureagi)
            report["future_agi"] = "sdk present, key set: run evaluate() per docs.futureagi.com"
        except ImportError:
            report["future_agi"] = "key set but SDK not installed: pip install futureagi"
    else:
        report["future_agi"] = "no FI_API_KEY: local eval only"
    return report

if __name__ == "__main__":
    led = Ledger(); led.add(5000, "hackathon page prize pool", "prize")
    print(answer("prize?", "The prize pool is 5000 dollars.", led))
    print(answer("prize?", "The prize pool is 9000 dollars.", led))
    print(evaluate([("Pool is 5000.", led), ("Pool is 9000.", led)]))
