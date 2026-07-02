"""
按关键词检索本目录标准索引。

用法：
    python standard-search.py 尾矿
    python standard-search.py "干滩"
    python standard-search.py GB 51016
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("keywords", nargs="+", help="关键词（可多个，AND 逻辑）")
    ap.add_argument(
        "--index",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "references" / "standards-index.md",
    )
    args = ap.parse_args()

    if not args.index.exists():
        print(f"未找到索引文件：{args.index}", file=sys.stderr)
        sys.exit(1)

    text = args.index.read_text(encoding="utf-8")
    lines = text.splitlines()

    hits = 0
    for i, line in enumerate(lines):
        if all(k.lower() in line.lower() for k in args.keywords):
            print(f"[L{i+1:>4}] {line}")
            hits += 1

    print()
    print(f"匹配 {hits} 行 — 关键词: {' '.join(args.keywords)}")
    if hits == 0:
        print("提示：")
        print(" - 可尝试更短的关键词")
        print(" - 可参考 standards-index.md 的章节分类")


if __name__ == "__main__":
    main()
