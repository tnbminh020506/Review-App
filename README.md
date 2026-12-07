# Ôn tập HUST

Chạy trong thư mục `review-app` bằng Python 3.11 trở lên có SQLite 3.35 trở lên. Ứng dụng dùng thư viện chuẩn và tạo cơ sở dữ liệu `data/review.sqlite3` ở lần chạy đầu.

```powershell
python server.py
```

Mở [trang ôn tập](http://127.0.0.1:8765/) và nhập username để bắt đầu.

## Đăng nhập bằng username

Username có từ 2 đến 40 ký tự hiển thị. Ứng dụng tự tạo tài khoản khi nhập tên mới. Lần sau nhập lại cùng tên để mở bài đã lưu. Chữ hoa và chữ thường được tính như nhau.

Bất kỳ ai biết username đều có thể mở bài đã lưu của tên đó.

Khi triển khai qua proxy HTTPS, đặt `REVIEW_PUBLIC_ORIGIN` thành địa chỉ HTTPS của ứng dụng để cookie có thuộc tính `Secure` và kiểm tra đúng nguồn yêu cầu. Máy chủ đi kèm lắng nghe trên loopback.

## Thêm môn học

Thêm thư mục `review-app/subjects/<mã môn>`, tạo `subject.json` có các trường `id`, `title`, `bank`, `essays` và trường tùy chọn `answers`. Các đường dẫn tính từ thư mục chứa tệp cấu hình. Khởi động lại ứng dụng sau khi sửa dữ liệu.

- Ngân hàng trắc nghiệm khai báo `subjectId`, `chapters` và `questions`. Cấu trúc `exams[].questions` của IntroML cũng được hỗ trợ. Mỗi câu có `id` ổn định, `subjectId`, `chapterId`, `prompt`, `type` và `options` gồm các cặp `id` và `text`. Các loại được chấm là `single_choice`, `multiple_choice` và `true_false`. Câu có `isComplete: false` được lưu trong nguồn để đối chiếu.
- Tệp đáp án khai báo `subjectId`, `version`, `label` và `answers`. Mỗi khóa trong `answers` là mã câu và giá trị là danh sách mã phương án đúng. Có thể thêm `excluded` để ghi lý do chưa chấm một câu.
- Tệp tự luận khai báo `subjectId` và `questions`. Mỗi câu cần `id` và `prompt`. Có thể thêm `title`, `chapterId` và `tables` gồm `columns` và `rows`. Giao diện giữ thứ tự mảng `questions`.

Đề ngẫu nhiên lấy đúng 20 câu có đáp án của môn. Câu nhiều lựa chọn đạt một điểm khi tập phương án trùng khớp hoàn toàn. Bài luyện theo chương có thể chứa câu chưa có đáp án và mẫu số chỉ tính câu chấm được. Bản nháp và bài đã nộp được lưu theo tài khoản. Mỗi lượt giữ bản sao câu hỏi và phiên bản đáp án đã dùng.
