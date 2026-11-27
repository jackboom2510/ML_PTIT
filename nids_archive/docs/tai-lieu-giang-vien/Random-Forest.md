# Bài tập lập trình: Cây quyết định, Rừng ngẫu nhiên và Tăng cường gradient

Xây dựng và diễn giải cây quyết định, tìm hiểu cách các mô hình tổ hợp kết hợp nhiều cây, và so sánh khả năng tổng quát hóa của chúng. Giải thích cơ sở cho các lựa chọn về mô hình và thiết kế thực nghiệm. **Chấp nhận cả bài toán phân loại nhị phân và đa lớp.**

## Các bộ dữ liệu tham khảo

Chọn một trong các bộ dữ liệu phân loại công khai dưới đây, hoặc một bộ dữ liệu phân loại khác có **ít nhất 1.000 mẫu**. Đối với bài tập này, hãy chọn dữ liệu quan sát thực tế với các biến đầu vào dạng số; danh sách cũng bao gồm các bộ dữ liệu chuẩn có biến phân loại hoặc dữ liệu mô phỏng để tham khảo.

### Các bộ dữ liệu đa lớp

| Bộ dữ liệu                                                                                                                    | Mục tiêu dự đoán                                                                                            | Quy mô                                                                               |
| -------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| [Dry Bean](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset)                                                              | Giống đậu dựa trên các số đo của hạt (7 lớp)                                                          | 13.611 mẫu, 16 đặc trưng                                                          |
| [Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits)     | Chữ số viết tay từ 0–9 dựa trên số lượng điểm ảnh trong các khối ảnh (10 lớp)                   | 5.620 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 64 đặc trưng  |
| [Pen-Based Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits) | Chữ số viết tay dựa trên tọa độ nét bút (10 lớp)                                                      | 10.992 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 16 đặc trưng |
| [Letter Recognition](https://archive.ics.uci.edu/dataset/59/letter+recognition)                                                   | Chữ cái tiếng Anh viết hoa dựa trên các thống kê của ảnh (26 lớp)                                    | 20.000 mẫu, 16 đặc trưng                                                          |
| [Car Evaluation](https://archive.ics.uci.edu/dataset/19/car+evaluation) †                                                        | Mức độ chấp nhận của ô tô trong một bộ dữ liệu chuẩn dựa trên mô hình ra quyết định (4 lớp) | 1.728 mẫu, 6 đặc trưng phân loại                                                |
| [Statlog (Landsat Satellite)](https://archive.ics.uci.edu/dataset/146/statlog+landsat+satellite)                                  | Loại lớp phủ bề mặt đất dựa trên các vùng lân cận điểm ảnh vệ tinh (6 lớp được quan sát)   | 6.435 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 36 đặc trưng  |
| [Page Blocks Classification](https://archive.ics.uci.edu/dataset/78/page+blocks+classification)                                   | Loại khối trong tài liệu, chẳng hạn văn bản hoặc đồ họa (5 lớp)                                     | 5.473 mẫu, 10 đặc trưng                                                           |
| [Image Segmentation](https://archive.ics.uci.edu/dataset/50/image+segmentation)                                                   | Loại vùng ảnh trong ảnh ngoài trời (7 lớp)                                                                | 2.310 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 19 đặc trưng  |

### Các bộ dữ liệu nhị phân

| Bộ dữ liệu                                                                                                                  | Mục tiêu dự đoán                                                                                                                | Quy mô                                                                                                        |
| ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- |
| [Banknote Authentication](https://archive.ics.uci.edu/dataset/267/banknote+authentication)                                      | Phân loại tiền giấy dựa trên các thống kê của ảnh                                                                         | 1.372 mẫu, 4 đặc trưng                                                                                     |
| [Rice (Cammeo and Osmancik)](https://archive.ics.uci.edu/dataset/545/rice+cammeo+and+osmancik)                                  | Giống lúa dựa trên các số đo của hạt                                                                                        | 3.810 mẫu, 7 đặc trưng                                                                                     |
| [HTRU2](https://archive.ics.uci.edu/dataset/372/htru2)                                                                          | Xác định một ứng viên có phải là sao xung hay không dựa trên các thống kê của tín hiệu vô tuyến                  | 17.898 mẫu, 8 đặc trưng                                                                                    |
| [Spambase](https://archive.ics.uci.edu/dataset/94/spambase)                                                                     | Email rác hoặc không phải email rác dựa trên các thống kê về từ và ký tự                                              | 4.601 mẫu, 57 đặc trưng                                                                                    |
| [MAGIC Gamma Telescope](https://archive.ics.uci.edu/dataset/159/magic+gamma+telescope)                                          | Tín hiệu gamma hoặc nền hadron được mô phỏng, dựa trên các thống kê của ảnh từ kính thiên văn                    | 19.020 mẫu, 10 đặc trưng                                                                                   |
| [Adult (Census Income)](https://archive.ics.uci.edu/dataset/2/adult) †                                                         | Thu nhập hằng năm trên 50.000 USD hoặc không quá 50.000 USD                                                                   | 48.842 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 14 đặc trưng                          |
| [Statlog (German Credit Data)](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data) †                           | Rủi ro tín dụng tốt hoặc xấu                                                                                                   | 1.000 mẫu, 20 đặc trưng gốc trong `german.data`                                                         |
| [Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) †                     | Có hoặc không vỡ nợ ở kỳ thanh toán tiếp theo                                                                               | 30.000 mẫu, 23 đặc trưng không bao gồm ID                                                                |
| [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing) †                                                     | Khách hàng có đăng ký tiền gửi có kỳ hạn hay không; loại bỏ thời lượng cuộc gọi khi dự đoán trước cuộc gọi | 45.211 mẫu trong `bank-full.csv`, 15 biến đầu vào sau khi loại bỏ thời lượng cuộc gọi            |
| [Online Shoppers Purchasing Intention](https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset) † | Một phiên truy cập có kết thúc bằng việc mua hàng hay không                                                                | 12.330 mẫu, 17 đặc trưng                                                                                   |
| [Seismic Bumps](https://archive.ics.uci.edu/dataset/266/seismic+bumps) †                                                       | Có xảy ra chấn động địa chấn năng lượng cao trong ca khai thác tiếp theo hay không                                     | 2.584 mẫu, 18 đặc trưng                                                                                    |
| [Mushroom](https://archive.ics.uci.edu/dataset/73/mushroom) †                                                                  | Nấm ăn được hoặc có độc dựa trên các mô tả về nấm                                                                    | 8.124 mẫu, 22 đặc trưng phân loại                                                                        |
| [Phishing Websites](https://archive.ics.uci.edu/dataset/327/phishing+websites) †                                               | Trang web lừa đảo hoặc hợp pháp dựa trên các chỉ báo của trang web                                                       | 11.055 mẫu, 30 đặc trưng                                                                                   |
| [Chess (King-Rook vs. King-Pawn)](https://archive.ics.uci.edu/dataset/22/chess+king+rook+vs+king+pawn) †                       | Bên Trắng có thể thắng từ một thế cờ tàn hay không                                                                        | 3.196 mẫu; các đặc trưng phân loại mô tả bàn cờ                                                     |
| [Occupancy Detection](https://archive.ics.uci.edu/dataset/357/occupancy+detection) †                                           | Phòng có người hoặc không có người dựa trên số liệu cảm biến                                                          | 20.560 mẫu trong các tệp được cung cấp, 5 biến đầu vào từ cảm biến, không bao gồm ngày tháng |

---

## Bài 1 — Cây quyết định và cắt tỉa (40 điểm)

Chọn một bộ dữ liệu thực tế. Xác định bài toán dự đoán và giải thích cơ sở cho cách chia dữ liệu thành các tập huấn luyện/xác thực/kiểm tra. Sử dụng cùng bộ dữ liệu và cùng các tập đã chia cho cả hai bài, chỉ học các tham số tiền xử lý từ dữ liệu huấn luyện, và dành riêng tập kiểm tra cho lần đánh giá cuối cùng.

Tự cài đặt **ID3** bằng NumPy hoặc Python chuẩn, không sử dụng mô hình cây có sẵn trong thư viện. Rời rạc hóa các đặc trưng số bằng các ngưỡng phân chia được học từ dữ liệu huấn luyện. Cài đặt entropy và độ lợi thông tin (information gain), tính lại độ lợi thông tin tại mỗi nút, đồng thời xác định các điều kiện dừng, quy tắc xử lý khi có nhiều lựa chọn ngang nhau và cơ chế dự đoán dự phòng bằng lớp đa số khi gặp giá trị phân loại chưa từng xuất hiện.

Sử dụng scikit-learn với các đặc trưng số ban đầu để so sánh một **DecisionTreeClassifier** không bị ràng buộc, một cây được cắt tỉa trước và một cây được cắt tỉa theo chi phí–độ phức tạp (cost-complexity pruning). Lựa chọn `max_depth`, `min_samples_leaf` và `ccp_alpha` bằng dữ liệu xác thực.

Thiết kế thực nghiệm để giải thích cách cây đưa ra quyết định và việc kiểm soát độ phức tạp ảnh hưởng như thế nào đến khả năng tổng quát hóa. Lựa chọn và giải thích cơ sở cho các thước đo đánh giá cũng như cách trình bày kết quả. Diễn giải các phát hiện và chỉ ra những điểm mà kết luận của bạn vẫn còn chưa chắc chắn.

---

## Bài 2 — Rừng ngẫu nhiên và Tăng cường gradient (60 điểm)

Huấn luyện **các bộ phân loại bagging và rừng ngẫu nhiên** bằng **BaggingClassifier** và **RandomForestClassifier** của scikit-learn. Sử dụng cây quyết định làm các mô hình cơ sở của bagging và bật lấy mẫu bootstrap. So sánh bagging cho phép xét tất cả đặc trưng tại mỗi lần chia với rừng ngẫu nhiên chỉ xét một tập con đặc trưng được chọn ngẫu nhiên tại mỗi nút.

Sử dụng cơ chế **đánh giá ngoài túi (out-of-bag, OOB)** có sẵn của các mô hình và khảo sát ảnh hưởng của số lượng cây, kích thước tập con đặc trưng và random seed. Chỉ sử dụng các dự đoán OOB hợp lệ khi đánh giá kết quả.

Huấn luyện **một bộ phân loại tăng cường gradient** bằng **GradientBoostingClassifier** của scikit-learn, XGBoost, LightGBM hoặc CatBoost. Khảo sát tốc độ học và độ phức tạp của cây, đồng thời sử dụng early stopping dựa trên dữ liệu xác thực. Có thể sử dụng các mô hình thư viện trong toàn bộ bài này.

Thiết kế một phép so sánh giữa các mô hình **cây quyết định**, **bagging**, **rừng ngẫu nhiên** và **tăng cường gradient** đã chọn, sử dụng cùng các tập dữ liệu đánh giá và ngân sách tinh chỉnh siêu tham số tương đương nhau. Xác định những bằng chứng cần có để giải thích sự khác biệt giữa các mô hình, đánh giá độ tin cậy của các ước lượng OOB và độ quan trọng của đặc trưng, đồng thời đề xuất một mô hình cho bài toán dự đoán của bạn. Lựa chọn những kết quả đáng chú ý và giải thích cách chúng hỗ trợ các kết luận của bạn.

Chọn mô hình cuối cùng dựa trên kết quả xác thực và chốt tất cả các thiết lập trước khi đánh giá trên tập kiểm tra. Sử dụng kết quả trên tập kiểm tra để đánh giá đề xuất của bạn và giải thích các hạn chế của những phát hiện thu được.

---

## Yêu cầu nộp bài

Nộp một Jupyter notebook cho mỗi bài; mỗi notebook phải chạy được từ đầu đến cuối. Tổ chức từng notebook xoay quanh các câu hỏi bạn đã khảo sát và những kết luận được hỗ trợ bởi thực nghiệm.

Trước khi chạy thực nghiệm, hãy đề xuất các câu hỏi hoặc giả thuyết bạn muốn khảo sát và giải thích những bằng chứng nào sẽ giúp trả lời chúng. Báo cáo các thước đo phù hợp và giải thích cơ sở cho các lựa chọn đó.
