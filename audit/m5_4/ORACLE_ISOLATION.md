# M5.4 Phase 7: Adversarial Oracle Isolation & Zero-Leakage Audit

## 1. Isolation Boundary Contract
NOMOS enforces a strict boundary between the ground-truth simulator inside `nomos.closed_loop.oracle.SimulationOracle` and the discovery agent (`nomos.closed_loop.controller.ClosedLoopController`):
1. **Allowlist Extraction (`nomos/pde/isolation.py`):** `create_learner_field_observation()` copies only observable physical tensors (`x`, `y`, `t`, `u`, `channel_names`, `boundary_condition`, `spatial_dim`, `units`, `observation_mask`, `noise_level`).
2. **Prohibited Attribute Stripping:** `u_clean`, `u_t_true`, `true_parameters`, `_simulator`, `simulator`, `analytical_solution`, `exact_coefficients`, `governing_equation`, and `source_pde_name` are stripped (`None` or omitted).
3. **Opaque SHA-256 Anonymization:** `pde_name` is replaced with `blind_system_<sha256[:12]>` computed deterministically over observable byte streams (`spatial_dim`, `channel_names`, `x`, `y`, `t`, `u`).
4. **Hard Budget Rejection:** `SimulationOracle.execute_experiment()` enforces `self._query_count < self._max_budget`, raising `BudgetExceededError` upon any attempted excess query.

## 2. Adversarial Isolation Test Suite (`tests/m5_4/test_m5_4_adversarial_isolation.py`)
All 3 adversarial isolation tests passed (`3 passed in 15.80s`):
- `test_opaque_sha256_identifier_ignores_source_pde_name`: Verified that altering `raw_field.pde_name` to `"COMPLETELY_FAKE_SECRET_PDE_NAME"` produces the exact same `blind_system_<sha256[:12]>` identifier and digest, and all `DISALLOWED_EVALUATOR_ATTRIBUTES` are `None`.
- `test_oracle_budget_hard_rejection`: Verified `BudgetExceededError` is raised when attempting query 3 on an oracle with `max_budget=2`.
- `test_adversarial_simulator_swap_no_leakage`: Swapped the hidden simulator behind the oracle between `KdVSimulator` and `BurgersSimulator` while holding the candidate pool (`build_burgers_pool`), grid (`[0, 2\pi]`, $N_x=64$), and controller configuration fixed. Verified that both episodes report distinct `blind_system_*` opaque IDs and discover the swapped governing operators (`u_xxx` under KdV vs. `u_xx` under Burgers) purely from observations.

## 3. Gate Verdict (Isolation / Zero Leakage)
- **Verdict:** `PASS`
- **Condition:** The `ClosedLoopController` never inspects ground-truth physics, simulator handles, or true PDE names; all hypothesis generation and acquisition operate solely on sanitized `SpatiotemporalField` tensors.
