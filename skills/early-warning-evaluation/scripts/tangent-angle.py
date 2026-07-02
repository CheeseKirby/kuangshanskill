"""
切线角法预警等级计算
依据：许强等《滑坡时间预报的切线角及对应判据研究》

输入：位移-时间序列（CSV，两列：timestamp, displacement_mm）
输出：归一化切线角 α 及对应预警等级

用法：
    python tangent-angle.py data.csv --window 24
    python tangent-angle.py data.csv --window 24 --plot
"""
from __future__ import annotations
import argparse
import csv
import math
from datetime import datetime
from pathlib import Path


def load_series(path: Path) -> list[tuple[datetime, float]]:
    rows: list[tuple[datetime, float]] = []
    with path.open("r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        for row in reader:
            if len(row) < 2:
                continue
            try:
                t = datetime.fromisoformat(row[0])
            except ValueError:
                # 兼容 "YYYY-MM-DD HH:MM:SS"
                t = datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S")
            d = float(row[1])
            rows.append((t, d))
    rows.sort(key=lambda r: r[0])
    return rows


def normalize(series: list[tuple[datetime, float]]) -> list[tuple[float, float]]:
    """将时间-位移序列归一化到单位坐标系：
    x = (t - t0) / Δt_total
    y = (d - d_min) / (d_max - d_min)
    """
    if len(series) < 2:
        raise ValueError("需要至少 2 个数据点")
    t0 = series[0][0]
    tn = series[-1][0]
    total = (tn - t0).total_seconds()
    if total <= 0:
        raise ValueError("时间跨度无效")
    ds = [d for _, d in series]
    d_min, d_max = min(ds), max(ds)
    span = d_max - d_min if d_max > d_min else 1.0
    return [((t - t0).total_seconds() / total, (d - d_min) / span) for t, d in series]


def tangent_angle(norm: list[tuple[float, float]], window: int) -> float:
    """在末尾窗口内拟合斜率并转换为切线角（度）。"""
    tail = norm[-window:]
    if len(tail) < 2:
        return 0.0
    n = len(tail)
    sx = sum(p[0] for p in tail)
    sy = sum(p[1] for p in tail)
    sxx = sum(p[0] ** 2 for p in tail)
    sxy = sum(p[0] * p[1] for p in tail)
    denom = n * sxx - sx * sx
    if denom == 0:
        return 0.0
    slope = (n * sxy - sx * sy) / denom
    alpha = math.degrees(math.atan(slope))
    return alpha


def classify(alpha: float) -> str:
    if alpha < 45:
        return "BLUE (Ⅳ) — 稳定/初始阶段"
    if alpha < 80:
        return "YELLOW (Ⅲ) — 等速变形"
    if alpha < 85:
        return "ORANGE (Ⅱ) — 加速初期"
    return "RED (Ⅰ) — 临滑警戒"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path, help="位移-时间 CSV 文件")
    ap.add_argument("--window", type=int, default=24, help="末尾窗口样本数（默认 24）")
    args = ap.parse_args()

    series = load_series(args.csv)
    norm = normalize(series)
    alpha = tangent_angle(norm, args.window)
    level = classify(alpha)
    print(f"样本数: {len(series)}")
    print(f"时间跨度: {series[0][0]} → {series[-1][0]}")
    print(f"归一化切线角 α = {alpha:.2f}°")
    print(f"预警等级: {level}")
    print()
    print("注意:")
    print("- 切线角法仅基于位移趋势，未考虑降雨/地震等触发因素")
    print("- 矿区实际阈值需经历史灾变样本标定")
    print("- 单一判据不足以最终定级，需与其他参数交叉验证")


if __name__ == "__main__":
    main()
