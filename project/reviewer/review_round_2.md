# Round 2 独立复审报告

本报告仅评审 Round 2 候选接口及其进入正式实验前的完备性。证据基线包括 Round 1 审稿、作者逐点回复、Round 2 稿件、四份共享状态文件、Round 2 全部源代码／测试／TDD／调试记录／审计／QA、100 条论文清单、98 条 BibTeX、直接邻近审计与独立逆向检索。复审者在独立进程中复跑了测试和审计，并新增了未被现有测试覆盖的阈值、门控连线和坐标图边界探针。

## 1. Paper Summary

论文提出一个范围严格受限的 glossy surface reconstruction 候选框架：CL1 从冻结的 linear-RGB patch 与 observation mask 构造三视图 reflection-identity cycles；CL2 将属于同一六参数 Monge surface owner、但各有独立环境方向 nuisance 的多个 identities 堆叠，用中心化球面对数残差

\[
z_g=P_g e_g
\]

统一定义 RTC 损失、Cauchy 权重和 Jacobian，再用结构秩／条件数门与固定物理尺度、角噪声白化后的绝对信息门决定是否允许 RTC 几何更新。Round 2 已实质修复 exact-solution 可移奇点、same-residual 一致性、单三环秩上界、多个 identity 的联合满秩、self-column equilibration 消幅问题，并提供有界图构建与 NumPy surface-Gaussian smoke。

但是，当前 G0b 是多个可运行部件的并置审计，而不是“已接受 detector cycle → CL2 gate → 同一个 RTC 优化目标 → geometry gradient”的闭合执行图。新增边界探针还发现：概率低于预注册接受阈值的 cycle 仍会进入 RTC grouping；接受阈值不在 detector scientific signature 中；固定对角参数尺度下，等价 Monge chart 旋转会翻转绝对信息门。再加上 owner／anchor 的 oracle 接口、官方 2DGS/CUDA seam 尚未验证，以及最新直接邻近 Ref-DGS 未进入清单与基线，本轮不能进入正式 G1–G4。

## 2. Claimed Contributions

1. **CL1：observation-only reflection identity。** 唯一冻结的 5×5 linear-RGB patch detector，经 mutual top-1、相似度／margin、三视图闭环与冻结 logistic calibrator 产生候选 identity 及置信度。
2. **CL2：same-residual、gauge-free、noise-aware gate。** 每个 identity 以自己的 \(q_g,B_g,P_g,W_g\) 消去二维公共环境方向 nuisance；多个 identities 只通过共同 surface owner 联合。
3. **结构与绝对信息的双门。** 先检查理论秩上界、数值秩和条件数，再检查固定参数尺度和固定角噪声下的最小信息特征值。
4. **因果梯度路由。** full-photo 分支对全部 geometry state 停止梯度；low-photo 与被 gate 接受的 RTC 才能更新许可的 geometry blocks。
5. **预注册验证路径。** G0a/G0b 只作机制审计；G1 是固定 2DGS 的 oracle pilot，G2 验证 detector，G3 比较同主干控制与外部基线，G4 仅审计可选资产。

这些贡献均仍是候选主张。论文已正确声明 information matrix、最小特征值、PBR、reflection decomposition、gradient gating、mesh/UV/BVH 及资产导出本身不是新意。

## 3. Strengths

1. Round 2 对 C2、C10、C11 的修订是实质性的：loss、weight 与 Jacobian 现在确实来自同一 \(z=P e\)；exact solution 的解析／前向双数／有限差分一致；单三环秩上界 4 被断言；三组独立 nuisance 可联合达到秩 6。
2. 论文诚实地区分机制 fixture 与科学实验，并明确写出当前不支持真实 identity、物体级 geometry、官方 2DGS/CUDA backward、PBR、GPU 可扩展性或基线优势。
3. fixed parameter scales 与 fixed angular-noise whitening 恢复了绝对幅度响应；将 \(J\) 缩小 \(10^{-3}\) 或增大噪声确实可关闭绝对门。
4. detector 的公开 builder 不接收 geometry、renderer 或 RTC residual；mask provenance 也从“detach 当前 geometry visibility”收紧为冻结 observation mask。
5. 图构建实现使用 bounded blocks、互惠边、邻接 join、确定性去重和显式预算，且机制 fingerprint 在独立进程间稳定。
6. G1–G3 的停止规则、同主干简单控制、监督条件分层、scene-level bootstrap 与“不可运行不等于劣势”均比 Round 1 更严谨。
7. 引用机械完整性良好：稿件 39 个 BibTeX key 全部存在；BibTeX 98 条无 key 重复且括号平衡；inventory 100 条无 ID／标题重复，其中 98 条 verified、2 条 single-source。

## 4. Major Concerns

### C1 — 文献边界大幅改善，但 2026 直接邻近 Ref-DGS 漏检，故重新判为 partially resolved

- **问题：** Round 2 纳入了 RefGaussian、Reflections Unlock、RT-Splatting、PolarGuide-GSDR，并正确压缩了 novelty claim；SSR-GS 也已在 P057 与正文中。但截至 2026-07-17 的逆向检索发现 Ref-DGS（arXiv:2603.07664，SIGGRAPH 2026）不在 100 条 inventory、98 条 BibTeX、direct-neighbor audit 或 G3 基线中。该文明确以 geometry Gaussians 与 local reflection Gaussians 解耦近场反射和表面几何，并声称稳定 surface reconstruction；它不等同于本文的 observation-only identity gate，却是最直接的“反射—几何解耦”同期对手。[Ref-DGS 官方 arXiv 页面](https://arxiv.org/abs/2603.07664)
- **重要性：** 漏掉最新直接邻居不会自动否定窄 CL1+CL2 新颖性，但会使“当前最接近工作”“必需基线”和概念差异不完整，尤其 Ref-DGS 的立场是把反射 appearance 从 geometry primitive 中分离，而本文试图把被验证的 reflection identity 重新作为几何正证据。
- **稿件位置：** Related Work；直接邻近表；G3 baseline list；<code>paper_inventory.csv</code>、<code>verified_references.bib</code>、<code>direct_neighbor_audit_round_2.md</code>。
- **所需修改：** 将 Ref-DGS 加入 inventory/BibTeX/直接邻近审计/正文；逐项比较 representation、输入监督、近／远场范围、是否产生 reflection identity、是否以反射作正几何信息、geometry/material 输出；把它加入 G3 的兼容性审计，若输入假设不兼容则预先记录而非强行比较。接受标准是上述四处闭合且不使用“首次 reflection–geometry disentanglement”类宽主张。
- **类型：** novelty / citation / experimental design。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 这是可在不运行正式实验的情况下修复的邻近边界缺口。

### C2 — same-residual 与 exact-solution 已解决

- **问题：** Round 1 的 raw residual／projected residual 混用与 exact-solution 除零均已修复。当前目标、Cauchy 权重、权重导数和 Jacobian 都由 \(z_g=P_ge_g\) 产生；小角级数覆盖 \(r=q\)。
- **重要性：** 这是 CL2 数学语义成立的必要条件；独立复跑支持修订正确。
- **稿件位置：** Method 的 spherical residual、unique RTC objective 与 G0a；<code>stable_rtc.py</code>；对应测试。
- **所需修改：** 无新的核心方法修改。保留公共切空间 shift 下 loss、weight、Jacobian 不变，以及 exact-solution 三路一致的回归测试。
- **类型：** resolved fundamental / method。
- **是否阻止 READY_FOR_EXPERIMENTS：** **否。** C2 判定 **resolved**。

### C3 — 唯一 detector 已定义，但 GT-eligible coverage 与接受语义尚未成为闭合接口

- **问题：** extractor、patch、mask provenance、候选规则、logistic 参数及 freeze provenance 已唯一化，这是明显进步。然而 <code>evaluate_detector</code> 的 GT-eligible denominator 由调用者直接提供，项目中没有从 scene annotation 唯一生成 eligible opportunities 的实现或审计；因此“recall/GT coverage”仍可因分母构造不同而改变。真实 calibrator 的经验有效性可以留给 G2，但 scientific evaluation interface 不能留到看见结果后才定义。
- **重要性：** proposal acceptance 不能替代 GT coverage。若 eligible 区域、遮挡、不可见环境特征和跨物体机会的计数规则未冻结，reject-most 策略仍可能显得有高 precision。
- **稿件位置：** CL1 detector；G2；<code>frozen_detector.py</code> 的 evaluation API；response C3。
- **所需修改：** 实现从固定 GT scene schema 生成 eligible identity opportunities 的确定性函数，冻结 visibility／occlusion／跨物体／重复环境的计数规则，并用 reject-all、accept-all、重复环境和跨物体 fixtures 验证 coverage 分母。G2 的真实数值仍可留待正式实验。
- **类型：** method / evaluation-interface evidence。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 缺失的是真实实验之前即可冻结的测量定义。

### C4 — NumPy renderer seam 有效，但官方 2DGS/CUDA 因果 seam 未闭合

- **问题：** 新 smoke 的确经过 pinhole projection、旋转 anisotropic footprint、sigmoid opacity、stable depth sort 和 alpha compositing，且不是直接返回零；但实现自报范围为 <code>numpy_dual_surface_gaussian_smoke_not_official_2dgs_cuda</code>。它没有执行官方 2DGS rasterizer、cache、densification 或 custom CUDA backward。
- **重要性：** CL1+CL2 的因果主张要求 full-photo 对实际训练主干的所有 geometry state 都为零梯度。Python/NumPy seam 不能排除真实 kernel 或缓存绕过 stop-gradient snapshot。
- **稿件位置：** gradient routing、G0b、Limitations 第四点；<code>surface_gaussian_smoke.py</code>。
- **所需修改：** 在冻结 commit 的官方 2DGS 上完成最小 preflight：对 mean/position、scale、rotation、opacity、surface/normal、visibility/sort/cache/densification state 注册 hooks，并以固定 snapshot 的 autograd 与有限差分验证 full-photo 为零、low-photo 与被接受 RTC 的许可块非零；记录 custom backward 与刷新时序。无需先报告物体级效果。
- **类型：** method / implementation evidence。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。**

### C5 — 多 identity 的代数连接已成立，但 owner 与 anchor 仍是 oracle seam

- **问题：** 三个独立三环堆叠为同一六参数 owner 后可达秩 6，修复了 Round 1 的维度断裂。但 G0b 直接提供 oracle cameras、owner、UV 和 anchors；生产流程没有实现从冻结 2DGS snapshot 到 deterministic local owner 的映射，也没有实现 manuscript 所述 anchor mean、antipode 与 chart-dispersion rejection。所谓“预注册 chart dispersion”没有数值阈值。
- **重要性：** CL1 只产生 cycles；CL2 能否接收非 oracle 的 local system 取决于 owner assignment 与每个 identity 的 \(q_g,B_g,P_g\)。缺失 seam 会允许人工挑选互补 identities 或有利 chart。
- **稿件位置：** identity 定义、\(q_g\) 规则、CL1 builder、算法步骤 3、G0b limitations；<code>multi_identity.py</code>。
- **所需修改：** 在冻结 2DGS snapshot 上实现唯一 owner assignment、anchor mean、数值化 dispersion／antipode rejection 与冲突 fallback；新增由 detector accepted cycles 直接生成 owner groups 和 anchors 的非 oracle synthetic integration test，并审计重复节点、mixed owner、missing anchor 和 refresh snapshot。
- **类型：** fundamental / method / integration。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。**

### C6 — far-field/single-bounce 范围问题已解决

- **问题：** near-field first-hit、BVH、多次反射与 learnable transport residual 均未重新进入核心；标题、方法与 limitations 保持远场、单次、窄瓣范围。
- **重要性：** 消除了生成模型不一致；范围虽窄但诚实。
- **稿件位置：** Abstract、Introduction、core inputs/outputs、Limitations。
- **所需修改：** 无。任何未来 near-field 恢复必须作为新模型重新评审。
- **类型：** resolved scope issue。
- **是否阻止 READY_FOR_EXPERIMENTS：** **否。** C6 判定 **resolved**。

### C7 — NLL、UV 与资产主张已解决

- **问题：** 概率 NLL、epistemic dispersion、per-corner UV 与 post-hoc asset 范围在 Round 2 未回退；material/light/mesh/UV/PBR 均不再冒充 CL1/CL2 输出。
- **重要性：** 保持科学主张与可选资产审计分离。
- **稿件位置：** outputs、G4、Limitations。
- **所需修改：** 无核心修改；未来 G4 必须继续分开报告 closure、GT material/light、seam 与 portability。
- **类型：** resolved method/scope issue。
- **是否阻止 READY_FOR_EXPERIMENTS：** **否。** C7 判定 **resolved**。

### C8 — G1–G3 架构改善，但唯一可执行协议仍不完整

- **问题：** 主干已唯一为 2DGS，G1 固定六个 scene/object、18 runs、scene-level bootstrap、RTX 4090 与 10% refresh budget；但“两种路径追踪物体族”仍没有对象／scene ID、数据生成器版本、相机／环境 split、训练步数、optimizer、学习率、初始化、mask 文件、官方 2DGS commit 和 seed mapping。G3 又未纳入 Ref-DGS。
- **重要性：** 这些不是最终效果数据，而是避免结果出现后选择配置所需的预注册执行合同。六个独立单位本身也只适合 go/no-go pilot，不支持强外推。
- **稿件位置：** G1、G2、G3、实验预算；revision history C8。
- **所需修改：** 提交 machine-readable frozen manifest，至少含 scene/object IDs、生成器与资产 hash、camera/environment splits、2DGS commit/config、steps/optimizer/LR、mask provenance、seed mapping、metric scripts、failure budget 与硬件；将 G1 明确为低功效 pilot，所有 CI 仅作 go/no-go。
- **类型：** method / experimental design / reproducibility。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。** 这是协议冻结问题，不要求先得到科学结果。

### C9 — 有界图与 CPU 预算已部分闭合，生产规模路径未闭合

- **问题：** bounded similarity blocks、mutual edges、adjacency join、owner grouping、candidate/edge/cycle/group counts、内存与 refresh ratio 均已实现，明显优于 Round 1。独立复跑中 fingerprint 稳定，但 refresh ratio 在两进程分别约为 0.00254 与 0.00260，说明 timing 不是 fingerprint；当前 32 点／视图、低维 NumPy fixture 也不是拟运行的真实 descriptor density 或 GPU path。
- **重要性：** G1 的 10% kill rule针对官方训练 window。小型 CPU fixture 能证明复杂度图不是全对全物化，却不能证明实际 detector→owner→gate refresh 在主干上可运行。
- **稿件位置：** complexity、G0b、G1 budget；<code>frozen_detector.py</code>、<code>run_round_2_audit.py</code>。
- **所需修改：** 在官方 2DGS preflight 中使用预注册 descriptor dimension、真实 mask 点密度和 owner mapping，报告峰值 GPU memory、candidate/edge/cycle/group 分布、refresh wall-clock／100-step window、fallback rate；scientific fingerprint 只含决定科学输出的参数，timing 单独记录。
- **类型：** method / implementation evidence / scalability。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。**

### C10 — 绝对幅度问题已修复，但物理尺度尚未跨 chart 定义

- **问题：** current-\(J\) column equilibration 已删除，参数尺度与角噪声固定，弱化 \(J\) 和增噪能关闭门，故 Round 1 的核心反例已修复。但 \((x,y)\) Monge chart 的 origin、orientation、patch extent 与参数 prior covariance 的变换律没有完整规定。
- **重要性：** 固定数值尺度只有在坐标图唯一或 covariance 随重参数化协变时才具有物理意义。否则同一物理 surface 可因 chart 选取不同得到不同最小信息。
- **稿件位置：** absolute information gate、fixed parameter scales、surface owner/chart 定义、Limitations 第三点。
- **所需修改：** 冻结 metric orthonormal chart 的原点、轴方向、单位和 patch extent，或显式给出参数／prior covariance 在 chart 变换下的协变规则；然后加入旋转、平移与单位改变的物理等价性测试。
- **类型：** fundamental / method。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。**

### C11 — 单三环秩与六参数门的维度矛盾已解决

- **问题：** 单三环理论上界 4、数值秩 4 且必定 fallback；多个具有独立 nuisance 的 identities 只在共同 owner 上堆叠，三组互补 identities 达到联合秩 6。实现还断言 required rank 不超过 residual-subspace 上界。
- **重要性：** CL1→CL2 在代数维度上不再自相矛盾。真实 detector 是否产生互补 identities 是 G1/G2 的科学问题，不应与维度正确性混淆。
- **稿件位置：** multi-identity system、structural gate、G0b；<code>multi_identity.py</code> 与测试。
- **所需修改：** 无新的维度公式修改；保持单三环关闭与多 identity 独立 nuisance 的回归测试。owner/anchor 执行问题由 C5 追踪。
- **类型：** resolved fundamental / method；future empirical evidence。
- **是否阻止 READY_FOR_EXPERIMENTS：** **否。** C11 判定 **resolved**。

### C12 — 新问题：预注册接受阈值被 RTC grouping 绕过，且未进入 scientific signature

- **问题：** 稿件规定 \(p_g=\sigma(8c_g-6)\) 且 \(p_g\ge0.8\) 才接受。代码的 <code>build_cycles</code> 返回所有 cycles；<code>evaluate_detector</code> 只在计算指标时应用 <code>accept_threshold</code>；<code>groups_from_cycles</code> 又直接消费所有 cycles，没有阈值参数。新增 probe 构造三条 cosine 均为 0.9 的 cycle，得到 raw score 0.9、\(p=0.7685248<0.8\)：accepted count 为 0，但 RTC group count 为 1。把 threshold 改变后 detector signature 也不变。
- **重要性：** 这使“未被 detector 接受的 identity 不得更新 geometry”在实现中为假，并允许改变科学门限而不改变 provenance fingerprint。
- **稿件位置：** CL1 概率接受式、algorithm steps、G0b；<code>frozen_detector.py</code>、<code>multi_identity.py</code>、detector signature。
- **所需修改：** 在任何 owner/group/RTC 构造之前生成 immutable accepted-cycle list；下游只能消费该 list。将 <code>accept_threshold</code>、calibrator slope/intercept/freeze ID、similarity/margin/top-k、patch/mask provenance 纳入 scientific signature。新增上述 \(c=0.9\) 边界回归：指标拒绝后 group 必为空，gate 不得被调用。
- **类型：** fundamental implementation bug / provenance。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。**

### C13 — 新问题：G0b 没有验证 gate 对 RTC 优化梯度的控制

- **问题：** <code>run_round_2_audit.py</code> 一边计算 detector/groups/gate，另一边独立调用 renderer smoke；<code>render_loss_and_gradients(state, branch, target, target_pixel, focal_length, finite_difference_step)</code> 不接收 gate 或 accepted identities。新增 probe 中 single-triplet gate 为 closed，但独立 RTC branch 仍产生 position gradient 2.132。所谓 end-to-end test 只同时断言 gate 指标与 renderer 指标，没有断言关闭 gate 时 RTC gradient 必为零。更关键的是 smoke 的 RTC loss 是 toy quadratic，不是前面 \(z=P e\) 定义的同一个 RTC objective。
- **重要性：** 论文的核心执行语义不是“门和梯度都存在”，而是“只有通过同一门的同一 RTC residual 才产生许可 geometry gradient”。当前 G0b 未测试这条因果边。
- **稿件位置：** algorithm steps 4–6、G0b 标题与结果；<code>run_round_2_audit.py</code>、<code>surface_gaussian_smoke.py</code>、<code>test_end_to_end_g0b.py</code>。
- **所需修改：** 建立单一 optimizer API：输入 accepted owner group 与 gate decision，RTC loss 必直接由相同 \(z,W,J\) 构造；closed gate 返回严格零 RTC geometry gradient，open gate 的 autograd/FD gradient 与同一目标一致。至少测试 single-triplet closed、weak-information closed、multiidentity open 与 rejected-cycle absent 四条路径。
- **类型：** fundamental / integration / test adequacy。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。**

### C14 — 新问题：等价 chart 旋转可翻转绝对信息门

- **问题：** 独立 probe 对同一物理 quadratic Monge patch 作 45° tangent-frame 旋转，而保持稿件固定的 diagonal parameter standard deviations。最小绝对信息从 0.133333 降至 0.066667；在 \(\lambda_{\rm abs}=0.1\) 时 gate 从 pass 翻为 fail。结构秩不变，变化来自二阶参数 \((a,b,c)\) 在旋转下混合，而固定对角 scale 没有随坐标变换。
- **重要性：** 这是 C10 在非标量重参数化下的新边界反例。若 chart orientation 是任意计算约定，gate 不能对物理上相同的 surface 给出不同决定。
- **稿件位置：** Monge parameterization、切空间基、fixed parameter scales、absolute gate。
- **所需修改：** 二选一：定义 surface owner 唯一 canonical tangent frame 并证明 refresh 稳定；或用 full prior covariance／metric tensor 随 Monge 参数变换，使 whitened information 对允许的 chart 旋转不变。验收测试必须覆盖 45° 旋转、轴交换、合法原点平移，并证明 gate 决定不变。
- **类型：** fundamental / coordinate invariance。
- **是否阻止 READY_FOR_EXPERIMENTS：** **是。**

**稳定轨迹总表：** C1 partially resolved/reopened；C2 resolved；C3 partially resolved；C4 partially resolved；C5 partially resolved；C6 resolved；C7 resolved；C8 partially resolved；C9 partially resolved；C10 partially resolved；C11 resolved；新增 C12 unresolved、C13 unresolved、C14 unresolved。C1、C3–C5、C8–C10、C12–C14 继续阻止 READY_FOR_EXPERIMENTS。

## 5. Minor Concerns

1. <code>detector_signature</code> 还应明确区分 scientific parameters 与 performance-only block size；后者可不改变结果 fingerprint，但必须另有 runtime/config hash。
2. G0b 的 condition number 4166.28 与 minimum information 0.00308 只在故意宽松的机制阈值下通过。稿件已说它们不是 G1 阈值；表格和日志也应给阈值加 <code>mechanism_only</code> 命名，避免被二次引用为校准证据。
3. G0b one-hot-like fixture 的 precision/coverage 为 1 不应列在与 G2 同名的“detector quality”字段中；建议改名为 <code>fixture_join_consistency</code>。
4. 运行时间有系统噪声；refresh ratio 不应进入跨机 fingerprint，也不应报告过多小数位。保留硬件、进程预热、重复次数与分位数。
5. “owner 可以由当前基础表面给出”需要说明 owner refresh 是否会在 densification 后重新编号，以及旧 identity 是失效、重映射还是冻结至 window 结束。
6. direct-neighbor audit 说 P093–P096 必须进入 G1 baseline，而稿件将它们放在 G3。建议统一为“G1 仅同主干机制控制，外部直接邻居在 G3”，避免预算歧义。
7. inventory 中 P054/P062 仍为 single-source 且未进入正文/BibTeX，这一排除合理；README 应继续明确其状态。
8. G2 的 calibration scenes 允许“一次替换 logistic 参数和阈值”，但阈值也会改变 accepted set；必须生成新的 freeze ID 和 signature，不能沿用 <code>before_g0b</code>。
9. G1 六个独立 scene/object 的置信区间不可解释为总体精确效应估计；只应执行预注册 go/no-go。
10. Ref-DGS 当前 arXiv 页面给出 SIGGRAPH 2026 DOI 与会议元数据；录入时应以官方记录复核作者、版本和许可，不应只依赖搜索摘要。

## 6. Questions for Authors

1. 为什么 <code>groups_from_cycles</code> 消费全部 proposed cycles，而不是 \(p_g\ge0.8\) 的 accepted cycles？作者预期 threshold 在哪一层成为不可绕过的科学决策？
2. GT-eligible identity opportunity 的唯一枚举单位是什么：environment feature track、三元组、cycle 还是像素区域？遮挡、重复环境与跨物体机会如何进入分母？
3. 从冻结 2DGS snapshot 到 <code>detached_precomputed_patch_id</code> 的唯一 owner assignment 算法是什么？densification 后如何处理 owner identity？
4. manuscript 所称 pre-registered chart dispersion 的数值阈值、单位和估计方式是什么？该阈值是否进入 signature？
5. 切空间轴由 \(q_g\) 生成，而 Monge surface chart 又由 owner 定义；两者的坐标关系是什么？45° surface-chart 旋转为何不应改变绝对门？
6. G0b 中 closed single-triplet gate 为什么仍允许独立 RTC smoke 产生非零梯度？最终 optimizer API 如何证明 gate 与 RTC objective 是同一执行图？
7. 官方 2DGS 的具体 repository/commit、rasterizer version 与 custom CUDA backward 是什么？哪些 cache、sort、visibility 和 densification tensors 属于 stop-gradient snapshot？
8. G1 的两个 object family 和六个 scene/object 的固定 ID 是什么？camera/environment split、训练 config 与 mask 文件何时冻结？
9. Ref-DGS 与本文的概念差异如何表述：它将 near-field reflection 从 geometry Gaussian 解耦，本文则仅在被 identity/gate 验证时把 far-field reflection 当作几何正证据；这一差异将如何形成同假设比较？
10. 若 G2 calibrator 更新 slope/intercept 或 accept threshold，是否会生成全新 provenance、重跑 G0b 并禁止沿用旧 fingerprint？

## 7. Novelty Assessment

经典 specular flow 与 sparse reflection correspondences 已先占“反射含曲面几何信息”和“稀疏反射身份可恢复局部形状”的广义思想。现代 reflective GS 又已覆盖 reflection decomposition、deferred reflection gradients、PBR、normal/material priors、specular-aware gradient gating、polarization guidance 以及局部／全局反射 Gaussian。SSR-GS 明确以 reflection score 降低 reflection-dominated photometric loss，并用 VGGT depth/normal priors稳定几何；Ref-DGS 则把 local reflection Gaussians 与 geometry Gaussians 分开。[SSR-GS 官方 arXiv 页面](https://arxiv.org/abs/2603.05152)；[Ref-DGS 官方 arXiv 页面](https://arxiv.org/abs/2603.07664)

| 论文 | 表示 | 高反射建模 | 几何输出 | 材质输出 | 核心差异 | 潜在重合 | 证据位置 |
|---|---|---|---|---|---|---|---|
| **本文 Round-2 CL1+CL2** | 预定接入 surface-aligned 2DGS + 六参数 local Monge patch | observation-only tri-cycle；独立 nuisance；same-residual 双门 | 候选 surface/geometry | 非核心、仅 post-hoc | 接受的 reflection identities 作为受信息门约束的几何正证据 | 当前 threshold、owner、chart、gate→gradient 尚未闭合 | Round-2 Method/G0a/G0b 与本复审 C12–C14 |
| Shape from Specular Flow | 连续镜面曲面 | 远场 specular flow 微分约束 | 曲面形状 | 无 | 连续运动场与微分几何 | 已先占“反射是正几何线索” | 稿件 [8]；TPAMI 2010 |
| Sparse Reflection Correspondences | local quadric | 稀疏 reflection correspondences | 镜面曲面 | 无 | 有限运动、局部形状求解 | 已先占“反射身份恢复曲面” | 稿件 [9]；CVPR 2010 |
| Ref-NeuS / SSR-GS | neural SDF / 3DGS+PBR | 不确定性或 reflection score 降权；direct/indirect specular | surface/mesh | SSR-GS 有 PBR buffers | 把反射主要视为应分离／降权的干扰 | 本文必须优于硬过滤／连续降权 | 稿件 [6,7]；[SSR-GS](https://arxiv.org/abs/2603.05152) |
| GS-2DGS | 2DGS + foundation priors | reflective geometry supervision | mesh/surface | 可选 appearance | 额外 geometry prior | 直接 reflective geometry baseline | 稿件 [10] |
| GlossyGS / Spec-Gloss Surfels | 3DGS/2D surfel inverse rendering | microfacet、prefilter、spec-gloss priors | glossy geometry | BRDF/material/env | 以材质／着色先验稳定分解 | 几何与 PBR 范围重合，无 identity spectrum | 稿件 [11,16] |
| Ref-Gaussian / Deferred Reflection | 2DGS / GS deferred rendering | material-aware normal、inter-reflection、per-pixel reflection gradients | reflective surface | PBR/env | renderer-level reflection modeling | reflection gradient 与 decoupling 均非新意 | 稿件 [13,18] |
| RefGaussian / Reflections Unlock | dual reflection/transmission GS | SH decomposition、reflection removal、pseudo depth | depth/geometry consistency | reflection/transmission appearance | 场景分量解耦 | 排除宽泛 geometry-aware reflection 主张 | 稿件 [32,33] |
| RT-Splatting | surface-volume GS | reflection/transmission + specular-aware gradient gating | occupancy/geometry | optical opacity | 对 transmission branch 抑制 specular gradients | gradient gating 名称和因果路由直接邻近，无 identity/info gate | [CVPR 2026 官方页面](https://openaccess.thecvf.com/content/CVPR2026/html/Shi_RT-Splatting_Joint_Reflection-Transmission_Modeling_with_Gaussian_Splatting_CVPR_2026_paper.html) |
| PolarGuide-GSDR / PolGS | 3DGS + polarization | polarization/deferred reflection | geometry/normal | reflection appearance | 使用额外偏振监督 | 输入更强，但是真实 reflective geometry 强参考 | 稿件 [35]；ICCV 2025 PolGS |
| Ref-DGS | geometry Gaussians + local reflection Gaussians + global reflection field | near-field/local 与 far-field/global specular 分离 | stable surface reconstruction | specular features/shader | 把 reflection appearance 从 geometry Gaussians 解耦、无需 explicit ray tracing | 最新直接邻居；与本文“受门控反射为几何正证据”的概念对照尚缺 | [官方 arXiv/SIGGRAPH 2026 记录](https://arxiv.org/abs/2603.07664) |
| Ref-Gaussian、IRGS、Relightable 3DGS、MaterialRefGS 等 | GS/2DGS/PBR 多种组合 | ray tracing、inter-reflection、material consistency | Gaussian/surface/mesh | BRDF/light/material | 覆盖外围物理渲染与资产模块 | 不能作为本文 novelty；应作分层兼容比较 | 稿件 [12–31] 与 inventory |

**最低新颖性判定：partially resolved / conditional。** 当前仍未检索到与“冻结 observation-only tri-cycle + 每 identity 独立 nuisance + same-residual absolute-information gate”完全同构的工作，但这不是新颖性证明。C1 的 Ref-DGS 缺口必须先补齐；随后只有在 G2 显示非平凡正确 coverage，且 G1/G3 显示该门优于同主干硬过滤／连续降权时，窄联合才可能构成发表贡献。

## 8. Technical Soundness

为避免把“22 项测试通过”误写为 READY，本复审将进入正式实验的 16 个方法门逐一审计；READY 要求全部通过，而不是平均通过。

| 编号 | READY 方法门 | Round-2 判定 | 依据 |
|---:|---|---|---|
| 1 | exact-solution residual/Jacobian | **通过** | 解析、forward dual、FD 最大差 \(3.3328895\times10^{-13}\) |
| 2 | loss/weight/J 来自同一 \(z=P e\) | **通过** | 源码与 common-shift test 一致 |
| 3 | gauge/common-shift invariance | **通过** | 独立复跑 loss 差 0；原审计 weight/J 亦为浮点误差量级 |
| 4 | 单 identity rank 上界与 fallback | **通过** | single triplet theoretical/numerical rank 4，gate closed |
| 5 | 多 identity 独立 nuisance 联合秩 | **通过（代数层）** | joint \(18\times6\) rank 6；不代表真实 identities |
| 6 | fixed scales/noise 的绝对幅度响应 | **通过（fixture 层）** | \(J\) 弱化与增噪均关闭绝对门 |
| 7 | surface chart 的物理唯一性／协变性 | **不通过** | 45° 等价 chart 旋转翻转 \(\lambda_{\rm abs}=0.1\) 决策 |
| 8 | detector observation-only public API | **通过** | builder 无 geometry/renderer/residual 参数；mask provenance 冻结 |
| 9 | acceptance/calibration 不可绕过且 provenance 完整 | **不通过** | \(p=0.7685<0.8\) 仍进入 RTC group；threshold 不在 signature |
| 10 | GT-eligible coverage 定义与实现 | **部分通过** | 指标名称正确，但 denominator 外部注入、无唯一 enumerator |
| 11 | detector→owner/anchor→multiidentity | **部分通过** | grouping 存在，owner/anchor 仍为 oracle，无 chart dispersion 数值 |
| 12 | gate→同一 RTC objective→gradient | **不通过** | closed gate 下独立 RTC smoke gradient 仍为 2.132；toy loss 非 \(z\)-objective |
| 13 | full-photo geometry stop-gradient | **部分通过** | NumPy计算图通过；非官方 2DGS/CUDA/cache/densification |
| 14 | bounded graph、budget、fingerprint | **部分通过** | 图与预算可运行且跨进程 fingerprint 相同；signature 漏 scientific threshold |
| 15 | 唯一可执行 G1/G2/G3 manifest | **部分通过** | counts/backbone/hardware 已定，数据与训练 manifest 未定，Ref-DGS 漏列 |
| 16 | novelty/evidence boundary 完整且 fixture 不冒充实验 | **部分通过** | 证据边界写得正确；最新直接邻居漏检，正式实验均未执行 |

**独立运行证据。**

- 指定 bundled Python 复跑 <code>python -m unittest discover -s project/prototype/round_2/tests -p test_*.py -v</code>：**22/22 OK，0.453 s**。
- 两个独立进程复跑 audit：<code>AUDIT_FINGERPRINT_EQUAL=True</code>；exact error \(3.33288951992472\times10^{-13}\)；common-shift loss difference 0；joint rank 6；single gate false、joint gate true。refresh ratio 约 0.00254/0.00260，属非确定 timing。
- renderer scope 明确为 <code>numpy_dual_surface_gaussian_smoke_not_official_2dgs_cuda</code>。因此 22 tests/G0b 只证明该 NumPy/解析候选接口的机制一致性，**不等于**官方 2DGS、CUDA/custom backward 已通过，更不等于 G1–G4 科学结果。
- 新阈值 probe：raw cycle score 0.9，\(p=0.7685247835\)，accepted count 0，但 grouped-for-RTC count 1；改变 accept threshold 不改变 signature。
- 新门控 probe：single gate closed，而独立 RTC branch gradient 为 2.1320002345，说明当前 G0b 没有 gate-controlled optimizer edge。
- 新 chart probe：同一物理 patch 旋转 45° 后 minimum information 从 0.133333 降至 0.066667，gate 从 true 翻为 false。

结论：16 门中 6 项通过、7 项部分通过、3 项不通过；全通过条件未满足。

## 9. Experimental Adequacy

| 论文主张 | 所需实验 | 当前设计是否覆盖 | 缺失内容 | 不执行时可得出的最强结论 |
|---|---|---|---|---|
| CL1 自动 reflection identity 有效 | held-out path-traced GT；precision/recall/GT coverage/ECE/Brier；重复、常量、跨物体、遮挡 | **设计覆盖，未执行** | eligible denominator 实现；threshold 下游执行；真实 calibration | 只能说 observation-only candidate builder 可运行，不能说找到物理 identity |
| CL2 same-residual 数学正确 | exact/shift/weight/J/antipode/weak-\(J\)/noise 单元测试 | **已覆盖机制层** | chart invariance；官方 autograd 对同目标的梯度 | 可说冻结方程在 toy/NumPy 层一致 |
| 多 identity 可约束六参数 surface | owner/anchor 非 oracle integration；单组关闭、多组联合；真实互补率 | **代数层覆盖** | 生产 owner/anchor；真实 detector 互补 identities | 只能说存在 oracle 联合满秩配置 |
| absolute-information gate 有物理意义 | scale/noise calibration；chart rotation/translation/unit invariance；错误 identity robustness | **部分覆盖** | chart metric/covariance；真实噪声与尺度校准 | 只能说固定数值尺度下能感知统一弱化和增噪 |
| gate 真正控制 RTC geometry update | closed/open gate 的同一 RTC objective autograd/FD；rejected cycles 不入图 | **未覆盖** | gate-controlled optimizer API | 只能说 gate 与独立 toy gradient 两个模块都能运行 |
| full-photo 不更新 geometry | 官方 2DGS hooks + FD；projection/scale/rotation/opacity/normal/cache/sort/densification/CUDA | **仅 NumPy smoke** | 官方主干与 custom backward | 只能支持计算图设计意图 |
| RTC 改善 surface position 且不被 free normal 吸收 | G1 六 scene/object paired controls；position/normal/curvature；free-normal control | **设计覆盖，未执行** | 冻结数据／训练 manifest；实际结果 | 不能声称物体级 geometry 改善 |
| RTC 优于 hard filtering/downweighting | 同主干等预算 paired G1/G3；预注册 effect/CI/non-inferiority | **设计覆盖，未执行** | machine-readable config；统计结果 | 不能声称 gate 有增量价值 |
| 对直接邻居有独立价值 | supervision-stratified G3；Ref-DGS/SSR-GS/RT-Splatting 等兼容性审计 | **部分覆盖** | Ref-DGS；输入／许可／接口矩阵；实际比较 | 不能声称优于 SOTA 或 contemporaneous methods |
| 图与刷新可扩展 | 官方 2DGS、真实 descriptor density、GPU memory/wall-clock、candidate distributions | **仅小型 CPU fixture** | production preflight | 只能报告 32 点／视图 NumPy 机制 timing |
| 可选资产质量 | G4 closure、GT material/light、UV seam/tangent/mipmap、cross-renderer | **正确后置，未执行** | 全部资产实验 | 不影响 CL1/CL2；不能声称 asset/PBR ready |

缺失真实 G1–G4 结果本身不是本轮唯一执行阻断；真正阻断的是 C1、C3–C5、C8–C10、C12–C14 仍可通过文献更新、接口、公式、官方最小 preflight 与 frozen manifest 修复。修复后仍必须由真实／路径追踪实验决定论文是否成立，22 项测试和 G0b 永远不能替代这些科学证据。

## 10. Scores

| 维度 | 分数 | 理由 |
|---|---:|---|
| Originality | **3/5** | 窄 CL1+CL2 联合仍可能独立，但经典 RC 与现代 reflection disentanglement/gating 很强，且 Ref-DGS 漏检压缩了边界可信度 |
| Technical Quality | **3/5** | C2/C11 与绝对幅度修复扎实；threshold bypass、gate→gradient 断链和 chart 非不变性仍直接影响核心算法 |
| Significance | **3/5** | 若反射能从负证据转为受控正几何证据，价值明确；适用域窄且尚无物体级证据 |
| Clarity | **4/5** | 范围、证据边界、公式与 kill rules 清楚；G0b“集成”名称目前强于实际执行图 |
| Reproducibility | **3/5** | 22 tests、源码、审计和预算可复跑；官方主干、owner/anchor、GT denominator、数据与训练 manifest 未闭合 |
| Confidence | **5/5** | 全量核对指定材料、复跑测试／审计、执行三个新边界 probe，并做截至 2026-07-17 的独立邻近检索 |
| Overall | **5/10** | 较 Round 1 有明显实质进步，但仍存在多个可修复的 pre-experiment 核心接口错误 |

## 11. Decision

**MAJOR_REVISION**

本轮为**非终局**，不创建或更新 <code>project/reviewer/final_decision.md</code>。不能使用 <code>BLOCKED_PENDING_EVIDENCE</code>：当前阻断并非只剩不可在本环境获得的真实外部证据，而是仍有可在下一轮完成的文献、接口、坐标不变性、provenance 和官方主干最小集成问题。

下一轮精确接受标准如下：

1. 补入 Ref-DGS 并闭合 inventory、BibTeX、邻近表、正文与 G3 兼容性审计；
2. accepted-cycle list 成为 RTC 唯一输入，scientific signature 包含 threshold/calibrator/freeze provenance，边界 cycle 不得进入 group；
3. 实现唯一 GT-eligible denominator、2DGS owner assignment、anchor/dispersion 和 refresh fallback；
4. 实现 gate-controlled 同一 \(z=P e\) RTC optimizer；closed gate/rejected cycle 的 RTC geometry gradient 必为零，open gate 必通过 autograd/FD；
5. 解决 Monge chart 的 canonical frame 或 covariance/metric 协变性，并通过 45° 旋转、轴交换和原点变换测试；
6. 在冻结官方 2DGS/CUDA commit 上完成 hooks/FD、cache/sort/densification/custom-backward seam 与代表性 refresh-budget preflight；
7. 提交唯一 machine-readable G1–G3 manifest，并重跑全部测试、审计和新增回归。

只有上述非实验性闭合全部通过，才可把“仅缺 G1–G4 真实科学结果”判为后续 evidence 阶段；当前尚不满足 READY_FOR_EXPERIMENTS 的 16 门槛。
