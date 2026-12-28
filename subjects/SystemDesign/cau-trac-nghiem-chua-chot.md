# System Design — 6 câu trắc nghiệm chưa chốt

Dùng mã câu để tra trong `trac-nghiem.json`. Các sơ đồ Mermaid giữ lại phần nhìn được trong hình. Chữ hoặc ký hiệu bị mất được ghi bên dưới từng sơ đồ.

## Câu thiếu dữ kiện

### `tn-03-cu-i-k-20211-31` — Câu 31 bị mờ

JSON không có nội dung đề hay các phương án có thể đọc được. Phần còn thấy trong hình là hai ô, một đường nối và hai nét có đầu mũi tên hướng sang phải. Tên trong các ô và chữ cạnh mũi tên bị mờ.

```mermaid
flowchart LR
    leftBox["Ô bên trái"] --- rightBox["Ô bên phải"]
    leftBox --> rightBox
    leftBox --> rightBox
```

**Cần bổ sung** phần câu hỏi, các lựa chọn và nhãn trong hình.

### `tn-06-kip-3-l-t-1-9e7625` — Quan hệ giữa hai ca sử dụng

Đối với sơ đồ ca sử dụng sau, phát biểu nào là đúng? (Chọn một đáp án)

```mermaid
flowchart LR
    useA(["A"]) -.-> useB(["B"])
```

Hình trong app còn thấy mũi tên nét đứt từ A sang B. Phần nhãn trên mũi tên bị cắt.

- **A.** B sử dụng A, bắt buộc
- **B.** B sử dụng A, không bắt buộc
- **C.** A sử dụng B, bắt buộc
- **D.** A sử dụng B, không bắt buộc

**Bài làm của tôi** …

### `tn-09-kip-5-8` — Bánh xe và xe máy

Trong bối cảnh hệ thống giả lập thế giới thực, em hãy thực hiện các lựa chọn để hoàn thiện sơ đồ lớp biểu diễn quan hệ: Bánh xe hợp thành Xe máy với ràng buộc: Mỗi chiếc Xe máy có đúng 2 Bánh xe. (Chọn nhiều đáp án)

- **A.** Vị trí X - Bánh Xe, vị trí Y - Xe Máy.
- **B.** Vị trí X - Xe Máy, vị trí Y - Bánh Xe.
- **C.** Vị trí Z - 2.
- **D.** Vị trí Z - bỏ trống, điền 2 ở phía đầu kim cương.

Hình chứa các vị trí X, Y, Z bị thiếu trong app. Bạn vẫn có thể tự vẽ quan hệ và ghi bội số, rồi đối chiếu phương án khi có hình.

**Bài làm của tôi** …

## Câu cần làm rõ đề hoặc phương án

### `tn-12-m-1-34` — Association giữa các lớp

Mối quan hệ “Association” giữa các lớp mô tả điều gì? (Chọn một đáp án)

- **A.** Một lớp kế thừa lớp khác
- **B.** Một lớp lưu trữ dữ liệu cho lớp khác
- **C.** Một lớp chứa một lớp khác
- **D.** Một lớp sử dụng dịch vụ của lớp khác

**Bài làm của tôi** …

### `tn-12-m-3-5` — Generalization trong sơ đồ ca sử dụng

Một “tổng quát hóa” (*generalization*) trong UML Use Case dùng để mô tả mối quan hệ nào? (Chọn một đáp án)

- **A.** Tất cả các đáp án khác đều sai
- **B.** Quan hệ kế thừa giữa lớp cha và lớp con
- **C.** Quan hệ cộng tác giữa đối tượng
- **D.** Quan hệ chia sẻ thuộc tính
- **E.** Quan hệ giữa hành vi và giao diện
- **F.** Tất cả đều sai

**Bài làm của tôi** …

### `tn-17-thi-th-20241-10` — Kế thừa giữa A và B

Trong quan hệ kế thừa như trong sơ đồ, 1 đối tượng A có thể kế thừa bao nhiêu đối tượng B? (Chọn một đáp án)

```mermaid
classDiagram
    direction LR
    A --|> B
```

- **A.** `1`
- **B.** `1..*`
- **C.** `0..1`
- **D.** `1..*`

Phương án B và D được in giống nhau trong hình.

**Bài làm của tôi** …
