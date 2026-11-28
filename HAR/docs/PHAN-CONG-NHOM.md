# Phân công nhóm ba người — bản thảo

**Chưa gán tên, chưa chốt dataset, mô hình, deadline hoặc protocol; không phải lệnh chạy.** Mỗi thành viên làm pipeline đầy đủ cho phần được thống nhất, không yêu cầu chạy toàn bộ model của nhóm.

## 1. Pipeline mỗi người

1. Kiểm nguồn/quyền, phiên bản/hash, chất lượng, nhãn, subject và sensor; lưu provenance.
2. Làm EDA và chia người theo protocol đã khóa; cắt window trong từng recording nếu dữ liệu liên tục. Kiểm không giao người và không có window qua ranh giới.
3. Chạy baseline/model được giao sau khi được duyệt, fit preprocessing trên train, chọn bằng validation, giữ test; ghi điều kiện xử lý, máy và seed.
4. Đánh giá theo metric nhóm thống nhất, phân tích nhầm lẫn và theo subject; báo hỗ trợ từng lớp, thời gian thực đo và giới hạn.
5. Đóng gói mã/config, hướng dẫn và bảng kết quả thực tế theo [mẫu](MAU-BAN-GIAO.md); review chéo.

## 2. Ví dụ phân chia theo dataset — cần nhóm duyệt

| Vai trò | Phần dự kiến | Mô hình ví dụ | Trạng thái |
|---|---|---|---|
| A | UCI HAR | Majority + Random Forest + một phương án được duyệt | Chưa gán |
| B | MotionSense | Majority + Random Forest + CNN 1D | Chưa gán |
| C | WISDM 2019, phone | Majority + Random Forest + một phương án được duyệt | Chưa gán |

Đây chỉ là ví dụ giảm tải, không cam kết cả ba bộ sẽ được chọn hoặc model cụ thể được duyệt. Toàn nhóm cần kiểm tra yêu cầu phương pháp học phần, một ML ngoài học phần và học sâu trước khi chốt; không khẳng định boosting chắc chắn ngoài học phần. Chọn mô hình chung nếu muốn đối chứng, nhưng RF trên các dataset khác nhau không biến các bộ thành cùng phân bố. **Chỉ so sánh trực tiếp model trên cùng dữ liệu, split, nhãn và metric.** Nếu muốn biết CNN hay RF tốt hơn trên một bộ, cần chạy cả hai trên đúng bộ/split đó.

Vai trò điều phối báo cáo và review là công việc bổ sung, không thay thế pipeline từng người. Thử chuyển bộ chỉ khi tương thích tín hiệu và nhãn được xác minh.

## 3. Mốc dự kiến, chưa chốt

- Tuần 1: thống nhất câu hỏi/nguồn, tải và kiểm data khi được phép, khóa split.
- Tuần 2: pipeline và baseline cho phần của từng người.
- Tuần 3: model bổ sung, đánh giá và phân tích lỗi.
- Tuần 4: tái lập chéo, hợp nhất báo cáo, kiểm nguồn và giới hạn.

Với 1–2 tuần, cân nhắc giảm lưới/seed và ưu tiên ít nhất hai bộ theo yêu cầu môn; quyết định cả ba bộ cần nhóm và giảng viên duyệt. Lịch không phải thời gian đo.

## 4. Bảng điền sau khi duyệt

| Thành viên | Dataset/version | Model | Máy/quota | Người review | Deadline | Trạng thái |
|---|---|---|---|---|---|---|
| Chưa gán | Chưa chốt | Chưa chốt | Chưa xác minh | Chưa gán | Chưa chốt | Chưa bắt đầu |
| Chưa gán | Chưa chốt | Chưa chốt | Chưa xác minh | Chưa gán | Chưa chốt | Chưa bắt đầu |
| Chưa gán | Chưa chốt | Chưa chốt | Chưa xác minh | Chưa gán | Chưa chốt | Chưa bắt đầu |

Không ghi mật khẩu, token hoặc thông tin cá nhân không cần thiết.
