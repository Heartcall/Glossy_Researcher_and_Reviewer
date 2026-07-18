# 新颖性反向检索与最邻近工作审计

## 1. 检索问题

围绕候选主张执行了题名与概念反向检索：

- `Gaussian Splatting specular flow reflection trajectory surface reconstruction glossy`
- `Gaussian Splatting highlight motion surface normals glossy reconstruction`
- `GlossyGS MaterialRefGS GOGS Ref-Gaussian inter-reflection`
- `Gaussian splatting mesh PBR texture baking inverse rendering`
- `specular flow surface reconstruction`
- `reflection flow surface normals reconstruction`
- `multi-view specular correspondence surface reconstruction`

来源优先 arXiv、CVF Open Access、DOI/出版社页面；结果与 `paper_inventory.csv` 的 Crossref/OpenAlex 核验记录交叉检查。检索截止 2026-07-17。

## 2. 最邻近工作逐项比较

| 工作 | 与候选重叠 | 候选尚有的差异 | 风险 |
|---|---|---|---|
| Shape from Specular Flow, PAMI 2010 | 用可观测高光流通过非线性 PDE 恢复形状 | 候选面向静态标定多视图、显式 GS、离散环对应、远近场分支和安全门控 | 理论核心并非新发现，必须引用并降低措辞 |
| Specular Surface Reconstruction from Sparse Reflection Correspondences, CVPR 2010 | 从稀疏反射对应推断镜面表面 | 候选把对应嵌入可微 Gaussian/PBR 联合训练并处理软对应与错误环 | 可能被视为现代化实现，需强实验与新可观测性分析 |
| Ref-NeuS, ICCV 2023 | 反射异常分数缓解几何歧义 | Ref-NeuS 主要降低异常光度影响；候选用通过环验证的反射对应产生正几何梯度 | 清晰但增益需实证 |
| NeRF-Casting, SIGGRAPH Asia 2024 | 沿反射方向锥追踪获得一致反射 | 其目标偏新视角外观；候选约束反射对应对法线/曲率的 Jacobian | 反射追踪组件不可声称新颖 |
| MGSR, ICCV 2025 | 光照分解并联合 2D/3D GS 改善多光照表面 | 候选不靠 2D/3D 双表示创新，而强调 reflection-ID 环及可观测性 | 与“反射辅助几何”叙事接近 |
| SSR-GS, arXiv 2026 | direct/indirect specular 分离；reflection score 降权；深度法线先验 | 候选不只降权，核验后的反射提供方向/交点约束 | 当前最重要的实验基线之一 |
| Ref-DGS, arXiv 2026 | geometry Gaussian + local reflection Gaussian + global environment | 候选不主张双 Gaussian，重点在反射对应信息 | 已否决候选 C |
| Ref-Gaussian, 2024/2025 | deferred PBR、Gaussian-grounded inter-reflection、normal propagation | 候选环损失直接约束多个观测的反射射线；导出闭环只是次要 | 近场传输表达已有强先例 |
| IRGS, CVPR 2025 | 2D Gaussian ray tracing 和完整渲染方程/互反射 | 候选可复用追踪器但研究信息方向相反：由对应约束几何 | 计算对比不可回避 |
| Phys3DGS, 2024 | deferred inverse rendering 与 hybrid mesh–3DGS 两阶段训练 | 候选不声称首次 mesh/PBR；只审计 bake 前后差异 | 已压缩资产链新颖性 |
| RT-Splatting, arXiv 2026 | specular-aware gradient gating | 候选 B 的门控若仅按强度则重复；必须是 Jacobian/Fisher 可观测性 | 需避免泛称“首次梯度门控” |

## 3. 新颖性结论

### 可保留

“**静态标定多视图、未知混合远近场反射下，基于软反射对应环与局部可观测性谱，只将有信息的反射传输残差作为 surface Gaussian 的正几何梯度**”在本次文献集合和反向查询中未发现直接同构实现。

### 必须删除或降级

- “首次从反射恢复几何”——错误，经典工作已完成；
- “首次反射感知 Gaussian”——错误；
- “首次反射梯度门控”——错误，SSR-GS/RT-Splatting 等已有；
- “首次几何/反射双 Gaussian”——错误，Ref-DGS 直接覆盖；
- “首次 mesh–Gaussian PBR”——错误，Phys3DGS 等覆盖。

### 审稿人最可能的质疑

1. 反射对应是否只是在未知环境上做不可靠 optical flow？
2. 与 sparse reflection correspondence 的差别是否足以超过“换成 3DGS”？
3. Fisher 门控是否只是昂贵置信度，而非新的推断能力？
4. 性能提升是否来自深度/法线基础模型先验，而不是反射环？
5. PBR 分解是否只在固定规范下数值稳定、却无物理真实性？

## 4. 需要补齐的比较

- 理论：Shape from Specular Flow；Sparse Reflection Correspondences；反射定律下的局部秩分析。
- 几何：PGSR、GOF、2DGS、QGS、GSDF、MGSR。
- 反射：Ref-NeuS、NeRF-Casting、GaussianShader、SSR-GS、Ref-DGS。
- 逆渲染：NeRO、NeILF++、R3DG、IRGS、Ref-Gaussian、Phys3DGS。
- 消融：仅降权、仅反射 shader、仅深度/法线先验、RTC 无环、RTC 无谱门控、完整方法。

## 5. 决策

新颖性评级：**中等、条件成立**。允许进入合成原型和数据可行性实验，但不允许在当前阶段写“显著优于”“首次”或“解决了”。在真实数据上证明反射对应 precision、局部秩与几何收益之间的预测关系，是把该方案从概念组合提升为研究贡献的必要条件。
