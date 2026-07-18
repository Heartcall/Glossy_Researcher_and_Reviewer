# 独立检索日志（审稿人侧）

## 0. 范围、边界与口径

- 检索主题：**基于 Gaussian Splatting 的高反射场景表面网格重建与纹理／PBR 材质映射**。
- 检索日期与截止线：2026-07-17（Asia/Shanghai）；只把该日期之前已公开可检索的工作计入证据池。对卷期晚于截止线、但已在线预览的条目，单独标为“在线预览／正式卷期待核”。
- 检索会话时间：2026-07-17；当前检索接口未返回每条查询的可靠分钟级 wall-clock 时间，因此保留会话日期与时区而不伪造逐查询时间戳。
- 角色边界：本日志完全由审稿人侧独立建立；未读取作者侧研究草稿、候选想法、创新性分析或任何研究员内部清单。
- 声明：这是面向后续严格评审的**高召回、可审计检索**，不是“穷尽全部文献”的声明。
- “完整全文核验”定义：能够访问论文全文（官方开放 PDF 或 arXiv 全文 HTML/PDF），并至少核对题名作者、方法／表示、监督、输出、实验或局限段落；仅有摘要、出版社预览、搜索片段或项目页不计入全文数。
- 截止本轮：完整全文核验 **25 篇**；识别潜在 novelty near/collision **24 项**，其中 15 项属于全文核验集合，9 项为额外的近期论文、预印本或受限预览。

## 1. 检索源与证据优先级

采用以下层级，方法主张尽量由一级全文承载，元数据由第二个独立来源交叉核验。

1. 一级全文／正式元数据：CVF Open Access、ECVA、ICLR Proceedings、ACM/IEEE/CGF DOI 页面、arXiv 全文、OpenReview、官方作者项目页。
2. 独立元数据：DBLP、PubMed、大学机构仓储、出版社文章页。
3. 发现型来源：通用网页检索、项目代码仓库、搜索结果片段。仅用于发现，不把二手摘要当作方法事实的唯一依据。

本环境未挂载 Crossref／Semantic Scholar 等专用 academic-search MCP；因此没有虚构其覆盖率。实际使用的是网页检索与上述官方／机构源。

## 2. 检索式与筛选记录

日期均为 2026-07-17。每组均先宽检索，再以题名、作者、年份、DOI／arXiv ID 去重。

| 组 | 检索源 | 代表性检索式 | 主要命中与筛选结果 |
|---|---|---|---|
| Q1 基础与总览 | Web；ACM；arXiv | `3D Gaussian Splatting surface reconstruction mesh inverse rendering relighting glossy reflective objects survey 2025 2026` | 锁定 3DGS、SuGaR、2DGS、GOF、PGSR；排除只做压缩、动态场、SLAM 且无表面／材质输出的工作。 |
| Q2 表面／网格／法线 | CVF；ACM；arXiv | `site:openaccess.thecvf.com Gaussian Splatting surface reconstruction mesh normals`; `Gaussian opacity field planar surfel SDF mesh extraction` | 核验 SuGaR、2DGS、GOF、PGSR、Unbiased Depth、Gaussian Splatting with Discretized SDF、GeoSplatting。 |
| Q3 反射／高光几何 | arXiv；CVF；CGF；ScienceDirect | `Gaussian Splatting glossy reflective mirror surface reconstruction 2025 2026`; `2DGS glossy holes depth bias` | 命中 GlossyGS、GlossGau、GS-2DGS、Spec-Gloss Surfels、Unbiased Depth、RAGS、GIP-GS；其中 RAGS/GIP-GS 仅取得出版社预览。 |
| Q4 逆渲染／材质／重光照 | CVF；ECVA；ICLR；arXiv；OpenReview | `Gaussian Splatting inverse rendering BRDF relighting material environment map deferred shading` | 核验 GaussianShader、GS-IR、R3DG、DeferredGS、IRGS、Ref-Gaussian、GeoSplatting；发现 MaterialRefGS、GS-ID、3DGS-DR。 |
| Q5 NeRF／SDF 前序 | CVF；ACM；arXiv | `NeRF SDF inverse rendering glossy object BRDF normal light decomposition`; `reflective neural surface reconstruction` | 核验 Ref-NeRF、NeRO、NeP、Factored-NeuS、IRON、nvdiffrec；这些工作覆盖反射方向编码、SDF、微表面 BRDF、显式资产输出。 |
| Q6 互反射／全局光照 | CVF；ICLR；ECVA；arXiv | `Gaussian ray tracing interreflection inverse rendering 2D Gaussian PBR`; `Monte Carlo Gaussian inverse rendering` | 核验 R3DG、IRGS、Ref-Gaussian、GeoSplatting；发现 RTR-GS、GOGS、RGS-DR。 |
| Q7 纹理／UV／PBR 烘焙 | CVF；WACV；arXiv | `Gaussian Splatting UV texture baking PBR mesh`; `Gaussian texture atlas mesh material` | 核验 nvdiffrec 的三角网格与 2D PBR 纹理输出；发现 Texture-GS、GStex、TexGaussian。后两类多为 GS 外观纹理或给定网格纹理生成，不等价于从多视图联合恢复标准 UV-PBR 资产。 |
| Q8 偏振／HDR／环境光 | CVF；arXiv；Apple Research；项目页 | `polarization inverse rendering glossy object HDR environment illumination`; `NeILF HDR polarization` | 核验 PANDORA；补充 NeRSP、GNeRP、NeISF、NeILF++/NeILF-HDR 作为额外采集／监督路线。 |
| Q9 数据集与先验 | NeurIPS；CVF；Apple；arXiv | `Stanford ORB inverse rendering benchmark HDR PBR mesh`; `StableNormal reflective transparent`; `Depth Pro Marigold 2DGS` | 核验 Stanford-ORB、Glossy-Blender／Glossy-Real、Shiny Blender、NeILF-HDR；记录 StableNormal、Depth Pro、Marigold、StableDelight 的可迁移先验及域偏差风险。 |
| Q10 2025–2026 重复搜索 | OpenReview；CVF；arXiv；ScienceDirect | `MaterialRefGS`; `roughness-aware Gaussian Splatting reflective surface reconstruction`; `glossy image prior Gaussian splatting`; `material cluster Gaussian` | 发现 MaterialRefGS、RAGS、GIP-GS、MaterialClusterGS、RTR-GS、GOGS、RGS-DR、GS-ID；对卷期与截止线逐项标注。 |

## 3. 纳入、排除与去重规则

### 3.1 纳入

- 表示或输出至少覆盖以下一项：GS／2DGS 几何、表面／网格、法线、SDF、BRDF/PBR 属性、环境光、可重光照资产、UV／纹理。
- 对“高反射场景”的直接近邻，需显式讨论 glossy/specular/reflective、互反射、高光导致的几何偏置，或材质－光照－法线联合分解。
- 对基础工作，允许不专门面向高反射，但必须构成拟议系统不可绕开的表示、几何提取或资产输出前序。

### 3.2 排除

- 仅做 NVS 质量、压缩、动态建模、SLAM、生成或编辑，且不影响表面／材质主张的工作，不进入核心全文表。
- 只在给定网格上生成纹理的工作不作为“多视图重建并导出网格＋PBR”的同义前序，只列为可迁移模块。
- 截止日之后首次公开的工作不计入本轮；对 2026 年晚于 7 月的卷期条目只保留“在线预览”状态，不冒充已正式刊出。

### 3.3 去重

- 首先按 DOI／arXiv ID 合并；其次按规范化题名；最后以第一作者、年份、方法描述复核。
- 同一工作在 arXiv、会议论文、项目页、机构仓储出现时只计一次。arXiv 版本可用于全文，会议／期刊页用于正式状态。
- 题名变体（例如 GOF 的 `Efficient Compact` 与正式版 `Efficient Adaptive`）按作者与 arXiv ID 合并。

## 4. 完整全文核验计数

下列 25 篇满足本日志的“完整全文核验”口径；详细证据位置见 `independent_prior_art.md`。

1. 3D Gaussian Splatting for Real-Time Radiance Field Rendering
2. SuGaR
3. 2D Gaussian Splatting
4. Gaussian Opacity Fields
5. PGSR
6. GaussianShader
7. GS-IR
8. Relightable 3D Gaussians (R3DG)
9. DeferredGS
10. IRGS
11. Gaussian Splatting with Discretized SDF for Relightable Assets
12. GlossyGS
13. GlossGau
14. GS-2DGS
15. Spec-Gloss Surfels
16. Factored-NeuS
17. NeP
18. NeRO
19. Ref-NeRF
20. nvdiffrec
21. IRON
22. PANDORA
23. GeoSplatting
24. Reflective Gaussian Splatting (Ref-Gaussian)
25. Introducing Unbiased Depth into 2D Gaussian Splatting

这里的“全文核验”不是声称逐字阅读每一页，而是说明全文可达，且已核对关键方法、实验与／或局限段落。

## 5. 失败、访问限制与状态不确定性

| 条目／源 | 失败或限制 | 本轮处理 |
|---|---|---|
| ICLR 2025 Ref-Gaussian 官方 PDF | PDF 端点返回 `400 OK` 异常 | 用 ICLR 官方论文页核对发表状态，用 arXiv 全文 HTML 核对方法与局限。 |
| MaterialRefGS OpenReview PDF | 触发浏览器验证页 | 只按官方 OpenReview 检索结果／PDF 元数据列为受限访问，不计入全文数。 |
| Unbiased Depth CGF/EG PDF | 机构仓储要求登录 | 用 CGF DOI/项目页核对发表状态，用 arXiv 全文 HTML 核验。 |
| GS-ID、部分 CVF PDF | 个别直接 PDF 请求返回内部错误 | 用 CVF 论文页或可用的 PDF 搜索文本；未达到全文口径的条目不计入 25。 |
| GS-2DGS、HQ Gaussian Surfels 等个别 PDF | 部分打开请求出现内部错误 | 仅对具有替代官方／arXiv 全文的工作计入；没有替代全文的工作不计。 |
| DeferredGS 机构仓储 PDF | PDF 请求失败 | 用 arXiv 全文核验，用 DOI／机构元数据交叉核对。 |
| RAGS | ScienceDirect 只提供摘要／章节预览，全文受限 | 标为“出版社预览”，不计入全文数，但列入直接碰撞。 |
| GIP-GS | ScienceDirect 只提供预览；卷期显示 2026-08，晚于截止线 | 标为“在线预览／正式卷期待核”，不将其冒充截止日前已正式刊出。 |
| GS-SVIR | 出版社页显示 2026-08 卷期 | 不进入核心碰撞计数，只在状态风险中提示。 |
| 搜索引擎时间标签 | 若干 PDF 的“发布于几个月前”为抓取时间而非论文年份 | 一律以论文首页、会议卷册、DOI 元数据为准。 |

## 6. 停止条件

本轮在满足以下条件后停止继续扩展，而非声称穷尽：

- 九个覆盖槽位均至少有一篇一级全文：GS 基础；表面／网格／法线；SDF／manifold；逆渲染；高光／反射；BRDF－法线－光照分解；偏振／HDR；UV／PBR 资产；数据集／基础先验。
- 完整全文核验超过任务下限 12 篇，达到 25 篇。
- 潜在 novelty near/collision 超过任务下限 8 项，达到 24 项。
- 连续两轮具体题名／方法检索主要返回已纳入条目或其版本重复；新增条目多为专门领域变体、受限预览或不满足输出范围。

## 7. 后续更新触发器

若正式评审阶段出现以下情况，应重新开启检索：作者稿声称“首次”；方法核心落到 UV 参数化／纹理烘焙；新增偏振或多曝光采集；声称完整互反射／近场光；或截止线变化。重新检索时应优先补查 2026 年正式卷期、OpenReview 最终版本、DOI 与代码／数据发布日期。
