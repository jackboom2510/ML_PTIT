# Mẫu bàn giao phiên làm việc và kết quả

Sao chép mẫu này thành một bản riêng **khi thực sự bàn giao**; các mục chưa biết ghi `chưa xác minh`, không điền số liệu mẫu như kết quả thật. Các path dưới đây là **trường mô tả**, chưa phải file hiện có. Kiểm tra quyền trước khi chia sẻ.

## A. Thông tin bàn giao

- Ngày giờ/múi giờ:
- Người/agent và thành viên phụ trách pipeline:
- Phạm vi được giao và quyền thực hiện đã xác nhận:
- Máy/môi trường: OS, CPU, RAM, GPU nếu có, nơi chạy (cục bộ/Kaggle), Python, package/version, số thread:
- Trạng thái Git: branch/commit thực tế; có thay đổi chưa commit hay không; danh sách file thay đổi:
- Trạng thái: chưa bắt đầu / đang thực hiện / bị chặn / hoàn tất; không dùng “hoàn tất” nếu thiếu bước yêu cầu.

## B. Pipeline trọn vẹn

| Bước | Đã làm gì, bằng chứng/path | Kết quả kiểm tra hoặc blocker |
|---|---|---|
| Nguồn dữ liệu và quyền | | |
| Kiểm chất lượng/EDA và định nghĩa nhãn | | |
| Chia tập và tiền xử lý | | |
| Huấn luyện và chọn trên validation | | |
| Test cuối theo protocol đã khóa | | |
| Phân tích lỗi, chi phí và viết phần báo cáo | | |
| Review/tái lập chéo, nếu có | | |

Đánh dấu rõ những bước không được phê duyệt hoặc chưa thực hiện; không tạo log giả. Ghi quy tắc xử lý giá trị vô hạn/thiếu, biến phân loại, trùng bản ghi, nhãn và đặc trưng định danh.

## C. Hợp đồng cho một lần chạy thực nghiệm

Lập một bản ghi riêng cho từng lần chạy sau khi được phép. Phân biệt **pilot**, **validation**, **test cuối**; ghi rõ nếu job lỗi hoặc phải dừng.

- Run ID duy nhất, người thực hiện, thời điểm, trạng thái:
- Phiên bản mã/commit hoặc gói mã kèm SHA-256; nêu mọi thay đổi chưa commit:
- Tên dữ liệu, phiên bản, nguồn và license, path lưu có thể chuyển giao theo quyền, SHA-256 (nếu nhiều tệp ghi từng tệp), kích thước và số dòng:
- Định nghĩa nhãn, mapping, danh sách đặc trưng/những cột loại, xử lý missing/Infinity, trùng lặp, lấy mẫu:
- Tập train/validation/test: quy tắc, seed, kích thước và phân bố từng lớp; split manifest hoặc cách tái tạo; hash của manifest nếu có. Không chia sẻ ID nhạy cảm nếu không được phép.
- Model, thư viện/version, hyperparameter, số lượt thử/budget, tiền xử lý/selector/resampling fit trên phần nào; cách chọn mô hình và threshold trên validation:
- Hệ điều hành/CPU/RAM/GPU và software liên quan; thời gian train/inference, cách đo và peak RAM nếu có:
- Metrics validation/test có tên rõ, quy tắc tính, per-class support, confusion matrix và file dự đoán được phép; ghi rõ positive label, ngưỡng và chi phí FP/FN nếu áp dụng:
- Đường dẫn, SHA-256, kích thước và vị trí chia sẻ **thực sự có thể truy cập** của config, log, notebook/script, metrics, hình, checkpoint nếu cần; không ghi token:
- Hạn chế, khác biệt protocol, lỗi gặp, bước tái lập cụ thể, reviewer:

## D. Kiểm tra trước khi dùng kết quả

- [ ] Nhóm đã chốt protocol, danh sách mô hình và quyền chạy; run đúng phạm vi.
- [ ] Cùng dataset, hash, split, nhãn và tiền xử lý hợp lệ khi so sánh; khác biệt được công bố.
- [ ] Không dùng test để chọn feature, model, threshold hoặc siêu tham số; lựa chọn và preprocessing từng fold chỉ dùng train/validation phù hợp.
- [ ] Không gọi dữ liệu CICIDS2017/IDS2025 là độc lập hay chứng minh transfer nếu chưa kiểm chứng.
- [ ] Báo cáo nhầm lẫn, FP/FN, support, chỉ số phù hợp và giới hạn lớp hiếm; không suy diễn thực địa/zero-day.
- [ ] Có môi trường, mã/cấu hình, logs và output thật; dữ liệu và tệp lớn/secrets không được thêm mới vào Git.
- [ ] Review chéo: so sánh hash/config/split trước; nếu chạy lại, ghi thiết bị và phiên bản. Khác phần cứng/tính ngẫu nhiên có thể làm kết quả không trùng bit; thống nhất tiêu chí so sánh, sai số và giới hạn **trước** khi xem kết quả.

## E. Việc tiếp theo

- Câu hỏi hoặc quyết định còn mở:
- Công việc kế tiếp và điều kiện bắt đầu:
- Người nhận/reviewer dự kiến:
- File hoặc nguồn cần lấy, cách tiếp cận và quyền:
