# 文献检索与核验日志（截至 2026-07-17）

## 1. 范围、边界与状态定义

- 主题：基于 Gaussian Splatting（GS）的高反射场景表面/网格重建，以及纹理与 PBR 材质映射。
- 时间截点：2026-07-17；2026 年论文仅纳入在截点前可由 arXiv 或 CVF 正式页面核验者。
- `verified`：OpenAlex 发现记录与 Crossref 或 arXiv 的题名（Jaccard 阈值 0.90）、年份（容差 1 年）一致；最终 BibTeX 只导出此类条目。
- `single_source`：仅一个结构化源成功；保留作候选但不进入本轮手稿参考文献。
- `full_text`：PDF 已校验并抽取，且实际检查摘要/引言、方法、实验/消融和结论/局限，`read_sections` 写明 PDF 页码。
- `partial`：已取得 PDF，但只检查题名、摘要和章节图，不计入核心精读。
- `metadata_only`：只确认基本书目信息；不得用于方法细节或结论性主张。

## 2. 工作流与来源路由

检测工作流为 `multi-source-search + citation-verification + reference-mgmt`。预检于 2026-07-17 运行：PubMed、Crossref REST、arXiv API 均可达（3/3）。计算机视觉主题实际采用：

1. 发现：OpenAlex 公共结构化 API（技能的 no-MCP fallback）；最新/缺失条目用公开网络检索定位。
2. 主记录：arXiv 摘要/PDF、CVF Open Access、ECVA、ACM/IEEE DOI 落地页或作者项目页。
3. 独立元数据核验：Crossref 或 arXiv API；必要时用 DBLP/开放项目页做额外交叉检查。
4. 全文定位：arXiv 直接 PDF、CVF/ECVA 正式 PDF、Unpaywall 和 Semantic Scholar 的开放 PDF 字段。后两者只用于定位，不替代正式引用源。
5. Google Scholar 未用作最终元数据源；本轮没有依赖其抓取结果。

## 3. 17 个检索簇

| 簇 | 检索式 | OpenAlex 原始数 | 目标 |
|---|---|---:|---|
| C01 | `3D Gaussian splatting radiance field novel view synthesis` | 16 | 3DGS 基础、抗锯齿、结构化高斯 |
| C02 | `2D Gaussian splatting surface aligned gaussian reconstruction` | 16 | 2D/表面对齐高斯 |
| C03 | `Gaussian splatting mesh extraction surface reconstruction` | 16 | 网格提取、opacity field、Poisson/TSDF |
| C04 | `Gaussian splatting signed distance field hybrid surface reconstruction` | 16 | GS–SDF 混合表示 |
| C05 | `generalizable sparse view Gaussian splatting surface reconstruction` | 16 | 稀疏视角、泛化重建 |
| C06 | `Gaussian splatting geometry normal depth regularization surface` | 16 | 深度、法线、平面/曲率约束 |
| C07 | `Gaussian splatting inverse rendering material illumination` | 16 | GS 逆向渲染 |
| C08 | `Gaussian splatting relighting BRDF material decomposition` | 16 | BRDF、材质、再照明 |
| C09 | `Gaussian splatting ray tracing interreflection indirect illumination` | 16 | 高斯光线追踪、互反射 |
| C10 | `Gaussian splatting glossy specular reflective surface reconstruction` | 16 | 高反射 GS 表面重建 |
| C11 | `NeRF non-Lambertian glossy specular reflection view dependent` | 16 | 非朗伯/反射 NeRF |
| C12 | `neural radiance field inverse rendering material lighting relighting` | 16 | NeRF 逆向渲染 |
| C13 | `neural implicit signed distance field surface reconstruction multi view` | 16 | NeRF/SDF 表面 |
| C14 | `multi view reflective transparent refractive surface reconstruction` | 16 | 镜面、透明、折射重建 |
| C15 | `multi view specular separation surface normal estimation photometric stereo` | 16 | 高光分离、法线/光度立体 |
| C16 | `inverse rendering dataset PBR material illumination geometry ground truth` | 16 | 几何/材质/光照真值与数据集 |
| C17 | `mesh texture UV atlas PBR material baking neural rendering` | 8 | 网格纹理、UV、PBR 烘焙 |

另对 81 个核心标题种子作题名反查：57 个通过相似度阈值，9 个低相似度拒绝，15 个因 OpenAlex `HTTP 429` 未完成。缺失的直接竞争者改用 arXiv/CVF 正式页逐篇反查，例如 SSR-GS、IRGS、MGSR、SurfaceSplat、QGS、SVG-IR。

## 4. 数量审计与去重

- 宽检索原始记录：264（17 簇）。
- 加入成功题名种子后：321；规范化 DOI/题名去重后 241。
- 自动上限池：100；其中 98 条双源、2 条单源，但包含调查/弱相关噪声与重复版本，未直接交付。
- 人工删除：重复正式版/预印本、无线通信中的 intelligent reflecting surface、医学、动态人体、纯去模糊/文本到 3D 等非本题条目。
- Round-0 冻结时 `paper_inventory.csv` 为 75 条；round 1 依正式审稿 C1 定向加入 17 条直接近邻／碰撞项后为 92 条、0 重复题名；90 条 `verified`，2 条 `single_source`。
- Round-1 证据层级：28 `full_text`，6 `partial`，0 `abstract_only`，58 `metadata_only`。
- `verified_references.bib`：90 条，仅含双源核验条目。

去重优先级：规范化 DOI；若 DOI 缺失/不一致，则使用 Unicode NFKD + 小写 + 去标点后的题名，并回退到题名 token Jaccard。正式出版元数据优于预印本，但保留 arXiv ID 作为公开全文入口。

## 5. 全文获取与精读审计

- 目标 38 篇，最终得到 34 篇可解析 PDF；其中 28 篇完成核心精读，6 篇仅作 partial。
- PDF 需以 `%PDF-` 开头、文件大于 20 kB、至少 4 页且抽取文本超过 5,000 字符。
- 文本由 `pypdf` 抽取，逐页写入 `===== PDF PAGE n =====` 标记；两篇 PDF 含非法 Unicode surrogate，抽取器改为 `errors="replace"` 后重新抽取。
- 核心精读页码写入 CSV 的 `read_sections`；阅读卡见 `literature_notes.md`。

## 6. 已知失败、偏差与未核验项

1. OpenAlex 种子并发查询出现 15 次 `HTTP 429`；降并发重试后仍有一次 300 s 批处理超时。已停止用批量重试追数，改为正式页逐篇核验。
2. 通用全文收集的 arXiv/Unpaywall 回退两次达到 300 s 上限；已落盘文件保留。最终改用题名已核对的 arXiv ID 直接下载。
3. PowerShell 的 Semantic Scholar REST 请求出现 TLS 接收错误；Python `urllib` 请求可用。Semantic Scholar 仅定位 PDF，不作为最终唯一元数据源。
4. 最终清单 P054（transparent/refractive survey，原始 ID P060）和 P062（MAIR，原始 ID P080）仍为单源候选，不导出到最终 BibTeX、不支撑手稿主张。
5. 数据集许可、某些 2025/2026 项目的最终代码许可证和训练资源尚未逐仓库核验；实验设计中统一标为“待核验”。
6. C17（UV/纹理/PBR 烘焙）自动召回仅 8 条，显著弱于几何与逆向渲染簇；这是当前文献图的主要覆盖偏差，后续实验前应定向补充图形学资产制作文献。

## 7. 可复现文件

- `project/prototype/src/literature_harvest.py`：17 簇发现、去重、双源核验。
- `project/literature/raw_candidate_audit.json`：查询、种子匹配与逐条来源审计。
- `project/prototype/src/fulltext_collect.py`、`arxiv_core_collect.py`：公开 PDF 定位、校验、抽取。
- `project/prototype/src/reading_extract.py`：生成页码约束的阅读包。
- `project/prototype/src/curate_inventory.py`：人工纳入清单与阅读状态标注。
- `project/prototype/src/export_verified_bib.py`：只导出双源核验 BibTeX。

## 8. 反向新颖性审计（2026-07-17）

候选“反射传输环”确定后，进一步以 `specular flow`、`reflection flow`、`sparse reflection correspondence`、`Gaussian Splatting reflection trajectory`、`dual reflective Gaussian` 和 `mesh PBR Gaussian inverse rendering` 做反向检索。结果显著收缩了可辩护主张：

- Shape from Specular Flow（PAMI 2010，DOI `10.1109/TPAMI.2010.126`）已建立 specular flow 与表面形状之间的非线性微分关系。
- Specular Surface Reconstruction from Sparse Reflection Correspondences（CVPR 2010，DOI `10.1109/CVPR.2010.5539826`）已从离散反射对应重建镜面表面。
- SSR-GS 已用 reflection score 降低反射主导像素的光度几何梯度。
- Ref-DGS 已分离 geometry Gaussians、local reflection Gaussians 与 global reflection field。
- RT-Splatting 已使用 specular-aware gradient gating。
- Phys3DGS 已将 deferred inverse rendering 与 hybrid mesh--3DGS 结合。

两篇经典论文经 DOI 与机构库/作者公开稿交叉核验后，替换两条较低相关候选并编号为 P074--P075；总量仍固定为 75 篇，其中 73 篇双源/多源核验、2 篇单源候选。故保留主张仅为：在显式 Gaussian 表面/PBR 资产链中，使用软多视图反射传输环和局部可观测性门控；不主张首次从反射恢复几何、首次梯度门控、首次双 Gaussian 或首次 mesh--Gaussian PBR。

## 9. Round-1 直接近邻定向核验（2026-07-17）

正式审稿 C1 指定后，以精确题名分别查询 arXiv、CVF/OpenReview、DOI/出版社与作者项目页。每条纳入项至少有两个相互独立的公开记录，来源与公式级差异见 `direct_neighbor_audit_round_1.md`。新增 P076--P085：GS-2DGS、GlossyGS、GeoSplatting、Ref-Gaussian、Gaussian Splatting with Discretized SDF、Introducing Unbiased Depth、Spec-Gloss Surfels、DeferredGS、3D Gaussian Splatting with Deferred Reflection 和 MaterialRefGS。

关键元数据纠错：**3D Gaussian Splatting with Deferred Reflection** 的 arXiv 标识是 `2404.18454`，DOI 是 `10.1145/3641519.3657456`；`2404.00409` 不属于该论文。此轮只把直接近邻的公开摘要、方法概述和元数据用于新颖性边界与实验基线设计，不把这些记录升级为本地全文精读证据。

## 10. Round-1 二十四项碰撞表补核（2026-07-17）

为逐项覆盖正式审稿列出的 N01--N24，继续按精确题名核验此前清单缺失的七项，并新增 P086--P092：GlossGau、RAGS、GIP-GS、GOGS、RGS-DR、MaterialClusterGS 和 GS-ID。预印本采用 arXiv 与 DBLP/OpenReview 两条记录；正式论文采用出版社 DOI 与正式落地页，GS-ID 采用 CVF 与 arXiv。方法差异只基于公开摘要、正式方法预览或公开稿，不把 `metadata_only` 条目表述为本地全文精读。逐项映射和主张边界见 `collision_matrix_round_1.md`。

RAGS 与 GIP-GS 的两个“来源”均属于同一出版社生态，因此其双记录能够核对 DOI、PII、题名、作者与摘要，却不等同于独立复现证据；MaterialClusterGS 的作者拼写以 arXiv 主记录为准，并记录 DBLP 元数据存在单个作者拼写差异。上述限制不影响将它们列为碰撞项，但禁止据此作性能或优越性结论。

## 11. Round-2 反射分解近邻与可辨识性理论（2026-07-17）

正式审稿 C1/C3/C5/C9 后新增两个定向簇：`reflection disentanglement Gaussian Splatting reflection transmission` 与 `local identifiability information matrix gauge variable projection E-optimality`。逐条以精确题名复核正式页面、预印本、作者项目页或机构公开稿；新增 P093--P100，清单由 92 增至 100 条，双源／多源核验条目由 90 增至 98 条，P054/P062 仍保持单源且不进入 BibTeX。

- P093 RefGaussian（无连字符）以两组 SH 分解 transmission/reflection；不得与 P079 Ref-Gaussian（有连字符、deferred PBR）混淆。
- P094 Reflections Unlock 用 pseudo reflection-free image/depth 和 geometry-aware dual branch；其额外伪监督与冻结 5×5 linear-RGB 检测器不同。
- P095 RT-Splatting 的 specular-aware gradient gating 是负向门控直接先例；本项目只保留“经 reflection identity 验证后开放正几何梯度”的差异。
- P096 PolarGuide-GSDR 使用偏振先验，改变输入监督条件，作为带额外传感先验的对照，不是同条件替代。
- P097--P100 仅支撑局部可辨识性、规范自由度／投影、变量投影和最弱信息方向的理论背景；它们不证明本项目阈值正确或实验有效。

逐项公式级边界与来源见 `direct_neighbor_audit_round_2.md`。四篇 2024--2026 近邻只完成官方摘要／项目概述级核验；未将其性能数字或细粒度结论写入本轮主张。

持久化门禁复核发现 P097/P098 虽有 DOI 与机构 PDF 端点，但本地 `fulltext/pdf|text` 没有对应文件；二者已从 `full_text` 如实降为 `metadata_only`，并删除“定理／章节已核对”的措辞。该修正不改变 100 条 inventory、98 条 verified BibTeX 或双源书目核验数；access 分布改为 28 `full_text`、6 `partial`、66 `metadata_only`。
