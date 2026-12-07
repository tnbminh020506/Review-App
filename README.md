# Ôn tập HUST

Chạy trong thư mục `review-app` bằng Python 3.11 trở lên có SQLite 3.35 trở lên. Ứng dụng dùng thư viện chuẩn và tạo cơ sở dữ liệu `data/review.sqlite3` ở lần chạy đầu.

```powershell
python server.py
```

Mở [trang ôn tập](http://127.0.0.1:8765/) và nhập username để bắt đầu.

## Triển khai trên Vercel

1. Kết nối dự án Vercel với repo GitHub và chọn nhánh `main` cho Production. Thư mục gốc của dự án là nơi chứa `pyproject.toml`.
2. Kết nối Neon PostgreSQL qua [Vercel Marketplace](https://neon.com/docs/guides/vercel-managed-integration). Bật biến `DATABASE_URL` cho môi trường Production. Nếu dùng một PostgreSQL sẵn có, thêm chuỗi kết nối vào cùng biến trong Vercel.
3. Deploy sau khi `DATABASE_URL` có hiệu lực. Vercel tải `app:app` và gọi Python khi có yêu cầu. Ứng dụng tạo bảng khi nhận yêu cầu đầu tiên.

Bài làm tạo trên Vercel được lưu trong PostgreSQL và có thể mở lại sau khi deploy phiên bản mới. Mỗi môi trường có lịch sử theo cơ sở dữ liệu mà `DATABASE_URL` trỏ tới. Tệp SQLite cục bộ tiếp tục được dùng khi chạy `python server.py`.

## Đăng nhập bằng username

Username có từ 2 đến 40 ký tự hiển thị. Ứng dụng tự tạo tài khoản khi nhập tên mới. Lần sau nhập lại cùng tên để mở bài đã lưu. Chữ hoa và chữ thường được tính như nhau.

Bất kỳ ai biết username đều có thể mở bài đã lưu của tên đó.

Trên Vercel, ứng dụng dùng tên miền của yêu cầu làm nguồn HTTPS. Khi tự chạy `server.py` sau proxy HTTPS, đặt `REVIEW_PUBLIC_ORIGIN` thành địa chỉ HTTPS của ứng dụng để cookie có thuộc tính `Secure` và kiểm tra đúng nguồn yêu cầu. Máy chủ đi kèm lắng nghe trên loopback.

## Thêm môn học

Thêm thư mục `review-app/subjects/<mã môn>`, tạo `subject.json` có các trường `id`, `title`, `bank`, `essays` và trường tùy chọn `answers`. Các đường dẫn tính từ thư mục chứa tệp cấu hình. Khởi động lại ứng dụng sau khi sửa dữ liệu.

- Ngân hàng trắc nghiệm khai báo `subjectId`, `chapters` và `questions`. Cấu trúc `exams[].questions` của IntroML cũng được hỗ trợ. Mỗi câu có `id` ổn định, `subjectId`, `chapterId`, `prompt`, `type` và `options` gồm các cặp `id` và `text`. Các loại được chấm là `single_choice`, `multiple_choice` và `true_false`. Câu có `isComplete: false` được lưu trong nguồn để đối chiếu.
- Tệp đáp án khai báo `subjectId`, `version`, `label` và `answers`. Mỗi khóa trong `answers` là mã câu và giá trị là danh sách mã phương án đúng. Có thể thêm `excluded` để ghi lý do chưa chấm một câu.
- Tệp tự luận khai báo `subjectId` và `questions`. Mỗi câu cần `id` và `prompt`. Có thể thêm `title`, `chapterId` và `tables` gồm `columns` và `rows`. Giao diện giữ thứ tự mảng `questions`.

Đề ngẫu nhiên lấy đúng 20 câu có đáp án của môn. Câu nhiều lựa chọn đạt một điểm khi tập phương án trùng khớp hoàn toàn. Bài luyện theo chương có thể chứa câu chưa có đáp án và mẫu số chỉ tính câu chấm được. Bản nháp và bài đã nộp được lưu theo tài khoản. Mỗi lượt giữ bản sao câu hỏi và phiên bản đáp án đã dùng.
