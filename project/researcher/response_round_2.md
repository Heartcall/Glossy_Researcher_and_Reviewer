# Response to Round-1 Independent Re-review

Decision type: major revision. Task mode: revision package. Package readiness: `draft_with_placeholders` at the scientific-evidence level because G1–G4 remain unexecuted. We thank the reviewer for identifying the three cross-module inconsistencies and the missing execution freezes. The revision below addresses every C1–C11 item at the formula, algorithm-specification and minimal-integration level; it does not claim object-level readiness or empirical validity.

Reviewer Concern C1:
The novelty boundary omitted RefGaussian, Ref-Unlock, RT-Splatting, PolarGuide-GSDR and general observability/information-matrix precedents; the remaining claim had to be restricted to the specific observation-only identity plus gauge-free gate combination.

Author Response:
We agree. The original literature boundary still made “reflection disentanglement”, “geometry-aware reflection” and “gradient gating” sound broader than the evidence allowed. We added the four direct neighbors and four general estimation references, and we now state that information matrices, nuisance projection and minimum-eigenvalue criteria are standard tools. The only candidate distinction is the conjunction of a frozen observation-only reflection identity detector with a same-residual, per-identity nuisance projection and fixed-scale noise-aware gate on one local surface. We explicitly distinguish RefGaussian (P093, no hyphen; dual SH reflection/transmission) from Ref-Gaussian (P079, hyphen; deferred PBR and inter-reflection).

Revision:
We added P093–P100 to the inventory and verified BibTeX; expanded Related Work with a dedicated direct-neighbor table and an information-theory subsection; added RefGaussian, Reflections Unlock, RT-Splatting and PolarGuide-GSDR to the G3 baseline list; stratified pure-RGB comparisons from pseudo-depth, foundation-prior, HDR and polarization supervision; and removed any implication that reflection separation, specular gradient gating or E-optimality is itself novel.

Location:
`manuscript_round_2.md`, Introduction paragraphs 1–3; Related Work §§“最新直接近邻与消歧” and “信息矩阵与规范处理”; Experimental Design §G3; References [32–39]. Literature evidence is in `project/literature/direct_neighbor_audit_round_2.md`, `paper_inventory.csv`, `verified_references.bib`, `search_log.md` and `literature_notes.md`.

Evidence:
The inventory now contains 100 records: 98 verified entries in BibTeX and the same two pre-existing single-source candidates excluded from BibTeX. All IDs and BibTeX keys are unique. P093–P096 each have arXiv plus an official venue or author endpoint; P097–P100 have DOI/publisher plus institutional or author records. The manuscript contains 39 unique BibTeX keys, all present in the 98-entry verified file.

Remaining Limitation:
No literature audit proves global novelty. P093–P096 were checked at official abstract/project-overview level rather than locally reproduced. CL1+CL2 remains only a conditional joint hypothesis; if G2 lacks non-trivial correct coverage or G3 shows simple filtering/downweighting is non-inferior, the novelty claim fails.

Reviewer Concern C2:
The Round-1 Cauchy loss and robust weights used unprojected $e_g$, whereas the gate Jacobian used $P_ge_g$; common-shift invariance therefore failed. The forward-mode implementation also divided by zero at the exact solution $r=q$.

Author Response:
We agree and traced the exact-solution failure before changing the implementation. The mathematical log map is smooth at $r=q$, but the old forward route differentiated the removable singularity $\arccos(c)/\sqrt{1-c^2}$ through two individually singular primitives, producing literal $0/0$. Round 2 now has one and only one residual, $z_g=P_ge_g$. The objective, Cauchy block weights and Jacobian are all computed from $z_g$. This answers Questions 1 and 4: the optimized quantity is centered $z_g$, and the exact branch uses a small-angle series for the complete ratio, not epsilon masking.

Revision:
The final objective is

\[
\mathcal L_{\rm RTC}=\frac12\sum_g p_gc_\rho^2\sum_i
\log\!\left(1+\frac{\lVert z_{gi}\rVert^2}{c_\rho^2}\right),
\quad
w_{gi}=\frac{p_g}{1+\lVert z_{gi}\rVert^2/c_\rho^2},
\quad
J_g=\partial z_g/\partial\theta.
\]

For $s^2\le10^{-8}$, the forward and analytic routes use $\arcsin(s)/s=1+s^2/6+3s^4/40+5s^6/112$; otherwise they use $\operatorname{atan2}(s,c)/s$. Antipodes remain deterministically rejected at $c\le-1+10^{-8}$. We added exact-solution three-route and common-shift loss/weight/Jacobian regressions.

Location:
`manuscript_round_2.md`, Preliminaries §“球面对数映射与唯一中心化 residual”; Method §“同 residual 的中心化 Cauchy 目标”; `project/prototype/round_2/src/stable_rtc.py`; tests in `test_stable_rtc.py`; root-cause record in `debugging_log.md`; equation audit in `audits/equation_and_dimension_check_round_2.md`.

Evidence:
The old error is reproduced with the original stack trace. At $r=q$, Round-2 analytic, hand-written forward dual and central finite-difference Jacobians agree to a maximum of $3.33\times10^{-13}$. A common two-coordinate shift changes the loss by 0, weights by at most $1.11\times10^{-16}$, and centered Jacobian by at most $4.44\times10^{-16}$. Five isolated C2 tests and all 22 Round-2 tests pass.

Remaining Limitation:
The stable chart is verified only in the NumPy mechanism implementation. The final 2DGS autodiff/CUDA path has not been implemented, and chart dispersion/anchor behavior on real identities remains untested.

Reviewer Concern C3:
Although the graph-builder API was non-circular, the detector, mask, patch, calibrator and coverage definition were not uniquely frozen; detaching a geometry-derived visibility mask was not observation-only, and accepted/proposed was not GT coverage.

Author Response:
We agree. We removed the “raw RGB or frozen feature” choice and froze one primary detector. Its public builder accepts only images, frozen masks and an immutable specification. Current geometry visibility, renderer output, photometric residual and RTC residual have no input path. We also separated proposal acceptance from accepted-correct/GT-eligible coverage. This answers Questions 5–7: the extractor is a normalized 5×5 linear-RGB patch; mask provenance is a frozen observation file; the calibrator is a two-parameter logistic function with an explicit split/freeze ID; and geometry visibility is prohibited from CL1 rather than merely detached.

Revision:
The Round-2 spec fixes patch size 5, stride 1, mutual top-1, $\tau_s=0.8$, endpoint margin 0.1, logistic $p=\sigma(8c-6)$, acceptance threshold 0.8, mask source `frozen_observation_mask_v1`, calibration split `synthetic_train_v1`, and freeze ID `before_g0b`. Similarity is computed in bounded row blocks and cycles are joined through adjacency lists. The manuscript clearly labels $(8,-6)$ as a frozen mechanism instance, not a calibrator-training result. G2 permits at most one replacement trained on an independent calibration split before any held-out test, followed by a permanent freeze.

Location:
`manuscript_round_2.md`, Method §“CL1：唯一冻结的 observation-only detector”; Experimental Design §G2; `project/prototype/round_2/src/frozen_detector.py`; tests in `test_frozen_detector.py`; `audits/detector_and_coverage_audit_round_2.md`.

Evidence:
The immutable dataclass rejects non-5×5 or non-linear-RGB variants. Signature inspection confirms the builder has only three public arguments: images, masks and spec. Four detector tests pass. In the mechanism fixture, reject-all produces both zero proposal acceptance and zero GT coverage. A separate crafted case verifies that `accepted/proposed` and `accepted_correct/GT_eligible` are distinct denominators.

Remaining Limitation:
No physical reflection-identity dataset has been evaluated. The current logistic constants were specified rather than learned in this round, and the successful deterministic patch fixture is not positive evidence for texture, exposure, wide-lobe or cross-object robustness. G2 remains unexecuted.

Reviewer Concern C4:
The full-photo detachment formula was correct, but the Round-1 scalar witness did not traverse Gaussian projection, scale/rotation, opacity, sorting, compositing, densification or a real renderer backward path.

Author Response:
We agree. We replaced the literal-zero witness with a minimal surface-Gaussian forward seam that exercises the named operations. In full-photo, every geometry dual is replaced by one immutable snapshot before projection and compositing, while material remains differentiable. The finite-difference route holds the same snapshot and sort order fixed rather than directly returning zero. This answers Question 10 at the candidate-interface level: position, log-scale, rotation, opacity and surface parameters are geometry blocks; material is active; sort and densification states are frozen inside the refresh interval.

Revision:
The new smoke includes pinhole projection, rotated anisotropic footprint, sigmoid opacity, stable detached depth sort, front-to-back alpha compositing, surface-derived shading and immutable densification snapshots. Regressions require zero full-photo gradients for position/scale/rotation/opacity/surface, non-zero full material gradient, non-zero low-photo gradients for every named geometry block, and non-zero RTC position/surface gradients.

Location:
`manuscript_round_2.md`, Method §“Surface coupling 与 full/low-photo 梯度路由”; Experimental Design §G0b; Limitations paragraph 4; `project/prototype/round_2/src/surface_gaussian_smoke.py`; `test_surface_gaussian_smoke.py`; `audits/renderer_seam_audit_round_2.md`.

Evidence:
Four isolated renderer tests pass. The maximum full-photo geometry gradient is 0, while full material gradient norm is 0.2010. Low-photo norms are non-zero for position (0.07055), log-scale (0.008996), rotation (0.005842), opacity (0.06040) and surface (0.01626); RTC position and surface norms are 2.1320 and 0.7687. Analytic/dual and fixed-snapshot finite differences agree in the tests.

Remaining Limitation:
This is a NumPy dual surface-Gaussian smoke, not official 2DGS/PGSR, CUDA, custom backward, real densification or object training. G1 cannot start until the selected official 2DGS backbone repeats the hook and finite-difference audit for caches, visibility, sorting, densification and kernels.

Reviewer Concern C5:
The six-parameter Monge system was not connected to detector output: CL1 produced exactly three-view groups, while the full-rank audit used an unrelated eight-observation oracle group. Multiple triplets, ownership, nuisance variables and fallback were undefined.

Author Response:
We agree. We chose the reviewer’s second permitted route: keep each three-view cycle as an independent reflection identity with its own $q_g,P_g,W_g$, then stack multiple identities on one detached local surface owner. We do not merge triplets into a shared environment track. This preserves the correct nuisance dimension and makes the CL1→CL2 connection explicit. Actual `build_cycles` outputs now drive the grouping and joint Monge system.

Revision:
`groups_from_cycles` freezes confidence and owner, deduplicates repeated cycles, rejects repeated nodes and mixed owners, and stores each identity’s projector. `assemble_local_system` asserts $\operatorname{rank}(P_g)=2(N_g-1)$, stacks residuals/Jacobians/weights only at the six-parameter $\theta$, and computes the total theoretical rank cap before numerical gating. Empty or conflicting groups return `skip_rtc_keep_surface_terms`. The manuscript fixes one owner mode, `detached_precomputed_patch_id`, and explains that it may group cycles but cannot change detector scores.

Location:
`manuscript_round_2.md`, Preliminaries §“Reflection identity 与独立 nuisance”; Method §“多 identity 的联合表面系统”; `project/prototype/round_2/src/multi_identity.py`; tests in `test_multi_identity.py` and `test_round_2_integration.py`; `audits/equation_and_dimension_check_round_2.md`.

Evidence:
Three isolated ownership/system tests and two end-to-end tests pass. A detector-produced single identity gives a $6\times6$ projected Jacobian with theoretical cap 4 and numerical rank 4, and is rejected. Three complementary detector-produced identities give an $18\times6$ joint Jacobian with cap 6 and numerical rank 6. Repeat-cycle, repeated-node, mixed-owner and empty-group paths are explicitly tested.

Remaining Limitation:
G0b uses oracle UVs, cameras and anchors, so it proves only dimensional and software connectivity. It does not show that an actual 2DGS surface assignment produces complementary identities, stable charts or useful geometry gradients.

Reviewer Concern C6:
The far/near-field inconsistency was resolved by scope contraction and should remain consistently excluded from the core.

Author Response:
We agree and preserve the resolved status. Round 2 does not reintroduce near-field first hits, BVH transport, multiple scattering or a learnable transport residual. The method, detector, equations, G0–G3 protocol, title and limitations all remain far-field, single-bounce and narrow-lobe.

Revision:
We retained the scope statement in the title, Abstract, Preliminaries, Method, Experimental Design kill rules and Limitations. PBR/BVH work appears only as prior art or optional post-G3 audit, not as an RTC generation model.

Location:
`manuscript_round_2.md`, title; Abstract; Preliminaries §“成像范围与表面参数”; Method §“输入、输出与证据范围”; Experimental Design §“总体否决条件”; Limitations paragraph 6.

Evidence:
The Round-2 source tree contains no near-field hit, BVH, transport-network or multiple-scattering module. All executed mechanism fixtures use a fixed far-field direction identity.

Remaining Limitation:
The scope is consequently narrow. Wide lobes, local emitters, close reflectors and multi-bounce transport can invalidate the identity model and are not covered by the proposed experiments.

Reviewer Concern C7:
The corrected Gaussian NLL, epistemic terminology and per-corner UV representation resolved the core issue, provided assets remain post hoc and do not restore failed CL1/CL2 claims.

Author Response:
We agree and preserve the resolved-for-core status. We did not expand Round 2 into an asset method. Geometry, identity detection and gating are isolated from mesh, UV, material and lighting outputs; G4 remains optional and can only be entered after G3.

Revision:
The manuscript retains the correct heteroscedastic Gaussian NLL and epistemic-dispersion terminology only as prior scope decisions, while removing asset equations from the central mechanism. It states that per-corner UV, renderer closure and cross-renderer portability are separate post-hoc audits and that no asset loss may update core geometry.

Location:
`manuscript_round_2.md`, Method §“输入、输出与证据范围”; Experimental Design §G4; Limitations paragraphs 6–7. The prior detailed scope audit remains `project/prototype/round_1/audits/scope_asset_audit_round_1.md` and is referenced read-only.

Evidence:
No Round-2 module implements or reports mesh extraction, UV unwrapping, material baking, PBR accuracy or asset closure. The evidence-boundary JSON explicitly lists `pbr_or_asset_quality` as not established.

Remaining Limitation:
No asset result exists. If G4 is eventually executed, material/light ground truth, seam/tangent/mipmap and cross-renderer tests remain mandatory; representation closure alone is insufficient.

Reviewer Concern C8:
G0–G4 had useful kill rules but lacked G0a/G0b separation, a unique backbone/detector, fixed scene/seed/bootstrap/hardware budgets, and a tractable first-stage baseline set.

Author Response:
We agree. We split the entry gate into G0a mathematical/unit checks and G0b detector→multi-identity→gate→renderer integration. The main backbone is now uniquely 2DGS. We froze a minimal G1 pilot and moved external baselines to G3. This answers Questions 8 and 9: G1 contains six independent scene/objects and 18 paired runs; G2 contains 12 calibration and 24 held-out scenes; scene/object is the bootstrap unit; the backbone is 2DGS and cannot be switched after results.

Revision:
G1 uses two object families, three independent scenes per family and three paired seeds per scene, on one RTX 4090 24GB, with refresh every 100 steps and a 10% refresh/window cap. Seeds are aggregated within scene before a six-scene bootstrap. G2 uses 24 held-out scenes split 8/8/8 across favorable/ambiguous/adversarial regimes and 10,000 scene-level bootstrap resamples; its 12 calibration scenes are disjoint. G1 runs only eight essential same-backbone controls. The 14 direct modern baselines, including P093–P096, are deferred to G3 and stratified by supervision.

Location:
`manuscript_round_2.md`, Experimental Design §§G0a–G3 and “总体否决条件”; `round_2_design.md`; `round_2_implementation_plan.md`; `project/prototype/round_2/src/run_round_2_audit.py`.

Evidence:
G0a/G0b are executable and covered by 22 passing tests; the scientific fingerprint is identical across two audit runs. The G1/G2 numbers, hardware, refresh schedule, bootstrap unit and kill thresholds are now explicit in the manuscript. No G1–G4 result is reported.

Remaining Limitation:
The six-scene G1 is only a go/no-go pilot and is underpowered for a publication-level performance claim. G2 sample counts are a frozen design rather than an executed power analysis. All object, image, external-baseline and GPU experiments remain unexecuted.

Reviewer Concern C9:
The previous local timing did not represent the planned graph/grouping path; ANN or bounded candidates, adjacency joins, group distributions, refresh overhead and a numerical budget were missing.

Author Response:
We agree. We implemented a bounded blockwise candidate path, mutual top-(k), adjacency cycle join and detached grouping. The audit now reports point/edge/cycle/group distributions, maximum similarity-block elements, `tracemalloc` peak, refresh wall-clock, reference-step wall-clock and refresh/100-step-window ratio. The 10% cap is fixed before G1.

Revision:
A separate 32-identity performance fixture uses block size 8 and top-1. It produces 32 points per view; 32 edges for each of the three view pairs; 32 cycles; and four owners with eight identities each. The largest similarity block has 256 elements. Timing fields are excluded from the deterministic scientific fingerprint, while counts and grouping remain deterministic.

Location:
`manuscript_round_2.md`, Method §“刷新时序、复杂度与 fallback”; Experimental Design §G1; Limitations paragraph 5; `run_round_2_audit.py`; `test_round_2_integration.py`; `audits/graph_and_budget_audit_round_2.md`.

Evidence:
On the bundled NumPy CPU smoke, peak traced memory is 232,523 bytes; mean refresh is 2.374 ms; mean reference step is 11.143 ms; and refresh/(100-step window) is 0.00213, below the frozen 0.10 mechanism cap. The integration performance test passes and two runs retain identical non-timing fields.

Remaining Limitation:
This is not ANN, GPU training, high-dimensional learned descriptors or production-scale graph construction. The timing cannot be compared to official 2DGS. G1 must repeat peak GPU memory and wall-clock on the fixed RTX 4090; exceeding 10% closes the RTC path or requires a newly preregistered refresh schedule.

Reviewer Concern C10:
Self-column equilibration made the spectrum invariant to $J\mapsto\varepsilon J$, so the gate measured rank/conditioning but not absolute information relative to measurement noise.

Author Response:
We agree. Current-J column normalization has been removed. We now separate the structural question “are the directions independent?” from the absolute question “are they strong relative to frozen angular noise under fixed physical parameter scales?” This directly answers Question 3. A fixed six-parameter prior standard-deviation vector sets units; a fixed full $2\times2$ angular covariance whitens every residual block; robust confidence weights are applied before information formation.

Revision:
The revised matrix is

\[
J_*=W^{1/2}(I\otimes L_\alpha^{-1})J\operatorname{diag}(\sigma_\theta),
\qquad H_*=J_*^\top J_*.
\]

The structural gate uses theoretical cap, relative numerical rank and condition. The absolute gate uses $\lambda_{\min}(H_*)\ge\lambda_{\rm abs}$. G0a fixes parameter standard deviations $(0.01,0.1,0.1,0.5,0.5,0.5)$ with explicit units and $\lambda_{\rm abs}=0.1$. Threshold-source strings and immutable covariance are returned in every decision.

Location:
`manuscript_round_2.md`, Method §“结构门与绝对信息门”; Experimental Design §G0a; Limitations paragraph 3; `project/prototype/round_2/src/noise_aware_gate.py`; `test_noise_aware_gate.py`; `audits/equation_and_dimension_check_round_2.md`.

Evidence:
Four isolated gate tests pass. $J$ and $10^{-3}J$ both have rank 6 and condition 50, but the smallest absolute information changes from 2 to $2\times10^{-6}$; only the strong system passes. Increasing fixed angular noise yields minimum information 0.02 and closes the absolute gate. A single-triplet theoretical cap of 4 closes before numerical acceptance. No output contains self-column normalization.

Remaining Limitation:
The physical scales, noise covariance and 0.1 threshold are mechanism design values, not an empirically calibrated sensor/descriptor model. G1/G2 must freeze them on disjoint calibration data and test whether the gate predicts geometry benefit; otherwise CL2 fails.

Reviewer Concern C11:
A three-view identity has projected residual rank at most 4 and therefore cannot directly pass a six-parameter Monge gate; the previous (N=8) full-rank result was disconnected from CL1.

Author Response:
We agree. The revised implementation treats this as a hard dimension assertion rather than a tunable numerical condition. One triplet can never pass a required-rank-six gate. Multiple detector-produced triplets contribute independent four-dimensional residual subspaces, each after removing its own two-dimensional nuisance, and are joined only through their shared local surface parameters. This answers Question 2: a CL1 identity remains exactly three nodes; sufficient rank comes from multiple identities on one owner, not from silently changing group size.

Revision:
For every identity, code asserts $\operatorname{rank}(P_g)=2(N_g-1)$. For a local stack, $r_{\max}=\min(6,\sum_g2(N_g-1))$ is computed before SVD. If $r_{\max}<6$, the reason is `insufficient_residual_subspace` and fallback is `skip_rtc_keep_surface_terms`. Three complementary identities retain separate anchors/projectors/weights and form one $18\times6$ joint system.

Location:
`manuscript_round_2.md`, Preliminaries §“Reflection identity 与独立 nuisance”; Method §“多 identity 的联合表面系统”; Experimental Design §G0b; `multi_identity.py`; `noise_aware_gate.py`; `test_multi_identity.py`; `test_round_2_integration.py`.

Evidence:
The single-triplet branch reports theoretical cap 4, projector rank 4 and numerical rank 4, and fails structurally. Three complementary identities report per-projector ranks $[4,4,4]$, joint theoretical cap 6, joint numerical rank 6 and a passing result under the deliberately permissive G0b mechanism threshold. The audit records cycle count 3, group count 3 and joint shape $18\times6$.

Remaining Limitation:
The complementary identities are constructed with oracle cameras/anchors in a deterministic fixture. The test resolves the algebraic incompatibility but does not show that real detector cycles assigned to real 2DGS patches will span six useful directions or pass a calibrated absolute-information threshold.
