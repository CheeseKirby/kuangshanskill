"""
Grubbs 异常值检验（小样本，n ≤ 50）
原假设 H0：序列无异常
统计量 G = |x_i - mean| / std 的最大值
临界值依赖样本量 n 与显著性 α

用法：
    python grubbs-test.py data.csv --alpha 0.05
"""
from __future__ import annotations
import argparse
import csv
import math
from pathlib import Path

# Grubbs 临界值表（α=0.05，双侧）。n=3~50。
GRUBBS_CRIT_005 = {
    3: 1.155, 4: 1.481, 5: 1.715, 6: 1.887, 7: 2.020, 8: 2.127,
    9: 2.215, 10: 2.290, 11: 2.355, 12: 2.412, 13: 2.462, 14: 2.507,
    15: 2.549, 16: 2.585, 17: 2.620, 18: 2.651, 19: 2.681, 20: 2.709,
    25: 2.822, 30: 2.908, 35: 2.979, 40: 3.036, 45: 3.085, 50: 3.128,
}


def crit(n: int, alpha: float) -> float:
    if alpha != 0.05:
        raise NotImplementedError("仅内置 α=0.05 表，其它 α 请查表或扩展")
    if n in GRUBBS_CRIT_005:
        return GRUBBS_CRIT_005[n]
    # 线性插值（粗略）
    keys = sorted(GRUBBS_CRIT_005.keys())
    for i in range(len(keys) - 1):
        if keys[i] < n < keys[i + 1]:
            x0, x1 = keys[i], keys[i + 1]
            y0, y1 = GRUBBS_CRIT_005[x0], GRUBBS_CRIT_005[x1]
            return y0 + (y1 - y0) * (n - x0) / (x1 - x0)
    return GRUBBS_CRIT_005[max(keys)]


def grubbs(values: list[float], alpha: float = 0.05) -> dict:
    n = len(values)
    if n < 3:
        return {"status": "样本太少", "n": n}
    if n > 50:
        return {"status": "Grubbs 仅适用于 n ≤ 50；大样本请用 3σ 或 Tukey", "n": n}

    mean = sum(values) / n
    var = sum((x - mean) ** 2 for x in values) / (n - 1)
    std = math.sqrt(var) if var > 0 else 0.0
    if std == 0:
        return {"status": "标准差为 0，无离群可言", "n": n}

    diffs = [abs(x - mean) for x in values]
    max_idx = diffs.index(max(diffs))
    g = diffs[max_idx] / std
    g_crit = crit(n, alpha)
    is_outlier = g > g_crit

    return {
        "n": n,
        "mean": round(mean, 4),
        "std": round(std, 4),
        "max_deviation_index": max_idx,
        "max_value": values[max_idx],
        "G": round(g, 4),
        "G_critical": round(g_crit, 4),
        "alpha": alpha,
        "is_outlier": is_outlier,
        "conclusion": (
            f"样本 #{max_idx}（值 {values[max_idx]}）为离群点（G > G_crit）"
            if is_outlier else
            "未检出显著离群"
        ),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--column", type=int, default=1, help="数值列索引（0 起）")
    ap.add_argument("--alpha", type=float, default=0.05)
    args = ap.parse_args()

    values: list[float] = []
    with args.csv.open("r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) > args.column:
                try:
                    values.append(float(row[args.column]))
                except ValueError:
                    pass

    result = grubbs(values, args.alpha)
    for k, v in result.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
