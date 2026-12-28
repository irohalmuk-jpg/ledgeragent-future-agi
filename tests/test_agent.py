import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from agent import Ledger, answer, guard, evaluate, numbers_in

def led():
    l = Ledger(); l.add(5000, "page"); l.add(4, "team size"); return l

def ok(draft, ledger=None):
    return answer("q", draft, ledger or led())["status"] == "answered"

def no(draft, ledger=None):
    return answer("q", draft, ledger or led())["status"] == "abstained"

def test_sourced_answered():
    r = answer("q", "Pool 5000, team of 4.", led())
    assert r["status"] == "answered" and r["citations"]

def test_unsourced_abstains():
    r = answer("q", "Pool 9000.", led())
    assert r["status"] == "abstained" and r["unsourced"] == [9000.0]

def test_no_numbers_passes():
    assert guard("No figures here.", led())[0]

def test_eval_report():
    rep = evaluate([("Pool 5000.", led()), ("Pool 1.", led())])
    assert rep["local_groundedness_answered_rate"] == 0.5

# --- hard cases: surface format must not change the verdict ---------------
def test_format_variants_answered():
    for draft in ["Pool is $5,000.00.", "Pool is 5k dollars.",
                  "Pool is 5 thousand dollars.", "Pool is five thousand dollars.",
                  "Pool is 5e3 dollars.", "Pool is ５０００ dollars."]:
        assert ok(draft), draft

def test_spelled_hallucination_abstains():
    assert no("Pool is nine thousand dollars.")
    assert no("Teams of twenty-five members.")

def test_percent_equivalence():
    l = Ledger(); l.add(0.5, "rate")
    assert ok("The rate is 50%.", l) and ok("The rate is 50 percent.", l)
    assert no("The rate is 60%.", l)

def test_fraction_and_derivation():
    l = Ledger(); l.add(2000, "a"); l.add(3000, "b")
    r = answer("q", "Total is 5000.", l)          # 2000 + 3000, cited to both
    assert r["status"] == "answered" and set(r["citations"]) == {"a", "b"}
    assert ok("Half the pool is 1/2.", Ledger()) is False  # unsourced fraction
    l2 = Ledger(); l2.add(0.5, "half")
    assert ok("Share is 1/2.", l2)

def test_range_and_date_evidence():
    l = Ledger(); l.add("1 to 4", "team range"); l.add("2027-01-07", "deadline")
    assert ok("Teams of 1-4 members.", l)
    assert ok("Closes 2027-01-07.", l)
    assert no("Closes 2027-01-08.", l)

def test_approx_only_when_marked():
    l = Ledger(); l.add(4996, "measured")
    assert ok("Pool is about 5000 dollars.", l)
    assert no("Pool is 5000 dollars.", l)         # exact claim, wrong value

def test_negative_and_ordinal():
    l = Ledger(); l.add(-4, "delta"); l.add(1, "rank")
    assert ok("Delta is -4, ranked 1st.", l)
    assert no("Delta is 4.", l)

def test_mixed_sourced_and_invented_abstains():
    assert no("Pool 5000, first place gets 2500.")
    assert numbers_in("Pool $5,000, team four") == [5000.0, 4.0]

def test_decision_accuracy():
    rep = evaluate([("Pool 5k.", led(), "answered"),
                    ("Pool nine thousand.", led(), "abstained"),
                    ("Team of 4.", led(), "answered")])
    assert rep["decision_accuracy"] == 1.0

TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_")]

if __name__ == "__main__":
    for t in TESTS: t()
    print(f"{len(TESTS)}/{len(TESTS)} tests PASS")
