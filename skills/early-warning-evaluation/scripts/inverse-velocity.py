"""
Fukuzono 反速度法（Inverse Velocity Method）估算临滑时刻
依据：Fukuzono T. (1985) "A new method for predicting the failure time of a slope"

模型：1/v = A·(t_f - t)^α，其中 α ≈ 1（线性反速度模型）
失稳时刻 t_f 由 1/v 与时间的线性回归外推得到（1/v → 0 时的 t）

输入：位移-时间序列（CSV，timestamp, displacement_mm）
输出：t_f 估计、当前到 t_f 的剩余时间、外推置信度

用法：
    python inverse-velocity.py data.csv --window 48
"""
from __future__ import annotations
import argparse
import csv
import math
from datetime import datetime, timedelta
from pathlib import Path


def load_series(path: Path) -> list[tuple[datetime, float]]:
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


def velocity_series(series: list[tuple[datetime, float]]) -> list[tuple[datetime, float]]:
    """返回 (时间, 瞬时速度 mm/h) 序列。"""
    out: list[tuple[datetime, float]] = []
    for i in range(1, len(series)):
        t1, d1 = series[i - 1]
        t2, d2 = series[i]
        dt_h = (t2 - t1).total_seconds() / 3600.0
        if dt_h <= 0:
            continue
        v = (d2 - d1) / dt_h
        if v > 0:
            out.append((t2, v))
    return out


def linear_regression(xs: list[float], ys: list[float]) -> tuple[float, float, float]:
    """返回 (slope, intercept, r²)。"""
    n = len(xs)
    if n < 2:
        return 0.0, 0.0, 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return 0.0, my, 0.0
    slope = sxy / sxx
    intercept = my - slope * mx
    r2 = (sxy ** 2) / (sxx * syy) if syy > 0 else 0.0
    return slope, intercept, r2


def estimate_failure_time(series: list[tuple[datetime, float]], window: int) -> dict:
    vels = velocity_series(series)
    if len(vels) < window:
        window = len(vels)
    tail = vels[-window:]
    if len(tail) < 3:
        return {"status": "数据不足", "samples": len(tail)}

    t0 = tail[0][0]
    xs = [(t - t0).total_seconds() / 3600.0 for t, _ in tail]
    ys = [1.0 / v for _, v in tail]

    slope, intercept, r2 = linear_regression(xs, ys)
    if slope >= 0:
        return {
            "status": "1/v 未呈下降趋势 — 当前不在加速阶段",
            "slope": slope,
            "r2": r2,
        }

    # 1/v = 0 时 t = -intercept / slope（相对 t0，单位 h）
    t_failure_h = -intercept / slope
    t_failure = t0 + timedelta(hours=t_failure_h)
    now = series[-1][0]
    remaining_h = (t_failure - now).total_seconds() / 3600.0

    if r2 < 0.7:
        confidence = "低（R² < 0.7）"
    elif r2 < 0.9:
        confidence = "中（0.7 ≤ R² < 0.9）"
    else:
        confidence = "高（R² ≥ 0.9）"

    if remaining_h < 0:
        status = (
            f"⚠ 外推时刻 t_f 已早于当前 ({-remaining_h:.1f} h 前) — "
            "可能含义：(a) 边坡已发生失稳；(b) IVM 不适用 / α≠1；(c) 数据噪声扭曲了拟合。"
            "立即现场核查、用切线角与 Voight 交叉验证。"
        )
    elif remaining_h < 24:
        status = f"⚠ 红色：预计 {remaining_h:.1f} h 内失稳"
    elif remaining_h < 72:
        status = f"⚠ 橙色：预计 {remaining_h:.1f} h 内失稳"
    elif remaining_h < 168:
        status = f"⚠ 黄色：预计 {remaining_h:.1f} h（约 {remaining_h/24:.1f} d）内失稳"
    else:
        status = f"蓝色：估计仍有 {remaining_h/24:.1f} d 余量"

    return {
        "status": status,
        "t_failure_estimate": t_failure.isoformat(),
        "remaining_hours": round(remaining_h, 2),
        "remaining_days": round(remaining_h / 24, 2),
        "slope_1over_v": slope,
        "r2": round(r2, 3),
        "confidence": confidence,
        "samples": len(tail),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--window", type=int, default=48, help="末尾窗口（速度样本数）")
    args = ap.parse_args()

    series = load_series(args.csv)
    result = estimate_failure_time(series, args.window)
    print("=== Fukuzono 反速度法估算 ===")
    for k, v in result.items():
        print(f"{k}: {v}")
    print()
    print("注意:")
    print("- 反速度法的有效性依赖于 1/v 的线性下降；若数据噪声大或速度波动剧烈，结果不可靠。")
    print("- 应与切线角、累计位移、其他参数交叉验证。")
    print("- 估计时刻仅为参考，红色预警必须配合现场巡查与专家会商确认。")


if __name__ == "__main__":
    main()
