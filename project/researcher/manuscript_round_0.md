# 把反射从光度污染转化为受控几何证据

## Abstract

光泽反射随视点移动，破坏了多视图表面重建依赖的颜色恒常性。现有神经表面和 Gaussian splatting 方法主要通过增强视角外观、显式模拟反射或降低反射像素的几何梯度来缓解冲突；这些策略改善图像形成，却可能丢弃反射运动中携带的法线与曲率信息。本文提出一个待验证的反射传输环框架 RTC-GS：在标定静态多视图中，将可能来自同一远场方向或同一近场反射点的观测组成软对应，只允许通过多视图环和局部可观测性检验的对应向表面对齐 Gaussians 提供几何梯度。环境缺少可匹配结构、反射过粗糙、视角基线退化或局部信息矩阵低秩时，该梯度自动关闭。几何稳定后，规范固定的材质—光照分解和不确定性感知的 Gaussian-to-PBR 网格烘焙用于审计表示泄漏。一个二维 sanity check 表明，在平均法线已知而曲率不可辨识的构造中，正确反射对应能够恢复曲率，错误对应会产生偏差，而环拒绝可抑制该偏差。该检查不构成真实数据或三维系统性能证据。反向文献检索表明，反射流、稀疏反射对应、反射降权、Gaussian 逆渲染及 mesh–Gaussian 混合均已有先例。因此，候选贡献严格限定为：静态多视图显式 Gaussian 表面中的软反射传输环、信息谱门控和可审计的资产输出协议。所有三维实验结论均为待验证。

## Introduction

抛光金属把远处窗框投成弯曲亮纹。相机移动时，亮纹在物体表面快速滑动，而真实表面点只发生由投影决定的位移。对传统多视图几何而言，这是违反同一点颜色恒定的异常；对反射定律而言，这种异常正是法线改变光线方向的观测。

现代辐射场通常把这一矛盾吸收到高容量外观中。Ref-NeRF 以反射方向组织视角依赖辐射 [R1]，NeRF-Casting 沿反射锥采样空间结构 [R2]，GaussianShader 把近似 shader 放入显式 Gaussians [R3]。Relightable 3D Gaussians、GS-IR、IRGS 与 SVG-IR 进一步将 BRDF、可见性、环境光和间接反射引入 Gaussian 逆渲染 [R4–R7]。这些工作说明反射可以被渲染，却不保证表面正确：无约束视角残差、材质和照明都可能补偿几何偏差。

另一条路线选择保护几何。Ref-NeuS 把反射不一致作为异方差异常 [R8]；SSR-GS 用反射分数降低反射主导像素的光度权重，并加入深度与法线先验 [R9]。这类负向策略回答了“哪些梯度不应进入几何”，但没有回答“反射何时能够进入几何”。

后一个问题并不新。经典 shape-from-specular-flow 理论已经证明，在特定相对运动和远场假设下，可观测反射流与表面形状满足非线性微分关系 [R10]；稀疏 reflection correspondences 也可恢复镜面表面 [R11]。困难在于把这一思想放回普通静态多视图：环境未知，反射可能粗糙、饱和或来自近场，图像对应本身不可靠，而 Gaussian 的外观自由度可以绕过物理约束。

本文不提出“首次从反射恢复形状”的宽泛主张，而提出一个窄且可证伪的假设：若静态多视图中的反射观测能组成经环验证的同源对应，则其反射方向或近场首交点一致性可为局部 Gaussian 法线和曲率提供独立信息；该信息是否存在，可由残差 Jacobian 的谱诊断。RTC-GS 由三个原则组成：反射正证据必须经过多视图环；局部低秩时几何梯度关闭；无约束外观残差不直接改变几何。PBR 网格闭环是交付审计，不作为“首次 mesh–Gaussian”声明。

## Related Work

### Gaussian 表面与网格

原始 3D Gaussian Splatting 以各向异性 Gaussian、可微投影和前向 alpha compositing 实现实时辐射场 [R12]。2DGS 将 primitive 限制为有向圆盘并使用 ray–splat 交点、depth distortion 与 normal consistency [R13]；PGSR 使用 planar Gaussian 与 ray–plane 深度 [R14]；Gaussian Opacity Fields 从离散 Gaussians 构造连续 opacity field 并自适应提取表面 [R15]。3DGSR、GSDF、NeuSG 和 SurfaceSplat 已覆盖 SDF、Gaussian 与表面之间的双向耦合 [R16–R19]。因此，本研究把表面对齐 Gaussian 当作底座，不把“GS 加 SDF”或“GS 提 mesh”作为贡献。

### 反射外观、逆渲染与互反射

Ref-NeRF、GaussianShader 和 NeRF-Casting 结构化了视角相关反射 [R1–R3]。NeRO 与 Factored-NeuS 联合 SDF、BRDF、照明、可见性和间接光重建光泽物体 [R20,R21]。Relightable 3D Gaussians 为 primitives 赋法线与 BRDF 并使用 point-based ray tracing [R4]；GS-IR 通过深度法线和遮挡烘焙做快速逆渲染 [R5]；IRGS 以 2D Gaussian ray tracing 建模互反射 [R6]；SVG-IR 增强空间变化材质和传输容量 [R7]。NeILF 与 NeILF++ 显式表示入射/出射光场及互反射一致性 [R22,R23]。这些工作也暴露共同难点：错误几何可被材质或照明补偿，材质—照明分解存在规范自由度。

### 反射作为几何信息

Ref-NeuS 与 SSR-GS 主要把反射视为应降权的不可靠光度 [R8,R9]。更早的 shape-from-specular-flow 和 sparse reflection correspondence 已证明反射运动/对应含有形状信息 [R10,R11]。RTC-GS 位于二者之间：它不假设所有高光都有用，只允许通过离散多视图环和局部信息谱的反射对应成为正几何证据。该差异是待实验检验的系统化假设，而不是已证实的新颖性结论。

## Preliminaries

### 相机与射线

第 \(j\) 个相机具有内参 \(K_j\in\mathbb{R}^{3\times3}\)、世界到相机旋转 \(R_j\in SO(3)\) 和平移 \(t_j\in\mathbb{R}^{3}\)。像素齐次坐标为 \(\tilde p=(u,v,1)^\top\)，相机中心与世界坐标射线方向分别为

\[
c_j=-R_j^\top t_j,\qquad
d_j(p)=\frac{R_j^\top K_j^{-1}\tilde p}
{\left\|R_j^\top K_j^{-1}\tilde p\right\|_2}\in\mathbb{S}^{2}.
\]

射线写为 \(x(t)=c_j+t\,d_j(p)\)，其中 \(t>0\)。

### Gaussian 投影与 alpha compositing

第 \(i\) 个 3D Gaussian 的参数为中心 \(\mu_i\in\mathbb{R}^{3}\)、旋转 \(Q_i\in SO(3)\)、尺度 \(s_i\in\mathbb{R}_{+}^{3}\)、不透明度 logit \(o_i\in\mathbb{R}\) 和特征 \(f_i\in\mathbb{R}^{C}\)。协方差为

\[
\Sigma_i=Q_i\,\mathrm{diag}(s_i^2)\,Q_i^\top\in\mathbb{R}^{3\times3}.
\]

令相机投影为 \(\pi_j\)，在 \(\mu_i\) 处的 Jacobian 为 \(J_{ij}\in\mathbb{R}^{2\times3}\)。屏幕均值和协方差为

\[
m_{ij}=\pi_j(\mu_i)\in\mathbb{R}^{2},\qquad
S_{ij}=J_{ij}R_j\Sigma_iR_j^\top J_{ij}^\top+\epsilon I_2.
\]

对像素 \(p\in\mathbb{R}^{2}\)，覆盖率为

\[
a_{ij}(p)=\sigma(o_i)\,
\exp\!\left[-\frac{1}{2}(p-m_{ij})^\top S_{ij}^{-1}(p-m_{ij})\right].
\]

沿射线按深度排序后，合成权重和渲染特征为

\[
w_{ij}(p)=a_{ij}(p)\prod_{h<i}\left[1-a_{hj}(p)\right],\qquad
\hat F_j(p)=\sum_iw_{ij}(p)f_i.
\]

深度与法线为

\[
\hat D_j(p)=\sum_iw_{ij}(p)t_{ij},\qquad
\hat n_j(p)=
\frac{\sum_iw_{ij}(p)n_i}
{\left\|\sum_iw_{ij}(p)n_i\right\|_2}.
\]

表面对齐 primitive 的 \(n_i\in\mathbb{S}^{2}\) 取最短协方差轴，或在 2DGS 中直接取圆盘法线。实现统一朝向，使 \(n_i^\top(c_j-\mu_i)>0\) 对主要可见视图成立。

### 反射与微表面 BRDF

对表面点 \(x\)、单位法线 \(n\) 和指向相机的单位方向 \(v=(c_j-x)/\|c_j-x\|_2\)，镜面中心方向为

\[
r(x,v)=2(n^\top v)n-v\in\mathbb{S}^{2}.
\]

材质为基色 \(k_d\in[0,1]^3\)、Fresnel 基值 \(F_0\in[0,1]^3\)、粗糙度 \(\rho\in[\rho_{\min},1]\) 和金属度 \(m\in[0,1]\)。对入射方向 \(l\) 与半角向量 \(h=(l+v)/\|l+v\|_2\)，采用 GGX 型 BRDF

\[
f_r(l,v)=\frac{(1-m)k_d}{\pi}
+\frac{D_{\mathrm{GGX}}(n,h,\rho)F(v,h,F_0)G(n,l,v,\rho)}
{4\max(n^\top l,\varepsilon)\max(n^\top v,\varepsilon)}.
\]

该参数化是可重放的工程选择，不意味着未知照明下的物理唯一性。

## Method

### 输入、输出与张量

输入图像批为 \(I\in\mathbb{R}^{B\times H\times W\times3}\)，相机内参为 \(K\in\mathbb{R}^{B\times3\times3}\)，位姿为 \(T\in\mathbb{R}^{B\times4\times4}\)。场景包含 \(M\) 个表面 Gaussians；几何张量为 \(\mu\in\mathbb{R}^{M\times3}\)、\(q\in\mathbb{R}^{M\times4}\)、\(s\in\mathbb{R}^{M\times3}\)、\(o\in\mathbb{R}^{M\times1}\)，材质张量为 \(A\in\mathbb{R}^{M\times8}\)，对应 RGB \(k_d\)、RGB \(F_0\)、标量 \(\rho\) 与 \(m\)。候选反射观测数为 \(A_r\)，描述子 \(z\in\mathbb{R}^{A_r\times D}\)，原型设计 \(D=128\)；软对应边集 \(\mathcal E\) 大小为 \(E\)。

输出网格为顶点 \(V\in\mathbb{R}^{N_v\times3}\)、面 \(F\in\mathbb{N}^{N_f\times3}\)、UV \(U\in[0,1]^{N_v\times2}\)，以及纹理 \(T_d,T_{F_0}\in\mathbb{R}^{H_t\times W_t\times3}\)、\(T_\rho,T_m,T_u\in\mathbb{R}^{H_t\times W_t\times1}\)。\(T_u\) 为 texel 级不确定性。

### 外观分解与规范固定

出射辐射分为

\[
L_o(x,v)=L_d(x)+L_s^{\mathrm{far}}(x,v)
+L_s^{\mathrm{near}}(x,v)+\epsilon_\psi(x,v).
\]

远场项查询方向环境 \(E_\phi(r,\rho)\)，近场项沿 \(x+t r\) 在 Gaussian/mesh BVH 中求首交点 \(\tau(x,r)\)，再查询传输场 \(T_\xi(x,r,\tau)\)。残差 \(\epsilon_\psi\) 只表示未建模外观。每视图曝光 \(g_j>0\) 与偏置 \(b_j\in\mathbb{R}^{3}\) 进入

\[
\hat I_j=\Gamma\!\left(g_j\,\mathcal R_j(L_o)+b_j\right).
\]

固定以下规范：

\[
\sum_{j=1}^{N}\log g_j=0,\qquad
\mathrm{median}_{x\in\Omega_d}\|k_d(x)\|_1=c_d,\qquad
\int_{\mathbb S^2}\|E_\phi(\omega)\|_1\,d\omega=c_E.
\]

这些约束只去除显然的全局尺度自由度，不消除完整材质—照明歧义。

### 软反射对应与三视图环

每个反射候选为

\[
a=(j,p_a,x_a,n_a,v_a,r_a,z_a,\kappa_a),
\]

其中 \(z_a\in\mathbb{R}^{D}\) 是描述子，\(\kappa_a\) 是反射尖锐度。跨视图初始相似度为

\[
s_{ab}=
\frac{z_a^\top z_b}{\|z_a\|_2\|z_b\|_2}
-\lambda_{\mathrm{scale}}|\log\kappa_a-\log\kappa_b|.
\]

在不同视图间做 mutual top-\(k\) 匹配。若 \(a\rightarrow b\rightarrow c\rightarrow a\) 的描述子回环、可见性与当前传输残差通过阈值，则得到 \(w^{\mathrm{cycle}}_{ab}\in[0,1]\)。最终且唯一的边权定义为

\[
w_{ab}:=
w^{\mathrm{desc}}_{ab}\times
w^{\mathrm{vis}}_{ab}\times
w^{\mathrm{cycle}}_{ab}\times
w^{\mathrm{sharp}}_{ab}.
\]

### 远场与近场反射传输残差

同一远场环境特征要求 \(r_a\simeq r_b\)；同一近场反射点还要求 \(\tau_a\simeq\tau_b\)。令 \(q_{ab}\in[0,1]\) 为近场概率，\(\rho_c\) 为 Huber/截断鲁棒核：

\[
\mathcal L_{\mathrm{rtc}}=
\sum_{(a,b)\in\mathcal E}w_{ab}
\left[
\rho_c(1-r_a^\top r_b)
+\eta q_{ab}\rho_c\!\left(
\frac{\|\tau(x_a,r_a)-\tau(x_b,r_b)\|_2}{s_\tau}
\right)
\right].
\]

粗糙表面不应被压成单一方向。完整实现需把 \(r\) 推广为均值为 \(r\)、浓度由 \(\rho\) 决定的 vMF/球面分布，并以分布距离替代点方向距离；当前点方向版本只用于原型。

### 局部可观测性门控

对局部 primitive 邻域的几何自由度 \(\theta_g^{(m)}\in\mathbb{R}^{d_m}\)，堆叠反射残差 \(e_m\in\mathbb{R}^{2E_m}\)，计算

\[
J_m=\frac{\partial e_m}{\partial\theta_g^{(m)}}
\in\mathbb{R}^{2E_m\times d_m},\qquad
H_m=J_m^\top W_mJ_m+\lambda_HI_{d_m}.
\]

去除数值阻尼后，若有效秩不足或最小正特征值低于阈值，则门控为零；否则

\[
\gamma_m=
\min\!\left(1,\frac{\lambda_{\min}^{+}(H_m)}{\lambda_0}\right)
\times\mathbb 1[\lambda_{\min}^{+}(H_m)>\tau_\lambda].
\]

正式实现还应记录条件数和有效秩，不能只报告单一置信度。

### 梯度阻断与总损失

以 \(\mathrm{sg}[\cdot]\) 表示 stop-gradient。颜色预测写为

\[
\hat I=
\mathcal R\!\left(
\theta_g,\theta_m,\theta_l,
\epsilon_\psi(\mathrm{sg}[\theta_g],v)
\right).
\]

残差网络不能通过自己的输入路径改变几何。对应搜索也使用上一轮几何的停止梯度 \(z(\mathrm{sg}[\theta_g])\)，防止模型移动几何以制造更容易的对应。几何只接收低反射光度、RTC、法线、表面与闭环项：

\[
\nabla_{\theta_g}\mathcal L=
\nabla_{\theta_g}\left(
\lambda_d\mathcal L_{\mathrm{photo}}^{d}
+\lambda_r\sum_m\gamma_m\mathcal L_{\mathrm{rtc}}^{(m)}
+\lambda_n\mathcal L_{\mathrm{normal}}
+\lambda_s\mathcal L_{\mathrm{surface}}
+\lambda_b\mathcal L_{\mathrm{bake}}
\right).
\]

完整总损失为

\[
\begin{aligned}
\mathcal L={}&
\lambda_d\mathcal L_{\mathrm{photo}}^{d}
+\lambda_f\mathcal L_{\mathrm{photo}}^{\mathrm{full}}
+\lambda_r\sum_m\gamma_m\mathcal L_{\mathrm{rtc}}^{(m)}
+\lambda_n\mathcal L_{\mathrm{normal}}
+\lambda_s\mathcal L_{\mathrm{surface}}\\
&+\lambda_{\mathrm{brdf}}\mathcal L_{\mathrm{brdf}}
+\lambda_{\mathrm{gauge}}\mathcal L_{\mathrm{gauge}}
+\lambda_b\mathcal L_{\mathrm{bake}}
+\lambda_u\mathcal L_{\mathrm{uncertainty}}.
\end{aligned}
\]

\(\mathcal L_{\mathrm{photo}}^{\mathrm{full}}\) 更新材质、照明、曝光与残差，但对 \(\theta_g\) 停止梯度；\(\mathcal L_{\mathrm{photo}}^{d}\) 仅在低反射置信区域更新几何。RTC 权重在几何预热后从零升高。

### 各损失项、梯度流与平凡解防护

令 \(p_{\mathrm{ref}}(j,p)\in[0,1]\) 为停止梯度的反射概率，\(m_d=1-\mathrm{sg}[p_{\mathrm{ref}}]\)，\(\rho_\epsilon(x)=\sqrt{x^2+\epsilon^2}\) 为 Charbonnier 核。低反射光度和全图外观损失分别为

\[
\mathcal L_{\mathrm{photo}}^{d}=
\frac{\sum_{j,p}m_d(j,p)\rho_\epsilon(\hat I_j(p)-I_j(p))}
{\sum_{j,p}m_d(j,p)+\varepsilon}
+\beta_{\mathrm{ssim}}\frac{1-\mathrm{SSIM}_{m_d}(\hat I,I)}{2},
\]

\[
\mathcal L_{\mathrm{photo}}^{\mathrm{full}}=
\frac{1}{NHW}\sum_{j,p}\rho_\epsilon(\hat I_j(p)-I_j(p))
+\beta_{\mathrm{ssim}}\frac{1-\mathrm{SSIM}(\hat I,I)}{2}.
\]

\(\mathcal L_{\mathrm{photo}}^{d}\) 更新几何、漫反射与相机响应；\(\mathcal L_{\mathrm{photo}}^{\mathrm{full}}\) 更新材质、照明、响应和 residual shader，但对几何停止梯度。若移除前者，几何只靠先验与 RTC，非反射区域会欠约束；若允许后者更新几何，高光可制造漂浮体。平凡解 \(m_d\rightarrow0\) 通过冻结反射检测器、限制每批最小低反射占比 \(q_d\) 及单独报告 mask coverage 防止。

法线项把 Gaussian 法线、渲染深度导出的法线和可选外部法线先验分开：

\[
\mathcal L_{\mathrm{normal}}=
\frac{1}{|\Omega_v|}\sum_{p\in\Omega_v}
\left[1-\left|\hat n_{\mathcal G}(p)^\top
\mathrm{sg}[\hat n_D(p)]\right|\right]
+\lambda_{\mathrm{prior}}
\frac{1}{|\Omega_p|}\sum_{p\in\Omega_p}
\left[1-\hat n_{\mathcal G}(p)^\top\mathrm{sg}[n_{\mathrm{prior}}(p)]\right].
\]

主设置令 \(\lambda_{\mathrm{prior}}=0\)；使用外部先验时独立成组且冻结先验。该项假设局部表面可由薄 Gaussian 和深度梯度共同表达。移除会增加法线翻转/切平面漂移；权重过大则会把深度噪声写入法线，并与 RTC 曲率梯度冲突。法线符号平凡解由可见方向统一定向消除。

表面项包含薄化、射线深度畸变和可选 SDF Eikonal：

\[
\mathcal L_{\mathrm{surface}}=
\frac{1}{M}\sum_i
\left(\frac{s_{i,\min}}{s_{i,\mathrm{mid}}+\varepsilon}\right)^2
+\lambda_{\mathrm{dist}}
\frac{1}{NHW}\sum_{j,p}\sum_{i<k}
w_{ij}(p)w_{kj}(p)|t_{ij}-t_{kj}|
+\lambda_{\mathrm{eik}}
\mathbb E_x(\|\nabla f_{\mathrm{SDF}}(x)\|_2-1)^2.
\]

若底座没有 SDF，则 \(\lambda_{\mathrm{eik}}=0\)。该项假设主要几何是单薄表面而非半透明体。移除会产生厚壳和多层深度；过强会删除真实薄结构或强制错误单层。所有尺度同时趋零的平凡解由投影 footprint 下界、opacity/coverage 和光度项阻止。

BRDF 正则只约束物理范围、能量和空间分段平滑，不直接拟合图像：

\[
\begin{aligned}
\mathcal L_{\mathrm{brdf}}={}&
\mathbb E_x\left[
\mathrm{ReLU}(\rho_{\min}-\rho)^2+
\mathrm{ReLU}(\rho-1)^2+
\mathrm{ReLU}(\|F_0\|_\infty-1)^2
\right]\\
&+\lambda_{\mathrm{tv}}\sum_{(i,k)\in\mathcal N}
\exp(-\alpha\|\nabla I_{ik}\|_1)
\left(\|k_{d,i}-k_{d,k}\|_1+
|\rho_i-\rho_k|+
\|F_{0,i}-F_{0,k}\|_1\right)\\
&+\lambda_{\mathrm{energy}}\,
\mathbb E_{x,v}\left[
\mathrm{ReLU}\!\left(
\int_{\mathbb S^2_+}f_r(l,v)(n^\top l)\,dl-1
\right)^2
\right].
\end{aligned}
\]

它更新 \(\theta_m\)，不更新几何。移除会得到高频材质噪声和非守恒参数；过强会抹平真实材质边界，并与全图光度冲突。全黑材质/全亮环境的平凡解由 gauge、曝光约束和多视图外观共同限制。

规范项显式为

\[
\mathcal L_{\mathrm{gauge}}=
\left(\frac{1}{N}\sum_j\log g_j\right)^2
+\left(\mathrm{median}_{x\in\Omega_d}\|k_d(x)\|_1-c_d\right)^2
+\left(\frac{1}{4\pi}\int_{\mathbb S^2}\|E_\phi(\omega)\|_1d\omega-c_E\right)^2.
\]

它更新曝光、材质和环境尺度；不更新几何。移除后，相同图像可由任意成比例的材质、照明和曝光解释。该项只选择 gauge，不使分解物理唯一。

不确定性项令模型输出对数方差 \(s_A=\log\sigma_A^2\)，以合成真值或多初始化 pseudo-target \(A^\star\) 监督：

\[
\mathcal L_{\mathrm{uncertainty}}=
\frac{1}{|\Omega_A|}\sum_{x\in\Omega_A}
\left[
\exp(-s_A(x))\|A(x)-A^\star(x)\|_1+s_A(x)
\right]
+\lambda_{\mathrm{cal}}\sum_{b=1}^{B_u}
\left|\mathrm{err}(b)-\mathrm{std}(b)\right|.
\]

真实数据没有材质真值时，只使用多初始化分歧作 \(A^\star\) 与校准诊断，不声称 posterior 正确。移除后 bake 会把不确定 texel 当成确定值；若没有 \(s_A\) 正则，平凡解是方差趋于无穷。

RTC 与 bake 项分别见前后专节。建议的第一轮归一化权重为

\[
(\lambda_d,\lambda_f,\lambda_r,\lambda_n,\lambda_s,
\lambda_{\mathrm{brdf}},\lambda_{\mathrm{gauge}},
\lambda_b,\lambda_u)
=(1,1,0\!\rightarrow\!0.1,0.05,0.1,0.01,1,0\!\rightarrow\!0.1,0.01).
\]

这些是待验证的预注册起点，不是经验最优值。只允许在验证场景上对每项做 \(\{0.5,1,2\}\) 倍小网格，并在所有测试集冻结。

| 损失 | 主要变量 | 科学假设/高反射作用 | 移除或冲突 | 梯度与平凡解防护 |
|---|---|---|---|---|
| \(\mathcal L_{\mathrm{photo}}^d\) | 几何、漫反射、响应 | 低反射区域保留传统多视图信息 | 移除后非反射几何欠约束 | 冻结 \(m_d\)，最小 coverage 防全零 mask |
| \(\mathcal L_{\mathrm{photo}}^{\mathrm{full}}\) | 材质、照明、响应、残差 | 全图负责外观而非几何 | 回传几何会制造高光伪表面 | 对 \(\theta_g\) stop-gradient |
| \(\mathcal L_{\mathrm{rtc}}\) | 几何，近场传输 | 经核验反射是正几何证据 | 错误对应与光度/法线项冲突 | cycle、鲁棒核、\(\gamma_m\) 与预热 |
| \(\mathcal L_{\mathrm{normal}}\) | 几何 | 局部切平面一致 | 过强继承深度/先验偏差 | prior 冻结且单列；法线定向 |
| \(\mathcal L_{\mathrm{surface}}\) | 几何 | 场景主要为薄不透明表面 | 过强删除薄层/多层真实结构 | footprint 与 coverage 防尺度塌缩 |
| \(\mathcal L_{\mathrm{brdf}}\) | 材质 | 局部物理范围和分段平滑 | 过强抹平材质边界 | 边缘感知 TV、能量约束 |
| \(\mathcal L_{\mathrm{gauge}}\) | 曝光、材质、照明 | 固定全局尺度等价类 | 不消除非全局歧义 | 三个显式统计量固定 |
| \(\mathcal L_{\mathrm{bake}}\) | 几何、mesh 属性 | 导出资产应重放 Gaussian 分解 | 训练视图过拟合 | hold-out 闭环、限制 mesh 容量 |
| \(\mathcal L_{\mathrm{uncertainty}}\) | 材质方差 | 不确定性应随资产传播 | 无真值时可能只学 ensemble 偏差 | NLL 的 \(s_A\) 项防无限方差 |

### 网格、UV 与不确定性烘焙

由 opacity field 或辅助 SDF 提取网格 \(\mathcal M=(V,F)\)，再做固定拓扑的 UV 参数化。对 texel \(u\) 的 \(k\) 个邻近可见 Gaussians，

\[
A_{\mathcal M}(u)=
\frac{\sum_{i\in\mathcal N_k(u)}\omega_{ui}A_i}
{\sum_{i\in\mathcal N_k(u)}\omega_{ui}+\varepsilon},
\]

\[
\omega_{ui}=
\exp\!\left(-\frac{d_{ui}^{2}}{2\sigma_i^{2}}\right)
v_{ui}c_{ui}\frac{1}{\sigma_{A_i}^{2}+\varepsilon}.
\]

\(v_{ui}\) 是可见性，\(c_{ui}\) 是法线/footprint 一致性，\(\sigma_{A_i}^{2}\) 来自多初始化 ensemble 或近似 posterior。texel 方差同步输出为 \(T_u\)。Gaussian 与 mesh 的保留视图闭环为

\[
\mathcal L_{\mathrm{bake}}=
\sum_j\|\hat I_j^{\mathcal G}-\hat I_j^{\mathcal M}\|_1
+\lambda_\nabla
\|\nabla\hat I_j^{\mathcal G}-\nabla\hat I_j^{\mathcal M}\|_1.
\]

闭环只在 hold-out 视图或新照明同样改善时才算有效。

### 优化伪代码

1. 用低反射置信像素、轮廓和可选固定深度/法线先验初始化表面 Gaussians。
2. 冻结几何，短暂优化漫反射、远场/近场反射、曝光和残差。
3. 从当前渲染提取 \(A_r\times D\) 描述子；对几何和描述子输入 stop-gradient。
4. 建 mutual top-\(k\) 跨视图边，用三视图环、可见性和尖锐度计算软权重。
5. 对每个局部邻域构造 \(J_m\) 与 \(H_m\)，计算有效秩、最小正特征值和 \(\gamma_m\)。
6. 按分离的梯度路由更新几何、材质、照明、曝光和残差。
7. 每 \(K_{\mathrm{mesh}}\) 轮提取网格、更新 UV，执行不确定性烘焙和 hold-out bake closure。
8. 重复步骤 3–7；若对应 precision 或信息谱不达预注册阈值，禁用 RTC 并报告退化。

### 复杂度

设像素数 \(P=BHW\)，每像素平均合成 \(K\) 个 primitives。Gaussian rasterization 时间为 \(O(PK)\)。精确描述子全匹配为 \(O(A_r^2D)\)，不可接受；近似近邻预期为 \(O(A_rD\log A_r)\)，边存储为 \(O(E)\)。三视图环在最大度数 \(\Delta\) 受限时为 \(O(E\Delta)\)。RTC 残差为 \(O(E)\)；每个局部 \(d_m\times d_m\) 信息矩阵分解为 \(O(d_m^3)\)，总计 \(O(\sum_m d_m^3)\)，可用低维局部参数或 Lanczos 估计极端特征值。近场首交点对 \(Q\) 条反射射线，在 BVH 下平均为 \(O(Q\log M)\)。UV 烘焙对 \(U_t=H_tW_t\) 个 texels 和 \(k\) 个邻居为 \(O(U_tk)\)。这些是算法上界/预期复杂度，尚无真实运行时间证据。

## Experimental Design

本节全部为计划；除二维 sanity check 外，没有三维实证结果。

### 数据集矩阵与划分

数据使用前必须逐项核验官方页面、许可、下载内容和评价脚本。表中任何不能由当前文献包确认的数量或许可均明确写“待核验”，不得在正式稿中猜测。

| 组别 | 候选数据 | 数量与划分 | 相机/输入 | 几何真值 | 材质/照明真值 | 许可状态 | 已知限制 |
|---|---|---|---|---|---|---|---|
| 常规真实 | Mip-NeRF 360 | 公开版约 9 场景；沿官方 train/test，具体帧数待核验 | COLMAP 相机；RGB | 无 | 无 | 待核验 | 面向新视角，不适合主几何结论 |
| 常规几何 | DTU | 计划采用 15 个常用评价 scan；官方总量/划分待核验 | 标定多视图；mask 条件单列 | 扫描真值 | 无 | 待核验 | 受控室内、反射覆盖有限 |
| 常规几何 | Tanks and Temples | 计划 Intermediate 子集；场景数和训练视图待核验 | 标定/可恢复相机 | 激光/官方几何评价 | 无 | 待核验 | 大尺度，材质与照明真值缺失 |
| 合成高反射 | Shiny Blender | 6 场景；按相机 \(60/20/20\%\) train/val/test 重划，需与官方划分并报 | 精确相机；线性/HDR 可重新渲染时单列 | mesh、normal 可得性待核验 | 原始 PBR/环境文件可得性待核验 | 待核验 | 环境和物体复杂度有限 |
| 合成高反射 | NeRO/Glossy Synthetic | release 对应关系、物体数待核验；按官方 split | 精确相机 | 预期有 mesh，待核验 | BRDF/光照字段待核验 | 待核验 | 物体中心、干净背景 |
| 合成逆渲染 | TensoIR/NeILF 系列合成集 | 数量待核验；官方 split 加统一 hold-out light | 精确相机与光照 | 待核验 | albedo/roughness/light 待核验 | 待核验 | 与 GS 基线的数据适配需重写 |
| 真实高反射 | NeRO real / Ref-NeuS reflective objects | 对象和视图数待核验；每对象保留 \(20\%\) 新视图 | 标定质量待核验 | 若无扫描则只作定性/渲染 | 无可靠真值 | 待核验 | mask、曝光与相机误差 |
| 真实逆渲染 | Stanford-ORB 或 OpenIllumination 候选 | 二选一或并用，数量/划分待许可审计 | 多视图、多光照条件待核验 | 几何类型待核验 | 材质/照明标注范围待核验 | 待核验 | 采集协议可能与普通 RGB 主设置不同 |
| 自采真实高反射 | 计划 8–12 个对象、每对象 40–80 视图 | 每对象 \(60/20/20\%\)，另留 4–8 个新光照 | RAW、固定白平衡、灰卡、完整相机标定 | 结构光/喷剂扫描仅用于评价 | 灰卡/HDR 环境作诊断上限 | 新采集协议待审批 | 喷剂真值与原始表面配准误差 |

主结论至少要求一组合成高反射几何真值和一组真实扫描真值；无几何真值的数据不能支撑“表面更准确”。材质与照明结论只在明确提供对应真值或受控重渲染的集合上成立。

### 六类完整基线

1. **通用隐式表面**：NeuS、VolSDF/同级 SDF renderer；测量非 Gaussian 几何上界。
2. **通用 Gaussian 表面/网格**：3DGS、2DGS、PGSR、Gaussian Opacity Fields、GSDF；测量表示底座收益。
3. **反射 NeRF/SDF**：Ref-NeRF、Ref-NeuS、NeRO、Factored-NeuS；覆盖结构化反射外观、反射降权和联合几何—材质。
4. **反射/光泽 Gaussian**：GaussianShader、SSR-GS、MGSR（代码/许可待核验）；覆盖 shader、反射分离与反射降权。
5. **Gaussian/神经逆渲染**：Relightable 3D Gaussians、GS-IR、IRGS、SVG-IR、NeILF++；覆盖 BRDF、重光照和互反射。
6. **信息使用控制组**：reflection mask 删除、连续权重降权、RTC 真值对应、RTC 预测对应、经典 sparse reflection residual 的现代重实现，以及与完整方法等容量但随机/打乱对应的负对照。

若某基线无公开代码或许可不兼容，只能列为文献参照，不能伪造运行结果。正式表格要标记 official reproduction、author-reported 或 unavailable。

### 公平监督、重训与预算

- 所有方法使用相同 train/val/test 相机、分辨率、颜色空间和 foreground mask 条件；额外 mask、HDR、深度、法线或基础模型先验必须单独成列。
- 优先使用官方实现和推荐配置，固定 commit、依赖、CUDA 与数据预处理；每个可训练基线至少 3 个随机种子，主方法 5 个种子用于不确定性。
- 同时报告 native setting 与 matched-budget setting。后者限制相同训练 wall-clock、峰值显存、输入像素数和可学习参数量；对 GS 再匹配 Gaussian 数 \(M\)，对 ray-based 方法匹配每步射线数和总样本数。
- 超参数只在验证场景上选择；测试集不调参。各损失仅做预注册的 \(\{0.5,1,2\}\) 倍小网格。
- 外部深度/法线先验使用同一冻结模型、同一预测缓存和同一损失；不能让主方法使用 VGGT/单目法线而基线不用。
- 公开逐场景运行命令、训练步数、失败重启次数、日志和最佳 checkpoint 选择规则；不以“未收敛”任意排除基线。

### 指标与自定义诊断量

几何采用对称 Chamfer-L1

\[
\mathrm{CD}_{L1}(P,Q)=
\frac{1}{|P|}\sum_{p\in P}\min_{q\in Q}\|p-q\|_1+
\frac{1}{|Q|}\sum_{q\in Q}\min_{p\in P}\|q-p\|_1,
\]

阈值 \(\delta\) 下的 precision、recall 与

\[
F_\delta=\frac{2\,\mathrm{Prec}_\delta\,\mathrm{Rec}_\delta}
{\mathrm{Prec}_\delta+\mathrm{Rec}_\delta+\varepsilon},
\]

以及法线角误差

\[
\mathrm{NMAE}=
\frac{1}{|P|}\sum_p
\arccos\!\left(
\left|\hat n_p^\top n_p^\star\right|
\right)\frac{180}{\pi}.
\]

有二阶真值时报告主曲率/平均曲率 MAE；无稳定二阶真值时不报告曲率。渲染报告 linear-RGB PSNR、SSIM、LPIPS，并分为全图、反射 mask、非反射 mask。材质报告 gauge 对齐后的 albedo MAE、roughness MAE、\(F_0\) MAE、金属度 accuracy；重光照报告每个 novel light 的 PSNR/LPIPS 与跨光照均值。

网格质量报告 completeness、accuracy、\(F_\delta\)、connected components、non-manifold edge ratio、self-intersection count、watertightness、triangle count 和文件大小。UV/资产指标包含 seam gradient

\[
\mathrm{SeamGrad}=
\frac{1}{|\mathcal S|}\sum_{(u^+,u^-)\in\mathcal S}
\|\nabla T(u^+)-\nabla T(u^-)\|_1,
\]

以及 hold-out bake gap

\[
\mathrm{BakeGap}=
\frac{1}{|\mathcal V_h|}\sum_{j\in\mathcal V_h}
\|\hat I_j^{\mathcal G}-\hat I_j^{\mathcal M}\|_1.
\]

反射几何收益定义为

\[
\Delta_{\mathrm{RTC}}=
\mathrm{NMAE}_{\mathrm{downweight}}^{\mathrm{refl}}
-\mathrm{NMAE}_{\mathrm{RTC}}^{\mathrm{refl}},
\]

只在相同底座、监督和容量下解释。对应质量报告 precision、recall、cycle precision 和错误边率。可观测性校准把 \(\gamma_m\) 分箱，计算预测信息分数与实际局部几何改善的 Spearman 相关、ECE 和 Brier score。不确定性报告 NLL、coverage 和 reliability diagram。

### E1：反射对应是否存在

计划在可控路径追踪数据中改变远场环境方向纹理熵、粗糙度、Fresnel、相机基线、曝光饱和、近场反射物距离和遮挡。渲染器额外输出 surface-point ID、reflection-direction ID、first-bounce hit ID 和 BRDF lobe contribution。先使用冻结描述子，不训练大规模端到端网络。评价 pair precision/recall、cycle precision、reflection-ID purity、远近场分类 AUROC、方向和首交点误差。杀死条件：在高频远场、低粗糙度、无饱和的有利设置中，三视图环 precision 仍低于 0.60。

### E2：真值对应下的几何上限

使用 ground-truth reflection ID 隔离“约束有效性”和“匹配有效性”。底座选 2DGS 或 PGSR [R13,R14]。比较标准 photometric、反射 mask 删除、Ref-NeuS/SSR-GS 风格降权、强 reflection shader 无 RTC、远场 RTC、远近场 RTC、RTC 加信息谱门控。主指标为反射区域 normal MAE、curvature MAE、Chamfer-L1、F-score 和 mesh completeness；PSNR、SSIM、LPIPS 为次要外观指标。通过条件：至少三个物体族中，RTC 相对“仅降权”呈一致几何改善，且不以非反射区域明显退化换取。

### E3：预测对应与门控校准

用 E1 的软对应替换真值。检验 \(\lambda_{\min}^{+}(H_m)\)、条件数和有效秩能否预测局部 normal improvement。报告 reliability diagram、ECE、Brier score，以及错误对应注入率 \(0\%\)–\(50\%\) 下的退化。消融包括无 cycle、双/三视图、强度置信度/Fisher 门控、Huber/截断核、不同环境熵与基线。杀死条件：信息谱与实际几何收益无相关，或完整门控不优于简单高 precision hard filtering。

### E4：PBR 与资产闭环

在几何上限成立后才加入材质与照明。与 NeRO、Factored-NeuS、Relightable 3D Gaussians、GS-IR、IRGS 和 SVG-IR 对比 [R4–R7,R20,R21]。合成数据报告 \(k_d,\rho,F_0\) 与环境光误差；真实数据报告扫描几何、新照明重放和多初始化方差。资产指标包括 Gaussian render 与 baked mesh render 的 hold-out gap、UV seam gradient、texel uncertainty calibration、文件大小和渲染速度。训练视图闭环改善而 hold-out 不改善时，判定无效。

### 数据、控制与统计

计划使用具有几何/材质真值的合成光泽对象、DTU/对象扫描的光泽子集，以及经许可核验的真实反射对象数据。自采协议包含 RAW、固定白平衡、灰卡/ColorChecker、曝光记录和只用于评估的结构光或喷剂扫描真值。偏振与已知 HDR 环境只作上限/诊断条件，不能混入普通 RGB 主设置。

每个表必须明确视图数、是否使用 mask、HDR、单目基础模型和外部深度/法线。场景而非像素作为独立统计单位，使用场景级配对 bootstrap 置信区间和逐场景结果。几何、图像、材质、资产和资源指标分开报告。基础模型先验固定并单独消融。

### 完整消融矩阵

消融使用同一底座与训练预算，每次只改变一个因素，并同时报告几何、反射区渲染、参数量和时间：

1. 无反射分解；仅漫反射/残差；远场项；远+近场项。
2. 反射像素删除；连续降权；RTC 正证据；降权+RTC。
3. 真值对应；预测对应；随机对应；描述子相似但打乱环的困难负对照。
4. 无 cycle；双视图 mutual；三视图 cycle；四视图更长环。
5. 无鲁棒核；Huber；截断二次；不同错误边率。
6. 无信息门控；强度/反射概率门控；有效秩门控；最小特征值门控；条件数联合门控。
7. RTC 对位置、旋转/法线、尺度/曲率分别开放梯度，定位收益来自哪个几何自由度。
8. residual shader 对几何开放/阻断；全图光度对几何开放/阻断；对应提取对几何开放/阻断。
9. 无几何预热；短/中/长预热；RTC 权重阶跃与线性/余弦升温。
10. 3DGS、2DGS、PGSR 三种几何底座；固定相同 Gaussian 数和渲染分辨率。
11. 无外部先验；固定深度；固定法线；深度+法线；所有方法共享同一预测缓存。
12. 点反射方向；vMF 分布方向；远近场混合概率固定/学习。
13. 无 gauge；仅曝光 gauge；曝光+albedo；曝光+albedo+environment。
14. 无 bake；训练视图 bake；hold-out bake；固定/可变 UV。
15. 均值 bake；可见性加权；不确定性加权；不确定性但随机方差负对照。
16. 不同描述子维度 \(D\)、top-\(k\)、边上限 \(E\)，并做等参数 residual network 容量补偿。

### 机制诊断

- **梯度冲突**：记录每个损失对 \(\theta_g\) 的梯度范数和余弦

\[
\cos(g_a,g_b)=
\frac{g_a^\top g_b}{\|g_a\|_2\|g_b\|_2+\varepsilon},
\]

分反射/非反射区域绘制。若 RTC 只与正确几何梯度同向的假设不成立，应报告。
- **谱诊断**：按局部曲率、基线、环境熵和粗糙度绘制 \(H_m\) 的有效秩、\(\lambda_{\min}^{+}\) 与条件数；验证它们是否预测 \(\Delta_{\mathrm{RTC}}\)。
- **对应诊断**：展示 true/false 边、cycle 长度、方向残差、首交点残差和错误边对几何更新的 influence function。
- **归因诊断**：固定对应后替换 shader，固定 shader 后替换对应，分离“更强外观”与“新几何信息”。
- **材质—照明协方差**：多初始化估计 \(k_d,\rho,F_0,E\) 的协方差和 gauge 敏感性；若跨初始化变化大，不作物理材质声明。
- **导出诊断**：把 BakeGap 分解为几何、可见性、UV seam、材质和照明五类误差，并显示 texel uncertainty 与实际误差的校准。

### 鲁棒性与容量控制

鲁棒性网格包括视图数 \(4,8,16,32\)、相机旋转噪声、平移噪声、焦距误差、曝光偏差、白平衡偏差、LDR clipping 比例、图像噪声、mask 腐蚀/膨胀、粗糙度、环境方向熵、远近场距离、互反射阶数、遮挡比例和反射对应错误注入率。噪声幅度在合成数据上预注册，真实数据只报告可测范围。

容量控制至少包括：相同 \(M\)、相同 SH/residual 参数量、相同材质通道数、相同像素/射线 batch、相同训练步数与 wall-clock 两套对比。为检验 RTC 是否只是增加容量，再训练一个等参数但输入随机方向/打乱对应的网络。若完整方法只在更大预算下改善，主表必须标出。

### 失败案例分类

每个失败场景必须归入至少一类并给可观测诊断：无反射结构、错误对应、局部低秩、远近场误分类、粗糙分布模型错、基础先验偏差、相机/曝光错、材质—照明非辨识、近场多次路径不足、Gaussian-to-mesh 泄漏。不能只展示成功图。若某类占测试场景比例超过预注册阈值 \(20\%\)，摘要需明确限制。

### 二维 sanity check（非三维结果）

曲面截面法线角设为

\[
\theta(x)=\theta_0+\arctan(kx).
\]

漫反射/轮廓项只固定平均法线 \(\theta_0\)。五个相机观测同一远场环境特征，反射角满足 \(r_i=2\theta(x_i)-v_i\)。真值 \(k=0.75\)、初值 \(k=-0.25\)，表面采样位置加入高斯扰动并运行 200 次。干净对应下，RTC 曲率绝对误差为 \(0.0027\pm0.0023\)，不可辨识基线为 1.0000；一个错误对应使未门控误差为 \(0.1127\pm0.0086\)，环权重降为 0.03 后为 \(0.0051\pm0.0034\)；无环境结构时门控启用率为 \(0\%\) 并保持初值。

这些数值只验证脚本构造与解析预期一致。脚本使用解析同源关系和人为错误权重，没有图像描述子、3DGS、真实 BRDF 或真实噪声，不能用来声称三维方法有效或优于任何基线。

## Limitations

1. **对应可能不存在。** 均匀环境、粗糙反射、饱和、遮挡和低分辨率会消除可追踪特征；RTC 只能关闭，不能创造信息。
2. **经典先例强。** 反射流与稀疏反射对应已经利用反射恢复形状 [R10,R11]。若实验只证明“对应损失接入 3DGS 有用”，贡献可能不足。
3. **点方向近似有限。** GGX 反射是方向分布而非单射线；中心方向损失在高粗糙度下有偏。
4. **近场路径不完整。** 同一首交点不能描述多次互反射、遮挡变化和非局部路径 [R6,R23]。
5. **门控有代价。** 局部 Jacobian、谱分解和反射 ray tracing 增加时间/显存；若 hard filtering 相当，复杂门控不成立。
6. **外部先验混杂。** 深度/法线基础模型可能贡献主要几何收益，必须做固定先验与无先验消融。
7. **材质—照明非辨识。** 规范固定只选取等价类代表，不保证 \(k_d,\rho,F_0\) 是唯一真实参数。
8. **曝光模型不完备。** LDR 饱和、局部 tone mapping、自动白平衡和 rolling shutter 可能违反图像形成。
9. **Gaussian-to-mesh 泄漏。** 隐藏 Gaussians、深度排序与连续表面不同；bake closure 可能只在训练视图过拟合。
10. **任务边界有限。** 当前不处理动态、时变照明、透明、折射、次表面散射和薄膜干涉。
11. **数据偏差。** 现有光泽数据常为物体中心、干净背景和有限材质，不代表复杂大场景。
12. **证据有限。** 只有文献、公式和二维 sanity check；所有真实/三维性能与资源消耗均为 TBD—requires experiment。

## References

以下键均可在 project/literature/verified_references.bib 中逐项追溯。

1. **[R1]** Dor Verbin, Peter Hedman, Ben Mildenhall et al. “Ref-NeRF: Structured View-Dependent Appearance for Neural Radiance Fields.” CVPR, 2022. DOI [10.1109/CVPR52688.2022.00541](https://doi.org/10.1109/CVPR52688.2022.00541); [arXiv:2112.03907](https://arxiv.org/abs/2112.03907). BibTeX key: p001_ref_nerf_structured_view_dependent_appearance.
2. **[R2]** Dor Verbin, Pratul P. Srinivasan, Peter Hedman et al. “NeRF-Casting: Improved View-Dependent Appearance with Consistent Reflections.” ACM SIGGRAPH Asia Conference Papers, 2024. DOI [10.1145/3680528.3687585](https://doi.org/10.1145/3680528.3687585); [arXiv:2405.14871](https://arxiv.org/abs/2405.14871). BibTeX key: p027_nerf_casting_improved_view_dependent_appearan.
3. **[R3]** Yingwenqi Jiang, Jiadong Tu, Yuan Liu et al. “GaussianShader: 3D Gaussian Splatting with Shading Functions for Reflective Surfaces.” CVPR, 2024. DOI [10.1109/CVPR52733.2024.00509](https://doi.org/10.1109/CVPR52733.2024.00509); [arXiv:2311.17977](https://arxiv.org/abs/2311.17977). BibTeX key: p006_gaussianshader_3d_gaussian_splatting_with_sha.
4. **[R4]** Jian Gao, Chun Gu, Youtian Lin et al. “Relightable 3D Gaussians: Realistic Point Cloud Relighting with BRDF Decomposition and Ray Tracing.” ECCV/LNCS, 2024. DOI [10.1007/978-3-031-72995-9_5](https://doi.org/10.1007/978-3-031-72995-9_5); [arXiv:2311.16043](https://arxiv.org/abs/2311.16043). BibTeX key: p008_relightable_3d_gaussians_realistic_point_clou.
5. **[R5]** Zhihao Liang, Qi Zhang, Ying Feng, Ying Shan & Kui Jia. “GS-IR: 3D Gaussian Splatting for Inverse Rendering.” CVPR, 2024. DOI [10.1109/CVPR52733.2024.02045](https://doi.org/10.1109/CVPR52733.2024.02045); [arXiv:2311.16473](https://arxiv.org/abs/2311.16473). BibTeX key: p044_gs_ir_3d_gaussian_splatting_for_inverse_rende.
6. **[R6]** Chun Gu, Xiaofei Wei, Zixuan Zeng, Yuxuan Yao & Li Zhang. “IRGS: Inter-Reflective Gaussian Splatting with 2D Gaussian Ray Tracing.” CVPR, 2025. DOI [10.1109/CVPR52734.2025.01022](https://doi.org/10.1109/CVPR52734.2025.01022); [arXiv:2412.15867](https://arxiv.org/abs/2412.15867). BibTeX key: p024_irgs_inter_reflective_gaussian_splatting_with.
7. **[R7]** Hanxiao Sun, Yupeng Gao, Jin Xie, Jian Yang & Beibei Wang. “SVG-IR: Spatially-Varying Gaussian Splatting for Inverse Rendering.” CVPR, 2025. DOI [10.1109/CVPR52734.2025.01505](https://doi.org/10.1109/CVPR52734.2025.01505); [arXiv:2504.06815](https://arxiv.org/abs/2504.06815). BibTeX key: p052_svg_ir_spatially_varying_gaussian_splatting_f.
8. **[R8]** Wenhang Ge, Tao Hu, Haoyu Zhao, Shu Liu & Ying-Cong Chen. “Ref-NeuS: Ambiguity-Reduced Neural Implicit Surface Learning for Multi-View Reconstruction with Reflection.” ICCV, 2023. DOI [10.1109/ICCV51070.2023.00392](https://doi.org/10.1109/ICCV51070.2023.00392); [arXiv:2303.10840](https://arxiv.org/abs/2303.10840). BibTeX key: p019_ref_neus_ambiguity_reduced_neural_implicit_su.
9. **[R9]** Ningjing Fan & Yiqun Wang. “SSR-GS: Separating Specular Reflection in Gaussian Splatting for Glossy Surface Reconstruction.” arXiv preprint, 2026. [arXiv:2603.05152](https://arxiv.org/abs/2603.05152). BibTeX key: p057_ssr_gs_separating_specular_reflection_in_gaus.
10. **[R10]** Yair Adato, Yuriy Vasilyev, Todd Zickler & Ohad Ben-Shahar. “Shape from Specular Flow.” IEEE TPAMI 32(11), 2010, 2054–2070. DOI [10.1109/TPAMI.2010.126](https://doi.org/10.1109/TPAMI.2010.126). BibTeX key: p074_shape_from_specular_flow.
11. **[R11]** Aswin C. Sankaranarayanan, Ashok Veeraraghavan, Oncel Tuzel & Amit Agrawal. “Specular Surface Reconstruction from Sparse Reflection Correspondences.” CVPR, 2010. DOI [10.1109/CVPR.2010.5539826](https://doi.org/10.1109/CVPR.2010.5539826). BibTeX key: p075_specular_surface_reconstruction_from_sparse_reflection_correspondences.
12. **[R12]** Bernhard Kerbl, Georgios Kopanas, Thomas Leimkühler & George Drettakis. “3D Gaussian Splatting for Real-Time Radiance Field Rendering.” ACM TOG, 2023. DOI [10.1145/3592433](https://doi.org/10.1145/3592433). BibTeX key: p063_3d_gaussian_splatting_for_real_time_radiance.
13. **[R13]** Binbin Huang, Zehao Yu, Anpei Chen, Andreas Geiger & Shenghua Gao. “2D Gaussian Splatting for Geometrically Accurate Radiance Fields.” ACM SIGGRAPH Conference Papers, 2024. DOI [10.1145/3641519.3657428](https://doi.org/10.1145/3641519.3657428); [arXiv:2403.17888](https://arxiv.org/abs/2403.17888). BibTeX key: p042_2d_gaussian_splatting_for_geometrically_accur.
14. **[R14]** Danpeng Chen, Hai Li, Weicai Ye et al. “PGSR: Planar-Based Gaussian Splatting for Efficient and High-Fidelity Surface Reconstruction.” IEEE TVCG, 2024. DOI [10.1109/TVCG.2024.3494046](https://doi.org/10.1109/TVCG.2024.3494046); [arXiv:2406.06521](https://arxiv.org/abs/2406.06521). BibTeX key: p009_pgsr_planar_based_gaussian_splatting_for_effi.
15. **[R15]** Zehao Yu, Torsten Sattler & Andreas Geiger. “Gaussian Opacity Fields: Efficient Adaptive Surface Reconstruction in Unbounded Scenes.” ACM TOG, 2024. DOI [10.1145/3687937](https://doi.org/10.1145/3687937); [arXiv:2404.10772](https://arxiv.org/abs/2404.10772). BibTeX key: p010_gaussian_opacity_fields_efficient_adaptive_su.
16. **[R16]** X. R. Lyu, Yang-Tian Sun, Yi-Hua Huang et al. “3DGSR: Implicit Surface Reconstruction with 3D Gaussian Splatting.” ACM TOG, 2024. DOI [10.1145/3687952](https://doi.org/10.1145/3687952); [arXiv:2404.00409](https://arxiv.org/abs/2404.00409). BibTeX key: p023_3dgsr_implicit_surface_reconstruction_with_3d.
17. **[R17]** Mulin Yu, Tao Lu, Linning Xu, Lihan Jiang, Yuanbo Xiangli & Bo Dai. “GSDF: 3DGS Meets SDF for Improved Rendering and Reconstruction.” arXiv preprint, 2024. DOI [10.48550/arXiv.2403.16964](https://doi.org/10.48550/arXiv.2403.16964); [arXiv:2403.16964](https://arxiv.org/abs/2403.16964). BibTeX key: p028_gsdf_3dgs_meets_sdf_for_improved_rendering_an.
18. **[R18]** Hanlin Chen, Chen Li, Yunsong Wang & Gim Hee Lee. “NeuSG: Neural Implicit Surface Reconstruction with 3D Gaussian Splatting Guidance.” arXiv preprint, 2023. DOI [10.48550/arXiv.2312.00846](https://doi.org/10.48550/arXiv.2312.00846); [arXiv:2312.00846](https://arxiv.org/abs/2312.00846). BibTeX key: p041_neusg_neural_implicit_surface_reconstruction.
19. **[R19]** Zihui Gao, Jia-Wang Bian, Guosheng Lin, H. S. Chen & Chunhua Shen. “SurfaceSplat: Connecting Surface Reconstruction and Gaussian Splatting.” ICCV, 2025. DOI [10.1109/ICCV51701.2025.02649](https://doi.org/10.1109/ICCV51701.2025.02649); [arXiv:2507.15602](https://arxiv.org/abs/2507.15602). BibTeX key: p036_surfacesplat_connecting_surface_reconstructio.
20. **[R20]** Yuan Liu, Peng Wang, Cheng Lin et al. “NeRO: Neural Geometry and BRDF Reconstruction of Reflective Objects from Multiview Images.” ACM TOG, 2023. DOI [10.1145/3592134](https://doi.org/10.1145/3592134); [arXiv:2305.17398](https://arxiv.org/abs/2305.17398). BibTeX key: p007_nero_neural_geometry_and_brdf_reconstruction.
21. **[R21]** Yue Fan, N. Fan, Ivan Skorokhodov et al. “Factored-NeuS: Reconstructing Surfaces, Illumination, and Materials of Possibly Glossy Objects.” CVPR, 2025. DOI [10.1109/CVPR52734.2025.01986](https://doi.org/10.1109/CVPR52734.2025.01986); [arXiv:2305.17929](https://arxiv.org/abs/2305.17929). BibTeX key: p030_factored_neus_reconstructing_surfaces_illumin.
22. **[R22]** Yao Yao, Jingyang Zhang, Jingbo Liu et al. “NeILF: Neural Incident Light Field for Physically-based Material Estimation.” ECCV/LNCS, 2022. DOI [10.1007/978-3-031-19821-2_40](https://doi.org/10.1007/978-3-031-19821-2_40); [arXiv:2203.07182](https://arxiv.org/abs/2203.07182). BibTeX key: p014_neilf_neural_incident_light_field_for_physica.
23. **[R23]** Jingyang Zhang, Yao Yao, Shiwei Li et al. “NeILF++: Inter-Reflectable Light Fields for Geometry and Material Estimation.” ICCV, 2023. DOI [10.1109/ICCV51070.2023.00333](https://doi.org/10.1109/ICCV51070.2023.00333); [arXiv:2303.17147](https://arxiv.org/abs/2303.17147). BibTeX key: p021_neilf_inter_reflectable_light_fields_for_geom.

**作者侧状态**：候选稿，待独立正式审稿；当前仅完成文献、公式与二维 sanity check，尚无三维真实实验。任何“改善”“优于”或“可交付”结论都必须等待 E1–E4。
