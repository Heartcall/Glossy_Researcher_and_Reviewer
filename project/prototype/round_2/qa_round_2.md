# Round-2 最终 QA 与证据边界

核验日期：2026-07-17。核验对象为 Round-2 新文件；Round-0/Round-1 工件只读。状态不是 `READY`，而是 `candidate_interface_only_not_ready`。

## 运行时与测试

- 裸 `python` 首次解析到 `D:\App\miniconda3`，因缺少 NumPy 导致 import errors；该失败被识别为运行时选择错误，没有据此修改代码。
- 冻结运行时：`C:\Users\Niuly\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe`，CPython 3.12.13，NumPy 2.3.5。
- Round-1 回归：20 tests，0 failures/errors，exit 0。
- Round-2 全量：22 tests，0 failures/errors，exit 0。
- 两次独立 `run_round_2_audit.py` 的 `scientific_fingerprint` 严格相等；计时字段按设计可变。两次 refresh/100-step window 分别为 0.00456 和 0.00237，均低于 0.10 机制阈值。持久化 JSON 保留较早一次有效实测 0.00213，不把任一 CPU 值外推为 GPU 结果。

## 结构与公式

- `manuscript_round_2.md` 恰有八个 H2，顺序为 Abstract、Introduction、Related Work、Preliminaries、Method、Experimental Design、Limitations、References。
- `response_round_2.md` 恰有 C1–C11；`Author Response:`、`Revision:`、`Location:`、`Evidence:`、`Remaining Limitation:` 各 11 次，且每段顺序正确。
- manuscript/response 的 display-math 分隔符分别为 17/17 和 2/2；所有含 inline `$...$` 的行均为偶数个美元符；新增作者／audit Markdown 无控制字符或意外 tab。
- 唯一 RTC residual 为 $z_g=P_ge_g$；loss、weights、Jacobian 均从它产生。
- 单 triplet 理论秩上界 4，不能请求六秩；三个独立 identities 的联合理论上界和数值秩均为 6。
- 结构门与绝对信息门分开；当前 Jacobian 列范数没有定标入口。

## 文献与引用

- inventory：100 条；98 verified，2 single-source；ID 和 normalized title 无重复。
- verified BibTeX：98 entries；key 无重复；花括号 922/922 平衡。
- manuscript References：39 个唯一 key，全部存在于 verified BibTeX。
- P093 RefGaussian 与 P079 Ref-Gaussian 以题名、ID 和 key 显式消歧。
- Round-2 新增 P093–P100 均记录至少两个公开元数据／正式来源；近邻细粒度性能未被摘要级核验夸大。

## C1–C11 关闭矩阵

| Concern | 机制／写作修订 | 新鲜证据 | 尚未关闭的科学问题 |
|---|---|---|---|
| C1 | 增补四个直接近邻与四个信息理论先例；收缩联合新颖性 | 100/98 文献结构审计 | 全球新颖性与基线优势未证 |
| C2 | centered same-residual Cauchy；stable exact chart | exact 三路误差 $3.33\times10^{-13}$；shift loss 差 0 | 最终 autodiff/CUDA 未测 |
| C3 | 唯一 5×5 linear-RGB detector；冻结 mask/calibrator；两个 coverage 分母 | 4 detector tests | G2 真实身份未执行 |
| C4 | 穿过 projection/footprint/opacity/sort/compositing 的 dual seam | full geometry max 0；允许路径非零 | 非官方 2DGS/CUDA |
| C5 | 多 identity 独立 nuisance，共享一个 Monge owner | detector→3 identities→$18\times6$ gate | fixture 使用 oracle camera/anchor |
| C6 | 保持 far-field/single-bounce 范围 | 无 near-field/BVH 模块 | 适用域窄 |
| C7 | 资产保持 post-hoc 非贡献 | evidence boundary 明确无 PBR/asset 结果 | G4 未执行 |
| C8 | G0a/G0b；固定 2DGS、G1/G2 counts、scene bootstrap、RTX 4090 预算 | 方案与字段机械闭合 | G1–G4 均未执行 |
| C9 | 分块候选、邻接 join、group 分布与 10% 预算 | 32/96/32/4 图统计；CPU overhead 通过 | GPU/生产图未测 |
| C10 | 固定物理尺度 + full 2×2 角噪声白化 + absolute gate | $J$ 与 $10^{-3}J$ 结构相同，弱门关闭 | 阈值未由真实噪声校准 |
| C11 | 理论 residual-rank cap 前置断言 | 单环 cap/rank 4 关闭；联合 cap/rank 6 | 真实 cycles 是否互补未知 |

## 禁止性主张扫描

- 无大写 `READY` 或 `READY_FOR_EXPERIMENTS`。
- 无“优于基线”“SOTA”“真实图像提升”“物体级提升”“CUDA 通过”或“PBR 准确性”正向经验主张。
- G1、G2、G3、G4 标题均显式标记“未执行”；G0a/G0b 明确标记为已执行的机制审计而非科学实验。
- JSON 的 `not_established` 显式列出 real-image identity、Gaussian object reconstruction、official 2DGS/PGSR CUDA backward、PBR/asset、GPU scalability 与 external-baseline advantage。

## 最终判定

Round-2 已形成一个通过公式、单元和最小接口审计的候选实现，并可提交给下一轮独立方法审查。它尚不能进入无条件的大规模实验，也不能支持论文的经验主张。下一步若获审查许可，只能按冻结 G1 pilot 开始；任一 kill condition 触发即关闭 RTC。
