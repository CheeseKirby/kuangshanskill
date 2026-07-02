"""
监测数据质量检查流水线
输入：CSV 时序数据
输出：质量评分、异常段标记、清洗后的数据

用法：
    python qc-pipeline.py raw.csv --out clean.csv --sigma 3 --window 24
"""
from __future__ import annotations
import argparse
import csv
import math
from datetime import datetime
from pathlib import Path


def load(path: Path) -> list[tuple[datetime, float]]:
    rows: list[tuple[datetime, float]] = []
    with path.open("r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) < 2:
                continue
            try:
                t = datetime.fromisoformat(row[0])
            except ValueError:
                t = datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S")
            rows.append((t, float(row[1])))
    rows.sort(key=lambda r: r[0])
    return rows


def mean_std(xs: list[float]) -> tuple[float, float]:
    n = len(xs)
    if n == 0:
        return 0.0, 0.0
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / max(n - 1, 1)
    return m, math.sqrt(var)


def completeness(series: list[tuple[datetime, float]]) -> dict:
    if len(series) < 2:
        return {"score": 0, "samples": len(series)}
    diffs = [(series[i + 1][0] - series[i][0]).total_seconds() for i in range(len(series) - 1)]
    expected = min(diffs)
    total_span = (series[-1][0] - series[0][0]).total_seconds()
    expected_samples = total_span / expected + 1
    actual = len(series)
    missing_rate = max(0.0, 1.0 - actual / expected_samples)
    score = max(0.0, 25 - missing_rate * 100)
    return {
        "expected_interval_s": expected,
        "missing_rate": round(missing_rate, 4),
        "score": round(score, 1),
    }


def detect_spikes(series: list[tuple[datetime, float]], sigma_k: float = 3.0) -> list[int]:
    """简单 nσ 检测。注意：极端值会拉大 σ 本身，对小样本（n < 30）
    建议改用 grubbs-test.py 或 MAD（中位数绝对偏差）法。"""
    ys = [d for _, d in series]
    m, s = mean_std(ys)
    if s == 0:
        return []
    return [i for i, y in enumerate(ys) if abs(y - m) > sigma_k * s]


def detect_drift(series: list[tuple[datetime, float]]) -> dict:
    n = len(series)
    if n < 10:
        return {"drift_detected": False}
    t0 = series[0][0]
    xs = [(t - t0).total_seconds() / 3600.0 for t, _ in series]
    ys = [d for _, d in series]
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return {"drift_detected": False}
    slope = sxy / sxx  # 单位/小时
    residuals = [y - (slope * (x - mx) + my) for x, y in zip(xs, ys)]
    _, res_std = mean_std(residuals)
    _, total_std = mean_std(ys)
    drift_ratio = abs(slope) * (xs[-1] - xs[0]) / total_std if total_std > 0 else 0
    drift = drift_ratio > 1.5 and res_std < total_std * 0.5
    return {
        "slope_per_hour": round(slope, 6),
        "drift_detected": drift,
        "drift_ratio": round(drift_ratio, 2),
    }


def trend_rate(series: list[tuple[datetime, float]], window: int) -> float | None:
    tail = series[-window:]
    if len(tail) < 3:
        return None
    t0 = tail[0][0]
    xs = [(t - t0).total_seconds() / 3600.0 for t, _ in tail]
    ys = [d for _, d in tail]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / sxx if sxx > 0 else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--sigma", type=float, default=3.0)
    ap.add_argument("--window", type=int, default=24)
    args = ap.parse_args()

    series = load(args.csv)
    print(f"载入样本：{len(series)}")

    comp = completeness(series)
    print(f"完整性：{comp}")

    spikes = detect_spikes(series, args.sigma)
    print(f"突跳点数：{len(spikes)}（位置：{spikes[:10]}{'...' if len(spikes) > 10 else ''}）")

    drift = detect_drift(series)
    print(f"漂移检测：{drift}")

    rate = trend_rate(series, args.window)
    print(f"末尾 {args.window} 样本趋势速率：{rate:.6f} 单位/小时" if rate is not None else "趋势速率：N/A")

    if args.out is not None:
        keep = [i for i in range(len(series)) if i not in set(spikes)]
        with args.out.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["timestamp", "value"])
            for i in keep:
                t, v = series[i]
                w.writerow([t.isoformat(), v])
        print(f"清洗后写入：{args.out}（保留 {len(keep)} / {len(series)}）")

    # 综合评分（简化）
    score = comp["score"] + max(0, 20 - len(spikes))  # 完整性 + 平稳性近似
    print(f"\n参考质量评分（部分维度）：{score:.1f} / 45（满分见 SKILL.md 表）")


if __name__ == "__main__":
    main()
