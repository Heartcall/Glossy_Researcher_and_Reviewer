# Round-1 远场范围、异方差与资产链降级审计

## 1. 远场-only 核心

核心观测模型仅为：场景静态、相机已标定、环境辐射远场、单次镜面／窄 lobe 反射、一个 cycle group 对应同一环境方向。near-field hit point、BVH 切换、多次反射、粗糙 lobe transport 与可学习 (T_\xi) 均删除，不与 far-field residual 混合。未来若恢复 near-field，必须另写生成模型、GT transport、hit-switch confidence 和独立评估，不得使用未校准 (q_{ab}) 软切换。

## 2. 一致的异方差参数化

若观测误差采用 Gaussian 且 (s=\log\sigma^2)，每个标量 residual 的 NLL 是

\[
\mathcal L_{\rm het}^{\rm Gaussian}
=\tfrac12 e^{-s}(y-\mu)^2+\tfrac12 s.
\]

若采用 Laplace，应另令 (t=\log b)，使用 (e^{-t}|y-\mu|+t)。两者不能混写。Round 1 选择前者，只允许对有真实观测 target 的 held-out image residual 使用；不把 consensus asset 当真值。

## 3. epistemic 与 aleatoric 分离

K 次不同初始化的 asset (A_k) 只定义 epistemic dispersion：

\[
\bar A=K^{-1}\sum_k A_k,\qquad
V_{\rm epi}=(K-1)^{-1}\sum_k(A_k-\bar A)^2.
\]

(\bar A) 不是观测真值，(V_{\rm epi}) 不进入 aleatoric NLL。没有外部 calibration target 时，只报告 dispersion map、seed 数和跨 seed quantile，不称 calibrated uncertainty。

## 4. UV 与 bake

一般 seam 需要 per-corner UV：(U\in[0,1]^{3F\times2})，或显式 corner index 到 UV table；共享 position vertex 可在 seam 复制 UV/tangent vertex。Round 1 不再使用 (N_v\times2) 的单一 per-vertex UV 假设。tangent-frame convention、mipmap、linear HDR/color space、missing texel mask 与 texture filtering 均列为 post-hoc export protocol，未实现则不得声称 standard asset ready。

## 5. closure 不等于物理正确

Gaussian render 与导出 mesh render 接近只定义 **representation closure**。它不证明 BRDF、environment、normal 或 material 物理正确。未来 E4 必须分别报告：(i) representation closure；(ii) novel-light relighting；(iii) material GT error；(iv) standard-renderer portability；(v) UV seam/tangent/mipmap failures。Round 1 把资产链降级为 post-hoc audit，不计入 CL1/CL2，也不作为进入 object-level E2/E3 的前置贡献。

