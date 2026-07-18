# RTC-GS 实验与证伪计划

## 1. 实验优先级

实验不是先做完整系统，而是依次回答四个可能杀死课题的问题：

1. **对应存在性**：普通静态多视图中能否可靠识别“同一反射源特征”？
2. **几何信息性**：正确对应是否在控制先验后独立改善法线/曲率？
3. **安全退化**：错误对应、均匀环境、粗糙/饱和反射下是否自动禁用？
4. **资产闭环**：几何改善能否传递到导出网格/PBR，而非只改善 Gaussian 内部渲染？

任何前一问题失败，都不继续扩大训练规模。

## 2. 阶段 E0：解析与玩具验证（已完成）

二维截面令

\[
\theta(x)=\theta_0+\arctan(kx),\qquad r_i=2\theta(x_i)-v_i.
\]

多个观测对应同一远场特征时要求 \(r_i=r_j\)。200 次随机扰动的纯 Python 实验显示：干净对应下 RTC 的曲率绝对误差均值为 0.0027，而只锚定平均法线的基线因不可辨识保持 1.0000；一个错误对应使未门控 RTC 误差为 0.1127，环权重拒绝后为 0.0051；无环境结构时门控启用率为 0%。这些数字仅证明构造的玩具模型符合预期，不证明真实图像可行。

本地复现检查：脚本、配置、逐试验结果和汇总可重复生成；这只是 sanity check 完成记录，不是独立审稿结论。

## 3. 阶段 E1：合成反射对应可行性

### 数据

用 Blender/Mitsuba（最终选择需核验许可证）生成 6–8 个带不同曲率的物体，每个物体 40–80 个标定视图。控制变量：

- 远场 HDR 环境的方向纹理熵：常量、低频、高频；
- 粗糙度 \(\rho\in\{0.02,0.05,0.1,0.2,0.4\}\)；
- 金属/电介质、不同 Fresnel \(F_0\)；
- 相机基线和覆盖角；
- LDR 饱和、曝光变化和传感噪声；
- 近场反射物数量、距离和遮挡。

渲染器额外输出 surface point ID、normal、reflection direction、first-bounce hit ID、BRDF lobe contribution，使“对应正确性”可直接判定。

### 对应方法

从最小方案开始：反射概率分割 → 多尺度 patch descriptor → 同一反射源候选近邻 → 三视图环 → 方向/交点混合模型。不要在 E1 先训练大模型；先用冻结 DINO/局部特征与颜色梯度建立上限/下限。

### 指标与阈值

- pair precision/recall、cycle precision、reflection-ID purity；
- 远/近场分类 AUROC；
- 方向误差、首交点误差；
- precision 优先，因为错误正梯度比漏掉观测更危险。

杀死条件：在高频远场、\(\rho\le0.1\)、无饱和的有利设置中，三视图环 precision 仍低于 0.60，或相对随机/颜色近邻无稳定优势。

## 4. 阶段 E2：固定对应的几何上限

先用 ground-truth reflection ID，隔离“约束是否有效”与“匹配是否有效”。底座选 2DGS/PGSR 之一，表面法线来自 ray–splat 交点。比较：

1. 标准 photometric；
2. reflection mask 删除；
3. SSR-GS 风格反射降权；
4. 更强 reflection shader、无 RTC；
5. RTC 远场方向项；
6. RTC 远+近场；
7. RTC + Fisher 门控。

主要指标：normal MAE、curvature MAE、Chamfer-L1、F-score@阈值、mesh completeness。次要指标：PSNR/SSIM/LPIPS。报告反射区域与非反射区域的分层指标。

通过条件：至少三个物体族中，RTC 相对“仅降权”在反射区域 normal MAE 有一致改善，并且不以非反射区域显著退化换取。统计使用按场景配对 bootstrap 置信区间，不把每像素当独立样本。

## 5. 阶段 E3：预测对应与可观测性校准

把 E1 的软对应替换 ground truth。验证信息矩阵

\[
H_{\mathrm{rtc}}=J_r^\top WJ_r
\]

的最小正特征值/条件数是否预测几何收益或失败。绘制 reliability diagram：门控置信度分箱与实际 normal improvement 的关系；报告 ECE/Brier score。

关键消融：

- 无 cycle；
- 双视图与三视图 cycle；
- 图像强度置信度 vs Fisher 可观测性；
- Huber/截断核；
- 错误对应注入率 0–50%；
- 环境方向纹理熵和相机基线。

杀死条件：门控分数与实际几何收益无相关，或完整方法不优于高 precision hard filtering。

## 6. 阶段 E4：联合 PBR 与网格闭环

在 E2/E3 几何稳定后才加入材质和光照。比较 NeRO/Factored-NeuS、GS-IR/R3DG/IRGS/Ref-Gaussian 类基线。固定曝光/光照/反照率 gauge，并以 5–10 个不同初始化报告材质方差。

输出指标：

- 几何：Chamfer、normal consistency、curvature；
- 材质：albedo/roughness/F0 MAE（仅合成真值）；
- 光照：HDR environment scale-aligned error；
- 重光照：novel-light PSNR/LPIPS；
- 资产：GS render vs baked mesh render 的 hold-out gap、UV seam gradient、texel uncertainty calibration；
- 资源：显存、训练时间、推理 FPS、mesh/texture 文件大小。

闭环有效的判据是 hold-out 新视图/新光照的 mesh gap 降低，而不是只降低训练视图误差。

## 7. 真实数据协议

至少包含：Shiny Blender（合成真值）、DTU/对象扫描的光泽子集、NeRO/Glossy Synthetic/真实反射对象，以及自采静态对象。具体数据许可证、下载地址和评价脚本需在执行前逐项核验。

自采建议：

- RAW 拍摄、固定白平衡，记录曝光；
- ColorChecker/灰卡用于响应和颜色标定；
- 偏振对仅作为诊断，不进入“普通 RGB”主设置；
- 哑光扫描喷剂/结构光扫描提供只用于评估的几何真值；
- 拍摄空环境球或 HDR panorama 作为上限实验，但主设置仍为未知环境；
- 单独采集低纹理环境、饱和金属、复杂近场互反射失败集。

## 8. 报告规范

- 预注册主指标与杀死条件；不按结果修改主指标。
- 每个表明确输入先验、相机数量、是否用 mask/HDR/单目基础模型。
- 结果使用场景级均值与置信区间，公开逐场景数据。
- 图像指标与几何/PBR 指标不混成单一分数。
- 失败案例按“无对应、错误对应、低秩、传输模型错、材质非辨识、网格泄漏”分类。
- 当前所有全系统性能栏均应写 `TBD—requires experiment`。
