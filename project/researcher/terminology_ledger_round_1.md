# Round-1 术语与记号账本

| Canonical term | 首次定义 | 禁止漂移／旧变体 | 决定 |
|---|---|---|---|
| reflection-transport correspondence (RTC) | 反射传输对应：由冻结观测 descriptor 推断、候选为同一远场环境方向的跨视图观测关系 | reflection transport network；near/far RTC mixture | 核心只指 far-field correspondence |
| reflection-identity cycle | 三视图中 (v_0\to v_1\to v_2\to v_0) 的 mutual top-k 对应闭环 | geometry cycle；render-residual cycle | 只由 observation descriptors 构造 |
| observation descriptor (d_i^v) | 原始图像或冻结外部模型特征 | current-render descriptor；residual descriptor；(z_a) | 对 geometry/material/light 全部 stop-gradient |
| tangent basis (B(q)) | 在一次 graph refresh 内冻结的 (S^2) 切空间正交基 | adaptive differentiable basis | tie 确定；antipode reject |
| RTC residual (e_i\in\mathbb R^2) | (B(q)^\top\log_q(r_i)) | (1-r_a^\top r_b)；先取范数的标量 residual | 优化、robust W 和 gate 共用 |
| observation gauge projector (P) | 移除公共环境方向二维 tangent shift 的 projector | verbal de-gauging | 显式 (P=(I-11^T/N)\otimes I_2) |
| undamped information (H_0) | (H_0=J_n^T WJ_n) | damped Hessian rank；loss curvature | gate 前不加 (\lambda I) |
| column equilibration (S) | (S_{jj}=1/\max(\|PJ_{:j}\|,\epsilon_s)) | arbitrary unit scaling | (J_n=PJS) 上报告 dimensionless spectrum |
| surface parameters (\theta_g) | position/curvature 等统一 surface block | independent normal geometry block | normals 必须由 surface 导出 |
| full-photo branch | material/light/appearance fitting on detached geometry snapshot | full photo geometry loss | 对 (\theta_g) 梯度严格为零 |
| asset audit | post-hoc mesh/per-corner UV/bake/renderer closure check | asset contribution；physical validation | 不属于 CL1/CL2，不回传 geometry |
| epistemic dispersion | 多初始化 asset variation | aleatoric NLL target | 不称 calibrated likelihood |
| deterministic fallback | `skip_rtc_keep_surface_terms` | random retry；damping-to-full-rank | 所有 gate failure 共用 |

贡献账本固定为：**CL1 = observation-anchored soft reflection-identity cycle；CL2 = same-residual gauge-projected undamped information-spectrum gate**。CL3 只作为必要 gradient control，不单独声明新颖性；near-field 与 PBR/asset 均为范围外或 post-hoc。

