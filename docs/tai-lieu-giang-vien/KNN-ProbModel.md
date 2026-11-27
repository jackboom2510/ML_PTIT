# Bài tập lập trình: KNN và mô hình xác suất

## Các bộ dữ liệu gợi ý

Chọn một bộ dữ liệu dưới đây hoặc một bộ dữ liệu phân loại thực tế khác. Có thể chọn bài toán phân loại nhị phân hoặc đa lớp. Với mỗi bài tập, chọn một bộ dữ liệu và sử dụng xuyên suốt bài đó. Có thể dùng cùng một bộ dữ liệu cho cả hai bài.

| Bộ dữ liệu | Mục tiêu dự đoán | Quy mô |
|---|---|---|
| [Dry Bean](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset) | Giống đậu dựa trên các phép đo hình dạng hạt (7 lớp) | 13.611 mẫu, 16 đặc trưng |
| [Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) | Chữ số viết tay từ 0–9 dựa trên số điểm ảnh trong từng khối ảnh (10 lớp) | Tổng cộng 5.620 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 64 đặc trưng |
| [Breast Cancer Wisconsin (Diagnostic)](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic) | Chẩn đoán ác tính hoặc lành tính dựa trên các phép đo tế bào | 569 mẫu, 30 đặc trưng |
| [Banknote Authentication](https://archive.ics.uci.edu/dataset/267/banknote+authentication) | Loại tiền giấy dựa trên các đặc trưng thống kê của ảnh | 1.372 mẫu, 4 đặc trưng |
| [Ionosphere](https://archive.ics.uci.edu/dataset/52/ionosphere) | Tín hiệu radar phản hồi tốt hoặc xấu dựa trên các phép đo tín hiệu | 351 mẫu, 34 đặc trưng |
| [Rice (Cammeo and Osmancik)](https://archive.ics.uci.edu/dataset/545/rice+cammeo+and+osmancik) | Giống gạo Cammeo hoặc Osmancik dựa trên các phép đo hạt | 3.810 mẫu, 7 đặc trưng |
| [Raisin](https://archive.ics.uci.edu/dataset/850/raisin) | Giống nho khô Kecimen hoặc Besni dựa trên các phép đo hình dạng | 900 mẫu, 7 đặc trưng |
| [Haberman's Survival](https://archive.ics.uci.edu/dataset/43/haberman+s+survival) | Sống ít nhất 5 năm sau phẫu thuật hoặc tử vong trong vòng 5 năm | 306 mẫu, 3 đặc trưng |
| [Blood Transfusion Service Center](https://archive.ics.uci.edu/dataset/176/blood+transfusion+service+center) | Một người có hiến máu vào tháng 3 năm 2007 hay không | 748 mẫu, 4 đặc trưng |
| [HTRU2](https://archive.ics.uci.edu/dataset/372/htru2) | Một ứng viên có phải là sao xung hay không, dựa trên các đặc trưng thống kê của tín hiệu vô tuyến | 17.898 mẫu, 8 đặc trưng |

---

## Bài tập 1: K láng giềng gần nhất (KNN)

Xây dựng và đánh giá bộ phân loại KNN. Giải thích các lựa chọn dựa trên bằng chứng từ thực nghiệm.

### Yêu cầu

Cài đặt bộ phân loại KNN bằng NumPy, không sử dụng bộ phân loại hoặc hàm tìm kiếm láng giềng có sẵn trong thư viện. Hỗ trợ hai độ đo khoảng cách và cả hai cách bỏ phiếu: đồng trọng số và có trọng số theo khoảng cách. Nêu cách xử lý khi hòa phiếu hoặc có khoảng cách bằng 0, đồng thời đối chiếu dự đoán với scikit-learn.

Khảo sát ảnh hưởng của việc chuẩn hóa thang đo đặc trưng, số láng giềng, độ đo khoảng cách và cách gán trọng số đến hiệu quả mô hình. Sử dụng cross validation để chọn cấu hình; các bước tiền xử lý phải được học chỉ từ phần huấn luyện của từng lượt chia, và cần dành riêng một tập kiểm tra để đánh giá cuối cùng. Giải thích lý do chọn thước đo đánh giá chính.

Vẽ đồ thị biểu diễn hiệu quả trên tập huấn luyện và tập xác thực theo số láng giềng.

Chọn một mẫu không được dùng để huấn luyện và giải thích dự đoán thông qua các láng giềng của mẫu đó. Thảo luận ngắn gọn về một hạn chế của mô hình quan sát được trong thực nghiệm.

### Nộp bài

Nộp một Jupyter notebook có thể chạy từ đầu đến cuối, bao gồm cách truy cập dữ liệu để tái lập kết quả, các giá trị khởi tạo ngẫu nhiên (random seed), mã nguồn, đồ thị, bảng kết quả và giải thích ngắn gọn.

---

## Bài tập 2: Mô hình xác suất

Xây dựng và đánh giá các bộ phân loại Gaussian. Khảo sát ảnh hưởng của các giả định mô hình đến dự đoán và xác suất.

### Yêu cầu

Cài đặt Gaussian naive Bayes bằng NumPy, không sử dụng bộ phân loại hoặc hàm tính mật độ xác suất có sẵn trong thư viện. Ước lượng tham số bằng phương pháp hợp lý cực đại và trả về xác suất các lớp đã được chuẩn hóa. Xử lý vấn đề ổn định số và đối chiếu kết quả với scikit-learn.

So sánh mô hình của bạn với một bộ phân loại Gaussian sử dụng ma trận hiệp phương sai đầy đủ riêng cho từng lớp. Sử dụng cross validation để chọn mô hình; việc học các bước tiền xử lý và tinh chỉnh phải được giới hạn trong phần huấn luyện của từng lượt chia, và cần dành riêng một tập kiểm tra để đánh giá cuối cùng.

Giải thích dự đoán cho một mẫu không được dùng để huấn luyện thông qua xác suất tiên nghiệm, hàm hợp lý và xác suất hậu nghiệm.

Cố định cấu hình của từng mô hình trước khi báo cáo độ chính xác (accuracy), macro F1, log loss và ma trận nhầm lẫn trên tập kiểm tra.

Dựa trên kết quả, thảo luận về tính độc lập có điều kiện và việc phân loại tốt hơn có đồng nghĩa với ước lượng xác suất tốt hơn hay không.

### Nộp bài

Nộp một Jupyter notebook có thể chạy từ đầu đến cuối, bao gồm cách truy cập dữ liệu để tái lập kết quả, các giá trị khởi tạo ngẫu nhiên (random seed), mã nguồn, bảng kết quả và giải thích ngắn gọn.
