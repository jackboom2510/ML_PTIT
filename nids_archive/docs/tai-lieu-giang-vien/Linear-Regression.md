# Bài tập lập trình: Hồi quy tuyến tính

Sinh viên phải lựa chọn một bộ dữ liệu phù hợp, tổ chức mã nguồn, thiết kế thí nghiệm, kiểm chứng hành vi số và đưa ra bằng chứng hỗ trợ cho các kết luận của mình.
Nộp file Jupyter notebook chứa code và lập luận.

## Các bộ dữ liệu mẫu

| Bài | Bộ dữ liệu | Mục tiêu dự đoán và quy mô | 
|---|---|---|
| 1 | [Year Prediction MSD](https://archive.ics.uci.edu/dataset/203/yearpredictionmsd) | Dự đoán năm phát hành từ 90 đặc trưng âm thanh; 515.345 bài hát |
| 1 | [Online News Popularity](https://archive.ics.uci.edu/dataset/332/online+news+popularity) | Dự đoán số lượt chia sẻ bài viết từ 58 đặc trưng; 39.797 bài viết |
| 1 | [SGEMM GPU Kernel Performance](https://archive.ics.uci.edu/dataset/440/sgemm+gpu+kernel+performance) | Dự đoán thời gian thực thi trên GPU từ 14 tham số kernel; 241.600 cấu hình, mỗi cấu hình có bốn lần đo |
| 1 | [Large-scale Wave Energy Farm](https://archive.ics.uci.edu/dataset/882/large-scale+wave+energy+farm) | Dự đoán tổng công suất từ tọa độ các bộ chuyển đổi năng lượng; 63.600 cấu hình và tối đa 149 đặc trưng |
| 2 | [Beijing PM2.5](https://archive.ics.uci.edu/dataset/381/beijing+pm2+5+data) | Dự đoán nồng độ PM2.5 theo giờ từ các biến thời tiết và thời gian; 43.824 quan sát |
| 2 | [Forest Fires](https://archive.ics.uci.edu/dataset/162/forest+fires) | Dự đoán diện tích rừng bị cháy từ các biến không gian, lịch, chỉ số cháy rừng và thời tiết; 517 quan sát |
| 2 | [Bike Sharing](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) | Dự đoán số lượt thuê xe từ các biến lịch và thời tiết; dữ liệu theo giờ và theo ngày với tổng cộng 17.389 bản ghi |
| 2 | [3D Road Network](https://archive.ics.uci.edu/dataset/246/3d+road+network+north+jutland+denmark) | Dự đoán độ cao từ tọa độ địa lý; 434.874 điểm đường có thứ tự | Bề mặt có tính phi tuyến theo không gian, các quan sát được nhóm theo đoạn đường, và các chiến lược chia dữ liệu ngẫu nhiên, theo nhóm đoạn đường và giữ lại theo khu vực địa lý có thể dẫn đến những kết luận rất khác nhau. |
| 2 | [Residential Building](https://archive.ics.uci.edu/dataset/437/residential+building+data+set) | Dự đoán chi phí xây dựng hoặc giá bán từ khoảng 103 biến liên quan đến dự án và các biến kinh tế có độ trễ; 372 dự án | Số lượng biến dự đoán lớn so với kích thước mẫu, và các phép đo kinh tế có độ trễ tạo ra mức dư thừa đáng kể. |
| 2 | [Communities and Crime](https://archive.ics.uci.edu/dataset/183/communities+and+crime) | Dự đoán tỷ lệ tội phạm bạo lực bình quân đầu người từ 122 biến dự đoán ứng viên; 1.994 cộng đồng | Nhiều biến dự đoán có liên quan với nhau, một số giá trị bị thiếu, và các biến nhân khẩu học nhạy cảm đòi hỏi phải diễn giải thận trọng và nêu rõ các giới hạn. |
| 2 | [Superconductivity](https://archive.ics.uci.edu/dataset/464/superconductivty+data) | Dự đoán nhiệt độ tới hạn từ 81 đặc trưng vật liệu được xây dựng; 21.263 vật liệu siêu dẫn | Nhiều biến là các cách tóm tắt khác nhau của cùng các thuộc tính nguyên tố, dẫn đến các nhóm hệ số có liên quan; một tệp dữ liệu liên kết thứ hai chứa thành phần hóa học và tạo ra thêm các lựa chọn khi xây dựng bài toán. |
| 2 | [Facebook Comment Volume](https://archive.ics.uci.edu/dataset/363/facebook+comment+volume+) | Dự đoán số bình luận trong tương lai từ thống kê của bài đăng và trang; 40.949 quan sát | Năm biến thể dữ liệu được cung cấp đại diện cho các bối cảnh dự đoán khác nhau, biến mục tiêu dạng đếm bị lệch mạnh, và một số đại lượng tổng hợp từ lịch sử bị dư thừa hoặc có thể không ổn định. |

---

## Bài 1 — Hồi quy tuyến tính từ các nguyên lý cơ bản (40 điểm)

Hãy mô tả bài toán dự đoán bằng lời văn và xác định biến mục tiêu dạng số. Tuân theo cách chia dữ liệu nếu nguồn dữ liệu đã quy định sẵn và giải thích mục đích của cách chia đó.

Xây dựng một mô hình hồi quy tuyến tính. Liên hệ phần cài đặt với phần dư (residuals), sai số bình phương, gradient và quá trình cập nhật tham số. Khảo sát cách biểu diễn dữ liệu, thang đo của các đặc trưng và các lựa chọn tối ưu hóa ảnh hưởng đến quá trình học như thế nào.

So sánh kết quả với một nghiệm đóng bình phương tối thiểu (least-squares).

---

## Bài 2 — Mở rộng hàm cơ sở, chính quy hóa và chẩn đoán mô hình (60 điểm)

Xây dựng và kiểm thử một phép mở rộng hàm cơ sở (basis expansion) cho phép mô hình hồi quy tuyến tính biểu diễn cấu trúc phi tuyến. Phép mở rộng có thể sử dụng các hàm đa thức, từng đoạn, dạng spline, tuần hoàn, tương tác hoặc các hàm cơ sở khác có thể lập luận hợp lý. So sánh biểu diễn sau khi mở rộng với biểu diễn đặc trưng ban đầu và khảo sát nhiều hơn một mức độ phức tạp.

Huấn luyện hồi quy bình phương tối thiểu thông thường (ordinary least squares), Ridge và LASSO trên biểu diễn thu được. Đánh giá liệu regularization có kiểm soát được độ phức tạp bổ sung do phép mở rộng hàm cơ sở tạo ra hay không, đồng thời phân tích ảnh hưởng của nó đến khả năng dự đoán, độ ổn định của các hệ số và tính thưa (sparsity).

Xây dựng một quy trình lựa chọn và so sánh mô hình. Sử dụng các chỉ số hồi quy và hành vi của phần dư để đánh giá các mô hình từ nhiều góc độ khác nhau. Giải thích vì sao hàm cơ sở được chọn là hợp lý, những bằng chứng nào hỗ trợ mô hình cuối cùng, và những hạn chế quan trọng nào vẫn còn tồn tại.

---
