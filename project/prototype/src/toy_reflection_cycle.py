"""Pure-Python toy test for reflection-transport correspondences.

This is a 2-D identifiability experiment, not a reconstruction benchmark.  A
one-parameter curved surface has normal angle theta(x)=theta0+atan(k*x).  When
several observations see the same far-field environment feature, their
predicted reflection directions should agree.  The experiment asks whether
that residual identifies curvature k when a diffuse/silhouette anchor only
identifies the mean normal theta0.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
from dataclasses import dataclass
from pathlib import Path


@dataclass
class TrialResult:
    case: str
    method: str
    trial: int
    estimate: float
    abs_error: float
    information: float
    enabled: bool


def wrap_angle(x: float) -> float:
    return (x + math.pi) % (2.0 * math.pi) - math.pi


def huber(x: float, delta: float) -> float:
    ax = abs(x)
    return 0.5 * x * x if ax <= delta else delta * (ax - 0.5 * delta)


def cycle_loss(
    k: float,
    x: list[float],
    view: list[float],
    weights: list[float],
    theta0: float,
    delta: float,
) -> float:
    reflected = [wrap_angle(2.0 * (theta0 + math.atan(k * xi)) - vi) for xi, vi in zip(x, view)]
    total = 0.0
    norm = 0.0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            wij = weights[i] * weights[j]
            if wij <= 0.0:
                continue
            total += wij * huber(wrap_angle(reflected[i] - reflected[j]), delta)
            norm += wij
    return total / max(norm, 1e-12)


def make_grid(cfg: dict) -> list[float]:
    count = int(cfg["grid_steps"])
    lo, hi = float(cfg["grid_min"]), float(cfg["grid_max"])
    step = (hi - lo) / (count - 1)
    return [lo + i * step for i in range(count)]


def estimate_curvature(
    grid: list[float],
    x: list[float],
    view: list[float],
    weights: list[float],
    cfg: dict,
) -> tuple[float, float, bool]:
    if sum(w > 0.0 for w in weights) < 3:
        return float(cfg["initial_curvature"]), 0.0, False
    theta0, delta = float(cfg["normal_offset_rad"]), float(cfg["huber_delta_rad"])
    losses = [cycle_loss(k, x, view, weights, theta0, delta) for k in grid]
    index = min(range(len(losses)), key=losses.__getitem__)
    information = 0.0
    if 0 < index < len(grid) - 1:
        step = grid[1] - grid[0]
        information = max((losses[index - 1] - 2.0 * losses[index] + losses[index + 1]) / (step * step), 0.0)
    enabled = information >= float(cfg["information_threshold"])
    if not enabled:
        return float(cfg["initial_curvature"]), information, False
    return grid[index], information, True


def make_trial(cfg: dict, rng: random.Random, false_match: bool) -> tuple[list[float], list[float]]:
    x_true = [float(v) for v in cfg["surface_x"]]
    k_true = float(cfg["true_curvature"])
    theta0 = float(cfg["normal_offset_rad"])
    env = float(cfg["environment_direction_rad"])
    normals = [theta0 + math.atan(k_true * x) for x in x_true]
    view = [wrap_angle(2.0 * n - env) for n in normals]
    x_observed = [x + rng.gauss(0.0, float(cfg["x_noise_std"])) for x in x_true]
    if false_match:
        index = int(cfg["false_match_index"])
        view[index] = wrap_angle(view[index] + float(cfg["false_match_direction_offset_rad"]))
    return x_observed, view


def run(cfg: dict) -> list[TrialResult]:
    rng = random.Random(int(cfg["seed"]))
    grid = make_grid(cfg)
    truth, init = float(cfg["true_curvature"]), float(cfg["initial_curvature"])
    results: list[TrialResult] = []
    for trial in range(int(cfg["trials"])):
        for case, has_false_match in (("clean", False), ("one_false_match", True)):
            x, view = make_trial(cfg, rng, has_false_match)
            results.append(TrialResult(case, "diffuse_only", trial, init, abs(init - truth), 0.0, False))

            weights = [1.0] * len(x)
            estimate, info, enabled = estimate_curvature(grid, x, view, weights, cfg)
            results.append(TrialResult(case, "rtc_ungated", trial, estimate, abs(estimate - truth), info, enabled))

            if has_false_match:
                weights[int(cfg["false_match_index"])] = float(cfg["cycle_rejected_weight"])
            estimate, info, enabled = estimate_curvature(grid, x, view, weights, cfg)
            results.append(TrialResult(case, "rtc_cycle_gated", trial, estimate, abs(estimate - truth), info, enabled))

        x, view = make_trial(cfg, rng, False)
        estimate, info, enabled = estimate_curvature(grid, x, view, [0.0] * len(x), cfg)
        results.append(TrialResult("no_environment_structure", "rtc_cycle_gated", trial, estimate, abs(estimate - truth), info, enabled))
    return results


def mean(values: list[float]) -> float:
    return statistics.fmean(values)


def std(values: list[float]) -> float:
    return statistics.pstdev(values)


def write_outputs(results: list[TrialResult], cfg: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    raw_path = output_dir / "toy_reflection_cycle_trials.csv"
    with raw_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case", "method", "trial", "estimate", "abs_error", "information", "enabled"])
        for row in results:
            writer.writerow([row.case, row.method, row.trial, row.estimate, row.abs_error, row.information, int(row.enabled)])

    groups: dict[tuple[str, str], list[TrialResult]] = {}
    for row in results:
        groups.setdefault((row.case, row.method), []).append(row)
    summary_rows = []
    for (case, method), rows in sorted(groups.items()):
        estimates = [r.estimate for r in rows]
        errors = [r.abs_error for r in rows]
        infos = [r.information for r in rows]
        summary_rows.append(
            {
                "case": case,
                "method": method,
                "estimate_mean": mean(estimates),
                "estimate_std": std(estimates),
                "abs_error_mean": mean(errors),
                "abs_error_std": std(errors),
                "information_mean": mean(infos),
                "enabled_rate": mean([float(r.enabled) for r in rows]),
            }
        )

    (output_dir / "toy_reflection_cycle_summary.json").write_text(
        json.dumps({"config": cfg, "summary": summary_rows}, indent=2), encoding="utf-8"
    )
    md = [
        "# 反射传输环二维玩具实验",
        "",
        f"该实验只检验信息机制，不是 3DGS 性能实验。真值曲率为 `{cfg['true_curvature']}`；漫反射/轮廓项只锚定平均法线，因此 `diffuse_only` 不可识别曲率。",
        "",
        "| 情形 | 方法 | 曲率估计 mean±std | 绝对误差 mean±std | 信息量均值 | 启用率 |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for row in summary_rows:
        md.append(
            f"| {row['case']} | {row['method']} | {row['estimate_mean']:.4f}±{row['estimate_std']:.4f} | "
            f"{row['abs_error_mean']:.4f}±{row['abs_error_std']:.4f} | {row['information_mean']:.4f} | "
            f"{row['enabled_rate']:.1%} |"
        )
    md.extend(
        [
            "",
            "## 解释边界",
            "",
            "- `clean` 检验同一环境特征的多观测反射方向一致性是否识别曲率。",
            "- `one_false_match` 检验一个错误对应对未门控与环拒绝权重的影响。",
            "- `no_environment_structure` 将对应权重置零，模拟均匀/无可匹配结构的环境；安全行为是保持初值并报告未启用。",
            "- 数值结果不能推出真实图像上能提取可靠对应，也不能证明相对 SSR-GS、Ref-NeuS 或经典 specular-flow 的优势。",
            "",
            "## 复现",
            "",
            "```powershell",
            "python project/prototype/src/toy_reflection_cycle.py --config project/prototype/configs/toy_reflection_cycle.json --output project/prototype/results",
            "```",
        ]
    )
    (output_dir / "toy_reflection_cycle_results.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    results = run(cfg)
    write_outputs(results, cfg, args.output)
    print(f"wrote {len(results)} trial rows to {args.output}")


if __name__ == "__main__":
    main()
