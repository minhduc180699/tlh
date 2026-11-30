#!/usr/bin/env python3
"""Chuẩn bị văn bản để dán vào isgen.ai (giới hạn 5.000 ký tự mỗi lần).

- Bỏ đánh dấu [BỔ SUNG: ...] / [KIỂM TRA: ...], ký hiệu markdown (#, *, **),
  dòng bảng (|...|) và chú thích nguồn bảng — những thứ không phải văn xuôi.
- Ghép theo đoạn, cắt thành từng phần <= --max ký tự (mặc định 4.800, chừa biên).
- Ghi mỗi phần ra <out>/<tên-file>[-pN].txt và in bảng tóm tắt.

Cách dùng:
    python3 chunk_for_isgen.py report/02-co-so-ly-luan.md --out report/_isgen
    python3 chunk_for_isgen.py report/ --out report/_isgen        # mọi .md trong thư mục
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SKIP = re.compile(r"(tai-lieu-tham-khao|ghi-chu|dan-y|^_|readme)", re.I)
MARKER = re.compile(r"\s*\[(BỔ SUNG|KIỂM TRA)[^\]]*\]")


def prose(raw: str) -> list[str]:
    paras, buf = [], []
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.startswith("|") or s.startswith("<!--") or re.match(r"^\*[^*].*\*$", s):
            if buf:
                paras.append(" ".join(buf))
                buf = []
            continue
        s = re.sub(r"^#+\s*", "", s)                     # tiêu đề -> giữ chữ
        s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
        s = re.sub(r"(?<!\w)\*([^*]+)\*(?!\w)", r"\1", s)
        s = re.sub(r"^([-*+]|\d+[.)])\s+", "", s)
        buf.append(s)
    if buf:
        paras.append(" ".join(buf))
    out = []
    for p in paras:
        p = MARKER.sub("", p).strip()
        if p:
            out.append(p)
    return out


def chunks(paras: list[str], limit: int) -> list[str]:
    res, cur = [], ""
    for p in paras:
        cand = (cur + "\n" + p) if cur else p
        if len(cand) <= limit:
            cur = cand
            continue
        if cur:
            res.append(cur)
        while len(p) > limit:                            # đoạn quá dài: cắt ở dấu chấm gần nhất
            cut = p.rfind(". ", 0, limit) + 1 or limit
            res.append(p[:cut].strip())
            p = p[cut:].strip()
        cur = p
    if cur:
        res.append(cur)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max", type=int, default=4800)
    a = ap.parse_args()
    files: list[Path] = []
    for x in a.paths:
        p = Path(x)
        if p.is_dir():
            files += [f for f in sorted(p.glob("*.md")) if not SKIP.search(f.stem)]
        elif p.exists():
            files.append(p)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    print(f"{'File':40} {'Ký tự':>6}")
    for f in files:
        parts = chunks(prose(f.read_text(encoding="utf-8")), a.max)
        for i, c in enumerate(parts, 1):
            name = f.stem + (f"-p{i}" if len(parts) > 1 else "") + ".txt"
            (out / name).write_text(c, encoding="utf-8")
            print(f"{name:40} {len(c):>6}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
