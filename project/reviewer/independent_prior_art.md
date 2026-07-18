# 独立现有技术证据库（供后续正式评审使用）

## 0. 证据口径

主题为“基于 Gaussian Splatting 的高反射场景表面网格重建与纹理／PBR 材质映射”，截止 2026-07-17。本文件只保存审稿人侧独立证据，不对作者方案提出修改，也不形成正式评审结论。

访问标签：

- **F-O**：官方开放全文 PDF；
- **F-A**：arXiv 全文 HTML/PDF；
- **A/P**：仅摘要、项目页或出版社预览；
- **M**：独立元数据源；
- **正式**：已进入会议／期刊正式卷册；**预印本**：截止线前只确认 arXiv；**在线预览**：已上线但正式卷期状态需区分。

完整全文核验数为 **25**。每条的“证据位置”用于日后快速复核，不表示只阅读该位置。

## 1. 核心全文证据矩阵（25 篇）

| ID | 文献与状态 | 表示／监督／输出 | 已核验的方法事实与本主题交集 | 证据位置与访问 | 主来源；独立元数据／状态源 |
|---|---|---|---|---|---|
| C01 | Kerbl et al., **3D Gaussian Splatting for Real-Time Radiance Field Rendering**, ACM TOG/SIGGRAPH 2023, DOI `10.1145/3592433`，正式 | 各向异性 3D Gaussian；已知相机多视图 RGB；输出 Gaussian 场与实时 NVS | 基础表示由均值、协方差、opacity 与球谐外观组成，配合自适应密化和 tile splatting；没有显式连续表面、UV 或 PBR 分解。 | 方法 §4、表示与优化、局限；F-A | [arXiv 全文](https://arxiv.org/html/2308.04079)；[ACM DOI](https://doi.org/10.1145/3592433) |
| C02 | Guédon & Lepetit, **SuGaR: Surface-Aligned Gaussian Splatting for Efficient 3D Mesh Reconstruction and High-Quality Mesh Rendering**, CVPR 2024，正式 | 3DGS＋表面对齐正则；多视图 RGB／已有 3DGS；Poisson 网格＋可绑定网格的 Gaussians | 以密度 level set 采样表面点并 screened Poisson 重建网格，再可在网格上细化 Gaussians；是“GS 到可编辑网格”的直接几何前序，但不解决高光材质可辨识性。 | PDF pp. 1–4，方法与输出；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2024/html/Guedon_SuGaR_Surface-Aligned_Gaussian_Splatting_for_Efficient_3D_Mesh_Reconstruction_and_CVPR_2024_paper.html)；[arXiv 2311.12775](https://arxiv.org/abs/2311.12775) |
| C03 | Huang et al., **2D Gaussian Splatting for Geometrically Accurate Radiance Fields**, SIGGRAPH 2024, DOI `10.1145/3641519.3657428`，正式 | 平面 2D Gaussian disks；RGB；TSDF 网格 | 透视正确 ray–splat intersection，depth distortion 与 normal consistency；2D surfel 缩小 3DGS 的表面厚度／多视图投影不一致，是大量反射重建工作的基座。 | 方法 §§3–4、实验；F-A | [arXiv 全文](https://arxiv.org/html/2403.17888)；[ACM DOI](https://doi.org/10.1145/3641519.3657428) |
| C04 | Yu, Sattler & Geiger, **Gaussian Opacity Fields: Efficient Adaptive Surface Reconstruction in Unbounded Scenes**, ACM TOG/SIGGRAPH Asia 2024，正式 | 3DGS opacity field；RGB；自适应 Marching Tetrahedra 网格 | 通过 ray-traced Gaussian opacity field 的 level set 直接提取几何；以 ray–Gaussian 交平面的法线正则并构建 Gaussian-induced tetrahedra。不是材质分解方法。 | 方法 §§3–4、结论；F-A | [arXiv 2404.10772](https://arxiv.org/abs/2404.10772)；[官方代码／状态](https://github.com/autonomousvision/gaussian-opacity-fields) |
| C05 | Chen et al., **PGSR: Planar-based Gaussian Splatting for Efficient and High-Fidelity Surface Reconstruction**, IEEE TVCG 2025, DOI `10.1109/TVCG.2024.3494046`，正式 | flattened planar GS；RGB；单视图几何、多视图光度／几何一致性；TSDF 网格 | 直接计算 camera-origin 到 Gaussian plane 的距离并得到 unbiased depth；带 exposure compensation。论文明确把 reflective/mirror 视为未覆盖情形，故只能作为几何基线。 | 方法 §§III–IV；局限 §VI；F-A | [arXiv 2406.06521](https://arxiv.org/abs/2406.06521)；[IEEE DOI](https://doi.org/10.1109/TVCG.2024.3494046) |
| C06 | Jiang et al., **GaussianShader: 3D Gaussian Splatting with Shading Functions for Reflective Surfaces**, CVPR 2024，正式 | 3DGS＋短轴法线／残差法线；GGX 直接高光＋diffuse＋残差 SH；RGB | 在 Gaussian 上做前向着色，法线用最短协方差轴、学习残差及 depth-gradient consistency；恢复反射表面外观但采用简化光照，且前向混合会与后续 deferred 方法形成明确对照。 | PDF pp. 1–5，方法 §§3.2–3.4；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2024/html/Jiang_GaussianShader_3D_Gaussian_Splatting_with_Shading_Functions_for_Reflective_Surfaces_CVPR_2024_paper.html)；[arXiv 2311.17977](https://arxiv.org/abs/2311.17977) |
| C07 | Liang et al., **GS-IR: 3D Gaussian Splatting for Inverse Rendering**, CVPR 2024，正式 | 3DGS；法线、albedo、metallic、roughness、AO、环境光；RGB | 以 depth-derived normals 约束 Gaussian normals，烘焙 occlusion 近似间接光，恢复 PBR 属性并支持 relighting/editing；输出仍以 Gaussian 属性与渲染图为主，不等价于标准 UV 资产。 | PDF pp. 1–5、实验／消融；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2024/html/Liang_GS-IR_3D_Gaussian_Splatting_for_Inverse_Rendering_CVPR_2024_paper.html)；[arXiv 检索记录](https://arxiv.org/search/?query=GS-IR%3A+3D+Gaussian+Splatting+for+Inverse+Rendering&searchtype=title) |
| C08 | Gao et al., **Relightable 3D Gaussians: Realistic Point Cloud Relighting with BRDF Decomposition and Ray Tracing (R3DG)**, ECCV 2024，正式 | 3DGS＋normal／BRDF／多方向 incident light；PBR；BVH point ray tracing | 两阶段联合分解 BRDF 与光照，使用全局环境光与间接 incident field，并预计算可见性产生阴影；局限包括大场景代价和密集 per-point 属性。 | PDF pp. 1–6、13–14；F-O | [ECVA PDF](https://www.ecva.net/papers/eccv_2024/papers_ECCV/papers/06121.pdf)；[ECCV 官方页](https://eccv.ecva.net/virtual/2024/poster/2401) |
| C09 | Wu et al., **DeferredGS: Decoupled and Editable Gaussian Splatting with Deferred Shading**, IEEE TPAMI 2025, DOI `10.1109/TPAMI.2025.3560933`，正式 | 3DGS G-buffer；联合 SDF 蒸馏法线；albedo／roughness／specular；环境图 | 先 alpha blend 几何与材质属性，再逐像素 deferred shading，避免 per-Gaussian forward shading 的混合伪影；法线由联合 SDF 蒸馏。阴影采用预烘焙，限制新光照泛化。 | 方法 §§3–4；局限；F-A | [arXiv 2404.09412](https://arxiv.org/abs/2404.09412)；[IEEE DOI](https://doi.org/10.1109/TPAMI.2025.3560933) |
| C10 | Gu et al., **IRGS: Inter-Reflective Gaussian Splatting with 2D Gaussian Ray Tracing**, CVPR 2025，正式 | 2DGS；可微 ray tracing、OptiX/BVH/k-buffer、Monte Carlo rendering equation；材质／光照 | 显式求解完整渲染方程并建模 interreflection；先预训练 2DGS，再用 normal/depth losses、object mask 与 deferred shading 分解。与任何“GS＋互反射＋PBR”主张高度重合。 | PDF pp. 1–6、实验；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2025/html/Gu_IRGS_Inter-Reflective_Gaussian_Splatting_with_2D_Gaussian_Ray_Tracing_CVPR_2025_paper.html)；[arXiv 检索](https://arxiv.org/search/?query=Inter-Reflective+Gaussian+Splatting+with+2D+Gaussian+Ray+Tracing&searchtype=title) |
| C11 | Zhu, Yang & Wang, **Gaussian Splatting with Discretized SDF for Relightable Assets**, ICCV 2025，正式 | 2DGS＋离散格点 SDF；SDF-to-opacity；Principled BRDF／split-sum deferred shading；TSDF 网格 | 每个 Gaussian 携带采样 SDF 值，不另设 SDF 网络；median／projection consistency 约束近似 Eikonal；同时恢复可重光照资产与 PBR 属性。直接碰撞“GS＋SDF＋mesh＋PBR”。 | PDF pp. 1–6、实验；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/ICCV2025/html/Zhu_Gaussian_Splatting_with_Discretized_SDF_for_Relightable_Assets_ICCV_2025_paper.html)；[arXiv 2507.15629](https://arxiv.org/abs/2507.15629) |
| C12 | Lai et al., **GlossyGS: Inverse Rendering of Glossy Objects with 3D Gaussian Splatting**, IEEE TVCG 2025, DOI `10.1109/TVCG.2025.3547063`，正式 | 显式－隐式混合几何／材质；normal-map prefilter；微表面粗糙度分割先验；PBR maps | 在非线性镜面着色前混合属性以进行 normal-map prefiltering，并以材料分割先验缓解几何－材质歧义；局限包括远场光、摄影者反射和互反射近似。与“光滑材质先验＋PBR”强碰撞。 | 全文方法 §§3–4；局限；F-A | [arXiv 2410.13349](https://arxiv.org/abs/2410.13349)；[IEEE DOI](https://doi.org/10.1109/TVCG.2025.3547063) |
| C13 | Du et al., **GlossGau: Efficient Inverse Rendering for Glossy Surface with Anisotropic Spherical Gaussian**, arXiv 2025，预印本 | 2DGS；显式 normal／BRDF／incident light；anisotropic spherical Gaussian 近似微表面 NDF | 以 ASG 近似每 Gaussian 的法线分布函数，面向 glossy dataset 保留接近 vanilla 3DGS 的训练／渲染效率；与任何“高效高光 BRDF-GS”主张直接重合。 | 全文方法、实验；F-A | [arXiv 2502.14129](https://arxiv.org/abs/2502.14129)；[DataCite DOI](https://doi.org/10.48550/arXiv.2502.14129) |
| C14 | Tong et al., **GS-2DGS: Geometrically Supervised 2DGS for Reflective Object Reconstruction**, CVPR 2025, DOI `10.1109/CVPR52734.2025.02007`，正式 | 2DGS＋单目 foundation geometry priors；PBR／deferred shading；mesh、material、relighting | 使用 Depth Pro 与法线 diffusion prior（文中采用 Marigold-normal 路线）给反射区提供几何约束，同时优化材质与环境光；是“基础模型先验＋反射物体几何和材质”的最直接碰撞之一。 | PDF pp. 1–6、补充实现；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2025/html/Tong_GS-2DGS_Geometrically_Supervised_2DGS_for_Reflective_Object_Reconstruction_CVPR_2025_paper.html)；[DBLP](https://dblp.org/rec/conf/cvpr/TongLMMPNL25.html) |
| C15 | Kouros, Wu & Tuytelaars, **Spec-Gloss Surfels and Normal-Diffuse Priors for Relightable Glossy Objects**, WACV 2026，正式 | 2DGS＋deferred shading；specular-glossiness microfacet；StableNormal／StableDelight 早期先验；HDR cubemap；周期网格 | 自由 RGB $F_0$、diffuse albedo、roughness 的 specular-glossiness 参数化；coarse-to-fine HDR 环境图并只裁负值以保留高光峰值；直接覆盖“法线／去光先验＋HDR＋PBR”。 | PDF pp. 1–6；补充；F-O | [arXiv 2510.02069](https://arxiv.org/abs/2510.02069)；[WACV 官方收录](https://wacv.thecvf.com/Conferences/2026/AcceptedPapers) |
| C16 | Fan et al., **Factored-NeuS: Reconstructing Surfaces, Illumination, and Materials of Possibly Glossy Objects**, CVPR 2025，正式 | neural SDF＋体／表面联合渲染；diffuse/specular split；visibility／indirect light 蒸馏 | 三阶段分解：先防止高光被几何吸收，再蒸馏可见性与间接光，最后估计材料与直接光；无需额外先验数据。是非 GS 的强方法基线。 | PDF 方法、实验、结论；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2025/html/Fan_Factored-NeuS_Reconstructing_Surfaces_Illumination_and_Materials_of_Possibly_Glossy_Objects_CVPR_2025_paper.html)；[arXiv 2305.17929](https://arxiv.org/abs/2305.17929) |
| C17 | Wang et al., **Inverse Rendering of Glossy Objects via Neural Plenoptic Function and Radiance Fields (NeP)**, CVPR 2024，正式 | 5D plenoptic function $f(\mathbf{x},\mathbf{d})$；local lighting；material-aware cone sampling；prefiltered radiance fields | 针对 glossy 物体近邻局部光的交互，不把所有光简化为远场 2D env map；两阶段先几何／光，再材质。是“近场光或局部互反射”主张的前序。 | PDF pp. 1–6、实验；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2024/html/Wang_Inverse_Rendering_of_Glossy_Objects_via_Neural_Plenoptic_Function_and_Radiance_CVPR_2024_paper.html)；[CVF PDF](https://openaccess.thecvf.com/content/CVPR2024/papers/Wang_Inverse_Rendering_of_Glossy_Objects_via_Neural_Plenoptic_Function_and_Radiance_CVPR_2024_paper.pdf) |
| C18 | Liu et al., **NeRO: Neural Geometry and BRDF Reconstruction of Reflective Objects from Multiview Images**, ACM TOG/SIGGRAPH 2023，正式 | neural SDF；microfacet BRDF 的 albedo／roughness／metalness；direct＋indirect light；两阶段优化 | 第一阶段 split-sum／IDE，第二阶段 Monte Carlo importance sampling，并为相机反射设专门模型；提供 Glossy-Blender 与 Glossy-Real。局限为 SDF 平滑、静态／远场光及材质对几何误差敏感。 | 全文方法、数据、局限；F-A | [arXiv 2305.17398](https://arxiv.org/abs/2305.17398)；[ACM DOI 检索](https://dl.acm.org/action/doSearch?AllField=NeRO%3A+Neural+Geometry+and+BRDF+Reconstruction) |
| C19 | Verbin et al., **Ref-NeRF: Structured View-Dependent Appearance for Neural Radiance Fields**, CVPR 2022，正式 | NeRF；反射方向参数化、IDE、diffuse/specular 分支、density-orientation normal regularizer | 建立 Shiny Blender，并显著改进镜面方向外观；但不显式分解可重光照的光照／材质，亦不导出标准 PBR 资产。 | PDF 方法 §§3–4、局限；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2022/html/Verbin_Ref-NeRF_Structured_View-Dependent_Appearance_for_Neural_Radiance_Fields_CVPR_2022_paper.html)；[arXiv 2112.03907](https://arxiv.org/abs/2112.03907) |
| C20 | Munkberg et al., **Extracting Triangular 3D Models, Materials, and Lighting From Images (nvdiffrec)**, CVPR 2022，正式 | DMTet；triangle mesh；2D PBR textures、tangent normal、HDR env map；differentiable rasterization／split-sum | 从 masks＋poses＋RGB 直接优化拓扑、网格、空间 2D 纹理和光照，输出原生图形资产；是“网格＋纹理＋光照联合恢复”的关键非 GS 前序。 | 全文方法、资产输出、局限；F-A | [arXiv 2111.12503](https://arxiv.org/abs/2111.12503)；[CVF 论文页](https://openaccess.thecvf.com/content/CVPR2022/html/Munkberg_Extracting_Triangular_3D_Models_Materials_and_Lighting_From_Images_CVPR_2022_paper.html) |
| C21 | Zhang et al., **IRON: Inverse Rendering by Optimizing Neural SDFs and Materials from Photometric Images**, CVPR 2022，正式 | neural SDF＋neural materials；共址 flash 光度图像；体渲染后 edge-aware PBR surface optimization；mesh＋material textures | 说明在特殊采集条件下可导出三角网格和材质纹理；假设 opaque，不覆盖透明／半透明。对“标准资产导出”与采集假设均是前序。 | PDF 方法、实验、结论；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/CVPR2022/html/Zhang_IRON_Inverse_Rendering_by_Optimizing_Neural_SDFs_and_Materials_From_Photometric_CVPR_2022_paper.html)；[arXiv 2204.02232](https://arxiv.org/abs/2204.02232) |
| C22 | Dave et al., **PANDORA: Polarization-Aided Neural Decomposition of Radiance**, ECCV 2022，正式 | 偏振多视图；VolSDF 类几何；Stokes／AoP／DoP；diffuse/specular 与 incident illumination 分解 | 一次性偏振相机提供额外物理监督，能区分高光和漫反射；输出 SDF／mesh／normal 及分解量。说明 RGB-only 并非唯一可行监督，且“联合分解”已有偏振路线。 | PDF 方法、实验；F-O | [arXiv 2203.13458](https://arxiv.org/abs/2203.13458)；[ECCV 论文检索](https://www.ecva.net/papers.php) |
| C23 | Ye et al., **GeoSplatting: Towards Geometry Guided Gaussian Splatting for Physically-based Inverse Rendering**, ICCV 2025，正式 | scalar field＋FlexiCubes mesh；mesh-to-Gaussian adaptor；mesh normals／opaque visibility；microfacet BRDF＋environment map | 从可优化显式网格生成 surface-aligned Gaussians，用网格法线和 mesh BVH ray tracing 计算遮挡、阴影、互反射，并端到端联合优化；几乎正面覆盖“网格引导 GS-PBR”。 | PDF pp. 1–5、结论；F-O | [CVF 论文页](https://openaccess.thecvf.com/content/ICCV2025/html/Ye_GeoSplatting_Towards_Geometry_Guided_Gaussian_Splatting_for_Physically-based_Inverse_Rendering_ICCV_2025_paper.html)；[CVF PDF](https://openaccess.thecvf.com/content/ICCV2025/papers/Ye_GeoSplatting_Towards_Geometry_Guided_Gaussian_Splatting_for_Physically-based_Inverse_Rendering_ICCV_2025_paper.pdf) |
| C24 | Yao et al., **Reflective Gaussian Splatting (Ref-Gaussian)**, ICLR 2025，正式 | 2DGS；Disney-like PBR maps；split-sum deferred shading；TSDF mesh＋BVH reflection visibility；material-aware normal propagation | 聚合 albedo／metallic／roughness／normal 后逐像素着色；周期抽取 TSDF 网格做反射方向可见性，建立近似 interreflection；局限为只取镜面方向代表整个 specular lobe，可能污染材质。 | 全文 §§3–4、Appendix A.1；F-A | [arXiv 2412.19282](https://arxiv.org/html/2412.19282)；[ICLR Proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/hash/abf3682c9cf9245a0294a4bebe4544ff-Abstract-Conference.html) |
| C25 | Yang, Zhou & Huang, **Introducing Unbiased Depth into 2D Gaussian Splatting for High-accuracy Surface Reconstruction**, Computer Graphics Forum / Pacific Graphics 2025, DOI `10.1111/cgf.70252`，正式 | 2DGS；depth convergence loss＋depth correction；RGB；TSDF mesh | 明确证明反射不连续会诱使高光 Gaussians 下陷，以遮挡关系拟合高频外观，从而在 glossy 区形成孔洞；不使用 opacity 加权的邻深度收敛和新表面深度判据直接修复该偏置。 | 全文 §§3.2–3.5、实验；F-A | [arXiv 全文](https://arxiv.org/html/2503.06587)；[CGF DOI](https://doi.org/10.1111/cgf.70252) |

## 2. 潜在 novelty near/collision 登记（24 项）

这里的“碰撞”表示拟议贡献单元可能已被完整或部分覆盖，不等于确认抄袭或最终否定创新。编号 N01–N15 来自上表全文；N16–N24 是额外近期条目。

| ID | 近邻工作 | 潜在碰撞单元 | 当前证据／访问状态 | 后续正式评审需要追问的区分点 |
|---|---|---|---|---|
| N01 | GlossyGS (C12) | glossy 3DGS 逆渲染；材料先验；normal-map prefilter；PBR maps | 全文＋TVCG 正式 | 核心新意是否超出“材料分割先验＋属性预滤波＋混合显隐式表示”？ |
| N02 | GS-2DGS (C14) | foundation depth／normal priors 驱动 reflective object 的几何、材质、环境光联合恢复 | 全文＋CVPR 正式 | 若也用基础模型先验，监督位置、反射区处理和可验证输出有何实质不同？ |
| N03 | Unbiased Depth (C25) | 高光导致 2DGS 深度偏置／孔洞的因果分析与直接几何修正 | 全文＋CGF 正式 | 几何改进是否只是另一种 depth convergence／surface-depth criterion？ |
| N04 | Spec-Gloss Surfels (C15) | 2DGS deferred PBR；normal/delight priors；HDR environment；specular-glossiness | 全文＋WACV 正式 | 粗糙度／$F_0$ 参数化、HDR 峰值保留和先验注入是否已被覆盖？ |
| N05 | Ref-Gaussian (C24) | 2DGS、deferred split-sum、material-aware normal propagation、mesh visibility、interreflection | 全文＋ICLR 正式 | 所谓互反射、法线传播或逐像素 PBR 是否比该近似更完整且可测？ |
| N06 | GeoSplatting (C23) | 可优化显式 mesh 引导 GS；mesh normals；BVH 光传输；BRDF/env 联合优化 | 全文＋ICCV 正式 | 若主张“mesh-aware GS-PBR”，与 MGadapter＋FlexiCubes 的表示级差异是什么？ |
| N07 | Gaussian Splatting with Discretized SDF (C11) | 2DGS＋显式离散 SDF＋PBR＋relightable asset／mesh | 全文＋ICCV 正式 | SDF 耦合、surface extraction、PBR 属性是否超出 per-Gaussian sampled SDF？ |
| N08 | IRGS (C10) | 2D Gaussian ray tracing；完整 rendering equation；Monte Carlo interreflection；deferred shading | 全文＋CVPR 正式 | 若声称物理完整性，是否有比 IRGS 更严格的光传输及等成本比较？ |
| N09 | DeferredGS (C09) | SDF 蒸馏法线＋G-buffer 延迟着色＋材质／光分解 | 全文＋TPAMI 正式 | 延迟着色和 SDF 法线不应被单独包装为新贡献；区分是否来自表面／资产层？ |
| N10 | R3DG (C08) | 每 Gaussian BRDF／normal／incident light；BVH visibility；实时 relighting | 全文＋ECCV 正式 | 点级 BRDF－光照联合分解与 ray tracing 的差异是否只是替换 primitive？ |
| N11 | GS-IR (C07) | albedo／metallic／roughness／normal／AO／env 的 GS inverse rendering | 全文＋CVPR 正式 | PBR map 输出、遮挡烘焙与编辑能力是否有新的可辨识约束？ |
| N12 | GaussianShader (C06) | reflective GS、GGX 高光、normal residual 与 normal consistency | 全文＋CVPR 正式 | 高光着色和法线约束若仍是 forward shading，是否超越已知基线？ |
| N13 | GlossGau (C13) | 2DGS＋ASG microfacet NDF；高效 glossy inverse rendering | 全文预印本 | “高效各向异性高光表示”是否与 ASG 参数化等价？ |
| N14 | Factored-NeuS (C16) | 防止高光被吸收为几何；几何－材料－光－间接光分阶段分解 | 全文＋CVPR 正式 | 任何“高光分离提升几何”的因果主张是否有优于该 SDF 强基线的证据？ |
| N15 | NeRO (C18) | reflective object 的 SDF、microfacet BRDF、直接／间接光、相机反射模型 | 全文＋TOG 正式 | 若强调 glossy object 全链路，是否在几何细节、局部光或标准资产输出上真正不同？ |
| N16 | Ye, Hou & Zhou, **3D Gaussian Splatting with Deferred Reflection**, SIGGRAPH 2024 | deferred reflection／逐像素属性聚合，反射外观与 relighting | 题名与会议状态可核；本轮未计入全文，arXiv `2404.00409` | 与 deferred reflection 的核心公式、G-buffer 与材质参数重合程度？ |
| N17 | Zhang et al., **MaterialRefGS: Reflective Gaussian Splatting with Multi-view Consistent Material Inference**, NeurIPS 2025 | 多视图一致 material maps；反射区先验；2DGS ray tracing 间接辐射 | NeurIPS 官方摘要＋arXiv `2510.11387`；OpenReview PDF 曾触发验证，未计全文 | 若主张跨视角材质一致／反射区域置信度，是否已被其 photometric variation prior 覆盖？ |
| N18 | **RAGS: Roughness-aware Gaussian Splatting for Reflective Objects Surface Reconstruction**, 2026 | 单阶段联合 PBR／geometry；roughness-aware blending weights | ScienceDirect 出版社预览，PII `S0950705126005812`；全文受限 | 任何“roughness-aware opacity／blending 抑制高光几何伪影”主张是否重复？ |
| N19 | **GIP-GS: Decoupling Geometry and Appearance ... Glossy Image Prior-Guided**, 2026 | 两阶段 geometry/appearance；glossy-region detection；region-differentiated normals；gated appearance | ScienceDirect 在线预览，PII `S0893608026001152`；卷期显示 2026-08，正式卷期待核 | “高光区域检测＋分区几何约束＋外观门控”是否已有同构设计？ |
| N20 | **RTR-GS**, arXiv `2507.07733` | forward radiance transfer＋deferred reflection；高／低频分离；BRDF＋light | 预印本摘要／全文入口可达，未纳入 25 | 高频反射分支和低频传输的分解是否与拟议方法等价？ |
| N21 | **GOGS**, arXiv `2508.14563` | 2D surfel；foundation geometry priors；Monte Carlo 全方程；各向异性 specular | 预印本，未纳入 25 | 若同时声称 foundation prior、2DGS ray tracing 与 anisotropic specular，组合新颖性是否已消失？ |
| N22 | **RGS-DR**, arXiv `2504.18468` | 2D surfel＋deferred rendering＋cube mipmap；reflective inverse rendering | 预印本，未纳入 25 | deferred PBR 与 cube-map 预滤波是否仅是常规组合？ |
| N23 | **MaterialClusterGS**, arXiv `2606.09018` | 共享 BRDF prototype palette＋spatial material field＋env light，缓解 per-splat 欠约束 | 预印本，截止线前公开；未纳入 25 | 若用聚类／材质字典／低秩先验，是否与共享原型的约束等价？ |
| N24 | Du et al., **GS-ID: Illumination Decomposition on Gaussian Splatting via Adaptive Light Aggregation**, ICCV 2025 | 局部空间光照聚合、diffusion material priors、阴影方向与重光照 | CVF 正式页／PDF 搜索文本；本轮 PDF 端点失败，未计全文 | 光照空间变化、材质扩散先验和阴影建模是否已有直接覆盖？ |

额外发现但未计入上述 24 项的相关条目包括 COREA（coupled SDF＋relightable GS）、Texture-GS、GStex、TexGaussian、OMeGa、MAtCha Gaussians、NeRSP、GNeRP、NeISF、GS-SVIR 与 PS-GS。它们分别更偏几何耦合、纹理编辑／生成、偏振监督或空间变化光照；正式评审若稿件落入相应模块，需再升级为主碰撞项。

## 3. 数据集、采集与可迁移基础模型

| 资源 | 能支撑什么 | 不能替代什么 | 来源／证据状态 |
|---|---|---|---|
| **Stanford-ORB** | 14 个物体、2,795 张 HDR 图像、7 个 in-the-wild 场景、418 个 HDR 环境图，studio PBR meshes；同时测 NVS、novel-scene relighting 与 geometry | 仍不等于任意真实镜面场景；需要遵守其 HDR、标定与物体范围 | [官方项目页](https://stanfordorb.github.io/)，NeurIPS 2023 Datasets & Benchmarks；全文／数据说明可达 |
| **Glossy-Blender / Glossy-Real** | NeRO 提供的高光合成和真实物体集合；真实集约 5 个对象、每个约 100–130 张 posed phone images，并用喷涂后扫描获得几何参考 | 真实材质 GT 和自然 HDR 光仍有限；喷涂扫描改变表面仅用于几何参考 | NeRO 全文数据段与[项目页](https://liuyuan-pal.github.io/NeRO/) |
| **Shiny Blender / Ref-Real** | 镜面 NVS 与几何／反射方法的通用比较；被 Ref-NeRF、Ref-Gaussian 等采用 | 缺少完整 PBR map／UV 资产 GT，不能单独证明材质可辨识 | Ref-NeRF 与 Ref-Gaussian 全文 |
| **NeILF-HDR / NeILF++** | 线性 HDR 数据、几何／材质／光与互反射联合估计，避免未知 HDR-to-LDR 非线性 | 不自动消除照明－材质 gauge ambiguity；需要检查曝光和色彩流程 | [Apple Research 页面](https://machinelearning.apple.com/research/neilf)；ICCV 2023 正式论文 |
| **DTU / Tanks and Temples / Mip-NeRF 360** | 标准几何完整性、Chamfer 与一般 NVS 比较 | 高光／PBR GT 弱；只在这些集合上优于 2DGS 不能证明 glossy-specific 材质与 relighting | 2DGS、GOF、Unbiased Depth 等全文 |
| **PANDORA／NeRSP／GNeRP／NeISF 偏振路线** | AoP／DoP／Stokes 为 normal、diffuse/specular、incident light 提供额外物理约束；HDR 偏振可讨论互反射 | 需要偏振采集设备与校准；RGB-only 方法不能直接拿其监督优势做不对称比较 | PANDORA 全文；其余官方论文／arXiv 元数据 |
| **StableNormal** | 在反射／透明表面更稳健的单目 normal 先验，可作为几何伪监督 | 训练分布、尺度／坐标约定和跨视图不一致可能被带入 3D 优化 | [arXiv 2406.16864](https://arxiv.org/abs/2406.16864) |
| **Depth Pro** | metric monocular depth foundation prior；GS-2DGS 已采用 | 单目深度不天然多视图一致，也不是真实扫描 GT | [Apple Research](https://machinelearning.apple.com/research/depth-pro)；GS-2DGS 全文／补充 |
| **Marigold / Marigold-normal** | diffusion-based geometry prior；GS-2DGS 采用其法线方向路线 | 伪标签可能平滑高频结构并带来域偏差 | [官方项目页](https://marigoldmonodepth.github.io/)；GS-2DGS 全文／补充 |
| **StableDelight** | 单图去光／diffuse prior；Spec-Gloss Surfels 在早期优化中采用 | 去光网络可能把真实高频纹理误当照明，不能当材质 GT | Spec-Gloss Surfels 正文；本轮独立正式元数据有限 |

## 4. 资产输出与“纹理／PBR 映射”的关键区分

现有工作中至少有四种不同输出经常被混称为“PBR 资产”，正式评审必须分开：

1. **每 Gaussian 材质属性**：GS-IR、R3DG、DeferredGS、GlossGau 等；可在自带 rasterizer 中重光照，但未必有 UV。
2. **像素级 G-buffer／渲染图**：deferred 方法先混合属性再着色；能输出材质图像，不表示存在单一、跨视角一致的纹理图。
3. **代理／评估网格**：2DGS、Ref-Gaussian 等通过 TSDF 抽取网格，常用于 visibility 或几何评价；不必然携带可用 UV 与 tangent-space normal map。
4. **原生三角网格＋标准 2D PBR 纹理**：nvdiffrec、IRON 明确更接近 DCC／游戏引擎资产；需要验证 UV 参数化、seam、texel coverage、tangent convention、材质通道和脱离 neural／Gaussian renderer 后的可复现渲染。

因此，“能渲染 albedo/roughness/metallic 图”与“导出 Blender/Mitsuba/USD/glTF 可独立使用的 mesh＋UV-PBR 资产”不是同一贡献。

## 5. 供未来正式评审的核心问题

这些是审稿人问题，不是作者修改方案。

### 5.1 新颖性单元

- 方法的最小不可分贡献单元是什么？它与 GlossyGS、GS-2DGS、Unbiased Depth、Spec-Gloss Surfels、Ref-Gaussian、GeoSplatting、IRGS、Discretized-SDF GS 的差异能否落到公式、表示或监督，而非只落到模块重排？
- 若组合 2DGS、foundation normal/depth、deferred PBR、environment map 和 TSDF mesh，是否只是 2025–2026 直接近邻的并集？
- “首次”主张是否限定为某一输入、输出、表示或光传输假设，并排除了上表 24 项？

### 5.2 几何与高光解耦

- 是否直接证明高光不会被 Gaussian 位置、opacity、scale 或 depth 吸收？需特别对照 Unbiased Depth 对“下陷高光 splats”的机制分析，以及 Factored-NeuS 的 diffuse/specular 几何分离。
- 网格质量是否用 scan-aligned Chamfer、F-score、normal angular error、completeness／accuracy 分开报告，而非只用 PSNR／SSIM／LPIPS？
- 表面是否 watertight／manifold？薄结构、凹面、遮挡区和镜面饱和区的错误是否被总体均值掩盖？

### 5.3 材质－法线－光照可辨识性

- albedo、roughness、metallic 或 $F_0$、normal、environment lighting 之间的 gauge／scale ambiguity 如何被识别？
- RGB 是否为线性辐射值？曝光、白平衡、gamma、tone mapping、饱和／剪切与 HDR 峰值如何进入成像模型？
- 所谓 “PBR ground truth” 是直接测量、渲染器生成、拟合结果还是网络伪标签？这些证据强度不能混用。
- 对 interreflection、近场光、摄影者／相机反射、阴影和局部光，模型究竟显式计算、学习残差，还是由 SH／外观网络吸收？

### 5.4 跨视图一致性、纹理与资产可用性

- 每 Gaussian 属性映射到 mesh/UV 后，是否跨视图唯一？seam、stretch、texel density、不可见区、tangent-space normal 与 mipmapping 是否可量化？
- 导出资产能否在不依赖 Gaussian primitives、neural shader 或训练相机的标准渲染器中复现 novel-lighting 结果？
- 如果只展示 view-space material maps 或代理 mesh，不应被当作完整“纹理／PBR 材质映射”证据。

### 5.5 先验、数据与比较公平性

- StableNormal、Depth Pro、Marigold、StableDelight、DINOv2 或 diffusion material prior 的训练数据与测试集是否可能泄漏对象／材质类别？
- 单目先验的跨视图冲突是否被测量，而不是由 3D 优化暗中平均？错误置信度是否与反射区域相关？
- 应与同输入假设的 GS 与 SDF 方法比较；使用 masks、HDR、偏振、flash、已知光或额外先验的结果不能与 RGB-only 方法直接作不对称结论。
- 数据至少需要同时覆盖：真实 glossy object 几何参考、PBR／relighting 参考、不同粗糙度／金属度、强饱和高光、互反射或近场光；仅用 DTU 或合成 NVS 不足以支撑全链路主张。

### 5.6 效率与消融

- 训练／渲染／mesh extraction／UV baking／ray tracing 各阶段的耗时、显存、primitive 数和分辨率是否分开？
- 应区分 rasterization FPS 与含 PBR、BVH 更新、Monte Carlo、纹理烘焙后的端到端吞吐。
- 关键消融应能隔离：geometry prior、reflective-region weighting、BRDF model、light representation、deferred/forward shading、interreflection、mesh/UV stage；否则组合贡献无法归因。

## 6. 当前证据下的最高风险摘要

- **新颖性拥挤**：2025–2026 已出现 foundation-prior reflective 2DGS、glossy depth-bias 修复、mesh-guided inverse rendering、discretized-SDF relightable GS、HDR spec-gloss surfels、多视图一致材质推断等几乎所有自然组合。
- **输出偷换**：per-splat PBR 属性、view-space G-buffer、TSDF 代理网格与真正可移植 UV-PBR asset 很容易被混写。
- **不可辨识性**：单照明、多视图 RGB 下，normal／BRDF／illumination 的歧义不会因换用 GS 自动消失；先验可能只把歧义变成偏置。
- **高光几何假象**：2DGS 已有明确证据表明反射跃迁会诱发深度下陷与孔洞；任何几何收益必须排除只是更强平滑或伪先验填洞。
- **评测缺口**：常用 glossy 数据集往往缺完整 UV/PBR GT；只报告 NVS 与 relighting 图像指标无法同时证明准确网格、正确材质和资产可用性。
- **光传输近似**：split-sum、单一反射方向 visibility、baked AO/shadow、远场 env map 与真实互反射／近场光之间存在明显模型差距。
