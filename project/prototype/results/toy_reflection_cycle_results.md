# 反射传输环二维玩具实验

该实验只检验信息机制，不是 3DGS 性能实验。真值曲率为 `0.75`；漫反射/轮廓项只锚定平均法线，因此 `diffuse_only` 不可识别曲率。

| 情形 | 方法 | 曲率估计 mean±std | 绝对误差 mean±std | 信息量均值 | 启用率 |
|---|---|---:|---:|---:|---:|
| clean | diffuse_only | -0.2500±0.0000 | 1.0000±0.0000 | 0.0000 | 0.0% |
| clean | rtc_cycle_gated | 0.7502±0.0035 | 0.0027±0.0023 | 1.9219 | 100.0% |
| clean | rtc_ungated | 0.7502±0.0035 | 0.0027±0.0023 | 1.9219 | 100.0% |
| no_environment_structure | rtc_cycle_gated | -0.2500±0.0000 | 1.0000±0.0000 | 0.0000 | 0.0% |
| one_false_match | diffuse_only | -0.2500±0.0000 | 1.0000±0.0000 | 0.0000 | 0.0% |
| one_false_match | rtc_cycle_gated | 0.7525±0.0056 | 0.0051±0.0034 | 1.3810 | 100.0% |
| one_false_match | rtc_ungated | 0.8627±0.0086 | 0.1127±0.0086 | 0.1728 | 100.0% |

## 解释边界

- `clean` 检验同一环境特征的多观测反射方向一致性是否识别曲率。
- `one_false_match` 检验一个错误对应对未门控与环拒绝权重的影响。
- `no_environment_structure` 将对应权重置零，模拟均匀/无可匹配结构的环境；安全行为是保持初值并报告未启用。
- 数值结果不能推出真实图像上能提取可靠对应，也不能证明相对 SSR-GS、Ref-NeuS 或经典 specular-flow 的优势。

## 复现

```powershell
python project/prototype/src/toy_reflection_cycle.py --config project/prototype/configs/toy_reflection_cycle.json --output project/prototype/results
```
