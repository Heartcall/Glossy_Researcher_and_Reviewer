# Round-2 detector 与 coverage 审计

## 冻结主算法

`FrozenDetectorSpec` 是不可变记录，固定：5×5 linear-RGB patch、`frozen_observation_mask_v1`、确定性 stride、分块相似度、mutual top-$k$、相似度阈值、端点 margin、二参数 logistic calibrator、训练 split、freeze ID 与接受阈值。G0b fixture 使用 stride 1、top-1、$\tau_s=0.8$、$\tau_m=0.1$、logit $8c-6$、接受阈值 0.8；这些数值只定义机制 fixture，不是 G2 有效性阈值。

公开 builder 的参数只有 `images_by_view`、`reflection_masks_by_view` 和 `spec`。当前 geometry visibility、renderer 输出、photometric residual 与 RTC residual 均没有接口入口。掩码必须来自冻结图像观测文件；`detach(current_geometry_mask)` 不被视为 observation-only。

## 图与校准

候选相似度按左端点分块计算，互惠 top-$k$ 后用邻接表连接 $0\to1\to2\to0$ cycle。cycle 原始分数是三边相似度的几何均值，并由冻结二参数 logistic 函数校准。校准器 provenance 为 `synthetic_train_v1` / `before_g0b`；真实 G2 前必须在 held-out test 之外重新完成一次 calibration freeze。

## 两个分母

- `proposal_acceptance_rate = accepted / proposed`：只描述生成器提出的候选中有多少被接受。
- `accepted_correct_gt_coverage = accepted_correct / GT-eligible opportunities`：防止 reject-all 或只提出容易样本获得虚假 coverage。

toy G0b 的 precision、proposal acceptance 与 GT coverage 均为 1；reject-all 的 GT coverage 为 0。它只证明分母实现正确，不证明真实反射身份可检测。

## 身份与 ownership

每个 cycle 形成独立 identity，带冻结 confidence、独立 $q_g,P_g,W_g$ 和 `detached_precomputed_patch_id` owner。重复 cycle 去重；重复节点、混合 owner、缺失几何或缺失 anchor 均拒绝；空组执行 `skip_rtc_keep_surface_terms`。不把三环强行合并为一个共享 nuisance track。

## 未执行验证

G2 必须在带逐像素环境身份、物体身份、遮挡、饱和与粗糙度真值的独立合成场景上报告 PR、recall/GT coverage、ECE/Brier 和场景级 bootstrap。本文没有这些结果，因此不得将 one-hot/确定性 patch fixture 称为 detector 有效性证据。
