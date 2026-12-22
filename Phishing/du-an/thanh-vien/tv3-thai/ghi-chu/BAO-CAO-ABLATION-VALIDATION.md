# Ablation URL-only: kết quả validation phát triển

**Trạng thái:** thăm dò, không xác nhận độc lập, không dùng để triển khai. Mã và số liệu được thực thi trên A = PhiUSIIL, B = URL-Phish. Test A/B đã từng xem trước đây; lần này không đánh giá test. Người dùng đã đồng ý công khai báo cáo, JSON và hình ablation tổng hợp; không công khai dataset hoặc URL thô.

## 1. Phạm vi và cổng an toàn

Protocol trước chạy tại [PROTOCOL-ABLATION-VALIDATION.md](PROTOCOL-ABLATION-VALIDATION.md). Hai file đầu vào khớp SHA-256 trước/sau audit; A 235.795, B 116.600 dòng; lần lượt loại 1.392 và 40 URL không hỗ trợ. Split global theo registrable domain, PSL offline, seed 42; duplicate được giữ. Train A 165.882, B 82.995; validation A 34.623, B 17.079. Train/validation được mô hình hóa, **không tính metric trên train**: bảng dưới chỉ là validation, và source-validation còn được dùng để chọn threshold nên không phải ước lượng độc lập.

Audit dùng chuỗi URL cả bốn loại input để kiểm group/collision, song không truy cập trường nhãn của test hay dòng URL không hỗ trợ; đọc CSV vẫn parse toàn bộ dòng/byte, đây không phải cơ chế bảo mật. Không tính đặc trưng, score hay metric test. Không mở URL, không xuất URL/domain hay score từng dòng. Bỏ test A 33.898 và B 16.486 dòng mà không kiểm nhãn. Phát hiện 2.381 key chuẩn hóa root có nhiều original canonical key trên toàn bộ phân vùng (không dùng nhãn test). Trong train/validation có xung đột nhãn ở ít nhất một và dưới 30 key; số chính xác bị suppress. Kiểm key gốc vẫn fail closed nếu mâu thuẫn nhãn.

**V3 bị chặn trước fit**, không xóa hay đổi nhãn. Sau audit và trước xem metric, tiếp tục V0–V2, 12 model và 24 ô validation. Bộ kiểm thử synthetic xác nhận V3 chuẩn hóa idempotent, bảo toàn phần chuỗi không đổi và biểu diễn hai dạng root như nhau; **chưa có invariance/metric V3 trên dữ liệu thật**. Xem collision không tự chứng minh nhãn nào sai. Nhóm cần định nghĩa chính sách và phê duyệt xử lý trước khi chạy V3.

V0 = 17 lexical gốc; V1 = V0 bỏ riêng cờ HTTPS (các cột khác vẫn có thể mang dấu scheme); V2 = 9 đặc trưng hostname, bỏ path/query/port/scheme, không gộp URL hay đổi nhãn. Hai model: RF 150 cây và LinearSVC+StandardScaler. Fit source train; chọn threshold tối đa recall tại FPR ≤1% trên source-validation nếu đủ 100 benign và 30 groups. Ngưỡng trong lần này đều là `validation_max_recall_under_fpr`. Cố định tất cả 12 model và threshold trước khi tính bảng chéo. `RF` score và SVC margin không nên xem là xác suất đã calibration.

## 2. Validation chéo: threshold từ nguồn

Các tỷ lệ sau là số thực trên [0,1], không phải phần trăm; AP phụ thuộc prevalence (A-validation phishing 41,87%; B-validation 12,01%). FPR tính trên benign, recall trên phishing. Target validation dùng nhãn để mô tả, nên thí nghiệm sau khi test cũ đã xem là exploratory chứ không phải test zero-shot xác nhận.

| View | Model | Train → validation | Threshold | FPR | Recall | Precision | F1 | AP | ROC-AUC |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| V0 | RF | A → B | 0.1384 | 0.9375 | 0.9878 | 0.1257 | 0.2231 | 0.1238 | 0.5172 |
| V0 | RF | B → A | 0.6733 | 0.0069 | 0.3517 | 0.9736 | 0.5168 | 0.7873 | 0.7904 |
| V0 | LinearSVC | A → B | -0.6909 | 0.9239 | 0.9868 | 0.1272 | 0.2254 | 0.1869 | 0.4597 |
| V0 | LinearSVC | B → A | 0.1533 | 0.0052 | 0.3129 | 0.9774 | 0.4741 | 0.6495 | 0.5454 |
| V1 | RF | A → B | 0.2436 | 0.9384 | 0.9883 | 0.1257 | 0.2230 | 0.1208 | 0.5041 |
| V1 | RF | B → A | 0.6778 | 0.0067 | 0.3089 | 0.9707 | 0.4686 | 0.7819 | 0.7906 |
| V1 | LinearSVC | A → B | 0.3250 | 0.8944 | 0.9756 | 0.1296 | 0.2288 | 0.2471 | 0.5822 |
| V1 | LinearSVC | B → A | -0.0072 | 0.0017 | 0.3056 | 0.9922 | 0.4672 | 0.7354 | 0.7071 |
| V2 | RF | A → B | 0.8922 | 0.1865 | 0.7426 | 0.3521 | 0.4777 | 0.3255 | 0.8251 |
| V2 | RF | B → A | 0.8058 | 0.0097 | 0.2493 | 0.9486 | 0.3949 | 0.7317 | 0.7316 |
| V2 | LinearSVC | A → B | 0.5272 | 0.0078 | 0.3096 | 0.8444 | 0.4531 | 0.5219 | 0.7964 |
| V2 | LinearSVC | B → A | -0.1255 | 0.0137 | 0.3004 | 0.9406 | 0.4554 | 0.7534 | 0.7337 |

![FPR và recall trên validation chéo](hinh-ablation-validation/ablation-fpr-recall.png)

![AP và ROC-AUC trên validation chéo](hinh-ablation-validation/ablation-ap-auc.png)

### Đối chiếu tại chính validation nguồn (đã chọn threshold trên cùng tập)

| View | Model | Nguồn | Threshold | FPR | Recall | AP | ROC-AUC |
|---|---|---|---:|---:|---:|---:|---:|
| V0 | RF | A | 0.1384 | 0.0084 | 0.9922 | 0.9970 | 0.9965 |
| V0 | RF | B | 0.6733 | 0.0099 | 0.7884 | 0.9028 | 0.9706 |
| V0 | LinearSVC | A | -0.6909 | 0.0087 | 0.9875 | 0.9968 | 0.9960 |
| V0 | LinearSVC | B | 0.1533 | 0.0100 | 0.5353 | 0.8102 | 0.9533 |
| V1 | RF | A | 0.2436 | 0.0086 | 0.9919 | 0.9974 | 0.9970 |
| V1 | RF | B | 0.6778 | 0.0100 | 0.7309 | 0.8826 | 0.9649 |
| V1 | LinearSVC | A | 0.3250 | 0.0100 | 0.6653 | 0.9313 | 0.9327 |
| V1 | LinearSVC | B | -0.0072 | 0.0096 | 0.4739 | 0.7459 | 0.9244 |
| V2 | RF | A | 0.8922 | 0.0099 | 0.4993 | 0.8280 | 0.8087 |
| V2 | RF | B | 0.8058 | 0.0100 | 0.3067 | 0.5699 | 0.8342 |
| V2 | LinearSVC | A | 0.5272 | 0.0100 | 0.2850 | 0.7483 | 0.7357 |
| V2 | LinearSVC | B | -0.1255 | 0.0100 | 0.3281 | 0.5482 | 0.8274 |

## 3. Chênh lệch so với V0: bootstrap ghép cặp theo domain

200 bootstrap registrable-domain có hoàn lại, ghép cùng mẫu cho V0 và candidate; giữ model/threshold cố định. Bảng khoảng percentile 95%, candidate **trừ** V0, đơn vị tỷ lệ (không phải %). Tất cả 200 mẫu đều hợp lệ. Khoảng chỉ mô tả bất định lấy mẫu domain đích có điều kiện; không gồm seed, fit, chọn threshold/model, campaign hay dataset mới. Với 200 lặp, hai đuôi còn thô và nhiều so sánh không được hiệu chỉnh; không coi các khoảng là xác nhận độc lập.

| View | Model | Chiều | ΔFPR [2,5%; 97,5%] | ΔRecall [2,5%; 97,5%] | ΔROC-AUC [2,5%; 97,5%] |
|---|---|---|---|---|---|
| V1 | RF | A → B | [+0.0003; +0.0015] | [-0.0011; +0.0022] | [-0.0209; -0.0059] |
| V1 | RF | B → A | [-0.0009; +0.0006] | [-0.1051; +0.0003] | [-0.0041; +0.0043] |
| V1 | LinearSVC | A → B | [-0.0324; -0.0269] | [-0.0195; -0.0057] | [+0.0996; +0.1464] |
| V1 | LinearSVC | B → A | [-0.0044; -0.0027] | [-0.0136; -0.0022] | [+0.1442; +0.1793] |
| V2 | RF | A → B | [-0.7605; -0.7411] | [-0.3640; -0.1486] | [+0.2686; +0.3397] |
| V2 | RF | B → A | [+0.0016; +0.0047] | [-0.1593; -0.0573] | [-0.0715; -0.0445] |
| V2 | LinearSVC | A → B | [-0.9208; -0.9105] | [-0.7703; -0.5666] | [+0.2306; +0.4175] |
| V2 | LinearSVC | B → A | [+0.0070; +0.0102] | [-0.0635; +0.0520] | [+0.1368; +0.2374] |

## 4. Diễn giải và giới hạn

- A→B: V1 RF FPR 93,84% so với V0 93,75%; V1 LinearSVC giảm từ 92,39% xuống 89,44% nhưng vẫn rất cao. Do đó bỏ *riêng* cờ HTTPS không đủ giải quyết độ lệch. V1 SVC A→A recall giảm từ 98,75% xuống 66,53%, một đánh đổi ngay trên validation dùng chọn threshold.
- A→B: V2 RF FPR 18,65%, recall 74,26%; V2 LinearSVC FPR 0,78%, recall 30,96%. So V0, khoảng bootstrap ΔFPR tương ứng khoảng [−0,7605; −0,7411] và [−0,9208; −0,9105], nhưng recall giảm. Con số FPR dưới 1% của SVC chỉ là quan sát trên B-validation, không phải bảo đảm vận hành hoặc bằng chứng xác nhận. V2 SVC A→A recall chỉ 28,50% tại threshold nguồn; bỏ path/query có thể làm mất tín hiệu hữu ích. Không thể kết luận V2 là model tốt nhất hay nên triển khai.
- B→A không cải thiện đồng nhất: RF V2 recall 24,93% so với V0 35,17%; LinearSVC V2 FPR 1,37% so với V0 0,52% và recall 30,04% so với 31,29%. Kết quả phụ thuộc chiều và model.
- B-validation benign: nhóm path `/` có 9.791 dòng, nhóm path khác rỗng/non-root có 3.633 dòng; V0 và V1 của cả RF/SVC A-trained gắn positive 100% ở cả hai nhóm. Với V2, tỷ lệ tương ứng RF là 20,08% và 11,51%, SVC là 0,76% và 0,66%. Đây là mô tả tương quan theo subgroup, không chứng minh cơ chế nhân quả. V2 không sử dụng path, nhưng các host ở từng subgroup có thể khác nhau; không suy ra biến đổi URL giữ nguyên nhãn/nội dung.
- Ranking và ngưỡng khác nhau: V2 RF A→B ROC-AUC 0,8251 nhưng recall oracle ở FPR ≤1% trên chính B-validation là 0; nhiều score hòa/điểm operating có thể làm ROC ở vùng FPR thấp kém dù AUC toàn miền khá. Oracle được tính từ nhãn validation đích, không phải threshold chọn từ nguồn, không dùng để chọn model hay xem là test.
- Các subgroup dưới 30 dòng hoặc 5 domain bị suppress trực tiếp, nhưng suppression đơn giản không ngăn suy luận từ tổng/phần bù hay đường cong; JSON/biểu đồ cần rà soát quyền riêng tư trước khi chia sẻ. Không có bảo đảm ẩn danh hoặc differential privacy. Split theo domain không đảm bảo độc lập campaign/thời gian, duplicate vẫn được giữ; single seed, AP phụ thuộc prevalence và môi trường đánh giá.

## 5. Bàn giao và bước tiếp theo

1. Runner: `scripts/run_ablation_validation.py` (xác minh hash, output mới, không ghi model). [JSON tổng hợp](KET-QUA-ABLATION-VALIDATION.json) có đủ 24 ô, confusion counts, fixed-grid ROC/PR, subgroup và 16 bootstrap; `scripts/plot_ablation_validation.py` dựng hình từ JSON, không cần đọc dữ liệu. Các output tổng hợp này đã được người dùng đồng ý công khai; không push dữ liệu, URL hoặc output nhạy cảm.
2. Đối soát chính sách collision V3 trong môi trường riêng tư, kiểm nguồn nhãn/quyền và phê duyệt cách xử lý trước fit; không tự loại hoặc gộp bản ghi. Đối chứng root trên fixture không xác minh nhãn hay nội dung thật. P4 pooled/adaptation có nhãn target chưa thực hiện.
3. Freeze câu hỏi, nguồn, model và ngưỡng trước cohort C độc lập theo thời gian/campaign; chưa có hoặc được phép tải C. Đánh giá alert volume, precision theo prevalence thực và FPR/recall với CI nhóm, sau đó mới cân nhắc thử nghiệm vận hành. Test A/B cũ đã xem không thay thế C.

**Môi trường lần chạy:** numpy 1.26.4, scikit-learn 1.9.1, tldextract 5.3.0; RF 150 cây, 2 threads, seed 42, bootstrap 200; thời gian runner 154,11 giây. Toàn suite offline 68 test pass, bao gồm 7 test ablation synthetic (không thay thế kiểm thử ngoài miền hoặc xác nhận vận hành).
