# Round-2 surface-Gaussian renderer seam 审计

## 覆盖的 forward 路径

NumPy 前向双数 smoke 包含 pinhole projection、旋转各向异性二维 footprint、sigmoid opacity、冻结稳定深度排序、front-to-back alpha compositing、表面导出 shading 与 detached densification snapshot。有限差分保持同一 snapshot 与 sort order，而不是直接返回零。

## 梯度路由结果

| 分支／参数块 | 梯度范数或最大值 |
|---|---:|
| full-photo 所有 geometry 最大绝对梯度 | 0 |
| full-photo material | 0.2010348333 |
| low-photo position | 0.0705483544 |
| low-photo log-scale | 0.0089961262 |
| low-photo rotation | 0.0058418795 |
| low-photo opacity | 0.0604022492 |
| low-photo surface | 0.0162582464 |
| RTC position | 2.1320002345 |
| RTC surface | 0.7687036165 |

full-photo 的全部 geometry dual 都在进入投影、footprint、opacity、排序和 compositing 前替换为同一 detached snapshot；material 保持 active。low-photo traverses 完整 forward，RTC traverses position/surface。排序 fixture 为 `[0,1]`，刷新间隔内固定。

## 证据边界

该实现是 surface-Gaussian 计算图的最小 NumPy smoke，不是官方 2DGS 或 PGSR，不包含 CUDA、自定义 backward、真实 densification、物体训练或 GPU cache。真实主干开始 G1 前仍需对 position、scale、rotation、opacity、surface/normal、visibility/cache 与自定义 kernel 做 hook 加固定 snapshot 有限差分；未通过则不得开放 G1。
