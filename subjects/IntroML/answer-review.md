# Rà soát đáp án IntroML

Khóa `reference-2` bao phủ 194 trong 200 câu của năm đề. Có 3 câu sửa phương án, 7 câu đưa trở lại phần chấm và 6 câu vẫn chưa đủ điều kiện chấm. Số trang dưới đây là số trang trong tệp PDF, tính từ 1. Mã A/B/C/D theo thứ tự của từng câu trong ngân hàng.

## Các đáp án thay đổi

| Mã câu | Khóa trước | Khóa sau | Căn cứ |
| --- | --- | --- | --- |
| `20211-q25` | B, D | **A, B, D** | MLE tìm mô hình có likelihood lớn nhất và dùng được để học hoặc suy diễn. |
| `20222-fc7a08` | D, E | **A, C, D** | MLE dùng được để suy diễn, tối đa hóa likelihood và học mô hình. Likelihood lớn không tự chứng minh mô hình đúng hoặc dự đoán chính xác. |
| `20242-eb37f3` | C, D | **A, C, D** | Cùng nội dung MLE với các câu trên. |
| `20211-q20` | Chưa chấm | **C, D** | C và D sai. MAP dùng tiên nghiệm và trả về một điểm cực đại hậu nghiệm. Có thể dùng quy tắc cực đại hậu nghiệm để suy diễn cho mẫu mới. |
| `20222-6454b7` | Chưa chấm | **A, C** | A và C sai. Nội dung MAP giống câu 20211 nhưng thứ tự lựa chọn khác. |
| `20211-q10` | Chưa chấm | **A, D, E** | Với SVM nhị phân chuẩn, có cả hai lớp và C > 0, ba phát biểu sai lần lượt là có thể không có vectơ hỗ trợ, có thể phân loại sai toàn bộ tập huấn luyện và số vectơ hỗ trợ độc lập với m. |
| `20221-p20` | Chưa chấm | **A, B, E** | Cùng nội dung SVM với câu 20211, thứ tự lựa chọn khác. |
| `20212-q10` | Chưa chấm | **C** | Phương án C chọn hai mệnh đề **B và C** trong thân đề. OLS cực tiểu hóa RSS. Có thể dùng điểm hồi quy tuyến tính để phân lớp bằng ngưỡng hoặc bằng cách chọn điểm lớn nhất giữa các lớp. |
| `20212-q18` | Chưa chấm | **B, C** | KNN cơ bản lưu mẫu khi huấn luyện và có thể đạt lỗi tối ưu Bayes dưới điều kiện phù hợp. Chi phí tổng hoặc độ chính xác không luôn tốt hơn SVM. |
| `20242-e7f735` | Chưa chấm | **A, B, C** | Nhiễu, độ phức tạp mô hình quá cao và chọn mô hình không phù hợp đều có thể gây quá khớp. D và E không nêu cơ chế cụ thể. |

**MLE và MAP.** L9, trang 35–36, nêu rõ cả hai dùng được cho học và suy diễn. Trang 41 minh họa dự đoán nhãn mới theo hậu nghiệm và lưu ý có thể bỏ tiên nghiệm lớp khi dùng quy tắc likelihood. Việc chọn mô hình theo likelihood khác với việc đánh giá độ chính xác trên tập kiểm thử. Tiên nghiệm đều là một lựa chọn tiên nghiệm hợp lệ trong MAP.

**Số vectơ hỗ trợ.** Từ đối ngẫu ở L11, trang 32, chọn hai mẫu trái nhãn và đặt cùng hệ số ε > 0 đủ nhỏ. Điểm đó khả thi và cho mục tiêu dương, nên nghiệm không thể có toàn bộ αᵢ = 0. Theo hàm hinge ở trang 27, nếu tất cả mẫu bị phân loại sai, các lề đều không dương. Chỉ cần một lề âm thì tổng hinge loss lớn hơn m, trong khi w = b = 0 đạt đúng m. Nếu mọi dự đoán đều hòa ở 0 thì quy tắc phá hòa cố định dự đoán cùng một lớp, nên không sai toàn bộ khi dữ liệu có hai lớp. Với dữ liệu một chiều gồm các mẫu (-2,-1) lớp âm và (1,2) lớp dương, C = 0,05 làm cả bốn mẫu thành vectơ hỗ trợ. Khi C = 1, hai mẫu ở ±2 nằm ngoài lề. Nếu chỉ có hai mẫu ở ±1 thì chỉ có hai vectơ hỗ trợ. Số vectơ hỗ trợ phụ thuộc dữ liệu, C và quy mô tập theo nghĩa này, dù m một mình không đủ để xác định số đó.

**Hồi quy tuyến tính và phân loại.** L3, trang 4–5, phân biệt đầu ra liên tục và đầu ra rời rạc. Trang 10–11 trình bày RSS và OLS. Câu `20212-q10` hỏi mô hình “có thể được dùng” cho phân loại. Ví dụ học (f(x)=(x+1)/2) từ hai mẫu ((-1,0)), ((1,1)) rồi lấy ngưỡng 0,5 cho nhãn 0/1. Ghi chú trong đề 20212 cũng chọn tổ hợp B và C.

**KNN và quá khớp.** L7, trang 5–6, 13 và 21, mô tả chi phí huấn luyện thấp và các điều kiện đạt lỗi tối ưu Bayes. L1, trang 32–36, phân biệt lỗi huấn luyện với khả năng tổng quát và nêu nhiễu cùng mô hình quá phức tạp là các nguyên nhân quá khớp. Chọn một mô hình quá linh hoạt qua quy trình validation không phù hợp có thể dẫn đến quá khớp.

## Sáu câu chưa đưa vào phần chấm

| Mã câu | Cách trả lời khi ôn | Vì sao chưa chấm |
| --- | --- | --- |
| `20211-q37` | **B và C** | Giảm C có thể giảm quá khớp và giảm nhạy với ngoại lai. Đề chỉ cho chọn một. |
| `20221-p38` | **A và B** | Cùng nhận định về C nhưng thứ tự lựa chọn khác. |
| `20212-q23`, `20242-2f9f9d` | **Có khả năng là A** nếu từ bị thiếu là “giữ” | Dòng gốc là “Tiền xử lý dữ toàn bộ thông tin từ tập dữ liệu gốc”. L2, trang 7, 17–18, mô tả giảm chiều và loại thuộc tính dư thừa, nên tiền xử lý không mặc định giữ nguyên mọi thông tin. |
| `20222-9f0a3e` | **A** theo ý hỏi dự kiến về việc giữ nguyên độ khớp OLS | L3, trang 16–17, nói Ridge có thể đánh đổi độ khớp trên tập học để tăng khả năng dự đoán. Tuy vậy, đề dùng “can” và cho λ ≥ 0, nên tại λ = 0 nghiệm OLS vẫn tối ưu. Không có phương án sai duy nhất theo nguyên văn. |
| `20222-352277` | **Thiếu dữ kiện** | Trang 14 của PDF 20222 dừng sau giao dịch T1. Không có đủ T2–T6, yêu cầu hay phương án để tính đáp án. |

## Các điểm dễ nhầm khi dùng khóa

- **RSS bằng 0 và underfitting.** Giữ **A, D** cho `20212-q38` và **A, C** cho `20242-bd7229`. Theo cách các đề mô tả underfitting là khớp kém cả trên tập học lẫn dữ liệu mới, RSS bằng 0 loại trừ vế khớp kém trên tập học. Khả năng tổng quát hóa vẫn có thể tốt hoặc tệ. Nếu dùng nghĩa rộng về năng lực biểu diễn, mô hình quá đơn giản vẫn có thể tình cờ khớp tập mẫu nhỏ. Xem L1, trang 32–36, và L3, trang 8–14.
- **Lagrange trong SVM.** Giữ **A, B** cho `20211-q41` và **A, C** cho `20212-q27` theo phạm vi SVM của câu hỏi. Hàm mục tiêu là bậc hai, còn các ràng buộc của bài toán SVM trong slide là tuyến tính. Với bài toán tối ưu tổng quát, vẫn có thể lập Lagrangian cho ràng buộc phi tuyến khi thỏa điều kiện phù hợp. Xem L11, trang 14–20 và 28–32.
- **Random Forest.** Giữ **A, D** cho `20212-q35` và **B, C** cho `20242-4071ff`. Slide mô tả các cây phát triển hết cỡ, ngẫu nhiên hóa và không cắt tỉa. Tổng hợp các cây giảm phương sai so với dùng một cây. Xem L8, trang 37–39.
- **Apriori.** Điều kiện chính xác là `support ≥ minsup` và `confidence ≥ minconf`. Với câu hỏi về 2-itemset, B là phương án hợp lý nhất do số cặp ứng viên có thể tăng tới |F₁| × (|F₁| − 1) / 2 trước khi cắt tỉa mạnh hơn. Không có bảo đảm bước 2 luôn dùng bộ nhớ nhiều nhất trên mọi dữ liệu. Xem L12, trang 9–17, 21–23.

## Đối chiếu các câu có phép tính

| Nhóm | Kết quả kiểm tra | Slide |
| --- | --- | --- |
| KNN tại ((1,1)) | Ba láng giềng gần nhất đều thuộc c₁. Với bảy láng giềng, bỏ điểm xa nhất ((2,3)) thuộc c₁, còn 4 phiếu c₂ và 3 phiếu c₁. Khoảng cách từ ((1,7)) đến ((4,3)) là 5. | L7, tr. 7–9 và 14–15 |
| K-means | Với tâm ban đầu A và B, C được gán về B. Cập nhật cho tâm ((0,2)) và ((0,5; 0,5)), rồi phép gán ổn định. Ba cụm của `20222-31c916` có tâm ((3,3)), ((4,4)), ((6,6)). | L4–5, tr. 10–15 |
| ID3 | Entropy gốc khoảng 0,971 bit. Gain của Age khoảng 0,171, Gain của Income khoảng 0,610. Gốc là **Income** ở cả hai phiên bản. | L8, tr. 14–20 |
| Ma trận nhầm lẫn | Accuracy = (6954 + 2588) / 10000 = 95,42%. | L6, tr. 22–23 |
| Apriori 3-itemset | {I1, I2, I4} bị loại vì tập con {I1, I4} chỉ có 4 giao dịch, dưới ngưỡng 6. Các tập con đạt ngưỡng là điều kiện cần. | L12, tr. 13–14 và 20–21 |

Các slide dùng để rà phần còn lại gồm L1 và L1.2 về quy trình học và tác vụ khai phá dữ liệu, L2 về tiền xử lý, L3 về hồi quy, L4–5 về phân cụm, L6 về đánh giá, L7 về KNN, L8 về cây và rừng, L9 về mô hình xác suất, L10 về mạng nơ-ron, L11 về SVM và L12 về Apriori.
