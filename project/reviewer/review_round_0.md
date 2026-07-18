# Round-0 独立审稿报告

评审口径：计算机视觉／图形学顶会与高水平期刊；文献截止日期为 **2026-07-17**。本报告仅依据冻结稿件、公开原型审计、独立检索记录与可核验文献证据。稿件中的二维 sanity check 被视为机制演示，不被计作三维方法证据。

## 1. Paper Summary

本文提出一个候选框架 RTC-GS，目标是在标定静态多视图下，将光泽／镜面反射从应被鲁棒损失压低的光度污染，转化为有条件启用的正几何证据。其核心设想是：从远场同一反射方向或近场同一反射命中点构造软跨视图对应，要求对应通过三视图环一致性，并用局部 Gauss–Newton 信息谱判断这些对应对几何是否可观；只有通过门控的 RTC 项才向几何反传。系统还规划了 Gaussian／SDF 表面对齐、PBR 分解、mesh/UV 导出与不确定性烘焙。

这是一个有价值、风险也很高的研究假设。稿件对失败模式、停止梯度、规范自由度及二维原型边界的表述比通常的概念稿更诚实。然而，当前核心 RTC 残差与谱门控的数学定义不一致；对应构造存在自举循环且关键量未定义；三维几何自由度是否真的由反射约束而非独立法线吸收尚未成立。因此，本稿尚不是一个可直接进入大规模实验的完整方法规范。

## 2. Claimed Contributions

稿件实际可审的贡献主张可归纳为：

1. **CL1：软反射传输环。** 在静态多视图 Gaussian 表面重建中，用远场方向一致或近场反射命中一致构造软对应，并通过三视图环拒绝错误边。
2. **CL2：局部信息谱门控。** 对 RTC 局部残差关于几何参数的 Jacobian 构造 (H=J^\top WJ)，在去除规范自由度后依据最小正特征值、秩或条件数决定是否允许 RTC 更新几何。
3. **CL3：受控梯度路由。** 将全容量视角外观与反射残差停止梯度，避免高容量外观绕过几何约束，仅让通过门控的 RTC、表面对齐和有限的几何项更新几何。
4. **CL4：远／近场统一候选。** 以 (q_{ab}) 在方向一致和反射命中一致之间软切换，并允许近场 BVH first-hit 传输。
5. **CL5：审计式资产协议。** 输出 mesh、UV PBR maps、环境光与不确定性，并以重渲染闭环检查 Gaussian 表示和导出资产的一致性。

评审认为，CL5 中的 mesh/PBR/UV/闭环本身已有大量直接前序，不能单独构成新颖性；CL4 目前只是未闭合的建模提案。最低可成立的新颖性只能是 **CL1+CL2 的具体、正确且可复现的联合机制**，再辅以 CL3 的必要因果控制。

## 3. Strengths

1. 稿件准确承认经典 specular flow 与 sparse reflection correspondence 已经把反射用作形状线索，没有把“反射含几何信息”误写成新发现。
2. 对二维原型的边界非常清楚，明确声明它不能证明三维可观测性、对应提取、基线优势、运行时间或资产质量。
3. 有意识地区分“对应存在”“约束有效”“预测对应有效”“PBR/资产闭环”四个层次，E1–E4 的因果拆分方向正确。
4. 认识到材质—照明—外观会吸收几何误差，并尝试通过停止梯度、容量匹配、替代解释基线和规范固定来控制这一问题。
5. 对常量环境、重复纹理、错误对应、近远场切换、粗糙高光和多次反射等失败模式有较全面的预判。
6. 公开原型可复现；给定代码与汇总结果一致，且没有把手工构造的二维现象包装成完整算法结果。

## 4. Major Concerns

### C1 — 最低新颖性尚未与 2025–2026 直接近邻工作区分

- **问题：** Related Work 与实验基线主要覆盖 R1–R23，但遗漏或未正面对比 GS-2DGS、GlossyGS、GeoSplatting、Ref-Gaussian、Gaussian Splatting with Discretized SDF、Introducing Unbiased Depth、Spec-Gloss Surfels、DeferredGS、MaterialRefGS 及多项 2025–2026 预印本／正式工作。PBR、mesh、deferred shading、SDF/GS 耦合、法线传播、BVH 可见性、反射区几何修复和标准资产输出均已有强前序。
- **重要性：** 经典 specular flow 与 sparse reflection correspondences 已覆盖“反射对应可恢复曲面”的基本思想；现代工作又覆盖了大多数系统模块。若稿件最后只证明“把一个反射对应损失接到 2DGS/PGSR 上有效”，不足以通过最低创新门槛。
- **稿件位置：** Abstract；Introduction；Related Work 全部三节；§六类完整基线；§E2–E4；Limitations 第 2 点。
- **必须修改／补证：** 对下文 24 项潜在碰撞逐项给出输入假设、表示、监督信号、优化变量、梯度路径、几何／材质输出与公式级差异；将所有直接近邻纳入基线或说明无法比较的证据边界；把贡献压缩为可证伪的 CL1+CL2，并明确何种实验结果会使其不再构成论文。需更正 **3D Gaussian Splatting with Deferred Reflection** 的 arXiv 标识为 `2404.18454`；`2404.00409` 是 3DGSR。
- **类别：** evidence / writing。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 在直接近邻与最低贡献边界确定前，实验矩阵无法判定该验证的是新方法还是已有模块组合。

### C2 — RTC 标量残差与二维切空间可观测性 Jacobian 在一阶上不相容

- **问题：** 稿件优化的远场边残差是
  
  \[
  e_s=1-r_a^\top r_b,
  \]
  
  但谱门控又声明每条方向边提供二维切空间残差，使 (e_m\in\mathbb R^{2E_m})。两者不是同一个残差。设正确对应处 (r_a=r_b=r)，单位球面切向扰动满足 (r^\top\delta r_a=r^\top\delta r_b=0)，则
  
  \[
  \delta e_s=-\delta r_a^\top r-r^\top\delta r_b=0.
  \]
  
  因而以该标量构造的 (J=\partial e_s/\partial\theta) 在正确解附近一阶退化，(J^\top WJ) 不能表达稿件声称的局部方向信息。若 Huber 在零附近对输入作二次惩罚，又因为 (e_s=O(\alpha^2))，实际目标近似 (O(\alpha^4))，退化更严重。近场项写成标量范数也与二维向量残差的 Jacobian 不一致。此外，对 (H) 加 (\lambda I) 后再讨论秩会人为得到满秩；“去阻尼”仅有文字说明，没有可执行定义。
- **重要性：** 谱门控是稿件最可能成立的核心新意。当前公式会在恰好应当认为信息最可靠的位置给出零一阶信息，直接破坏 CL2 及 E3。
- **稿件位置：** §远场与近场反射传输残差；§局部可观测性门控；§E3；公开 `equation_and_dimension_check.md` 对“每条边二维残差”的说明。
- **必须修改／补证：** 在球面流形上定义真正的二维边残差，例如选择固定且可微的切空间基 (B\in\mathbb R^{3\times2})，使用 (e_{ab}=B^\top\log_{r_a}(r_b)) 或经严格处理的 cross/log-map 残差；近场也应保留向量残差而非先取范数。明确 robust loss 与 (W) 的关系，明确几何参数块、规范投影、阻尼移除、阈值标定及特征值单位。对同一残差同时做解析 Jacobian、autodiff 和有限差分检查，并在非退化、常量环境、平面、单基线与正确解附近报告谱。
- **类别：** fundamental。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 在重推前，核心门控不可解释，E3 没有合法自变量。

### C3 — 对应发现、环置信度与当前几何残差形成自举循环，且关键变量不可复现

- **问题：** (w_{ab}) 同时依赖 descriptor、可见性、cycle、sharpness，而 cycle 通过条件又包含“当前 transport residual”；descriptor 被描述为从当前 render/外观分支提取。这样，当前几何和高容量外观既生成对应证据，又被该证据监督。错误几何可以通过外观残差或局部 transport 网络生成自洽的假环。(p_{\rm ref})、descriptor 的输入与训练方式、三视图环的确切组合、(\kappa)、(q_{ab})、候选图、互选规则及正负样本均未定义。
- **重要性：** CL1 的难点不是写出一个加权相似度，而是从未知环境、粗糙高光、遮挡和重复结构中获得独立于待估几何的可信 reflection identity。没有这一点，门控只能判断当前模型的自洽性，不能判断物理正确性。
- **稿件位置：** §软反射对应与三视图环；§输入、输出与张量；§梯度阻断与总损失；优化伪代码；§E1；二维 sanity check。
- **必须修改／补证：** 给出可执行的数据流图，区分纯图像观测特征、冻结外部特征、当前渲染特征和几何预测；规定哪些量停止梯度、何时刷新候选、如何防止同一 residual 同时选边和拟合边。定义 cycle 的代数形式与接受阈值，并在带真值 reflection ID 的合成数据上报告 precision、recall、accepted coverage、PR 曲线和 calibration，而不是只给 precision。必须加入“错误几何但可自洽外观”“重复环境”“常量环境”“跨物体反射”反例。
- **类别：** fundamental / method。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 当前 E1 所需算法尚未被定义；二维代码是在知道错误边后手动把其权重设为 0.03，并未实现 cycle detector。

### C4 — 停止梯度公式没有实现文字承诺，mesh/BVH/UV 路径的可微性也未闭合

- **问题：** 稿件称 full photometric loss 不更新几何，但公式仅对残差分支中的几何输入使用 (\operatorname{sg}(\theta_g))；渲染器
  
  \[
  R(\theta_g,\theta_m,\theta_l,\epsilon_\psi(\operatorname{sg}[\theta_g],v))
  \]
  
  仍显式依赖 (\theta_g)，故 (\mathcal L_{\rm photo}^{\rm full}) 仍会通过投影、opacity 和 compositing 更新几何。另一方面，BVH first-hit、周期性 mesh 提取、UV 参数化、可见性判断和 kNN 烘焙通常包含离散操作，但 §网格、UV 与不确定性烘焙又称 (\mathcal L_{\rm bake}) 可更新几何，未给出梯度路径。
- **重要性：** CL3 的因果解释完全依赖正确的梯度路由。若 full appearance 仍更新几何，所谓 RTC 几何增益无法与普通 photometric gradient 区分；若离散资产路径被误当可微，优化目标无法实现。
- **稿件位置：** §梯度阻断与总损失；§各损失项、梯度流与平凡解防护；§网格、UV 与不确定性烘焙；优化伪代码。
- **必须修改／补证：** 画出参数到每一损失项的完整计算图；对 renderer 几何输入显式 `stop-gradient`，或承认 full photo 会更新几何并重新定义对照。逐项标注 BVH 命中、候选更新、mesh 提取、UV 和 kNN 是 detached、straight-through、隐式微分还是有解析导数。为每个参数块做 unit gradient test 与一次迭代的数值差分检查，并报告不应更新的块梯度范数为零。
- **类别：** method。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 当前方法的实际优化问题与文字描述不一致。

### C5 — 反射约束对三维曲率／位置的可观测性没有建立，独立法线可吸收几何证据

- **问题：** Gaussian 的中心、尺度、朝向、SDF 与独立法线／最短轴均可优化。远场 RTC 主要约束反射方向 (r=2(n^\top v)n-v)；若 (n) 能独立旋转，它可以满足方向一致而不移动表面。法线一致项使用 (\operatorname{sg}(n_D))，主要让 Gaussian 朝向追随深度法线，而没有形成双向位置—法线—曲率耦合。二维原型则预先硬编码 (\theta(x)=\theta_0+\arctan(kx))，把所有自由度压成一个曲率 (k)，因此不能证明三维系统的秩。
- **重要性：** 论文目标是改善 geometry，而不是只恢复一个能解释高光的法线场。经典 specular flow/RC 的关键正是运动、法线、曲率与形状之间的积分关系；当前 GS 参数化可能引入更多零空间。
- **稿件位置：** §Gaussian 投影与 alpha compositing；§反射与微表面 BRDF；§局部可观测性门控；法线／surface 损失；二维 sanity check；§Limitations。
- **必须修改／补证：** 明确局部参数 (\theta) 是否包含中心、切向尺度、法线、SDF 和相机；推导这些块的 Jacobian 与零空间。加入法线可积性或由显式／隐式表面导出的法线，使 RTC 对位置／曲率有明确链式导数。用至少一个真正三维、可控曲率的合成 patch 做 rank/nullspace、位置误差和 normal-only 吸收对照；报告移除位置—法线耦合后 RTC 是否只改法线不改曲面。
- **类别：** fundamental。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 否则即使 E2 normal MAE 改善，也不能支持曲面重建主张。

### C6 — 远／近场混合与可学习 transport residual 缺乏可辨识边界

- **问题：** (q_{ab}) 的物理含义与估计方法未定义；近场 (\tau(x,r)) 在 no-hit、遮挡切换、多个交点、多次反射和粗糙 lobe 下不连续。仅要求两个反射射线 first-hit 相近，不等价于来自同一可识别环境辐射源。可学习 (T_\xi) 与 (\epsilon_\psi) 又具有吸收误差的能力，可能把错误几何解释为局部传输或外观残差。
- **重要性：** CL4 若没有严格生成模型，只是把两个不完全可观测的残差混合；它可能增加假正例，并破坏门控的统计解释。
- **稿件位置：** §外观分解与规范固定；§软反射对应与三视图环；§远场与近场反射传输残差；§E1/E3；§Limitations。
- **必须修改／补证：** 写出远场与近场各自的观测生成模型、有效假设和排除条件；定义 (q_{ab}) 的监督或估计、温度与校准。对 BVH 命中切换规定梯度处理和置信区间。限制 (T_\xi,\epsilon_\psi) 的容量，并用 oracle geometry／wrong geometry 交叉测试其可吸收性。远、近、多次反射必须分层评估，不应在首轮即宣称统一。
- **类别：** method / fundamental。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 至少应先冻结为远场-only 可执行版本，再决定近场扩展。

### C7 — PBR、异方差与资产导出公式不自洽，闭环只证明表示一致而非物理正确

- **问题：** 稿件令 (s_A=\log\sigma_A^2)，却使用 (e^{-s_A}\lVert A-A^*\rVert_1+s_A)。这既不是以 log-variance 参数化的 Gaussian NLL（应配平方误差），也不是 Laplace NLL（若 (s=\log\sigma^2)，系数应为 (e^{-s/2}) 且正则为 (s/2)）。多初始化共识 (A^*) 不是观测真值，不能直接作为 aleatoric likelihood target。UV 写成每顶点 (U\in[0,1]^{N_v\times2})，若不复制顶点或用 per-corner UV，无法表达一般 seam。烘焙权重中的 (\sigma_i,c_{ui}) 未定义，向量材质方差如何标量加权也不清楚。mesh 重渲染与 Gaussian 重渲染接近只能证明两个内部表示相近，不能证明 BRDF／光照物理正确。
- **重要性：** CL5 被写成论文贡献与 E4 目标，但其大部分功能已有 nvdiffrec、IRON、NeRO、GS-IR、R3DG、DeferredGS、Ref-Gaussian、GeoSplatting、GlossyGS 和 Discretized-SDF GS 前序。当前公式错误会使“带不确定性的标准资产”不可复现。
- **稿件位置：** §外观分解与规范固定；BRDF 损失；不确定性损失；§网格、UV 与不确定性烘焙；§E4。
- **必须修改／补证：** 选择并推导一致的误差分布；将多初始化离散度明确为 epistemic dispersion，而非伪真值 NLL，或提供校准目标。定义 per-corner UV／顶点复制、seam、tangent frame、texture filtering、色彩空间和缺失 texel 处理。分别验证 representation closure、novel-light relighting、material accuracy 与跨标准渲染器可移植性；不要把闭环误差当物理真实性。
- **类别：** method / evidence。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 若 CL5 保留为主张则必须先修；否则应降级为未来工作并从首轮核心实验移除。

### C8 — E1–E4 尚不够可执行或可证伪，且直接基线缺失

- **问题：** E1 以 favorable case 的 cycle precision (<0.60) 作为 kill 条件，却没有 recall 或 accepted coverage；一个几乎不接受边的模型可获得高 precision。E2 的“至少三个物体族一致改善”和“无明显退化”没有效应量、置信区间或预注册阈值。E3 依赖 C2 中尚未合法定义的谱。E4 缺少最直接的现代 GS-PBR/reflective baselines。完整 16 维消融、鲁棒性网格、3–5 seeds 和大型基线矩阵在没有三维 pilot 的情况下规模失控。
- **重要性：** 当前计划可能产生大量数字，却仍无法区分“正确对应带来几何信息”“门控只是筛掉难样本”“容量／先验提高几何”三种解释。
- **稿件位置：** §六类完整基线；§公平监督、重训与预算；§E1–E4；§完整消融矩阵；§鲁棒性与容量控制。
- **必须修改／补证：** 按 oracle correspondence → 可微残差/谱 → 预测对应 → 近场 → PBR 的顺序设置 go/no-go pilot。为 E1 报告 PR/coverage/calibration；E2/E3 预注册最小实际改善、bootstrap CI、paired seeds 与非反射区 non-inferiority margin；加入本文新颖性表中的直接方法。先在 2–3 个合成三维对象上验证 C2–C5，再扩大数据集。
- **类别：** evidence。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 当前大规模计划建立在未闭合的核心实现之上。

### C9 — 复杂度、数值稳定性与工程可行性没有三维原型支持

- **问题：** 系统同时要求 ANN 候选、三视图环、周期性局部 Jacobian/Hessian 与特征分解、近场 BVH、Gaussian/SDF 联合优化、周期 mesh 提取、UV 与多初始化不确定性。§复杂度只给渐近叙述，没有局部参数维度、边数、更新频率、显存、壁钟时间或失败恢复。二维代码仅做一维网格搜索，并以损失二阶有限差分作为 information，既不是多变量 (J^\top WJ)，也没有实现 ANN、cycle detector、renderer 或 BVH。
- **重要性：** 若每个局部邻域的谱需要对高维几何块求 Jacobian，成本和条件数可能使方法无法扩展；这也决定 E3 的阈值能否跨场景复用。
- **稿件位置：** 优化伪代码；§复杂度；§E3；二维 sanity check；公开 `toy_reflection_cycle.py` 第 64–90、109–128 行。
- **必须修改／补证：** 提供最小三维可运行 prototype，报告 (N_g,E_m,\dim\theta_m)、Jacobian 构造方式、谱近似、更新周期、时间/显存分解及数值容差。证明局部谱在单位缩放、参数重参数化和规范投影下的行为；给出无法求谱时的确定性 fallback。
- **类别：** method / evidence。
- **是否阻断 READY_FOR_EXPERIMENTS：** **是。** 缺少它时无法估计完整实验是否可运行，也无法解释 gate 数值。

## 5. Minor Concerns

1. Gaussian 投影处把 (J_{ij}) 称为 (\pi_j) 在世界点处的 Jacobian，却又写 (J_{ij}R_j\Sigma_iR_j^\top J_{ij}^\top)。若 (\pi_j) 已含世界到相机变换，(R_j) 被重复计算；应把 (J) 明确定义为 camera-space perspective Jacobian。
2. 深度 (D_j(u)=\sum_i w_{ij}d_{ij}) 未除以累计 opacity；在半透明边缘、背景或未完全不透明像素上会产生系统偏差。应区分 expected depth、median depth 和 surface depth。
3. Alpha compositing 的排序、同深度 tie、opacity 饱和及可见性梯度没有统一说明；这些会影响 cycle visibility 与 BVH mesh visibility 的一致性。
4. (k_d,F_0,m,r) 同时自由优化容易违反能量守恒并产生金属度冗余；需采用一致的 Disney/metalness 参数化或明确约束。
5. 环境图积分需要 solid-angle 权重、HDR 线性空间、曝光／白平衡规范；当前离散求和没有这些细节。
6. (A_r)、(A)、材质参数 (m)、metallic (m)、局部邻域 (m) 等记号冲突；(q_{ab},\kappa,p_{\rm ref},\sigma_i,c_{ui}) 未在首次出现时定义。
7. Chamfer-(L_1) 的采样、尺度归一化和截断规则必须说明；仅报告 normal MAE 不能排除几何位置未改善。
8. References 中 23 个 BibTeX key 均存在于 `verified_references.bib`；但 `paper_inventory.csv` 有 75 项、BibTeX 仅 73 项，缺 P054 与 P062。二者目前未被正文引用，不影响现有引用闭合，但发布前应明确这是有意排除还是清单遗漏。
9. PGSR 的在线出版年、卷期年，以及 R3DG 的会议年／LNCS 元数据应采用统一口径，避免把 Crossref book year 与会议发生年混用。

## 6. Questions for Authors

1. Reflection descriptor 到底来自原始图像、冻结基础模型、当前 Gaussian render，还是 residual branch？它是否对 (\theta_g,\theta_m,\theta_l) 反传？
2. 在没有已知环境图或 reflection ID 时，什么观测量保证三视图环对应同一环境特征，而不是三个外观网络共同生成的自洽特征？
3. (e_m\in\mathbb R^{2E_m}) 中每条边的两个分量的精确定义是什么？它与优化中 (1-r_a^\top r_b) 的关系是什么？
4. 局部 (\theta_m) 包含哪些参数？位置、尺度、法线、SDF、相机与材质中哪些进入 (J)，规范子空间如何投影？
5. (q_{ab}) 如何从数据估计和校准？如果一条边从 far-field 切换为 near-field，残差及梯度是否连续？
6. 为什么法线一致项只让 Gaussian normal 追随 stopped depth normal，而不是让 RTC 导出的法线信息反向约束位置／SDF？
7. `full photo` 若确实不更新 geometry，renderer 中所有 (\theta_g) 输入如何停止梯度？请给出实际 autograd graph 或最小代码测试。
8. 二维原型中错误边权重 0.03 是由哪个可实现的 cycle 算法产生的？若必须人工知道错误边，E1 的学习问题如何解决？
9. 最终 UV 是 per-vertex 还是 per-corner？如何表示 seam、tangent-space normal、mipmap 与跨渲染器色彩空间？
10. 相比 Sankaranarayanan et al. 2010 的 sparse RC，本文除了把 correspondence 软化并放进 GS 外，新增了哪条可证明或可测的三维几何约束？

## 7. Novelty Assessment

独立检索没有发现一篇在 **静态多视图 Gaussian 表面重建** 中同时以“预测反射对应的三视图软环”和“去规范后的局部信息谱”决定几何梯度的完全同构方法；但“未检到同构论文”不构成新颖性证明。更关键的是，这一窄差异目前尚未形成数学上正确、可执行的算法。下表将稿件与经典先例、正文已有近邻以及独立登记的 24 项潜在碰撞逐项比较。

| 论文 | 表示 | 高反射建模 | 几何输出 | 材质输出 | 核心差异 | 潜在重合 | 证据位置 |
|---|---|---|---|---|---|---|---|
| **本稿 RTC-GS** | surface-aligned GS + SDF/mesh 候选 | 远场方向／近场 first-hit 软 RTC，三视图环与谱门控 | Gaussian geometry、SDF、mesh | UV albedo/roughness/metallic/normal、env、不确定性 | 声称以通过观测性门控的反射对应向几何提供正证据 | 其 GS/SDF/PBR/mesh/UV 模块大多已有前序；仅 CL1+CL2 可能新 | 稿件 §软反射对应、§RTC、§局部门控、§资产 |
| Adato et al., **Shape from Specular Flow** | 连续曲面／反射流微分几何 | 远场 illumination、相对运动下的 specular flow | 曲面形状／局部几何 | 无 | 从连续反射流推导非线性形状约束 | 已先占“反射运动是正几何证据”；RTC 必须说明离散多视图与其关系 | TPAMI 2010，Abstract，§§III–VI，pp. 14–15 limitations；DOI `10.1109/TPAMI.2010.126` |
| Sankaranarayanan et al., **Specular Surface Reconstruction from Sparse Reflection Correspondences** | 局部 quadric + sparse RC | 未标定环境中的有限物体运动与稀疏反射对应 | 镜面曲面／局部二次曲面 | 无 | 将 RC 关系线性化并用 eigen/SOCP 求解 | 与“稀疏反射对应恢复曲面”高度直接；相机运动、软环、GS 参数化是待证差异 | CVPR 2010，Abstract，§§2–4；DOI `10.1109/CVPR.2010.5539826` |
| Ref-NeuS / SSR-GS | neural SDF / GS | 将反射／高光视为不可靠光度并降权或分离 | SDF/mesh 或 GS surface | 非核心／外观分支 | 负证据：抑制反射对 geometry 的伤害 | 本稿必须证明“正 RTC”优于仅降权，而非只是更复杂的 mask | 稿件 R8–R9、§E2；独立检索记录中的相应全文／预印本 |
| **N01 GlossyGS** | hybrid implicit-explicit glossy GS | material priors、normal-map prefilter、PBR inverse rendering | reflective surface/GS，可导 mesh | PBR maps | 多先验与预滤波提升光泽逆渲染 | PBR maps、材质先验、反射区处理和资产输出重合 | 独立证据矩阵 C12；碰撞登记 N01，TVCG 正式全文 |
| **N02 GS-2DGS** | 2DGS + foundation depth/normal priors | reflective-object geometry/material/env 联合恢复 | 2DGS surface/mesh | material + environment | 用基础模型几何先验稳定反射物体 | 反射区几何、PBR 分解、2DGS 底座重合；RTC 是候选差异 | 独立证据矩阵 C14；N02，CVPR 正式全文 |
| **N03 Introducing Unbiased Depth into 2DGS** | 2DGS + depth convergence/correction | 明确建模高光引发的 Gaussian 下陷与孔洞 | TSDF mesh／surface depth | 无 | 直接修复由高光造成的深度偏置 | 与“高反射几何改善”主张直接竞争；需证明非等价于 depth correction | 独立证据矩阵 C25，§§3.2–3.5；N03；DOI `10.1111/cgf.70252` |
| **N04 Spec-Gloss Surfels** | 2D Gaussian surfels + deferred PBR | specular-glossiness、HDR env、normal/delight priors | surfel surface/mesh 候选 | diffuse/specular/glossiness/env | 面向高光物体的 deferred surfel inverse rendering | PBR 参数、HDR、先验、反射表面输出重合；无 RTC 是差异 | 独立证据矩阵 C15；N04，WACV 正式全文 |
| **N05 Ref-Gaussian** | 2DGS + deferred split-sum + TSDF/BVH | material-aware normal propagation、reflection visibility、近似 interreflection | TSDF mesh + reflective surface | Disney-like PBR maps | 逐像素材质聚合与 mesh visibility | 与 normal、mesh、BVH、PBR、互反射最接近；RTC/gate 必须单独证明 | 独立证据矩阵 C24，§§3–4、App. A.1；N05；arXiv `2412.19282` |
| **N06 GeoSplatting** | optimizable FlexiCubes mesh + mesh-to-GS adaptor | mesh normal、BVH transport、microfacet/env | 显式可优化 mesh | BRDF + environment | geometry-guided GS-PBR 端到端联合优化 | 几乎覆盖 mesh-aware GS-PBR 与 BVH；本稿资产链不能据此称新 | 独立证据矩阵 C23；N06，ICCV 2025 §3 |
| **N07 Gaussian Splatting with Discretized SDF** | 2DGS + explicit discretized SDF | PBR / relightable surface | SDF/mesh | PBR asset | 用 per-Gaussian sampled discretized SDF 连接 GS、surface 与 PBR | SDF 耦合、mesh、PBR 资产均重合 | 独立证据矩阵 C11；N07，ICCV 正式全文 |
| **N08 IRGS** | 2DGS + Gaussian ray tracing + deferred shading | 完整 rendering equation、Monte Carlo interreflection | 2DGS surface/mesh 候选 | BRDF + lighting | 更完整的物理传输与 interreflection | 本稿近场传输/PBR 若无更严格模型不能称领先；RTC 是不同问题 | 独立证据矩阵 C10；N08，CVPR 正式全文 |
| **N09 DeferredGS** | GS G-buffer + SDF-distilled normals | deferred shading、prebaked shadow | GS/SDF-guided geometry | albedo/roughness/specular/env | 先聚合属性再逐像素着色 | deferred PBR、SDF normal 与解耦重合 | 独立证据矩阵 C09；N09；DOI `10.1109/TPAMI.2025.3560933` |
| **N10 R3DG** | 3DGS + per-Gaussian normal/BRDF/incident light | BVH point ray tracing、direct/indirect light | Gaussian geometry | BRDF + lighting | point-based 可重光照逆渲染 | per-Gaussian PBR、BVH、incident light 重合 | 独立证据矩阵 C08；N10，ECCV 2024 全文 |
| **N11 GS-IR** | 3DGS inverse rendering | depth normals、AO baking、environment | Gaussian geometry | albedo/metallic/roughness/normal/AO/env | 快速 GS 材质/光照分解与编辑 | PBR maps、normal 和遮挡烘焙重合 | 独立证据矩阵 C07；N11，CVPR 2024 全文 |
| **N12 GaussianShader** | 3DGS + shortest-axis/residual normals | GGX direct specular + diffuse + residual SH | reflective GS surface | shader parameters，非完整资产 | 将 shading function 放进 GS | 反射方向、GGX、法线一致性重合；无正对应约束 | 独立证据矩阵 C06；N12，CVPR 2024 §§3.2–3.4 |
| **N13 GlossGau** | 2DGS + ASG microfacet NDF | anisotropic glossy inverse rendering | surfel geometry | glossy BRDF 参数 | 高效 ASG 高光表示 | 若本稿扩展各向异性高光会重合；当前 RTC 不同 | 独立证据矩阵 C13；N13，预印本全文 |
| **N14 Factored-NeuS** | neural SDF + staged inverse rendering | geometry/material/light/indirect factorization | SDF/mesh | material + lighting | 分阶段防止高光被吸收为错误几何 | 与“控制外观容量保护几何”的因果主张重合 | 独立证据矩阵 C16；N14，CVPR 正式全文 |
| **N15 NeRO** | neural SDF + microfacet BRDF | direct/indirect light、camera reflection model | SDF/mesh | albedo/roughness/metalness/light | reflective-object 全链路逆渲染 | 数据、PBR、反射相机模型和 geometry/material 分解重合 | 独立证据矩阵 C18；N15，TOG 2023 全文 |
| **N16 3D Gaussian Splatting with Deferred Reflection** | 3DGS G-buffer + per-pixel deferred reflection | normal propagation、environment reflection | Gaussian geometry | reflectance/env parameters | 延迟反射避免 per-Gaussian 混合伪影 | deferred reflection、normal、env 重合；无 RTC/gate | SIGGRAPH 2024，arXiv **`2404.18454`**，§§3.1–3.4；碰撞登记 N16 的旧 ID 需纠正 |
| **N17 MaterialRefGS** | reflective GS / 2DGS ray tracing | multi-view consistent material inference、反射区先验、间接辐射 | reflective Gaussian surface | multi-view material maps | 用跨视图 photometric variation 约束材质一致 | 反射置信度、多视图一致性、material maps 重合 | N17；NeurIPS 2025 官方摘要，arXiv `2510.11387`；需全文补核 |
| **N18 RAGS** | roughness-aware reflective GS | roughness-aware blending/geometry coupling | reflective surface reconstruction | PBR 候选 | 以 roughness 调节反射物体的几何优化 | 若本稿用 roughness/opacity 门控会高度重合 | N18；2026 出版社摘要，PII `S0950705126005812`；全文证据受限 |
| **N19 GIP-GS** | two-stage geometry/appearance GS | glossy-region detection、region-specific normals、gated appearance | GS surface | gated appearance | 分区门控以解耦 glossy geometry/appearance | 与 (p_{\rm ref})、分区几何约束和外观门控同构风险 | N19；2026 出版社预览，PII `S0893608026001152`；卷期待核 |
| **N20 RTR-GS** | GS + forward radiance transfer/deferred reflection | 高频反射／低频传输分解、BRDF/light | Gaussian geometry | BRDF + lighting | transfer 与 reflection 的频率分解 | 与 (T_\xi+\epsilon_\psi) 的传输/残差分解重合 | N20；arXiv `2507.07733`，预印本证据 |
| **N21 GOGS** | 2D surfel + foundation geometry priors | Monte Carlo rendering equation、anisotropic specular | surfel surface | anisotropic material/light | 先验 + 2DGS ray tracing + 各向异性高光 | 覆盖多个外围组合，进一步压缩本稿到 RTC/gate | N21；arXiv `2508.14563`，预印本证据 |
| **N22 RGS-DR** | 2D surfel + deferred rendering | cube mipmap / reflective inverse rendering | reflective surfel surface | PBR/env | 高效 deferred PBR 与预滤波环境 | 与 split-sum、prefilter、2DGS-PBR 重合 | N22；arXiv `2504.18468`，预印本证据 |
| **N23 MaterialClusterGS** | GS + shared BRDF prototypes/spatial material field | prototype palette 缓解 per-splat 欠约束 | Gaussian geometry | clustered/shared BRDF + env | 用共享材质原型减少分解自由度 | 与稿件低秩／规范／材质容量控制可能重合 | N23；arXiv `2606.09018`，截止日前预印本摘要 |
| **N24 GS-ID** | GS inverse decomposition + adaptive light aggregation | spatially varying illumination、diffusion material priors、shadow | Gaussian geometry | material + local illumination | 自适应局部光聚合与材质先验 | 与空间光照、材质先验、阴影分解重合 | N24；ICCV 2025 CVF 正式页／摘要，全文端点待补核 |

**最低新颖性判断：当前未通过。** 可以保留的条件性判断是：若作者把 RTC 改写为合法的流形向量残差，证明局部谱在去除规范后能区分可观／退化三维配置，并证明自动 cycle 在未知环境中提供高 precision 且非平凡 coverage 的边，同时优于强反射降权与直接近邻基线，则“软离散反射环 + 信息谱梯度门控”可能达到独立贡献标准。PBR、mesh、UV、BVH、deferred shading、SDF/GS 耦合或“高光改善几何”均不能再被单独计为贡献。

## 8. Technical Soundness

| 审核轴 | 当前状态 | 评审结论 |
|---|---|---|
| 方程与维度 | **不通过** | 标量 (1-r_a^\top r_b) 与 (\mathbb R^{2E}) Jacobian 不一致；近场标量范数亦丢失向量结构；不确定性 NLL 参数化错误。 |
| 梯度流 | **不通过** | `full photo` 仍经 renderer 依赖 (\theta_g)；离散 BVH/mesh/UV/kNN 路径未定义。 |
| 可微性 | **不通过** | first-hit 与 visibility 切换、周期 mesh 提取、UV 和候选图更新未说明 detached 或 surrogate。 |
| 局部可观测性 | **不通过** | 当前标量方向残差在正确解处一阶退化；阻尼与去规范操作未形式化。 |
| 三维几何耦合 | **不通过** | 独立 normal 可吸收 RTC；二维单参数曲率不能证明 3D 位置/曲率可观。 |
| circular observability gate | **不通过** | 当前几何/外观参与对应与 cycle 证据生成，再由同一证据监督当前几何，缺少独立观测锚。 |
| gauge / identifiability | **部分意识到，未解决** | 曝光、光照、材质全局规范有讨论，但 spatially varying material/light/transport、normal-position 与 BRDF 冗余仍存在。 |
| 远／近场 | **不通过** | (q_{ab}) 未定义，near hit 对遮挡、多次反射、rough lobe 不稳定；建议先限定 far-field。 |
| mesh/PBR 资产 | **不通过** | UV seam、uncertainty、bake gradient 与物理验证均未闭合；闭环不是正确性证明。 |
| 复杂度 | **证据不足** | 没有三维实现的时间／显存／谱稳定性数据。 |

二维 sanity check 的数值本身可由公开代码复现：clean case 与手工抑制一条错误边时，一维曲率网格搜索回到真值附近；常量环境时 gate 关闭。这最多说明“在预先把法线写成单一曲率函数、且已知哪条边错误”的构造中，加权角度约束能识别该标量。代码第 121–123 行在 `has_false_match` 时直接将已知错误边权重改为配置值 0.03；第 81–90 行以一维总损失的二阶有限差分作为 information。它没有实现稿件的自动三视图 cycle，也不是 (J^\top WJ) 的多参数谱，更不能支持三维 GS、mesh 或 PBR 结论。

## 9. Experimental Adequacy

| 论文主张 | 所需实验 | 当前设计是否覆盖 | 缺失内容 | 不执行时可得出的最强结论 |
|---|---|---|---|---|
| CL1：未知环境中可获得可信软 RTC | 带 GT reflection ID 的 far/near 合成数据；PR、recall、accepted coverage、calibration；重复/常量环境与错误几何反例 | **部分**：E1 有合成与 precision kill 条件 | descriptor/cycle 算法未定义；无 recall/coverage；0.60 precision 门槛过低且可被拒绝全部边规避 | 只能说真实图像中可能存在可匹配反射，不足以说算法能找到它 |
| CL2：谱门控识别几何可观性 | 合法向量残差的 analytic/autodiff/FD Jacobian；3D rank/nullspace；谱与真实 geometry gain 的 calibration | **形式上有 E3，实质未覆盖** | 当前残差一阶退化；无规范投影、单位缩放、参数重参数化测试 | 只能说一维损失曲率在构造例中为正，不能说三维 gate 有效 |
| CL3：RTC 改善 geometry 而非仅 normal/appearance | oracle correspondence 的 3D patch/object；normal-only、position-only、integrability、full-photo detach 对照；Chamfer/curvature/normal 联合指标 | **部分**：E2 有 oracle 思路 | 无 3D pilot；无 normal 吸收诊断；无明确 effect size/non-inferiority margin | 只能说“值得测试反射残差”，不能声称几何改善 |
| CL1+CL2 优于简单降权/硬过滤 | Ref-NeuS/SSR-GS 风格降权、mask deletion、hard threshold、robust loss、Unbiased Depth、GS-2DGS 等公平比较 | **部分** | 缺直接 2025–2026 基线；gate 本身未定义；预算/先验不匹配风险 | 最多比较同一底座的若干自建变体，不能支持 SOTA 或机制优越性 |
| CL4：远近场统一有效 | 分层 far-only、near single-hit、遮挡切换、多 bounce、roughness sweep；(q) calibration | **否/仅计划名称** | 生成模型、q、hit gradient、GT transport 均缺 | 只能保留为未来扩展假设 |
| CL5：PBR/资产闭环有效 | GT BRDF/env、novel-light relighting、standard renderer round-trip、UV seam/tangent/mipmap 检查、uncertainty calibration | **部分**：E4 有 geometry upper bound 和若干逆渲染基线 | 缺直接 asset/PBR GS 近邻；NLL/UV 公式错误；闭环与物理正确混淆 | 只能输出一个可重渲染的内部资产候选，不能声称物理材质或标准资产质量 |
| 方法可扩展 | 3D prototype 的时间、显存、边数、Jacobian 维度、谱更新频率、失败率 | **否** | §复杂度无实测；二维代码不代表 renderer | 不能判断实验预算或实际可运行性 |
| 2D sanity 支持核心机制 | 自动 cycle、同一残差的 gate、至少多参数可观/退化例 | **否** | 错边权重人工给定；一维二阶差分替代谱；法线—曲率关系硬编码 | 仅是构造性单参数 sanity check，不能作为 3D 证据 |

建议的最小顺序是：

1. 修复 C2/C4，完成同一残差的 Jacobian 与梯度单元测试；
2. 做 far-field、oracle correspondence、三维局部 patch 的 rank/nullspace pilot；
3. 实现独立的自动 cycle，完成 E1 的 PR/coverage；
4. 仅在前两步通过后做 2DGS/PGSR 物体级 E2/E3；
5. 近场与 PBR/资产 E4 后置，不应与核心可行性验证同时展开。

## 10. Scores

| 维度 | 分数 | 理由 |
|---|---:|---|
| Originality | **3/5** | “软离散 RTC + 信息谱门控”可能有窄新意，但经典 RC 强、现代外围模块拥挤，且尚未形成有效公式。 |
| Technical Quality | **2/5** | 问题意识和审计结构较好；核心残差/Jacobian、梯度图、可微性与 uncertainty 存在实质错误。 |
| Significance | **3/5** | 若成功，可改变高反射表面重建中对高光只降权的惯例；当前可实现性和适用域不明。 |
| Clarity | **4/5** | 结构清楚、失败边界诚实；但多项关键变量和计算图仍未定义。 |
| Reproducibility | **2/5** | 二维原型可复现；三维方法、descriptor、cycle、gate、近场和资产管线不可复现。 |
| Confidence | **5/5** | 已核对冻结稿、公开审计/代码/结果、23 项正文引用、25 篇全文证据与 24 项近邻碰撞登记，并额外核验经典 RC/specular-flow 与 N16 元数据。 |
| Overall | **3/10** | 有潜力的研究问题与概念框架，但核心数学和算法定义尚未达到可实验验证的稳定状态。 |

## 11. Decision

**MAJOR_REVISION**

阻断项：**C1–C9 全部阻断 READY_FOR_EXPERIMENTS**。其中最先必须解决的是 C2（残差—谱一致性）、C3（非循环的对应/环构造）、C4（真实梯度图）和 C5（三维几何自由度可观测性）。这些问题未解决前，扩大数据集、增加基线或执行 PBR 资产实验不会补足核心证据。若作者完成上述推导与最小三维 pilot，且自动 cycle 在非平凡 coverage 下通过 E1，再进入完整 E2–E4 是合理的；当前不建议直接开展大规模实验。

### 状态机语义校正

本报告首次落盘时曾将 Decision 写为 `BLOCKED_PENDING_EVIDENCE`。该标签表达了当时 C1–C9 均缺少足以支持 `READY_FOR_EXPERIMENTS` 的证据，但不符合本项目预定义的终态语义：`BLOCKED_PENDING_EVIDENCE` 只适用于剩余关键问题只能由真实实验、不可获得全文或其他外部证据解决的情形。当前主要问题并非这种外部阻塞。C1 可通过补全直接近邻定位与收缩贡献边界推进；C2–C7 可通过球面向量残差重推、非循环对应数据流、真实 stop-gradient 计算图、三维局部 patch 的 rank/nullspace 检查、far-field-only 收缩、NLL/UV 修正及玩具／最小三维原型取得实质进展；C8–C9 也可先用分阶段实验协议和最小可运行 3D prototype 闭合。即使个别近期论文全文访问受限，也不是当前所有核心问题无法推进的必要外部依赖。

因此，按终态状态机将本轮决定校正为 **`MAJOR_REVISION`**。这是状态语义修正，不是降低学术标准：Overall 仍为 **3/10**，C1–C9 仍全部阻断 `READY_FOR_EXPERIMENTS`，也不表示作者可以直接开展大规模实验。只有完成前述公式、算法和最小原型修订并通过相应 go/no-go 检查后，才应重新判断是否进入完整 E1–E4。
