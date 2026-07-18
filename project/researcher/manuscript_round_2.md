# 冻结反射身份与噪声感知信息门的远场 Gaussian 表面候选框架

## Abstract

高光随视点移动，破坏多视图表面重建所依赖的颜色恒常性；然而，完全删除反射观测也会同时删除由反射定律携带的表面朝向与曲率信息。本文提出一个范围受限、尚待经验验证的候选框架，用于已标定、静态、远场、单次且窄反射瓣的多视图 Gaussian 表面重建。框架先以唯一冻结的 5×5 linear-RGB patch 检测器构造互惠三视图反射身份环，再把多个具有独立环境方向 nuisance 的 identities 堆叠到同一六参数局部 Monge 表面。唯一 RTC 目标、Cauchy 权重与 Jacobian 均由中心化球面对数映射 residual $z_g=P_ge_g$ 产生。几何梯度只有在两道门同时通过时才开放：理论秩／数值秩／条件数构成结构门；固定物理参数尺度和固定角噪声协方差白化后的最小信息特征值构成绝对信息门。测试先行的 G0a/G0b 机制审计中，exact-solution 的解析、前向双数和有限差分 Jacobian 最大差为 $3.33\times10^{-13}$；公共切空间 shift 对 loss 的差为 0；单个三环的秩上界与数值秩均为 4，三个互补 identities 的 $18\times6$ 联合 Jacobian 达到秩 6；将 $J$ 缩小 $10^{-3}$ 保持条件数 50，却把最小绝对信息从 2 降至 $2\times10^{-6}$ 并关闭绝对门。最小 surface-Gaussian smoke 中 full-photo 几何梯度为 0，而 low-photo 与 RTC 的允许参数块均非零。这些结果只支持公式、维度和候选接口的一致性，不支持真实反射身份、物体级 Gaussian 几何、官方 2DGS/CUDA backward、PBR、GPU 可扩展性或外部基线优势。所有 G1–G4 科学实验均未执行；若预注册 pilot 不能显示非平凡身份覆盖与表面位置收益，联合主张即失败。

## Introduction

Gaussian Splatting 提供了高效、显式的辐射场表示，2DGS 与 PGSR 等表面对齐变体进一步改善了几何提取 [1–3]。高反射物体仍构成特殊困难：同一高光通常不固定在同一表面点，光度优化器可以通过移动基元、改变尺度或不透明度、旋转自由法线，或扩大视角相关外观容量来降低误差。现代方法已从着色函数、反射降权、材质先验、延迟渲染、网格／SDF 耦合、深度校正、反射—透射分解和偏振监督等方向处理该问题 [4–7,10–19,25–35]。因此，PBR、反射分解、gradient gating、网格、UV、BVH、延迟着色或“geometry-aware reflection”都不能单独构成本文的新意。

反射并非只有破坏性。镜面流与稀疏反射对应的经典工作已经证明，在受控成像假设下，反射运动或反射身份能够约束表面微分形状 [8,9]。本文提出的问题更窄：在静态多视图中，能否先从冻结图像观测提出反射身份，再只在这些身份相对于噪声确实约束一个耦合表面时开放正向几何梯度？这一问题包含两个不可分条件。第一，候选身份不能读取当前 geometry visibility、renderer 输出、photometric residual 或 RTC residual，否则监督可由被监督变量制造。第二，局部秩良好并不等于信息足够；统一缩小 Jacobian 或增大观测噪声必须能够关闭门控。

本文把候选贡献限制为 CL1+CL2 的特定联合。**CL1** 是 observation-only reflection identity：唯一主检测器读取冻结观测掩码中的 5×5 linear-RGB patch，通过有界分块 mutual top-$k$、端点 margin、三视图邻接闭环和冻结二参数 logistic 函数产生置信度。**CL2** 是同 residual、去规范且噪声感知的信息门：每个 identity 具有自己的坐标锚 $q_g$、中心化投影 $P_g$、稳健权重 $W_g$ 与 nuisance；多个 identities 只在同一六参数 Monge surface owner 上联合。loss、weight 与 Jacobian 全部来自 $z_g=P_ge_g$。结构门先验证 residual 子空间足以覆盖待更新参数；绝对门随后在固定物理参数尺度与角噪声白化下检查最弱信息方向。局部可辨识性、规范自由度、变量投影和 E-optimality 是标准估计理论 [36–39]；本文不把 information matrix 或最小特征值本身声明为新颖性。

Round-2 修订完成的是非实验性的机制闭合。exact-solution 的可移奇点改用完整小角级数；单三环最大秩 4 被写入断言，三个具有独立 nuisance 的互补三环可以联合形成六秩系统；当前 Jacobian 的列范数不再用于定标；full-photo 停止梯度被扩展到包含投影、各向异性 footprint、不透明度、排序和 alpha compositing 的最小 surface-Gaussian 计算图。22 项 Round-2 测试通过，但它们不回答 CL1 在真实或路径追踪图像上是否找到物理反射身份，也不回答 CL2 是否优于硬过滤或连续降权。因此，本文将证据状态写为 `candidate_interface_only_not_ready`。G1 最小 2DGS pilot、G2 detector 验证、G3 物体级比较和 G4 可选资产审计均为预注册而未执行的设计。

## Related Work

### Gaussian 表面、反射外观与几何修复

3DGS、2DGS 与 PGSR 建立了从体状 Gaussian 到表面对齐 primitive 的表示谱系 [1–3]。Ref-NeRF 以反射方向结构化视角相关外观，GaussianShader 把着色函数与法线处理引入 Gaussian 渲染 [4,5]。Ref-NeuS 与 SSR-GS 通过不确定性、异常性或反射分离减少错误光度几何梯度 [6,7]。GS-2DGS、GlossyGS、Ref-Gaussian、Discretized-SDF GS、Unbiased Depth、Spec-Gloss Surfels、DeferredGS、Deferred Reflection 与 MaterialRefGS 已分别覆盖 foundation geometry priors、材质先验、延迟 PBR、GS–SDF、光泽深度偏差、specular-glossiness、法线传播和多视图材质一致性 [10–19]。这些工作要求本文同时比较“删除／降权反射”的简单控制和直接反射几何基线，而不能把外围资产链包装成贡献。

### 反射是正几何线索，但不是无条件监督

Shape from Specular Flow 将远场反射运动与曲面微分性质联系起来 [8]；Sparse Reflection Correspondences 在有限运动与局部曲面假设下从稀疏身份恢复镜面形状 [9]。二者已先占“反射含几何信息”和“反射对应可恢复曲面”的广义思想。本文的待证差异仅在静态 Gaussian operationalization：候选由观测-only detector 产生，错误环通过显式指标否决；多个反射 identities 具有独立 nuisance；仅当它们在同一局部表面上的联合白化信息通过固定门限时，RTC 才进入几何更新。

### 最新直接近邻与消歧

RefGaussian（无连字符）把每个 Gaussian 的外观分为 transmission 与 reflection 两组球谐分量 [32]；它不同于本文先前引用的 Ref-Gaussian（有连字符），后者使用 2DGS deferred PBR、材质感知法线传播和 inter-reflection [13]。Reflections Unlock 采用 geometry-aware dual branch、reflection removal、pseudo reflection-free image 与 pseudo depth [33]。RT-Splatting 联合 reflection/transmission，并已明确提出 specular-aware gradient gating [34]。PolarGuide-GSDR 使用偏振先验与 deferred reflection 协同约束法线和外观 [35]。这些工作进一步排除了“首次反射分解”“首次 geometry-aware reflection”和“首次 specular gradient gating”等宽主张。

| 方法 | 输入／额外监督 | 反射机制与梯度路径 | 与 CL1+CL2 的剩余差异 |
|---|---|---|---|
| RefGaussian [32] | posed RGB | 双 SH transmission/reflection 与局部正则 | 无冻结 raw-image identity cycle 或同 residual 绝对信息门 |
| Reflections Unlock [33] | RGB + pseudo reflection-free/depth | dual branch 与伪深度几何监督 | 监督更强；不从固定 5×5 linear-RGB detector 建 identity |
| RT-Splatting [34] | 反射／透射场景 RGB | specular-aware gate 抑制错误梯度进入 transmission branch | 已覆盖负向梯度门；无 identity-cycle 驱动的正几何信息门 |
| PolarGuide-GSDR [35] | RGB + 偏振 | 偏振先验与 deferred reflection 双向引导 | 输入条件不同；无 observation-only RGB identity gate |

### 信息矩阵与规范处理

局部 identification 与信息矩阵非奇异性的联系属于经典统计理论 [36]；bundle adjustment 系统讨论了 gauge freedom、正规方程与 nuisance 消元 [37]；variable projection 为分离 nuisance 后分析保留变量提供了经典工具 [38]；E-optimal design 以最小信息特征值关注最弱方向 [39]。本文仅把这些标准思想用于一个特定接口：先按 identity 独立移除二维公共环境 shift，再用固定物理尺度和固定角噪声定义绝对信息。所谓候选新颖性只能是 CL1+CL2 的联合，而不是 Gauss–Newton、投影、白化或最小特征值。

GS-IR、Relightable 3D Gaussians、IRGS、NeRO、Factored-NeuS 以及 GlossGau、RAGS、GIP-GS、GOGS、RGS-DR、MaterialClusterGS 和 GS-ID 已覆盖 inverse rendering、ray tracing、inter-reflection、各向异性光泽瓣、粗糙度条件混合、区域门控、残差着色和材质调色板 [20–31]。因此，只有当 observation-only identities 具有非平凡正确 coverage，并且噪声感知联合门优于同主干硬过滤／降权时，本文的窄联合才可能成立。

## Preliminaries

### 成像范围与表面参数

对视图 $v$，已知 $K_v,[R_v\mid t_v]$ 和相机中心 $c_v$。核心假设物体静态、相机已标定、照明为远场、反射只经历一次且反射瓣足够窄。局部几何由六参数 Monge 图拥有：

\[
z(u,v)=z_0+au+bv+\frac12k_{uu}u^2+k_{uv}uv+\frac12k_{vv}v^2,
\qquad
\theta=[z_0,a,b,k_{uu},k_{uv},k_{vv}]^\top .
\]

位置与单位法线为

\[
X(u,v)=[u,v,z(u,v)]^\top,
\qquad
n(u,v)=\frac{[-\partial_uz,-\partial_vz,1]^\top}
{\lVert[-\partial_uz,-\partial_vz,1]\rVert_2}.
\]

从表面点指向相机的方向和镜面反射方向定义为

\[
v_i=\frac{c_i-X_i}{\lVert c_i-X_i\rVert_2},
\qquad
r_i(\theta)=2(n_i^\top v_i)n_i-v_i\in S^2.
\]

自由逐 Gaussian 法线不属于 $\theta$，也不得接收 RTC 梯度；这防止法线在位置不正确时独立吸收反射约束。

### Reflection identity 与独立 nuisance

一个 identity $g$ 是被 detector 判定为观察同一远场环境特征的三视图 cycle，而不是同一表面点 correspondence。它含 $N_g=3$ 个观测、冻结置信度 $p_g$、独立坐标锚 $q_g\in S^2$、切空间基 $B_g\in\mathbb R^{3\times2}$、投影 $P_g$ 和一个停止梯度的 local surface owner。多个 identities 可以属于同一 surface owner，但不能共享 $q_g$、$P_g$ 或稳健权重。

在完整算法中，$q_g$ 唯一取刷新边界处 stop-gradient 反射方向的归一化算术均值；均值范数为零、任一方向满足 $q_g^\top r_{gi}\le-1+10^{-8}$，或跨出预注册 chart dispersion 时拒绝 identity。切空间第一轴选择与 $q_g$ 绝对内积最小的标准坐标轴投影并归一化，第二轴由叉乘确定。G0b 机制 fixture 直接提供固定 oracle anchors，因此只测试独立 nuisance 的维度连接；它尚未验证实际 anchor 生成。

### 球面对数映射与唯一中心化 residual

令 $c=q^\top r$，$t=r-cq$，$s=\lVert t\rVert_2$，则

\[
\log_q(r)=\frac{\operatorname{atan2}(s,c)}{s}t,
\qquad
e_{gi}=B_g^\top\log_{q_g}(r_{gi})\in\mathbb R^2.
\]

当 $s^2\le10^{-8}$ 且 $c>0$ 时，不分别对 `acos` 与 `sqrt` 求导，而对完整比值使用

\[
\frac{\arcsin s}{s}=1+\frac{s^2}{6}+\frac{3s^4}{40}
+\frac{5s^6}{112}+O(s^8).
\]

堆叠 $e_g\in\mathbb R^{2N_g}$，以

\[
P_g=\left(I_{N_g}-\frac1{N_g}\mathbf1\mathbf1^\top\right)\otimes I_2,
\qquad z_g=P_ge_g
\]

移除每个 identity 的二维公共切空间 shift。$z_g$ 是全文唯一被优化、加权和微分的 RTC residual。

## Method

### 输入、输出与证据范围

输入是 posed linear-RGB 图像和冻结的 observation masks。主输出是候选表面与审计日志：detector signature、points/edges/cycles、proposal acceptance、GT-eligible coverage、identity owner、$q_g,P_g,W_g$、理论秩上界、数值秩、条件数、最小绝对信息和 fallback 原因。材质、光照、网格、UV 与 PBR 资产不是 CL1 或 CL2 的输出。近场、多次反射、可学习 transport residual 和当前几何可见性均不进入核心。

### CL1：唯一冻结的 observation-only detector

每个 mask 内采样点由 5×5 linear-RGB patch 展平并 $L_2$ 归一化。Round-2 主 spec 固定 patch size 5、stride 1、mutual top-1、相似度阈值 $\tau_s=0.8$、两端 top-1/top-2 margin $\tau_m=0.1$，并按 block size 计算相似度；G0b 使用 block size 2，性能 fixture 使用 8。掩码来源必须标记为 `frozen_observation_mask_v1`，不允许以 `detach(current_geometry_visibility)` 代替。

对视图 $a,b$，余弦相似度为 $s_{ij}^{ab}=\langle\bar d_i^a,\bar d_j^b\rangle$。只有互为 top-1、超过 $\tau_s$ 且两端 margin 均超过 $\tau_m$ 的边才保留。邻接表连接满足

\[
(i,j)\in G^{01},\qquad(j,k)\in G^{12},\qquad(k,i)\in G^{20}
\]

的 cycles。原始分数 $c_g=(s_{ij}^{01}s_{jk}^{12}s_{ki}^{20})^{1/3}$，冻结 logistic 为

\[
p_g=\sigma(8c_g-6),\qquad p_g\ge0.8\;\text{时接受}.
\]

该二参数实例带 provenance `synthetic_train_v1` 和 freeze ID `before_g0b`。本轮没有执行真实 calibrator training；因此 G2 必须把这组常数保持不变，或在任何 held-out test 之前仅用独立 calibration split 完成一次替换并冻结。不得在 G2 test 或 G1 几何结果后调参。

builder 的公开签名只含 images、masks 与 immutable spec。重复 cycle 去重；cycle 内重复节点、缺失 owner、混合 owner 或缺失 anchor 均拒绝。owner 可以在刷新边界由当前基础表面给出，但必须复制为 `detached_precomputed_patch_id`，且只能决定 residual 堆叠位置，不能改变 detector 边、分数或置信度。

### 同 residual 的中心化 Cauchy 目标

唯一 RTC 目标为

\[
\mathcal L_{\rm RTC}
=\frac12\sum_g p_gc_\rho^2\sum_{i=1}^{N_g}
\log\!\left(1+\frac{\lVert z_{gi}\rVert_2^2}{c_\rho^2}\right),
\]

相应 IRLS 块权重为

\[
w_{gi}=\frac{p_g}{1+\lVert z_{gi}\rVert_2^2/c_\rho^2},
\qquad
W_g=\operatorname{diag}(w_{g1},w_{g1},\ldots,w_{gN_g},w_{gN_g}),
\qquad
J_g=\frac{\partial z_g}{\partial\theta}.
\]

因此，公共 shift $e_{gi}\mapsto e_{gi}+\delta$ 同时保持 loss、weights 与 $J_g$ 不变。不存在以 raw $e_g$ 计算 loss、再以 $P_ge_g$ 计算 gate 的旁路。

### 多 identity 的联合表面系统

单个三视图 identity 的 residual 子空间维数至多为

\[
\operatorname{rank}(P_g)=2(N_g-1)=4,
\]

所以它不能通过六参数门。对同一 owner 的 $G$ 个 identities，保持各自 nuisance 后堆叠

\[
z=\begin{bmatrix}z_1\\\vdots\\z_G\end{bmatrix},\quad
J=\begin{bmatrix}J_1\\\vdots\\J_G\end{bmatrix},\quad
W=\operatorname{blkdiag}(W_1,\ldots,W_G),
\]

并在数值门前断言

\[
r_{\max}=\min\!\left(6,\sum_{g=1}^{G}2(N_g-1)\right)\ge6.
\]

多个三环不是合并为一个共享环境 identity，而是作为独立二位 nuisance 约束同一个 Monge block。空组、单三环、冲突 owner 或任何 $r_{\max}<6$ 的系统确定性执行 `skip_rtc_keep_surface_terms`。

### 结构门与绝对信息门

令 $\Sigma_\alpha=L_\alpha L_\alpha^\top$ 为冻结二维角噪声协方差，$\sigma_\theta$ 为固定物理参数标准差。对每个二维块白化并按稳健置信度加权：

\[
J_*=W^{1/2}(I\otimes L_\alpha^{-1})J
\operatorname{diag}(\sigma_\theta),
\qquad H_*=J_*^\top J_*.
\]

结构门先检查：理论秩上界至少为 6；相对奇异值容差下的数值秩为 6；保留奇异值条件数不超过预注册阈值。绝对门再检查

\[
\lambda_{\min}(H_*)\ge\lambda_{\rm abs}.
\]

两门必须同时通过。当前 $J$ 的列范数从不进入尺度，因此 $J\mapsto\varepsilon J$ 保持结构条件数，却使绝对信息按 $\varepsilon^2$ 缩小。G0a 固定 $\sigma_\theta=(0.01,0.1,0.1,0.5,0.5,0.5)$，单位为 $(\mathrm m,1,1,\mathrm m^{-1},\mathrm m^{-1},\mathrm m^{-1})$，并使用 $\lambda_{\rm abs}=0.1$；这些是机制设计值，不是物体级校准结论。G1/G2 held-out test 前只允许在独立 calibration split 上一次冻结噪声协方差与阈值来源。

### Surface coupling 与 full/low-photo 梯度路由

RTC 只更新表面拥有的 position、slope 与 curvature。Gaussian orientation／normal 由表面导出；“每观测自由法线”只作为吸收反例。渲染分支定义为

\[
\hat I^{\rm low}=R_{\rm low}(\theta_g,\theta_d),
\]

\[
\hat I^{\rm full}=R_{\rm full}
\!\left(\operatorname{sg}[\theta_g],\theta_m,\theta_l,
\epsilon_\psi(\operatorname{sg}[\theta_g],v)\right).
\]

full-photo 的 position、scale、rotation、opacity、surface/normal、visibility、sort 与 densification state 都必须来自同一停止梯度 snapshot；full material／light／appearance 保持 active。low-photo 可更新 geometry；通过门控的 RTC 只更新 position 与 surface blocks。最小 NumPy dual smoke 实际穿过 pinhole projection、旋转各向异性 footprint、sigmoid opacity、稳定深度排序与 front-to-back alpha compositing；有限差分固定同一 snapshot，不直接返回零。

### 刷新时序、复杂度与 fallback

1. 以低反射光度与表面正则初始化固定 2DGS 主干。
2. 每 100 步读取冻结 linear-RGB/mask，分块建立 mutual edges 与 cycles。
3. 在刷新边界复制 local owner、$p_g,q_g,B_g$ 和 densification/sort snapshot，并在区间内冻结。
4. 对每个 identity 计算 $z_g,w_g,J_g$，再按 owner 堆叠。
5. 先执行理论秩与结构门，再执行绝对信息门。
6. 仅在两门通过时加入 $\mathcal L_{\rm RTC}$；否则保持 surface/low-photo 项。
7. full-photo 永远只读取 detached geometry snapshot。

有界图性能 fixture 中，每视图 32 点，三对视图各 32 边，产生 32 cycles，按 owner 分为 4 组、每组 8 identities；最大相似度块含 256 元素。bundled CPU 上 `tracemalloc` 峰值为 232,523 bytes，refresh 均值 2.374 ms，参考 step 均值 11.143 ms，每 100 步的 refresh/window 比为 0.00213，低于 0.10 机制 kill threshold。计时只描述小型 NumPy fixture，不外推到 GPU 训练。

## Experimental Design

G0a/G0b 是已执行的公式与最小集成审计，不是科学实验。所有 G1–G4 物体、图像、基线、PBR 与 GPU 实验均未执行；下述数字是预注册设计或机制 fixture 输出，不是经验性能。

### G0a：数学与单元门（已执行，非科学实验）

22 项 Round-2 测试全部通过。exact solution 三路 Jacobian 最大差 $3.33\times10^{-13}$；公共 shift 的 loss 差为 0、权重最大差 $1.11\times10^{-16}$、Jacobian 最大差 $4.44\times10^{-16}$。强 $J$ 的数值秩 6、条件数 50、最小绝对信息 2；$10^{-3}J$ 的秩与条件数不变，最小信息为 $2\times10^{-6}$ 并关闭绝对门；增大固定角噪声后最小信息 0.02，同样低于 0.1。对跖点确定性拒绝。G0a 只说明实现符合冻结方程。

### G0b：CL1→CL2→renderer 最小集成门（已执行，非科学实验）

确定性 images/masks 产生 3 cycles，并形成 3 个具有独立 $q_g,P_g,W_g$ 的 identities。单三环理论上界 4、数值秩 4，门控因 `insufficient_residual_subspace` 关闭；三个互补 identities 形成 $18\times6$ Jacobian，理论上界和数值秩均为 6，并在故意宽松的 G0b 机制阈值下通过。其结构条件数为 4166.28，最小绝对信息为 0.00308；这些值不能用作 G1 阈值。renderer seam 的 full-photo geometry 最大梯度为 0，full material 范数为 0.201；low-photo 的五个 geometry blocks 与 RTC position/surface 均非零。G0b 使用 oracle cameras/anchors 和合成 one-hot-like patches，只证明接口可连接。

### G1：固定 2DGS 的最小 oracle pilot（未执行）

主干唯一固定为 2DGS，不再在 2DGS/PGSR 之间选择。pilot 含两个路径追踪物体族，每族三个独立 scenes，每个 scene 三个配对 seeds，共 18 runs；同一 scene 的 seeds 先聚合，bootstrap 单位是六个独立 scene/object，而不是 pixel、patch 或 seed。硬件固定为单张 RTX 4090 24GB；refresh 每 100 步一次，refresh/100-step training window 上限 10%。

必要同主干控制仅包括：删除反射像素、连续反射降权、硬 identity filtering、centered robust RTC 无 gate、结构门-only、结构+绝对门、自由法线 RTC 与耦合表面 RTC。主要指标为反射区域对称 Chamfer-$L_1$ 和位置 RMSE；相对于最佳非 RTC 控制需至少降低 10%，scene bootstrap 95% 区间排除 0；非反射几何相对非劣界为 $+2\%$。该六场景 G1 只是 go/no-go pilot，不能支持论文级 SOTA 结论。若 oracle identities 不能改善位置，或自由法线取得相同位置收益，停止 G2–G4。

### G2：自动 reflection identity（未执行）

G2 固定 12 个独立 calibration scenes 与 24 个 held-out test scenes；test 分为有利、歧义和对抗三层，每层 8 scenes，覆盖环境熵、重复／常量环境、粗糙度、曝光、饱和、遮挡、基线与跨物体反射。detector 是确定性的，不以随机 seed 复制；bootstrap 单位为独立 scene，10,000 次重采样。报告完整 PR、precision、recall/GT-eligible coverage、proposal acceptance、ECE 与 Brier。预注册有利层下界为 precision 0.90、GT coverage 0.20，ECE 上界 0.10；reject-all 的 coverage 必须为 0。高置信跨物体 cycle 或通过极少提议取得高 precision 均为 kill condition。calibration scenes 只允许一次冻结 logistic 参数和阈值，test 不得反馈调参。

### G3：物体级比较与门控预测性（未执行）

只有 G1/G2 均通过才执行 G3。所有同主干控制共享初始化、mask、detector、渲染容量、优化步数和 wall-clock。直接基线包括 GS-2DGS、GlossyGS、GeoSplatting、Ref-Gaussian、Discretized-SDF GS、Unbiased Depth、Spec-Gloss Surfels、DeferredGS、Deferred Reflection、MaterialRefGS、RefGaussian、Reflections Unlock、RT-Splatting 和 PolarGuide-GSDR [10–19,32–35]。比较按监督条件分层：纯 posed RGB 为主比较；foundation priors、pseudo depth、偏振、HDR 或其他额外监督只作参考比较。不能忠实运行时记录具体输入／许可／接口不兼容，不以缺失结果冒充劣势。

G3 重复 G1 的位置主指标，并报告信息统计与局部几何收益的 scene-level Spearman 相关、通过概率校准和误差注入曲线；相关下置信界目标为 0.30。若硬过滤或连续降权在预注册 2% 界内对结构+绝对门非劣，CL2 不被支持为贡献。十个以上外部基线不进入 G1 pilot，以保持前置预算闭合。

### G4：可选 PBR 与资产审计（未执行）

只有 G3 通过才允许 G4。分别报告表示闭合、保留 BRDF/光照真值误差、新光照渲染、逐角 UV seam/tangent/mipmap 和跨渲染器可移植性。多初始化方差只称 epistemic dispersion。G4 不能挽救失败的 CL1 或 CL2，也不把 Gaussian–mesh 重渲染一致解释为物理正确性。

### 总体否决条件

出现以下任一项即 no-go：真实 G2 无法同时获得 precision 与 GT coverage；单三环通过六秩门；统一弱化 $J$ 或增大噪声未关闭绝对门；oracle RTC 不改善表面位置；自由法线吸收相同收益；full-photo 在官方主干任一 geometry/cache/custom-backward 路径泄漏梯度；简单过滤／降权非劣；或 RTX 4090 上 refresh 超过 10% 预算。不得用近场、PBR 或资产结果补偿这些失败。

## Limitations

第一，CL1 的物理有效性完全未建立。G0b patch fixture 的 precision 和 GT coverage 均为 1，只证明指标与 deterministic join 的实现；它没有纹理混淆、宽反射瓣、曝光、遮挡或跨物体路径。二参数 logistic 只是冻结常数，尚无真实 calibration 证据。

第二，G0b 的 cameras、anchors、UV 与 owner 含 oracle 构造。三个 identities 达到联合秩 6 只说明维度上不再矛盾，不说明实际 detector、当前表面分配和 anchor 规则会产生互补信息。结构条件数 4166.28 也显示该 toy 系统并不适合作为通用阈值来源。

第三，绝对信息门的物理尺度、噪声协方差与 $\lambda_{\rm abs}$ 是预注册设计量，不是已校准的测量模型。固定尺度修复了 self-column equilibration 消除幅度的问题，却没有证明这些尺度适用于真实 2DGS。错误 identities、非 Gaussian 噪声和局部 chart 误差仍可污染 $H_*$。

第四，renderer seam 是 NumPy surface-Gaussian smoke，不是官方 2DGS/PGSR、CUDA 或 custom backward。真实实现仍可能经 visibility cache、densification、sorting 或 kernel state 泄漏 full-photo 几何梯度。G1 前必须以 hooks 和固定 snapshot 有限差分重新审核全部参数块。

第五，性能数据来自 32 identities 的 CPU fixture。232,523 bytes 峰值、2.374 ms refresh 和 0.00213 比例不能代表高维描述子、真实 mask 密度、GPU 内存、全局 group 分布或训练吞吐。10% 是未来 kill threshold，不是已满足的生产承诺。

第六，方法只适用于已标定静态相机、远场、单次和窄反射瓣。常量／重复环境、宽瓣、饱和、遮挡、跨物体反射、近场 first hit 与多次散射可能删除身份信息或制造自洽错误环。近场 transport 与 PBR 资产均不在核心。

最后，新颖性仍是条件性的。经典反射几何已建立正几何先例 [8,9]，反射分解与 specular gradient gating 也有直接现代先例 [32–35]，信息矩阵与 E-optimality 属于标准理论 [36–39]。只有冻结身份与噪声感知门的联合在 G1–G3 中优于简单控制时，候选差异才成立。目前最强结论只是：C2/C3/C4/C5/C10/C11 的公式与最小接口矛盾已得到一个可执行候选修复；论文尚未获得经验支持。

## References

1. Kerbl, B., Kopanas, G., Leimkühler, T. & Drettakis, G. 3D Gaussian Splatting for Real-Time Radiance Field Rendering. *ACM Transactions on Graphics* (2023). [doi:10.1145/3592433](https://doi.org/10.1145/3592433). BibTeX key: `p063_3d_gaussian_splatting_for_real_time_radiance`.
2. Huang, B., Yu, Z., Chen, A., Geiger, A. & Gao, S. 2D Gaussian Splatting for Geometrically Accurate Radiance Fields. *ACM SIGGRAPH Conference Papers* (2024). [doi:10.1145/3641519.3657428](https://doi.org/10.1145/3641519.3657428). BibTeX key: `p042_2d_gaussian_splatting_for_geometrically_accur`.
3. Chen, D. *et al.* PGSR: Planar-Based Gaussian Splatting for Efficient and High-Fidelity Surface Reconstruction. *IEEE Transactions on Visualization and Computer Graphics* (2024). [doi:10.1109/TVCG.2024.3494046](https://doi.org/10.1109/TVCG.2024.3494046). BibTeX key: `p009_pgsr_planar_based_gaussian_splatting_for_effi`.
4. Verbin, D. *et al.* Ref-NeRF: Structured View-Dependent Appearance for Neural Radiance Fields. *CVPR* (2022). [doi:10.1109/CVPR52688.2022.00541](https://doi.org/10.1109/CVPR52688.2022.00541). BibTeX key: `p001_ref_nerf_structured_view_dependent_appearance`.
5. Jiang, Y. *et al.* GaussianShader: 3D Gaussian Splatting with Shading Functions for Reflective Surfaces. *CVPR* (2024). [doi:10.1109/CVPR52733.2024.00509](https://doi.org/10.1109/CVPR52733.2024.00509). BibTeX key: `p006_gaussianshader_3d_gaussian_splatting_with_sha`.
6. Ge, W., Hu, T., Zhao, H., Liu, S. & Chen, Y.-C. Ref-NeuS: Ambiguity-Reduced Neural Implicit Surface Learning for Multi-View Reconstruction with Reflection. *ICCV* (2023). [doi:10.1109/ICCV51070.2023.00392](https://doi.org/10.1109/ICCV51070.2023.00392). BibTeX key: `p019_ref_neus_ambiguity_reduced_neural_implicit_su`.
7. Fan, N. & Wang, Y. SSR-GS: Separating Specular Reflection in Gaussian Splatting for Glossy Surface Reconstruction. *arXiv* 2603.05152 (2026). [arXiv](https://arxiv.org/abs/2603.05152). BibTeX key: `p057_ssr_gs_separating_specular_reflection_in_gaus`.
8. Adato, Y., Vasilyev, Y., Zickler, T. & Ben-Shahar, O. Shape from Specular Flow. *IEEE TPAMI* **32**, 2054–2070 (2010). [doi:10.1109/TPAMI.2010.126](https://doi.org/10.1109/TPAMI.2010.126). BibTeX key: `p074_shape_from_specular_flow`.
9. Sankaranarayanan, A. C., Veeraraghavan, A., Tuzel, O. & Agrawal, A. Specular Surface Reconstruction from Sparse Reflection Correspondences. *CVPR* (2010). [doi:10.1109/CVPR.2010.5539826](https://doi.org/10.1109/CVPR.2010.5539826). BibTeX key: `p075_specular_surface_reconstruction_from_sparse_reflection_correspondences`.
10. Tong, J. *et al.* GS-2DGS: Geometrically Supervised 2DGS for Reflective Object Reconstruction. *CVPR*, 21547–21557 (2025). [doi:10.1109/CVPR52734.2025.02007](https://doi.org/10.1109/CVPR52734.2025.02007). BibTeX key: `p076_gs_2dgs`.
11. Lai, S. *et al.* GlossyGS: Inverse Rendering of Glossy Objects with 3D Gaussian Splatting. *IEEE TVCG* (2025). [doi:10.1109/TVCG.2025.3547063](https://doi.org/10.1109/TVCG.2025.3547063). BibTeX key: `p077_glossygs`.
12. Ye, K., Gao, C., Li, G., Chen, W. & Chen, B. GeoSplatting: Towards Geometry Guided Gaussian Splatting for Physically-based Inverse Rendering. *ICCV* (2025). [arXiv:2410.24204](https://arxiv.org/abs/2410.24204). BibTeX key: `p078_geosplatting`.
13. Yao, Y., Zeng, Z., Gu, C., Zhu, X. & Zhang, L. Reflective Gaussian Splatting. *ICLR* (2025). [OpenReview](https://openreview.net/forum?id=xPxHQHDH2u). BibTeX key: `p079_ref_gaussian`.
14. Zhu, Z.-L., Yang, J. & Wang, B. Gaussian Splatting with Discretized SDF for Relightable Assets. *ICCV* (2025). [arXiv:2507.15629](https://arxiv.org/abs/2507.15629). BibTeX key: `p080_discretized_sdf_gs`.
15. Yang, Y., Zhou, Y. & Huang, H. Introducing Unbiased Depth into 2D Gaussian Splatting for High-accuracy Surface Reconstruction. *Computer Graphics Forum* **44**(7) (2025). [doi:10.1111/cgf.70252](https://doi.org/10.1111/cgf.70252). BibTeX key: `p081_unbiased_depth_2dgs`.
16. Kouros, G., Wu, M. & Tuytelaars, T. Spec-Gloss Surfels and Normal-Diffuse Priors for Relightable Glossy Objects. *WACV* (2026). [arXiv:2510.02069](https://arxiv.org/abs/2510.02069). BibTeX key: `p082_spec_gloss_surfels`.
17. Wu, T. *et al.* DeferredGS: Decoupled and Relightable Gaussian Splatting with Deferred Shading. *IEEE TPAMI* **47**, 6307–6319 (2025). [doi:10.1109/TPAMI.2025.3560933](https://doi.org/10.1109/TPAMI.2025.3560933). BibTeX key: `p083_deferredgs`.
18. Ye, K., Hou, Q. & Zhou, K. 3D Gaussian Splatting with Deferred Reflection. *ACM SIGGRAPH Conference Papers* (2024). [doi:10.1145/3641519.3657456](https://doi.org/10.1145/3641519.3657456). BibTeX key: `p084_deferred_reflection`.
19. Zhang, W. *et al.* MaterialRefGS: Reflective Gaussian Splatting with Multi-view Consistent Material Inference. *NeurIPS* (2025). [OpenReview](https://openreview.net/forum?id=I64ZLbUP6u). BibTeX key: `p085_materialrefgs`.
20. Liang, Z. *et al.* GS-IR: 3D Gaussian Splatting for Inverse Rendering. *CVPR* (2024). [doi:10.1109/CVPR52733.2024.02045](https://doi.org/10.1109/CVPR52733.2024.02045). BibTeX key: `p044_gs_ir_3d_gaussian_splatting_for_inverse_rende`.
21. Gao, J. *et al.* Relightable 3D Gaussians: Realistic Point Cloud Relighting with BRDF Decomposition and Ray Tracing. *ECCV* (2024). [doi:10.1007/978-3-031-72995-9_5](https://doi.org/10.1007/978-3-031-72995-9_5). BibTeX key: `p008_relightable_3d_gaussians_realistic_point_clou`.
22. Gu, C. *et al.* IRGS: Inter-Reflective Gaussian Splatting with 2D Gaussian Ray Tracing. *CVPR* (2025). [doi:10.1109/CVPR52734.2025.01022](https://doi.org/10.1109/CVPR52734.2025.01022). BibTeX key: `p024_irgs_inter_reflective_gaussian_splatting_with`.
23. Liu, Y. *et al.* NeRO: Neural Geometry and BRDF Reconstruction of Reflective Objects from Multiview Images. *ACM Transactions on Graphics* (2023). [doi:10.1145/3592134](https://doi.org/10.1145/3592134). BibTeX key: `p007_nero_neural_geometry_and_brdf_reconstruction`.
24. Fan, Y. *et al.* Factored-NeuS: Reconstructing Surfaces, Illumination, and Materials of Possibly Glossy Objects. *CVPR* (2025). [doi:10.1109/CVPR52734.2025.01986](https://doi.org/10.1109/CVPR52734.2025.01986). BibTeX key: `p030_factored_neus_reconstructing_surfaces_illumin`.
25. Du, B., Li, R. B., Du, C. & Nguyen, T. Q. GlossGau: Efficient Inverse Rendering for Glossy Surface with Anisotropic Spherical Gaussian. *CoRR* abs/2502.14129 (2025). BibTeX key: `p086_glossgau`.
26. Li, W., Li, Q., Sun, R. & Chen, L. RAGS: Roughness-aware Gaussian Splatting for Reflective Objects Surface Reconstruction. *Knowledge-Based Systems* **341**, 115855 (2026). [doi:10.1016/j.knosys.2026.115855](https://doi.org/10.1016/j.knosys.2026.115855). BibTeX key: `p087_rags`.
27. Ge, Y., Wei, G. & Wu, J. Decoupling Geometry and Appearance in Gaussian Splatting for Reflective Surface Reconstruction: A Glossy Image Prior-Guided Approach. *Neural Networks* **200**, 108653 (2026). [doi:10.1016/j.neunet.2026.108653](https://doi.org/10.1016/j.neunet.2026.108653). BibTeX key: `p088_gip_gs`.
28. Yang, X. & Wei, M. GOGS: High-Fidelity Geometry and Relighting for Glossy Objects via Gaussian Surfels. *CoRR* abs/2508.14563 (2025). BibTeX key: `p089_gogs`.
29. Kouros, G., Wu, M. & Tuytelaars, T. RGS-DR: Deferred Reflections and Residual Shading in 2D Gaussian Splatting. *CoRR* abs/2504.18468 (2025). BibTeX key: `p090_rgs_dr`.
30. Zhang, H. *et al.* MaterialClusterGS: Palette-Based Material Decomposition and Physically-Based Relighting with 2D Gaussian Splatting. *CoRR* abs/2606.09018 (2026). BibTeX key: `p091_materialclustergs`.
31. Du, K., Liang, Z., Shen, Y. & Wang, Z. GS-ID: Illumination Decomposition on Gaussian Splatting via Adaptive Light Aggregation and Diffusion-Guided Material Priors. *ICCV* (2025). BibTeX key: `p092_gs_id`.
32. Zhang, R. *et al.* RefGaussian: Disentangling Reflections from 3D Gaussian Splatting for Realistic Rendering. *CoRR* abs/2406.05852 (2024). [arXiv:2406.05852](https://arxiv.org/abs/2406.05852). BibTeX key: `p093_refgaussian_disentangling`.
33. Song, J. *et al.* Reflections Unlock: Geometry-Aware Reflection Disentanglement in 3D Gaussian Splatting for Photorealistic Scenes Rendering. *CoRR* abs/2507.06103 (2025). [arXiv:2507.06103](https://arxiv.org/abs/2507.06103). BibTeX key: `p094_reflections_unlock`.
34. Shi, J., Ying, X., Xing, B., Guo, R. & Yue, W. RT-Splatting: Joint Reflection-Transmission Modeling with Gaussian Splatting. *CVPR*, 4870–4880 (2026). [arXiv:2605.18263](https://arxiv.org/abs/2605.18263). BibTeX key: `p095_rt_splatting`.
35. Shan, D., Qiao, Q., Lu, H., Du, T. & Lu, P. PolarGuide-GSDR: 3D Gaussian Splatting Driven by Polarization Priors and Deferred Reflection for Real-World Reflective Scenes. *CVPR*, 26000–26009 (2026). [arXiv:2512.02664](https://arxiv.org/abs/2512.02664). BibTeX key: `p096_polarguide_gsdr`.
36. Rothenberg, T. J. Identification in Parametric Models. *Econometrica* **39**, 577–591 (1971). [doi:10.2307/1913267](https://doi.org/10.2307/1913267). BibTeX key: `p097_rothenberg_identification`.
37. Triggs, B., McLauchlan, P. F., Hartley, R. I. & Fitzgibbon, A. W. Bundle Adjustment — A Modern Synthesis. *Vision Algorithms: Theory and Practice*, 298–372 (2000). [doi:10.1007/3-540-44480-7_21](https://doi.org/10.1007/3-540-44480-7_21). BibTeX key: `p098_triggs_bundle_adjustment`.
38. Golub, G. H. & Pereyra, V. The Differentiation of Pseudo-Inverses and Nonlinear Least Squares Problems Whose Variables Separate. *SIAM Journal on Numerical Analysis* **10**, 413–432 (1973). [doi:10.1137/0710036](https://doi.org/10.1137/0710036). BibTeX key: `p099_golub_pereyra`.
39. Pukelsheim, F. *Optimal Design of Experiments*. SIAM Classics in Applied Mathematics **50** (2006). [doi:10.1137/1.9780898719109](https://doi.org/10.1137/1.9780898719109). BibTeX key: `p100_pukelsheim_optimal_design`.
