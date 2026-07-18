# Round-2 直接近邻与可辨识性理论核验

核验日期：2026-07-17。近邻 P093--P096 只使用官方摘要、会议页和作者项目页；理论 P097--P100 使用 DOI／出版社与机构或作者书目记录。P097/P098 没有持久化本地全文，故仅作书目级理论背景入口，不作定理或章节级转述。这里做主张边界审计，不把来源报告的性能当作本项目证据。

| ID | 工作 | 已有机制 | 与本项目当前机制的公式／监督差异 | 双源记录 |
|---|---|---|---|---|
| P093 | RefGaussian: Disentangling Reflections... | 每 Gaussian 两组 SH 表达 transmission/reflection，并以局部正则分离 | 分解变量仍由重建目标联合学习；未定义冻结 5×5 linear-RGB observation detector、mutual top-k 三视图 identity cycle、球面对数映射残差或绝对信息 gate | [arXiv](https://arxiv.org/abs/2406.05852)；[作者页](https://kiddoray.github.io/) |
| P094 | Reflections Unlock | geometry-aware dual branch；reflection removal；pseudo reflection-free image 与 pseudo depth | 依赖额外伪监督；不从冻结 raw-image patch 直接建立反射身份，也不以同一 `J,W` 同时计算 RTC 更新和信息谱 | [arXiv](https://arxiv.org/abs/2507.06103)；[项目页](https://ref-unlock.github.io/) |
| P095 | RT-Splatting | reflection/transmission 联合表示；specular-aware gradient gating；surface-volume occupancy | 已覆盖“抑制镜面错误梯度”；其 gate 是负向分流，非由可验证 identity cycle 与去规范绝对信息阈值决定是否开放 RTC 正几何梯度 | [CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Shi_RT-Splatting_Joint_Reflection-Transmission_Modeling_with_Gaussian_Splatting_CVPR_2026_paper.html)；[arXiv](https://arxiv.org/abs/2605.18263)；[作者项目](https://sjj118.github.io/RT-Splatting/) |
| P096 | PolarGuide-GSDR | 偏振先验与 deferred reflection 共同约束 normal/appearance | 输入含偏振观测；本项目 detector 仅接收已冻结 mask 内的 posed linear RGB。二者需按监督条件分层比较 | [CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Shan_PolarGuide-GSDR_3D_Gaussian_Splatting_Driven_by_Polarization_Priors_and_Deferred_Reflection_CVPR_2026_paper.html)；[arXiv](https://arxiv.org/abs/2512.02664) |
| P097 | Rothenberg 1971 | 参数模型 identification 的经典书目入口 | 仅支撑一般局部可辨识性语境；本地无持久化全文，不作定理级转述，也不决定物理单位、噪声协方差或阈值 | [DOI](https://doi.org/10.2307/1913267)；[机构 PDF 端点](https://pages.stern.nyu.edu/~wgreene/Identification/Rothenberg-Identification.pdf) |
| P098 | Triggs et al. 2000 | bundle adjustment、gauge 与 nuisance 的综合性书目入口 | 仅支撑一般规范／消元背景；本地无持久化全文，不声称核对具体章节，也不证明 RTC 投影正确 | [Springer DOI](https://doi.org/10.1007/3-540-44480-7_21)；[JHU PDF 端点](https://www.cs.jhu.edu/~misha/ReadingSeminar/Papers/Triggs00.pdf) |
| P099 | Golub--Pereyra 1973 | separable nonlinear least squares、pseudoinverse differentiation、variable projection | 支撑 nuisance elimination 的数学先例；本项目仍需实验证明投影后信息与几何收益相关 | [SIAM DOI](https://doi.org/10.1137/0710036)；[作者上传记录](https://www.researchgate.net/publication/243049075_The_Differentiation_of_Pseudo-Inverses_and_Nonlinear_Least_Squares_Problems_Whose_Variables_Separate) |
| P100 | Pukelsheim 2006 | optimal design；E-optimality 聚焦最小信息特征值 | 支撑最弱方向准则；固定 `lambda_abs` 必须由明确噪声模型与预注册 pilot 校准，不能按结果调参 | [SIAM DOI](https://doi.org/10.1137/1.9780898719109)；[作者书目](https://www.math.uni-augsburg.de/htdocs/emeriti/pukelsheim/2006a.html) |

## 可保留的最小主张

CL1+CL2 只能联合表述为待证假设：冻结线性 RGB 小块检测器先形成 observation-anchored 多视图 reflection identities；这些 identities 在同一六参数局部 Monge patch 上联合堆叠球面二维残差；以固定物理单位和冻结噪声协方差白化后，先检查结构秩，再用未阻尼绝对最小信息特征值决定 RTC 项是否可更新几何。

不得主张：首次反射分解、首次 reflective GS、首次反射／透射门控、首次利用偏振、首次可辨识性分析，或 G0b 已证明真实场景有效。P093--P096 必须进入 G1 基线；P097--P100 只作为理论背景。
