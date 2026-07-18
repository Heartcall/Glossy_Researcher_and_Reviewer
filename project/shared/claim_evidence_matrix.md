# 主张—证据矩阵

历史阶段说明：下表记录 `manuscript_round_0.md` 的原始主张；当前状态为 Reviewer round 1 后的 `MAJOR_REVISION`，作者正在进行 round 2。现行主张与证据见后文“Round 1 更新”及后续轮次，不应把本段当作当前状态。

| ID | 论文主张 | 支持证据 | 潜在反证/最近工作 | 所需实验或检查 | 状态 |
|---|---|---|---|---|---|
| CL1 | 经多视图环验证的同源反射对应，可在普通静态多视图中作为表面法线/曲率的正几何证据，而不只是被降权的异常值。 | 经典 Shape from Specular Flow 与 Sparse Reflection Correspondences 证明反射运动/对应携带形状信息（稿件 R10、R11）；二维解析 sanity check 仅证明所写约束在构造条件下可恢复一维曲率。 | 经典反射流和稀疏对应已先占宽泛命题；Ref-NeuS、SSR-GS 已做反射抑制；NeRF-Casting 已建模一致反射。若最终只是把旧残差接入 3DGS，则原创性不足。 | E1 验证对应确实存在；E2 用真值 reflection ID 隔离约束有效性；与降权、经典稀疏对应现代重实现、打乱对应等容量匹配控制对比。 | pending formal review / experiment |
| CL2 | 局部 Fisher/Gauss–Newton 信息谱可识别反射对应对 Gaussian 几何是否可观测，并在低秩、错误匹配或环境无结构时关闭危险梯度。 | 稿件给出局部残差 Jacobian、信息矩阵、有效秩与门控定义；二维无环境结构构造中门控关闭。 | 简单 high-precision hard filtering、置信度阈值或鲁棒核可能达到同样效果；谱门控也可能只是在实现上复杂化已有不确定性权重。 | E3 报告信息谱与真实局部几何收益的 Spearman、ECE、Brier、错误边注入曲线；与 hard filtering、强度置信度、不同鲁棒核作等预算对照。 | pending formal review / experiment |
| CL3 | 通过冻结对应搜索几何、阻断全图视角相关外观到几何的梯度，并仅向通过门控的 RTC 开放几何梯度，可减少高光驱动的 Gaussian 下陷、孔洞和法线污染。 | 稿件明确给出 `stop-gradient` 路径、低反射光度项和损失—梯度审计表。 | Unbiased Depth 已直接分析并修复 glossy 2DGS 的下陷高光 splats；GS-2DGS 使用 foundation 几何先验；Factored-NeuS、Ref-NeuS 等已有 diffuse/specular 几何隔离。 | 分反射/非反射区域记录每项损失的几何梯度、夹角和 influence；对照 Unbiased Depth、mask 删除/降权、无阻断、固定先验与无先验。 | pending formal review / experiment |
| CL4 | 在同一优化闭环中，表面对齐 Gaussians、规范固定的 PBR 分解和不确定性感知 UV 烘焙可导出可审计的网格材质资产，避免把高光固化进漫反射纹理。 | 稿件定义 GGX/环境光参数化、曝光—albedo—环境 gauge、texel 方差、hold-out bake closure 与 BakeGap。 | Ref-Gaussian、GeoSplatting、IRGS、GlossyGS、GS-2DGS、Discretized-SDF GS 已覆盖 mesh/GS/PBR/relighting 的多种组合；故“GS+mesh+PBR”本身不是新贡献。 | E4 仅在几何上限成立后执行；报告 albedo/roughness/normal/env/relighting GT、highlight residual、UV seam、hold-out BakeGap、多初始化协方差；与上述工作公平对比。 | supporting output closure; novelty not claimed |
| CL5 | RTC-GS 的最小不可分创新是“软反射传输环 + 局部信息谱门控”在显式 Gaussian 表面中的组合，而非 SDF、PBR 或网格提取模块拼接。 | 研究者反向检索将主张主动收窄；首稿对经典反射对应、Gaussian 表面、逆渲染和资产方法均作了否定边界。 | Reviewer 独立检索发现至少 24 项潜在碰撞，尤其 GS-2DGS、GlossyGS、GeoSplatting、IRGS、Ref-Gaussian、Discretized-SDF GS 与 Unbiased Depth；目前尚未找到完全相同的 RTC+谱门控组合，但“未找到”不等于新颖性已证实。 | 第 0 轮审稿逐式比较表示、监督、梯度和输出；继续检索 2026-07-17 之前的 reflection correspondence/transport-cycle/observability 近邻；若不能形成表示或监督层本质差异，切换备选或 `REJECT_CONCEPT`。 | pending novelty adjudication |

## 证据边界

- 已核验事实：文献元数据、全文/章节证据、公式与二维脚本行为。
- 尚未核验：任何三维重建、材质、重新打光、运行时间或相对基线性能。
- 本矩阵将在每轮审稿后保留历史主张并更新状态，不删除被削弱或被否定的主张。

## Round 1 更新（作者修订后、再审前）

Round 0 的五项历史主张保留在上表。Round 1 将论文核心收缩为 CL1+CL2；CL3 仅为因果控制，近场和 PBR/资产链不再计作贡献。

| ID | 收缩后的主张 | 新增支持证据 | 仍可能推翻的证据 | 下一门禁 | 状态 |
|---|---|---|---|---|---|
| CL1-R1 | 冻结原始图像/外部描述子、mutual top-(k) 与端点间隔构成的三视图反射身份环，可以在不读取当前几何、renderer 或 RTC residual 的前提下产生非平凡且校准的对应。 | 公共 API 单元测试确认候选构造器没有几何/renderer/residual 输入；one-hot 身份形成 3 个字面环；常量/重复描述子关闭；指标接口含 precision、recall、coverage、PR 和 ECE。 | 当前只使用合成 one-hot/反例；真实图像特征可能无稳定 reflection identity，跨物体自洽环可在满 coverage 下给低 precision。 | G2：带真值 reflection ID 的合成图像，precision 下界 0.90、recall 0.50、coverage 0.20、ECE 上界 0.10；错误几何/重复环境/跨物体反例。 | implementation-consistent; scientific evidence pending |
| CL2-R1 | 球面 log-map 的二维向量残差、Cauchy 块权重、规范投影、Jacobian 与未阻尼信息矩阵可构成同一可执行门控；法线由曲面导出而非独立优化。 | 解析、前向双数与有限差分 Jacobian 一致；显式二维公共环境 gauge 投影；6 参数三维 Monge patch 的 (16\times6) 系统在非退化设置满秩，2 观测设置出现 4 维零空间；独立法线对照可拟合 RTC 而保持错误位置。 | 局部 oracle patch 不包含 Gaussian rasterizer、遮挡、错误对应或全局 chart；谱可能不预测真实 geometry gain，简单 hard filter 可能非劣。 | G0/G1/G3：同一残差的集成 Jacobian、oracle 三维物体位置误差、normal-only/position-coupled 对照、谱—geometry gain 校准与简单过滤非劣检验。 | mathematical/prototype consistency established; object evidence pending |
| CTRL-R1 | full-capacity photometric branch 必须消费 detached geometry snapshot；候选更新和资产离散操作不进入核心几何梯度。 | 回归测试对旧公式观测到几何泄漏导数 5.0，修订后 full-photo→geometry 为 0，而允许的低反射/材质导数保持 0.5；离散路径标为 detached/post-hoc。 | 测试只覆盖标量 seam，不是完整 Gaussian renderer；真实投影、opacity、compositing hook 仍可能泄漏。 | renderer 集成后的参数块梯度单元测试与数值差分；同主干无阻断对照。 | local regression fixed; integration pending |
| SCOPE-R1 | 主方案只处理远场、单次、足够尖锐的反射；near-field/multi-bounce/可学习 transport residual 被移出核心。PBR/UV 只作后置表示审计。 | Round 1 手稿与 scope audit 删除远近场统一贡献；NLL 纠正为一致的 Gaussian 形式，多初始化离散度改称 epistemic，UV 改为 per-corner。 | 输出资产质量、物理材质、重新打光和可移植性均无证据，且不能挽救 CL1/CL2 失败。 | 仅在 G0–G3 通过后进入可选 G4；分别报告 representation closure 与物理真值。 | scope corrected; not a novelty claim |
| NOV-R1 | 最小不可分贡献仅为 observation-only tri-view identity cycle 与 gauge-free same-residual spectrum 的联合。 | inventory 扩至 92 条、BibTeX 90 条；31 条正文引用；N01–N24 碰撞矩阵及 10 个直接近邻公式级审计；Deferred Reflection 标识已纠正。 | 经典 specular flow/sparse RC 先占广义思想；若 CL1 只是过滤或 CL2 不优于 hard threshold，则只剩已有方法组合。 | Reviewer round 1 独立裁决；G2/G3 与最强直接近邻/同主干控制。 | pending independent re-review |

### Round 1 证据边界

- 20 项测试和局部三维 Monge 数值审计属于公式/实现一致性检查，不是物体级论文实验。
- 仍未执行：真实图像对应、Gaussian 物体重建、直接基线、PBR、重新打光、GPU 运行时间与显存。

## Round 2 更新（作者修订后、再审前）

| ID | Round 2 接口主张 | 新增机制证据 | 仍未获得的科学证据 | 当前状态 |
|---|---|---|---|---|
| CL1-R2 | 唯一冻结的 (5\times5) linear-RGB patch detector、observation mask、分块 mutual top-(k)、端点 margin、邻接三环与二参数 logistic calibrator 定义候选；几何/renderer/residual 不进入 score。 | 4 项 detector 测试；reject-all 同时得到 0 proposal acceptance 与 0 accepted-correct/GT-eligible coverage；calibration family/split/freeze id 固定。 | one-hot/fixture 不能证明真实或 path-traced 图像的 reflection identity、PR/coverage/calibration；固定 descriptor 可能能力不足。 | executable candidate; G2 pending |
| CL2-R2 | 唯一 RTC 目标、Cauchy block/weight 和 Jacobian 都作用于 centered (z_g=P_ge_g)；small-angle series 保证 exact solution；结构门与 fixed-scale/noise-whitened absolute gate 分离。 | 5 项 stable residual 测试、4 项 noise gate 测试；common-shift loss difference 0；exact 三路误差 (3.33\times10^{-13})；(10^{-3}J) 保 rank/condition、绝对信息降 (10^{-6}) 并关闭。 | 物理参数尺度、角噪声 covariance 和阈值尚未由真实数据校准；错误 identity 与非 Gaussian 噪声未覆盖。 | formula/unit consistency established; calibration pending |
| LINK-R2 | 多个三视图 identity 各自保留 (q_g/P_g/W_g)，只在 detached local owner 的同一 6 参数 surface block 上堆叠；required rank 不超过理论 residual cap。 | cycle-builder 直接驱动的 3 项测试：单 triplet cap/rank 4 并关闭；三个互补 identities 形成 (18\times6) joint (J)、rank 6；重复/冲突/ownership fallback 已定义。 | owner/anchor/互补 identities 在 fixture 中为 oracle；实际 detector 未证明能产生满秩、物理一致的局部组合。 | dimensionally integrated; G0b/G1 evidence pending |
| CTRL-R2 | full-photo 使用固定 geometry/densification/depth-order snapshot；low-photo 与 RTC 保留允许的几何路由。 | 忠实 NumPy surface-Gaussian seam 覆盖投影、旋转各向异性 footprint、sigmoid opacity、排序与 alpha compositing；full-photo 各几何块 forward/FD 均 0，材质与 low-photo/RTC 非零。 | 不是官方 2DGS/PGSR、CUDA/custom backward 或物体训练；真实 cache/kernel/densification 仍可能泄漏。 | minimal integration consistent; official backbone smoke pending |
| EXEC-R2 | G0a 数学/单元与 G0b detector→joint gate→renderer seam 是 G1 前置；受限分块候选和 adjacency join 有明确 refresh overhead 门限。 | 32 identities、32/32/32 edges、32 cycles、4 个 size-8 groups；峰值 232,523 bytes；CPU refresh 约 2.374 ms；相对 100-step smoke window 为 0.00213，小于预注册 0.10；两次 scientific fingerprint 一致。 | 数值来自低维 CPU fixture，不代表真实 descriptor 密度、GPU 内存、训练吞吐或全局 group 分布。 | bounded smoke only; production/GPU pending |
| NOV-R2 | information matrix、nuisance projection、whitening、E-optimality 与 specular gradient gating 均明确为前序；条件性差异仅为 frozen identity + gauge-free noise-aware positive geometry gate 的联合。 | 文献库 100 条、98 verified；新增 RefGaussian、Reflections Unlock、RT-Splatting、PolarGuide-GSDR 与四项估计理论；39/39 正文 key 闭合。 | 未发现同构不等于新颖性成立；若 fixed detector 失败或 gate 不优于 hard filter/downweight，则联合主张失败。 | pending reviewer round 2 and G1–G3 |

证据状态保持 `candidate_interface_only_not_ready`。所有 G1–G4、物体级、真实图像、官方 2DGS/CUDA、PBR 与外部基线实验均未执行。
