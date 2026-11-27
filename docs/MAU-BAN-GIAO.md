# Mẫu bàn giao HAR / một run

Chỉ điền sau khi thực hiện và được phép chia sẻ. Ghi `chưa thực hiện` hoặc `chưa xác minh` cho trường chưa có; không đưa số mẫu làm kết quả thật.

## A. Phiên làm việc

- Người phụ trách/reviewer, thời điểm/múi giờ, phạm vi được duyệt:
- Branch/commit thực tế, tình trạng thay đổi chưa commit:
- Máy, OS, CPU/RAM/GPU, Python/package/version, môi trường Kaggle hoặc local:
- Trạng thái và blocker:

## B. Nguồn và phân chia

- Dataset/phiên bản, nguồn, quyền, checksum từng file, vị trí có thể chia sẻ:
- Sensor, trục, đơn vị, tần số thực, nhãn gốc và mapping; tổng số người, phiên, số mẫu và phân bố lớp:
- Split train/validation/test **theo subject**, manifest/seed, số người và cửa sổ mỗi lớp/tập; kiểm train ∩ val ∩ test rỗng:
- Recording/session, thời điểm, window length/stride, overlap, missing, resampling, kiểm không cắt qua ranh giới và đảm bảo các cửa sổ chồng lấn không qua split:
- Các bước train-only: scaler/imputation/feature selection/augmentation, dữ liệu/metric chọn tham số. ID dùng phân nhóm, không dùng làm input nếu không có lý do được duyệt.

## C. Model và kết quả — từng run

- Run ID, code/config commit/hash; pilot/validation/test cuối; model, hyperparameters, seed, số lượt thử, checkpoint được chọn bằng validation:
- Metric chính Macro-F1, accuracy, per-class F1/support, confusion matrix, kết quả theo subject; cách xử lý lớp vắng, file dự đoán được phép:
- Train/inference time và bộ nhớ, phương pháp đo và phần cứng **nếu đã đo**:
- Đường dẫn thực sự có thể truy cập và hash mã/config/log/metric/plot, quyền chia sẻ. Không ghi credential hoặc dữ liệu cá nhân không cần thiết.
- Sai lệch protocol, lỗi, giới hạn, bước tái lập và reviewer. Transfer cần ghi source/target, units, mapping, bằng chứng tương thích, và target không được dùng để chọn model.

## D. Checklist

- [ ] Phạm vi/model/split được duyệt; giấy phép và dữ liệu đúng version.
- [ ] Không trùng người giữa train/validation/test; không rò rỉ window; thống kê fit chỉ trên train.
- [ ] So sánh model trên cùng dataset/split/nhãn; không dùng test để tune.
- [ ] Không suy từ phân loại closed-set sang đánh giá hoạt động lạ, té ngã hoặc lâm sàng.
- [ ] Đã bàn giao file thực, cách truy cập, hash, phiên bản, hạn chế và reviewer; không ghi bí mật.

## E. Bước kế tiếp

- Quyết định cần người dùng/nhóm xác nhận:
- Việc tiếp theo và điều kiện bắt đầu:
- Người nhận và kênh chuyển file được phép:
