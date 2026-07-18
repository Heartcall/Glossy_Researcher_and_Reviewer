# Round-1 独立再审报告

评审口径：计算机视觉／图形学顶会与高水平期刊；文献截止日期为 **2026-07-17**。本轮完整核对上一轮审稿、作者逐点回复、完整修订稿、共享修订记录与未解决清单、主张—证据矩阵、Round-1 全部源代码／测试／审计／JSON、92 条文献清单、90 条 BibTeX、直接近邻审计、N01–N24 碰撞矩阵及审稿人独立检索材料。本人使用指定 bundled Python 重新运行 20 项测试，结果全部通过。该结果仅计作公式与实现机制证据，不计作真实图像、Gaussian 物体重建、PBR 或可扩展性实验。

## 1. Paper Summary

Round 1 将原先过宽的 RTC-GS 系统收缩为远场、单次、窄反射瓣、已标定静态多视图下的两个联合主张。CL1 从冻结图像观测或冻结外部描述子构建互惠 top-(k) 三视图反射身份环，并禁止当前几何、渲染结果或 RTC residual 进入候选选择。CL2 使用 (S^2) 上二分量 log-map residual、公共环境方向投影和未阻尼 Gauss–Newton 谱，决定 RTC 是否可更新由同一局部表面导出的位置—法线—曲率参数。全容量光度分支读取停止梯度的几何快照；近场、BVH 传输和 PBR 资产链已移出核心。

修订是实质性的。旧标量 (1-r_a^\top r_b) 已被合法的一阶球面向量 residual 替代；解析、手写前向双数和有限差分 Jacobian 在测试点一致；独立法线吸收反例和六参数三维 Monge patch 比旧二维 toy 更有信息；旧 full-photo 梯度泄漏也被回归 seam 捕获并修正。N01–N24、经典 specular flow/sparse RC 和十个主要现代近邻已进入条件性新颖性边界。

然而，修订稿尚未达到 `READY_FOR_EXPERIMENTS`。最关键的新发现是三个跨模块不一致：第一，Cauchy 代价与权重定义在未中心化 (e_g) 上，而谱 Jacobian 定义在 (P_ge_g) 上，故“优化与门控使用同一 residual”仍不成立；第二，CL1 实现只输出三视图组，单组投影后最多秩 4，但满秩六参数 Monge 审计使用了未由 detector 产生的 (N=8) 组；第三，以 Jacobian 自身列范数均衡会消去统一弱敏感度，因此当前标准化谱只能测相关性／条件性，不能单独代表相对于噪声的绝对信息充分性。这些均可通过下一轮公式和最小原型修订解决，所以状态机仍应为 `MAJOR_REVISION`，不是外部证据终态。

## 2. Claimed Contributions

当前可审主张已正确收缩为：

1. **CL1-R1：观测-only 软反射身份环。** 候选边仅由冻结观测描述子、互惠 top-(k)、相似度和端点 margin 产生；三视图代数闭环与校准置信度在 (K) 个几何步骤内冻结。
2. **CL2-R1：规范感知的同残差信息门。** 预期对同一二分量球面 residual 进行 robust weighting、公共环境 nuisance 移除、Jacobian 构造与未阻尼谱分析，只允许信息充分的 RTC 更新表面参数。
3. **CTRL-R1：全路径梯度路由。** full-photo renderer 的全部几何输入读取 detached snapshot；这是因果控制，不是独立新颖性。
4. **SCOPE-R1：远场-only 与事后资产审计。** 近场、多次反射、可学习 transport residual 和可微资产链不再属于核心；NLL、epistemic dispersion 与 per-corner UV 仅保留为后置规范。

CL1+CL2 仍是不可分联合：若观测环没有非平凡正确 coverage，或谱门不优于简单过滤／降权，论文主张即失败。PBR、mesh、UV、SDF/GS、BVH、deferred reflection、梯度阻断或“反射含几何信息”均不能替代该失败。

## 3. Strengths

1. 作者没有用扩大系统范围规避审稿意见，而是删除近场与资产核心主张，正确承认经典反射几何和现代 GS-PBR 的优先权。
2. 球面 log-map residual 的解析导数及归一化链式法则在非奇异测试点正确；独立复跑的 20 项测试全部通过。
3. C3 的 public graph-builder API 确实不接收 geometry、renderer 或 RTC residual；这是真正的接口级非循环修订，而非仅改措辞。
4. C4 的正文公式现在对整个 full renderer 使用 (operatorname{sg}(\theta_g))，且测试明确证明旧公式会产生导数 5.0、修订 seam 为 0。
5. 三维 Monge patch 将 position、normal 与 curvature 置于同一六参数链中；normal-only 对照成功揭示“RTC residual 近零但位置仍错”的退化。
6. G0–G4 比旧 E1–E4 更接近可证伪协议：加入 PR/recall/coverage/calibration、位置主指标、效果量、bootstrap 区间、非劣界和 simpler-control kill rules。
7. 文献资产在机械层面闭合：修订稿 31/31 个 BibTeX key 均存在于 90 条 verified BibTeX；inventory 为 90 verified + 2 single-source，无重复题名或重复 key。
8. 稿件持续明确 20 项测试和 Monge 数值不是物体级结果，未夸大证据等级。

## 4. Major Concerns

### 解决轨迹总表

| ID | Round-1 状态 | 作者是否实质修方法 | 是否仍阻止 READY_FOR_EXPERIMENTS | 核心依据 |
|---|---|---|---|---|
| C1 | **partially resolved** | 是：收缩贡献并补齐 N01–N24/主要近邻 | 是 | 条件性边界已形成，但最新直接近邻和通用 observability 前序仍不完整 |
| C2 | **partially resolved** | 是：替换残差并实现三路 Jacobian | 是 | robust objective 与 projected Jacobian 仍非同一 residual；exact-solution forward mode 失败 |
| C3 | **partially resolved** | 是：候选 API 已非循环 | 是 | descriptor/mask/calibrator 未冻结为唯一算法；物理 reflection identity 仍未验证 |
| C4 | **partially resolved** | 是：公式与局部回归 seam 已修 | 是 | 尚未在实际 Gaussian renderer 的 projection/opacity/compositing 上闭合 |
| C5 | **partially resolved** | 是：三维表面耦合与 normal absorption 已实现 | 是 | 三视图组与 (N=8) 满秩审计不连接；无局部组到物体表面的实现 |
| C6 | **resolved** | 是：近场及可学习 transport 已从核心删除 | 否 | far-field-only 假设、目标、实验和 limitations 一致 |
| C7 | **resolved for the core claim** | 是：NLL/epistemic/per-corner UV 修正且资产降级 | 否 | 资产不再是 CL1/CL2，也不再向几何反传 |
| C8 | **partially resolved** | 是：G0–G4 具有定量 kill rules | 是 | G0 受 C2/C10/C11 影响；G1–G3 的数据、算法与预算仍未完全冻结 |
| C9 | **partially resolved** | 是：报告局部维度、谱、CPU 时间/内存与 fallback | 是 | 当前 graph/join 与局部 grouping 未达生产可执行性，刷新预算未量化 |

### C1 — 新颖性边界大幅改善，但最新直接近邻与信息门前序仍未完全覆盖

- **问题：** 修订稿已覆盖上一轮指定的 N01–N24、十个主要近邻及经典 sparse RC/specular flow，这是实质解决。不过，独立反向检索仍发现截止日前公开且与反射 GS、几何解耦或 gradient gating 直接相关的工作未进入 Related Work／inventory：RefGaussian（反射/透射双 SH 分解）、Ref-Unlock（reflection removal + pseudo-depth 几何监督）、CVPR 2026 RT-Splatting（含 Specular-Aware Gradient Gating）和 CVPR 2026 PolarGuide-GSDR（偏振先验 + deferred reflection）。它们没有显示与 CL1+CL2 完全同构，但进一步证明“reflection disentanglement”“geometry-aware reflection”与“specular gradient gating”不能作为新意。CL2 还缺少对通用 Fisher/Gauss–Newton observability、nuisance marginalization 和 information-based gating 前序的定位。
- **重要性：** 当前唯一可能独立的单元是 CL1+CL2 的特定联合；任何漏掉的同名 gradient gate 或观测性先例都会影响措辞和基线边界。新颖性不能只与 reflective GS 渲染器比较，也需说明信息门本身是标准估计工具还是方法贡献。
- **稿件位置：** Introduction；Related Work §直接近邻与公式级差异；References；G3 baseline list；`direct_neighbor_audit_round_1.md`。
- **需要的修改或证据：** 加入上述四项并按输入／监督／梯度路径说明为何不等价；RefGaussian 与 Ref-Gaussian 必须明确消歧。补一段通用 observability/information-matrix 前序，将新颖性严格写为“在 observation-only reflection identity 上使用特定 gauge-free gate 的联合”，而非 gate 本身。主要来源包括 [RT-Splatting, CVPR 2026](https://openaccess.thecvf.com/content/CVPR2026/html/Shi_RT-Splatting_Joint_Reflection-Transmission_Modeling_with_Gaussian_Splatting_CVPR_2026_paper.html)、[PolarGuide-GSDR, CVPR 2026](https://openaccess.thecvf.com/content/CVPR2026/html/Shan_PolarGuide-GSDR_3D_Gaussian_Splatting_Driven_by_Polarization_Priors_and_Deferred_CVPR_2026_paper.html)、[Ref-Unlock](https://arxiv.org/abs/2507.06103) 与 [RefGaussian](https://arxiv.org/abs/2406.05852)。
- **类别：** writing / evidence。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 这是可在下一轮完成的定位与基线修订，不是不可获得外部证据的阻塞。

### C2 — 球面向量 residual 已修正，但“同一 residual”与 exact-solution Jacobian 仍未闭合

- **问题：** 正面进展是 (e_{gi}=B_g^\top\log_{q_g}(r_{gi})) 的一阶行为和解析导数正确，非奇异点的 analytic/forward-mode/FD 一致。剩余问题有二。第一，§远场二分量 RTC 残差对未投影 (e_{gi}) 定义 Cauchy 代价与 (w_{gi}^{\rm rob})，§CL2 却对 (\tilde e_g=P_ge_g) 定义 (J_g)。若所有观测仅发生公共切空间 shift (e_i=\delta)，则 (P_ge=0)，但稿件的 raw Cauchy loss 仍大于零且权重小于 1；因此优化目标、robust weight 与 gate 并非同一 gauge-free residual。第二，`forward_mode_log_residual_jacobian` 在 (r=q) 的正确解处直接对 `acos` 和 `sqrt(1-c^2)` 求导；独立复核得到 `ZeroDivisionError`，而 analytic 与 FD 在该点一致。现有测试只覆盖非零夹角。
- **重要性：** CL2 的核心承诺就是“同残差谱”。当前 loss 会约束本应被移除的公共环境 nuisance，且 gate 对另一个 residual 评估信息；exact-solution AD 失败也违反 G0。
- **稿件位置：** §远场二分量 RTC 残差，尤其式 (\rho(s_{gi})) 与 (w_{gi}^{\rm rob})；§CL2；`manifold_rtc.py` 第 127–155 行；`test_manifold_residual.py`。
- **需要的修改或证据：** 明确写出最终 (mathcal L_{\rm RTC})。若采用 centered residual，应以 ((P_ge_g)_i) 定义 robust block、权重和 Jacobian；若采用显式 pairwise edges，则 loss、(W) 与 (J) 均须来自同一 edge residual。补公共 shift 不变性测试。forward-mode 对 (c\to1) 必须使用可微级数或稳定 chart，并新增 (r=q) 的 analytic/AD/FD 三路一致测试。
- **类别：** fundamental / method。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 这是公式与最小实现错误，必须先修，不能留给物体级实验解释。

### C3 — 非循环 API 已成立，但 CL1 仍是欠定义 detector 而非已闭合算法

- **问题：** graph-builder 的参数签名确实排除了 geometry/renderer/residual，这是实质进展；one-hot、常量描述子和跨物体反例也正确显示代数环的能力边界。但方法仍允许“原始 RGB 或冻结外部特征”二选一，没有固定 extractor、checkpoint、patch 尺度、反射 mask、候选采样和 calibration function。代码直接把三边 cosine 几何均值当 score，没有实现稿件所称的合成训练校准器。正文又说候选 visibility mask 只需 detach；若该 mask 来自当前几何，detach 只阻断梯度，并不能满足 observation-only 的因果定义。`accepted coverage` 的代码分母是已提出 cycles，而不是 GT-eligible reflection identities／pixels，不能单独阻止候选生成器只提出少数容易边；recall 可部分缓解但定义仍需统一。
- **重要性：** 一个无几何输入的 API 只解决软件循环，不证明稳定的 reflection identity。若输入特征、mask、校准和 coverage 分母不冻结，G2 仍不可复现，作者可在测试集上选择最有利 detector。
- **稿件位置：** Preliminaries §观测描述子与身份组；Method §CL1；§渲染器全路径梯度路由；G2；`cycle_graph.py` 第 77–169 行。
- **需要的修改或证据：** 在进入 G2 前固定一个主 detector 及有限的预注册替代方案，记录 extractor/checkpoint、输入色彩空间、mask 来源、patch 几何、threshold/calibrator training split。明确 visibility 只来自冻结观测或把几何依赖路径移出 CL1。实现并测试 frozen calibrator；将 coverage 定义为 accepted correct opportunities / GT-eligible opportunities，另保留 proposal acceptance rate。真实 reflection identity 与跨物体自洽环的成败必须由 G2 数据回答，不能由 one-hot toy 代替。
- **类别：** method / evidence。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 外部科学有效性可留给 G2，但 detector 的唯一可执行规范必须先在稿件和代码中冻结。

### C4 — Detachment 公式已正确，完整 Gaussian renderer 的因果 seam 尚未验证

- **问题：** 修订公式 (hat I^{\rm full}=R_{\rm full}(\operatorname{sg}[\theta_g],\ldots)) 正确解决了 Round 0 的文字—公式矛盾，标量回归测试也非空洞测试。然而当前代码没有 tensor autograd、Gaussian projection、opacity、sorting、visibility、compositing 或自定义 CUDA backward；`corrected_full_photo_geometry_gradient` 只是直接返回 0 的接口 witness。
- **重要性：** CL1+CL2 的因果归因要求 full appearance 对真实 geometry block 的梯度确实为零。实际 renderer 的缓存、densification 或自定义 kernel 仍可能绕过 Python 层 detach。
- **稿件位置：** Method §渲染器全路径梯度路由；Limitations 第五点；`gradient_routing.py` 与测试。
- **需要的修改或证据：** 在选定的 2DGS/PGSR 主干上做最小 tensor integration：对 position、scale、rotation、opacity、normal/surface 参数注册 hooks，并以 autograd 与有限差分验证 full-photo 梯度为零、low-photo 与 RTC 允许路径非零；候选刷新和 densification 时序也须检查。该 smoke test 是进入物体级训练前置，不要求先报告最终效果。
- **类别：** method / implementation evidence。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 当前仅证明局部 seam 的意图，不证明将实际执行的优化图。

### C5 — 三维表面耦合已建立，但尚未形成与 CL1 输出一致的可观测局部系统

- **问题：** 六参数 Monge patch、表面导出法线和 normal-only absorption 对照是实质改进，说明某个 oracle (N=8) 配置可满秩，也说明双观测配置有四维零空间。但该 (N=8) identity group 不由当前 CL1 实现产生：`build_cycle_graph` 强制 exactly three views，稿件也把 group 定义为三视图环。对单个 (N_g=3) 组，(operatorname{rank}(P_g)=2N_g-2=4)，故任意 (J_g\in\mathbb R^{6\times6}) 实际最多秩 4，不可能满秩约束 (d=6) Monge block。代码没有把多个 triplets 合并为同一 identity track，也没有把多个具有各自 nuisance (q_g) 的 cycles 堆叠到同一局部 surface block。
- **重要性：** 这是 CL1 输出到 CL2 输入的断裂。当前 Monge 满秩结果证明了一个 oracle 八观测模型存在，不证明实际 detector 能构造 gate 所需系统。
- **稿件位置：** Preliminaries §身份组；Method §CL1、§CL2、§表面耦合；`cycle_graph.py` 第 85–102 行；`monge_observability.py`；G0/G1。
- **需要的修改或证据：** 二选一并实现：其一，把跨多个视图 triplets 合并为可审计的 connected identity track (N_g>3)，定义冲突、重复节点和 confidence；其二，对一个局部 surface block 堆叠多个三视图 identities，每个 identity 使用自己的 (P_g,q_g,W_g)，再在联合 (J) 上门控。新增由真实 cycle-builder 输出直接驱动 Monge system 的集成测试，并报告理论最大秩与 nullspace。还需说明局部 chart/patch 如何覆盖 2DGS/PGSR 且不引入自由 normal。
- **类别：** fundamental / method。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 在连接 CL1 与 CL2 前，物体级实现没有合法 gate 输入。

### C6 — 远／近场混合问题已通过真实范围收缩解决

- **问题：** Round 0 的 (q_{ab})、near-field first-hit、BVH 切换、多次散射和可学习 transport residual 已全部从核心目标、代码和 G0–G3 删除。
- **重要性：** 这一收缩消除了不一致生成模型，代价是适用范围显著变窄；稿件已诚实承认。
- **稿件位置：** Abstract；Introduction；Method §核心输入、输出与范围；Limitations 第三点；`scope_asset_audit_round_1.md`。
- **需要的修改或证据：** 无核心方法修改。保持 far-field/single-bounce/narrow-lobe 标签贯穿标题、数据与结论；任何未来 near-field 恢复必须作为新模型单独评审。
- **类别：** resolved scope issue。
- **是否阻止 READY_FOR_EXPERIMENTS：** **否。** C6 判定 **resolved**。

### C7 — 概率、epistemic 与 UV 错误已修，资产主张已正确降级

- **问题：** Gaussian NLL 现在为 (\tfrac12e^{-s}(y-\mu)^2+\tfrac12s)，多初始化量仅称 epistemic dispersion，UV 改为 per-corner；mesh/UV/bake 均为 post-hoc，closure 不再冒充物理正确性。
- **重要性：** 这些修改消除了 Round 0 的公式错误和资产贡献越界。
- **稿件位置：** Method §不确定性与事后资产审计；G4；Limitations 第六点；`scope_asset_audit_round_1.md`。
- **需要的修改或证据：** 核心无进一步修改。若未来执行 G4，仍须分别报告 GT material/light、seam/tangent/mipmap 和跨渲染器结果；在此之前不得声明资产 ready 或 calibrated uncertainty。
- **类别：** resolved method/scope issue；future evidence for optional output。
- **是否阻止 READY_FOR_EXPERIMENTS：** **否。** C7 对 CL1/CL2 判定 **resolved**。

### C8 — G0–G4 更可证伪，但尚未形成唯一、预算闭合的执行协议

- **问题：** 效果量、CI、non-inferiority、PR/calibration 和 no-go 条件是实质改进。当前 G0 仍建立在 C2、C5、C10、C11 未闭合的 gate 上。G1 的“两到三个物体族”没有给出对象数、场景数、bootstrap 单位与功效；G2 未固定 descriptor/mask/calibrator；G3 仍写“2DGS 或 PGSR”，没有固定主干、seeds、硬件、wall-clock matching 容差和失败预算。十个完整公开基线加同主干九类控制在首阶段仍过大。
- **重要性：** 没有唯一算法和预算，预注册阈值仍可在实现选择后被调整；少量场景 bootstrap 也可能产生伪精确区间。
- **稿件位置：** Experimental Design G0–G4 全部；论文否决条件；response C8/C9。
- **需要的修改或证据：** 先定义 G0a（数学/单元）、G0b（CL1→CL2 集成）和最小 G1 pilot；固定一个主干、主 descriptor、scene/seeds 数、bootstrap unit、硬件和最大 refresh overhead。把十个外部基线后置到 G3，G1 只运行同主干必要控制。给出阈值来源；若是设计值，明确在 held-out test 前只允许一次 calibration freeze。
- **类别：** method / experimental design。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 仍可通过下一轮协议和最小集成修订完成，不需要先跑全部真实实验。

### C9 — 局部复杂度已量化，但生产 graph、grouping 与刷新成本仍未闭合

- **问题：** (N=8,d=6) 的 5.17 ms Jacobian、0.089 ms eigensolve 和 3232 bytes 数组工作集是诚实的机制计时；复杂度式和 deterministic fallback 也有价值。但全对 descriptor、full sort、朴素 cycle join 均被作者自己标为不可扩展，且 N=8 grouping 尚不存在于 detector。没有 ANN/adjacency 实现、实际 group-size 分布、刷新周期 (K) 的成本比例、GPU 峰值内存或 renderer-level smoke benchmark。
- **重要性：** G3 的 kill rule 含“刷新成本超过预算”，但预算未数值化，当前实现也不是将被运行的图算法。
- **稿件位置：** Method §原型复杂度；G3/论文否决条件；`observability_and_complexity_round_1.md`。
- **需要的修改或证据：** 在最小合成图像上实现 ANN 或受限候选、adjacency cycle join 和 C5 所需 grouping；报告候选点数、edge/cycle/group 分布、峰值内存、refresh wall-clock 与训练步比例，并预先固定允许的 overhead。无需先完成所有 object experiments，但必须证明计划中的 detector→gate 路径可运行。
- **类别：** method / implementation evidence。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 当前局部谱成本不能代表生产流程。

### C10 — 新问题：列均衡后的谱不能测量绝对信息充分性

- **问题：** 稿件设 (S_{jj}=1/\|J_{:j}\|)，再对 (J_n=PJS) 求谱，并仅以该谱门控。若 (J\mapsto\varepsilon J)，则 (S\mapsto S/\varepsilon)，所以 (J_n) 和全部特征值不变。独立数值检查中，将一个 Jacobian 缩小 (10^{-8}) 后，raw information eigenvalues 缩小 (10^{-16})，但 equilibrated eigenvalues 完全不变。该 gate 可测列相关性、rank 和 conditioning，却不能区分“方向独立但灵敏度远低于测量噪声”的系统。
- **重要性：** CL2 声称“充分局部信息”并使用 (lambda_{\min}^+) threshold；当前归一化把绝对信息幅度消掉，可能允许极弱但条件良好的 RTC。
- **稿件位置：** Method §CL2 式 (S,J_n,H_0)；Limitations 第四点；`observability_and_complexity_round_1.md` §单位与重参数化。
- **需要的修改或证据：** 使用独立于当前 (J) 的预注册物理参数尺度／prior covariance，并按 descriptor/angle noise covariance whiten residual；或将当前 gate 明确降级为 rank/conditioning gate，再另设基于 raw whitened singular values 或预测更新 SNR 的 absolute-information 门。测试应包含 (J)、(10^{-k}J) 与不同噪声方差，证明弱信息会关闭。
- **类别：** fundamental / method。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 这是 CL2 语义与公式的直接矛盾。

### C11 — 新问题：三视图 group 的最大秩与六参数 gate 不相容

- **问题：** 对 CL1 当前输出的单个三视图 group，(P_g\in\mathbb R^{6\times6}) 的秩为 (2\cdot3-2=4)。因此无论反射模型多好，单组 (J_g) 对六参数 Monge block 的秩至多为 4。Round-1 满秩结果依赖 (N=8)、(operatorname{rank}(P)=14)，但 detector 明确只接受 exactly three views。
- **重要性：** 这不是“还缺物体实验”，而是当前两个贡献模块在维度上不能直接组合。若 gate 要求 rank 6，所有实际三环都会 fallback；若只要求 rank 4，则如何沿未观方向更新表面没有定义。
- **稿件位置：** Preliminaries §身份组；Method §CL1/CL2；G0；`cycle_graph.py` 与 `monge_observability.py`。
- **需要的修改或证据：** 与 C5 相同，必须实现多环联合或多视图 identity track，并给出联合 nuisance 投影、权重、最大秩、局部参数 ownership 和 fallback。新增维度断言：任何 gate 的 required rank 不得超过其 residual subspace 理论秩。
- **类别：** fundamental / method。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 在维度闭合前不能进入 object-level gate 实验。

## 5. Minor Concerns

1. `accepted coverage` 当前定义为 accepted/proposed cycles；建议改名 proposal acceptance rate，并另报对 GT-eligible identities/pixels 的覆盖。
2. “visibility mask detached”不等于 observation-only。应明确 mask 是冻结图像观测还是当前几何预测。
3. (q_g) 在 mean 与 medoid 间二选一；需要固定唯一规则、antipode/dispersion threshold 和 refresh 行为。
4. G0 把“平面”整体列为应关闭配置并不普遍成立；应限定为已注册的弱信息平面相机配置，而非声称所有镜面平面不可观。
5. `forward-mode` 是项目自写 dual-number 实现；可称独立实现，但不应让读者误以为已在最终框架的 autodiff engine 中验证。
6. 列均衡 (S) 的 (epsilon_s) 会在近零列产生阈值不连续；应先依据 fixed physical scale 与 noise 判定，而非由数值 epsilon 决定信息。
7. G1 的 bootstrap unit 必须是独立 scene/object，而不是像素或 patch；否则区间会严重过窄。
8. G3 的“不能运行则说明不兼容”合理，但至少应预先区分相同输入假设的主比较与使用 foundation/polarization/HDR 额外监督的参考比较。
9. `claim_evidence_matrix.md` 顶部仍写 Round 0 当前阶段，虽然后部有 Round 1 更新；建议机械更新阶段标签，避免审计歧义。
10. 修订稿 References 的 31 个 key 均闭合；P054/P062 仍是 single-source 且未入 BibTeX/正文，这一排除目前合理，应在文献 README 中保持显式。

## 6. Questions for Authors

1. 最终优化的 RTC loss 是作用于 (e_g)、(P_ge_g)，还是显式 pairwise residual？请给出唯一公式并说明 (W) 从哪个量计算。
2. 一个 CL1 group 是否永远只有三个节点？若是，如何使六参数 gate 通过；若不是，triplets 如何合并为多视图 identity track？
3. 列均衡消除 (J\mapsto\varepsilon J) 的幅度后，CL2 用什么量判断信号相对于 descriptor/angle noise 足够强？
4. 在 (r=q) 时 forward-mode 为何出现除零？最终实现计划使用何种 small-angle chart/series？
5. 主 descriptor 的确切 extractor、checkpoint、patch 定义、色彩空间和反射 mask 来源是什么？“raw RGB 或 frozen feature”何时冻结选择？
6. 校准器的函数族、训练 split 与冻结时点是什么？为何当前代码把未校准 cosine 几何均值直接用于 ECE/Brier？
7. 候选 visibility 是否读取当前几何？若读取，作者为何仍把 CL1 称为 observation-only？
8. G1/G2 分别有多少独立 objects/scenes/seeds，bootstrap 的抽样单位和功效目标是什么？
9. G3 最终选择 2DGS 还是 PGSR，选择规则是否会在看到 G1 结果前冻结？
10. 在真实主干上，哪些 tensors 属于 (\theta_g)，如何验证 projection、opacity、sorting、densification 和 custom backward 不泄漏 full-photo 梯度？

## 7. Novelty Assessment

Round 1 已通过一个重要但有限的门槛：作者现在正确承认“反射恢复形状”、reflective GS、PBR、gradient routing、mesh/SDF、粗糙度门控和资产输出都不是新意，并将差异压缩到 observation-only tri-view identity 与 gauge-aware local gate 的联合。独立检索截至 2026-07-17 仍未发现完全同构的联合，但这不是新颖性证明；C2/C5/C10/C11 尚未形成内部一致算法，G2/G3 也尚未证明该联合优于普通 feature filtering 和 observability heuristics。

| 论文 | 表示 | 高反射建模 | 几何输出 | 材质输出 | 核心差异 | 潜在重合 | 证据位置 |
|---|---|---|---|---|---|---|---|
| **本稿 Round-1 CL1+CL2** | surface-derived local patch，未来接 2DGS/PGSR | frozen observation tri-cycle + (S^2) residual + projected spectrum | 候选 surface/geometry | 非核心 | 观测-only identity 与局部 gate 的联合可能独立 | 目前 loss/gate、group rank 与 absolute information 未闭合 | 修订稿 Method；Round-1 源码/审计 |
| Adato et al., **Shape from Specular Flow** | 连续镜面曲面 | 远场 specular flow 微分约束 | 曲面形状 | 无 | 连续运动场与微分几何 | 已先占“反射是正几何线索” | TPAMI 2010，DOI `10.1109/TPAMI.2010.126` |
| Sankaranarayanan et al., **Sparse Reflection Correspondences** | 局部 quadric | 稀疏 RC、有限运动、未知环境 | 镜面曲面 | 无 | eigen/SOCP 处理经典稀疏对应 | 已先占“反射对应恢复曲面”；本文仅可能在 noisy static GS operationalization 上不同 | CVPR 2010，DOI `10.1109/CVPR.2010.5539826` |
| Ref-NeuS / SSR-GS | neural SDF / GS | 反射消歧、分离或降权 | surface/mesh | 非核心 | 把反射视为负证据 | 本稿必须优于该简单解释 | 修订稿 [6,7] |
| GS-2DGS | 2DGS + foundation geometry priors | reflective geometry/PBR | mesh/surface | material/env | 正几何来自 foundation prior | 直接反射几何基线 | 修订稿 [10]；P076 |
| GlossyGS | hybrid GS inverse rendering | microfacet prior/prefilter | glossy geometry | PBR | 材质先验稳定分解 | PBR 与几何重合，无 identity spectrum | 修订稿 [11]；P077 |
| GeoSplatting | mesh-guided GS | BVH/PBR/interreflection | explicit mesh | BRDF/env | mesh-to-GS 物理逆渲染 | 覆盖外围 scaffold | 修订稿 [12]；P078 |
| Ref-Gaussian | 2DGS deferred PBR | normal propagation/visibility/interreflection | reflective surface | PBR | renderer/mesh consistency | 与反射几何/PBR 重合，无 observation-only cycle | 修订稿 [13]；P079 |
| Discretized-SDF GS | 2DGS + discrete SDF | PBR/projection consistency | SDF/surface | PBR | GS–SDF relightable asset | SDF/asset 已被覆盖 | 修订稿 [14]；P080 |
| Unbiased Depth | 2D surfel | high-gloss depth bias correction | surface/TSDF mesh | 无 | 直接 surface-depth correction | 是更简单的 glossy geometry 修复控制 | 修订稿 [15]；P081 |
| Spec-Gloss Surfels | 2D surfel + deferred PBR | priors/HDR/spec-gloss | geometry | material/env | glossy inverse rendering | 覆盖反射表面和 PBR，无 identity gate | 修订稿 [16]；P082 |
| DeferredGS / Deferred Reflection | GS G-buffer | deferred shading/reflection gradients | Gaussian geometry | buffers/env | per-pixel deferred gradient | 证明 reflection gradient/decoupling 非新意 | 修订稿 [17,18]；P083/P084 |
| MaterialRefGS | 2DGS physical buffers | multi-view material warp/reflection prior | reflective geometry | material/env | consistency 依赖当前 depth/normal | 与多视图一致性接近，但非 observation-only identity | 修订稿 [19]；P085 |
| IRGS / R3DG / GS-IR | GS/surfel + ray tracing | inverse rendering/interreflection | Gaussian/surface | BRDF/light | 完整或近似 light transport | 使 near-field/PBR 不可作为本文贡献 | 修订稿 [20–22]；N08/N10/N11 |
| RAGS / GIP-GS | reflective GS | roughness-aware mixing；glossy-region gated appearance | reflective surface | PBR/appearance | 材质/区域门控 | gate 一词与 glossy geometry 重合，但非信息谱 | 修订稿 [26,27]；N18/N19 |
| RefGaussian / Ref-Unlock | dual reflection/transmission GS | component disentanglement、reflection removal、pseudo-depth | depth/geometry consistency | reflection/transmission appearance | 场景反射分解 | 进一步排除“geometry-aware reflection disentanglement”宽主张 | [RefGaussian](https://arxiv.org/abs/2406.05852)；[Ref-Unlock](https://arxiv.org/abs/2507.06103) |
| RT-Splatting | surface-volume GS | reflection/transmission + specular-aware gradient gating | occupancy/geometry | optical opacity | 对 transmission branch 抑制 specular gradients | gradient gating 名称直接邻近，但无 identity/spectrum | [CVPR 2026 官方页](https://openaccess.thecvf.com/content/CVPR2026/html/Shi_RT-Splatting_Joint_Reflection-Transmission_Modeling_with_Gaussian_Splatting_CVPR_2026_paper.html) |
| PolarGuide-GSDR | 3DGS + polarization | polarization/deferred reflection 双向引导 | geometry/normal | reflection appearance | 额外偏振监督 | 不同输入假设，但是真实 reflective scene 强参考 | [CVPR 2026 官方页](https://openaccess.thecvf.com/content/CVPR2026/html/Shan_PolarGuide-GSDR_3D_Gaussian_Splatting_Driven_by_Polarization_Priors_and_Deferred_CVPR_2026_paper.html) |
| N13–N24 其余登记项 | ASG/2DGS/GS/PBR 多种组合 | anisotropic lobe、radiance transfer、material palette、local light | 多类 GS surface | 多类 PBR/light | 各自占据外围模块 | 未发现 observation-only identity + gauge-free same-residual spectrum 的完整联合 | `collision_matrix_round_1.md` N13–N24 |

**最低新颖性结论：partially resolved / conditional.** 文献边界足以支持“继续研究该窄联合”，但尚不足以支持独立贡献已经成立。作者首先需要修复 C2/C5/C10/C11；此后若 G2 在非平凡 GT coverage 下成功，且 G3 显示信息门优于 hard filtering/downweighting 与直接基线，CL1+CL2 才可能达到发表门槛。

## 8. Technical Soundness

| 审核轴 | Round-1 判定 | 依据 |
|---|---|---|
| (S^2) log-map residual | **局部通过** | 一阶二分量、解析导数和非奇异三路 Jacobian 正确；antipode 有 deterministic reject |
| exact-solution AD | **不通过** | (r=q) 时 forward-mode 除零；现有测试未覆盖 |
| robust loss / gauge / Jacobian 同一性 | **不通过** | loss/weight 用 (e)，Jacobian 用 (Pe) |
| nuisance 投影 | **局部通过** | (P(\mathbf1\otimes\delta)=0) 正确；仍需与最终 robust objective、多个 identities 一致 |
| absolute information | **不通过** | self-column equilibration 消去统一敏感度，缺 noise covariance |
| cycle API 非循环 | **实现层通过** | public builder 无 geometry/renderer/residual 输入 |
| reflection identity 科学有效性 | **无证据** | one-hot 仅实现测试；跨物体反例明确失败 |
| CL1→CL2 维度连接 | **不通过** | 三视图单组最大秩 4，Monge 满秩用 N=8 |
| surface-derived normal | **局部通过** | 六参数 Monge chain 与 normal-only absorption 对照正确 |
| renderer detachment | **公式通过、集成未通过** | 文字/公式已修；标量 seam 非 Gaussian renderer |
| far-field scope | **通过** | near-field/BVH/transport 已一致删除 |
| NLL/UV/asset scope | **通过核心范围** | 公式修正、per-corner UV、post-hoc 且非贡献 |
| complexity | **局部可测、生产未闭合** | 小 (N,d) 数据真实；ANN/grouping/GPU 缺失 |

独立验证结果：指定 bundled Python 下 `python -m unittest discover ...` 为 **20/20 OK**。额外针对未覆盖边界的复核得到：(N=3) 时 projector rank 为 4，(N=8) 时为 14；将 (J) 缩小 (10^{-8}) 后 equilibrated spectrum 不变而 raw spectrum 缩小 (10^{-16})；(r=q) 时 analytic 与 FD 最大差约 (3.33\times10^{-13})，但 forward-mode 抛出 `ZeroDivisionError`。这些检查说明测试通过与完整 CL2 正确性不是同一命题。

## 9. Experimental Adequacy

| 论文主张 | 所需实验 | 当前设计是否覆盖 | 缺失内容 | 不执行时可得出的最强结论 |
|---|---|---|---|---|
| CL2 residual/Jacobian 合法 | 同一 projected/pairwise loss 的 analytic/AD/FD；common-shift invariance；exact solution/antipode | **部分：G0 与 20 tests** | loss/weight/J 不一致；exact AD 失败 | 只能说未投影单边 log-map 导数在非奇异点正确 |
| CL2 信息充分性 | fixed physical scaling + noise whitening；rank/SNR/condition sweeps | **否** | column equilibration 消除绝对幅度；无噪声模型 | 只能把当前谱解释为局部相关性/conditioning diagnostic |
| CL1→CL2 可组合 | detector 产生 groups 后直接构造联合 (J,P,W)；理论与数值 rank | **否** | 3-node group 与 N=8 prototype 断裂 | 只能说 oracle 八观测组可满秩 |
| CL1 自动 reflection identity | held-out path-traced GT identity；PR/recall/GT coverage/ECE；跨物体/重复/饱和 | **设计有 G2，未执行** | 主 descriptor/mask/calibrator 未冻结；coverage 定义不正确 | 只能说 API 不循环且 toy 反例可被度量 |
| surface coupling 防止 normal absorption | oracle 3D objects；position/normal/curvature；free-normal 与 coupled controls | **设计有 G1；局部 toy 已做** | 无 object-level patch transition/Gaussian rasterizer | 只能说局部 Monge construction 存在，不能说物体几何改善 |
| full-photo 不更新 geometry | 实际 2DGS/PGSR tensor hooks + finite difference | **仅标量 seam** | projection/opacity/compositing/densification/CUDA 未测 | 只能支持计算图意图，不支持真实主干因果归因 |
| RTC 优于降权/硬过滤 | fixed-backbone paired G1/G3；10% effect、CI、2% non-inferiority；simpler-control kill | **设计覆盖，未执行** | backbone/scene/seeds/hardware/budget 未冻结 | 只能说协议方向合理，不能说贡献优于普通过滤 |
| CL1+CL2 对直接近邻有价值 | compatible direct baselines + supervision-stratified comparisons | **G3 列表较全** | 新 2026 邻居、兼容规则、运行预算 | 不能支持 SOTA、优势或独立显著性 |
| 生产可扩展 | ANN/adjacency/grouping、refresh overhead、GPU memory/wall-clock | **否；只有局部 CPU** | 实际图构建与 renderer integration | 只能报告 (N=8,d=6) mechanism timing |
| 可选资产审计 | 仅 G0–G3 通过后，分开 closure/GT/portability | **设计覆盖且正确后置** | 无实现与数据 | 不影响 CL1/CL2；不能声明 PBR/asset quality |

G0–G4 的总体顺序合理，但下一轮应先增加一个 **G0b：CL1 detector 输出到联合 CL2 gate 的最小集成门**。在 G0b 通过前，不应开始 G1–G3 的大矩阵。G1 的最小 pilot 只需固定一个主干、少量 oracle objects 和必要同主干控制；十个外部基线应在方法接口闭合后再进入 G3。

## 10. Scores

| 维度 | 分数 | 理由 |
|---|---:|---|
| Originality | **3/5** | 窄联合仍可能独立，但经典 RC 强、信息门是通用工具，且新直接近邻进一步压缩宽主张。 |
| Technical Quality | **2/5** | 多个 Round-0 错误得到实质修复；但 same-residual、group rank 和 absolute-information 三个核心矛盾仍直接影响 CL2。 |
| Significance | **3/5** | 若自动 reflection identity 与信息门均有效，可能改变反射像素只被降权的惯例；当前适用域窄且未有物体证据。 |
| Clarity | **4/5** | 范围、证据边界和 kill rules 明显改善；关键 residual/group/scale 定义仍有跨节不一致。 |
| Reproducibility | **3/5** | 20 项机制测试与源代码可复跑；最终 detector、calibrator、grouping、renderer 和实验预算仍不可复现。 |
| Confidence | **5/5** | 完整核对所有指定材料、全量引用库和独立先验，并复跑测试及新增边界数值检查。 |
| Overall | **4/10** | 这是有实质进展的 Major Revision，但核心模块尚不能内部一致地组合，仍不宜进入大规模实验。 |

## 11. Decision

**MAJOR_REVISION**

本轮为**非终态**，因此不创建 `project/reviewer/final_decision.md`。C6 已解决；C7 对核心主张已解决；C1–C5、C8–C9 为部分解决；新增 C10（self-column equilibration 不能表示绝对信息）与 C11（三视图 group 最大秩和六参数 gate 不相容）。当前阻断不是“只能依赖真实实验或不可得全文”的外部终态：C2 的 projected robust objective 与 exact-solution AD、C5/C11 的多环联合、C10 的 fixed-scale/noise-aware information，以及 C3/C8/C9 的唯一 detector、集成门和预算都可在下一轮通过公式、算法和最小原型修订。故不能使用 `BLOCKED_PENDING_EVIDENCE`。

这也不是降标：在上述非实验方法问题修复前，C1、C2、C3、C4、C5、C8、C9、C10、C11 均继续阻止 `READY_FOR_EXPERIMENTS`。修复后仍必须由 G1–G3 的真实物体／合成图像实验决定 CL1+CL2 是否成立；20 项测试与 Monge patch 永远不能替代这些结果。
