# 方法谱系：光泽表面、Gaussian 几何与逆渲染

## 1. 四轴分类

对目标领域仅按“NeRF/3DGS”分组会掩盖真正冲突。更有诊断力的四个轴是：

1. **几何支撑**：体密度、SDF、平面/圆盘 Gaussian、二次曲面 Gaussian、显式网格；
2. **外观解释**：无约束视角函数、反射方向编码、环境贴图、5D 入射光场、显式多次反弹；
3. **几何—外观耦合**：统一光度梯度、反射降权、分支停止梯度、物理联合优化、反射正证据；
4. **交付表示**：仅新视角渲染、可抽取网格、可重光照、可导出 PBR 资产。

## 2. 十七个检索簇及代表工作

| 簇 | 代表工作 | 几何/外观机制 | 已解决部分 | 对本课题仍留问题 |
|---|---|---|---|---|
| C01 3DGS 基础 | 3DGS, Mip-Splatting, Scaffold-GS | 各向异性 Gaussian + alpha 合成 + SH | 高效显式辐射场 | SH 可把反射误差写入几何/外观 |
| C02 2D/表面对齐 GS | 2DGS, PGSR, SuGaR | 平面圆盘、射线—平面交、深度畸变 | 更薄的表面支撑及网格 | 高光仍违反跨视图光度一致 |
| C03 高阶几何 GS | QGS, GOF | 二次曲面或连续 opacity field | 曲率表达、无偏交点 | 外观误差仍可驱动错误曲率 |
| C04 GS–SDF 双表示 | 3DGSR, GSDF, NeuSG | SDF 与 Gaussian 联合/互导 | 连续表面与快速渲染兼得 | 双分支耦合不是反射辨识方案 |
| C05 GS 网格闭环 | SurfaceSplat, MILo, GS2Mesh | SDF/mesh 与 GS 轮换或 novel stereo | 提升可抽取表面 | 多数不恢复物理材质 |
| C06 几何先验 GS | DN-Splatter, RaDe-GS | 单目/传感器深度法线、空间变化深度 | 室内及弱纹理几何 | 先验误差会系统性传递 |
| C07 反射外观 GS | GaussianShader, Spec-Gaussian | 反射方向、简化 shader、各向异性外观 | 光泽新视角质量与速度 | 残差可隐藏错误几何/材质 |
| C08 GS 逆渲染 | GS-IR, R3DG, SVG-IR | BRDF、环境光、可见性、间接光 | 可重光照和材质分解 | 物理规范与几何偏差仍纠缠 |
| C09 GS 光线追踪 | 3D Gaussian Ray Tracing, IRGS | BVH/粒子追踪、2D Gaussian ray tracing | 近场与多次反射 | 算力及几何质量依赖较强 |
| C10 反射分离 GS | MGSR, SSR-GS, Ref-DGS | 反/透分解、反射分数降权、双 Gaussian | 显式隔离反射污染 | “降权/双表示”已非空白 |
| C11 反射 NeRF | Ref-NeRF, NeRF-Casting, NeRFReN | 反射方向 IDE、锥追踪、分层辐射场 | 一致反射与抗锯齿 | 多面向渲染而非可测表面 |
| C12 反射 SDF | Ref-NeuS, NeRO, Factored-NeuS | 反射异常建模、SDF+BRDF+光照 | 光泽物体几何与材质 | 训练成本、物体中心假设 |
| C13 通用隐式表面 | NeuS, VolSDF, UNISURF | SDF 到密度/占据的可微映射 | 稳定表面定位 | 仍依赖外观模型解释光度 |
| C14 神经逆渲染 | NeRFactor, PhySG, NeRV | 法线/材质/光照/可见性分解 | 通用逆渲染基础 | 光照—材质非唯一、速度慢 |
| C15 入射光场 | NeILF, NeILF++, TensoIR | 5D 光场、互反射约束、张量场 | 空间变化照明与间接光 | HDR/采样成本和固定几何依赖 |
| C16 镜面/透明专门模型 | Mirror-NeRF, TraM-NeRF, RT-Splatting | 虚拟相机、Whitted tracing、反射透射联合 | 镜面和半透明特殊情形 | 假设不同，不能直接外推到一般光泽 |
| C17 经典反射几何 | Shape from Specular Flow, sparse reflection correspondences | 高光流/反射对应与法线、曲率 PDE | 反射本身可提供形状信息 | 对应、受控运动/环境假设难以满足 |

## 3. 关键演化链

### 几何链

NeuS/VolSDF 将表面定位写入体渲染；2DGS/PGSR 将 Gaussian 压到局部切平面；QGS 用二阶局部几何表达曲率；GOF 由训练好的 Gaussians 构造连续 opacity field；3DGSR、GSDF、NeuSG 把 SDF 连续性和 Gaussian 效率耦合；SurfaceSplat、MILo 进一步形成 mesh/SDF 与 Gaussian 的循环。因此“再加一个 SDF 分支”或“从 GS 提网格”不构成充分创新。

### 反射链

Ref-NeRF 用反射方向结构化视角外观；NeRF-Casting 显式追踪反射锥；GaussianShader 将近似 shader 放入 Gaussians；R3DG、IRGS、RTR-GS、GS-IR、SVG-IR、Ref-Gaussian 将 BRDF、可见性、辐射传输和间接反射逐步显式化。因此“加入环境贴图/GGX/光追”也不是空白。

### 梯度链

Ref-NeuS 以反射异常/方差缓解光度歧义；SSR-GS 以 reflection score 降低反射主导区域对光度几何的影响；RT-Splatting 使用 specular-aware gradient gating；Ref-DGS 用几何与反射 Gaussian 解耦。由此可见，负向策略——删除、降权或分流错误梯度——已高度拥挤。尚值得检验的是正向策略：只有通过反射传输环验证的观测才反向约束法线/曲率。

### 资产链

GS-IR/R3DG/SVG-IR 提供可重光照属性，SuGaR/GOF/PGSR/MILo 提供网格，Phys3DGS 已将 mesh 与 3DGS 用于逆渲染。因此目标必须是“几何—材质—网格重渲染误差闭环”的可验证交付，而不能仅宣称“首次生成 PBR mesh”。

## 4. 对方法设计的约束

- 反射方向编码、反射降权、双 Gaussian、SDF–GS 双分支、环境贴图、mesh-in-the-loop 都只能视为已有组件。
- 主张应集中在信息使用方式：经环一致性核验的反射对应从污染项转为几何观测。
- 近场反射和远场环境必须分开；用单一 cubemap 解释全部反射会产生系统性错误。
- 几何指标、图像指标、材质指标和导出后指标必须分开，否则容易以 PSNR 掩盖表面错误。
- 所有“物理材质”声明都必须附规范固定与非辨识性说明。
