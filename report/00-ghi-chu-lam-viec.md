# Ghi chú làm việc (không nộp)

Đề tài (chủ đề số 4, học phần EPSY103): Phân tích sự phát triển ngôn ngữ ở trẻ em qua các giai đoạn từ sơ sinh đến 6 tuổi. Giải thích tầm quan trọng của mỗi giai đoạn và phương pháp hỗ trợ.

Tên đề tài gợi ý (giống cách đặt trong ví dụ của hướng dẫn): *Cơ sở sinh lý thần kinh của sự phát triển ngôn ngữ ở trẻ từ sơ sinh đến 6 tuổi và biện pháp hỗ trợ.*

## Yêu cầu của học phần (từ file hướng dẫn)

- Cấu trúc: Đặt vấn đề – Nội dung chính (cơ sở lý luận và ứng dụng, giải pháp) – Kết luận và đề xuất – Tài liệu tham khảo.
- Times New Roman 13, giãn dòng 1,5, **dưới 15 trang** tính từ phần nội dung chính.
- Trích dẫn APA 7, ví dụ (Nguyễn Văn A, 2026).
- Điểm: nội dung 70% (chính xác, thực tiễn), trình bày 20%, đề xuất 10%, trừ điểm AI (từ 20% AI trở lên là bị trừ).

## Các file

| File | Phần |
|---|---|
| 01-dat-van-de.md | I. Đặt vấn đề (isgen: 0%) |
| 02-co-so-ly-luan.md | II. 2.1 Cơ sở lý luận (2.1.1–2.1.4) |
| 03-giai-doan-0-6-thang.md | 2.2 (mở đầu, Bảng 2.1) + 2.2.1 |
| 04-giai-doan-6-12-thang.md | 2.2.2 |
| 05-giai-doan-1-3-tuoi.md | 2.2.3 |
| 06-giai-doan-3-6-tuoi.md | 2.2.4 |
| 07-giai-phap-ho-tro.md | 2.3 Vấn đề thực tế và giải pháp |
| 08-ket-luan-de-xuat.md | III. Kết luận và đề xuất |
| 09-tai-lieu-tham-khao.md | Tài liệu tham khảo (35 mục) |

Mỗi giai đoạn có 5 ý a) Đặc điểm, b) Cơ sở sinh lý, c) Tầm quan trọng, d) Biện pháp hỗ trợ, e) Dấu hiệu cần lưu ý.

Ngân sách trang: ước tính khoảng 470 chữ/trang (TNR 13, giãn dòng 1,5). Phần nội dung chính (02–08) hiện có khoảng 6.120 chữ cộng một bảng, tức khoảng 13 trang. **Phase 2 chỉ nên thêm tối đa khoảng 500 chữ.** Muốn thêm nhiều hơn thì phải cắt chỗ khác.

**Văn phong bắt buộc (do bị trừ điểm AI):** viết theo lối giáo trình, xem `~/.claude/skills/ai-detect/references/rewrite-rules.md`. Cụ thể: lặp danh từ, dùng "Chứng minh cho nhận định này là", "Bên cạnh đó", "Vì vậy"; không dùng dấu chấm phẩy nối hai vế câu, không dùng dấu hai chấm rồi giải thích, không dùng câu đối lập "tưởng... nhưng". Bản cũ (v1) lưu ở `_ban-nhap/v1/`.

## Dàn ý là bản gốc

[dan-y.md](dan-y.md) là bản gốc của cấu trúc bài. Bạn sửa dàn ý trước, Claude sửa nội dung theo dàn ý. Quy trình như sau:

1. Bạn sửa `dan-y.md` rồi báo "cập nhật nội dung theo dàn ý".
2. Claude chạy `diff _ban-nhap/dan-y.dong-bo.md dan-y.md` để xem bạn đã thay đổi gì.
3. Claude sửa các file 01–09 cho khớp:
   - ý mới thì viết thêm
   - ý bị xóa thì bỏ đi
   - đổi thứ tự hoặc đổi tên mục thì chuyển đoạn, đánh lại số mục
   - trích dẫn mới hoặc bị bỏ thì cập nhật file 09
4. Đoạn mới viết theo lối giáo trình. Claude chạy `check_style.py`, kiểm tra ngân sách trang, rồi chia đoạn mới vào `_isgen/` để bạn kiểm tra.
5. Claude chép `dan-y.md` thành `_ban-nhap/dan-y.dong-bo.md` làm mốc cho lần sau, và báo lại những gì đã sửa.

Nếu một ý trong dàn ý chưa đủ rõ để viết, chẳng hạn ý mới không có nguồn hoặc mâu thuẫn với giáo trình, Claude hỏi lại trước khi viết.

## Quy ước đánh dấu

- `[BỔ SUNG: ...]`: chỗ cần kiến thức hoặc trải nghiệm của bạn. Viết bằng giọng của bạn, câu thô cũng được.
- `[KIỂM TRA: ...]`: số liệu hoặc diễn giải cần bạn đối chiếu. Xong thì xóa dấu.
- Khi nộp không được còn dấu nào. Script kiểm tra có đếm số dấu còn lại.

## Phase 2: việc của bạn

1. Đọc từng file, sửa chỗ sai hoặc khác với cách giảng viên dạy.
2. Điền các chỗ `[BỔ SUNG]`. Thứ tự nên ưu tiên:
   1. Đặc thù tiếng Việt (05).
   2. Ví dụ trẻ thật (03, 04, 05).
   3. Đề xuất của sinh viên (08).
   4. Số liệu Việt Nam (01).
3. Xử lý các chỗ `[KIỂM TRA]`.
4. Thêm kiến thức chuyên sâu mà bạn biết. Ghi chú ngắn ở cuối file này, để sang phase 3 tôi biết đoạn nào là của bạn và không viết đè lên.
5. Số trang giáo trình được lấy từ bản OCR (`md/PSY103...md`). Nếu có thời gian, bạn lật sách giấy kiểm tra lại vài chỗ.

## Phase 3: văn phong và kiểm tra AI

1. Tôi rà lượt 1 theo các quy tắc văn phong.
2. Chạy script trên máy:
   `python3 tools/check_style.py report/ --out report/_kiem-tra-van-phong.md`
3. Kiểm tra bằng công cụ online (GPTZero, QuillBot, ZeroGPT). Tôi sẽ hỏi bạn trước mỗi lần gửi bài lên các trang này.
4. Bạn viết lại những đoạn bị nhiều công cụ cùng gắn cờ.
5. Chạy lại bước 2 và 3, rồi ghi điểm trước và sau sửa.
6. Ghép các file thành một file Word đúng định dạng: Times New Roman 13, giãn dòng 1,5.

## Ghi chú của bạn ở phase 2

(ghi ở đây)
