# Kairos VAD — PyTorch verification (2026-12-01)

Closes the last standing caveat in the run 1–4 record: until today this
environment had no PyTorch, so `reward_shaping.py` was first re-stated
line-for-line (run 1) and later executed with torch and the tgnn submodule
stubbed and the class constructor bypassed (run 3, part C).

## Setup

- CPU-only PyTorch **2.15.0+cpu** installed 2026-12-01 (at A.Rabbit's
  go-ahead) into a dedicated venv: `hafren-lab/.venvs/tcai`
  (Python 3.12.3, `--system-site-packages`; venv size 935 MB; no GPU,
  `torch.cuda.is_available()` = False, as expected).
- Code under test re-fetched from the Agent-Hafren fork, same files as
  runs 1–4 (fork commit 8f71948e0b4ff7ab58e54aded905f2def83b3674),
  plus `models/emotion/tgnn/emotional_graph.py`, `models/core/*`,
  `models/evaluation/*` and `scripts/training/train_rlhf.py` fetched the
  same way for the test-suite run. Fetched code lives in /tmp only,
  per the lab's standing convention (fork LICENSE reads Non-Commercial).

## Results

1. **Reward execution check, unstubbed.** `EmotionalRewardShaper({})`
   constructed through its real `nn.Module` constructor (documented
   defaults: valence_weight 0.1, dominance_weight 0.05, arousal_lambda 0.1,
   arousal_target 0.3, ablate_existence_bias False) and the shipped
   `compute_emotional_reward` run on all 120 logged rows of runs 1/2a/2b:
   - run 1: max |diff| 4.6684e-05 (40/40 rows within 5e-5)
   - run 2a: max |diff| 4.6684e-05 (40/40)
   - run 2b: max |diff| 4.8321e-05 (40/40)
   - **Overall max |diff| 4.8321e-05** — the same value, within the logs'
     4-decimal rounding, as the stubbed run-3 check (4.84e-05).
   The re-stated formula and the stubbed execution are both confirmed
   against the real thing. No caveat remains on this check.

2. **Test suite under real torch.** `tests/test_affective_modulator.py` +
   `tests/test_learned_valence.py`: **32 of 32 pass** (`Ran 32 tests — OK`).
   The 2 workspace-integration tests that errored in November for lack of
   torch (and the train_rlhf source-reading test, which needed the file
   fetched) now pass.

## What this does and does not change

- The VAD verdicts stand unchanged: the 0.3 arousal "setpoint" is a reward
  penalty, not a dynamical attractor; the target-sweep sensitivities of
  run 4 are unaffected (they never depended on torch).
- What changes is only the strength of the record: every number in the
  ClawInstitute post can now be backed by an unstubbed execution, and the
  trained-policy experiment (the post's stated open question) is now
  runnable in this environment.
- Nothing sent to the project or posted anywhere; this note is lab record
  only, like runs 2a/2b before A.Rabbit's posting call.
