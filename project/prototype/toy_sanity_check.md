# 二维反射传输环 sanity check

## 1. 目的与非目的

唯一目的：检查“同一远场反射特征的方向一致性”在解析二维模型中是否补充曲率信息，以及错误对应/无信息门控是否按预期工作。

它不包含图像、描述子、3DGS、真实 BRDF、真实相机噪声或 mesh；不能用于声称三维方法有效、优于基线，也不能用于任何审稿终态判断。

## 2. 可复现资产

- 脚本：project/prototype/src/toy_reflection_cycle.py
- 配置：project/prototype/configs/toy_reflection_cycle.json
- 逐试验结果：project/prototype/results/toy_reflection_cycle_trials.csv
- 汇总 JSON：project/prototype/results/toy_reflection_cycle_summary.json
- 自动报告：project/prototype/results/toy_reflection_cycle_results.md

脚本只依赖 Python 标准库。

## 3. 生成模型

二维曲面截面法线角为

\[
\theta(x)=\theta_0+\arctan(kx),
\]

真值曲率 \(k^\star=0.75\)，平均法线偏置 \(\theta_0=0.18\) rad。采样位置为

\[
x=(-0.8,-0.4,0,0.4,0.8).
\]

同一远场环境方向 \(\ell=-0.65\) rad 被五个观测看到。二维反射定律为

\[
r_i=2\theta(x_i)-v_i.
\]

生成相机视线时令 \(v_i=2\theta^\star(x_i)-\ell\)，所以真值下所有 \(r_i=\ell\)。优化时只知道 \(x_i,v_i\) 及同组关系，不知道 \(\ell\)。位置加入标准差 \(0.006\) 的高斯扰动。

## 4. 目标与信息门控

\[
\mathcal L(k)=
\frac{1}{\sum_{i<j}w_iw_j}
\sum_{i<j}w_iw_j
\rho_\delta\!\left(
\operatorname{wrap}(r_i(k)-r_j(k))
\right),
\]

\(\delta=0.12\) rad。曲率在 \([-1.5,2.0]\) 的 7001 点网格求最小。有限差分信息量为

\[
\mathcal I(k)=
\frac{\mathcal L(k-h)-2\mathcal L(k)+\mathcal L(k+h)}{h^2}.
\]

少于三个正权观测或 \(\mathcal I<10^{-4}\) 时，RTC 关闭并返回初值 \(k_0=-0.25\)。

## 5. 三种情形

1. **clean**：五个观测来自同一远场特征。
2. **one_false_match**：第 5 个方向偏移 \(0.55\) rad；未门控权重 1，cycle-rejected 权重 0.03。
3. **no_environment_structure**：所有权重为 0，模拟均匀环境或无法确认同源关系。

固定随机种子 20260717，运行 200 次位置扰动。

## 6. 已生成结果

| 情形 | 方法 | 曲率估计 mean±std | 绝对误差 mean±std | 信息量均值 | 启用率 |
|---|---|---:|---:|---:|---:|
| clean | diffuse_only | -0.2500±0.0000 | 1.0000±0.0000 | 0.0000 | 0% |
| clean | rtc_ungated | 0.7502±0.0035 | 0.0027±0.0023 | 1.9219 | 100% |
| clean | rtc_cycle_gated | 0.7502±0.0035 | 0.0027±0.0023 | 1.9219 | 100% |
| one_false_match | diffuse_only | -0.2500±0.0000 | 1.0000±0.0000 | 0.0000 | 0% |
| one_false_match | rtc_ungated | 0.8627±0.0086 | 0.1127±0.0086 | 0.1728 | 100% |
| one_false_match | rtc_cycle_gated | 0.7525±0.0056 | 0.0051±0.0034 | 1.3810 | 100% |
| no_environment_structure | rtc_cycle_gated | -0.2500±0.0000 | 1.0000±0.0000 | 0.0000 | 0% |

## 7. 结论边界

可得：该构造中正确反射组能识别曲率；错误对应会偏置；已知错误边降权可恢复；无对应时关闭不会伪造曲率。

不可得：真实图像能否提取 reflection ID；cycle 能否识别错误边；三维所有自由度是否可观测；RTC 是否优于任何完整方法；真实时间、显存、mesh 或材质质量。

## 8. 运行

    python project/prototype/src/toy_reflection_cycle.py --config project/prototype/configs/toy_reflection_cycle.json --output project/prototype/results

本地已生成 1400 条 trial 行。正式复现可在隔离输出目录重跑并比较 JSON/CSV；本轮未删除现有结果。
