# M5.5 Phase 6: Calibration, Uncertainty Quantification & Conformal Guarantees

## 1. Conformalized Risk Control (CRC) Under Adaptive Data Collection

Standard conformal prediction guarantees exact marginal coverage under the assumption of **exchangeability**:
$$\mathbb{P}(y_{n+1} \in \mathcal{C}(x_{n+1})) \ge 1 - \alpha$$
In closed-loop scientific discovery, active acquisition strategies select observation trajectories $u_0^{(t+1)}$ adaptively to maximize model discrimination. This breaks exchangeability via **covariate shift**:
$$P_\text{adaptive}(x) \ne P_\text{reference}(x)$$

### The Observable-Covariate Weighting Solution
Following Tibshirani et al. (2019), exchangeability is restored by weighting the nonconformity scores using the likelihood ratio of learner-visible summary statistics $z(x) = (\text{Var}(u), \kappa(\Theta), \hat{\sigma}_\text{noise})$:
$$w(z) = \frac{d P_\text{adaptive}(z)}{d P_\text{cal}(z)}$$
Because all summary statistics $z(x)$ are computed strictly from learner observations with zero oracle leakage, the weighted conformal calibration remains valid under adaptive selection.

---

## 2. Parameter Uncertainty Intervals

For each identified parameter $\hat{\theta}_k$, NOMOS computes parameter uncertainty bounds based on out-of-sample weak-form residual propagation:
$$\Delta \theta_k = |\hat{\theta}_k| \cdot \text{RelRes}_\text{weak} \cdot \sqrt{(G^T G)^{-1}_{kk}}$$
These empirical uncertainty intervals reflect both out-of-sample prediction error and the local geometric conditioning of the design matrix.

---

## 3. Epistemic Decision Set

Instead of forcing a single point prediction, NOMOS constructs a **conformal candidate set**:
$$\mathcal{C}_\alpha = \{ \mathcal{M} \in \mathcal{H} : p_\text{adequacy}(\mathcal{M}) > \alpha \}$$
1. $|\mathcal{C}_\alpha| = 1$: Single adequate model $\implies$ `IDENTIFIED`
2. $|\mathcal{C}_\alpha| > 1$: Collinear / unseparated models $\implies$ `MULTIPLE_ADEQUATE_MODELS`
3. $|\mathcal{C}_\alpha| = 0$: Open-world misspecification $\implies$ `MODEL_INADEQUATE` (Abstain or Expand)
