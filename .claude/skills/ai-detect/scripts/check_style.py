#!/usr/bin/env python3
"""Kiểm tra văn phong "giống AI" cho bài viết tiếng Việt (.md, .txt, .docx).

Đây là bộ kiểm tra theo luật (heuristic), chạy hoàn toàn trên máy, không gửi
dữ liệu đi đâu. Nó KHÔNG cho ra "% AI" như GPTZero; nó chỉ ra những dấu hiệu
mà các công cụ phát hiện AI và người chấm hay để ý, kèm vị trí để sửa.

Cách dùng:
    python3 ~/.claude/skills/ai-detect/scripts/check_style.py report/               # cả thư mục
    python3 ~/.claude/skills/ai-detect/scripts/check_style.py report/03-*.md        # một vài file
    python3 ~/.claude/skills/ai-detect/scripts/check_style.py report/ --out report/_kiem-tra-van-phong.md
"""
from __future__ import annotations

import argparse
import re
import statistics
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

# File bỏ qua khi quét cả thư mục (tài liệu tham khảo, ghi chú làm việc, báo cáo).
SKIP_NAME = re.compile(r"(tai-lieu-tham-khao|ghi-chu|dan-y|^_|readme)", re.I)

# Cụm từ sáo, hay gặp ở văn do AI viết. (mẫu regex, gợi ý sửa)
BANNED = [
    (r"trong bối cảnh", "nói thẳng vào vấn đề, bỏ câu dẫn"),
    (r"ngày nay,? cùng với sự phát triển", "bỏ câu mở đầu chung chung"),
    (r"xã hội hiện đại", "nêu cụ thể thời điểm, nơi chốn"),
    (r"đóng (một )?vai trò (vô cùng |hết sức |rất |cực kỳ )?(quan trọng|then chốt|thiết yếu)", "nói rõ nó làm gì"),
    (r"vô cùng quan trọng", "nói rõ quan trọng ở chỗ nào"),
    (r"không thể phủ nhận", "bỏ, hoặc đưa bằng chứng"),
    (r"không thể thiếu", "nói rõ thiếu thì sao"),
    (r"có thể nói rằng", "bỏ"),
    (r"có thể thấy rằng", "bỏ"),
    (r"nhìn chung,", "bỏ hoặc viết lại"),
    (r"tóm lại,", "chỉ dùng ở kết luận, tối đa 1 lần"),
    (r"nền tảng vững chắc", "nói cụ thể là nền cho việc gì"),
    (r"chìa khóa (vàng|quan trọng)?", "ẩn dụ sáo"),
    (r"hành trang", "ẩn dụ sáo"),
    (r"góp phần (không nhỏ|quan trọng)", "nói rõ góp phần thế nào"),
    (r"mang lại (nhiều )?lợi ích", "nêu lợi ích cụ thể"),
    (r"một cách (hiệu quả|toàn diện|tối ưu|sâu sắc)", "bỏ trạng từ rỗng"),
    (r"toàn diện", "thường là từ rỗng, cân nhắc bỏ"),
    (r"hơn bao giờ hết", "sáo"),
    (r"đặc biệt quan trọng", "nói rõ vì sao"),
    (r"bước đệm", "ẩn dụ sáo"),
    (r"lăng kính", "ẩn dụ sáo"),
    (r"bức tranh toàn cảnh", "ẩn dụ sáo"),
    (r"đa chiều", "sáo"),
    (r"then chốt", "dùng tối đa 1 lần"),
    (r"không ngừng", "sáo"),
    (r"tiềm năng to lớn", "sáo"),
    # Dấu hiệu isgen.ai bắt được (thử nghiệm 27/11/2026, xem references/isgen-findings.md)
    (r"^ngày nay,", "mở câu kiểu báo chí; dùng 'Hiện nay' + chủ ngữ cụ thể"),
    (r"giới (nghiên cứu|khoa học|chuyên gia)", "dùng 'các nhà nghiên cứu', 'người ta'"),
    (r"nhìn nhận", "dùng 'cho rằng', 'xem'"),
    (r"bằng chứng (rõ nhất|mạnh nhất|rõ ràng nhất) (đến từ|là)", "dùng 'Chứng minh cho nhận định này là'"),
    (r"làm nền (cho|móng)", "dùng 'là cơ sở của'"),
    (r"(tưởng|tưởng như)[^.]{0,60}(nhưng|thực ra|thực tế)", "câu đối lập kiểu AI; nói thẳng ý"),
    (r"đó (là|chính là) lý do", "câu chốt kiểu AI; dùng 'Xuất phát từ những lý do trên'"),
    (r"(?:^|[.!?]\s+)(một|hai|ba) là\b", "liệt kê kiểu AI; viết thành 1 câu với dấu chấm phẩy"),
    (r"(?:^|[.!?]\s+)thứ (nhất|hai|ba),", "liệt kê kiểu AI; viết thành 1 câu với dấu chấm phẩy"),
    (r"không[^.,;]{1,40}, cũng chẳng", "cặp nhấn nhịp kiểu AI"),
    (r"đáng chú ý (là|nhất)", "bình luận kiểu AI"),
    (r"điều (quan trọng|thú vị|đáng nói) (là|nhất)", "bình luận kiểu AI"),
    # Vòng 3 (27/11/2026): đoạn khuyên bảo và tóm tắt nghiên cứu bị isgen bắt
    (r"(câu hỏi|cách|biện pháp|việc|dùng)[^.]{0,60}\bthay cho\b", "khuyên kiểu 'dùng A thay cho B'; viết theo cơ chế: 'Nhờ ..., người ta có thể ...'"),
    (r"để trẻ có (cơ hội|dịp)", "đuôi mục đích kiểu khuyên bảo; bỏ hoặc nêu kết quả cụ thể"),
    (r"\bcàng\b[^.,;]{1,40}\bcàng\b", "so sánh 'càng... càng' kiểu tóm tắt nghiên cứu; nêu thẳng: 'X có liên quan với Y'"),
    (r"phân tích tổng hợp", "mở đầu kiểu tóm tắt nghiên cứu; viết 'Theo Tác giả (năm), ...'"),
    (r"riêng trường hợp", "vế ngoại lệ kiểu AI; tách thành câu riêng"),
    (r"đều cho thấy", "khái quát kiểu AI; nêu cụ thể ai cho thấy gì"),
    (r"khuyến nghị", "câu khuyến nghị dễ bị bắt; viết 'Theo Tổ chức ..., trẻ ... không ...'"),
]
# Câu khuyên bảo kèm ví dụ lời thoại (isgen bắt ở các mục "Biện pháp hỗ trợ")
ADVICE = re.compile(r"(người lớn|cha mẹ|bố mẹ|gia đình|giáo viên|phụ huynh|nhà trường|cô giáo)[^.,;]{0,25}\b(không )?(nên|cần)\b", re.I)
QUOTE = re.compile(r"[\"“”]")
# Dấu câu kiểu AI trong tiếng Việt: chấm phẩy nối mệnh đề, hai chấm rồi giải thích.
CLAUSE_SEMI = re.compile(r"[a-zà-ỹ]\s*;\s*[a-zà-ỹ][^;.]{15,}", re.I)
COLON_EXPLAIN = re.compile(r"[a-zà-ỹ)]\s*:\s+(các|những|trẻ|em|nó|họ|tức|nghĩa|đó|ai|người)\b", re.I)

# Từ nối: dùng nhiều quá làm văn đều đều, máy móc.
CONNECTORS = [
    "bên cạnh đó", "ngoài ra", "đồng thời", "hơn nữa", "thêm vào đó",
    "do đó", "vì vậy", "chính vì vậy", "như vậy", "từ đó", "qua đó",
    "mặt khác", "tuy nhiên", "trước hết", "cuối cùng", "nói cách khác",
]
SUMMARY_OPENERS = re.compile(
    r"^(tóm lại|nhìn chung|như vậy|có thể nói|có thể thấy|nói tóm lại|tổng kết lại)\b", re.I
)
NOT_ONLY = re.compile(r"không (chỉ|những)\b[^.!?]{0,120}?\bmà còn\b", re.I)
# "A, B và C" — liệt kê bộ ba
TRIAD = re.compile(r"[^,.;:!?]{2,40}, [^,.;:!?]{2,40},? (và|hoặc) [^,.;:!?]{2,40}")
MARKER = re.compile(r"\[(BỔ SUNG|KIỂM TRA)[^\]]*\]")
CITATION = re.compile(r"\([^()]*\d{4}[^()]*\)")


@dataclass
class Para:
    line: int
    text: str


@dataclass
class Report:
    path: Path
    words: int = 0
    issues: list[tuple[int, str, str]] = field(default_factory=list)  # (dòng, loại, chi tiết)
    stats: dict = field(default_factory=dict)


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    paras = re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S)
    out = []
    for p in paras:
        texts = re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, flags=re.S)
        out.append("".join(texts))
    return "\n\n".join(out)


def load(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return read_docx(path)
    return path.read_text(encoding="utf-8")


def paragraphs(raw: str) -> tuple[list[Para], int, int]:
    """Tách đoạn văn xuôi; trả về (đoạn, số dòng gạch đầu dòng, số chữ in đậm)."""
    paras: list[Para] = []
    bullets = 0
    bold = len(re.findall(r"\*\*[^*]+\*\*", raw))
    buf: list[str] = []
    start = 0
    for i, line in enumerate(raw.splitlines(), 1):
        s = line.strip()
        is_break = (
            not s
            or s.startswith("#")
            or s.startswith("|")
            or s.startswith("<!--")
            or re.match(r"^(\*[^*].*\*|_.*_)$", s)  # chú thích nghiêng một dòng
        )
        if re.match(r"^([-*+]|\d+[.)])\s", s):
            bullets += 1
            is_break = True
        if is_break:
            if buf:
                paras.append(Para(start, " ".join(buf)))
                buf = []
            continue
        if not buf:
            start = i
        buf.append(s)
    if buf:
        paras.append(Para(start, " ".join(buf)))
    return paras, bullets, bold


def clean(text: str) -> str:
    text = MARKER.sub(" ", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def sentences(text: str) -> list[str]:
    t = CITATION.sub("", text)
    t = re.sub(r"\b(tr|Tr|vd|TS|ThS|PGS|GS|v\.v)\.", r"\1", t)
    parts = re.split(r"(?<=[.!?…])\s+(?=[\"“(]?[A-ZÀ-ỸĐ0-9])", t)
    return [p.strip() for p in parts if len(p.split()) >= 2]


def check(path: Path) -> Report:
    rep = Report(path)
    raw = load(path)
    paras, bullets, bold = paragraphs(raw)
    paras = [Para(p.line, clean(p.text)) for p in paras]
    paras = [p for p in paras if len(p.text.split()) >= 8]
    all_text = " ".join(p.text for p in paras)
    rep.words = len(all_text.split())
    low_all = all_text.lower()

    # 1. Cụm từ sáo
    for p in paras:
        low = p.text.lower()
        for pat, hint in BANNED:
            for m in re.finditer(pat, low):
                rep.issues.append((p.line, "cụm sáo", f"“{m.group(0)}” → {hint}"))

    # 1b. Dấu câu kiểu AI (bỏ qua câu liệt kê mục tiêu có từ 2 dấu chấm phẩy trở lên)
    for p in paras:
        for s in sentences(p.text):
            if s.count(";") == 1 and CLAUSE_SEMI.search(s):
                rep.issues.append((p.line, "chấm phẩy nối mệnh đề", s[:70] + "… → tách câu hoặc dùng dấu phẩy"))
            if COLON_EXPLAIN.search(s):
                rep.issues.append((p.line, "hai chấm giải thích", s[:70] + "… → viết thành câu riêng"))

    # 1c. Câu khuyên có lời thoại
    for p in paras:
        for sn in sentences(p.text):
            if ADVICE.search(sn) and QUOTE.search(sn):
                rep.issues.append((p.line, "khuyên kèm lời thoại", sn[:70] + "… → viết theo cơ chế: 'Nhờ..., người ta...', 'Làm nhiều lần như vậy, về sau...'"))

    # 2. "không chỉ ... mà còn"
    for p in paras:
        for m in NOT_ONLY.finditer(p.text):
            rep.issues.append((p.line, "không chỉ…mà còn", m.group(0)[:70] + "…"))

    # 3. Từ nối
    cnt = Counter()
    for c in CONNECTORS:
        cnt[c] = len(re.findall(r"(?<![\wÀ-ỹ])" + re.escape(c) + r"(?![\wÀ-ỹ])", low_all))
    per_k = 1000 / max(rep.words, 1)
    heavy = {k: v for k, v in cnt.items() if v >= 3 or v * per_k > 4}
    for k, v in sorted(heavy.items(), key=lambda kv: -kv[1]):
        rep.issues.append((0, "từ nối lặp", f"“{k}” xuất hiện {v} lần"))

    # 4. Câu tóm tắt cuối đoạn
    for p in paras:
        ss = sentences(p.text)
        if len(ss) >= 3 and SUMMARY_OPENERS.match(ss[-1]):
            rep.issues.append((p.line, "câu chốt cuối đoạn", ss[-1][:70] + "…"))

    # 5. Độ đều của câu (burstiness)
    all_lens: list[int] = []
    for p in paras:
        lens = [len(s.split()) for s in sentences(p.text)]
        all_lens += lens
        if len(lens) >= 4:
            mean = statistics.mean(lens)
            cv = statistics.pstdev(lens) / mean if mean else 0
            if cv < 0.28:
                rep.issues.append(
                    (p.line, "câu đều nhau", f"{len(lens)} câu, dài {min(lens)}–{max(lens)} chữ (CV={cv:.2f}); xen câu thật ngắn hoặc thật dài")
                )
    if all_lens:
        mean = statistics.mean(all_lens)
        cv = statistics.pstdev(all_lens) / mean if mean else 0
        short = sum(1 for n in all_lens if n <= 8)
        rep.stats.update(
            câu=len(all_lens),
            độ_dài_tb=round(mean, 1),
            cv_độ_dài=round(cv, 2),
            tỉ_lệ_câu_ngắn=f"{100 * short / len(all_lens):.0f}%",
        )

    # 6. Mở đoạn lặp lại
    openers = Counter(" ".join(p.text.split()[:2]).lower() for p in paras)
    for k, v in openers.items():
        if v >= 3:
            rep.issues.append((0, "mở đoạn lặp", f"{v} đoạn mở bằng “{k}…”"))

    # 7. Liệt kê bộ ba
    triads = sum(len(TRIAD.findall(p.text)) for p in paras)
    rep.stats["bộ_ba_liệt_kê"] = triads
    if rep.words and triads * per_k > 6:
        rep.issues.append((0, "liệt kê bộ ba", f"{triads} chỗ dạng “A, B và C” ({triads * per_k:.1f}/1000 chữ)"))

    # 8. Gạch đầu dòng, in đậm
    rep.stats["gạch_đầu_dòng"] = bullets
    rep.stats["in_đậm"] = bold
    if bullets > 5:
        rep.issues.append((0, "gạch đầu dòng", f"{bullets} dòng; chuyển thành đoạn văn"))
    if bold > 6:
        rep.issues.append((0, "in đậm", f"{bold} chỗ in đậm; giảm bớt"))

    rep.stats["đánh_dấu_còn_lại"] = len(MARKER.findall(raw))
    return rep


WEIGHTS = {"cụm sáo": 2, "không chỉ…mà còn": 2, "câu chốt cuối đoạn": 2,
               "chấm phẩy nối mệnh đề": 2, "hai chấm giải thích": 2, "khuyên kèm lời thoại": 2,
               # isgen không phạt hai mục dưới (văn người viết 0% vẫn có), chỉ để tham khảo
               "câu đều nhau": 0, "liệt kê bộ ba": 0,
               "từ nối lặp": 1, "mở đoạn lặp": 1, "gạch đầu dòng": 1, "in đậm": 1}


def risk_score(rep: Report, weights: dict | None = None) -> float:
    """Điểm rủi ro: tổng trọng số vấn đề trên 1000 chữ."""
    weights = weights or WEIGHTS
    score = sum(weights.get(k, 1) for _, k, _ in rep.issues)
    return score * 1000 / max(rep.words, 300)


def risk(rep: Report) -> str:
    weights = WEIGHTS
    score = risk_score(rep, weights)
    return "thấp" if score < 3 else ("vừa" if score < 7 else "cao")


def render(reports: list[Report]) -> str:
    out = ["# Báo cáo kiểm tra văn phong", "",
           "Kiểm tra theo luật, chạy trên máy. Mức rủi ro là ước lượng thô, không phải \"% AI\".", "",
           "| File | Số chữ | Vấn đề | Rủi ro | CV độ dài câu | Còn đánh dấu |", "|---|---|---|---|---|---|"]
    for r in reports:
        out.append(f"| {r.path.name} | {r.words} | {len(r.issues)} | {risk(r)} | "
                   f"{r.stats.get('cv_độ_dài', '-')} | {r.stats.get('đánh_dấu_còn_lại', 0)} |")
    out.append("")
    out.append("CV độ dài câu: càng thấp thì câu càng đều nhau. Văn người viết thường > 0,45.")
    for r in reports:
        out += ["", f"## {r.path.name}", "", "Thống kê: " + ", ".join(f"{k}={v}" for k, v in r.stats.items()), ""]
        if not r.issues:
            out.append("Không phát hiện vấn đề.")
            continue
        for line, kind, detail in sorted(r.issues, key=lambda x: (x[0], x[1])):
            where = f"dòng {line}" if line else "cả file"
            out.append(f"- [{kind}] {where}: {detail}")
    return "\n".join(out) + "\n"


def collect(args: list[str]) -> list[Path]:
    files: list[Path] = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            for f in sorted(p.iterdir()):
                if f.suffix.lower() in {".md", ".txt", ".docx"} and not SKIP_NAME.search(f.stem):
                    files.append(f)
        elif p.exists():
            files.append(p)
        else:
            print(f"Không tìm thấy: {a}", file=sys.stderr)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", help="ghi báo cáo ra file .md thay vì in ra màn hình")
    a = ap.parse_args()
    files = collect(a.paths)
    if not files:
        return 1
    text = render([check(f) for f in files])
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"Đã ghi {a.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
