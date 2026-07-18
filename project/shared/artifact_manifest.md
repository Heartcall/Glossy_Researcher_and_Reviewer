# 产物清单

| 路径 | 创建者 | 时间 | 用途 | 状态 |
|---|---|---|---|---|
| `.codex/agents/researcher.toml` | RootAgent | 2026-07-17 18:03 +08:00 | ResearcherAgent 项目级模型、推理强度与角色配置 | verified |
| `.codex/agents/reviewer.toml` | RootAgent | 2026-07-17 18:03 +08:00 | ReviewerAgent 项目级模型、推理强度与角色配置 | verified |
| `project/shared/runtime_configuration.md` | RootAgent | 2026-07-17 18:06 +08:00 | A/B/C 配置解析、能力预检与运行时证据 | verified |
| `project/shared/review_state.json` | RootAgent | 2026-07-17 18:07 +08:00 | 有限审稿状态机 | active |
| `project/shared/claim_evidence_matrix.md` | RootAgent | 2026-07-17 18:07 +08:00 | 创新主张、证据、反证与实验映射 | pending research |
| `project/shared/unresolved_issues.md` | RootAgent | 2026-07-17 18:07 +08:00 | 累积追踪未解决问题 | active |
| `project/shared/revision_history.md` | RootAgent | 2026-07-17 18:07 +08:00 | 轮次变更审计 | active |
| `project/shared/artifact_manifest.md` | RootAgent | 2026-07-17 18:07 +08:00 | 文件所有权、用途和状态清单 | active |
| `project/reviewer/independent_search_log.md` | ReviewerAgent | 2026-07-17 18:17 +08:00 | 独立检索式、来源、筛选、失败与停止条件 | verified by RootAgent |
| `project/reviewer/independent_prior_art.md` | ReviewerAgent | 2026-07-17 18:22 +08:00 | 25 篇全文核心证据与 24 项潜在 novelty collision | verified structure; academic claims await manuscript review use |
| `project/literature/search_log.md` | ResearcherAgent | 2026-07-17 19:40 +08:00 | 检索数据库、关键词、时间边界、失败与停止条件 | verified by RootAgent |
| `project/literature/paper_inventory.csv` | ResearcherAgent | 2026-07-17 19:40 +08:00 | 75 篇候选论文元数据、阅读深度与证据路径 | verified: 73 dual-source; 28 full text; 6 partial; 41 metadata-only |
| `project/literature/verified_references.bib` | ResearcherAgent | 2026-07-17 19:36 +08:00 | 双源核验参考文献库 | 73 unique keys; brace-balanced; final subset pending |
| `project/literature/literature_notes.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | 核心论文问题、方法、证据位置、局限与迁移判断 | complete for author-side map; reviewer adjudication pending |
| `project/literature/method_taxonomy.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | 17 个研究簇的方法分类 | complete |
| `project/literature/research_gaps.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | 证据约束的研究空白与否定边界 | complete; novelty adjudication pending |
| `project/researcher/problem_formulation.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | 输入输出、假设、不可辨识性与可证伪假设 | complete |
| `project/researcher/candidate_ideas.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | 6 个候选方向的内部构思 | private to researcher before first review; preserved |
| `project/researcher/novelty_analysis.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | 11 项最近工作对比、主备方案与反向检索 | private to researcher before first review; preserved |
| `project/researcher/experiment_plan.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | E1–E4、基线、公平性、消融、诊断与杀死条件 | incorporated into manuscript round 0 |
| `project/researcher/research_handoff.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | 作者侧证据边界与交付摘要 | complete |
| `project/researcher/manuscript_round_0.md` | ResearcherAgent | 2026-07-17 19:36 +08:00 | RTC-GS 中文首稿，含 8 个必需章节 | frozen for formal review round 0 |
| `project/prototype/equation_and_dimension_check.md` | ResearcherAgent | 2026-07-17 19:35 +08:00 | 符号、单位、张量维度与梯度邻接审计 | complete; autodiff check remains planned |
| `project/prototype/degeneracy_analysis.md` | ResearcherAgent | 2026-07-17 19:35 +08:00 | gauge、不可辨识性、退化解与杀死条件 | complete as analytical checklist |
| `project/prototype/toy_sanity_check.md` | ResearcherAgent | 2026-07-17 19:35 +08:00 | 二维反射对应机制检查与结论边界 | reproduced by RootAgent |
| `project/prototype/src/toy_reflection_cycle.py` 及 `configs/`、`results/` | ResearcherAgent | 2026-07-17 19:20 +08:00 | 纯标准库二维机制脚本与 1400 行试验输出 | root reproduction exact-match |
| `project/prototype/verification_round_0/` | RootAgent | 2026-07-17 19:38 +08:00 | 独立复跑输出，用于验证作者结果可复现 | exact SHA-256 match for CSV/JSON/Markdown |
| `project/reviewer/review_round_0.md` | ReviewerAgent | 2026-07-17 19:56 +08:00 | 第 0 轮完整正式独立审稿，含 C1–C9、近邻矩阵、主张—实验矩阵和评分 | MAJOR_REVISION; Overall 3/10; all concerns blocking |
| `project/literature/paper_inventory.csv` | ResearcherAgent | 2026-07-17 20:10 +08:00 | Round 1 增补直接近邻与碰撞工作 | verified by Root: 92 rows; 90 dual-source; 2 single-source; no duplicates |
| `project/literature/verified_references.bib` | ResearcherAgent | 2026-07-17 20:10 +08:00 | Round 1 扩展双源参考文献库 | verified by Root: 90 unique keys; brace-balanced |
| `project/literature/direct_neighbor_audit_round_1.md` | ResearcherAgent | 2026-07-17 20:10 +08:00 | 10 个直接近邻的双源与公式级审计 | complete; reviewer adjudication pending |
| `project/literature/collision_matrix_round_1.md` | ResearcherAgent | 2026-07-17 20:10 +08:00 | N01–N24 与 inventory/evidence-level 映射 | complete; reviewer adjudication pending |
| `project/prototype/round_1/` | ResearcherAgent | 2026-07-17 20:33 +08:00 | 球面残差、非循环三视图环、梯度路由、三维 Monge 可观测性及五份审计 | Root reproduced: 20/20 tests pass |
| `project/researcher/terminology_ledger_round_1.md` | ResearcherAgent | 2026-07-17 20:33 +08:00 | 主张、控制、证据边界与禁用表述账本 | complete |
| `project/researcher/response_round_1.md` | ResearcherAgent | 2026-07-17 21:15 +08:00 | C1–C9 六字段中文逐点回复 | frozen; 9 concerns/45 fields; LaTeX balanced |
| `project/researcher/manuscript_round_1.md` | ResearcherAgent | 2026-07-17 21:05 +08:00 | far-field-only CL1+CL2 完整中文修订稿 | frozen; 8 sections; 31/31 verified references; no terminal claim |
| `project/reviewer/review_round_1.md` | ReviewerAgent | 2026-07-17 21:45 +08:00 | 第 1 轮完整再审，追踪 C1–C9 并新增 C10–C11 | MAJOR_REVISION; Overall 4/10; C6 resolved; C7 resolved for core |
| `project/literature/direct_neighbor_audit_round_2.md` | ResearcherAgent | 2026-07-17 22:34 +08:00 | RefGaussian/Reflections Unlock/RT-Splatting/PolarGuide 与估计理论双源边界 | complete; P097/P098 metadata-only boundary explicit |
| `project/literature/paper_inventory.csv` | ResearcherAgent | 2026-07-17 22:47 +08:00 | Round 2 文献扩展与访问层级审计 | Root verified: 100 rows; 98 verified; 28 full text; 6 partial; 66 metadata-only |
| `project/literature/verified_references.bib` | ResearcherAgent | 2026-07-17 22:34 +08:00 | Round 2 双源参考文献库 | Root verified: 98 unique keys; brace-balanced |
| `project/prototype/round_2/` | ResearcherAgent | 2026-07-17 22:34 +08:00 | stable residual、noise gate、frozen detector、multi-identity、renderer seam、G0b 集成与审计 | Root reproduced: 22/22 tests; scientific fingerprints identical |
| `project/researcher/round_2_design.md` | ResearcherAgent | 2026-07-17 21:54 +08:00 | C1–C11 修订设计冻结 | complete |
| `project/researcher/round_2_implementation_plan.md` | ResearcherAgent | 2026-07-17 21:51 +08:00 | 六个 TDD 竖切与执行顺序 | complete |
| `project/researcher/terminology_ledger_round_2.md` | ResearcherAgent | 2026-07-17 22:26 +08:00 | 结构/绝对门、coverage、identity/owner 术语边界 | complete |
| `project/researcher/response_round_2.md` | ResearcherAgent | 2026-07-17 22:34 +08:00 | C1–C11 六字段中文逐点回复 | frozen; 11 concerns/55 fields; math delimiters balanced |
| `project/researcher/manuscript_round_2.md` | ResearcherAgent | 2026-07-17 22:34 +08:00 | frozen detector + noise-aware gate 完整中文稿 | frozen; 8 sections; 39/39 verified keys; not-ready boundary explicit |
