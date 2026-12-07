# Saarthi (சாரதி) — Government Scheme Navigator

**Day 17 of 30** — a citizen answers a few questions, and a rules engine (not an LLM guessing)
checks eligibility against 8 central/Tamil Nadu government schemes, explains exactly why in plain
Tamil and English, and lists the documents needed.

> ⚠ **This is a portfolio/demo project, not a legal or government service.** The scheme criteria
> below are simplified, representative versions of commonly published rules — not fetched from any
> live government source, not legally authoritative, and several thresholds in the real schemes
> change over time or are more complex than modeled here (PM-JAY in particular uses SECC
> deprivation categories, not a plain income cutoff). **Never use this to decide whether to apply
> for a real scheme** — always verify with the official portal or a government office. This
> warning is shown directly in the dashboard, not just here.

Open: http://127.0.0.1:8260 · API docs: http://127.0.0.1:8260/docs

## What makes it different

| | A scheme-listing portal | Saarthi |
|---|---|---|
| Eligibility | Citizen reads criteria and self-assesses | A rules engine evaluates a real, structured rule tree and gives a yes/no |
| The "why" | Not explained, or a static FAQ | A real rule trace: every condition, the citizen's actual value, pass/fail |
| "Why not eligible" | Not offered | A computed counterfactual — the minimal set of conditions that would need to change, derived from the trace, not guessed |
| Language | Usually one language | Bilingual Tamil/English, generated from the same real rule evaluation |

## What you build (per the plan card)

- `saarthi/rules.py` — a small JSON-logic-style rule DSL (`all` / `any` / `not` / leaf conditions)
  with a real trace evaluator: every node in a rule tree reports whether it passed, and every leaf
  carries the citizen's actual value next to the required one.
- `saarthi/schemes.py` — 8 schemes (5 central, 3 Tamil Nadu state) encoded as rule trees, with
  benefits and a documents-needed list for each.
- `saarthi/engine.py` — the "why not eligible" counterfactual: walks a failed trace and reports the
  minimal fix — every failing branch of an `all` (all must change), but only the single
  closest-to-passing branch of an `any` (since fixing one would suffice).
- `saarthi/evaluate.py` — a Monte Carlo sweep over 2,000 synthetic citizen profiles, reporting real
  measured coverage statistics (not assumed ones).
- `saarthi/advisor.py` — bilingual Tamil/English summary phrasing over the real engine output.

## Quickstart

```powershell
start.bat
```
or
```powershell
cd "Saarthi-Govt-Scheme-Navigator"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

## Run the tests

```powershell
python -m pytest -q
```
26 tests cover the rule DSL (including nested `all`/`any`/`not`), the counterfactual engine
(including that an `any` group's counterfactual never over-asks for a branch that already passed),
the Monte Carlo sweep, and the API.

## What this project found, including the parts that were less clean than hoped

- **The counterfactual for an `any` group needed a "don't over-ask" rule.** The marriage-assistance
  scheme requires `any(is_bpl, is_widow)`. A naive counterfactual generator would list both "get a
  BPL card" and "become a widow" as fixes for someone who is already a widow but lacks a BPL card —
  which is wrong, since either one alone is sufficient. `collect_fixes()` picks only the single
  closest-to-passing branch of a failed `any` group, verified directly in
  `tests/test_engine.py::test_any_group_counterfactual_picks_closest_branch_only`.
- **A real, measured coverage number, not an assumed one:** across 2,000 synthetic citizen
  profiles (sampled from plausible, not uniform-random, distributions), **58.75% match at least one
  of the 8 modeled schemes**, averaging **0.856 schemes matched per profile**. Match rates per
  scheme range from Atal Pension Yojana at 25.15% (it has no income/BPL gate, only an age band) down
  to the marriage-assistance scheme at 0.1% (it needs a narrow, specific intersection: female,
  18-35, actively applying, and either BPL or widowed). This spread is itself informative: the
  schemes with the narrowest targeting criteria are measurably the hardest for a citizen to
  discover is even possibly relevant to them — exactly the "portals list schemes, Saarthi gives
  reasons" gap the plan card names.
- **"LLM only for phrasing" was implemented as fixed bilingual templates, not a live LLM call** —
  for the same reproducibility and no-API-key reasons as the rest of this series. See Limitations.

## Limitations

- **Scheme criteria are simplified, representative, and not live.** They are not sourced from any
  government API or scraped portal; real criteria, amounts, and documents required can differ from
  what's modeled here and change over time. This is a transparency/explainability demo for how a
  rules engine *could* work, not a real government service — see the warning at the top.
- **PM-JAY (Ayushman Bharat) in particular is oversimplified.** The real scheme uses SECC 2011
  deprivation and occupational category criteria, not a plain income threshold; the income-based
  proxy used here is a deliberate simplification for the demo.
- **The bilingual advisor is rule-based templating**, not a live translation model or an LLM — a
  fixed set of sentence templates filled with the real engine output. It does not generalize beyond
  those templates or those 8 schemes.
- **The counterfactual assumes independent fields.** It reports what would need to change
  per-condition; it does not model real-world dependencies between fields (e.g., that changing
  occupation might also change income).
- **Only 8 schemes, one state (Tamil Nadu).** The engine itself generalizes to any JSON-logic rule
  tree, but the demo's scheme library is intentionally small.
