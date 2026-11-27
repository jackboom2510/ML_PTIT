# Hướng dẫn cho người và coding agent

## Đọc trước khi làm

1. [Trạng thái và bàn giao](docs/BAN-GIAO-AGENT.md): phạm vi đã thống nhất, câu hỏi mở, trạng thái thực nghiệm.
2. [Kế hoạch phân việc nhóm](docs/PHAN-CONG-NHOM.md): vai trò dự kiến, mốc và tiêu chí bàn giao.
3. [Tài liệu giảng viên](docs/tai-lieu-giang-vien/README.md): bài tập và điều chỉnh về những nội dung đã học.
4. [Nghiên cứu](research/2026-11-27-academic-nids-ml.md), [công trình tương tự](research/2026-11-27-cac-phuong-an-da-cong-bo.md) và [glossary](research/GLOSSARY.md). Các kế hoạch cũ là đề xuất, không tự động là quyết định đã phê duyệt.

## Phạm vi và quy tắc phối hợp

- Đây là dự án **nhóm ba người**, chưa gán tên/cấu hình cụ thể. Mỗi người làm trọn pipeline; người dùng đề xuất mỗi người chọn dataset và mô hình, không bắt mọi người chạy toàn bộ mô hình. Chi tiết phân công/đối chứng chưa chốt. Benchmark và phân tích lỗi là trọng tâm; ba nguồn toàn nhóm cần dùng: UNSW-NB15, CICIDS2017 chính thức, `IDS2025.xlsx` có trong kho. Chi tiết mô hình, nhị phân/đa lớp, lịch, máy và mô hình lai chưa được xác nhận.
- Không coi XGBoost/LightGBM/CatBoost là chắc chắn ngoài học phần: assignment gradient boosting đã liệt kê chúng là lựa chọn. Chỉ nói kiến thức chưa thấy trong tài liệu được cung cấp; không bịa nội dung lớp học khác.
- **Chưa có thực nghiệm mô hình hoặc kết quả benchmark** tại thời điểm ghi bàn giao. Không dựng số liệu, trạng thái, danh tính hoặc tuyên bố đã tái lập. Trích dẫn kết quả bài báo phải phân biệt rõ với thực nghiệm nhóm.
- Cần người dùng xác nhận hiểu biết chung trước khi bắt đầu thực hiện kế hoạch/thí nghiệm. Tài liệu phân việc hiện là đề xuất; không tự gán tên, deadline, dữ liệu tải được, quyền hoặc tài nguyên chưa xác nhận.
- Không tạo/chuyển/đổi tên branch, commit, push, tạo PR hoặc merge nếu không được người dùng yêu cầu. Trong môi trường có quy tắc branch riêng, tuân thủ quy tắc môi trường đó; không ép máy khác thao tác Git khi chưa được phép.
- Trước sửa file: xem trạng thái Git, đọc nội dung và tôn trọng thay đổi chưa commit của người khác. Không xóa, đổi tên hoặc ghi đè tài liệu, dữ liệu hay kết quả mà không xác nhận. Phân chia vùng sở hữu trong [phân công](docs/PHAN-CONG-NHOM.md), nêu các thay đổi chung cần review.
- Không yêu cầu/cất token hoặc mật khẩu trong repo, notebook, log hay chat. Không đưa dataset lớn, môi trường, outputs, model checkpoints vào Git. **`IDS2025.xlsx` đã được track sẵn**, giữ nguyên; không xóa hay ghi đè nó. Kiểm tra license trước khi sao chép/phát hành dữ liệu và trước khi đưa assignment ra nơi công khai.

## Tính đúng đắn và tái lập

- CICIDS2017 và IDS2025 có thể liên quan/đè mẫu; file local chưa được xác minh giống bản Mendeley. Không tuyên bố ba nguồn độc lập; transfer giữa UNSW–CIC chỉ có nghĩa sau khi xác minh schema, ngữ nghĩa, đơn vị, nhãn và rò rỉ. Không suy ra timestamp từ thứ tự file.
- Dự kiến chia trước khi fit encoder, imputer, scaler, feature selection, oversampling hay tự encoder; riêng từng fold. Chọn mô hình, siêu tham số, ngưỡng trên validation; khóa protocol rồi mới dùng test. Với stacking phải tạo dự đoán out-of-fold để huấn luyện meta-learner. Khi protocol khác đề xuất, chờ nhóm quyết định và ghi lại.
- Mỗi lần chạy được phê duyệt phải có định danh run, phiên bản mã và cấu hình, nguồn/hash dữ liệu, split/seed, mô hình, môi trường và thiết bị, logs/metrics và trạng thái thành công/thất bại. Chỉ so sánh công bằng trên cùng dataset/split/định nghĩa nhãn và ngân sách rõ ràng; đo thời gian trên máy khác không mặc định so sánh trực tiếp.
- Đa lớp phải có support và kết quả từng lớp; IDS2025 local có 29 mẫu Infiltration theo khảo sát ban đầu. Accuracy không đủ trong dữ liệu lệch lớp. Giải thích giới hạn, rủi ro FP/FN và mất cân bằng; không khẳng định zero-day hay triển khai thực tế chỉ từ benchmark.
- Sau công việc được cho phép, cập nhật trạng thái và bàn giao bằng [mẫu bàn giao](docs/MAU-BAN-GIAO.md), mô tả việc đã làm/kiểm tra và trở ngại. Không coi lời nói hoặc đường dẫn chỉ tồn tại trên máy cá nhân là artifact đã chuyển giao.
