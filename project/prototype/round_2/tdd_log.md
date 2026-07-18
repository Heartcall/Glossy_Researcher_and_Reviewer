# Round-2 strict TDD log

Runtime: `C:\Users\Niuly\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe` (NumPy 2.3.5). Every new public behavior is recorded as an observed RED before its minimal GREEN implementation. Round-0 and Round-1 files remain unmodified.

## Slice A — stable exact-solution and one gauge-free RTC residual (C2)

### RED

- Test added first: `tests/test_stable_rtc.py` with five behaviors: exact-solution analytic/forward/FD agreement; finite (10^{-12})-rad chart; common-shift invariance of loss, weights and Jacobian; one centered Cauchy definition; deterministic antipode rejection.
- Command: `python -m unittest discover -s project/prototype/round_2/tests -p test_stable_rtc.py -v` using the bundled runtime above.
- Observed: `ModuleNotFoundError: No module named 'stable_rtc'`; one loader error; exit code 1.
- This RED follows the completed Phase 1–3 root-cause record in `debugging_log.md`; no implementation existed when the test failed.

### GREEN

- Minimal implementation: `src/stable_rtc.py` uses the analytic local series `asin(s)/s = 1 + s^2/6 + 3s^4/40 + 5s^6/112` for the complete removable ratio, without adding epsilon to a denominator. The non-small branch uses `atan2(s,c)/s`; antipodes remain rejected.
- The only robust objective centers first, computes both Cauchy loss and IRLS weights from those centered two-coordinate blocks, and centers the Jacobian by the same projector.
- Same command observed: 5 tests ran in 0.142 s; all `ok`; exit code 0.

## Slice B — fixed physical scale and noise-aware information gate (C10)

### RED

- Test added first: `tests/test_noise_aware_gate.py` with four behaviors: (J\) versus (10^{-3}J\); two fixed angular-noise covariances; the single-triplet rank cap; immutable physical units/threshold provenance and absence of self-column normalization.
- Command: `python -m unittest discover -s project/prototype/round_2/tests -p test_noise_aware_gate.py -v`.
- Observed: `ModuleNotFoundError: No module named 'noise_aware_gate'`; one loader error; exit code 1.

### GREEN

- Minimal implementation: `src/noise_aware_gate.py` freezes a physical prior standard deviation and unit for each parameter, whitens every two-coordinate residual block by a fixed positive-definite angular covariance, and applies optional confidence weights before forming information.
- The structural gate uses relative rank and condition; the absolute gate uses the smallest eigenvalue of the whitened, fixed-physical-scale information. No current-J column norm enters either path.
- Same command observed: 4 tests ran in 0.003 s; all `ok`; exit code 0. \(10^{-3}J\) retained rank/condition but reduced minimum absolute information by \(10^{-6}\); larger fixed noise also closed the gate.

## Slice C — one frozen detector, calibrator and coverage definition (C3/C9)

### RED

- Test added first: `tests/test_frozen_detector.py` with four behaviors: observation-only public signature and immutable spec; deterministic `5x5` linear-RGB descriptor with bounded mutual candidates and adjacency join; separate proposal/GT denominators; reject-all coverage failure.
- Command: `python -m unittest discover -s project/prototype/round_2/tests -p test_frozen_detector.py -v`.
- Observed: `ModuleNotFoundError: No module named 'frozen_detector'`; one loader error; exit code 1.

### GREEN

- Minimal implementation: `src/frozen_detector.py` fixes the `5x5` linear-RGB patch descriptor, frozen observation-mask source, deterministic sampling, bounded blockwise mutual top-k, endpoint margin, adjacency cycle join, two-parameter logistic calibrator, training split and freeze id.
- The public builder has only image observations, frozen masks and the immutable spec. No current geometry visibility, renderer output or residual enters the score.
- Same command observed: 4 tests ran in 0.122 s; all `ok`; exit code 0. A reject-all threshold produced zero proposal acceptance and zero accepted-correct/GT-eligible coverage.

## Slice D — detector cycles to multiple nuisance identities on one local surface block (C5/C11)

### RED

- Test added first: `tests/test_multi_identity.py`. It consumes the actual `build_cycles` output, requires one triplet to stop at theoretical rank four, requires three complementary identities with separate anchors/projectors/weights to reach joint rank six, and audits repeat/conflict/confidence/ownership fallback behavior.
- Command: `python -m unittest discover -s project/prototype/round_2/tests -p test_multi_identity.py -v`.
- Observed: `ModuleNotFoundError: No module named 'multi_identity'`; one loader error; exit code 1.

### GREEN

- Minimal implementation: `src/multi_identity.py` freezes cycle confidence and detached patch ownership, deduplicates repeated cycles, rejects mixed owners, and assigns every accepted identity its own anchor, centering projector and robust weights.
- All identities share one six-parameter Monge block only at the final stack. The implementation asserts each identity projector rank equals `2*(N_g-1)` and passes the summed theoretical cap into the split gate before any numerical acceptance.
- Same command observed: 3 tests ran in 0.016 s; all `ok`; exit code 0. One detector triplet stopped at cap/rank 4; three complementary detector identities produced an `18x6` joint Jacobian of rank 6 and passed the deliberately permissive G0b mechanism threshold.

## Slice E — minimal 2DGS surface-Gaussian gradient seam (C4)

### RED

- Test added first: `tests/test_surface_gaussian_smoke.py`. It requires pinhole projection, rotated anisotropic footprint, sigmoid opacity, detached stable depth sorting, front-to-back alpha compositing, per-block autodiff/finite-difference routing, and immutable densification snapshots.
- Command: `python -m unittest discover -s project/prototype/round_2/tests -p test_surface_gaussian_smoke.py -v`.
- Observed: `ModuleNotFoundError: No module named 'surface_gaussian_smoke'`; one loader error; exit code 1.

### GREEN

- Minimal implementation: `src/surface_gaussian_smoke.py` uses forward dual numbers through pinhole projection, rotated anisotropic Gaussian footprint, sigmoid opacity, surface-derived shading and front-to-back alpha compositing. Primal depth order and densification decisions are copied into detached snapshots.
- In `full_photo`, every geometry dual is replaced by a constant snapshot while material remains active; the finite-difference audit holds the same snapshot fixed instead of directly returning zero. `low_photo` traverses the whole renderer and `rtc` traverses position/surface parameters.
- Same command observed: 4 tests ran in 0.151 s; all `ok`; exit code 0. Full-photo position/scale/rotation/opacity/surface gradients were zero in both routes, while full material and all named low-photo geometry blocks were nonzero and analytic/FD consistent.
- Evidence boundary: this is a NumPy surface-Gaussian tensor/forward smoke, not official 2DGS/PGSR code, not CUDA/custom backward, and not a Gaussian object experiment.

## Slice F — G0b end-to-end and bounded refresh audit (C8/C9)

### RED

- Test added first: `tests/test_round_2_integration.py`. It requires one deterministic path from images/masks through frozen cycles, detached local ownership, single/joint gate decisions and the renderer seam; it also fixes required graph distribution, timing-budget semantics and deterministic scientific fields.
- Command: `python -m unittest discover -s project/prototype/round_2/tests -p test_round_2_integration.py -v`.
- Observed: `ModuleNotFoundError: No module named 'run_round_2_audit'`; one loader error; exit code 1.

### GREEN

- Minimal implementation: `src/run_round_2_audit.py` wires the frozen image detector to detached ownership, per-identity projectors/weights, the joint gate and the surface-Gaussian seam. A separate 32-identity refresh fixture uses block size 8, adjacency join and four detached local owners.
- The runner measures `tracemalloc` peak memory, refresh wall-clock, reference renderer-step wall-clock and refresh/(100-step window), while keeping timing fields out of the deterministic scientific fingerprint.
- Same command observed: 2 tests ran in 0.363 s; all `ok`; exit code 0. Two independent runs had identical scientific fingerprints.
