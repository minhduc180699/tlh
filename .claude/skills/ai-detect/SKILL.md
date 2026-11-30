---
name: ai-detect
description: Kiểm tra và giảm tỷ lệ "AI" của bài viết tiếng Việt (tiểu luận, báo cáo, bài tập) trước khi nộp. Quét văn phong trên máy bằng script, viết lại đúng những câu mang dấu hiệu AI theo lối giáo trình tiếng Việt (đã kiểm chứng trên isgen.ai), chia bài thành các đoạn tối đa 5.000 ký tự để kiểm tra trên isgen.ai, rồi ghi kết quả và sửa tiếp đến khi dưới ngưỡng. Dùng khi user gọi /ai-detect, hoặc nói "check AI", "kiểm tra AI", "bị báo AI x%", "isgen", "giảm % AI", "sửa văn phong cho khỏi bị AI", "bài bị trừ điểm AI", kể cả khi chỉ dán một đoạn văn và hỏi có bị phát hiện là AI không.
argument-hint: "<file | thư mục | đoạn văn> [--check-only]"
---

# ai-detect

Bài tiểu luận có thể bị trừ điểm theo tỷ lệ AI mà công cụ phát hiện. Ví dụ học phần EPSY103 của HUTECH: 20–30% trừ 1 điểm, 30–50% trừ 2 điểm, 50–80% trừ 4 điểm, từ 80% có thể bị 0 điểm. Skill này giúp đưa tỷ lệ đó xuống dưới 20% mà không đổi nội dung bài.

Trước khi sửa, đọc `references/isgen-findings.md` (isgen chấm thế nào và kết quả các lần thử) và `references/rewrite-rules.md` (bảng thay thế cùng ví dụ trước và sau). Tóm tắt: isgen chấm **văn phong** chứ không chấm nội dung, chấm **theo từng câu**, và % AI xấp xỉ tỷ lệ độ dài của các câu bị gắn cờ. Kiểu tiếng Việt "báo chí hiện đại, trau chuốt" (dấu chấm phẩy nối mệnh đề, hai chấm rồi giải thích, câu đối lập, "Ngày nay, giới nghiên cứu...") bị bắt. Lối giáo trình truyền thống (lặp danh từ, "người ta", "Chứng minh cho nhận định này là", "Xuất phát từ những lý do trên") thì không.

## Argument

| Argument | Việc làm |
|---|---|
| file `.md`, `.txt`, `.docx` hoặc thư mục | Quét, viết lại, chia đoạn để kiểm tra |
| đoạn văn dán vào chat | Lưu vào scratchpad rồi xử lý như một file |
| `--check-only` | Chỉ quét và báo cáo, không sửa |

## Quy trình

### 1. Quét trên máy

```bash
python3 ~/.claude/skills/ai-detect/scripts/check_style.py <file|thư mục> --out <thư mục>/_kiem-tra-van-phong.md
```

Script bỏ qua các file tên có `tai-lieu-tham-khao`, `ghi-chu`, `dan-y`, `readme` hoặc bắt đầu bằng `_`. Mức "cao" hoặc "vừa" nghĩa là nên viết lại. Các mục "câu đều nhau" và "liệt kê bộ ba" chỉ để tham khảo, isgen không phạt chúng. Script chỉ là bộ lọc sơ bộ, được hiệu chỉnh trên bộ mẫu trong `references/samples/` (12 mẫu, Spearman 0,96 với isgen). Kết quả cuối cùng phải lấy từ isgen.

### 2. Viết lại

Dùng `references/rewrite-rules.md`, chỉ sửa câu mang dấu hiệu AI, giữ nguyên:
- ý, số liệu, trích dẫn (Tác giả, năm, trang)
- tiêu đề, bảng biểu
- các dấu `[BỔ SUNG]` và `[KIỂM TRA]`

Lý do: người chấm đọc nội dung, còn isgen chỉ đọc văn phong. Đổi nội dung để lấy điểm AI là thiệt cả hai đầu.

Không viết lại đoạn người dùng tự viết. Đoạn đó thường được ghi chú trong file ghi chú làm việc, hoặc người dùng đã nói rõ. Đó là giọng thật của họ và cũng là phần chứng minh họ tự làm bài. Nếu đoạn đó bị gắn cờ, chỉ ra câu nào và gợi ý hướng sửa để họ tự sửa.

Sau khi viết lại, chạy lại bước 1 để chắc rằng không sinh thêm dấu hiệu mới.

### 3. Chia đoạn để kiểm tra trên isgen

```bash
python3 ~/.claude/skills/ai-detect/scripts/chunk_for_isgen.py <file|thư mục> --out <thư mục>/_isgen
```

Script bỏ đánh dấu, bảng và ký hiệu markdown, rồi cắt thành các file `.txt` tối đa 4.800 ký tự.

### 4. Kiểm tra thật trên isgen.ai

isgen dùng reCAPTCHA. Token chỉ dùng được một lần, sống khoảng 2 phút, và trình duyệt tự động bị chặn (lỗi 401). Đừng cố vượt captcha. Bước bấm kiểm tra cần người thật, nên nói rõ điều đó với người dùng thay vì thử đi thử lại.

Có hai cách lấy kết quả:
- **Người dùng tự dán từng file `.txt` lên https://isgen.ai** và báo lại % AI cùng những câu bị tô màu. Câu bị tô màu quan trọng hơn con số, vì chỉ cần sửa đúng những câu đó.
- **Người dùng gửi lệnh curl có `captcha-token` vừa lấy:** chạy ngay một lần cho một đoạn. Sau đó token hết hạn.

Gửi bài lên dịch vụ bên ngoài nghĩa là đưa nội dung cho bên thứ ba. Nếu người dùng chưa đồng ý trong cuộc trò chuyện này, hỏi trước.

### 5. Ghi kết quả và lặp lại

Ghi mỗi lần kiểm tra vào `<thư mục>/_isgen/README.md` (tạo nếu chưa có):

| Đoạn | Lần | % AI | Câu bị tô màu | Đã sửa gì |
|---|---|---|---|---|

Sửa đúng những câu bị tô màu theo bước 2, chia đoạn lại (bước 3), rồi nhờ người dùng kiểm tra lại. Dừng khi mọi đoạn dưới 20%, hoặc khi một câu đã sửa hai lần vẫn bị gắn cờ. Lúc đó, đề nghị người dùng tự viết lại câu ấy bằng giọng của mình.

% AI của cả bài xấp xỉ trung bình % các đoạn, có trọng số theo số ký tự. Báo con số này cho người dùng, vì người chấm kiểm tra cả bài.

### 5b. Huấn luyện lại skill sau mỗi lần có kết quả isgen

Mỗi kết quả isgen là dữ liệu quý, nên lưu lại trước khi sửa bài:

1. Chép đoạn đã kiểm tra (đúng bản đã dán lên isgen) vào `references/samples/` với tên `r<vòng>-<tên>.txt`.
2. Thêm vào `references/samples/labels.json`: `{"isgen": %, "kind": "...", "flagged": ["câu bị tô màu", ...]}`.
3. Chạy `python3 ~/.claude/skills/ai-detect/scripts/calibrate.py`. Script in hệ số Spearman giữa điểm của bộ quét và % isgen, và cho biết với mỗi mẫu có câu bị tô màu thì bộ quét đã báo đúng chỗ hay "CHƯA BẮT ĐÚNG".
4. Nếu có mẫu "CHƯA BẮT ĐÚNG" hoặc Spearman giảm: đọc các câu bị tô màu, tìm điểm chung, thêm luật vào `BANNED` hoặc thêm một luật theo câu trong `check_style.py`, rồi chạy lại `calibrate.py`. Mỗi luật mới phải không làm các mẫu 0% bị chấm điểm, vì báo nhầm sẽ khiến viết lại những câu vốn không có vấn đề.
5. Ghi quy luật mới vào `references/isgen-findings.md` và cách sửa vào `references/rewrite-rules.md`.

### 6. Báo cáo

Ngắn gọn, gồm:
- bảng % AI trước và sau của từng đoạn
- những câu đã sửa (một vài ví dụ trước và sau)
- những đoạn còn chờ người dùng kiểm tra trên isgen
- những đoạn người dùng cần tự viết lại

Không hứa trước "0% AI". Công cụ phát hiện cho kết quả không ổn định và có thể cập nhật bất cứ lúc nào. Nhắc người dùng giữ lại bản nháp và ghi chú quá trình làm bài, phòng khi bị yêu cầu giải trình.

## Lưu ý

- Chỉ áp dụng cho tiếng Việt. Các quy tắc thay thế được rút ra từ văn học thuật tiếng Việt.
- Các công cụ khác (GPTZero, ZeroGPT, Turnitin) có thể chấm khác isgen. Nếu trường dùng công cụ khác, thử bằng công cụ đó và ghi kết quả vào `references/isgen-findings.md` dưới một mục riêng.
