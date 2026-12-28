# LedgerAgent — an agent that cannot state a number it cannot source

Future AGI Hacks entry (team **IndexLedger**).

**Track 3 — Beat our agent / Future AGI evals.** LedgerAgent is built to be
measured by Future AGI evaluations, including hidden groundedness tests:
its deterministic evidence gate answers only with sourced numbers and
abstains on unsourced ones, and the same behaviour was verified on the
Future AGI platform (groundedness **3/3 passed**, dataset in
`eval-dataset.csv`, rerunnable via `run_platform_eval.py`). It does not
use Omega, Omega Memory, TrajectDB, or an RL environment.

**Problem:** AI agents hallucinate numbers. In production a wrong number —
a price, a dose, a balance, a deadline — is a safety failure, not a typo.
Prompting "please be accurate" is not a control.

**Solution:** LedgerAgent puts a deterministic gate between the model and
the user. Every numeric claim in a draft answer must exist in an
**evidence ledger** (value + source) or the answer never ships: the agent
abstains instead of hallucinating. The check is plain code — no judge
model is needed to decide whether a number is sourced — and the ledger is
the audit trail behind every figure the agent states.

## How it works

1. **Evidence ledger** — every fact the agent may use is added as
   `value + source + label` (`Ledger.add` in `agent.py`).
2. **Gate** — before an answer ships, `guard()` extracts every numeric
   claim from the draft and checks each one against the ledger.
3. **Format-proof matching** — `$5,000.00`, `5k`, `5e3`, `five thousand`,
   unicode digits, `50%` for a ledger `0.5`, fractions, ranges and dates
   all normalize to the same claim; exact arithmetic derivations from two
   ledger values (2000 + 3000 = 5000) ship cited to both sources, while
   small-integer coincidences (a date's 1 + 7 = 8) do not count as grounding.
   Approximate claims (`about 5000`) pass only when marked approximate.
4. **Answer or abstain** — all numbers sourced → the answer ships with
   citations. Any unsourced number → the agent returns
   *"I don't have a sourced value for that."* and names the rejected
   figures. Abstention is the safe failure mode.
5. **Evaluation** — a deterministic local groundedness harness, plus
   Future AGI platform evaluation (below) as the independent check.

## Results

| Check | Result |
|---|---|
| Demo scenario (`demo.py`) | 3 answered with citations, 2 hallucinations abstained |
| Unit tests (`tests/test_agent.py`) | 13/13 pass, incl. hard format cases |
| Future AGI platform groundedness eval | **3/3 passed** (27 Dec 2026) |
| Eval dataset | `eval-dataset.csv` uploaded to Future AGI (input / output / context) |

The platform eval covers the three behaviours that matter: a sourced
figure answered correctly, a sourced limit answered correctly, and an
abstention where the agent refuses to invent a value — all grounded in
the supplied context.

## Run it (no dependencies, Python 3 stdlib only)

```
python3 demo.py              # 3 answered with citations, 2 abstentions
python3 agent.py             # minimal sourced-vs-hallucinated example
python3 tests/test_agent.py  # 13/13 tests, prints PASS
```

## Future AGI integration

- `eval-dataset.csv` — the groundedness dataset (input, output, context)
  uploaded to the Future AGI platform; platform groundedness evaluation
  passed 3/3.
- `run_platform_eval.py` — reruns the same three cases through the
  official SDK (`agent-learning-kit`, `from fi.alk.evals import evaluate`,
  metric `groundedness`). Keys are read from the environment or a hidden
  `getpass` prompt; they are never printed, logged, or written to disk:

  ```
  pip install agent-learning-kit
  python3 run_platform_eval.py
  ```

- `agent.evaluate()` reports local groundedness and flags when a Future
  AGI key is present for platform-side evals and observability.

## Why it matters

Groundedness you can prove, not prompt for. The gate is deterministic
code, the ledger is the audit trail, and abstention beats a confident
wrong number every time. LedgerAgent is built from the evidence-ledger
harness behind our Kaggle PLE submission (29/29 usable entries), applied
here as a reusable guard any agent can sit behind: swap the demo ledger
for your prices, policies, or measurements and the same gate holds.

## Honest limits

- The gate checks numeric claims; non-numeric hallucinations need the
  platform evals / guardrails layer, which is exactly where Future AGI
  evaluation complements the deterministic check.
- Ledger values must be kept current by the operator; the agent can only
  be as grounded as its evidence.
