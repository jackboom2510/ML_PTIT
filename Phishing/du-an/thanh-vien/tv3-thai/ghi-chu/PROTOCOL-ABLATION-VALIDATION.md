# Protocol P0–P3: ablation URL-only, chỉ train/validation

**Trạng thái:** đăng ký kế hoạch phát triển sau khi A/B test đã được xem; mọi kết quả mới trên A/B là thăm dò, không xác nhận độc lập. Không mở URL hoặc sử dụng HTML/DNS. Không in/lưu URL, domain, vocabulary, model hoặc score từng dòng.

## Ranh giới

- Hai file A/B đã được người dùng cho phép dùng trong phiên; xác minh SHA trước và sau. Dùng cùng split global registrable-domain, PSL offline `tldextract==5.3.0`, seed 42. Audit đọc chuỗi URL toàn file để phân partition, kiểm overlap/collision và input hash. **Không đọc, kiểm hoặc dùng nhãn của dòng test**; không tạo manifest test; không tính metric hay số lớp test. Audit không chứng minh test không có xung đột nhãn. URL không hỗ trợ không thể phân partition: chỉ đếm theo nguồn, không đọc nhãn.
- Sau audit chỉ giữ train/validation. Nếu normalized key V3 trùng với nhãn khác ở train/validation thì dừng; kiểm key chuẩn hóa không băng qua partition bằng thông tin URL/group, không đọc nhãn test. Giữ bản trùng; phát hiện collision giữa path rỗng và root `/` là aggregate, không tự đổi nhãn. Đường chuẩn nhận kết quả validation theo dòng.
- Mỗi view 2 model (RF 150 cây, LinearSVC+scaler) × 2 nguồn train. Chỉ fit train nguồn, threshold chọn validation nguồn theo `_threshold` cũ FPR ≤ 1%, ít nhất 100 negative và 30 group, fallback ghi rõ (không bảo đảm FPR). Toàn bộ 16 model được fit và khóa threshold trong RAM trước khi tính bảng validation A/B. Không chọn model theo bảng này và không có evaluator test trong runner. Không có cổng bảo mật hay ký số.
- Kết quả validation chéo dùng nhãn target để mô tả; thiết kế đã chịu ảnh hưởng từ test cũ nên không coi là phép thử zero-shot xác nhận. Chọn model/ngưỡng cho cohort triển khai mới cần protocol riêng; target-calibrated hoặc pooled có nhãn là kịch bản khác, **không thực hiện P4 trong lượt này**.

## Các view

- V0: 17 lexical features gốc `_feature`.
- V1: V0 bỏ duy nhất cờ HTTPS (cột index 15); feature còn lại vẫn có thể mã hóa scheme.
- V2: hostname trích bằng parser cho URL hợp lệ; 9 đặc trưng: length, số chữ số/chữ cái, `.`, `-`, `_`, `%`, `@`, entropy. Không trích từ scheme, port, path, query, fragment; giữ label gốc của URL, không gộp các URL trên host.
- V3: root-empty→`/` cho URL HTTP(S) hợp lệ tại view đầu vào, giữ nguyên mọi ký tự còn lại kể cả ký tự phân tách query/fragment rỗng; không đổi scheme/port/www/path khác rỗng, không decode, không loại fragment. Tính lại 17 đặc trưng sau biến đổi và train lại; group/canonical gốc giữ nguyên. RFC 9110 §4.2.3 ngoại lệ OPTIONS, nguồn không có method và chưa xác minh nhãn sau biến đổi.

## Output & bảo vệ

Bảng tổng theo view/model/train/validation-target: support, nhóm theo lớp, TP/FP/FN/TN, threshold, precision/recall/F1/FPR/AP/ROC-AUC/balanced accuracy, pAUC chuẩn hóa ở FPR≤1%, recall tốt nhất tại FPR≤1% (oracle trên validation đích, không dùng để chọn ngưỡng), quantile score theo lớp. Phân nhóm path rỗng/root/non-root và scheme HTTPS/HTTP theo nhãn, chỉ xuất nếu có ≥30 dòng và ≥5 domain groups; nếu không xuất support hoặc metric. Các thống kê đường ROC và precision–recall lấy theo lưới recall/FPR cố định thay vì lưu score cá nhân. Kết quả chỉ aggregate, đặt output mới, không ghi đè; cần review trước khi công bố. Đồ thị, nếu có, tạo từ aggregate. Không dùng mô hình/điểm/đặc trưng theo từng dòng để lưu ra file.

Cần test synthetic chặn network, xác minh nhóm/split, parser, hash và mapping, V3 idempotent/bảo toàn thành phần, không đọc nhãn test, loại test khỏi fit/evaluate, không đưa test vào output, bảo vệ output nhóm nhỏ, threshold/ties và ràng buộc fit scaler. Khóa validation không thay cohort xác nhận mới độc lập theo thời gian/campaign. Mốc 1% và 100/30 chỉ là quy tắc cũ, không phải đảm bảo FPR vận hành; không có CI trong vòng này nếu chưa thực hiện bootstrap.

### Điều chỉnh sau audit, trước khi fit (xung đột nhãn V3)

Audit thực phát hiện key root-normalized có nhãn phát triển mâu thuẫn. Theo cổng bảo vệ ban đầu, **dừng V3**, không gộp key, tự đổi nhãn hay loại mẫu. Tiếp tục V0/V1/V2 trên input gốc vì original-key conflict vẫn fail closed và các view này không thay chính sách audit/split/nhãn; 12 mô hình và 24 ô validation. Đổi này dựa trên audit an toàn, trước khi fit/xem metric của ablation; không phải chọn theo hiệu năng. Số key xung đột bị suppress nếu dưới 30; không in URL/domain. V3 vẫn được kiểm thử synthetic nhưng chưa chạy thật. Để chạy V3 cần nhóm xác định và phê duyệt chính sách xử lý/đối chiếu nhãn, bảo đảm tách nhóm; không ngầm giả định nhãn đúng.

**Bootstrap:** 200 mẫu lặp miền đăng ký theo cặp trên validation đích, giữ cố định model và threshold; khoảng percentile 95% cho chênh lệch candidate trừ V0 (F1, FPR, recall, ROC-AUC). Đây chỉ là độ bất định lấy mẫu miền đích có điều kiện; không bao phủ biến động huấn luyện, selection hay campaign.
