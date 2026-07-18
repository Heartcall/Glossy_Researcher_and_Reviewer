# RTC-GS 退化、规范与不可辨识性分析

## 1. 材质—照明—曝光尺度

简化图像 \(I_j\approx g_jk_dE\)。对任意 \(a,b>0\)，

\[
k_d'=ak_d,\qquad E'=bE,\qquad g_j'=\frac{g_j}{ab}
\]

保持图像不变。曝光、albedo 与环境统计约束只选择一个代表，空间变化照明与 albedo 仍可互补。检测依赖多初始化协方差、灰卡/HDR 上限实验与 novel-light hold-out；只能声称“所选 gauge 下可重放”。

## 2. 反射对应的几何退化

二维中若只要求 \(r_i=2\theta_i-v_i=r_j\)，所有法线共同加常数会使所有反射方向共同旋转而仍满足相等。因此 RTC 可约束法线差/曲率，却不必约束绝对法线；需要轮廓、低反射光度或法线锚。

低秩情形包括：

1. 相机基线近零；
2. 对应只沿单方向变化；
3. 平面镜与远场环境共同旋转；
4. 环境常量/轴对称；
5. 高粗糙度使多个方向不可区分。

检测使用未阻尼 \(J^\top WJ\) 的有效秩、最小正特征值与条件数；防护是 \(\gamma=0\) 安全退化、绝对几何锚和分布化反射。

## 3. 错误对应的自洽退化

三个错误匹配也可能形成描述子闭环，并移动几何使方向残差变小。防护包括：对应从停止梯度几何提取；mutual top-\(k\)、可见性、尖锐度和方向/端点残差联合；长环诊断；错误边注入；限制单边 influence。重复环境纹理仍可能通过局部检查，必须用合成 reflection ID 量化 precision。

## 4. 远场—近场混合退化

有限但较远的反射物可被远场和近场模型同时近似，\(q_{ab}\) 与场景尺度耦合。需固定相机尺度，比较方向/endpoint likelihood，按距离 sweep 校准。单一 cubemap 不能支持“处理全部近场反射”的结论。

## 5. Gaussian 几何退化

- **透明厚壳**：多个低 opacity 层可重放颜色但无单一表面；薄化/depth distortion 抑制，过强会伤害真实薄层。
- **尺度—opacity 等价**：扩大 footprint 同时降低 opacity 近似保持覆盖；需限制 footprint、densification 与 primitive budget。
- **法线符号**：\(n\) 与 \(-n\) 对部分法线项等价；用可见相机统一朝向，双面表面另建模。
- **外观伪几何**：SH/residual 在错误位置记忆训练视图；需 stop-gradient、hold-out geometry 与等容量负对照。

## 6. BRDF 与照明退化

粗糙度可由环境高频补偿；\(F_0\)、金属度和基色在有限视角下相关；法线微扰可由粗糙度补偿；间接光可被 residual 吸收。检测依赖多照明 hold-out、参数 covariance、已知材质合成真值和固定几何上限。能量守恒/平滑只缩小解空间，不能保证唯一。

## 7. 相机与几何共退化

姿态/焦距误差可被表面形变吸收。主设置固定标定；鲁棒性实验注入旋转、平移和焦距误差。若联合优化相机，必须增加非反射 feature reprojection 锚并报告 pose error。

## 8. 不确定性退化

异方差 NLL 若缺少 \(\log\sigma^2\) 项，方差可趋于无穷；即使保留该项，模型错下仍会失校准。ensemble 只反映所选初始化/模型族。需报告 NLL、coverage、reliability diagram，并保留 \(T_u\)。

## 9. Gaussian-to-mesh 退化

训练视图 closure 可由 UV 记忆外观而不修正 mesh。防护：

1. 只烘焙视角无关 PBR 通道；
2. hold-out view 与 novel-light closure；
3. 固定 texture/triangle budget；
4. 报告 SeamGrad、BakeGap、自交和 non-manifold；
5. 等容量直接 texture fitting 负对照。

## 10. 杀死条件

- 有利合成条件 cycle precision 低于 0.60；
- 真值对应 RTC 不优于仅降权；
- 信息谱不能预测局部几何收益；
- 错误边率小幅增加即不可恢复；
- 容量匹配或禁用外部先验后收益消失；
- bake 只改善训练视图；
- 材质多初始化差异大但渲染相同，额外照明仍不能消歧。

## 11. 当前边界

二维 sanity check 只覆盖曲率参数、一个错误对应和无信息关闭。其余退化尚未实验。本文件是待测试清单，不是稳健性证据。
