# 规范感知的远场反射对应为 Gaussian 表面重建提供条件性几何证据

## Abstract

光泽反射破坏了多视图表面重建所依赖的颜色恒常性，但完全丢弃反射辐射也会移除与表面朝向和曲率有关的潜在线索。本文提出一个范围严格受限的候选方法，用于已标定的静态多视图：首先从冻结的图像观测中提出反射传输对应（reflection-transport correspondence, RTC），仅保留构成互惠三视图反射身份环的候选；随后，仅当同一球面流形残差具有充分的无规范局部信息时，才允许这些对应产生几何梯度。核心包含两个可证伪主张。其一，观测锚定的软反射身份环能够在不使用当前渲染器或几何残差生成自身监督的条件下，产生非平凡且可校准的远场对应。其二，基于二分量 \(S^2\) 残差的未阻尼 Gauss–Newton 谱能够拒绝不足以约束表面导出的位置—法线—曲率参数块的配置。全容量外观拟合只读取停止梯度的几何快照；近场传输、网格提取、UV 映射和材质烘焙均不属于核心主张。测试先行的实现审计显示，解析 Jacobian、前向模式自动微分 Jacobian 与有限差分 Jacobian 一致；双观测配置具有四维零空间；独立法线可以拟合 RTC，却不能修复错误表面位置。这些结果仅确立数学与实现的一致性。本文尚无物体级 Gaussian 重建、真实图像优势、PBR 准确性或可扩展性结果；只有当预注册的 oracle 曲面块、自动反射环和物体级 go/no-go 实验全部通过时，候选论文才成立。

## Introduction

Gaussian Splatting 使辐射场渲染获得了高效且显式的表示，平面 Gaussian 和表面对齐变体进一步改善了几何提取 [1–3]。反射物体仍然困难，因为高光不会随相机运动而固定在同一表面点上。光度优化器可能通过移动基元、改变不透明度、旋转自由法线，或将差异交给高容量视角相关外观模型来降低损失。近期方法已利用着色器、几何先验、延迟渲染、光线追踪、符号距离耦合和深度校正处理反射 Gaussian 重建 [4–7,10–19]。这些工作已经覆盖外观分解和反射区域几何的主要技术路线，因此，仅增加 PBR、网格或另一套反射渲染器不足以构成新贡献。

反射本身并非没有几何信息。镜面流形状恢复理论将反射运动与表面微分形状联系起来，稀疏反射对应也能在受控假设下恢复镜面曲面 [8,9]。本文讨论的问题更窄：静态、已标定的多视图 Gaussian 表面能否把预测的反射身份用作正向几何证据，同时禁止当前几何和外观模型制造该证据？这要求同时解决两个不同问题。其一，对应发现必须锚定于观测，而不能锚定于当前渲染结果。其二，所得约束必须对耦合表面具有可测的一阶信息，而不能仅由独立法线解释高光。

据此，候选贡献被限制为两个主张的联合。**CL1** 是仅依赖观测的软反射身份环：描述子来自原始图像或冻结的外部特征提取器，互惠 top-\(k\) 边在三个视图间按代数关系闭合，候选图在几何更新期间保持冻结。**CL2** 是规范感知的信息门：优化残差是 \(S^2\) 上真实的二分量对数映射残差；稳健权重、Jacobian 和未阻尼信息矩阵均对应同一残差；一个二维公共环境方向扰动通过显式投影移除；门控只作用于由位置—曲率表面参数化导出的法线。受控梯度路由是解释 CL1 与 CL2 所必需的因果控制，但不被声明为独立创新。

本轮修订有意删除先前的系统广度。核心仅讨论远场和单次反射。近场 BVH 命中、可学习传输残差与远近场混合均属于未来假设。网格、逐角 UV、材质图和渲染器闭合仅作为事后审计，不计入贡献。最小实现测试检查方程维度、三类 Jacobian 的一致性、非循环接口、渲染器全路径停止梯度，以及六参数三维 Monge 曲面块；这些测试不支持两项科学主张。因此，实验设计严格分阶段进行：先检查合法残差与谱，再检查 oracle 三维曲面块、自动反射环的精确率—召回率—覆盖率、物体级几何，最后才允许进行可选 PBR 审计。任一阶段失败均终止后续阶段。

## Related Work

### Gaussian 表面与反射外观

3D Gaussian Splatting 建立了高效的显式辐射基元 [1]；2DGS 和 PGSR 将表示推进到定向表面元素和平面一致性 [2,3]。Ref-NeRF 围绕反射方向组织视角相关外观，GaussianShader 则将着色函数与法线处理置于 Gaussian 渲染内部 [4,5]。Ref-NeuS 和 SSR-GS 采用另一策略，通过减少歧义或分离反射来降低反射对几何的损害 [6,7]。这些工作决定了本文的两个必要控制：正向 RTC 证据必须优于更简单的反射降权；视角相关容量不得创建用于监督几何的对应。

### 反射作为几何信息

Adato 等从镜面流推导了非线性形状约束 [8]。Sankaranarayanan 等利用稀疏反射对应重建镜面曲面 [9]。因此，“反射包含形状信息”和“反射对应可以恢复曲面”都不是本文的新颖性。候选差异仅在操作层面：从静态图像观测预测含噪离散对应，以冻结的三视图环验证其组合一致性，并且仅在同一残差具有充分无规范局部信息时才允许其更新与 Gaussian 兼容的表面。该联合是否有用仍未获得实验支持。

### 直接近邻与公式级差异

最接近的现代方法几乎占据了所有外围模块。下表只说明其作用和与 CL1+CL2 的边界，不把其论文中报告的性能作为本文证据。

| 方法 | 表示与监督 | 优化变量或几何梯度 | 输出 | 与 CL1+CL2 的差异 |
|---|---|---|---|---|
| GS-2DGS [10] | 2DGS、基础模型深度/法线先验与 PBR | 几何、材质和环境接收先验或光度梯度 | 反射表面/网格、材质、环境 | 正向几何信息来自基础先验，而非仅观测的反射身份环或同残差谱 |
| GlossyGS [11] | 显式—隐式混合 3DGS、材质先验、微表面分区与法线预滤波 | 联合几何/材质逆渲染 | 光泽几何与材质 | 无互惠三视图反射身份，也无 \(B^\top\log_q(r)\) 门控 |
| GeoSplatting [12] | 可优化网格引导 GS、网格法线与 BVH 光传输 | 可微网格/GS/BRDF/环境优化 | 显式网格、BRDF、环境 | 已建立网格引导的 GS-PBR 与 BVH；无观测锚定 RTC 谱 |
| Ref-Gaussian [13] | 2DGS、延迟 split-sum PBR、网格可见性与 Gaussian 互反射 | 材质感知法线传播与渲染梯度 | 反射几何、材质、重光照 | 无冻结反射身份图或规范投影的局部信息门 |
| Discretized-SDF GS [14] | 每个 Gaussian 的 SDF 样本、SDF 到不透明度映射与投影一致性 | GS/SDF/材质/光照 | 可重光照表面表示 | 已建立 GS–SDF 耦合；不使用反射对应 |
| Unbiased Depth [15] | 2D surfel、深度收敛与校正表面深度 | 通过深度连续性/校正更新几何 | 更完整的光泽区域表面 | 是高光凹坑的直接简单基线；无反射方向约束 |
| Spec-Gloss Surfels [16] | 2D surfel、specular-glossiness BRDF、延迟着色与先验 | 几何/材质/环境；附加 BVH 间接光 | 几何、材质与重光照 | 无仅观测反射环或同残差谱 |
| DeferredGS [17] | Gaussian G-buffer 与延迟着色，解耦几何/材质/光照 | 几何与分解变量 | 可编辑、可重光照 Gaussian | 延迟分解已属先验工作；无 RTC 身份环/信息门 |
| Deferred Reflection [18] | 3DGS G-buffer 与逐像素延迟反射 | 反射梯度传播到法线估计 | 反射新视图渲染器 | 是直接反射梯度先例，但无跨视图身份环或无规范门；正确 arXiv 为 `2404.18454` |
| MaterialRefGS [19] | 2DGS 物理缓冲、多视图材质图扭曲与环境光线追踪 | 通过当前深度/法线扭曲更新几何/材质/光照 | 反射几何与材质 | 多视图一致性作用于依赖当前几何的材质图，不是冻结原始图像的反射身份 |

GS-IR、Relightable 3D Gaussians、IRGS、NeRO 和 Factored-NeuS 进一步建立了材质—光照分解、光线追踪、间接光照与分阶段优化 [20–24]。本文不把 PBR、SDF、网格、UV、BVH、延迟着色、法线传播或高反射几何修复声明为贡献。若 CL1+CL2 在受控容量下不能优于观测过滤、稳健损失和直接几何基线，新颖性即不成立。

扩展碰撞审计还覆盖 GlossGau、RAGS、GIP-GS、GOGS、RGS-DR、MaterialClusterGS 和 GS-ID [25–31]。这些工作分别建立了各向异性光泽瓣、粗糙度条件几何混合、光泽先验区域门控、surfel Monte Carlo 传输、延迟残差着色、共享材质调色板和自适应局部光照分解。因此，粗糙度/不透明度门控、区域掩码、外观容量约束和延迟残差都只能作为控制或先验工作，不能改名为 CL1 或 CL2。

## Preliminaries

### 已标定视图、局部表面与反射

对视图 \(v\)，标定参数 \(K_v,[R_v\mid t_v]\) 将图像像素映射到相机射线。核心假设几何静态、相机已标定、照明为远场并且只有一次反射。局部图中的几何由表面参数向量 \(\theta_g\) 拥有，而不是由独立法线拥有。最小曲面块为

\[
z(u,v)=z_0+au+bv+\frac12 k_{uu}u^2+k_{uv}uv+\frac12 k_{vv}v^2,
\qquad
X(u,v)=[u,v,z(u,v)]^\top .
\]

表面法线由同一参数导出：

\[
n(u,v)=
\frac{[-\partial_u z,-\partial_v z,1]^\top}
{\|[-\partial_u z,-\partial_v z,1]\|_2}.
\]

若相机中心为 \(c_i\)，则观察方向与反射方向分别为

\[
v_i=\frac{c_i-X_i}{\|c_i-X_i\|_2},
\qquad
r_i(\theta_g)=2(n_i^\top v_i)n_i-v_i\in S^2.
\]

物体级实现可以采用覆盖 2DGS/PGSR 表面的局部二次图，或采用法线由梯度给出的隐式表面；RTC Jacobian 不得包含自由优化的法线块。

### 观测描述子与身份组

在冻结的图像反射掩码内，每个像素或关键点具有描述子 \(d_i^v\in\mathbb R^{D_f}\)。描述子来自原始 RGB 或冻结的外部提取器，并对几何、材质、光照及全部渲染器参数停止梯度。反射身份组 \(g\) 是一个三视图闭环，其成员被假设观察到同一远场环境特征。真实身份只用于合成评估，不参与优化。

### 球面对数映射与切空间坐标

对于停止梯度的组坐标锚 \(q_g\in S^2\)，确定性选择正交切空间基 \(B_g\in\mathbb R^{3\times2}\)。在一次候选图刷新间隔内，\(q_g\) 与 \(B_g\) 均保持冻结。对数映射为

\[
\log_{q_g}(r)=\frac{\alpha}{\sin\alpha}(r-\cos\alpha\,q_g),
\qquad
\alpha=\arccos(q_g^\top r).
\]

坐标锚只定义局部坐标；后续投影会移除公共切空间平移。因此，该组约束在一阶上等价于成对方向相等，而不是由已知环境方向监督。对跖点和过度离散的组被确定性拒绝。

## Method

### 核心输入、输出与范围

核心输入是已标定 RGB 图像、冻结的前景/反射掩码和冻结的图像描述子。核心输出是候选表面及审计日志，后者记录候选环、接受覆盖率、稳健权重、投影 Jacobian、谱与 fallback 原因。材质和光照可在停止梯度的几何快照上拟合，用于渲染比较，但它们不是 CL1 或 CL2 的输出。近场传输与资产制作均不是核心输出。

### CL1：仅依赖观测的互惠闭环

对视图 \(a,b\)，归一化描述子的余弦相似度为 \(s_{ij}^{ab}=\langle\bar d_i^a,\bar d_j^b\rangle\)。边 \(i\leftrightarrow j\) 仅在以下条件同时满足时保留：双方互为 top-\(k\) 候选；\(s_{ij}^{ab}\ge\tau_s\)；两个端点的 top-\(1\)/top-\(2\) 分数间隔均不低于 \(\tau_m\)。三个视图形成闭环当且仅当

\[
(i,j)\in G^{01},\qquad
(j,k)\in G^{12},\qquad
(k,i)\in G^{20}.
\]

原始环分数为 \(c_g=(s_{ij}^{01}s_{jk}^{12}s_{ki}^{20})^{1/3}\)。只在合成训练划分上学习的校准函数将 \(c_g\) 映射为冻结概率 \(p_g\)。候选图仅在 \(t\bmod K=0\) 时刷新，并在随后 \(K\) 个几何步骤中保持不变。当前渲染、当前几何、外观残差和 RTC 残差均不得进入边选择与校准。

### 远场二分量 RTC 残差

在候选图刷新时，将组内当前反射方向的停止梯度归一化均值或 medoid 记为 \(q_g\)，仅用作坐标锚。每个观测产生

\[
e_{gi}(\theta_g)=B_g^\top\log_{q_g}(r_{gi}(\theta_g))\in\mathbb R^2.
\]

对 \(N_g\) 个观测，堆叠得到 \(e_g\in\mathbb R^{2N_g}\)。该残差替代旧标量 \(1-r_a^\top r_b\)；后者在正确匹配处为二阶量，缺少切空间一阶信息。Cauchy 稳健损失作用于二分量块的平方范数 \(s_{gi}=\|e_{gi}\|_2^2\)：

\[
\rho(s)=c_\rho^2\log(1+s/c_\rho^2),
\qquad
w_{gi}^{\rm rob}=\frac{1}{1+s_{gi}/c_\rho^2}.
\]

固定观测置信度与稳健因子组合为 \(w_{gi}=p_gw_{gi}^{\rm rob}\)，并在权重矩阵 \(W_g\) 的两个坐标上重复。

### CL2：显式规范移除与未阻尼信息

未知的公共环境方向引入二维扰动。本文使用

\[
P_g=\left(I_{N_g}-\frac{1}{N_g}\mathbf1\mathbf1^\top\right)\otimes I_2,
\qquad
\tilde e_g=P_ge_g,
\qquad
J_g=\frac{\partial\tilde e_g}{\partial\theta_g}
\]

显式移除该扰动。对数映射的解析导数为

\[
\frac{\partial\log_q(r)}{\partial r}
=A(I-qq^\top)+(r-cq)
\left[-\frac{1}{1-c^2}+\frac{\alpha c}{(1-c^2)^{3/2}}\right]q^\top,
\]

其中 \(c=q^\top r\)，\(A=\alpha/\sqrt{1-c^2}\)。该导数继续通过反射公式和表面导出法线应用链式法则。为消除对角单位依赖，定义

\[
S_{jj}=\frac{1}{\max(\|J_{:j}\|_2,\epsilon_s)},
\qquad
J_n=J_gS,
\qquad
H_{0g}=J_n^\top W_gJ_n.
\]

\(H_{0g}\) 在不加入 Levenberg 阻尼的条件下计算。设其数值秩为 \(r_g\)，超过预注册容差的最小正特征值为 \(\lambda_{\min}^+\)，条件数为 \(\kappa_g=\lambda_{\max}/\lambda_{\min}^+\)。只有当闭环校准、覆盖率、秩、最小信息和条件数阈值全部通过时，RTC 才被启用；否则其权重严格为零，优化继续使用表面项和低反射项。接受更新后可以使用阻尼求解步长，但阻尼不得参与门控定义。

### 表面耦合与法线吸收控制

RTC 只作用于 \(\theta_g=[z_0,a,b,k_{uu},k_{uv},k_{vv}]^\top\) 或等价的表面所有参数块。Gaussian 切框在表面更新后由该表面导出。自由的逐 Gaussian 法线不属于 \(J_g\)，也不得接收 RTC 梯度。强制控制实验固定一个错误表面，并为每个观测独立拟合法线。由于 \(n_i\propto v_i+q\) 可以使所有反射方向都等于 \(q\)，该控制中的低 RTC 残差只说明法线吸收，不说明几何恢复。

### 渲染器全路径梯度路由

两个渲染分支承担不同因果作用：

\[
\hat I^{\rm low}=R_{\rm low}(\theta_g,\theta_d),
\]

\[
\hat I^{\rm full}=R_{\rm full}
\left(\operatorname{sg}[\theta_g],\theta_m,\theta_l,
\epsilon_\psi(\operatorname{sg}[\theta_g],v)\right).
\]

低反射分支可以更新几何。完整渲染器的投影、不透明度、可见性和合成都读取同一份停止梯度几何快照，并且只更新材质、光照和外观残差参数。几何只接收低反射光度、表面/可积性和已通过门控的 RTC 损失。候选图刷新与可见性掩码均停止梯度。网格提取、逐角 UV 和 kNN 烘焙均为事后操作，不接收训练梯度。

### 优化时序与确定性失败处理

1. 使用非反射光度与表面正则初始化表面或 2DGS 主干。
2. 提取冻结的原始图像描述子并构建候选图。
3. 在 \(K\) 个步骤内冻结图、校准置信度、坐标锚与切空间基。
4. 构造球面残差、Cauchy 权重、规范投影与局部表面 Jacobian。
5. 评估未阻尼、列均衡的信息谱。
6. 若门控通过，则将 RTC 加入表面更新；否则执行 `skip_rtc_keep_surface_terms`。
7. 在停止梯度的几何快照上拟合完整外观。
8. 仅在预定边界刷新候选图。

对跖点、缺失闭环、常量描述子、秩不足、最小信息不足、病态条件数和特征分解错误共用同一确定性 fallback。方法不使用随机重试，也不通过阻尼制造满秩。

### 不确定性与事后资产审计

对于具有真实观测目标的标量残差，令 \(s=\log\sigma^2\)，则异方差 Gaussian 负对数似然为

\[
\mathcal L_{\rm het}
=\frac12e^{-s}(y-\mu)^2+\frac12s.
\]

该式不与 \(L_1\) 残差混写。对 \(K_s\) 次不同初始化，

\[
V_{\rm epi}=\frac{1}{K_s-1}\sum_k(A_k-\bar A)^2
\]

仅作为 epistemic dispersion 报告，而不作为 aleatoric target。UV 必须逐角表示为 \(U\in[0,1]^{3F\times2}\)，或在接缝处显式复制顶点。Gaussian 渲染与网格重渲染的一致只能证明表示闭合；材质正确性需要保留的 BRDF/光照真值和跨渲染器测试。任何资产损失都不得更新核心几何。

### 原型复杂度

对于含 \(N\) 个观测、\(E\) 条候选边和 \(d\) 个表面参数的局部组，当前中心差分原型以 \(O((2d+1)N)\) 构造 \(J\)，以显式 \(O(N^2)\) 中心化矩阵完成规范投影，并以 \(O(d^3)\) 分解 \(H_0\)。在 \(N=8\)、概念完整图 \(E=28\)、\(d=6\) 的 CPU 原型上，\(J\) 的平均构造时间为 \(5.17\,\mathrm{ms}\)，谱分解平均时间为 \(0.089\,\mathrm{ms}\)；残差、\(J\)、投影矩阵与 \(H\) 的 NumPy 数组工作集为 \(3232\) bytes。上述数值只是局部机制计时，不是渲染器或 GPU 可扩展性证据。生产实现需要解析或前向模式自动微分链、无矩阵 \(O(N)\) 中心化、近似最近邻候选搜索和邻接表连接，并重新报告 wall-clock 与内存。

## Experimental Design

本节所有实验均为预注册但尚未执行的设计。前述实现审计不计为物体级结果。

### Gate G0：合法残差与信息谱

解析、前向模式自动微分与有限差分 Jacobian 必须针对完全相同的残差达成一致。接受条件包括：解析—自动微分最大绝对误差低于 \(10^{-8}\)；解析—有限差分相对误差低于 \(10^{-5}\)；二分量维度正确；公共切空间规范被精确移除；对跖点、常量环境、平面与单基线配置均确定性关闭；优化器阻尼不改变门控所报告的信息谱。

### Gate G1：oracle 三维几何

使用两到三个带已知相机、表面、法线、曲率和远场反射身份的路径追踪物体族。首先使用 oracle 对应隔离约束本身的有效性。对照包括：移除反射像素、连续反射降权、硬身份过滤、仅稳健损失、无门控向量 RTC、带门控向量 RTC、独立法线 RTC、仅位置 RTC，以及表面耦合 RTC。主要指标是反射区域对称 Chamfer-\(L_1\) 和表面位置 RMSE；曲率与法线误差为次要指标。通过条件为：相对于同主干最佳非 RTC 控制，主要几何误差至少降低 \(10\%\)，且配对场景 bootstrap \(95\%\) 置信区间排除零。非反射几何的相对非劣界为 \(+2\%\)，其置信区间上界不得越过该界。若 oracle RTC 只改变法线，或独立法线控制取得与耦合表面相同的几何结果，则 CL2 失败。

### Gate G2：自动反射身份

使用含逐像素反射身份、物体身份、环境特征身份、饱和、遮挡和反射瓣贡献真值的保留合成场景。扫描环境熵、重复/常量环境、粗糙度、曝光、基线和跨物体反射。报告完整 PR 曲线、precision、recall、accepted coverage、ECE 和 Brier score，并给出场景级 bootstrap 区间。在低粗糙度、未饱和的有利样本上，预注册下置信界分别为 precision \(0.90\)、recall \(0.50\) 和 accepted coverage \(0.20\)；ECE 上置信界为 \(0.10\)。常量环境应关闭 RTC，而不能制造边。高置信接受跨物体或错误几何但外观自洽的闭环是 kill condition。通过几乎不接受任何候选获得高 precision 的模型因 coverage 不足而失败。

### Gate G3：物体级 E2/E3

仅在 G0–G2 通过后，才将方法集成到固定的 2DGS 或 PGSR 主干。同主干控制共享初始化、掩码、描述子预算、渲染容量、优化步数和 wall-clock。直接公开基线包括 GS-2DGS、GlossyGS、GeoSplatting、Ref-Gaussian、Discretized-SDF GS、Unbiased Depth、Spec-Gloss Surfels、DeferredGS、Deferred Reflection 和 MaterialRefGS [10–19]，另包括 Ref-NeuS/SSR-GS 风格的反射降权 [6,7]。RAGS 与 GIP-GS [26,27] 在实现和监督兼容时作为附加高优先级反射几何基线；在能够忠实复现时，也将其粗糙度条件混合与区域差异优化实现为同主干控制。不能在兼容数据或监督下运行的方法必须报告具体不兼容项，不得静默省略。

E2 在完整物体上重复 G1 的效果量与非劣要求。E3 检查门控能否预测几何收益：报告预注册谱统计与区域几何增益之间的 Spearman 相关、通过概率校准、误差注入曲线，以及信息门与硬过滤的比较。最低诊断条件为相关系数的场景 bootstrap 下置信界高于 \(0.30\)。所有同主干比较使用配对随机种子，随机种子作为区组因子；均值必须伴随效果量与 \(95\%\) 区间，并在每个指标族内使用 Holm 校正。若更简单的硬阈值或降权控制在预注册界内非劣，则谱门不被支持为贡献。

### Gate G4：可选 PBR 与资产审计

只有在几何 G3 通过后才允许进行 PBR。比较对象包括 GS-IR、R3DG、IRGS、NeRO、Factored-NeuS 和直接反射 GS 方法 [13,16–24]。分别报告表示闭合、新光照重光照、材质真值误差、环境误差、逐角接缝/切线/mipmap 缺陷与跨渲染器可移植性。多随机种子离散度只表示 epistemic dispersion。任何闭合指标均不解释为物理正确性，G4 也不能挽救失败的 CL1 或 CL2。

### 论文否决条件

出现下列任一情况即判定 no-go：自动闭环在有利数据上不能同时达到 precision 与 coverage；oracle 向量 RTC 不能改善表面位置；自由法线解释了相同增益；未阻尼谱不能区分预注册退化或预测几何收益；更简单的同主干过滤器非劣；或计算/内存审计表明局部门无法按预注册周期刷新。近场和资产实验不得用于补偿这些失败。

## Limitations

第一，CL1 尚无真实描述子证据。最小检测器在 one-hot 身份上成功，能拒绝常量/重复描述子，但在刻意构造的跨物体自洽闭环中只有 \(0.333\) precision，且 accepted coverage 为 \(1.0\)。这只是实现与反例审计，不是正向科学结果。

第二，三维 Monge 原型是局部且 oracle 的。非退化系统的 Jacobian 尺寸为 \(16\times6\)，规范移除后满秩；双观测系统的秩为 \(2\)，零空间维数为 \(4\)。这些结果不能证明全局表面可积性、图表过渡、Gaussian 光栅化行为或物体级几何提升。

第三，方法假设远场、单次、足够尖锐的反射和已标定静态相机。常量或重复环境、宽反射瓣、饱和、遮挡与跨物体反射会消除身份信息或制造错误闭环。近场命中点、多次散射和可训练传输残差均超出范围。

第四，列均衡只提供对一致对角重参数化的数值一致性，而不保证对任意非线性坐标变换不变。谱阈值必须在训练或 oracle 场景上校准，并在保留测试中固定。高条件数可能来自弱几何、差坐标或错误描述子分组；信息门只能决定是否跳过 RTC，不能解释信号为何弱。

第五，渲染器全路径停止梯度只在标量 seam 上验证。集成真实 CUDA Gaussian 光栅器后，仍需对全部参数块、缓存与自定义 kernel 重做 hook 与有限差分检查。局部 CPU 计时也不能替代 GPU 峰值内存、描述子搜索、图连接和完整训练 wall-clock。

第六，网格、UV、材质、光照与不确定性只是支持性审计。逐角 UV 修复表示错误，正确 Gaussian NLL 修复概率表达错误，但二者都不能证明资产质量。表示闭合不是物理验证。本文不声明真实数据、重光照、运行时间、GPU 内存或标准渲染器结果。

最后，新颖性是条件性的。经典反射几何已建立广义思想 [8,9]，现代反射 Gaussian 方法覆盖了绝大多数外围组成 [10–31]。只有 CL1 与 CL2 的联合在可复现实验中显示优势时，候选差异才可能成立；任一主张失败都终止论文，而不能转向更宽泛的系统贡献。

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
11. Lai, S. *et al.* GlossyGS: Inverse Rendering of Glossy Objects with 3D Gaussian Splatting. *IEEE Transactions on Visualization and Computer Graphics* (2025). [doi:10.1109/TVCG.2025.3547063](https://doi.org/10.1109/TVCG.2025.3547063). BibTeX key: `p077_glossygs`.
12. Ye, K., Gao, C., Li, G., Chen, W. & Chen, B. GeoSplatting: Towards Geometry Guided Gaussian Splatting for Physically-based Inverse Rendering. *ICCV*, 28991–29000 (2025). [arXiv:2410.24204](https://arxiv.org/abs/2410.24204). BibTeX key: `p078_geosplatting`.
13. Yao, Y., Zeng, Z., Gu, C., Zhu, X. & Zhang, L. Reflective Gaussian Splatting. *ICLR* (2025). [OpenReview](https://openreview.net/forum?id=xPxHQHDH2u). BibTeX key: `p079_ref_gaussian`.
14. Zhu, Z.-L., Yang, J. & Wang, B. Gaussian Splatting with Discretized SDF for Relightable Assets. *ICCV*, 25155–25164 (2025). [arXiv:2507.15629](https://arxiv.org/abs/2507.15629). BibTeX key: `p080_discretized_sdf_gs`.
15. Yang, Y., Zhou, Y. & Huang, H. Introducing Unbiased Depth into 2D Gaussian Splatting for High-accuracy Surface Reconstruction. *Computer Graphics Forum* **44**(7) (2025). [doi:10.1111/cgf.70252](https://doi.org/10.1111/cgf.70252). BibTeX key: `p081_unbiased_depth_2dgs`.
16. Kouros, G., Wu, M. & Tuytelaars, T. Spec-Gloss Surfels and Normal-Diffuse Priors for Relightable Glossy Objects. *WACV*, 4417–4426 (2026). [arXiv:2510.02069](https://arxiv.org/abs/2510.02069). BibTeX key: `p082_spec_gloss_surfels`.
17. Wu, T., Sun, J.-M., Lai, Y.-K., Ma, Y., Kobbelt, L. & Gao, L. DeferredGS: Decoupled and Relightable Gaussian Splatting with Deferred Shading. *IEEE TPAMI* **47**, 6307–6319 (2025). [doi:10.1109/TPAMI.2025.3560933](https://doi.org/10.1109/TPAMI.2025.3560933). BibTeX key: `p083_deferredgs`.
18. Ye, K., Hou, Q. & Zhou, K. 3D Gaussian Splatting with Deferred Reflection. *ACM SIGGRAPH Conference Papers*, 1–10 (2024). [doi:10.1145/3641519.3657456](https://doi.org/10.1145/3641519.3657456); [arXiv:2404.18454](https://arxiv.org/abs/2404.18454). BibTeX key: `p084_deferred_reflection`.
19. Zhang, W., Tang, J., Zhang, W., Fang, Y., Liu, Y.-S. & Han, Z. MaterialRefGS: Reflective Gaussian Splatting with Multi-view Consistent Material Inference. *NeurIPS* (2025). [OpenReview](https://openreview.net/forum?id=I64ZLbUP6u). BibTeX key: `p085_materialrefgs`.
20. Liang, Z., Zhang, Q., Feng, Y., Shan, Y. & Jia, K. GS-IR: 3D Gaussian Splatting for Inverse Rendering. *CVPR* (2024). [doi:10.1109/CVPR52733.2024.02045](https://doi.org/10.1109/CVPR52733.2024.02045). BibTeX key: `p044_gs_ir_3d_gaussian_splatting_for_inverse_rende`.
21. Gao, J. *et al.* Relightable 3D Gaussians: Realistic Point Cloud Relighting with BRDF Decomposition and Ray Tracing. *ECCV* (2024). [doi:10.1007/978-3-031-72995-9_5](https://doi.org/10.1007/978-3-031-72995-9_5). BibTeX key: `p008_relightable_3d_gaussians_realistic_point_clou`.
22. Gu, C., Wei, X., Zeng, Z., Yao, Y. & Zhang, L. IRGS: Inter-Reflective Gaussian Splatting with 2D Gaussian Ray Tracing. *CVPR* (2025). [doi:10.1109/CVPR52734.2025.01022](https://doi.org/10.1109/CVPR52734.2025.01022). BibTeX key: `p024_irgs_inter_reflective_gaussian_splatting_with`.
23. Liu, Y. *et al.* NeRO: Neural Geometry and BRDF Reconstruction of Reflective Objects from Multiview Images. *ACM Transactions on Graphics* (2023). [doi:10.1145/3592134](https://doi.org/10.1145/3592134). BibTeX key: `p007_nero_neural_geometry_and_brdf_reconstruction`.
24. Fan, Y. *et al.* Factored-NeuS: Reconstructing Surfaces, Illumination, and Materials of Possibly Glossy Objects. *CVPR* (2025). [doi:10.1109/CVPR52734.2025.01986](https://doi.org/10.1109/CVPR52734.2025.01986). BibTeX key: `p030_factored_neus_reconstructing_surfaces_illumin`.
25. Du, B., Li, R. B., Du, C. & Nguyen, T. Q. GlossGau: Efficient Inverse Rendering for Glossy Surface with Anisotropic Spherical Gaussian. *CoRR* abs/2502.14129 (2025). [arXiv:2502.14129](https://arxiv.org/abs/2502.14129). BibTeX key: `p086_glossgau`.
26. Li, W., Li, Q., Sun, R. & Chen, L. RAGS: Roughness-aware Gaussian Splatting for Reflective Objects Surface Reconstruction. *Knowledge-Based Systems* **341**, 115855 (2026). [doi:10.1016/j.knosys.2026.115855](https://doi.org/10.1016/j.knosys.2026.115855). BibTeX key: `p087_rags`.
27. Ge, Y., Wei, G. & Wu, J. Decoupling Geometry and Appearance in Gaussian Splatting for Reflective Surface Reconstruction: A Glossy Image Prior-Guided Approach. *Neural Networks* **200**, 108653 (2026). [doi:10.1016/j.neunet.2026.108653](https://doi.org/10.1016/j.neunet.2026.108653). BibTeX key: `p088_gip_gs`.
28. Yang, X. & Wei, M. GOGS: High-Fidelity Geometry and Relighting for Glossy Objects via Gaussian Surfels. *CoRR* abs/2508.14563 (2025). [arXiv:2508.14563](https://arxiv.org/abs/2508.14563). BibTeX key: `p089_gogs`.
29. Kouros, G., Wu, M. & Tuytelaars, T. RGS-DR: Deferred Reflections and Residual Shading in 2D Gaussian Splatting. *CoRR* abs/2504.18468 (2025). [arXiv:2504.18468](https://arxiv.org/abs/2504.18468). BibTeX key: `p090_rgs_dr`.
30. Zhang, H. *et al.* MaterialClusterGS: Palette-Based Material Decomposition and Physically-Based Relighting with 2D Gaussian Splatting. *CoRR* abs/2606.09018 (2026). [arXiv:2606.09018](https://arxiv.org/abs/2606.09018). BibTeX key: `p091_materialclustergs`.
31. Du, K., Liang, Z., Shen, Y. & Wang, Z. GS-ID: Illumination Decomposition on Gaussian Splatting via Adaptive Light Aggregation and Diffusion-Guided Material Priors. *ICCV*, 26220–26229 (2025). [arXiv:2408.08524](https://arxiv.org/abs/2408.08524). BibTeX key: `p092_gs_id`.



