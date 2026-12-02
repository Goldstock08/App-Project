# AI log

Three records in one file: how you used AI, what the critic found, and your examiner practice. Add
rows as you go; the rubric (criterion 5) looks for this file.

## 1. AI use
One row per meaningful use, as the syllabus requires. It also shows which parts you need to be able
to explain at the demo.

| Date | Who | Tool and model | What we asked | What we kept or changed | How we checked it |
|---|---|---|---|---|---|
| 2026-10-20 | (name) | GitHub Copilot, Auto | Explain pricing.py and the tests | Nothing changed | Read the code and ran pytest |
| 2026-12-01 | Tristan Jones | Claude (Cowork), Anthropic, claude-opus-5-5 | Review the app against RUBRIC.md, find numbers that are wrong or untested, and fix them | Kept: `breakeven` moved to `pricing.py`; new tests for breakeven, theta per step, fair game and N(d2); theta wording; vol and rate bounds; `width="stretch"` replacing a deprecated argument. Changed nothing in the game logic | Ran pytest (21 passed); planted two bugs in `game.py` (wrong step length, extra drift) and the new tests failed; played a full day in Streamlit AppTest with no exceptions; checked theta vs one-step repricing by hand |

Write a test of how the Greeks change through the day; fix faint text and squashed charts | Kept the test, moving the theta check to r = 0 after it failed by 2% (the r·K term); kept the CSS and chart-sizing fixes in app.py, no game or pricing logic changed | Ran pytest (22 passed); broke the gamma and vega formulas on purpose and the test failed; compared screenshots of the app before and after

## 2. Critic review
Run the critic agent in a **new chat session**, before each milestone and before the demo. Log every
finding, including the ones you decide not to fix, and say why. Check each finding yourself: a
second agent's opinion is not proof.

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-12-01 | main as downloaded 2026-12-01 (zip; replace with hash) | Term sheet said theta is "time decay over the next half-hour", but the value is theta × Δt. At the money at 15:30 the option actually loses about twice that (price ∝ √T) | med | Reworded the term sheet and the Method note; theta itself is unchanged and correct | `test_theta_per_step_is_only_a_first_order_estimate` |
| 2026-12-01 | same | README claims the bet is "fair before luck", but no test checked it | med | Added Monte Carlo checks through the game engine: discounted mean payoff = premium, ITM frequency = N(d2), 4-SE tolerance | `test_engine_is_a_fair_game_before_luck`, `test_call_finishes_in_the_money_with_probability_n_d2` |
| 2026-12-01 | same | `breakeven` was a formula inside `app.py`, untested (AGENTS.md: formulas go in modules) | med | Moved to `pricing.py` with input checks | `test_breakeven_matches_class_example` |
| 2026-12-01 | same | Volatility had no upper bound and the rate had no bounds at all | low | Volatility 1–200%, rate −5% to 20% | none (widget bounds) |
| 2026-12-01 | same | `use_container_width` is deprecated in Streamlit and scheduled for removal; could break on Community Cloud | low | Replaced with `width="stretch"` | none; smoke-tested a full day in AppTest |
| 2026-12-01 | same | Unspent cash earns no interest while the option and the path use r | low | Not fixed (about 0.016% per day of the unspent cash at 4%); documented in Limitations | none |

This review was run in Claude (Cowork), not the repo's `critic` agent. Run the critic agent in a fresh session before the demo and add its findings here.

## 3. Examiner practice
Before the demo, run the examiner agent with `RUBRIC.md` and paste its report here. Practice scores
do not determine grades.

- Date and commit reviewed:
- Team members (3-5), GitHub usernames, and own-commit links:
- Evidence inspected and evidence it could not see:

| Criterion | Level | Maximum | Awarded | Evidence and next step |
|---|---|---|---|---|
| 1. Finance | | 25 | | |
| 2. Verification | | 25 | | |
| 3. Working app | | 10 | | |
| 4. Data and privacy | | 10 | | |
| 5. Agent supervision | | 10 | | |
| 6. Group presentation and demo (practice) | | 15 | | |

| Student | GitHub username | Own-account commit link | Criterion 7 (5 or 0) |
|---|---|---|---|
| | | | |

Use the level conversion in `RUBRIC.md`. Mark evidence the examiner could not see "not assessed",
and report a complete total only when every criterion is assessed.
