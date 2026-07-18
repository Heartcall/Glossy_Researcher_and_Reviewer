# Round-1 strict TDD log

Runtime: `C:\Users\Niuly\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe` (NumPy 2.3.5). Tests use only `unittest` and NumPy. Reviewer-defined seams C2--C5 were treated as the pre-agreed public behaviors.

## Slice A — two-component sphere-manifold RTC residual (C2)

### RED

- Test added first: `tests/test_manifold_residual.py`.
- Command: `python -m unittest discover -s project/prototype/round_1/tests -p test_manifold_residual.py -v` using the bundled runtime above.
- Expected failure: implementation module absent.
- Observed: `ModuleNotFoundError: No module named 'manifold_rtc'`; 1 loader error; exit code 1.
- The test fixes non-tautological behavior before implementation: a 0.2-rad known rotation must yield residual `[0.2, 0]`; analytic, forward-mode and finite-difference Jacobians must agree; the antipode must be rejected; Cauchy IRLS weights must use the 2D block norm.

### GREEN

- Minimal implementation added: `src/manifold_rtc.py`.
- Same command observed: 4 tests ran in 0.163 s, all `ok`, exit code 0.
- Implementation boundary: deterministic frozen tangent basis; log-map edges at the antipode are rejected; the robust Cauchy loss produces one IRLS weight per two-vector; no damping appears in the information definition.

## Slice B — non-circular mutual top-k tri-view cycle graph (C3)

### RED

- Test added first: `tests/test_cycle_graph.py`.
- Command: `python -m unittest discover -s project/prototype/round_1/tests -p test_cycle_graph.py -v`.
- Expected failure: cycle module absent.
- Observed: `ModuleNotFoundError: No module named 'cycle_graph'`; 1 loader error; exit code 1.
- Frozen behavior: literal one-hot descriptors form exactly three identity cycles; repeated/constant descriptors are rejected by a top-one/top-two margin; public builder accepts no geometry, renderer or residual input; metrics must include precision, recall, accepted coverage, PR points and ECE; refresh occurs only at fixed iterations.

### GREEN

- Minimal implementation added: `src/cycle_graph.py`.
- Same command observed: 5 tests ran in 0.123 s, all `ok`, exit code 0.
- Implementation boundary: descriptors are caller-supplied frozen observations; cosine mutual top-k edges require endpoint sharpness; a cycle is the algebraic composition (v_0\to v_1\to v_2\to v_0); graph refresh is deterministic and periodic; no current geometry, renderer output or RTC residual is an input.

## Slice C — renderer-wide stop-gradient and detached discrete paths (C4)

### RED

- Test added first: `tests/test_gradient_routing.py`.
- Initial collection command failed as expected with `ModuleNotFoundError: No module named 'gradient_routing'` (exit code 1).
- A minimal reproduction of the round-0 formula was then supplied, with `R(g,m,epsilon(sg(g))) = m g + w g^2`. Re-running the same command executed all five tests and produced exactly one failure: `test_full_renderer_geometry_input_is_stopped_not_only_residual_geometry`, observing `5.0 != 0.0`. The explicit regression test for the old formula passed with the literal leaked derivative 5.0.
- This second RED is the required demonstration that the test rejects the old erroneous formula rather than merely testing module existence.

### GREEN

- Minimal change: the corrected full-photo branch consumes a detached geometry snapshot and returns zero geometry gradient; the old function remains only as a named regression witness.
- Same command observed: 5 tests ran in 0.001 s, all `ok`, exit code 0.
- A one-iteration central-difference audit gives full-photo-to-geometry 0, low-reflectance-photo-to-geometry 0.5 and full-photo-to-material 0.5 for the literal test point. Candidate refresh/visibility are detached; near-field BVH is out of core scope; mesh, UV and kNN bake are post-hoc.

## Slice D — coupled 3D Monge patch and undamped spectrum (C5/C9)

### RED

- Test added first: `tests/test_monge_patch.py`.
- Command: `python -m unittest discover -s project/prototype/round_1/tests -p test_monge_patch.py -v`.
- Expected failure: 3D patch module absent.
- Observed: `ModuleNotFoundError: No module named 'monge_observability'`; 1 loader error; exit code 1.
- Frozen behavior: six surface parameters jointly determine 3D position, surface-derived normal and curvature; a 2D common-environment gauge is projected out; the local system is 16 residual coordinates by 6 parameters; independently fitted normals can zero RTC while position remains wrong; parameter scaling changes raw spectral conditioning; rank failure deterministically skips RTC while preserving surface terms.

### GREEN

- Minimal implementation added: `src/monge_observability.py`.
- Same command observed: 6 tests ran in 0.172 s, all `ok`, exit code 0.
- Implementation boundary: (X(u,v)=[u,v,z(u,v)]) is genuinely three-dimensional; normals are derivatives of the same six-parameter Monge surface, never an independent geometry block; the two-coordinate common environment direction is removed by an explicit centering projector; (H=J^T WJ) is evaluated before any optimizer damping; unit-normalized coordinates are optional but explicit; spectrum failure yields `skip_rtc_keep_surface_terms`.

## Integrated regression

- Command: `python -m unittest discover -s project/prototype/round_1/tests -p test_*.py -v` with the bundled runtime.
- Observed after all four GREEN slices: 20 tests ran in 0.193 s; all `ok`; exit code 0.
- No round-0 test, implementation or result file was modified.
