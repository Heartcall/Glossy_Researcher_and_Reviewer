# Round-2 systematic debugging log

Runtime: `C:\Users\Niuly\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe` with NumPy 2.3.5. Round-1 files were inspected and executed read-only.

## C2 exact-solution failure

### Phase 1 — reproduce and collect evidence

Reproduction input was exactly

```python
q = np.array([0.0, 0.0, 1.0])
r = q.copy()
```

The Round-1 analytic route returned

```text
[[1.0, 0.0, 0.0],
 [0.0, 1.0, 0.0]]
```

and its central finite-difference route returned

```text
[[0.9999999999996667, 0.0, 0.0],
 [0.0, 0.9999999999996667, 0.0]]
```

The Round-1 forward-mode route emitted invalid-division warnings in `_dual_acos` and `_dual_sqrt`, then raised:

```text
Traceback (most recent call last):
  File "project/prototype/round_1/src/manifold_rtc.py", line 151, in forward_mode_log_residual_jacobian
    factor = alpha / sine
  File "project/prototype/round_1/src/manifold_rtc.py", line 113, in __truediv__
    self.value / other.value,
ZeroDivisionError: float division by zero
```

Thus the reported failure is reproducible at the correct solution and is not a test-runner or import problem.

### Phase 2 — trace the data path and compare working routes

At the failing point, the dual values immediately before the division were:

```text
c     = Dual(value=1.0, derivative=[0, 0, 0])
alpha = Dual(value=0.0, derivative=[nan, nan, nan])
sine  = Dual(value=0.0, derivative=[nan, nan, nan])
factor = alpha / sine = 0 / 0
```

The normalized direction is well-defined, the analytic exact Jacobian is the tangent projector expressed in the frozen basis, and finite differences agree with it to (3.33\times10^{-13}). At nearby angles (10^{-2},10^{-4},10^{-6}) rad the forward route remains finite, but at (10^{-8}) rad floating-point rounding again makes (c=1) and reproduces the same singular branch. The first divergence is therefore the direct differentiation of the `acos`/`sqrt(1-c^2)` representation, not direction normalization, basis choice, or finite differencing.

### Phase 3 — single root-cause hypothesis

**Hypothesis:** the mathematical sphere log map is smooth at (r=q), but the Round-1 forward implementation differentiates a removable singularity represented as

\[
\frac{\arccos c}{\sqrt{1-c^2}}
\]

through two individually singular primitives. At (c=1), dual `acos` and dual square root create undefined derivatives and their ratio becomes literal (0/0). A stable local small-angle chart/series for the complete ratio must replace that representation near the solution; adding epsilon to either denominator would only mask the symptom and alter the derivative.

No Round-2 implementation was written before completing these three phases.
