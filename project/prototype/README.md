# RTC-GS 研究原型

## 当前内容

- `src/literature_harvest.py`：多源候选发现与元数据核验。
- `src/fulltext_collect.py`、`src/arxiv_core_collect.py`：公开全文收集。
- `src/reading_extract.py`：PDF 文本提取与阅读辅助。
- `src/curate_inventory.py`、`src/export_verified_bib.py`：人工清洗后的清单与 BibTeX 导出。
- `src/toy_reflection_cycle.py`：二维反射传输环可辨识性玩具实验。

## 玩具实验目的

对一维曲率参数 \(k\) 的二维截面，法线角写为

\[
\theta(x)=\theta_0+\arctan(kx).
\]

若多个观测对应同一远场环境特征，则反射定律给出

\[
r_i=2\theta(x_i)-v_i,
\qquad r_i=r_j.
\]

漫反射/轮廓锚只固定 \(\theta_0\)，不能识别 \(k\)；反射方向的成对一致性为 \(k\) 提供额外信息。脚本同时测试一个错误对应，以及完全没有环境结构时的禁用行为。

## 运行

```powershell
python project/prototype/src/toy_reflection_cycle.py `
  --config project/prototype/configs/toy_reflection_cycle.json `
  --output project/prototype/results
```

依赖仅为 Python 标准库。输出包含逐试验 CSV、汇总 JSON 和 Markdown 报告。

## 非目标

该原型没有实现 3DGS、图像反射匹配、PBR 渲染或真实数据训练。它只回答“在对应正确时，反射定律是否可能补充曲率信息”，不能作为方法有效性的经验结论。
