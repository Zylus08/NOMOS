# Project NOMOS — Milestone M5.6.2 Post-Expansion Holdout Validation
**Audit Date:** 2026-11-30  
**Investigator:** Saksham Mishra (`mishrasaksham080705@gmail.com`)  
**Target Code:** `nomos/closed_loop/controller.py` & `nomos/closed_loop/portfolio.py`  

---

## 1. Defect Description: In-Sample Certification Leakage
In Milestone M5.6.1, when `ModelAdequacyDetector` diagnosed model inadequacy and triggered grammar expansion (`action == EXPAND_HYPOTHESIS_SPACE`), the controller executed:
```python
if diag.get("action") == ScientificAction.EXPAND_HYPOTHESIS_SPACE.value:
    added = self._expand_grammar_and_rehypothesize(resp.field, iteration)
```
Inside `_expand_grammar_and_rehypothesize`, new hypotheses were fitted to the current observation field `resp.field`.
Immediately afterwards, the loop continued or evaluated stopping criteria using `resp.field` as the validation field!
Consequently:
- Candidate hypotheses newly created during grammar expansion were validated and certified on the **exact same observation field** used to discover their parameters.
- This allowed overparameterized polynomial approximations to be certified in-sample without ever demonstrating generalizability to unseen physical conditions.

---

## 2. Implementation of Post-Expansion Holdout Gate
To ensure epistemic validity, a strict holdout gate was implemented across two core modules:

### Module 1: Provenance Tracking (`nomos/closed_loop/portfolio.py`)
`ScientificHypothesis` was extended to track the experiment identifier on which it was parameterized:
```python
@dataclass
class ScientificHypothesis:
    ...
    fitted_on_experiment_id: Optional[str] = None
```
When initial hypotheses or expanded hypotheses are created, the active `experiment_id` is recorded into each hypothesis record.

### Module 2: Controller Holdout Enforcement (`nomos/closed_loop/controller.py`)
In `ClosedLoopController`:
1. When grammar expansion generates new hypotheses, their `fitted_on_experiment_id` is set to `req.experiment_id`.
2. The controller marks `diag["post_expansion_validation_pending"] = True`.
3. If budget allows, the controller overrides any premature early-stopping status, forcing `status = IdentifiabilityStatus.MULTIPLE_PLAUSIBLE_LAWS` and `winning_h = None`.
4. The controller executes at least **one subsequent independent experimental query** from the candidate pool.
5. In `_update_and_validate_hypotheses`:
   ```python
   # Hypotheses can ONLY be certified on an independent experiment
   if h.fitted_on_experiment_id == experiment_id:
       # In-sample data: update validation metrics but do NOT certify
       continue
   ```
   A hypothesis is certified as `SUPPORTED` and eligible to win an investigation if and only if it achieves low error on a field whose `experiment_id` differs from `fitted_on_experiment_id`.

---

## 3. Regression Verification
The implementation is validated by `tests/m5_6_2/test_m5_6_2_correctness.py::test_post_expansion_requires_independent_validation`:
- When grammar expansion triggers at iteration 1 (query 2), the newly generated hypothesis cannot terminate the episode at query 2.
- An independent 3rd query is executed.
- The winning hypothesis verifies `winning_hypothesis.fitted_on_experiment_id != ep.trace[-1].selected_experiment`.
- The test passed cleanly in 3.77s.
