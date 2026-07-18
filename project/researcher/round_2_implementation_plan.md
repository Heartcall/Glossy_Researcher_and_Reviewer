# Round 2 Mechanism Closure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use the same ResearcherAgent inline. The parent task forbids delegation for this round and restricts writes to the author-owned directories, so no worktree or subagent is created.

**Goal:** Close C2/C3/C4/C5/C8/C9/C10/C11 at formula and minimal-integration level, then produce a complete Chinese manuscript and C1–C11 response without overstating evidence.

**Architecture:** Five focused NumPy modules implement one stable gauge-free RTC path from frozen observation descriptors through multi-identity information gating into a surface-Gaussian gradient seam. One audit runner emits every reported number; manuscript and response cite only those generated artifacts and verified literature.

**Tech Stack:** bundled CPython, NumPy, `unittest`, PowerShell, Markdown, BibTeX.

## Global Constraints

- Never modify any Round-0 or Round-1 artifact.
- Use strict RED before GREEN for every new behavior; log exact commands and observed failures.
- Run systematic-debugging phases 1–3 before fixing the exact-solution bug.
- Write only under `project/researcher/`, `project/prototype/`, and `project/literature/`.
- Prototype evidence is mechanism/integration sanity only; all object/real-image/PBR/GPU experiments remain unexecuted.
- The final manuscript has exactly eight H2 sections and the response has C1–C11 with exact line-start labels and five ordered fields.

---

### Task 1: Root-cause record and stable same-residual RTC

**Files:** create `project/prototype/round_2/tests/test_stable_rtc.py`, `project/prototype/round_2/src/stable_rtc.py`, `project/prototype/round_2/debugging_log.md`, and append only to the new `project/prototype/round_2/tdd_log.md`.

**Interfaces:** `sphere_log_coordinates(q, r) -> (2,)`; `analytic_log_jacobian(q, r) -> (2,3)`; `forward_log_jacobian(q, r) -> (2,3)`; `finite_difference_log_jacobian(q, r) -> (2,3)`; `centered_rtc_objective(raw_blocks, scale, confidence) -> dict`.

- [ ] Reproduce Round-1 `ZeroDivisionError` at `q == r` and record the exact stack trace.
- [ ] Trace the failing values through `_dual_acos` and `_dual_sqrt`; run the working analytic and finite-difference routes at the same point; state one root-cause hypothesis.
- [ ] Write tests requiring exact-solution three-route agreement, common-shift invariance of loss/weights/J, and one unique centered loss.
- [ ] Run `python -m unittest ...test_stable_rtc.py -v`; require a real failure from the missing module or unstable exact branch.
- [ ] Implement the small-angle series with no epsilon masking and the centered robust objective.
- [ ] Re-run the slice and record the passing count and maximum route error.

### Task 2: Fixed-scale noise-aware information gate

**Files:** create `project/prototype/round_2/tests/test_noise_aware_gate.py` and `project/prototype/round_2/src/noise_aware_gate.py`.

**Interfaces:** `GateCalibration(parameter_std, angular_noise_std, rank_tolerance, max_condition, min_absolute_information)` is immutable; `evaluate_gate(J, theoretical_rank_cap, calibration, weights) -> dict` returns separate `structural_pass` and `absolute_pass`.

- [ ] Write tests for (J), (10^{-3}J), and two angular-noise levels; assert structural decision is scale-invariant while weak/noisy absolute information closes.
- [ ] Add a test that the physical parameter scales are fixed inputs and no result field contains self-column normalization.
- [ ] Run the isolated test and capture RED.
- [ ] Implement covariance whitening and (J_w\operatorname{diag}(\sigma_\theta)) information without current-J column normalization.
- [ ] Run the isolated test and capture GREEN.

### Task 3: Frozen detector, calibrated coverage, and bounded graph

**Files:** create `project/prototype/round_2/tests/test_frozen_detector.py` and `project/prototype/round_2/src/frozen_detector.py`.

**Interfaces:** `FrozenDetectorSpec` fixes linear-RGB `5x5` patches, mask source, block size, top-k, thresholds and frozen logistic parameters; `build_cycles(images, masks, spec) -> GraphBuildResult`; `evaluate_detector(result, truth, gt_eligible, threshold) -> dict`.

- [ ] Write tests that the public builder accepts observations/masks/spec only, uses immutable calibrator parameters, and a reject-all output has zero GT coverage.
- [ ] Write tests that proposal acceptance rate and accepted-correct/GT-eligible coverage differ on a crafted example.
- [ ] Write a bounded block candidate and adjacency-cycle test with deterministic edge/cycle counts.
- [ ] Run the isolated test and capture RED.
- [ ] Implement the deterministic descriptor, blockwise mutual top-k, adjacency join, frozen logistic calibrator, and two denominators.
- [ ] Run the isolated test and capture GREEN.

### Task 4: Cycle output to multi-identity six-parameter gate

**Files:** create `project/prototype/round_2/tests/test_multi_identity.py` and `project/prototype/round_2/src/multi_identity.py`.

**Interfaces:** `IdentityObservation` carries view/node/uv/camera; `IdentityGroup` carries its own `q`, `P`, confidence and ownership; `assemble_local_system(groups, theta, calibration) -> dict` stacks groups but never shares their nuisance variables.

- [ ] Write a test that one three-view identity has theoretical residual-rank cap four and cannot pass a six-rank gate.
- [ ] Write an integration test whose actual frozen-detector cycles are assigned to one local owner and whose complementary identities yield numerical rank six.
- [ ] Write conflict/repeat tests: repeated nodes are deduplicated, conflicting owners are detached/rejected, group confidence is frozen, and empty groups use `skip_rtc_keep_surface_terms`.
- [ ] Run the isolated test and capture RED.
- [ ] Implement local ownership, per-group projector/weights/Jacobian, stacking, theoretical-rank assertion and deterministic fallback.
- [ ] Run the isolated test and capture GREEN.

### Task 5: Minimal 2DGS renderer gradient seam

**Files:** create `project/prototype/round_2/tests/test_surface_gaussian_smoke.py` and `project/prototype/round_2/src/surface_gaussian_smoke.py`.

**Interfaces:** `SurfaceGaussianState` includes position, log-scale, rotation, opacity, surface-normal parameter and material; `render_loss_and_gradients(state, branch) -> dict`; `densification_snapshot(state) -> dict` is detached.

- [ ] Write tests that projection, rotated 2D covariance/scale, sigmoid opacity, deterministic depth sort and front-to-back compositing affect the rendered value.
- [ ] Write a regression requiring all full-photo geometry gradients to be zero while full-photo material, low-photo geometry and RTC/surface paths are nonzero.
- [ ] Write a test that densification state and sort order are frozen within a refresh interval.
- [ ] Run the isolated test and capture RED.
- [ ] Implement the smallest dual-number surface-Gaussian forward seam that exercises every named operation rather than returning literal zero gradients.
- [ ] Run the isolated test and capture GREEN.

### Task 6: G0b integration and reproducible performance audit

**Files:** create `project/prototype/round_2/tests/test_round_2_integration.py`, `project/prototype/round_2/src/run_round_2_audit.py`, and `project/prototype/round_2/results/mechanism_audit_round_2.json` through the runner's stdout captured by the shell only if an existing project script does so; otherwise render the final JSON content with `apply_patch` from observed stdout.

**Interfaces:** `run_audit() -> dict` includes exact-solution error, shift invariance, gate sweeps, single/multi-triplet ranks, detector denominators, renderer gradients, graph distributions, peak memory, refresh time, reference-step time and overhead ratio.

- [ ] Write an end-to-end test: deterministic images → frozen descriptors → cycles → local ownership → joint gate → allowed renderer/RTC gradient.
- [ ] Require the single-triplet branch to close and the complementary-triplet branch to pass; require full-photo geometry gradient zero.
- [ ] Run the integration test and capture RED before adding the runner/wiring.
- [ ] Implement the wiring and performance measurement with fixed seeds, bounded candidate blocks, `tracemalloc` and `perf_counter`.
- [ ] Run all Round-2 tests; run the audit twice and require deterministic scientific fields while allowing timing fields to vary.
- [ ] Record point/edge/cycle/group distributions and the measured overhead against the frozen 10% kill threshold.

### Task 7: Literature closure

**Files:** update `project/literature/paper_inventory.csv`, `project/literature/verified_references.bib`, and create new Round-2 audit/search artifacts without overwriting Round-1 audits.

**Interfaces:** every added record has two public sources, a unique inventory ID and BibTeX key; RefGaussian and Ref-Gaussian use visibly distinct keys/titles.

- [ ] Verify RefGaussian, Ref-Unlock, RT-Splatting and PolarGuide-GSDR from arXiv plus an independent official venue/DOI/author endpoint.
- [ ] Verify general Fisher/Gauss–Newton observability and nuisance marginalization/information-gating prior art from primary or authoritative publication records.
- [ ] Add inventory/BibTeX entries and a Round-2 collision audit; mechanically verify unique titles, keys, source count and manuscript key closure.

### Task 8: Manuscript, response, and final QA

**Files:** create `project/researcher/manuscript_round_2.md`, `project/researcher/response_round_2.md`, and new Round-2 prototype audits.

**Interfaces:** manuscript H2 sequence is exactly `Abstract`, `Introduction`, `Related Work`, `Preliminaries`, `Method`, `Experimental Design`, `Limitations`, `References`; response repeats C1–C11 with `Reviewer Concern`, `Author Response`, `Revision`, `Location`, `Evidence`, `Remaining Limitation` as exact line-start labels.

- [ ] Draft the complete Chinese manuscript with one (\mathcal L_{\rm RTC}), frozen detector, joint identity gate, split information gates, 2DGS seam, G0a/G0b/G1 freeze and all experiments marked unexecuted.
- [ ] Draft C1–C11 in order, explicitly preserving C6/C7 scope resolutions and answering the reviewer's ten questions.
- [ ] Run structural, LaTeX, BibTeX, evidence-boundary, test-count and generated-number audits.
- [ ] Confirm no `READY`, object result, real CUDA result, PBR result or external-baseline result is claimed.
