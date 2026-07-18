# 核心文献精读卡片

## 使用说明

- 本文件记录 28 篇全文精读和 6 篇部分阅读；页码以下载 PDF 的页面编号为准。
- “证据”只转述论文报告的实验范围，不把作者结论当作本项目已复现实验。
- “局限”分为论文自述与本研究据任务边界作出的推断；推断均明确标注。
- 现行清单 ID 可能与下载时原始 ID 不同，括号内保留全文文件 ID 以便追溯。

## A. 反射外观与光泽表面

### P001 Ref-NeRF: Structured View-Dependent Appearance for Neural Radiance Fields

- **问题/机制**：标准 NeRF 的视角 MLP 难以表达光滑反射。方法在法线处将视线反射，采用 integrated directional encoding，并将颜色拆为漫反射和视角相关项；同时用预测法线与密度梯度法线的一致性、背向法线约束稳定几何（pp.4–6）。
- **证据**：论文在 Shiny Blender 等反射数据上比较新视角质量并给出法线相关消融（pp.6–8）；这些是来源报告，未在本项目复现。
- **局限/迁移**：它结构化了反射方向，却仍以外观拟合为主，不输出可验证 PBR 材质或资产网格。可迁移 IDE 与法线正则；不可直接把渲染提升解释为几何提升。
- **开放问题**：反射方向残差能否成为几何正证据而非更强外观容量？**置信度：高**。

### P006 GaussianShader: 3D Gaussian Splatting with Shading Functions for Reflective Surfaces

- **问题/机制**：用 Gaussian 最短轴估计法线，并引入法线—几何一致性；颜色由漫反射、简化镜面 shader 和剩余球谐残差组成，镜面项采用反射方向及近似微表面机制（pp.3–5）。
- **证据**：在反射物体数据上报告与 3DGS、Ref-NeRF 等的图像质量和效率比较，并消融法线与 shader（pp.5–8）。
- **局限/迁移**：残差 SH 可吸收未解释反射，因而漂亮渲染不保证材质或几何可辨识。可迁移表面对齐法线和快速 shader；本项目应阻止残差对几何回传。
- **开放问题**：反射残差容量与几何偏差之间的定量关系。**置信度：高**。

### P007 NeRO: Neural Geometry and BRDF Reconstruction of Reflective Objects from Multiview Images

- **问题/机制**：以 SDF 表面为核心，第一阶段使用分解的直接/间接光网络与 split-sum 近似恢复几何，第二阶段用更物理的蒙特卡洛积分恢复 BRDF、光照及网格（pp.4–8）。
- **证据**：在合成和真实反射物体上报告几何、材质、重光照与新视角结果，并分析分阶段优化（pp.8–14）。
- **局限/迁移**：论文自述复杂物体/光照仍有失败，整体为物体中心、训练较慢（p.14）。它是“光泽几何+材质”最强近邻之一；本项目只能在显式 GS 效率和反射对应信息上区分。
- **开放问题**：显式表面是否能在不牺牲 NeRO 分解质量的条件下加速。**置信度：高**。

### P019 Ref-NeuS: Ambiguity-Reduced Neural Implicit Surface Learning for Multi-View Reconstruction with Reflection

- **问题/机制**：把反射区域的跨视图不一致建模为异方差/异常性，并以 reflection score 调节监督；同时使用反射方向表示视角外观，降低错误光度一致性对 SDF 的破坏（pp.3–6）。
- **证据**：在反射物体上报告表面重建和图像指标，并比较无反射建模/无不确定性的变体（pp.6–8）。
- **局限/迁移**：主要策略是降低污染观测权重，而非利用反射对应主动估计法线；论文也指出复杂反射与几何仍有失败（p.8）。这是 RTC-GS 必须击败的“仅降权”基线。
- **开放问题**：被降权的信息中有多少其实可由反射定律回收？**置信度：高**。

### P027 NeRF-Casting: Improved View-Dependent Appearance with Consistent Reflections

- **问题/机制**：从表面沿反射方向发射锥/分布化射线，用 vMF 等方向分布和抗锯齿采样捕获反射中的空间一致结构，而不是只在单点查询视角 MLP（pp.3–5）。
- **证据**：在反射数据上报告新视角改进与反射一致性可视化（pp.6–7）。
- **局限/迁移**：目标仍是外观合成；论文局限页讨论高计算成本、几何/反射失败情形（p.7）。可借鉴反射锥和空间尺度，但反射 ray tracing 本身不新。
- **开放问题**：沿锥采样得到的跨视图结构能否反过来提供局部几何 Fisher 信息？**置信度：高**。

### P030 Factored-NeuS: Reconstructing Surfaces, Illumination, and Materials of Possibly Glossy Objects

- **问题/机制**：分阶段联合体/表面表示，显式预测可见性和间接光，并用球面 Gaussian 等照明/BRDF 因子重建可能光泽的对象（pp.2–5）。
- **证据**：论文在合成与真实对象上报告几何、材质和重光照结果，并比较分阶段与联合组件（pp.5–8）。
- **局限/迁移**：与本任务的输出非常接近，但仍是神经隐式和多阶段系统；其光照/材质分解可作为质量上界近邻。不可把“联合几何材质光照”作为新颖性。
- **开放问题**：显式 GS 的加速是否会牺牲入射光场表达和几何精度？**置信度：高**。

### P057 SSR-GS: Separating Specular Reflection in Gaussian Splatting for Glossy Surface Reconstruction（全文文件 P063）

- **问题/机制**：用 mip-cubemap 建模直接镜面反射、IndiASG 建模间接反射；以可见视图颜色偏差构造 reflection score，降低反射区域光度权重，并使用 VGGT 深度/法线先验（pp.4–9）。
- **证据**：预印本报告合成与真实光泽表面上的几何/渲染指标和组件消融（pp.10–13）；尚需独立复现。
- **局限/迁移**：它直接占据“反射分离+反射降权+几何先验”。RTC 只能声称把通过环验证的反射转为正约束；若只做 mask/gating 即重复。预印本时间近，投稿前需持续复查。
- **开放问题**：reflection score 与真正可观测反射方向信息是否相关？**置信度：高**。

## B. Gaussian 表面与网格

### P009 PGSR: Planar-Based Gaussian Splatting for Efficient and High-Fidelity Surface Reconstruction

- **问题/机制**：以平面 Gaussian 和无偏 ray–plane 交点获得深度/法线，结合单视图与多视图几何约束、曝光补偿并提取网格（pp.3–6）。
- **证据**：在 DTU、Tanks and Temples 等报告渲染和几何指标、效率与消融（pp.6–10）。
- **局限/迁移**：适合本项目的几何底座，但不显式解决非 Lambertian 光度；曝光补偿也可能吸收物理外观误差（本研究推断）。
- **开放问题**：在强高光下，unbiased depth 是否仍会被错误 Gaussian 位置破坏？**置信度：高**。

### P010 Gaussian Opacity Fields: Efficient Adaptive Surface Reconstruction in Unbounded Scenes

- **问题/机制**：将离散 Gaussian 诱导为连续 opacity field，以射线求交/法线和自适应 marching tetrahedra 抽取表面（pp.3–5）。
- **证据**：在有界/无界场景报告表面和渲染结果，比较网格质量及速度（pp.6–9）。
- **局限/迁移**：论文指出四面体/Delaunay 构建和重复 opacity 查询带来成本（p.10）。适合作为 mesh 提取器，但 opacity 连续化不会自动纠正反射诱导的 Gaussian 偏移。
- **开放问题**：反射几何置信度能否传播到 tetrahedral extraction。**置信度：高**。

### P015 DN-Splatter: Depth and Normal Priors for Gaussian Splatting and Meshing

- **问题/机制**：引入传感器或单目深度/法线先验、梯度感知深度损失和法线平滑，再进行 Poisson 等网格重建（pp.3–5）。
- **证据**：在室内数据上报告深度、法线、mesh 与渲染指标（pp.5–8）。
- **局限/迁移**：效果依赖输入深度或 Omnidata 类先验的域内准确性；不是反射专用。可作为稳定底座和“强先验”基线，但必须单独报告先验贡献。
- **开放问题**：基础模型先验在高光区域是否产生有方向的系统偏差？**置信度：高**。

### P023 3DGSR: Implicit Surface Reconstruction with 3D Gaussian Splatting

- **问题/机制**：建立 SDF 与 Gaussian opacity 的映射，并加入深度/法线一致性，使显式 GS 渲染和隐式连续表面联合优化（pp.3–5）。
- **证据**：论文报告几何、渲染和效率对比，以及 SDF/一致性损失消融（pp.6–9）。
- **局限/迁移**：双分支增加复杂度，SDF 信号仍受 Gaussian 外观训练质量影响。可作连续表面辅助，但“GS+SDF”不能构成新贡献。
- **开放问题**：反射门控应施加在共享参数还是只施加在 Gaussian 分支？**置信度：高**。

### P025 RaDe-GS: Rasterizing Depth in Gaussian Splatting

- **问题/机制**：推导与透视投影/footprint 一致的空间变化深度和法线，而非给每个 splat 使用常数深度，从 rasterization 获得更准确几何量（pp.4–6）。
- **证据**：在多类场景报告深度、法线、表面和渲染比较（pp.6–11）。
- **局限/迁移**：改进的是 rasterizer 几何测量，不解决输入光度的反射歧义。可迁移其深度/法线计算作为 RTC 的可微交点。
- **开放问题**：空间变化深度对反射方向 Jacobian 的条件数影响。**置信度：高**。

### P028 GSDF: 3DGS Meets SDF for Improved Rendering and Reconstruction

- **问题/机制**：维护 Gaussian 与 SDF 两分支，用 GS 深度引导 SDF 采样、以 SDF 控制 Gaussian 密度，并施加几何一致性（pp.3–6）。
- **证据**：在表面/渲染基准报告双向收益和消融（pp.6–9）。
- **局限/迁移**：论文局限讨论额外计算及两个表示相互依赖（p.9）。它否定了“简单互助双表示”的新颖性，但其采样机制可用于原型。
- **开放问题**：两个分支在反射错误下会互相纠错还是互相确认偏差？**置信度：高**。

### P031 Quadratic Gaussian Splatting

- **问题/机制**：用局部二次/抛物面 primitive 代替一阶平面，配合测地密度与 ray–quadric 求交表达曲率（pp.3–6）。
- **证据**：在表面重建和新视角数据上报告对平面/3D Gaussian 的几何与渲染改进（pp.6–8）。
- **局限/迁移**：二阶自由度也更容易被错误高光梯度驱动（本研究推断）；论文未专门处理反射场景。可用于测试 RTC 是否真正约束曲率。
- **开放问题**：反射对应是否比漫反射光度更能约束 quadric 的二阶参数？**置信度：高**。

### P034 MGSR: 2D/3D Mutual-boosted Gaussian Splatting...（全文文件 P034）

- **问题/机制**：2D 与 3D Gaussians 交替互助，并进行与照明相关的反射/透射成分分解，以适应多种光照条件下的表面重建（pp.3–5）。
- **证据**：论文在 Shiny、OmniObject3D、DTU 等报告几何与渲染结果（pp.6–8）。
- **局限/迁移**：与本课题高度相邻，双表示和分解已被占据；交替训练增加复杂度。它仍未等同于显式 reflection-ID 环，但需做直接基线。
- **开放问题**：其提升来自成分分解、双表示，还是外部先验？**置信度：高**。

### P036 SurfaceSplat: Connecting Surface Reconstruction and Gaussian Splatting

- **问题/机制**：由 SDF 得到粗表面，初始化 3DGS，利用新视图再细化表面，形成 surface↔splat 循环（pp.2–5）。
- **证据**：在 DTU、MobileBrick/稀疏场景上报告几何与渲染结果（pp.5–8）。
- **局限/迁移**：不是光泽专用，循环可能把未建模反射的伪几何带回 SDF（本研究推断）。说明 mesh/SDF 闭环已存在。
- **开放问题**：闭环中应该在哪一处切断无约束反射梯度？**置信度：高**。

### P041 NeuSG: Neural Implicit Surface Reconstruction with 3D Gaussian Splatting Guidance（全文文件 P043）

- **问题/机制**：以 SDF 法线引导 Gaussian 最短轴/薄尺度，同时用 Gaussian 渲染信号指导隐式表面，联合获得网格和外观（pp.3–5）。
- **证据**：在标准表面数据上报告几何和渲染对比（pp.5–8）。
- **局限/迁移**：依赖两个表示的初始化/对齐，且未显式处理光泽。可作为 SDF–GS 底座，不构成主创新。
- **开放问题**：反射对应应作用于连续 SDF 法线还是离散 Gaussian 法线？**置信度：高**。

### P042 2D Gaussian Splatting for Geometrically Accurate Radiance Fields（全文文件 P047）

- **问题/机制**：以 2D oriented disks、透视正确的 ray–splat 交点、depth distortion 与 normal consistency 改善几何准确性（pp.3–5）。
- **证据**：论文在 DTU/Tanks and Temples 等报告 mesh、depth 与图像结果（pp.5–7），总结见 p.8。
- **局限/迁移**：表面表达适合 RTC，但外观仍可使用视角相关 SH，未解决物理材质分解。它是最直接的实现底座候选之一。
- **开放问题**：reflection-cycle loss 是否能在不加 SDF 的条件下稳定 2D splat 法线。**置信度：高**。

### P033 Volume Rendering of Neural Implicit Surfaces (VolSDF)

- **问题/机制**：用 SDF 经 Laplace CDF 构造密度，并给出 opacity 近似误差界与自适应采样（pp.3–7）。
- **证据**：在多视图表面数据上报告无 mask/有 mask 的重建表现（pp.7–9）。
- **局限/迁移**：提供连续表面和采样理论，不是反射模型；可用于建立几何基线和误差控制。
- **开放问题**：光度模型错误时 opacity error bound 是否仍与几何误差相关？**置信度：高**。

## C. Gaussian 逆渲染与光传输

### P008 Relightable 3D Gaussians (R3DG)

- **问题/机制**：为 Gaussian 赋法线、BRDF 与光照属性，并用基于点的 ray tracing/BVH 估计可见性及间接光，实现 PBR 重光照（pp.4–10）。
- **证据**：论文在合成/真实数据报告新视角、重光照、材质编辑和速度（pp.10–14）。
- **局限/迁移**：点表示本身不等于连续可交付表面，几何误差会污染 BRDF。可复用 visibility/trace 基础设施；不可声称首次 GS PBR。
- **开放问题**：反射对应能否改善其法线，从而降低材质补偿。**置信度：高**。

### P024 IRGS: Inter-Reflective Gaussian Splatting with 2D Gaussian Ray Tracing

- **问题/机制**：对 2D Gaussians 建立 ray tracing，并以完整渲染方程/蒙特卡洛路径处理物体间反射（pp.3–5）。
- **证据**：报告反射场景的新视角、材质/重光照及效率比较（pp.6–8）。
- **局限/迁移**：计算明显高于纯 rasterization，且传输正确性依赖几何。它直接覆盖“GS 光追间接反射”，但尚可作为近场 endpoint 计算器。
- **开放问题**：是否可只对高信息 reflection correspondences 稀疏追踪。**置信度：高**。

### P032 RTR-GS: 3D Gaussian Splatting for Inverse Rendering with Radiance Transfer and Reflection

- **问题/机制**：混合 radiance transfer 与 deferred reflection，以高/低频反射表示和 PBR 属性分解实现实时逆渲染（pp.3–5）。
- **证据**：论文在逆渲染/重光照数据上报告图像、材质和效率（pp.5–8）。
- **局限/迁移**：论文指出远场环境假设和复杂互反射能力有限（p.8）。远近场分开是本项目必须保留的设计，而非仅用 cubemap。
- **开放问题**：局部近场误差是否能由 endpoint-cycle 检测。**置信度：高**。

### P044 GS-IR: 3D Gaussian Splatting for Inverse Rendering（全文文件 P049）

- **问题/机制**：由渲染深度导出法线，预烘焙遮挡/可见性体，结合环境光与 PBR 属性进行分解（pp.3–6）。
- **证据**：在合成和真实数据报告材质、光照、重光照与效率（pp.6–8）。
- **局限/迁移**：预烘焙阶段与后续优化的梯度图不完全连通，间接光为近似；几何偏差可能由材质补偿。可作为快速 PBR 基线。
- **开放问题**：显式 gauge 和 uncertainty 是否能暴露被单点估计隐藏的歧义。**置信度：高**。

### P052 SVG-IR: Spatially-Varying Gaussian Splatting for Inverse Rendering（全文文件 P057）

- **问题/机制**：以空间变化的 Gaussian 顶点/属性提高材质和间接光表达，进行物理逆渲染（pp.3–5）。
- **证据**：论文报告重光照、材质分解与编辑结果（pp.6–8）。
- **局限/迁移**：空间变化属性增加内存与优化自由度，易与错误几何互相补偿（后半句为本研究推断）。可作为更强 appearance baseline。
- **开放问题**：更强属性容量是否降低 reflection-cycle 对几何的边际收益？**置信度：高**。

### P053 BiGS: Bidirectional Gaussian Primitives for Relightable 3D Gaussian Splatting（全文文件 P058）

- **问题/机制**：使用分别依赖入射与出射方向的双向球谐/primitive，在 one-light-at-a-time 条件下学习可重光照表示（pp.3–6）。
- **证据**：论文在 OLAT 数据上报告新光照与新视角性能（pp.6–8）。
- **局限/迁移**：不显式恢复法线/PBR，且依赖 OLAT 采集。它说明方向双变量表示已有，但不直接解决普通静态照片的辨识。
- **开放问题**：无 OLAT 时双向表示的 gauge 是否不可控？**置信度：高**。

## D. 神经入射光场与逆渲染

### P013 TensoIR: Tensorial Inverse Rendering

- **问题/机制**：以张量分解特征场共享 radiance 与 PBR 分支，通过二次 ray marching 估计可见性/间接光，实现较快逆渲染（pp.3–6）。
- **证据**：报告材质、法线、重光照和训练时间，含约 5 小时级设置（pp.7–8）。
- **局限/迁移**：二次反弹仍有采样成本，且未形成显式网格资产链。可作为速度/质量参照。
- **开放问题**：稀疏反射对应是否比密集二次采样更高效地提供几何信息？**置信度：高**。

### P014 NeILF: Neural Incident Light Field for Physically-based Material Estimation

- **问题/机制**：在已重建几何上学习 5D incident light field 与 Disney BRDF；用材质平滑、Lambertian 等正则抑制光照—材质歧义（pp.4–7）。
- **证据**：论文报告材质/重光照和与基线比较（pp.8–13）。
- **局限/迁移**：论文自述复杂场景仍受固定几何质量和歧义影响（p.14）。本项目必须显式承认 gauge，不能把正则后的单解称为真材质。
- **开放问题**：几何不确定性如何传播到 incident field 和 UV 属性。**置信度：高**。

### P021 NeILF++: Inter-Reflectable Light Fields for Geometry and Material Estimation

- **问题/机制**：联合 incident/outgoing light fields、SDF、材质和光照，并用 interreflection consistency 约束多次反射（pp.3–5）。
- **证据**：论文在几何、材质、重光照数据上报告联合优化收益（pp.5–7）。
- **局限/迁移**：论文指出 HDR 输入/高动态范围信息和计算成本的重要性（p.7）。它已覆盖“互反射一致性联合几何材质”，RTC 必须强调离散反射对应及 GS 可观测性，而不是泛称 interreflection consistency。
- **开放问题**：LDR 饱和时反射环还能保留多少方向信息？**置信度：高**。

## E. 部分阅读文献（不据此作细粒度结论）

### P011 NeRFReN

只核对摘要、引言和方法概要：通过 transmitted/reflected radiance fields 分层建模含反射场景。它是反射分层先例，但本次未完成全部实验/局限逐页核验。**访问：partial；置信度：中**。

### P016 NeuS

只核对 SDF 到 volume rendering 的核心推导和摘要；其 unbiased surface rendering 是连续表面基线。未完成全部实验表逐项读取。**访问：partial；置信度：中**。

### P017 NeRFactor

只核对形状、反照率、BRDF、环境光和可见性的因子化框架。可作为逆渲染基础先例；具体数字未用于本项目陈述。**访问：partial；置信度：中**。

### P051 PhySG（全文文件 P056）

只核对以 spherical Gaussians 表示光照/BRDF 并支持材质编辑和重光照的核心方法。它覆盖 SG 物理逆渲染先例。**访问：partial；置信度：中**。

### P065 NeRV（全文文件 P083）

只核对神经反射率与可见性场的任务与主要表示；未对全部消融和局限逐页审计。**访问：partial；置信度：中**。

### P067 UNISURF（全文文件 P085）

只核对 occupancy/surface 与 radiance field 统一的核心方法；用于历史谱系，不支撑反射相关结论。**访问：partial；置信度：中**。

## F. 综合结论

1. 反射外观建模、反射降权、GS–SDF、GS ray tracing、PBR Gaussian、mesh-in-the-loop 均已有强先例。
2. 文献支持“反射是错误光度梯度的来源”，经典理论也支持“反射运动含形状信息”；但现代 GS 文献中，后者尚未形成带错误环拒绝和可观测性门控的完整训练协议。
3. 因而本项目最小科学问题应是：反射对应在何种条件下提供独立几何信息，以及如何在无信息/错误对应时安全退化。
4. 28 篇全文精读足以决定原型方向，但不足以证明全球新颖性；投稿前仍需按新论文引用网络滚动更新。

## G. Round-1 直接近邻卡片（摘要／方法概述级）

P076--P085 由正式审稿 C1 指定后补入，均完成双源元数据与官方摘要／方法概述核验，但未进入本地全文精读计数。逐项来源、输入、表示、监督、变量、梯度路径和公式级差异见 `direct_neighbor_audit_round_1.md`。

- **P076 GS-2DGS**：foundation depth/normal priors 与 2DGS/PBR 直接服务反射物体 geometry；是物体级直接基线，不含 reflection-ID cycle 或信息谱 gate。
- **P077 GlossyGS**：material priors、hybrid geometry/material 与 normal-map prefiltering 已覆盖光泽逆渲染外围，不含 RTC 联合机制。
- **P078 GeoSplatting**：optimizable mesh、mesh normal、mesh-to-GS 与 BVH transport 已覆盖 mesh/PBR/BVH 组合，资产链不可作为新意。
- **P079 Ref-Gaussian**：deferred split-sum、material-aware normal propagation 和 Gaussian-grounded inter-reflection 是最直接 PBR/传输基线之一。
- **P080 Discretized-SDF GS**：per-Gaussian SDF sample、SDF-to-opacity 和 projection consistency 已覆盖 GS/SDF/relightable asset 耦合。
- **P081 Unbiased Depth**：以 depth convergence 和 surface-depth correction 直接修复 glossy 2DGS 下陷/孔洞，是 RTC geometry claim 必须胜过的简单机制。
- **P082 Spec-Gloss Surfels**：2D surfel、specular-glossiness、deferred PBR、diffusion priors 与 BVH indirect light 已覆盖光泽资产外围。
- **P083 DeferredGS**：deferred shading 解耦 texture/light 并支持 relighting；不含 reflection-ID cycle 或谱门控。
- **P084 Deferred Reflection**：per-pixel deferred reflection gradient 与 normal propagation 是反射梯度先例；正确 arXiv 是 `2404.18454`，不是 `2404.00409`。
- **P085 MaterialRefGS**：multi-view material consistency 与 reflection-strength prior 与 CL1 表面相邻，但其一致对象依赖当前 geometry warp，并非冻结 raw-image reflection identity。

因此 round 1 的最低主张只保留“冻结观测锚定的软反射环 + 同一流形残差的去规范信息谱门控”。

## H. Round-2 增补卡片（官方摘要／书目记录级）

- **P093 RefGaussian（无连字符）**：将每个 Gaussian 的外观拆成 transmitted 与 reflected 两组球谐分量并加局部正则，目标是反射场景的新视图与深度。它是“反射分解改善几何／渲染”的直接先例，但没有冻结 raw-image identity cycle 或同一 RTC 残差的信息谱 gate。注意不要与 P079 Ref-Gaussian 混淆。**访问：metadata_only；置信度：中高**。
- **P094 Reflections Unlock**：geometry-aware dual branch、reflection removal 与 pseudo depth 显式处理反射污染。其伪 reflection-free/depth 监督比本项目输入更强；可作为额外监督近邻，不能用来证明无额外监督的身份检测。**访问：metadata_only；置信度：中高**。
- **P095 RT-Splatting**：联合 reflection/transmission，并以 specular-aware gradient gating 抑制错误镜面梯度进入 transmission branch。它使“首次反射梯度门控”不可主张；本项目的剩余差异仅是经多视图身份环和绝对信息门限选择性开放正几何梯度。**访问：metadata_only；置信度：中高**。
- **P096 PolarGuide-GSDR**：偏振先验指导 normal/SH，3DGS geometry 反过来消解偏振歧义；输入条件含额外偏振观测，适合作为跨监督条件参考。**访问：metadata_only；置信度：中高**。
- **P097 Rothenberg**：DOI 元数据与机构 PDF 端点用于把该工作定位为参数模型 identification 的经典书目入口；本地未持久化完整正文，因此不作定理级转述，也不以它证明本项目门限。**访问：metadata_only；置信度：中**。
- **P098 Triggs et al.**：Springer 元数据与机构 PDF 端点用于把该章定位为 bundle adjustment、gauge 与 nuisance 背景入口；本地未持久化完整正文，因此不声称已核对具体章节或推导。**访问：metadata_only；置信度：中**。
- **P099 Golub--Pereyra**：variable projection/pseudoinverse 微分为先消除线性 nuisance、再审查保留参数信息提供经典背景。**访问：metadata_only；置信度：中**。
- **P100 Pukelsheim**：E-optimal design 以最小信息特征值关注最弱方向；只支撑选择 `lambda_min` 的理论语境，不替代阈值校准。**访问：metadata_only；置信度：中高**。

Round-2 边界：文献只把“冻结 detector + 多身份联合 + 物理单位绝对信息门限”定位为待证机制；G0b NumPy 结果是接口与反例检查，不是论文级经验支持。
