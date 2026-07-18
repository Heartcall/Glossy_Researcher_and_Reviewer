# Round-1 非循环对应与三视图 cycle 审计

## 1. 可执行数据流

```text
raw posed RGB
  -> frozen image descriptor extractor (or fixed hand-crafted descriptor in prototype)
  -> descriptor tensor D_v [N_v,d], stop-gradient
  -> pairwise cosine candidate scores
  -> endpoint mutual top-k + top1/top2 margin
  -> candidate graph G_t, detached and frozen for K iterations
  -> algebraic cycles v0 -> v1 -> v2 -> v0
  -> accepted reflection-identity groups and fixed confidences
  -> far-field RTC residual from current surface-derived reflections
  -> robust W + gauge projection + spectral gate
  -> RTC geometry gradient only if gate passes
```

禁止路径：current renderer、appearance residual、RTC residual、current predicted geometry 或 trainable residual network 不得进入 descriptor、candidate score、cycle acceptance 或 edge confidence。同一 RTC residual 不能既选边又拟合该边。

## 2. 候选图与 mutual top-k

对冻结 descriptor (d_i^a,d_j^b) 计算 cosine (s_{ij}^{ab})。边 (i\leftrightarrow j) 仅在以下条件同时成立时进入 (G_t)：

1. (j\in\operatorname{topk}_b(s_{i:}^{ab}))；
2. (i\in\operatorname{topk}_a(s_{:j}^{ab}))；
3. (s_{ij}^{ab}\ge\tau_s)；
4. 两端的 top-1 与 top-2 score margin 均不小于 (\tau_m)。

三视图 cycle 是边的代数组合

\[
(i,j)\in G^{01},\quad(j,k)\in G^{12},\quad(k,i)\in G^{20},
\]

cycle confidence 为三条冻结 cosine score 的几何均值。prototype 的 public builder 只有 `descriptors_by_view, top_k, min_similarity, min_margin` 四个输入，单元测试明确拒绝任何 geometry/renderer/residual 接口。

## 3. 更新时序

候选图只在 (t\bmod K=0) 时由冻结 observation descriptors 重建；示例 (K=5)。在 (t,t+1,\dots,t+K-1) 内，edge set、cycle set、basis、confidence 和 accept/reject mask 全部冻结。几何优化不能在一次 gate evaluation 内改变生成其监督的图。

## 4. 指标与反例

合成 descriptor 机制检查同时报告 precision、recall、accepted coverage、PR point、ECE 与 Brier，不再只报 precision。

| 情形 | precision | recall | accepted coverage | ECE | Brier | 解释 |
|---|---:|---:|---:|---:|---:|---|
| 三个 one-hot identity tracks | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | favourable toy；仅验证实现 |
| cycle 外观自洽但第三视图跨物体 ID | 0.333 | 0.333 | 1.000 | 0.667 | 0.667 | 明确失败，必须触发 E1 kill |
| 常量／重复 descriptor | 不适用 | 0 | 0 | 不适用 | 不适用 | top1/top2 margin 为零，0 个 cycle，RTC fallback |

“错误几何但自洽外观”与“跨物体反射”在本 toy 中由相同反例表达：descriptor 仍形成闭环，而 GT reflection ID 不一致。结果证明 cycle 本身只检验 observation feature 的组合一致性，并不保证物理正确。生产 E1 必须用具有 GT reflection ID、object ID、遮挡和重复环境的合成数据校准，而不能从本 toy 推广。

## 5. E1 go/no-go

预注册 favourable 组最低条件：bootstrap 95% CI 的 precision 下界不低于 0.90；accepted coverage 下界不低于 0.20；recall 下界不低于 0.50；ECE 上界不高于 0.10。任何跨物体／错误几何反例若在高 coverage 下仍被高置信接受，CL1 no-go。常量环境允许 coverage 为零，但必须确定性关闭 RTC。

## 6. 证据边界

`src/cycle_graph.py` 是自动 detector 的最小实现，不使用人工错误边权重；但 one-hot descriptors 不是现实 descriptor。它只闭合算法定义、反例与指标接口，不证明真实或复杂合成环境中的 CL1。

