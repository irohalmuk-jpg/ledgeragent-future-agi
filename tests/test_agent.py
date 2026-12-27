import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from agent import Ledger, answer, guard, evaluate

def led():
    l = Ledger(); l.add(5000, "page"); l.add(4, "team size"); return l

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

if __name__ == "__main__":
    test_sourced_answered()
    test_unsourced_abstains()
    test_no_numbers_passes()
    test_eval_report()
    print("4/4 tests PASS")
