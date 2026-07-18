# Round 2 设计冻结说明

## 目标与证据边界

Round 2 只闭合 Reviewer round 1 指出的公式、算法接口和最小集成门，不执行也不冒充真实图像、Gaussian 物体重建、PBR、真实 CUDA 光栅器或外部基线实验。父任务已经冻结 C1–C11 的修改方向，因此本说明记录已批准的设计选择，而不是重新开放方案选择。

## 冻结方案

1. **唯一 RTC 量。** 每个 identity \(g\) 先形成球面切空间块 \(e_g\in\mathbb R^{2N_g}\)，再用 \(P_g=(I-\mathbf1\mathbf1^\top/N_g)\otimes I_2\) 得到 \(z_g=P_ge_g\)。唯一目标为
   \[
   \mathcal L_{\rm RTC}=\frac12\sum_g p_g c_\rho^2\sum_i
   \log\!\left(1+\frac{\lVert z_{gi}\rVert_2^2}{c_\rho^2}\right),
   \]
   对应的 IRLS 块权重为 \(w_{gi}=p_g/(1+\lVert z_{gi}\rVert_2^2/c_\rho^2)\)，而 \(J_g=\partial z_g/\partial\theta_g\)。Cauchy 块权重、优化 residual 和 Jacobian 都只从 \(z_g\) 计算。公共切空间 shift 必须使目标、权重与 Jacobian 同时不变。
2. **稳定球面局部图。** (r=q) 附近不对 `acos` 或 `sqrt(1-c^2)` 的奇异表达直接求导。使用 (t=r-(q^\top r)q) 及 (\alpha/\sin\alpha=1+s^2/6+7s^4/360+O(s^6)) 的解析小角级数；分支依据无量纲小角图的适用域，不在分母加入 epsilon。对跖点仍确定性拒绝。
3. **结构门与绝对信息门分离。** 预注册物理尺度固定为六参数 prior 标准差，而不是当前 Jacobian 的列范数；角度噪声协方差先白化 residual/Jacobian。结构门检查理论秩上界、数值秩和条件数；绝对门检查白化、固定物理尺度后的最小信息特征值。统一缩小 (J) 或增大噪声必须关闭绝对门。
4. **多 identity 联合。** cycle-builder 输出多个三视图 identity；每个 identity 有独立的 (q_g,P_g,W_g)。它们按冻结局部 patch ownership 堆叠到同一六参数 Monge block。单 triplet 的理论秩上界为 (2(3-1)=4)，不得通过六秩门；互补 triplets 的联合系统可以通过。重复节点、冲突 ownership、置信度、detached grouping 和 fallback 均显式记录。
5. **唯一冻结 detector。** 主方案固定为线性 RGB、固定 (5\times5) 观测 patch 的确定性描述子；反射 mask 来自冻结图像观测标签/离线分割文件，CL1 不读取当前几何 visibility。受限 blockwise mutual top-k、固定相似度与 margin、冻结二参数 logistic calibrator 构成唯一算法。proposal acceptance rate 与 accepted-correct/GT-eligible coverage 分开报告。
6. **2DGS 最小 renderer seam。** 选择 2DGS 作为唯一主干。最小 NumPy dual-number smoke faithfully包含相机投影、二维尺度/旋转、opacity、深度排序、front-to-back alpha compositing 和 detached densification state。full-photo 使用完整 detached geometry snapshot；low-photo 与 RTC 保留几何导数。该 seam 不是官方 2DGS、CUDA 或物体实验。
7. **执行门。** G0a 为数学/单元门；G0b 为 cycle-builder→多 identity→六参数 gate→renderer seam 的最小集成门。G1 仅预注册固定的同主干 pilot，不执行：2DGS、两个物体族、每族三个独立场景、三个配对 seeds，共 18 个 runs；scene/object 为 bootstrap 单位；目标硬件固定为单张 RTX 4090 24GB；refresh 每 100 步一次，refresh wall-clock/对应训练步 wall-clock 上限 10%。十个外部基线后置到 G3。
8. **性能路径。** 使用分块有界候选、邻接表 cycle join 和 detached local ownership grouping；脚本报告 point/edge/cycle/group 分布、`tracemalloc` 峰值、refresh wall-clock 与训练步比例。任何数值均由 round 2 脚本生成。

## 文件边界

- `project/prototype/round_2/src/stable_rtc.py`：稳定球面 residual、同 residual robust 目标与三路 Jacobian。
- `project/prototype/round_2/src/noise_aware_gate.py`：固定尺度、噪声白化、结构门和绝对信息门。
- `project/prototype/round_2/src/frozen_detector.py`：唯一描述子、受限候选、cycle join、冻结校准器和 coverage。
- `project/prototype/round_2/src/multi_identity.py`：identity ownership、联合 Monge Jacobian 与秩上界。
- `project/prototype/round_2/src/surface_gaussian_smoke.py`：最小 2DGS tensor/dual seam。
- `project/prototype/round_2/src/run_round_2_audit.py`：唯一数值结果入口。
- `project/prototype/round_2/tests/`：每个纵向切片的先失败回归。
- `project/prototype/round_2/results/` 与审计 Markdown：脚本结果、调试/TDD/证据边界记录。

## 否决与降级

任何 exact-solution 三路不一致、公共 shift 改变 objective/weight/J、单 triplet 通过六秩门、(10^{-k}J) 未关闭绝对门、reject-all 仍获得 coverage、full-photo 几何导数非零、允许路径导数为零、或 refresh 超过 10% 预算，均关闭 RTC 或判定当前接口 no-go。即使全部机制门通过，结论也只升级为“可进入最小 G1 pilot 的候选接口”，绝不写成 `READY` 或经验有效。
