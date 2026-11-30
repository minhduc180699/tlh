#!/usr/bin/env python3
"""Đo xem check_style.py khớp với điểm isgen.ai thật đến đâu.

Đọc references/samples/labels.json (tên file -> {"isgen": %, "flagged": [...]})
rồi in:
  1. bảng mẫu: % isgen, điểm rủi ro của script, mức rủi ro
  2. hệ số Spearman giữa điểm script và % isgen (càng gần 1 càng tốt)
  3. với mẫu có đoạn bị tô màu: mật độ vấn đề trong phần bị tô màu so với phần còn lại
     (phần bị tô màu phải có mật độ cao hơn, nếu không thì luật chưa bắt đúng chỗ)

Chạy sau mỗi lần sửa luật trong check_style.py:
    python3 ~/.claude/skills/ai-detect/scripts/calibrate.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_style as cs  # noqa: E402

SAMPLES = HERE.parent / "references" / "samples"


def score_text(text: str) -> tuple[float, cs.Report]:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(text)
        p = Path(f.name)
    rep = cs.check(p)
    p.unlink()
    return cs.risk_score(rep), rep


def ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a: list[float], b: list[float]) -> float:
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra) ** 0.5
    vb = sum((y - mb) ** 2 for y in rb) ** 0.5
    return cov / (va * vb) if va and vb else 0.0


def norm(s: str) -> str:
    return " ".join(s.replace("? \"", "?\"").split())


def main() -> int:
    labels = json.loads((SAMPLES / "labels.json").read_text(encoding="utf-8"))
    rows, xs, ys = [], [], []
    for name, meta in labels.items():
        if name.startswith("_"):
            continue
        text = (SAMPLES / name).read_text(encoding="utf-8")
        sc, rep = score_text(text)
        rows.append((name, meta["isgen"], sc, cs.risk(rep), meta.get("flagged")))
        xs.append(sc)
        ys.append(meta["isgen"])

    print(f"{'Mẫu':38} {'isgen':>6} {'script':>7}  mức")
    for name, isg, sc, lvl, _ in sorted(rows, key=lambda r: r[1]):
        print(f"{name:38} {isg:>5}% {sc:>7.1f}  {lvl}")
    print(f"\nSpearman(script, isgen) = {spearman(xs, ys):.2f}   (n={len(xs)})")

    print("\nPhần bị tô màu so với phần còn lại (vấn đề có trọng số / 1000 chữ):")
    for name, isg, _, _, flagged in rows:
        if not flagged:
            continue
        text = norm((SAMPLES / name).read_text(encoding="utf-8"))
        hit = "\n".join(norm(f) for f in flagged)
        rest = text
        for f in flagged:
            rest = rest.replace(norm(f), " ")
        sh, _ = score_text(hit)
        sr, _ = score_text(rest) if len(rest.split()) > 30 else (0.0, None)
        mark = "OK" if sh > sr else "CHƯA BẮT ĐÚNG"
        print(f"  {name:36} tô màu {sh:5.1f} | còn lại {sr:5.1f}  {mark}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
