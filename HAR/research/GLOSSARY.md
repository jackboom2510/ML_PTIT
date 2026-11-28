# Thuật ngữ HAR

- **HAR (Human Activity Recognition):** phân loại một số hoạt động từ dữ liệu quan sát. Phạm vi ở đây là cảm biến chuyển động điện thoại, không phải ảnh.
- **Accelerometer:** cảm biến gia tốc theo trục thiết bị; định nghĩa tín hiệu có thể bao gồm hoặc loại thành phần trọng lực tùy nguồn.
- **Gyroscope:** cảm biến tốc độ góc. Trục, đơn vị, tần số và tính sẵn có phụ thuộc thiết bị/dataset.
- **Subject / participant:** người tạo dữ liệu. ID dùng để phân nhóm, không mặc định đưa làm input dự đoán.
- **Window / stride / overlap:** đoạn tín hiệu cố định / bước trượt / phần tín hiệu chồng lấn; cửa sổ không phải cá thể độc lập. Không để đoạn trùng ở nhiều partition.
- **Subject-disjoint:** train, validation, test có các tập người không giao nhau; kiểm trên manifest. Không tự chứng minh tổng quát hóa giữa dataset hoặc trong thực địa.
- **Within-dataset / cross-dataset:** huấn luyện và kiểm thử cùng bộ / huấn luyện trên nguồn và thử ở bộ đích. Transfer cần kiểm chứng nhãn, đơn vị, tín hiệu và nguồn gốc, không chỉ trùng tên cột.
- **Closed-set:** chỉ đánh giá trên tập lớp đã được định nghĩa, không chứng minh khả năng phát hiện lớp lạ.
- **Macro-F1:** trung bình F1 không trọng số của các lớp theo quy tắc công bố; báo thêm support, confusion matrix và kết quả theo người.
- **IoT:** bối cảnh kết nối thiết bị/cảm biến với hệ thống. Một notebook xử lý tín hiệu điện thoại không tự chứng minh có kết nối hay triển khai IoT hoàn chỉnh.
