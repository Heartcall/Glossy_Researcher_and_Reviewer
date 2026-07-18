# Researcher 交接摘要

## 结论先行

建议进入合成实验，但只推进一个收缩后的主问题：**经多视图环核验的反射同源对应，是否能在局部信息谱允许时，为表面对齐 Gaussian 的法线/曲率提供比“反射降权”更多的几何信息？**

不要推进以下原始方向作为创新：反射分数降权、几何/反射双 Gaussian、GS–SDF 互助、GGX/环境贴图、Gaussian ray tracing、mesh–GS PBR。它们均有直接先例。

## 研究资产

- `project/literature/paper_inventory.csv`：75 篇去重清单；73 verified，2 single_source。
- `project/literature/verified_references.bib`：只含 73 篇核验参考文献。
- `project/literature/literature_notes.md`：28 篇全文精读、6 篇部分阅读。
- `project/literature/method_taxonomy.md`：17 簇方法谱系。
- `project/literature/research_gaps.md`：伪缺口、可信缺口和杀死条件。
- `project/researcher/problem_formulation.md`：RTC、可观测性、梯度治理和 bake closure 公式。
- `project/researcher/candidate_ideas.md`：6 个候选评分与取舍。
- `project/researcher/novelty_analysis.md`：最邻近工作的逐项反向比较。
- `project/researcher/experiment_plan.md`：E0–E4 阶段化证伪协议。
- `project/researcher/manuscript_round_0.md`：中文第 0 轮论文草稿。
- `project/prototype/results/toy_reflection_cycle_results.md`：机制级玩具实验结果。
- `project/prototype/equation_and_dimension_check.md`：相机、Gaussian、BRDF、RTC、UV 和梯度的维度审计。
- `project/prototype/degeneracy_analysis.md`：规范自由度、低秩、错误对应和资产泄漏的退化分析。
- `project/prototype/toy_sanity_check.md`：玩具构造、结果与不可外推边界。

## 最重要的先例

1. P074 Shape from Specular Flow：反射流含形状信息的经典理论。
2. P075 Sparse Reflection Correspondences：离散反射对应重建镜面表面。
3. P019 Ref-NeuS、P057 SSR-GS：反射不确定性/降权。
4. Ref-DGS（2026 反向检索）：几何与局部反射双 Gaussian。
5. RT-Splatting（2026 反向检索）：specular-aware gradient gating。
6. P024 IRGS、P021 NeILF++：近场/互反射传输。
7. Phys3DGS：hybrid mesh–3DGS PBR。

## 首个实现决策

先实现 E1 数据诊断，不要直接写完整 3DGS：

1. 合成渲染输出 reflection direction 与 first-hit ID；
2. 计算冻结描述子/颜色梯度的 pair 与 triplet cycle precision；
3. 只有有利条件 precision ≥0.60 才实现 RTC 几何损失；
4. 先用 ground-truth correspondence 建立几何收益上限；
5. 把 SSR-GS 风格降权作为必要基线。

## 不能在对外材料中声称

- 首次由反射恢复几何；
- 首次反射感知/反射分离 Gaussian；
- 首次反射梯度门控；
- 首次 mesh–Gaussian PBR；
- 当前方法优于任何基线；
- 当前恢复的材质具有唯一物理真实性。

## 当前证据等级

- 文献元数据：高（73/75 经交叉核验）。
- 核心方法理解：中高（28 全文 + 6 partial）。
- 新颖性：中等、条件成立；不是全球先例证明。
- 数学机制：玩具级支持。
- 真实数据/3D 系统：无证据，全部 `TBD—requires experiment`。
