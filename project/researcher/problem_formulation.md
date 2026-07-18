# 问题定义：静态多视图光泽场景的几何—反射—材质联合重建

## 1. 任务边界

输入是一组相机内外参已知的静态场景图像

\[
\mathcal D=\{(I_j,K_j,T_j,e_j)\}_{j=1}^{N},
\]

其中 \(I_j\) 为线性 RGB 或可逆响应曲线下的 LDR 图像，\(K_j,T_j\) 为相机标定，\(e_j\) 为可选曝光元数据。场景包含漫反射、光泽、近镜面材质及物体间反射，但暂不处理透明、折射、运动物体和时变照明。期望输出同时满足：

1. 可测量的表面几何 \(\mathcal M=(V,F)\)，而非仅能新视角渲染的体辐射场；
2. 可导出的 PBR 属性 \(A=(k_d,F_0,\rho,m)\)，分别表示基色、Fresnel 反射率、粗糙度和金属度；
3. 可重放的入射/传输光场 \(\mathcal L\)，用于解释直接及近场间接反射；
4. 训练视图、新视图、网格重渲染三者之间的闭环一致性。

研究问题不是“如何让反射区域看起来更清晰”，而是：在反射破坏传统跨视图颜色恒常性的同时，能否将具有对应关系的反射运动转化为表面法线或曲率的正向约束，并把这一约束安全地接入显式 Gaussian 表面及最终 PBR 网格？

## 2. 表示

采用表面约束的 2D/扁平 3D Gaussians

\[
\mathcal G_s=\{(\mu_i,R_i,s_i,\alpha_i,z_i)\}_{i=1}^{M},
\]

其中最短尺度轴与法线 \(n_i\) 对齐，\(z_i\) 包含几何置信度与材质潜变量。外观不再由一个无约束的高阶球谐统一承担，而分为

\[
L_o(x,v)=L_d(x)+L_s^{\mathrm{far}}(x,v)+L_s^{\mathrm{near}}(x,v)+\epsilon(x,v).
\]

这里 \(\epsilon\) 仅吸收无法由简化光传输解释的残差，并通过停止梯度禁止其直接改变几何。

对从相机 \(j\) 看到的表面点 \(x\)，令指向相机的单位方向为 \(v_j(x)\)，镜面反射方向为

\[
r_j(x)=2\langle n(x),v_j(x)\rangle n(x)-v_j(x).
\]

远场反射由方向场 \(E(r,\rho)\) 表示；近场反射沿 \(x+t r\) 与 Gaussian/mesh 加速结构求首交点 \(y=\tau(x,r)\)，再查询空间变化传输场 \(T(x,r,y)\)。

## 3. 反射传输对应

设 \(a=(j,p,x,n,v,r)\) 是一个反射主导观测。由高频颜色、局部结构和跨尺度稳定性获得候选对应集合 \(\mathcal C\)。若 \(a,b\) 观察到同一个远场环境特征，则应满足 \(r_a\simeq r_b\)；若观察到同一近场反射点，则还应满足 \(\tau(x_a,r_a)\simeq\tau(x_b,r_b)\)。据此定义

\[
\mathcal L_{\mathrm{rtc}}=
\sum_{(a,b)\in\mathcal C}w_{ab}
\left[
\rho_c(1-r_a^\top r_b)
+\eta\,q_{ab}\rho_c\!\left(\frac{\|\tau_a-\tau_b\|}{s_\tau}\right)
\right],
\]

其中 \(q_{ab}\in[0,1]\) 表示近场假设置信度，\(\rho_c\) 是截断/Huber 鲁棒核。三元环 \(a\rightarrow b\rightarrow c\rightarrow a\) 的方向与描述子一致性用于拒绝偶然相似的高光：

\[
w_{ab}=w^{\mathrm{desc}}_{ab}w^{\mathrm{vis}}_{ab}w^{\mathrm{cycle}}_{ab}w^{\mathrm{sharp}}_{ab}.
\]

关键区别是：反射主导像素不是被简单删除或降权；只有通过多视图环验证的部分才向几何提供梯度。没有可靠对应时，该项自动退化为零，而非强行“从高光恢复形状”。

## 4. 图像形成与规范固定

采用微表面 BRDF：

\[
f_r(l,v)=\frac{k_d}{\pi}+
\frac{D_{\mathrm{GGX}}(h,\rho)F(h,v,F_0)G(l,v,n,\rho)}
{4\langle n,l\rangle\langle n,v\rangle},
\]

并通过可微渲染器得到 \(\hat I_j=\Gamma(g_j\mathcal R_j+b_j)\)。未知曝光、光照能量和反照率存在尺度规范，因此约束

\[
\sum_j\log g_j=0,\qquad
\operatorname{median}_{x\in\Omega_d}\|k_d(x)\|=c_d,
\]

并固定一个环境光强统计量。该规范只能消除全局尺度自由度，不能消除材质—光照的全部非辨识性；后者必须在实验中通过多种初始化、置信区间和受控真值报告。

## 5. 梯度治理

参数被分为几何 \(\theta_g\)、材质 \(\theta_m\)、光传输 \(\theta_l\) 和相机响应 \(\theta_c\)。损失为

\[
\mathcal L=
\lambda_d\mathcal L_{\mathrm{photo}}^{d}
+\lambda_r\mathcal L_{\mathrm{rtc}}
+\lambda_n\mathcal L_{\mathrm{normal}}
+\lambda_s\mathcal L_{\mathrm{surface}}
+\lambda_p\mathcal L_{\mathrm{PBR}}
+\lambda_b\mathcal L_{\mathrm{bake}}.
\]

几何只接收 \(\mathcal L_{\mathrm{photo}}^d,\mathcal L_{\mathrm{rtc}},\mathcal L_{\mathrm{normal}},\mathcal L_{\mathrm{surface}}\) 的梯度；无约束反射残差和曝光补偿对 \(\theta_g\) 停止梯度。反射对应的权重经过预热后逐步增加，以避免早期错误法线诱导错误匹配。

## 6. Gaussian 到网格/PBR 的闭环

从 opacity field、SDF 辅助场或表面对齐 Gaussians 提取网格 \(\mathcal M\)。每个纹理 texel \(u\) 的属性由可见 Gaussian 以几何距离、投影足迹和后验不确定性加权烘焙：

\[
A_{\mathcal M}(u)=
\frac{\sum_i \omega_{ui}A_i}{\sum_i\omega_{ui}},\quad
\omega_{ui}=\exp(-d_{ui}^2/2\sigma_i^2)v_{ui}(1-\sigma^2_{A_i}).
\]

再用网格 PBR 渲染与 Gaussian 因子化渲染比较：

\[
\mathcal L_{\mathrm{bake}}=
\sum_j \|\hat I_j^{\mathcal G}-\hat I_j^{\mathcal M}\|_1
+\lambda_\nabla\|\nabla\hat I_j^{\mathcal G}-\nabla\hat I_j^{\mathcal M}\|_1.
\]

它用于阻止“Gaussian 内看似正确、导出后即失真”的表示泄漏。已有 Phys3DGS、MILo、SuGaR 等已经覆盖混合网格—Gaussian 或 mesh-in-the-loop 思路，因此闭环烘焙在本项目中是工程必要条件，不单独作为核心新颖性。

## 7. 可证伪假设

- **H1**：在远场环境具有可匹配高频结构且相机基线充分时，\(\mathcal L_{\mathrm{rtc}}\) 相比仅降权反射像素能降低反射区域的法线/曲率误差。
- **H2**：若环境近似常量、粗糙度过高、反射饱和或对应错误率超过阈值，H1 不成立；置信度门控应使方法退化到表面先验而非发散。
- **H3**：停止残差反射到几何的梯度可减少漂浮体，但会牺牲一部分训练视图 PSNR；几何指标改善必须独立于 PSNR 报告。
- **H4**：烘焙闭环能降低 Gaussian 与导出网格间的渲染差距，但不保证材质参数的物理唯一性。

这些假设均需用合成真值、真实扫描真值和失败集验证；当前仅有文献证据与玩具级数值证据，不能写成已证实结论。
