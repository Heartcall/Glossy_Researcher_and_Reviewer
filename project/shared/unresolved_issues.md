# 未解决问题

## 配置阶段

- 无模型配置阻塞：`gpt-5.6-sol/xhigh` 已通过方式 B 的子线程运行时日志验证。

## 研究阶段

- ResearcherAgent 已完成研究地图、主方案、最小可行性检查与 round 0 首稿；`paper_inventory.csv` 的 41 个枚举已更正为 `metadata_only`，RootAgent 复核通过，首稿现已冻结。
- ReviewerAgent 已完成独立先验检索；首轮正式审稿需逐项对照 24 个潜在碰撞，尤其是 GS-2DGS、GlossyGS、GeoSplatting、IRGS、Ref-Gaussian、离散 SDF relightable assets 与 Unbiased Depth。
- 真实大规模实验不在当前阶段执行，任何经验性能主张均不得标记为已验证。
- 当前二维 sanity check 已由 RootAgent 精确复现，但它只验证解析构造与脚本行为；真实 reflection ID、三维可观测性、Gaussian 几何、PBR 分解和资产质量仍无实验证据。

## 正式审稿 round 0

- 决定：`MAJOR_REVISION`，Overall `3/10`；C1–C9 全部阻止进入 `READY_FOR_EXPERIMENTS`。
- C1：必须逐项纳入 2025–2026 直接近邻并把贡献压缩到可证伪的 RTC+谱门控；纠正 Deferred Reflection 的 arXiv 标识。
- C2：必须把标量点积残差改为球面切空间向量残差，使优化残差、Jacobian、稳健权重和谱门控完全一致。
- C3：必须给出不由待估几何/高容量外观自举生成的对应数据流、环代数和非平凡 coverage 校准；当前二维脚本人工知道错误边。
- C4：必须修正 full-photo 的真实 stop-gradient，并逐项标注 mesh/BVH/UV/kNN 离散路径；用单元梯度测试验证不应更新的参数块为零。
- C5：必须把法线由真实表面导出或施加可积/位置耦合，并用三维局部 patch 做 rank/nullspace 与 normal-only 吸收对照。
- C6：round 1 优先收缩为 far-field-only 主方法；near-field 仅在生成模型、切换与可辨识性闭合后再恢复。
- C7：修正异方差分布参数化；把多初始化离散度写成 epistemic；采用 per-corner UV；明确资产闭环不等于物理正确。
- C8：实验顺序改为 oracle correspondence → 合法残差/谱 → 自动 cycle → 物体级 E2/E3 → PBR；补 PR/coverage、效应量和直接基线。
- C9：必须提供最小三维原型、参数块维度、谱构造/近似、单位缩放与复杂度记录；该原型仍不是论文大规模实验。

## 作者 round 1 修订后、Reviewer round 1 前

- C1：已补 92 条 inventory、90 条双源 BibTeX、N01–N24 碰撞矩阵和 10 个直接近邻；是否达到最低新颖性边界仍待 Reviewer 独立判断。
- C2：已改为同一球面二维向量 residual/robust/Jacobian/undamped spectrum，并有解析/前向/有限差分一致性；完整 renderer 集成未验证。
- C3：候选图 API 已与几何/renderer/residual 解耦并通过合成 cycle 测试；真实图像 reflection identity、非平凡 coverage 与跨物体错误环仍未验证。
- C4：旧梯度泄漏已由回归测试捕获，局部 seam 修正通过；完整 Gaussian rasterizer 的 projection/opacity/compositing 梯度仍未审计。
- C5：法线改为由 6 参数三维 Monge 曲面导出，并显式展示 normal-only 吸收退化；该局部 oracle patch 不能证明物体级表面重建。
- C6：主方法已收缩为 far-field-only；near-field/multi-bounce/transport residual 移出核心，是否充分解决由 Reviewer 判断。
- C7：Gaussian 异方差形式、epistemic 命名和 per-corner UV 已修正；资产闭环降级为可选后置审计，仍无 PBR 证据。
- C8：实验改为 G0→G4 go/no-go，补 PR/coverage/calibration、效应量、bootstrap CI、non-inferiority 与直接基线；实际实验均未执行。
- C9：最小三维原型记录 (N=8,d=6)、Jacobians、谱、尺度敏感性、局部 CPU 时间/内存和 deterministic fallback；真实 GS 可扩展性未验证。

## 正式审稿 round 1 后

- `C6` 已解决：主方法保持 far-field、single-bounce、narrow-lobe；不得在后续静默恢复 near-field。
- `C7` 对核心已解决：NLL/epistemic/per-corner UV 修正，资产链后置且不向核心几何反传。
- `C1` 部分解决：须补 RefGaussian、Ref-Unlock、RT-Splatting、PolarGuide-GSDR，并定位通用 Fisher/Gauss–Newton observability、nuisance marginalization 和 information gating 前序；明确 gate 本身不是创新。
- `C2` 部分解决：最终 RTC loss、robust block/weight 和 (J) 必须都作用于同一个 centered 或 pairwise residual；补 common-shift invariance；修复 (r=q) 时 forward-mode 除零并做三路导数回归。
- `C3` 部分解决：冻结唯一主 descriptor/checkpoint/mask/patch/calibrator/split；几何 visibility 不能因 detach 就称 observation-only；coverage 分母改为 GT-eligible opportunities。
- `C4` 部分解决：必须在选定 2DGS/PGSR 主干上做 tensor smoke test，验证 position/scale/rotation/opacity/surface、projection/compositing/densification 的允许/禁止梯度路径。
- `C5/C11`：单个三视图 group 投影后最大秩 4，不能满秩门控 6 参数 Monge block。必须实现多 triplet identity track 或多个 identity 在同一局部 surface block 的联合堆叠，定义每组 nuisance 与联合 (J)，并从 cycle-builder 直接驱动集成测试。
- `C8`：新增 G0a 数学/单元、G0b detector→gate 集成、最小 G1 pilot；冻结主干、descriptor、对象/场景/seeds、bootstrap unit、硬件与 refresh overhead。
- `C9`：实现受限候选/ANN、adjacency cycle join 与 C5 grouping 的最小生产路径，报告 graph/group 分布、峰值内存、刷新耗时占比和预注册 overhead。
- `C10`：列自均衡谱只能衡量 rank/conditioning，不能衡量绝对信息；需使用预注册物理参数尺度与 residual noise covariance whitening，或另设 raw-whitened SNR/absolute-information 门，并用 (J\mapsto10^{-k}J) 与不同噪声测试关闭弱信息。

## 作者 round 2 修订后、Reviewer round 2 前

- `C1`：已补四个 2026/近期直接近邻和四项通用估计理论，明确 gate 非创新；双源库现 98 条。新颖性仍须独立裁决和 G1–G3。
- `C2`：loss/weight/J 统一到 centered residual；exact-solution singularity 由完整可去奇点级数修复；common-shift 与三路导数测试通过。完整主干仍未验证。
- `C3`：主 detector、mask、patch、candidate、calibrator/split/freeze 与两类 coverage 已唯一化；真实 reflection identity 仍无科学证据。
- `C4`：surface-Gaussian NumPy seam 覆盖主要渲染路径并验证逐参数梯度；官方 2DGS/PGSR CUDA/custom backward 仍未审计。
- `C5/C11`：cycle-builder 已直接驱动 multi-identity 联合 gate；单 triplet rank 4 关闭，三互补 identities 联合 rank 6。owner/anchor/互补性仍为 fixture/oracle。
- `C8/C9`：G0a/G0b 与受限 graph/refresh 路径已实现；CPU fixture overhead 通过预注册 10% 门限，但生产/GPU 扩展未证明。
- `C10`：结构门与绝对信息门已分离；固定物理尺度和噪声 covariance 保留弱敏感度幅度，缩小 (J) 或增大噪声会关闭绝对门；真实尺度/噪声校准仍待 G1/G2。
- `C6/C7` 保持已解决范围，未回归 near-field 或资产主张。
