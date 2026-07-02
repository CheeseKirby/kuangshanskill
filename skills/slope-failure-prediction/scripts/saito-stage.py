"""
Saito 蠕变阶段识别（独立工具）
基于速率回归斜率判断当前处于初始/等速/加速哪个阶段。

用法：
    python saito-stage.py data.csv --window 48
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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--window", type=int, default=48)
    args = ap.parse_args()

    series = load(args.csv)
    if len(series) < 3:
        print("数据不足")
        return

    # 速度序列
    vels: list[tuple[datetime, float]] = []
    for i in range(1, len(series)):
        dt = (series[i][0] - series[i - 1][0]).total_seconds() / 3600.0
        if dt <= 0:
            continue
        v = (series[i][1] - series[i - 1][1]) / dt
        vels.append((series[i][0], v))

    if len(vels) < 3:
        print("速度样本不足")
        return

    tail = vels[-min(args.window, len(vels)):]
    t0 = tail[0][0]
    xs = [(t - t0).total_seconds() / 3600.0 for t, _ in tail]
    ys = [v for _, v in tail]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx if sxx > 0 else 0.0  # 速度对时间的斜率（加速度）
    # 拟合优度 R²：趋势是否显著（区别于纯随机波动）
    r2 = (sxy ** 2) / (sxx * syy) if sxx > 0 and syy > 0 else 0.0
    # 残差标准差与加速度信号幅度
    intercept = my - slope * mx
    residuals = [y - (slope * x + intercept) for x, y in zip(xs, ys)]
    sigma_res = math.sqrt(sum(r * r for r in residuals) / max(n - 2, 1))
    span = xs[-1] - xs[0] if xs[-1] > xs[0] else 1.0
    signal = abs(slope) * span  # 加速度在整段引起的速度变化幅度
    snr = signal / sigma_res if sigma_res > 0 else float("inf")

    print(f"窗口样本: {n}")
    print(f"平均速度: {my:.4f}")
    print(f"加速度（速度斜率）: {slope:.6f}")
    print(f"R²: {r2:.3f}")
    print(f"残差标准差 σ_res: {sigma_res:.4f}")
    print(f"信噪比 SNR (信号/σ_res): {snr:.2f}")
    # 判据：
    # - 趋势不显著（R² < 0.3 或 SNR < 2）→ 等速
    # - 趋势显著 + 斜率 < 0 → 减速
    # - 趋势显著 + 斜率 > 0 → 加速
    trend_significant = r2 >= 0.3 and snr >= 2.0
    if not trend_significant:
        stage = "Ⅱ — 等速蠕变（趋势不显著）"
        action = "提升至黄色；准备应急预案；加密监测"
    elif slope < 0:
        stage = "Ⅰ — 初始/减速蠕变"
        action = "继续常规监测；记录基线"
    else:
        stage = "Ⅲ — 加速蠕变"
        action = "立即启用 IVM / 切线角等时刻预测；进入橙/红预案"
    print(f"\n判定阶段: {stage}")
    print(f"建议行动: {action}")


if __name__ == "__main__":
    main()
