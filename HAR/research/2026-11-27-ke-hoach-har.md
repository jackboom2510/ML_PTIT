# Kế hoạch và giao thức đề xuất — HAR điện thoại

**Dự thảo 27/11/2026, chưa được phê duyệt hoặc thực hiện.** Tham khảo [nghiên cứu và nguồn](2026-11-27-academic-har-cam-bien-dien-thoai.md), [công trình](2026-11-27-cong-trinh-notebook-har.md) và [phân công](../docs/PHAN-CONG-NHOM.md).

## 1. Câu hỏi

Với người chưa có trong huấn luyện, mô hình ML truyền thống và CNN 1D nhận biết các hoạt động được xác định trước từ tín hiệu smartphone như thế nào trên cùng dữ liệu/split? Có thể kiểm tra thêm chuyển giữa bộ nếu dữ liệu tương thích. Mục đích là gợi ý hoạt động trong phiên mang điện thoại, không thay thế đo lâm sàng.

## 2. Nguồn dữ liệu dự kiến

- **UCI HAR:** 30 người, sáu lớp, 50 Hz, chia sẵn theo người, 561 đặc trưng cùng cửa sổ tín hiệu 128 mẫu **đã tiền xử lý**. Ưu tiên split gốc, chia validation từ người train.
- **MotionSense:** 24 người, 6 lớp, 50 Hz, iPhone túi trước; đọc các trial, kiểm khác biệt userAcceleration/gravity/rotationRate.
- **WISDM 2019/507:** 51 người, 18 lớp, 20 Hz; chọn phone trước, phân biệt WISDM v1.1. Kiểm timestamp, missing và mã nhãn. Tất cả là metadata nguồn, chưa tải.

Đồ án yêu cầu tối thiểu hai bộ; mục tiêu đề xuất ba. Quyền dữ liệu, download/hash, coverage, số lớp theo subject, tính độc lập của cohort chưa được kiểm chứng. Không đưa PAMAP2 là dữ liệu smartphone.

## 3. Thiết kế đánh giá

1. **Trong mỗi bộ:** khóa nhãn và tập subject train/validation/test, giữ test độc lập để đánh giá cuối. Split trước cắt window và fit scaler; với UCI đã cắt, dùng subject ID để nhóm. Mỗi fold đảm bảo phân bố/coverage và kiểm nhóm rỗng giao nhau.
2. **Đầu vào:** majority baseline; RF/SVM/logistic trên đặc trưng; CNN 1D trên chuỗi, cùng split/nhãn cho so sánh. Không bắt buộc biểu diễn giống nhau nhưng công bố rõ, riêng UCI 561 feature không coi tương đương feature tự tính ở bộ khác. CNN 1D là đề xuất, không tự gọi là phương pháp ngoài học phần khi chưa xác minh.
3. **Tuning:** scaler, imputer, trích/chọn đặc trưng có học, augmentation chỉ fit trên train của fold; validation theo người để chọn, test cuối chỉ đánh giá mô hình đã khóa. Đảm bảo window không xuyên session, khoảng trống, ranh giới nhãn hoặc train/test.
4. **Metric:** Macro-F1 chính, thêm accuracy, F1/support từng lớp, confusion matrix, phân bố và kết quả theo subject. Báo cách xử lý lớp không có support; nêu độ biến thiên giữa subject/fold/seed nếu có. Công bố thời gian/tài nguyên khi thực sự đo.
5. **Phân tích lỗi:** kiểm ngồi/đứng, đi/cầu thang theo ma trận và ví dụ cụ thể; lý do chỉ là giả thuyết nếu thiếu metadata. Không coi nhiều window chồng lấn là nhiều người độc lập.

## 4. Cross-dataset tùy chọn

Nếu có thời gian và được duyệt: train trên một số người MotionSense, validation trên người MotionSense tách biệt, test WISDM phone không dùng để chọn mô hình. Đề xuất lớp chung **đi, ngồi, đứng, cầu thang**: gộp lên/xuống ở MotionSense/UCI; đối chiếu `activity_key.txt` WISDM trước khi áp dụng. Đây là closed-set; loại các lớp khác không đánh giá khả năng phát hiện hoạt động lạ.

Đối chiếu ý nghĩa user/total acceleration, gravity, trục, đơn vị, 20/50 Hz, timestamp, missing và resampling trước; nội suy lên 30 Hz không tạo thông tin mới. Không nối windows UCI tùy tiện thành 4s liên tục. Nếu không xác minh được tương thích thì bỏ transfer và báo giới hạn, không ép ghép tên cột. Đổi nguồn cùng lúc đổi người/thiết bị/protocol, không quy nguyên nhân cho một yếu tố.

## 5. Tiến độ và tài nguyên

- **1–2 tuần dự kiến:** khóa thiết kế; xác minh tối thiểu hai nguồn; baseline + CNN 1D và phân tích lỗi; bộ thứ ba nếu đủ thời gian và được chốt.
- **1 tháng dự kiến:** tuần 1 kiểm nguồn và split; tuần 2 baseline; tuần 3 deep learning và lỗi; tuần 4 review, tái lập và mở rộng transfer nếu đạt điều kiện.
- **CPU/Kaggle:** thực hiện pilot sau khi duyệt, đo RAM/thời gian và quota thật, giới hạn lưới/seed. Không coi ước lượng là bảo đảm. Không bắt mọi người chạy mọi mô hình; thống nhất mô hình chung nếu cần so sánh công bằng.

## 6. Kết quả mong đợi, chưa có

Báo cáo dữ liệu và provenance, mã/config, manifest split, bảng metric, per-class/per-subject/confusion matrix, phân tích lỗi và giới hạn, hướng dẫn tái lập và một phương pháp học sâu. Cần xác nhận phương pháp ML ngoài học phần với giảng viên. Nếu bước bị chặn, báo lý do, không điền kết quả giả; không mặc định đã đủ yêu cầu đồ án.
