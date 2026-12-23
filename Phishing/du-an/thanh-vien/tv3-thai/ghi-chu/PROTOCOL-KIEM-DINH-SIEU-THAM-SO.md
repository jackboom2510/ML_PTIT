# Protocol: kiểm định siêu tham số baseline URL-only

Chốt trước khi tính điểm. Đây là nghiên cứu thăm dò, không phải kiểm chứng độc lập: kết quả test A/B đã từng được xem. Không thay thế baseline cũ, không tuning hoặc ablation CNN.

## Dữ liệu và bảo vệ phân vùng

- Dùng đúng hai file có SHA-256 như `KET-QUA-CHAN-DOAN-CHEO-DATASET.json`: A `a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6`, B `d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1`.
- Cùng audit, bỏ URL không hỗ trợ, giữ bản trùng, chuẩn hóa nhãn, offline PSL tldextract 5.3.0 và phân vùng miền toàn cục seed 42 như baseline. Đặc trưng V0 17 chiều giữ nguyên; không gọi URL.
- Kiểm định riêng từng nguồn; chia **train nguồn** bằng StratifiedGroupKFold 3 fold, shuffle, seed 42, nhóm là registrable domain. Không có group chung giữa các fold train/held-out. Scaler của LinearSVC fit lại trong từng fold. Nguồn kia, validation và test không tham gia chọn siêu tham số.

## Cấu hình và quy tắc chọn

- RF: 150 cây; bốn tổ hợp `max_depth ∈ {None,20}` và `min_samples_leaf ∈ {1,5}`, các tham số khác như baseline. Thứ tự ưu tiên khi bằng điểm: (None,1), (None,5), (20,1), (20,5).
- LinearSVC: `C ∈ {0.01,0.1,1,10}`, `max_iter=10000`, seed 42 và scaler như baseline; ưu tiên thứ tự nêu trên khi bằng điểm.
- Chọn điểm **average precision (AP) trung bình không trọng số của ba fold held-out** cao nhất, áp dụng cho từng nguồn và thuật toán. Không dùng F1/FPR để lựa chọn; AP phụ thuộc tỷ lệ lớp. Bất kỳ cấu hình nào có cảnh báo không hội tụ trong một fold bị loại. Trường hợp không còn cấu hình hợp lệ thì dừng, không tùy tiện chọn.
- Ghi điểm từng fold, mean, độ lệch chuẩn dân số, thời gian, cảnh báo, class/group count; đây là biến động giữa fold, không phải khoảng tin cậy.

## Fit và đánh giá

- Với mỗi nguồn/thuật toán fit cả baseline cũ và cấu hình đã chọn trên toàn bộ train nguồn. Nếu trùng cấu hình có thể tái sử dụng cùng mô hình.
- Chọn ngưỡng riêng trên validation nguồn theo chính quy tắc cũ: tối đa recall với FPR ≤ 1%, yêu cầu ít nhất 100 benign và 30 nhóm benign, xử lý ties và fallback như baseline. Đây là chọn ngưỡng, không phải đánh giá độc lập.
- Khóa tất cả cấu hình, mô hình và ngưỡng trước khi tính test. Tính cả validation lẫn test theo bốn chiều A→A, A→B, B→A, B→B; lưu confusion matrix, recall, precision, F1, FPR, AP, ROC-AUC. Cross-target không được dùng để điều chỉnh lựa chọn.
- Validation nguồn vừa chọn ngưỡng vừa báo kết quả; test đã quan sát trước đây. Cả hai không phải xác nhận độc lập. FPR trên nguồn đích và test không được đảm bảo ≤ 1%. Kết quả tối ưu AP không đảm bảo tối ưu recall tại FPR thấp.
- Giữ bản kết quả cũ; xuất JSON tổng hợp không có URL/domain, score từng mẫu, model hoặc checkpoint. Ghi phiên bản thư viện và tài nguyên.
