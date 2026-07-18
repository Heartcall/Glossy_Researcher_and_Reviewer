# 正式审稿意见逐点回复——Round 1

感谢审稿人指出上一稿无法仅靠措辞修复的数学、因果与证据缺陷。本轮将候选论文收缩为两个联合且可证伪的主张：**CL1**，即观测锚定的软反射身份环；**CL2**，即基于同一残差、显式规范投影和未阻尼信息谱的门控。梯度路由是必要的因果控制，而非新颖性主张。近场传输与 PBR 资产链均已移出核心。所有物体级、真实图像和 PBR 实验仍未执行；新增数值只作为测试先行的机制审计。

Reviewer Concern C1:

Author Response:

我们同意，原稿的新颖性范围过宽，无法通过直接近邻审计。修订稿不再把“利用反射恢复几何”、反射 Gaussian 重建、PBR、网格/SDF 耦合、几何—外观解耦、法线传播、梯度门控、UV 烘焙、延迟着色、光线追踪、粗糙度感知几何或材质容量控制列为贡献。经典镜面流和稀疏反射对应工作已经建立了从反射到形状的广义前提；现代 Gaussian 与神经逆渲染方法则覆盖了几乎全部外围系统模块。

修订后只保留 CL1 与 CL2 的联合。CL1 从原始图像或冻结外部特征中构建停止梯度的图，利用端点互惠 top-\(k\) 和分数间隔保留边，组合三视图反射身份环，并在几何更新期间冻结该图。CL2 针对优化所用的同一个二分量 \(S^2\) 残差，计算其投影 Jacobian 的未阻尼谱；在此之前显式移除二维公共环境规范，并对参数列进行均衡。任一主张失败均终止论文；PBR 或资产质量不能替代它们。

Revision:

我们新增了覆盖 N01–N24 的二十四项碰撞矩阵，并对审稿意见指定的十个主要直接近邻进行了公式级审计：GS-2DGS、GlossyGS、GeoSplatting、Ref-Gaussian、Gaussian Splatting with Discretized SDF、Introducing Unbiased Depth、Spec-Gloss Surfels、DeferredGS、3D Gaussian Splatting with Deferred Reflection 和 MaterialRefGS。七个先前缺失的碰撞项——GlossGau、RAGS、GIP-GS、GOGS、RGS-DR、MaterialClusterGS 和 GS-ID——已加入文献清单，并由两个公开记录或出版社端点核验。3D Gaussian Splatting with Deferred Reflection 的标识已更正为 arXiv `2404.18454` 与 DOI `10.1145/3641519.3657456`。

手稿现包含明确的合法主张账本与 kill condition。主要近邻按表示、监督、优化变量、几何梯度路径、输出和与 CL1+CL2 的公式级差异进行对照。实验设计强制包含同主干过滤/降权控制和直接公开基线；若某方法因数据或监督不兼容而不能运行，必须报告具体原因，不能从比较表中静默删除。

Location:

- 手稿：`Introduction`；`Related Work` 中“直接近邻与公式级差异”；`Experimental Design` 的 G3–G4；`Limitations`。
- 文献审计：`project/literature/direct_neighbor_audit_round_1.md` 与 `project/literature/collision_matrix_round_1.md`。
- 术语与主张：`project/researcher/terminology_ledger_round_1.md`。
- 元数据：`project/literature/paper_inventory.csv` 的 P076–P092；`project/literature/verified_references.bib`。

Evidence:

文献清单现含 \(92\) 个无重复题名的记录，其中 \(90\) 个为 verified，另有 \(2\) 个明确保留的 single-source 候选；证据层级为 \(28\) 篇 full-text、\(6\) 篇 partial 和 \(58\) 篇 metadata-only。最终 BibTeX 含全部 \(90\) 个 verified 记录。二十四项碰撞矩阵中的每一行均映射到清单 ID，并标注证据层级，避免把 metadata-only 记录描述为本地全文精读。直接近邻审计为每个主要近邻记录两个公开来源，并记录 Deferred Reflection 的标识纠错。

这些材料只证明新颖性边界审计可以复核，不证明 CL1+CL2 新颖或有效。因此，手稿仅使用条件性措辞，并预注册了“更简单控制非劣则否决”的规则。

Remaining Limitation:

若干 \(2025\)–\(2026\) 年近邻在本地证据集中只有预印本、正式摘要或出版社预览。RAGS 与 GIP-GS 有出版社 DOI 和落地页记录，但没有独立的本地全文分析。当前比较不能建立经验优势。只有 CL1+CL2 通过自动闭环、oracle 几何、同主干与直接基线测试，新颖性才可能成立。

Reviewer Concern C2:

Author Response:

我们同意，旧标量残差 \(1-r_a^\top r_b\) 在正确解附近为二阶量，不能支撑所声明的局部信息分析。修订稿改用 \(S^2\) 上真实的二坐标向量残差。优化、稳健权重、规范投影、Jacobian 构造与信息谱门均指向完全相同的残差；门控决策不使用阻尼矩阵。

Revision:

对冻结的远场方向锚 \(q\in S^2\)，在一次图刷新区间内冻结确定性切空间基 \(B(q)\in\mathbb R^{3\times2}\)，并定义

\[
e(q,r)=B(q)^\top\log_q(r)\in\mathbb R^2,
\qquad
\log_q(r)=\frac{\alpha}{\sin\alpha}(r-\cos\alpha\,q).
\]

坐标轴并列时选择最小索引，小角度使用连续极限，对跖输入确定性拒绝。Cauchy 代价作用于每个二维块，其权重为 \(w_i=(1+\|e_i\|^2/c_\rho^2)^{-1}\)，并在两个坐标上重复。对于 \(N\) 个观测，使用

\[
P=\left(I_N-\frac{1}{N}\mathbf1\mathbf1^\top\right)\otimes I_2
\]

移除公共二维环境扰动。列均衡矩阵记为 \(S\)，门控使用 \(H_0=(PJS)^\top W(PJS)\)，不加入 Levenberg 阻尼。阻尼只允许在门控接受后用于求解步长。手稿给出了对数映射解析导数、归一化链式法则、维度、单位和确定性 fallback `skip_rtc_keep_surface_terms`。所有近场项均已删除，使该残差对应唯一的生成假设。

Location:

- 手稿：`Preliminaries` 中“球面对数映射与切空间坐标”；`Method` 中“远场二分量 RTC 残差”与“CL2：显式规范移除与未阻尼信息”。
- 机制代码：`project/prototype/round_1/src/manifold_rtc.py`。
- 测试：`project/prototype/round_1/tests/test_manifold_residual.py`。
- 审计：`project/prototype/round_1/equation_and_dimension_check_round_1.md` 与 `project/prototype/round_1/results/mechanism_audit_round_1.json`。

Evidence:

在已知旋转 \(\alpha=10^{-5}\) rad 时，新残差为 \([10^{-5},0]\)，且 \(\|e\|/\alpha=1\)；旧标量满足 \((1-q^\top r)/\alpha^2=0.5000000414\)，直接暴露其二阶行为。解析 Jacobian 与独立实现的前向模式自动微分 Jacobian 的最大绝对差为 \(2.22\times10^{-16}\)；解析 Jacobian 与中心有限差分 Jacobian 的最大绝对差为 \(1.13\times10^{-10}\)。在八观测审计中，\(P\in\mathbb R^{16\times16}\) 的秩为 \(14\)，并精确移除公共二维切空间平移。一致的对角重参数化使均衡谱的最大特征值差仅为 \(6.66\times10^{-16}\)。

这些结果只是数学与实现检查，不说明学习式检测器能够提供正确对应，也不说明 RTC 能改善完整物体。

Remaining Limitation:

当前原型只对局部反射模型求导，不是完整的 2DGS/PGSR 光栅器。列均衡仅保证对角单位变化下的一致性，不保证任意非线性重参数化不变。谱阈值仍需在训练或 oracle 配置上校准，并在保留测试中固定。

Reviewer Concern C3:

Author Response:

我们同意，旧稿中的对应描述是循环且不可执行的：同一残差不能先选择边，再在所选边上拟合自身。修订后的图构建器只接受观测描述子和标量阈值。当前几何、当前渲染、材质/光照变量、外观残差和 RTC 残差均不参与边选择、置信度或校准。

Revision:

可执行数据流现为：已标定 RGB → 原始或冻结外部描述子 → 成对余弦分数 → 端点互惠 top-\(k\)、相似度阈值与 top-\(1\)/top-\(2\) 间隔 → 停止梯度的候选图 → 代数三视图闭环 → 冻结置信度 → RTC 残差 → 稳健权重与信息谱门 → 可选几何更新。闭环严格定义为

\[
(i,j)\in G^{01},\qquad
(j,k)\in G^{12},\qquad
(k,i)\in G^{20}.
\]

三条冻结余弦分数的几何均值作为原始置信度。校准器只在合成训练划分上训练，随后冻结。图、切空间基、置信度和接受掩码仅在 \(t\bmod K=0\) 时刷新，并在随后 \(K\) 个几何步骤中保持不变。

评估现同时报告 PR 曲线、recall、accepted coverage、ECE 和 Brier score，而不再只报告 precision。有利样本上的预注册要求为：precision 下置信界不低于 \(0.90\)，recall 下置信界不低于 \(0.50\)，coverage 下置信界不低于 \(0.20\)，ECE 上置信界不高于 \(0.10\)。常量或重复环境必须关闭 RTC。高置信接受跨物体或错误几何但自洽的闭环是 kill condition。

Location:

- 手稿：`Preliminaries` 中“观测描述子与身份组”；`Method` 中“CL1：仅依赖观测的互惠闭环”与“优化时序与确定性失败处理”；`Experimental Design` 的 G2。
- 代码：`project/prototype/round_1/src/cycle_graph.py`。
- 测试：`project/prototype/round_1/tests/test_cycle_graph.py`。
- 审计：`project/prototype/round_1/cycle_detector_audit_round_1.md`。

Evidence:

公开图构建接口仅含 `descriptors_by_view`、`top_k`、`min_similarity` 和 `min_margin`，测试明确排除 renderer、geometry 与 residual 输入。五项闭环图测试全部通过。在 one-hot 身份轨迹上，precision、recall 和 coverage 均为 \(1.0\)，ECE 与 Brier score 均为 \(0\)。常量或重复描述子的 top-\(1\)/top-\(2\) 间隔为零，因此产生零个闭环。更关键的是，刻意构造的外观自洽闭环在第三视图使用跨物体错误身份时，precision 与 recall 均为 \(0.333\)，coverage 为 \(1.0\)，ECE 与 Brier score 均为 \(0.667\)。该反例表明代数闭环只检查特征组合一致性，不保证物理正确。

Remaining Limitation:

One-hot 描述子只能验证实现。当前检测器尚无覆盖不同环境熵、粗糙度、饱和、遮挡与重复纹理的真实证据。只有在含反射身份、环境特征身份和物体身份真值的保留合成数据上，同时满足 precision、recall、coverage 与校准，CL1 才能获得支持。通过几乎不接受候选来提高 precision 的检测器仍然失败。

Reviewer Concern C4:

Author Response:

我们同意，只在外观残差输入处停止梯度，不能阻止主渲染器经投影、不透明度、可见性和合成更新几何。修订后，完整光度渲染器在调用前即接收同一份停止梯度的几何快照。离散操作要么停止梯度，要么事后执行；本文不暗示使用 straight-through estimator。

Revision:

低容量几何分支为

\[
\hat I^{\rm low}=R_{\rm low}(\theta_g,\theta_d).
\]

完整外观分支改为

\[
\hat I^{\rm full}=R_{\rm full}
\left(\operatorname{sg}[\theta_g],\theta_m,\theta_l,
\epsilon_\psi(\operatorname{sg}[\theta_g],v)\right).
\]

所有渲染器几何输入，包括投影、可见性和合成所用几何，都来自同一停止梯度快照。因此，

\[
\frac{\partial\mathcal L_{\rm photo}^{\rm full}}{\partial\theta_g}=0,
\]

而材质、光照和外观残差梯度保留。几何只允许接收低反射光度、表面/可积性和已通过门控的 RTC 损失。描述子刷新与候选可见性掩码停止梯度；近场 BVH 不存在；网格提取、逐角 UV 参数化和纹理烘焙均为事后操作，不具有几何梯度。修订稿将该路由表述为因果控制，而非独立贡献。

Location:

- 手稿：`Method` 中“渲染器全路径梯度路由”与“优化时序与确定性失败处理”。
- 代码：`project/prototype/round_1/src/gradient_routing.py`。
- 测试：`project/prototype/round_1/tests/test_gradient_routing.py`。
- 审计：`project/prototype/round_1/gradient_routing_audit_round_1.md`。
- 红/绿记录：`project/prototype/round_1/tdd_log.md`。

Evidence:

测试先于实现编写。实现缺失时先出现导入失败；随后刻意复现旧公式，回归 seam 产生唯一失败，完整光度到几何的导数为 \(5.0\) 而非零。将完整渲染器几何输入改为停止梯度快照后，五项梯度路由测试全部通过。中心有限差分得到：full-photo→geometry 为 \(0\)，low-photo→geometry 为 \(0.49999999999\)，full-photo→material 为 \(0.50000000001\)。Round-1 全套 \(20\) 项测试全部通过。

Remaining Limitation:

该审计使用标量化计算图，而非最终 CUDA Gaussian 光栅器。接入真实主干后，仍须对参数块重做 hook 与有限差分测试。当前 seam 中的零梯度不能单独证明所有框架缓存和自定义 kernel 都遵守停止梯度边界。

Reviewer Concern C5:

Author Response:

我们同意，独立法线可以满足 RTC 而不修复表面。修订方法没有独立优化的法线块；法线与曲率均由同一表面参数化导出，因此 RTC 梯度只能沿位置—法线—曲率链作用。原先近似二维的 toy 被替换为透视、非共面的三维 Monge 曲面块审计，并显式报告 Jacobian、秩、零空间、规范与退化。

Revision:

局部表面为

\[
z(u,v)=z_0+au+bv+\frac12k_{uu}u^2+k_{uv}uv+\frac12k_{vv}v^2,
\qquad
X=[u,v,z]^\top,
\]

参数为

\[
\theta_g=[z_0,a,b,k_{uu},k_{uv},k_{vv}]^\top\in\mathbb R^6.
\]

法线是归一化向量 \([ -\partial_u z,-\partial_v z,1]^\top\)。透视相机射线和反射均由 \(X(\theta_g)\) 与 \(n(\theta_g)\) 计算，从而形成单一显式导数链。非退化审计使用八个非共线样本；移除公共方向规范后，残差有 \(16\) 个坐标，\(J\in\mathbb R^{16\times6}\)，投影矩阵秩为 \(14\)。

我们加入平面与双观测/单基线退化、数值零空间基、近解审计、对角重参数化和自由法线吸收控制。任何秩不足、信息低于阈值或条件数过高的情况都关闭 RTC，并执行 `skip_rtc_keep_surface_terms`。

Location:

- 手稿：`Preliminaries` 中“已标定视图、局部表面与反射”；`Method` 中“表面耦合与法线吸收控制”；`Experimental Design` 的 G1。
- 代码：`project/prototype/round_1/src/monge_observability.py`。
- 测试：`project/prototype/round_1/tests/test_monge_patch.py`。
- 审计：`project/prototype/round_1/observability_and_complexity_round_1.md`；数值零空间位于 `project/prototype/round_1/results/mechanism_audit_round_1.json`。

Evidence:

在正确的非退化配置上，残差范数为 \(7.24\times10^{-16}\)。原始信息特征值从 \(2.44\times10^{-5}\) 到 \(5.858\)；列均衡后为

\[
[2.84\times10^{-4},\ 7.45\times10^{-2},\ 2.97\times10^{-1},\ 1.435,\ 1.650,\ 2.544],
\]

其秩为 \(6\)，条件数为 \(8959\)。附近扰动解在残差范数 \(0.01046\) 时仍保持秩 \(6\) 和条件数 \(8673\)。平面配置在机器精度下仍为满秩，但最小信息只有 \(3.95\times10^{-6}\)，条件数为 \(484843\)，因此无法通过预注册 toy 门。双观测配置秩为 \(2\)，具有四维零空间。

自由法线控制为每个观测设置独立法线，将 RTC 残差降至 \(1.66\times10^{-16}\)，但表面位置 RMSE 仍为 \(0.12568\)。该结果直接验证了法线吸收失败，并支持要求法线由表面导出。

Remaining Limitation:

Monge 结果是局部、oracle 且小规模的，不能建立全局可积性、图表过渡、Gaussian 表面提取、物体级几何增益或对自动身份噪声的鲁棒性。机器秩本身不能识别信息弱的物理原因；门控只能拒绝 RTC。

Reviewer Concern C6:

Author Response:

我们同意，把远场方向身份与近场 first-hit 传输混合在一起时，原稿缺少一致的似然、监督模型和切换处理。修订稿已从核心中完全删除近场传输，并不作任何近场主张。

Revision:

观测模型现只包含已标定静态相机、远场照明、单次镜面或足够窄的反射瓣，以及共享同一环境方向的闭环组。近场命中点、BVH 切换、多次散射、宽瓣传输、可训练传输场和远近场混合权重均已从目标、图与实验中删除。未来若恢复这些内容，必须另行给出生成模型、传输真值、命中切换置信度和独立评估协议。

Location:

- 手稿：`Abstract`；`Introduction`；`Method` 中“核心输入、输出与范围”；`Limitations`。
- 数学审计：`project/prototype/round_1/equation_and_dimension_check_round_1.md`。
- 范围审计：`project/prototype/round_1/scope_asset_audit_round_1.md`。
- 术语账本：`project/researcher/terminology_ledger_round_1.md`。

Evidence:

Round-1 原型中不存在近场残差、BVH first-hit 项、学习式传输残差或远近场混合。核心数值检查全部使用公共远场方向。手稿的实验门不提出近场评估，也不使用近场结果支持 CL1 或 CL2。

Remaining Limitation:

收缩后的模型排除了附近被反射物体、互反射、宽光泽瓣和多次散射。这些现象在真实场景中常见，因此即使远场实验通过，方法也可能只有有限 coverage。若没有新的模型和证据，这些内容不能恢复到核心中。

Reviewer Concern C7:

Author Response:

我们同意，旧不确定性表达混写了 Gaussian 与 Laplace 参数化，把共识当作真值，并过度声明资产有效性。修订稿校正似然，分离 aleatoric 量与多初始化 epistemic 量，以逐角 UV 替代逐顶点 UV，并把整个资产链降级为事后审计。渲染器闭合不再被解释为物理正确性。

Revision:

对于实际观测的标量目标，令 \(s=\log\sigma^2\)，手稿使用异方差 Gaussian 负对数似然

\[
\mathcal L_{\rm het}=\frac12e^{-s}(y-\mu)^2+\frac12s.
\]

本文不使用 Laplace 形式。多初始化 \(A_k\) 只定义 epistemic dispersion：

\[
V_{\rm epi}=\frac{1}{K-1}\sum_k(A_k-\bar A)^2.
\]

平均资产和离散度都不成为 aleatoric target。没有外部校准真值时，只能报告 dispersion，而不能声明 calibrated uncertainty。

一般接缝使用逐角 UV，\(U\in[0,1]^{3F\times2}\)，或使用显式 corner-to-UV 索引。切线约定、mipmap、线性 HDR 色彩空间、缺失 texel 掩码和过滤方式均为必需审计字段。网格提取、UV 和烘焙是冻结的事后导出。未来 G4 将表示闭合、新光照重光照、材质/环境真值误差、接缝/切线/mipmap 缺陷和跨渲染器可移植性分别报告；G4 不能挽救失败的几何主张。

Location:

- 手稿：`Method` 中“不确定性与事后资产审计”；`Experimental Design` 的 G4；`Limitations`。
- 审计：`project/prototype/round_1/scope_asset_audit_round_1.md`。
- 梯度边界：`project/prototype/round_1/gradient_routing_audit_round_1.md`。

Evidence:

Round-1 范围审计检查了 Gaussian NLL 的代数形式，单独定义 epistemic dispersion，记录逐角 UV 维度，并提供闭合与正确性分离的检查表。梯度路由表规定网格提取、UV 参数化和烘焙的几何梯度均为零。本文没有把资产、校准不确定性、重光照或标准渲染器结果报告为已完成。

Remaining Limitation:

资产协议仍是规范，而不是已实现的导出器。当前没有外部材质/光照真值、标准渲染器比较或校准曲线。多随机种子离散度可以揭示不稳定性，但不能识别物理误差，也不能替代不确定性校准。

Reviewer Concern C8:

Author Response:

我们同意，旧实验计划缺少分阶段因果门、直接基线、定量效果量、不确定性区间和非劣保护。修订设计是明确预注册且尚未执行的。流程依次检查合法残差、oracle 几何、自动身份、完整物体，最后才允许可选 PBR/资产审计。

Revision:

G0 要求解析—前向模式自动微分 Jacobian 的最大绝对误差低于 \(10^{-8}\)，解析—有限差分 Jacobian 的相对误差低于 \(10^{-5}\)，二分量维度正确，公共规范精确移除，注册退化确定性关闭，并且求解阻尼不改变门控谱。

G1 使用具有已知相机、表面、法线、曲率和远场反射身份的路径追踪物体族。控制包括：移除反射像素、连续降权、硬身份过滤、仅稳健损失、无门控向量 RTC、带门控向量 RTC、独立法线 RTC、仅位置 RTC 与表面耦合 RTC。相对于同主干最佳非 RTC 控制，主要反射区域几何误差必须至少降低 \(10\%\)，且配对场景 bootstrap \(95\%\) 置信区间排除零。非反射几何使用 \(+2\%\) 相对非劣界，其置信区间上界不得越界。

G2 使用保留合成反射/物体/环境身份，并采用 C3 所述 precision、recall、coverage 与校准要求。G3 只在 G0–G2 通过后集成，重复几何效果量与非劣规则，并比较 GS-2DGS、GlossyGS、GeoSplatting、Ref-Gaussian、Discretized-SDF GS、Unbiased Depth、Spec-Gloss Surfels、DeferredGS、Deferred Reflection 和 MaterialRefGS，以及反射降权。若数据与监督兼容，则 RAGS 与 GIP-GS 也是高优先级基线。信息门效用要求预注册谱统计与区域几何增益之间的 Spearman 相关具有高于 \(0.30\) 的场景 bootstrap 下置信界。同主干比较必须使用配对随机种子，报告效果量与 \(95\%\) 区间，并在指标族内进行 Holm 校正。若更简单的硬阈值或降权控制在预注册界内非劣，则信息谱贡献被否决。

G4 是几何通过后的可选阶段，只评估分解与导出，不计入 CL1 或 CL2。以下任一情况均使论文 no-go：自动闭环缺少 precision/coverage；oracle RTC 不改善位置；自由法线解释增益；未阻尼谱不能区分退化或预测收益；简单过滤器非劣；刷新成本超过预注册预算。

Location:

- 手稿：完整的 `Experimental Design`，包括 G0–G4 与“论文否决条件”。
- 基线证据：`project/literature/direct_neighbor_audit_round_1.md` 与 `project/literature/collision_matrix_round_1.md`。
- 机制审计：`project/prototype/round_1/` 下全部 Round-1 文件。

Evidence:

新增测试和数值审计只表明 G0 的核心机制可执行：\(20\) 项单元测试全部通过，合法 Jacobian 一致，图接口不循环，停止梯度 seam 闭合，局部 Monge 系统能暴露预注册强/弱配置。G1–G4 的物体级实验均未执行，未训练任何 3D Gaussian 主干，手稿也没有直接基线数值。正文已明确标注这些实验为未执行设计。

Remaining Limitation:

G1–G4 开始前仍需核验数据集许可、可执行基线代码、监督兼容性和计算预算。阈值是预注册设计，而不是已验证工作点。当前修订不能支持优势、非劣或送审就绪主张。

Reviewer Concern C9:

Author Response:

我们同意，旧局部信息方案缺少判断可行性所需的维度、图规模、谱定义、运行时间、内存、缩放律、单位依赖和失败行为。修订稿明确报告这些内容，并把小型 CPU 机制审计与生产可扩展性分开。

Revision:

局部 Monge 原型含 \(N=8\) 个观测；概念完整图含 \(E=N(N-1)/2=28\) 条成对边；中心形式残差有 \(16\) 个坐标；表面参数维数为 \(d=6\)；\(J\in\mathbb R^{16\times6}\)；投影矩阵秩为 \(14\)；\(H_0\in\mathbb R^{6\times6}\)。当前中心差分 Jacobian 的复杂度为 \(O((2d+1)N)\)，显式密集中心化为 \(O(N^2)\)，对称特征分解为 \(O(d^3)\)。成对描述子评分为 \(O(N_aN_bd_f)\)；稳定全排序和朴素三环连接被明确标记为不可扩展。

原始谱只报告，不用于跨混合参数单位设阈值。门控作用于列均衡的 \(J_n=PJS\) 谱，并同时报告秩、最小正特征值与条件数；阻尼不改变这些量。对跖点、空图、常量描述子、秩不足、低信息、病态和特征求解错误共用确定性 fallback `skip_rtc_keep_surface_terms`。

生产实现计划要求使用解析或前向模式渲染链、无矩阵 \(O(N)\) 中心化、近似最近邻候选搜索和邻接连接，并重新测量 GPU 内存与 wall-clock。该计划是后续要求，不是已经实现的优化。

Location:

- 手稿：`Method` 中“CL2：显式规范移除与未阻尼信息”“原型复杂度”“优化时序与确定性失败处理”；`Experimental Design` 的 G0 与否决条件。
- 审计：`project/prototype/round_1/observability_and_complexity_round_1.md`。
- 原始数值：`project/prototype/round_1/results/mechanism_audit_round_1.json`。

Evidence:

在 bundled CPython/NumPy、CPU、\(N=8,d=6\) 条件下重复 \(400\) 次，中心差分构造 \(J\) 的平均时间为 \(5.17\,\mathrm{ms}\)，p95 为 \(9.45\,\mathrm{ms}\)；特征分解平均时间为 \(0.089\,\mathrm{ms}\)，p95 为 \(0.182\,\mathrm{ms}\)。残差、\(J\)、密集投影矩阵和 \(H\) 的 NumPy 数组占 \(3232\) bytes，不含 Python/runtime 开销。同一审计记录了非退化、平面与秩不足谱、双观测的四维数值零空间，以及对角重参数化后一致到 \(6.66\times10^{-16}\) 的谱。

Remaining Limitation:

这些计时来自极小的局部 CPU 机制，不包括图像描述子、图构建、Gaussian 渲染、自动微分存储和 GPU kernel。密集全对匹配与朴素闭环连接不能扩展。当前没有渲染器级 wall-clock、峰值 GPU 内存或大 \(N\) 缩放结果；若不能满足预注册刷新预算，则论文 no-go。
