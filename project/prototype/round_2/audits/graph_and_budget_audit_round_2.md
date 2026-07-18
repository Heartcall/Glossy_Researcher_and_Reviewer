# Round-2 有界图与刷新预算审计

独立性能 fixture 含三个视图，每视图 32 个冻结观测点。block size 为 8，因此任一相似度块最多 $8\times32=256$ 个元素；mutual top-1 后三对视图各 32 条边，邻接表连接产生 32 个 cycles，并由冻结 owner 分为 4 组，每组 8 个 identities。

在 Windows、CPython 3.12.13、NumPy 2.3.5 的 bundled CPU smoke 上，本次记录为：`tracemalloc` 峰值 232,523 bytes；refresh 均值 2.3737 ms；参考 surface-Gaussian step 均值 11.1433 ms；每 100 步刷新一次时，refresh/100-step window 为 0.00213，小于预注册 0.10 kill threshold。计时字段允许运行间变化，科学 fingerprint 排除计时并在两次独立 audit 中一致。

该预算只证明分块候选、邻接连接和 detached grouping 在小型 CPU fixture 中有界可运行。它不是 RTX 4090、官方 2DGS、真实描述子维度、物体级 group 分布、GPU 峰值内存或训练吞吐证据。G1 pilot 仍须在固定 RTX 4090 24GB 上重新测量；若真实 refresh/100-step window 超过 10%，则关闭 RTC 或降低刷新频率并重新预注册，不得把本 smoke 比例外推为生产成本。
