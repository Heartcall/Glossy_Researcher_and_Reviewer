# Round-2 方程与维度审计

## 唯一 residual 与稳健目标

每个 identity $g$ 含 $N_g$ 个二维球面对数映射块 $e_{gi}\in\mathbb R^2$，堆叠 $e_g\in\mathbb R^{2N_g}$。定义

\[
P_g=\left(I_{N_g}-\frac{1}{N_g}\mathbf1\mathbf1^\top\right)\otimes I_2,
\qquad z_g=P_ge_g.
\]

`stable_rtc.centered_rtc_objective` 中唯一 RTC 目标为

\[
\mathcal L_{\rm RTC}
=\frac12\sum_g p_gc_\rho^2\sum_{i=1}^{N_g}
\log\!\left(1+\frac{\lVert z_{gi}\rVert_2^2}{c_\rho^2}\right),
\]

块权重为 $w_{gi}=p_g/(1+\lVert z_{gi}\rVert_2^2/c_\rho^2)$，而 $J_g=\partial z_g/\partial\theta$。loss、weight 与 Jacobian 没有 raw-$e_g$ 支路。

公共 shift $e_{gi}\mapsto e_{gi}+\delta$ 的可执行审计得到：loss 差 0，权重最大差 $1.11\times10^{-16}$，中心化 Jacobian 最大差 $4.44\times10^{-16}$。

## exact-solution 局部图

在 (r=q) 处，Round-1 的 `acos/sqrt` 双数表达会形成 (0/0)。Round-2 对完整比值使用

\[
\frac{\arcsin s}{s}=1+\frac{s^2}{6}+\frac{3s^4}{40}+\frac{5s^6}{112}+O(s^8),
\]

不向分母加入 epsilon；非小角分支使用 $\operatorname{atan2}(s,c)/s$，跖点确定性拒绝。解析、前向双数与中心有限差分在 exact solution 的最大误差为 $3.33\times10^{-13}$。

## 多 identity 维度

单个三视图 identity 的 $P_g\in\mathbb R^{6\times6}$ 理论秩为 $2(3-1)=4$，因此不得通过六参数 Monge gate。三个 identity 各自保留独立的 $q_g,P_g,W_g$，仅在共享 $\theta=[z_0,a,b,k_{uu},k_{uv},k_{vv}]^\top\in\mathbb R^6$ 处堆叠：G0b 联合 $J\in\mathbb R^{18\times6}$，理论秩上界 6，数值秩 6。代码在任何数值判定前断言 `required_rank <= theoretical_rank_cap`。

## 信息门

固定参数标准差 $\sigma_\theta$ 和单位，先由固定二维角噪声协方差 $\Sigma_\alpha$ 白化，再形成

\[
J_* = W^{1/2}(I\otimes L_\alpha^{-1})J\operatorname{diag}(\sigma_\theta),
\qquad H_*=J_*^\top J_*,
\]

其中 $L_\alpha L_\alpha^\top=\Sigma_\alpha$。结构门检查理论秩、数值秩与条件数；绝对门检查 $\lambda_{\min}(H_*)\ge\lambda_{\rm abs}$。当前 $J$ 的列范数从未用于定标。G0a 中 $J$ 与 $10^{-3}J$ 的数值秩均为 6、条件数均为 50，但最小绝对信息由 2 降至 $2\times10^{-6}$，弱系统被关闭；提高角噪声后最小绝对信息为 0.02，同样低于 0.1 阈值。

## 证据边界

以上是公式、维度、单元与最小 G0b 审计。它不建立真实反射身份、物体级 Gaussian 几何、官方 2DGS/CUDA backward、PBR、GPU 可扩展性或外部基线优势。
