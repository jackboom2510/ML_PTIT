# Protocol thăm dò tiếp: thêm từng nhóm đặc trưng vào hostname

Đăng ký trước khi chạy thí nghiệm mới, sau khi V0–V2 và test A/B cũ đã được xem; do đó tất cả kết quả là **thăm dò**, không phải xác nhận độc lập, không đảm bảo vận hành. Dùng lại hai CSV đã được phê duyệt, hash, parser, split global domain, audit và điều kiện ngưỡng như [protocol trước](PROTOCOL-ABLATION-VALIDATION.md). Audit có đọc URL test để phân nhóm/collision nhưng không truy cập nhãn test; CSV parser vẫn đọc toàn dòng byte. Không trích feature, score hay metric test, không in URL/domain, không mở URL, không tải nguồn mới. Nhãn chuẩn hóa root xung đột: V3 vẫn bị chặn, không đổi nhãn, loại/gộp mẫu hay thay split.

## Thiết kế

Cơ sở tái train cùng seed: V0 17 đặc trưng gốc và V2 9 hostname-only. Các view mới chỉ cộng lần lượt một nhóm vào V2, không tự sửa URL hay nhãn:

- **H+S:** V2 + cờ HTTPS (10 chiều), bỏ port/path/query/fragment.
- **H+P:** V2 + 8 đặc trưng từ `urlsplit(url).path`: độ dài, số `/`, `.`, `-`, ký tự số, ký tự chữ, `%`, entropy (17 chiều); không dùng scheme/port/query/fragment. Path rỗng và `/` vẫn phân biệt, có thể mang artifact nguồn. Không phải V3.
- **H+Q:** V2 + 8 đặc trưng từ query: độ dài, số `&`, `=`, `%`, số chữ số/chữ cái, entropy, cờ query không rỗng (17 chiều); không dùng scheme/port/path/fragment. Chuỗi phân biệt empty query và không có query không được giữ trong cờ này.

Fit 5 view × 2 model × 2 nguồn = **20 model**, RF 150 cây và LinearSVC + scaler; chỉ source-train, chọn threshold source-validation tối đa recall tại FPR ≤1% nếu đủ 100 benign/30 group, ghi fallback; seed 42. Đóng băng tất cả trước khi mô tả 40 ô validation. Tái tạo V0/V2 trên cùng đầu vào, so với output trước để phát hiện sai khác; nếu sai phải giải thích, không tự coi là tái lập. Không score train và không chọn mô hình theo test.

## Phân tích và output

Báo FPR/recall/precision/F1/AP/ROC-AUC, threshold và confusion count, đường ROC/PR lưới cố định, subgroup theo path/scheme và nhãn, suppress nhóm dưới 30 dòng hoặc 5 domain. So H+S/H+P/H+Q với cả V0 và V2 theo cùng model/chiều: Δ điểm phần trăm = 100×(mới−cũ), Δ tương đối % = 100×(mới−cũ)/cũ, không xác định khi cũ bằng 0. Với FPR số âm là giảm lỗi; F1/recall/AP/AUC số dương là tăng metric, không gộp thành một “% cải thiện” chung. So sánh V1/V2 cũ với V0 bằng chính JSON cũ, không pha test với validation.

Bootstrap ghép cặp domain 200 lần (cùng sample cho hai view) cho F1/FPR/recall/ROC-AUC, 48 cặp đầy đủ tính cả source và cross validation; percentile 95%, model/threshold cố định, không tính bất định chọn model, nguồn, thời gian/campaign và huấn luyện. Nhiều phép so sánh sau khi đã xem A/B: chỉ là gợi ý, không điều chỉnh multiple testing, không tuyên bố nhân quả. AP phụ thuộc prevalence; so sánh trên cùng cohort. Chỉ aggregate trong file mới, không ghi đè; suppression không bảo đảm ẩn danh, cần phê duyệt riêng trước khi công khai kết quả mới.
