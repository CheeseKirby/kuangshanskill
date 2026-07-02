"""
多模型临滑时刻综合预测
集成：Saito 阶段识别 + Fukuzono IVM + 许强切线角 + Voight 准则

输入：位移-时间 CSV
输出：综合预测时刻、各模型结果、一致性置信度

用法：
    python multi-model-predict.py data.csv --window 48 --bootstrap 200
"""
from __future__ import annotations
import argparse
import csv
import math
import random
from datetime import datetime, timedelta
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


def linreg(xs: list[float], ys: list[float]) -> tuple[float, float, float]:
    n = len(xs)
    if n < 2:
        return 0.0, 0.0, 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return 0.0, my, 0.0
    slope = sxy / sxx
    intercept = my - slope * mx
    r2 = (sxy ** 2) / (sxx * syy) if syy > 0 else 0.0
    return slope, intercept, r2


def velocity(series: list[tuple[datetime, float]]) -> list[tuple[datetime, float]]:
    out: list[tuple[datetime, float]] = []
    for i in range(1, len(series)):
        dt_h = (series[i][0] - series[i - 1][0]).total_seconds() / 3600.0
        if dt_h <= 0:
            continue
        v = (series[i][1] - series[i - 1][1]) / dt_h
        if v > 0:
            out.append((series[i][0], v))
    return out


# ---------- Saito 阶段 ----------
def saito_stage(velocities: list[tuple[datetime, float]], window: int) -> str:
    if len(velocities) < window:
        window = len(velocities)
    if window < 3:
        return "数据不足"
    tail = velocities[-window:]
    t0 = tail[0][0]
    xs = [(t - t0).total_seconds() / 3600.0 for t, _ in tail]
    ys = [v for _, v in tail]
    slope, intercept, r2 = linreg(xs, ys)
    # 残差与信号
    n = len(xs)
    residuals = [y - (slope * x + intercept) for x, y in zip(xs, ys)]
    sigma_res = math.sqrt(sum(r * r for r in residuals) / max(n - 2, 1))
    span = xs[-1] - xs[0] if xs[-1] > xs[0] else 1.0
    signal = abs(slope) * span
    snr = signal / sigma_res if sigma_res > 0 else float("inf")
    trend_significant = r2 >= 0.3 and snr >= 2.0
    if not trend_significant:
        return "阶段 Ⅱ — 等速蠕变（趋势不显著）"
    if slope < 0:
        return "阶段 Ⅰ — 初始/减速蠕变"
    return "阶段 Ⅲ — 加速蠕变（可外推时刻）"


# ---------- IVM ----------
def ivm(velocities: list[tuple[datetime, float]], window: int) -> dict:
    if len(velocities) < window:
        window = len(velocities)
    if window < 3:
        return {"status": "数据不足"}
    tail = velocities[-window:]
    t0 = tail[0][0]
    xs = [(t - t0).total_seconds() / 3600.0 for t, _ in tail]
    ys = [1.0 / v for _, v in tail]
    slope, intercept, r2 = linreg(xs, ys)
    if slope >= 0:
        return {"status": "1/v 未下降", "r2": round(r2, 3)}
    t_f_h = -intercept / slope
    t_f = t0 + timedelta(hours=t_f_h)
    return {
        "t_f": t_f.isoformat(),
        "remaining_h": round((t_f - tail[-1][0]).total_seconds() / 3600.0, 2),
        "r2": round(r2, 3),
        "slope": slope,
    }


# ---------- 切线角 ----------
def tangent_angle(series: list[tuple[datetime, float]], window: int) -> dict:
    tail = series[-window:]
    if len(tail) < 2:
        return {"status": "数据不足"}
    t0 = tail[0][0]
    tn = tail[-1][0]
    total = (tn - t0).total_seconds()
    if total <= 0:
        return {"status": "时间跨度无效"}
    ds = [d for _, d in tail]
    d_min, d_max = min(ds), max(ds)
    span = d_max - d_min if d_max > d_min else 1.0
    nx = [(t - t0).total_seconds() / total for t, _ in tail]
    ny = [(d - d_min) / span for _, d in tail]
    slope, _, _ = linreg(nx, ny)
    alpha = math.degrees(math.atan(slope))
    if alpha < 45:
        level = "蓝"
    elif alpha < 80:
        level = "黄"
    elif alpha < 85:
        level = "橙"
    else:
        level = "红"
    return {"alpha_deg": round(alpha, 2), "level": level}


# ---------- Voight ----------
def voight(velocities: list[tuple[datetime, float]], window: int) -> dict:
    if len(velocities) < window + 1:
        window = len(velocities) - 1
    if window < 3:
        return {"status": "数据不足"}
    # 计算加速度
    accs: list[tuple[datetime, float, float]] = []
    for i in range(1, len(velocities)):
        dt = (velocities[i][0] - velocities[i - 1][0]).total_seconds() / 3600.0
        if dt <= 0:
            continue
        a = (velocities[i][1] - velocities[i - 1][1]) / dt
        if a > 0 and velocities[i][1] > 0:
            accs.append((velocities[i][0], velocities[i][1], a))
    if len(accs) < 3:
        return {"status": "正加速段样本不足"}
    tail = accs[-window:]
    log_v = [math.log(v) for _, v, _ in tail]
    log_a = [math.log(a) for _, _, a in tail]
    slope, intercept, r2 = linreg(log_v, log_a)
    alpha = slope
    A = math.exp(intercept)
    result = {"alpha": round(alpha, 3), "A": round(A, 4), "r2": round(r2, 3)}
    # 时刻外推（Voight 1989）：α > 1 时 t_f - t = 1 / [A·(α-1)·v^(α-1)]
    if alpha > 1.01 and r2 >= 0.5:
        _, v_now, _ = tail[-1]
        try:
            remaining_h = 1.0 / (A * (alpha - 1) * (v_now ** (alpha - 1)))
            t_f = tail[-1][0] + timedelta(hours=remaining_h)
            result["t_f"] = t_f.isoformat()
            result["remaining_h"] = round(remaining_h, 2)
        except (ValueError, OverflowError, ZeroDivisionError):
            result["t_f_note"] = "数值溢出，无法外推"
    elif alpha <= 1.01:
        result["t_f_note"] = "α ≤ 1，公式退化，不外推时刻"
    else:
        result["t_f_note"] = f"R²={r2:.2f} 过低，不外推时刻"
    return result


# ---------- Bootstrap IVM 不确定度 ----------
def bootstrap_ivm(velocities: list[tuple[datetime, float]], window: int, B: int = 200) -> dict:
    if len(velocities) < window:
        window = len(velocities)
    tail = velocities[-window:]
    if len(tail) < 5:
        return {"status": "样本不足"}
    t0 = tail[0][0]
    t_now = tail[-1][0]
    xs_full = [(t - t0).total_seconds() / 3600.0 for t, _ in tail]
    ys_full = [1.0 / v for _, v in tail]
    estimates: list[float] = []  # t_f 相对 t0 的小时数
    n = len(tail)
    rng = random.Random(42)
    for _ in range(B):
        idxs = [rng.randrange(n) for _ in range(n)]
        xs = [xs_full[i] for i in idxs]
        ys = [ys_full[i] for i in idxs]
        slope, intercept, _ = linreg(xs, ys)
        if slope < 0:
            estimates.append(-intercept / slope)
    if len(estimates) < B * 0.5:
        return {"status": "Bootstrap 一半以上样本未给出加速预测，外推不稳定"}
    estimates.sort()
    now_h = (t_now - t0).total_seconds() / 3600.0
    p05 = estimates[int(len(estimates) * 0.05)]
    p50 = estimates[int(len(estimates) * 0.50)]
    p95 = estimates[int(len(estimates) * 0.95)]
    return {
        "t_f_p05": (t0 + timedelta(hours=p05)).isoformat(),
        "t_f_p50": (t0 + timedelta(hours=p50)).isoformat(),
        "t_f_p95": (t0 + timedelta(hours=p95)).isoformat(),
        "remaining_h_p05": round(p05 - now_h, 2),
        "remaining_h_p50": round(p50 - now_h, 2),
        "remaining_h_p95": round(p95 - now_h, 2),
        "interval_width_h": round(p95 - p05, 2),
        "samples_with_acc_predict": len(estimates),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--window", type=int, default=48)
    ap.add_argument("--bootstrap", type=int, default=200)
    args = ap.parse_args()

    series = load(args.csv)
    vels = velocity(series)
    if not vels:
        print("无正速度样本，无法预测")
        return

    print("=== Saito 阶段识别 ===")
    print(saito_stage(vels, args.window))

    print("\n=== Fukuzono 反速度法 (IVM) ===")
    print(ivm(vels, args.window))

    print("\n=== 许强切线角法 ===")
    print(tangent_angle(series, args.window))

    print("\n=== Voight 材料失稳准则 ===")
    print(voight(vels, args.window))

    print(f"\n=== IVM Bootstrap 不确定度 (B={args.bootstrap}) ===")
    print(bootstrap_ivm(vels, args.window, args.bootstrap))

    print()
    print("--- 综合建议 ---")
    print("1. 若 Saito 显示 Ⅲ 阶段且 IVM R² > 0.7，可参考 IVM 时刻外推。")
    print("2. 切线角 ≥ 85° 与 IVM 剩余时间 < 24h 一致时升红色预警。")
    print("3. 三模型时刻散布 > 72h 时不可作为唯一撤离依据。")
    print("4. 所有预测必须配合现场巡查与多参数交叉。")


if __name__ == "__main__":
    main()
