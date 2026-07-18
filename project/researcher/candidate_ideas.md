# 候选创新与选择矩阵

评分范围 1–5；“新颖性”是基于当前检索的相对判断，不等于专利或全球先例证明。总分按新颖性 30%、可证伪性 25%、几何收益 20%、实现成本 15%、资产价值 10% 加权，其中实现成本分数越高表示越容易。

| 候选 | 核心假设 | 新颖性 | 可证伪 | 几何收益 | 易实现 | 资产价值 | 加权分 | 判定 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| A 反射传输环 RTC-GS | 经环核验的反射对应可正向约束法线/曲率 | 3.5 | 5 | 5 | 2.5 | 4 | 4.08 | 主选，需正面对比经典理论 |
| B Fisher 可观测性门控 | 反射方向 Jacobian 的谱可预测何时启用梯度 | 4 | 5 | 4 | 3.5 | 3 | 4.12 | 与 A 合并为方法保障 |
| C 双支撑 Gaussian | 几何和反射局部场使用不同 Gaussian 支撑 | 1 | 4 | 3 | 4 | 3 | 2.75 | Ref-DGS 已直接占据，拒绝 |
| D 规范固定的多曝光逆渲染 | 显式曝光/光照/反照率 gauge 改善材质稳定性 | 3 | 5 | 2 | 4 | 5 | 3.70 | 作为实验/系统贡献 |
| E 不确定性 PBR bake 闭环 | posterior 权重可降低 GS→mesh 属性泄漏 | 3 | 4 | 2 | 4 | 5 | 3.45 | 次要交付贡献 |
| F 2D/3D GS–SDF 互助 | 反射分解后双表示优化表面 | 1 | 4 | 4 | 3 | 4 | 2.85 | MGSR/GSDF/NeuSG 等过近，拒绝 |

## A. 反射传输环一致性

**思路。** 不把高光看作同一表面点跨视图应保持颜色一致的纹理，而把它看作某个环境方向或近场反射点经过表面法线映射后的观测。匹配的是“同一反射源特征”，约束是反射方向/交点一致，而不是像素位置一致。

**最小实验。** 在已知 HDR 环境贴图的合成曲面上生成带 ground-truth reflection ID 的多视图；分别比较：全光度、反射 mask 降权、反射分支建模、RTC 正证据。主要指标为 normal MAE、curvature MAE、Chamfer/F-score；PSNR 只作外观指标。

**关键风险。** 未知环境中的反射描述子对应可能比几何优化本身更难；经典 shape-from-specular-flow 和 sparse reflection correspondences 已给出理论先例。因此贡献只能是静态多视图、远近场混合、环拒绝和 GS 梯度接入的系统化，而不能宣称发现了反射含形状信息。

## B. Fisher 可观测性门控

对候选反射对应的几何参数 \(\theta_g\) 计算

\[
J_r=\frac{\partial [r_a-r_b]}{\partial \theta_g},\qquad
H_{\mathrm{rtc}}\approx J_r^\top WJ_r.
\]

若 \(H\) 的有效秩不足或条件数过大，反射观测不能独立限制该局部几何。用

\[
\gamma(x)=\mathbb 1[\lambda_{\min}^+(H)>\tau_\lambda]\,
\min\!\left(1,\frac{\lambda_{\min}^+(H)}{\lambda_0}\right)
\]

门控几何梯度。它把“反射置信度”从图像强度启发式提升为局部可观测性，但需证明额外计算值得。

## C. 双支撑 Gaussian（拒绝）

原设想是 surface Gaussians 承担几何，reflection Gaussians 承担近场虚像，再以输运关联。Ref-DGS 2026 已明确提出 geometry Gaussians、local reflection Gaussians 与 global environment field，因此该候选不应继续作为独立创新。可将其作为对照实现，不进入主张。

## D. 规范固定的多曝光逆渲染

联合估计每视图曝光 \(g_j\)、响应参数和 PBR 属性，并显式固定

\[
\sum_j\log g_j=0,
\quad \operatorname{median}\|k_d\|=c_d,
\quad \int E(\omega)d\omega=c_E.
\]

通过多初始化和 bootstrap 报告材质方差。优势是科学可解释性；不足是规范固定并不能使问题完全可辨识，且 HDRGS/NeILF++ 等已覆盖相邻问题，适合作为严谨性贡献而非标题贡献。

## E. 不确定性携带的 PBR bake

把每个 Gaussian 的材质 ensemble 方差传播到 UV texel；高不确定区域不被强制填成“确定材质”，而输出置信图并在重渲染闭环中降低权重。它直接服务资产交付，但容易被评为工程整合；必须以导出后 relighting error、seam error 和 calibration error 证明价值。

## F. 2D/3D GS–SDF 互助（拒绝）

3DGSR、GSDF、NeuSG、MGSR、SurfaceSplat 已覆盖双表示、互相引导或循环优化。除非引入新的可观测量，否则仅更换损失或优化次序不构成充分差异。

## 最终组合

推荐方法由 A+B 构成科学核心，D+E 构成严谨输出链：

\[
\boxed{\text{RTC correspondences}}
\rightarrow
\boxed{\text{observability-gated geometry gradients}}
\rightarrow
\boxed{\text{gauge-fixed inverse rendering}}
\rightarrow
\boxed{\text{uncertainty-aware PBR bake closure}}.
\]

其中只有第一、二框应被描述为候选方法贡献；后两框是防止结论失真的必要协议。若 A 在真实反射对应上失败，则 B 仍可产出“何时反射不提供几何信息”的诊断性负结果。
