# Bài tập lập trình: SVM cho phân loại và hồi quy

Huấn luyện và so sánh các mô hình máy vectơ hỗ trợ tuyến tính và sử dụng kernel. Giải thích cách việc chuẩn hóa thang đo đặc trưng và các tham số mô hình ảnh hưởng đến kết quả dự đoán.

## Các bộ dữ liệu gợi ý

Chọn **một bộ dữ liệu thực tế cho bài toán phân loại hoặc hồi quy** có **ít nhất 1.000 mẫu** và các đặc trưng dạng số. Hoàn thành cả hai bài dưới đây cho loại bài toán đã chọn. Có thể chọn phân loại nhị phân hoặc đa lớp. Sử dụng các quan sát từ bộ dữ liệu này cho tất cả thí nghiệm và minh họa.

### Các bộ dữ liệu phân loại

| Bộ dữ liệu                                                                                                                                                                | Số lớp | Quy mô                                                                                           |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- | ------------------------------------------------------------------------------------------------- |
| [Xác thực tiền giấy (Banknote Authentication)](https://archive.ics.uci.edu/dataset/267/banknote+authentication)                                                           | 2        | 1.372 mẫu, 4 đặc trưng                                                                        |
| [Gạo (Rice)](https://archive.ics.uci.edu/dataset/545/rice+cammeo+and+osmancik)                                                                                               | 2        | 3.810 mẫu, 7 đặc trưng                                                                        |
| [HTRU2](https://archive.ics.uci.edu/dataset/372/htru2)                                                                                                                        | 2        | 17.898 mẫu, 8 đặc trưng                                                                       |
| [Đậu khô (Dry Bean)](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset)                                                                                             | 7        | 13.611 mẫu, 16 đặc trưng                                                                      |
| [Nhận dạng chữ số viết tay bằng bút (Pen-Based Recognition of Handwritten Digits)](https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits) | 10       | Tổng cộng 10.992 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 16 đặc trưng |

### Các bộ dữ liệu hồi quy

| Bộ dữ liệu                                                                                                                                  | Biến mục tiêu cần dự đoán                                 | Quy mô                                                          |
| ---------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------- |
| [Cường độ chịu nén của bê tông (Concrete Compressive Strength)](https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength) | Cường độ chịu nén (MPa)                                    | 1.030 mẫu, 8 đặc trưng                                       |
| [Chất lượng rượu vang — Rượu vang trắng (Wine Quality — White Wine)](https://archive.ics.uci.edu/dataset/186/wine+quality)            | Điểm chất lượng, được xem là biến mục tiêu dạng số | 4.898 mẫu, 11 đặc trưng                                      |
| [Tiếng ồn tự sinh của cánh khí động (Airfoil Self-Noise)](https://archive.ics.uci.edu/dataset/291/airfoil+self+noise)                   | Mức áp suất âm (dB)                                          | 1.503 mẫu, 5 đặc trưng                                       |
| [Bào ngư (Abalone)](https://archive.ics.uci.edu/dataset/1/abalone)                                                                            | Số vòng, được xem là biến mục tiêu dạng số            | 4.177 mẫu, 7 đặc trưng dạng số; loại bỏ đặc trưng Sex |
| [Nhà máy điện chu trình hỗn hợp (Combined Cycle Power Plant)](https://archive.ics.uci.edu/dataset/294/combined+cycle+power+plant)        | Công suất điện đầu ra (MW)                                 | 9.568 mẫu, 4 đặc trưng; chỉ sử dụng một trang tính      |

Sử dụng cùng một bộ dữ liệu và cùng cách chia tập huấn luyện/tập xác thực/tập kiểm tra cho cả hai bài. 

---

## Bài 1 — SVM hoặc SVR tuyến tính (40 điểm)

Huấn luyện mô hình tuyến tính bằng **SVC(kernel="linear")** của scikit-learn cho phân loại hoặc **SVR(kernel="linear")** cho hồi quy. Chuẩn hóa các đặc trưng và khảo sát ảnh hưởng của **C** đến kết quả trên tập huấn luyện và tập xác thực, cũng như số lượng vectơ hỗ trợ. Giữ các tham số khác ở giá trị mặc định.

Thực hiện phần minh họa tương ứng với loại bài toán đã chọn:

- **Phân loại:** Chọn hai đặc trưng và hai lớp từ bộ dữ liệu để tạo một minh họa phân loại nhị phân riêng. Khớp một SVM tuyến tính trên các quan sát huấn luyện tương ứng. Với một số quan sát được chọn, dùng NumPy để tính điểm quyết định, khoảng cách có dấu và giá trị hàm mất mát hinge. Vẽ ranh giới quyết định, các đường biên và các vectơ hỗ trợ. Giải thích SVM biên cứng và SVM biên mềm.
- **Hồi quy:** Chọn một đặc trưng từ bộ dữ liệu để tạo một minh họa riêng và khớp một SVR tuyến tính trên các quan sát huấn luyện. Dùng NumPy để tính các giá trị dự đoán từ các tham số **w** và **b** đã học, đồng thời tính sai số dự đoán. Vẽ đường thẳng hồi quy, các giá trị quan sát và các vectơ hỗ trợ. Giải thích việc thay đổi **C** ảnh hưởng như thế nào đến kết quả khớp mô hình.

Thực hiện các phép tính này trong hệ tọa độ đặc trưng đã chuẩn hóa mà các mô hình đã khớp sử dụng. Các minh họa với số lượng đặc trưng rút gọn bổ sung cho phần so sánh chính; phần so sánh chính sử dụng tất cả các biến dự báo đã chọn và tất cả các lớp của biến mục tiêu, nếu là bài toán phân loại.

Có thể sử dụng các mô hình có sẵn trong thư viện để huấn luyện; không yêu cầu tự cài đặt thuật toán tối ưu hóa.

---

## Bài 2 — Các mô hình sử dụng kernel và so sánh (60 điểm)

Huấn luyện các mô hình sử dụng **hàm nhân đa thức** và **hàm nhân RBF** bằng **SVC** hoặc **SVR**, tùy theo loại bài toán đã chọn. So sánh chúng với mô hình tuyến tính ở Bài 1.

Sử dụng dữ liệu xác thực hoặc cross-validation để lựa chọn **C**, **bậc đa thức (degree)** và **gamma** của hàm nhân RBF. Giữ các tham số mô hình khác ở giá trị mặc định. Giải thích các tham số này ảnh hưởng như thế nào đến độ phức tạp của mô hình và chỉ ra các dấu hiệu thiếu khớp hoặc quá khớp. 

Sử dụng lại các quan sát thực tế và cách chọn đặc trưng từ phần minh họa ở Bài 1 để trực quan hóa mô hình tuyến tính và mô hình RBF. Khớp cả hai mô hình trên cùng các quan sát huấn luyện. Vẽ ranh giới quyết định cho phân loại hoặc các đường cong hồi quy cho hồi quy, đồng thời làm nổi bật các vectơ hỗ trợ. 

So sánh các mô hình bằng cùng một quy trình đánh giá và các độ đo phù hợp với loại bài toán. Đề xuất một mô hình dựa trên kết quả xác thực, cố định toàn bộ thiết lập, rồi đánh giá các mô hình trên tập kiểm tra. Diễn giải kết quả và thảo luận về những hạn chế của đề xuất.

---

## Yêu cầu nộp bài

Nộp **một Jupyter notebook có thể chạy được cho mỗi bài**. Bao gồm mã nguồn, các biểu đồ chính, bảng so sánh và phần giải thích ngắn gọn.
