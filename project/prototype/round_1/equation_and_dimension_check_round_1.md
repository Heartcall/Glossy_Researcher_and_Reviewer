# Round-1 方程、维度与 Jacobian 审计

## 1. 核心范围

核心方法只保留 **far-field、单次反射、静态已标定多视图**。每个通过冻结图像 descriptor 与三视图 cycle 的 edge/group 对应同一远场环境方向。near-field first-hit、BVH、多次反射和可学习 transport residual 均不进入本轮核心目标。

## 2. 合法的球面二维残差

令冻结的环境方向锚为 (q\in S^2)，当前表面参数给出的反射方向为 (r(\theta)\in S^2)。在每次候选图刷新时，根据与 (q) 最不对齐的坐标轴确定一个冻结的正交基 (B(q)=[b_1,b_2]\in\mathbb R^{3\times2})。优化和门控共用同一残差

\[
e(q,r)=B(q)^\top\log_q(r)\in\mathbb R^2,
\qquad
\log_q(r)=\frac{\alpha}{\sin\alpha}(r-\cos\alpha\,q),
\qquad
\alpha=\arccos(q^\top r).
\]

因此 (E) 条边产生 (e\in\mathbb R^{2E})，不再混用 (1-r_a^\top r_b\) 的标量目标。基在一次 graph update 内固定，不对离散 axis 选择求导；axis tie 以最小索引确定。若 (q^\top r\le -1+10^{-8})，log map 在 antipode 不唯一，确定性拒绝该边。小角度使用 (\alpha/\sin\alpha\to1) 的连续极限。

在 (\alpha=10^{-5}\) 的已知旋转中，round-1 向量残差是 ([10^{-5},0])，故 (\|e\|/\alpha=1)。旧标量 (1-q^\top r\) 则是二阶量，((1-q^\top r)/\alpha^2=0.5000000414)。这直接闭合了 C2 指出的正确解附近一阶退化。

## 3. 解析 Jacobian

记 (c=q^\top r)、(t=r-cq)、(A(c)=\alpha/\sqrt{1-c^2})。对单位 (r) 有

\[
\frac{\partial\log_q(r)}{\partial r}
=A(I-qq^\top)+t\left(-\frac{1}{1-c^2}+\frac{\alpha c}{(1-c^2)^{3/2}}\right)q^\top.
\]

若输入是未归一化向量 (\bar r)，再右乘

\[
\frac{\partial r}{\partial\bar r}=\frac{I-rr^\top}{\|\bar r\|_2}.
\]

最终 (J_{\bar r}=B^\top(\partial\log/\partial r)(\partial r/\partial\bar r)\in\mathbb R^{2\times3})。`src/manifold_rtc.py` 分别实现了解析式、独立的最小 forward-mode dual number 自动微分和中心有限差分。固定非退化点的最大绝对差为：analytic vs forward-mode (2.22\times10^{-16})，analytic vs finite difference (1.13\times10^{-10})。

## 4. robust loss、W 与未阻尼信息

对每个二维 block (e_i)，采用 Cauchy 代价

\[
\rho(s_i)=c_\rho^2\log(1+s_i/c_\rho^2),\qquad s_i=\|e_i\|_2^2,
\]

其 IRLS block weight 是 (w_i=(1+s_i/c_\rho^2)^{-1})，在两个 residual coordinate 上重复。优化线性系统可在求步时加入 Levenberg damping，但 gate 永远使用

\[
H_0=\tilde J^\top W\tilde J,
\]

不向 (H_0) 加 (\lambda I)。因此 rank、最小正特征值与条件数不会被 damping 人为抬高。

## 5. 规范投影与单位

若一个 reflection-identity group 含 (N) 个观测，未知的公共环境方向在锚切空间中引入二维 nuisance。用

\[
P=\left(I_N-\frac{1}{N}\mathbf1\mathbf1^\top\right)\otimes I_2,
\qquad \tilde e=Pe,\qquad \tilde J=PJ
\]

显式移除该公共 shift。八观测原型中 (P\in\mathbb R^{16\times16})，rank 为 14，且 (P(\mathbf1\otimes\delta)=0)。这等价于以 pairwise differences 表达同一方向约束的一阶 gauge-free 子空间。

原始 (H_0) 的特征值依赖参数单位。门控采用 Jacobi column equilibration：(S_{jj}=1/\max(\|\tilde J_{:j}\|_2,\epsilon_s))，并对 (J_n=\tilde J S) 求谱。此时特征值单位是“平方球面弧度／平方标准化参数”。一次任意对角重参数化后，只要同步变换 (S)，最大特征值差为 (6.66\times10^{-16})。若列范数小于容差、rank 不足、最小正特征值低于校准阈值或条件数过高，fallback 固定为 `skip_rtc_keep_surface_terms`。

## 6. 证据边界

上述结果验证 residual、Jacobian、权重、规范投影和 gate 使用同一数学对象，并验证小角度一阶行为。它不是 2DGS/PGSR/3DGS renderer 中的端到端几何实验，也不证明真实图像中能发现 reflection identity。

