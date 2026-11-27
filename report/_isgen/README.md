# Thử nghiệm tìm hiểu cách isgen.ai chấm AI

## Vì sao cần bạn làm bước này

API `core.isgen.ai/v1/detect` đòi `captcha-token` lấy từ Google reCAPTCHA (site key `6LdNR7YpAAAAAPOowLPd8SQ1XT95gFBsxwtkb39M`). Mỗi token chỉ dùng được một lần và hết hạn sau khoảng 2 phút. Trình duyệt tự động bị reCAPTCHA chấm điểm thấp nên API trả về `401 you must verify your captcha`. Claude không vượt captcha, nên bước bấm kiểm tra cần một người thật.

## Cách lấy kết quả (khoảng 1 phút cho mỗi đoạn)

1. Mở https://isgen.ai bằng Chrome của bạn, nhấn F12 rồi chọn tab **Network**, gõ `detect` vào ô lọc.
2. Dán nội dung file `P1.txt` vào ô văn bản, bấm **Detect AI Content**.
3. Trong tab Network, bấm vào request `detect`, chọn tab **Response**, copy toàn bộ rồi lưu thành `report/_isgen/P1.json`.
4. Làm lại tương tự với `P2.txt` và `P3.txt`.

Nếu thấy bước 3 phiền, bạn chỉ cần ghi lại % AI của mỗi đoạn và chụp màn hình phần câu bị tô màu, lưu vào thư mục này.

## Ba đoạn thử

| File | Nội dung | Mục đích |
|---|---|---|
| P1.txt | Đặt vấn đề bản 2, giọng "kể chuyện", nhiều câu ngắn | Xem bản cũ bị chấm thế nào |
| P2.txt | Đặt vấn đề bản 3, giọng sinh viên, câu dài vừa, ít tu từ | Xem cách viết mới có làm giảm điểm không |
| P3.txt | Đoạn trong giáo trình PSY103 (in năm 2020, trước khi có ChatGPT) | Đối chứng: văn người viết dạng học thuật tiếng Việt bị chấm bao nhiêu % |

Riêng P3 cho biết tool có hay chấm nhầm văn học thuật tiếng Việt thành AI hay không. Nếu P3 cũng bị chấm cao, thì nguyên nhân nằm ở văn phong học thuật chứ không phải do "giọng AI", và cách sửa sẽ khác.

## Kết quả

| File | % AI | Ghi chú |
|---|---|---|
| (bản đầu, curl của bạn) | 100% | Giọng "kể chuyện", mở bằng hình ảnh, "Thứ nhất/Thứ hai/Thứ ba" |
| P1.txt | chưa thử | |
| P4.txt | **0%** | Lối giáo trình |
| P5.txt | 34% | Nội dung P3, giọng Claude; 4 câu đầu bị gắn cờ (36,7% độ dài, khớp với 34%) |
| P2.txt | 31% | Giọng sinh viên, nhưng còn câu đối lập kiểu "tưởng... nhưng thực tế", bộ ba "từ X, Y cho tới Z", câu kết "Đó là lý do..." |
| P3.txt | 0% | Văn giáo trình (đối chứng người viết) |

## Vòng 2

| File | Nội dung | Câu hỏi cần trả lời |
|---|---|---|
| P4.txt | Đặt vấn đề viết theo lối giáo trình: lặp danh từ, từ nối kiểu cũ, liệt kê bằng dấu chấm phẩy, không có câu tu từ hay đối lập | Bắt chước văn phong của P3 thì có xuống dưới 20% không? |
| P5.txt | Đúng nội dung của P3 nhưng do Claude diễn đạt lại theo giọng "mượt" thường ngày | Cùng nội dung, chỉ đổi văn phong, điểm có tăng vọt không? Nếu có, tool đang bắt văn phong chứ không bắt nội dung |

## Kết luận: isgen chấm AI như thế nào

1. **Chấm theo văn phong, không theo nội dung.** Cùng một nội dung, bản giáo trình (P3) được 0%, bản Claude diễn đạt lại (P5) bị 34%.
2. **Chấm theo từng câu hoặc cụm câu, rồi lấy tỷ lệ.** % AI xấp xỉ tỷ lệ độ dài của các câu bị gắn cờ trên toàn bài (P5: 36,7% độ dài bị gắn cờ, tool báo 34%). Vì vậy phải sửa đúng những câu bị tô màu. Sửa chỗ khác không làm điểm giảm.
3. **Văn tiếng Việt "kiểu báo chí hiện đại, mượt" bị bắt.** Đây là kiểu câu mà các mô hình AI hay viết khi dùng tiếng Việt. Những câu bị gắn cờ trong P5 có:
   - Mở đầu kiểu "Ngày nay, giới nghiên cứu nhìn nhận..."
   - Dấu chấm phẩy nối hai mệnh đề ("không có sẵn từ lúc sinh ra; trẻ chỉ có được nó nhờ...")
   - Dấu hai chấm rồi giải thích ("...được bầy sói nuôi lớn: các em hoàn toàn...")
   - Cặp nhấn nhịp "hoàn toàn không..., cũng chẳng..."
   - Từ ngữ bóng bẩy: "bằng chứng rõ nhất đến từ", "làm nền cho", "đầu đời"
   - Các bản trước còn có câu đối lập "tưởng... nhưng thực tế", mở bằng hình ảnh, liệt kê "Thứ nhất/Thứ hai/Thứ ba", câu chốt "Đó là lý do..."
4. **Văn kiểu giáo trình tiếng Việt truyền thống không bị bắt (P3, P4 đều 0%).** Đặc điểm của lối viết này:
   - Lặp nguyên danh từ, không thay bằng từ đồng nghĩa.
   - Dùng "người ta", "các nhà nghiên cứu cho rằng".
   - Từ nối quen thuộc: "Chứng minh cho nhận định này là", "Bên cạnh đó", "Xuất phát từ những lý do trên", "Vì vậy".
   - Liệt kê mục tiêu bằng dấu chấm phẩy trong một câu dài.
   - Câu dài nối bằng dấu phẩy, đi thẳng vào sự kiện, không bình luận.

## Vòng 3: toàn bài viết lại theo lối giáo trình (27/11/2026)

Bản cũ (v1) lưu ở `report/_ban-nhap/v1/`. Mỗi file `.txt` dưới đây dán nguyên vào isgen.ai.

| Đoạn | Ký tự | Lần | % AI | Câu bị tô màu | Đã sửa gì |
|---|---|---|---|---|---|
| 01-dat-van-de.txt | 2258 | 1 | 0% | – | Giống hệt P4, không cần thử lại |
| 02-co-so-ly-luan-p1.txt | 4161 | 1 | 0% | xem isgen-findings.md của skill | chưa sửa |
| 02-co-so-ly-luan-p2.txt | 2591 | 1 | 0% | xem isgen-findings.md của skill | chưa sửa |
| 03-giai-doan-0-6-thang.txt | 3497 | 1 | 16% | xem isgen-findings.md của skill | chưa sửa |
| 04-giai-doan-6-12-thang.txt | 3669 | 1 | 0% | xem isgen-findings.md của skill | chưa sửa |
| 05-giai-doan-1-3-tuoi.txt | 4595 | 1 | 20% | xem isgen-findings.md của skill | chưa sửa |
| 06-giai-doan-3-6-tuoi.txt | 4042 | 1 | 12% | xem isgen-findings.md của skill | chưa sửa |
| 07-giai-phap-ho-tro.txt | 3224 | 1 | 17% | xem isgen-findings.md của skill | chưa sửa |
| 08-ket-luan-de-xuat.txt | 2338 | 1 | 49% | xem isgen-findings.md của skill | chưa sửa |

Kết quả vòng 3 lấy từ `~/.claude/skills/ai-detect/references/isgen-findings.md`. Cả bài khoảng 12%. Bị gắn cờ chủ yếu ở các đoạn khuyên bảo ("người lớn nên..." kèm lời thoại mẫu) và ở phần kết luận, đề xuất.

### Kết quả vòng 3

| Đoạn | % AI | Câu bị tô màu |
|---|---|---|
| 02 p1 / p2 | 0% / 0% | – |
| 03 | 16% | (không gửi), nhiều khả năng ở mục biện pháp |
| 04 | 0% | – |
| 05 | 20% | Mục d) biện pháp + đầu mục e) |
| 06 | 12% | Mục d) biện pháp |
| 07 | 17% | Tiêu đề 2.3, 2.3.1 và đoạn đầu (tóm tắt nghiên cứu về màn hình) |
| 08 | 49% | (không gửi) |

Cả bài khoảng 12% (tính theo số ký tự). Bản trước khi sửa vòng 4 lưu ở `_ban-nhap/v2/`.

## Vòng 4: sửa đoạn khuyên bảo, tóm tắt nghiên cứu, kết luận (27/11/2026)

Đã sửa: 03 mục d); 05 mục d) và e); 06 mục d); 07 tiêu đề 2.3.1, 2.3.2 và đoạn đầu 2.3.1; 08 toàn bộ. Không sửa: 01, 02, 04 (đều 0%).

| Đoạn cần thử lại | % AI | Câu bị tô màu |
|---|---|---|
| 03-giai-doan-0-6-thang.txt | | |
| 05-giai-doan-1-3-tuoi.txt | | |
| 06-giai-doan-3-6-tuoi.txt | | |
| 07-giai-phap-ho-tro.txt | | |
| 08-ket-luan-de-xuat.txt | | |
