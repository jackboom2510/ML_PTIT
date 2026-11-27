# Bài tập lập trình: Hồi quy Logistic

Xây dựng một bộ phân loại, ước lượng xác suất và khảo sát ảnh hưởng của ngưỡng quyết định đến kết quả dự đoán. Giải thích cơ sở cho các lựa chọn về mô hình và thực nghiệm. Sử dụng cùng một bộ dữ liệu khi phù hợp; phần so sánh các mô hình phân loại đa lớp yêu cầu ít nhất ba lớp.

## Các bộ dữ liệu tham khảo

Chọn một trong các bộ dữ liệu thực tế dưới đây hoặc một bộ dữ liệu phân loại thực tế khác. **Chấp nhận cả bài toán phân loại nhị phân và đa lớp.**

### Các bộ dữ liệu đa lớp

| Bộ dữ liệu | Mục tiêu dự đoán | Quy mô |
|---|---|---|
| [Iris](https://archive.ics.uci.edu/dataset/53/iris) | Loài hoa diên vĩ dựa trên các số đo của hoa (3 lớp) | 150 mẫu, 4 đặc trưng |
| [Wine](https://archive.ics.uci.edu/dataset/109/wine) | Giống nho dùng để sản xuất rượu vang dựa trên các phép đo hóa học (3 lớp) | 178 mẫu, 13 đặc trưng |
| [Seeds](https://archive.ics.uci.edu/dataset/236/seeds) | Giống lúa mì dựa trên các số đo của hạt (3 lớp) | 210 mẫu, 7 đặc trưng |
| [Dry Bean](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset) | Giống đậu dựa trên các số đo hình dạng hạt (7 lớp) | 13.611 mẫu, 16 đặc trưng |
| [Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) | Chữ số viết tay từ 0–9 dựa trên số lượng điểm ảnh được đếm trong từng khối ảnh (10 lớp) | 5.620 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 64 đặc trưng |
| [Dermatology](https://archive.ics.uci.edu/dataset/33/dermatology) † | Loại bệnh da liễu dựa trên các phép đo lâm sàng và mô học (6 lớp) | 366 mẫu, 34 đặc trưng |
| [Heart Disease: Cleveland](https://archive.ics.uci.edu/dataset/45/heart+disease) † | Mã chẩn đoán gốc từ 0–4 (5 lớp); sử dụng tệp Cleveland đã qua xử lý | 303 mẫu, 13 đặc trưng |

### Các bộ dữ liệu nhị phân

| Bộ dữ liệu | Mục tiêu dự đoán | Quy mô |
|---|---|---|
| [Breast Cancer Wisconsin (Diagnostic)](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic) | Chẩn đoán ác tính hoặc lành tính dựa trên các số đo tế bào | 569 mẫu, 30 đặc trưng |
| [Banknote Authentication](https://archive.ics.uci.edu/dataset/267/banknote+authentication) | Loại tiền giấy dựa trên các đại lượng thống kê của ảnh | 1.372 mẫu, 4 đặc trưng |
| [Ionosphere](https://archive.ics.uci.edu/dataset/52/ionosphere) | Tín hiệu phản hồi radar tốt hoặc xấu dựa trên các phép đo tín hiệu | 351 mẫu, 34 đặc trưng |
| [Sonar: Mines vs. Rocks](https://archive.ics.uci.edu/dataset/151/connectionist+bench+sonar+mines+vs+rocks) | Vật thể hình trụ bằng kim loại hoặc đá dựa trên các phép đo sonar | 208 mẫu, 60 đặc trưng |
| [Rice (Cammeo and Osmancik)](https://archive.ics.uci.edu/dataset/545/rice+cammeo+and+osmancik) | Giống lúa Cammeo hoặc Osmancik dựa trên các số đo của hạt | 3.810 mẫu, 7 đặc trưng |
| [Raisin](https://archive.ics.uci.edu/dataset/850/raisin) | Giống nho khô Kecimen hoặc Besni dựa trên các số đo hình dạng | 900 mẫu, 7 đặc trưng |
| [Haberman's Survival](https://archive.ics.uci.edu/dataset/43/haberman+s+survival) | Sống ít nhất năm năm sau phẫu thuật hoặc tử vong trong vòng năm năm | 306 mẫu, 3 đặc trưng |
| [Blood Transfusion Service Center](https://archive.ics.uci.edu/dataset/176/blood+transfusion+service+center) | Một người hiến máu có hiến máu vào tháng 3 năm 2007 hay không | 748 mẫu, 4 đặc trưng |
| [Breast Cancer Coimbra](https://archive.ics.uci.edu/dataset/451/breast+cancer+coimbra) | Bệnh nhân ung thư vú hoặc người khỏe mạnh thuộc nhóm đối chứng dựa trên các phép đo lâm sàng | 116 mẫu, 9 đặc trưng |
| [HTRU2](https://archive.ics.uci.edu/dataset/372/htru2) | Đối tượng ứng viên là sao xung hay không phải sao xung dựa trên các đại lượng thống kê của tín hiệu vô tuyến | 17.898 mẫu, 8 đặc trưng |
| [Spambase](https://archive.ics.uci.edu/dataset/94/spambase) † | Thư rác hoặc thư không phải thư rác dựa trên các đại lượng thống kê về từ và ký tự | 4.601 mẫu, 57 đặc trưng |
| |
| [Mammographic Mass](https://archive.ics.uci.edu/dataset/161/mammographic+mass) † | Khối u lành tính hoặc ác tính; loại bỏ cột đánh giá BI-RADS | 961 mẫu, 4 biến dự đoán có thể sử dụng sau khi loại bỏ |
| [Statlog (Heart)](https://archive.ics.uci.edu/dataset/145/statlog+heart) † | Có hoặc không có bệnh tim dựa trên các thuộc tính lâm sàng | 270 mẫu, 13 đặc trưng |
| [Hepatitis](https://archive.ics.uci.edu/dataset/46/hepatitis) † | Kết quả sống còn được ghi nhận: sống hoặc tử vong | 155 mẫu, 19 đặc trưng |
| [Adult (Census Income)](https://archive.ics.uci.edu/dataset/2/adult) † | Thu nhập hằng năm trên 50.000 USD hoặc không quá 50.000 USD | 48.842 mẫu trong các tệp huấn luyện/kiểm tra được cung cấp, 14 đặc trưng |
| [Credit Approval](https://archive.ics.uci.edu/dataset/27/credit+approval) † | Hồ sơ tín dụng được chấp thuận hoặc bị từ chối dựa trên các thuộc tính đã được ẩn danh | 690 mẫu, 15 đặc trưng |
| [Statlog (German Credit Data)](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data) † | Mức độ rủi ro tín dụng tốt hoặc xấu | 1.000 mẫu, 20 đặc trưng gốc trong `german.data` |
| [Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) † | Có hoặc không vỡ nợ trong kỳ thanh toán tiếp theo | 30.000 mẫu, 23 đặc trưng không tính ID |
| [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing) † | Có hoặc không đăng ký tiền gửi có kỳ hạn; loại bỏ thời lượng cuộc gọi nếu dự đoán được đưa ra trước cuộc gọi | 45.211 mẫu trong `bank-full.csv`, 16 đặc trưng trước khi loại bỏ |
| [Online Shoppers Purchasing Intention](https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset) † | Một phiên duyệt web được ghi nhận có kết thúc bằng việc mua hàng hay không | 12.330 mẫu, 17 đặc trưng |
| [Seismic Bumps](https://archive.ics.uci.edu/dataset/266/seismic+bumps) † | Có xảy ra chấn động địa chấn năng lượng cao trong ca khai thác tiếp theo hay không | 2.584 mẫu, 18 đặc trưng |

† Các bộ dữ liệu này cần thêm bước chuẩn bị, chẳng hạn như xử lý giá trị thiếu hoặc mã hóa các đặc trưng phân loại.

---

## Bài 1 — Tự cài đặt hồi quy Logistic từ các nguyên lý cơ bản (40 điểm)

Xác định bài toán dự đoán và giải thích cơ sở cho cách chuẩn bị dữ liệu cũng như cách chia dữ liệu để đánh giá. 

Cài đặt hồi quy logistic có hệ số bias bằng NumPy, không sử dụng mô hình hoặc bộ tối ưu hóa có sẵn trong thư viện. Lựa chọn và giải thích các thiết lập cho hyperparameter.

Đối với dữ liệu đa lớp, cài đặt phần mở rộng theo phương pháp one-vs-rest và giải thích các quy tắc huấn luyện, dự đoán của phương pháp này.

Vẽ đồ thị hàm mất mát trên tập huấn luyện và báo cáo giá trị mất mát ban đầu, giá trị mất mát cuối cùng và giá trị mất mát trên tập xác thực (validation). Đánh giá sự hội tụ của mô hình.

---

## Bài 2 — So sánh mô hình và các ngưỡng quyết định (60 điểm)

### A. So sánh các mô hình phân loại đa lớp

Trên một bộ dữ liệu thực tế có ít nhất ba lớp, so sánh **OneVsRestClassifier kết hợp với hồi quy logistic** và **hồi quy logistic đa thức (multinomial logistic regression)** của scikit-learn. Thiết kế phép so sánh công bằng bằng cách sử dụng cùng các tập dữ liệu sau khi chia và giải thích các thiết lập đã chọn.

Báo cáo **độ chính xác (accuracy), macro F1 và log loss** trên tập xác thực trong cùng một bảng. Trình bày các xác suất và lớp dự đoán của cả hai mô hình cho một mẫu trong tập xác thực. Giải thích ngắn gọn sự khác nhau giữa hai mô hình và so sánh kết quả của chúng.

### B. Lựa chọn ngưỡng

Sử dụng hồi quy logistic của scikit-learn trên bộ dữ liệu ban đầu. Xác định kết quả nào được coi là dương tính; đối với dữ liệu đa lớp, đánh giá một lớp được chọn so với các lớp còn lại, đồng thời vẫn giữ tất cả các lớp trong quá trình huấn luyện mô hình.

Định nghĩa và giải thích cơ sở lựa chọn hàm chi phí FP/FN phân loại trước khi so sánh các ngưỡng. Khảo sát một số ngưỡng trên tập xác thực và báo cáo **độ chuẩn xác (precision), độ bao phủ (recall), F1 và chi phí**. Chọn một ngưỡng dựa trên tiêu chí chi phí và giải thích sự đánh đổi.

Giữ cố định mô hình, ngưỡng và hàm chi phí khi đánh giá cuối cùng trên tập kiểm tra (test). Báo cáo **ma trận nhầm lẫn, accuracy, precision, recall, F1 và chi phí**.

Đối với dữ liệu đa lớp, báo cáo thêm ma trận nhầm lẫn đầy đủ cho tất cả các lớp, accuracy và macro F1.

Trình bày ngắn gọn về việc hạ ngưỡng làm thay đổi các lỗi như thế nào, liệu việc này có làm thay đổi các xác suất hay không, và vì sao độ chính xác khi dự đoán theo lớp chiếm đa số có thể gây hiểu lầm. 

---

## Yêu cầu nộp bài

Nộp một file Jupyter notebook cho mỗi bài hoặc một notebook chung cho cả hai bài, có thể chạy từ đầu đến cuối. Bao gồm mã nguồn, đồ thị hàm mất mát, các bảng kết quả và câu trả lời ngắn gọn.
