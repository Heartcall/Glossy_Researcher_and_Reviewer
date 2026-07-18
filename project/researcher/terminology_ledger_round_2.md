# Round-2 术语与符号账本

| 规范术语／符号 | 首次定义 | 禁用或易混变体 | Round-2 决定 |
|---|---|---|---|
| reflection-transport correspondence (RTC) | 反射传输对应 | reflection match；specular correspondence 混用 | 首次展开后统一用 RTC |
| observation-only detector | 只读取冻结 linear RGB 与冻结观测掩码的检测器 | detached visibility；geometry-assisted mask | CL1 只使用 observation-only detector |
| reflection identity | 被假定观察同一远场环境特征的跨视图观测组 | surface correspondence | 明确不是同一表面点对应 |
| identity cycle | 三视图 mutual top-(k) 闭环 | identity group 与 local owner 混用 | 一个 cycle 形成一个具有独立 nuisance 的 identity |
| local surface owner | 冻结的局部 Monge patch ID | learned grouping；current-geometry visibility | 仅在刷新边界离线指定并停止梯度 |
| $e_g$ | 未中心化的球面对数映射坐标块 | optimization residual | 仅为中间量，不直接进入 loss/weight/gate |
| $P_g$ | 每 identity 的二维公共 shift 中心化投影 | global projector | 每个 identity 独立，秩为 $2(N_g-1)$ |
| $z_g=P_ge_g$ | 唯一 RTC residual | $\tilde e_g$ 与 $e_g$ 并存 | loss、weight、Jacobian 均由 $z_g$ 产生 |
| structural gate | 理论秩、数值秩和条件数门 | observability gate 泛称 | 与绝对信息门分开报告 |
| absolute-information gate | 固定物理尺度和角噪声白化后的最小信息特征值门 | self-column-equilibrated spectrum | 禁止用当前 (J) 的列范数定标 |
| six-parameter Monge block | $[z_0,a,b,k_{uu},k_{uv},k_{vv}]^\top$ | free-normal block | 法线只由同一表面参数导出 |
| full-photo branch | 完整外观分支，读取停止梯度几何快照 | full renderer geometry training | 只更新材质／光照／外观参数 |
| low-photo branch | 低反射光度分支 | diffuse branch（若无严格漫反射分解） | 可更新几何 |
| G0a / G0b | 数学单元门／CL1→CL2→renderer 最小集成门 | object experiment | 只提供机制与接口证据 |
| G1 pilot | 固定 2DGS 的最小 oracle 物体实验 | completed experiment | 预注册但未执行 |
| RefGaussian / Ref-Gaussian | P093 无连字符／P079 有连字符 | 二者互换 | 始终以全题名或 ID 消歧 |

一行论证：在远场、单次、窄反射瓣且相机已标定的设置中，我们只提出一个待证联合机制——冻结观测检测器产生多个反射 identities，并在同一局部表面上以去规范、噪声感知的绝对信息门选择性开放 RTC 几何梯度；现有证据仅支持公式与最小接口一致性。
