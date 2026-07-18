# 方程与张量维度审计

## 1. 约定

列向量采用右乘矩阵；相机外参满足 \(x_c=R_jx_w+t_j\)。所有 RGB 在进入损失前为线性空间；角度以弧度计算；法线、视线、反射方向均归一化。批大小、图像高宽、Gaussian 数、反射观测数、边数和描述子维数分别记为 \(B,H,W,M,A_r,E,D\)。

| 符号 | 维度/域 | 说明 |
|---|---|---|
| \(I,\hat I\) | \(\mathbb R^{B\times H\times W\times3}\) | 输入与渲染 RGB |
| \(K\) | \(\mathbb R^{B\times3\times3}\) | 相机内参 |
| \(R,t,T\) | \(B\times3\times3,\ B\times3,\ B\times4\times4\) | 世界到相机外参 |
| \(\mu,q,s,o\) | \(M\times3,\ M\times4,\ M\times3,\ M\times1\) | Gaussian 几何 |
| \(\Sigma_i\) | \(3\times3\) | 世界协方差 |
| \(m_{ij},S_{ij}\) | \(2,\ 2\times2\) | 屏幕均值/协方差 |
| \(A_i\) | \(8\) | \(k_d(3),F_0(3),\rho(1),m(1)\) |
| \(z\) | \(A_r\times D\) | 反射描述子，原型 \(D=128\) |
| \(\mathcal E\) | \(E\times2\) 整数边 | 软反射对应 |
| \(V,F,U\) | \(N_v\times3,N_f\times3,N_v\times2\) | mesh 与 UV |
| \(T_d,T_{F_0}\) | \(H_t\times W_t\times3\) | RGB 纹理 |
| \(T_\rho,T_m,T_u\) | \(H_t\times W_t\times1\) | 标量纹理/不确定性 |

## 2. 相机与投影

相机中心 \(c_j=-R_j^\top t_j\) 的维度为 \(3\)。齐次像素 \(\tilde p\in\mathbb R^3\)，故 \(R_j^\top K_j^{-1}\tilde p\in\mathbb R^3\)，可归一化为 \(d_j(p)\in\mathbb S^2\)。该式只在外参为 world-to-camera 时成立；若 loader 使用 camera-to-world，必须同步改写。

Gaussian 协方差

\[
\Sigma_i=Q_i\operatorname{diag}(s_i^2)Q_i^\top
\]

为 \(3\times3\) 且半正定。屏幕协方差

\[
S_{ij}=J_{ij}R_j\Sigma_iR_j^\top J_{ij}^\top+\epsilon I_2
\]

维度链为

\[
(2\times3)(3\times3)(3\times3)(3\times3)(3\times2)=2\times2.
\]

\(\epsilon I_2\) 保证可逆。二次型 \((p-m)^\top S^{-1}(p-m)\) 为标量，覆盖率 \(a_{ij}(p)\in[0,1]\)。

## 3. Alpha compositing

\[
w_i=a_i\prod_{h<i}(1-a_h)
\]

为无量纲标量。背景权重 \(w_{\mathrm{bg}}=\prod_i(1-a_i)\) 满足

\[
\sum_iw_i+w_{\mathrm{bg}}=1.
\]

\(\hat F=\sum_iw_if_i\in\mathbb R^C\)，\(\hat D=\sum_iw_it_i\in\mathbb R\)。平均法线必须输出后归一化；法线和接近零时由 opacity mask 排除。

## 4. 反射方向

\[
r=2(n^\top v)n-v.
\]

\(n,v\in\mathbb R^3\)，故 \(r\in\mathbb R^3\)。单位化时

\[
\|r\|_2^2
=4(n^\top v)^2-4(n^\top v)^2+\|v\|_2^2=1.
\]

远场残差 \(1-r_a^\top r_b\in[0,2]\) 无量纲。近场残差 \(\|\tau_a-\tau_b\|_2/s_\tau\) 要求 \(s_\tau\) 与场景坐标同单位。

## 5. BRDF 与辐射量

\(D_{\mathrm{GGX}}\) 单位为立体角倒数，\(F,G\) 无量纲，故 \(f_r\) 具有 \(\mathrm{sr}^{-1}\) 单位。渲染方程

\[
L_o(x,v)=\int_{\mathbb S^2_+}
f_r(l,v)L_i(x,l)(n^\top l)\,dl
\]

输出仍为 radiance。环境贴图求和必须包含 texel solid angle，否则环境 gauge 与粗糙度会系统偏移。

## 6. 对应与信息矩阵

每条方向残差在切平面表示为 \(e_{ab}\in\mathbb R^2\)。局部堆叠

\[
e_m\in\mathbb R^{2E_m},\qquad
\theta_g^{(m)}\in\mathbb R^{d_m},
\]

故

\[
J_m\in\mathbb R^{2E_m\times d_m},\qquad
H_m=J_m^\top W_mJ_m+\lambda_HI
\in\mathbb R^{d_m\times d_m}.
\]

\(W_m\) 为 \(2E_m\times2E_m\) 非负矩阵。若代码使用 3D 向量差，残差与 \(W\) 改为 \(3E_m\)；论文与代码必须二选一。主稿用切平面 2D 残差解释信息维度，RTC 标量损失仍用 \(1-r_a^\top r_b\)。

\[
\gamma_m=
\min\!\left(1,\frac{\lambda_{\min}^{+}(H_m)}{\lambda_0}\right)
\times\mathbb 1[\lambda_{\min}^{+}(H_m)>\tau_\lambda]
\]

为 \([0,1]\) 标量。有效秩应在未阻尼 \(J^\top WJ\) 上估计，避免阻尼伪装低秩。

## 7. 损失梯度邻接

| 损失 | \(\theta_g\) | \(\theta_m\) | \(\theta_l\) | 曝光/响应 | residual |
|---|---:|---:|---:|---:|---:|
| \(\mathcal L_{\mathrm{photo}}^d\) | 是 | 漫反射 | 默认否 | 是 | 否 |
| \(\mathcal L_{\mathrm{photo}}^{\mathrm{full}}\) | **stop** | 是 | 是 | 是 | 是 |
| \(\mathcal L_{\mathrm{rtc}}\) | 乘 \(\gamma_m\) | 粗糙度仅作停止权重 | 近场可选 | 否 | 否 |
| \(\mathcal L_{\mathrm{normal/surface}}\) | 是 | 否 | 否 | 否 | 否 |
| \(\mathcal L_{\mathrm{brdf}}\) | 否 | 是 | 否 | 否 | 否 |
| \(\mathcal L_{\mathrm{gauge}}\) | 否 | 是 | 是 | 是 | 否 |
| \(\mathcal L_{\mathrm{bake}}\) | 晚期 | 是 | 固定/可选 | 否 | 否 |
| \(\mathcal L_{\mathrm{uncertainty}}\) | 否 | 均值与方差 | 否 | 否 | 否 |

所有损失最终为标量。RGB Charbonnier 需先规约通道再按像素归一；SSIM 使用同一颜色范围。

## 8. UV 烘焙

\[
A_{\mathcal M}(u)=
\frac{\sum_{i\in\mathcal N_k(u)}\omega_{ui}A_i}
{\sum_{i\in\mathcal N_k(u)}\omega_{ui}+\varepsilon}.
\]

\(\omega_{ui}\) 无量纲，输出与 \(A_i\) 同维。距离比 \(d_{ui}^2/\sigma_i^2\) 无量纲；各属性方差需分别标准化。

## 9. 审计结论

- 主方程在上述约定下维度闭合。
- 代码必须固定外参方向、2D/3D 残差选择、环境 solid angle、法线归一化和属性方差标准化。
- 尚无自动微分/有限差分 Jacobian 对照；这是三维实现前的必做测试。
- 本文件验证符号一致性，不验证科学假设或性能。
