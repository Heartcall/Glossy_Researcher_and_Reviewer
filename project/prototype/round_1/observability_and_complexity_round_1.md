# Round-1 三维可观测性、normal absorption 与复杂度审计

## 1. 真正三维的局部表面

使用六参数 Monge patch

\[
z(u,v)=z_0+a u+b v+\tfrac12 k_{uu}u^2+k_{uv}uv+\tfrac12 k_{vv}v^2,
\qquad X(u,v)=[u,v,z(u,v)].
\]

参数块为

\[
\theta=[z_0,a,b,k_{uu},k_{uv},k_{vv}]^\top\in\mathbb R^6.
\]

法线严格由同一表面导出：

\[
n(\theta;u,v)=\frac{[-\partial_u z,-\partial_v z,1]^\top}
{\|[-\partial_u z,-\partial_v z,1]\|_2}.
\]

视线 (v_i=(c_i-X_i)/\|c_i-X_i\|)，反射 (r_i=2(n_i^\top v_i)n_i-v_i)。因此 position、normal 与 curvature 通过同一 (\theta) 形成明确链式导数；没有独立 normal 可以接收 RTC。

## 2. 配置与局部系统

机制检查使用 (N=8) 个不共线 ((u,v)) 点、一个公共 far-field reflection direction 和固定 perspective cameras。完全 pairwise graph 有 (E=N(N-1)/2=28) 条边；实现用中心化的 16 维 block residual 表达等价一阶 gauge-free 子空间。参数维度 (d=6)，(J\in\mathbb R^{16\times6})，gauge projector rank 14。

正确解处 residual norm 为 (7.24\times10^{-16})。未归一化 (H_0=J^\top J) 的特征值为

\[
[2.44\!\times\!10^{-5},\ 4.94\!\times\!10^{-3},\ 1.46\!\times\!10^{-2},\ 2.860,\ 2.992,\ 5.858],
\]

rank 6、nullity 0、condition (2.40\times10^5)。Jacobi column equilibration 后特征值为

\[
[2.84\!\times\!10^{-4},\ 7.45\!\times\!10^{-2},\ 2.97\!\times\!10^{-1},\ 1.435,\ 1.650,\ 2.544],
\]

condition 8959。以预注册 toy 阈值 `rank=6`、(\lambda_{\min}^+\ge10^{-4})、condition (le10^5)，该非退化配置通过。小扰动后 residual norm 0.01046，rank 仍为 6，condition 8673，说明 gate 在正确解邻域没有因 residual 接近零而一阶消失。

## 3. 退化配置与 nullspace

| 配置 | rank | nullity | 最小正特征值 | condition | 决策 |
|---|---:|---:|---:|---:|---|
| 非退化 8 观测 | 6 | 0 | (2.84\times10^{-4}) | 8959 | pass |
| 平面 patch | 6 | 0 | (3.95\times10^{-6}) | 484843 | below minimum information |
| 两观测／单基线类比 | 2 | 4 | 2.725 | 1.202（仅正子空间） | rank deficient |

单基线的四维数值 nullspace basis 已逐项保存在 `results/mechanism_audit_round_1.json`。平面在机器 rank 下没有精确 null，但存在远低于阈值的弱方向，故同样确定性关闭 RTC。常量/重复环境在 descriptor 阶段产生零 edge，不构造 (J)。

## 4. normal-only absorption 对照

保持一个错误 surface 固定，对每个观测独立设置

\[
n_i^{\rm free}=\frac{v_i+q}{\|v_i+q\|_2}
\]

即可使反射 (r_i=q)。原型测得 RTC residual norm (1.66\times10^{-16})，但相对真实 patch 的 position RMSE 仍为 0.12568。这个对照直接证明独立 normals 会完全吸收 RTC 而不修复 surface；故 round 1 删除独立 normal 几何自由度。

## 5. 单位与重参数化

原始谱随 (z_0) 的长度单位、slope 的无量纲单位和 curvature 的逆长度单位改变。门控对列做 Jacobi equilibration。将六个参数任意对角重参数化后同步变换 equilibration scale，两个标准化谱的最大特征值差为 (6.66\times10^{-16})。这验证了对角单位变化下的数值一致性；它不保证对任意非线性重参数化不变。

## 6. 时间、内存与复杂度

在 bundled CPython/NumPy、CPU、(N=8,d=6) 上重复 400 次：

| 操作 | mean | p95 |
|---|---:|---:|
| 中心差分构造 (J) | 5.17 ms | 9.45 ms |
| 对称特征分解 | 0.089 ms | 0.182 ms |

residual、(J)、dense projector 与 (H) 的 NumPy array 工作集为 3232 bytes，不含 Python object/runtime。当前原型复杂度为：中心差分 (O((2d+1)N))；显式 dense centering (O(N^2))；谱分解 (O(d^3))。生产实现应使用 forward-mode/analytic chain 和无矩阵 centering 将前两项分别降为与 residual evaluation 同阶和 (O(N))。

cycle prototype 的 pairwise cosine 是 (O(N_aN_b d_f))，当前 stable full sort 是 (O(N_aN_b\log N_b))，三环 join 的最坏实现仍可达二次 edge product。它是机制实现，不构成可扩展 ANN 证据；物体级实验前必须替换为 ANN + adjacency join 并重新报告 GPU memory/wall time。

## 7. 确定性 fallback 与证据边界

任何 edge 缺失、antipode、rank 不足、最小信息不足、condition 超阈值或谱求解异常，都执行 `skip_rtc_keep_surface_terms`，不使用随机 retry，不以 damping 伪造 rank。本检查证明局部三维链式耦合与 gate 的数值可执行性，不证明 2DGS/PGSR object-level geometry gain。

