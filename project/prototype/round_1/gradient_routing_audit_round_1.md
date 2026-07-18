# Round-1 梯度路由审计

## 1. 旧公式为何错误

Round 0 只对 residual branch 的 geometry 使用 (\operatorname{sg}(\theta_g))，但 renderer 本体仍写成

\[
R(\theta_g,\theta_m,\theta_l,\epsilon_\psi(\operatorname{sg}(\theta_g),v)).
\]

因此 full-photo 仍可经 projection、opacity、visibility 与 compositing 更新 geometry。回归 seam 用标量化旧式 (R(g,m,\epsilon(\operatorname{sg}g))=mg+wg^2) 表达该泄漏。在 (g=0.5,m=2,w=3) 时，旧公式对 geometry 的导数为 5.0；先写的测试因此产生唯一失败 `5.0 != 0.0`。

## 2. 修正后的计算图

核心优化分离两个渲染调用：

\[
\hat I^{\rm low}=R_{\rm low}(\theta_g,\theta_d),
\]

\[
\hat I^{\rm full}=R_{\rm full}(\operatorname{sg}[\theta_g],\theta_m,\theta_l,
\epsilon_\psi(\operatorname{sg}[\theta_g],v)).
\]

`full` 分支的 renderer geometry 输入、visibility、projection 和 compositing 所需几何全部来自同一 detached snapshot。不是只 detach residual network 的输入。故

\[
\frac{\partial\mathcal L_{\rm photo}^{\rm full}}{\partial\theta_g}=0,
\]

而 (\partial\mathcal L_{\rm photo}^{\rm full}/\partial(\theta_m,\theta_l,\psi)) 保留。一次中心差分在固定测试点得到：full-photo→geometry 0；low-photo→geometry 0.49999999999；full-photo→material 0.50000000001。

## 3. 参数块到损失项

| 参数块 | 允许接收的损失 | 禁止接收的损失 |
|---|---|---|
| surface geometry (\theta_g) | low-reflectance photo、surface/integrability、通过 gate 的 RTC | full-photo、appearance residual、asset bake |
| material (\theta_m) | full-photo、PBR regularizer | RTC、post-hoc bake closure |
| lighting (\theta_l) | full-photo、light regularizer | RTC |
| appearance residual (\psi) | full-photo | geometry/surface/RTC |

`rtc_gated` 只更新由统一表面参数导出的 position/normal/curvature，不存在独立可优化 normal block。

## 4. 离散操作处理

| 操作 | Round-1 模式 | 对 geometry 的梯度 |
|---|---|---:|
| descriptor/candidate refresh | detached、每 (K) 步刷新 | 0 |
| candidate visibility mask | detached snapshot | 0 |
| near-field BVH first-hit | far-field-only 核心之外 | 不存在 |
| mesh extraction | post-hoc audit | 0 |
| per-corner UV parameterization | post-hoc audit | 0 |
| kNN texture bake | post-hoc audit | 0 |

本轮不使用 straight-through estimator，也不声称 mesh/UV/kNN 可微。资产重渲染若执行，只是冻结 geometry/material 的导出审计，不能反向修改核心表面。

## 5. TDD 证据

完整先 RED 后 GREEN 记录见 `tdd_log.md`。最终 `test_gradient_routing.py` 的 5 项测试全部通过；全套 20 项 round-1 测试全部通过。

## 6. 证据边界

本标量 seam 验证预期 autograd routing 和数值差分逻辑，不是对某个真实 Gaussian rasterizer 的梯度审计。接入 2DGS/PGSR 前仍须对实际 tensor 参数块重做相同 hook/finite-difference 测试。

