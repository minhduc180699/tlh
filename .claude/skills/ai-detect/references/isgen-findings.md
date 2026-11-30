# isgen.ai chấm AI như thế nào (thử nghiệm ngày 27/11/2026)

Bài tiểu luận EPSY103 (HUTECH) bị trừ điểm theo tỷ lệ AI: 20–30% trừ 1 điểm, 30–50% trừ 2 điểm, 50–80% trừ 4 điểm, từ 80% có thể bị 0 điểm. Công cụ dùng để thử là isgen.ai.

## API

- `POST https://core.isgen.ai/v1/detect`, body `{"text": "...", "lang": "auto"|"vi", "plagiarismText": ""}`.
- Header bắt buộc `captcha-token` lấy từ Google reCAPTCHA (site key `6LdNR7YpAAAAAPOowLPd8SQ1XT95gFBsxwtkb39M`).
- Mỗi token chỉ dùng được một lần và hết hạn sau khoảng 2 phút. Token cũ trả về `401 {"error":"you must verify your captcha to access this resource"}`.
- Trình duyệt tự động (Chrome DevTools MCP) bị reCAPTCHA chấm điểm thấp nên cũng nhận 401. Bước bấm kiểm tra phải do người thật làm. Không tìm cách vượt captcha.
- Mỗi lần kiểm tra được tối đa 5.000 ký tự (bản miễn phí).

## Họ tự mô tả

- Dùng một nhóm mô hình ngôn ngữ lớn, huấn luyện trên hàng triệu mẫu văn của ChatGPT, Claude, Gemini, Deepseek, Llama và văn người viết.
- Chấm ở mức cả bài, đoạn, câu và cụm từ. Xét cả cú pháp lẫn ngữ nghĩa, kể cả "cách một mô hình AI sẽ sắp xếp chủ đề".
- Có nhắc perplexity (độ khó đoán của từ) và burstiness (độ thất thường của câu).
- Khi không chắc chắn thì nghiêng về kết luận "người viết".

## Kết quả thử

| Mẫu | Mô tả | % AI |
|---|---|---|
| V1 | Đặt vấn đề do Claude viết theo giọng "kể chuyện": mở bằng hình ảnh, câu ngắn đối xứng, "Thứ nhất/Thứ hai/Thứ ba" | 100% |
| P2 | Giọng sinh viên, câu dài vừa, vẫn còn câu đối lập "tưởng... nhưng thực tế", bộ ba "từ X, Y cho tới Z", câu chốt "Đó là lý do..." | 31% |
| P3 | Đoạn giáo trình PSY103 (in năm 2020, trước ChatGPT), dùng làm đối chứng người viết | 0% |
| P4 | Đặt vấn đề viết lại theo lối giáo trình | 0% |
| P5 | Đúng nội dung của P3 nhưng Claude diễn đạt lại theo giọng "mượt" | 34% |

Bốn câu đầu của P5 bị gắn cờ, chiếm 36,7% độ dài, khớp với con số 34%.

## Vòng 3: toàn bài viết theo lối giáo trình

| Đoạn (mẫu `r3-*` trong `samples/`) | Nội dung | % AI |
|---|---|---|
| 02 cơ sở lý luận, phần 1 và 2 | Lý thuyết, trích giáo trình, nghiên cứu viết kiểu "Khi cho trẻ... thì... (Tác giả, năm)" | 0% / 0% |
| 04 giai đoạn 6–12 tháng | Có mục biện pháp, câu khuyên dùng "có thể", "nên" nhưng không kèm lời thoại | 0% |
| 06 giai đoạn 3–6 tuổi | Mục biện pháp "Người lớn nên dùng câu hỏi mở thay cho...", chuỗi câu hỏi mẫu trong ngoặc kép | 12% |
| 03 giai đoạn 0–6 tháng | Mục biện pháp "người lớn nên đáp lại...", "Cha mẹ cần..." | 16% |
| 07 giải pháp | Mở đầu "Hiện nay ở nhiều gia đình...", "Một phân tích tổng hợp 42 nghiên cứu cho thấy... càng... càng..., riêng trường hợp..." | 17% |
| 05 giai đoạn 1–3 tuổi | Mục biện pháp "nên hỏi... thay cho..., để trẻ có cơ hội...", câu khuyến nghị của WHO, câu liệt kê dấu hiệu | 20% |
| 08 kết luận và đề xuất | Toàn đoạn khuyên bảo và khái quát ("đều cho thấy", "người viết đề xuất", "nên", "cần") | 49% |

Tính theo độ dài thì cả bài khoảng 12%. Văn phong giáo trình đã đủ cho phần lý thuyết, nhưng **chưa đủ cho phần khuyên bảo và đề xuất**.

## Kết luận

1. **Chấm văn phong, không chấm nội dung.** P3 và P5 cùng nội dung: 0% so với 34%.
2. **% AI xấp xỉ tỷ lệ độ dài của các câu bị gắn cờ.** Vì vậy chỉ cần sửa đúng những câu bị tô màu. Sửa chỗ khác không làm điểm giảm.
3. **Tool bắt kiểu tiếng Việt "báo chí hiện đại, trau chuốt".** Xem `rewrite-rules.md`.
4. **Tool không bắt văn giáo trình truyền thống.** Đặc điểm của lối này: lặp danh từ, "người ta", từ nối kiểu cũ, liệt kê bằng dấu chấm phẩy, đi thẳng vào sự kiện.
5. **Kiểu bài "mẹo nuôi dạy con" bị bắt, kể cả khi đã viết theo lối giáo trình.** Câu có chủ ngữ người lớn/cha mẹ/giáo viên + "nên/cần" và kèm ví dụ lời thoại trong ngoặc kép; cấu trúc "dùng A thay cho B", "để trẻ có cơ hội...". Câu "nên" không kèm lời thoại (file 04) thì không bị bắt. Giáo trình viết phần ứng dụng theo kiểu "Nhờ [cơ chế] mà người ta có thể...", "Làm nhiều lần như vậy, về sau..." (mục 2.4 giáo trình PSY103).
6. **Câu tóm tắt nghiên cứu theo kiểu dịch từ tiếng Anh bị bắt:** "Một phân tích tổng hợp N nghiên cứu cho thấy...", "càng... càng...", "riêng trường hợp...", "khuyến nghị". Nghiên cứu viết theo kiểu "Khi cho trẻ... thì... (Tác giả, năm)" hoặc "Theo Tác giả (năm), ..." thì không bị bắt (file 02).
7. **Kết luận và đề xuất là phần dễ bị bắt nhất** (49%) vì toàn câu khái quát và khuyên bảo. Viết kết luận như mục TÓM TẮT cuối chương giáo trình: nhắc lại nội dung bằng câu khẳng định. Viết đề xuất dạng mô tả việc làm ("Gia đình dành... ", "Giáo viên ghi nhận..."), hạn chế "nên".
8. **Độ đều của câu và kiểu liệt kê bộ ba không phải là thứ tool phạt.** P3 (0%) có câu dài đều và có bộ ba. Trong `check_style.py`, hai mục này để trọng số 0, chỉ mang tính tham khảo.

## Hạn chế

- Mới có 12 mẫu (`references/samples/labels.json`), tất cả cùng một chủ đề, cùng một bài. `calibrate.py` đạt Spearman 0,96 trên chính 12 mẫu này, nên có nguy cơ khớp quá sát (overfit).
- Chưa thấy được điểm của từng câu dạng JSON (người dùng chỉ báo % và đoạn bị tô màu).
- isgen có thể cập nhật mô hình bất cứ lúc nào. Mỗi lần có kết quả mới, ghi thêm vào bảng trên.
