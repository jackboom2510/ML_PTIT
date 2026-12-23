# So sánh cải thiện và thí nghiệm thành phần URL bổ sung

**Phạm vi:** kết quả thăm dò trên A = PhiUSIIL và B = URL-Phish, chỉ dùng nhãn train/validation trong runner mới; A/B test đã từng được xem trước đó. Không có cohort kiểm định độc lập, không suy ra hiệu năng triển khai. Nội dung và JSON/ảnh mới chỉ lưu trong workspace, cần quyền công khai riêng và review riêng tư trước khi đưa lên GitHub.

<!-- CO-SO-LY-THUYET START -->
## 0. Cơ sở lý thuyết và phương pháp

### 0.1. Bài toán, đơn vị quan sát và nhãn

Một bản ghi là một chuỗi URL được gán nhãn nhị phân: **0 = benign, 1 = phishing**. Đặc trưng URL-only là thông tin suy ra từ chuỗi, không cần truy cập website, DNS, HTML hay nội dung trang. Nhãn được thừa hưởng từ nguồn, không đồng nghĩa website an toàn/vẫn độc hại ở mọi thời điểm; A gốc quy ước 1 = legitimate, 0 = phishing nên đã đảo về nhãn chung, còn B gốc dùng 0 = benign, 1 = phishing. Xem thẻ nguồn [PhiUSIIL tại UCI](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) và [URL-Phish v2 tại Mendeley](https://data.mendeley.com/datasets/65z9twcx3r/2). Dữ liệu có thể có URL trùng hoặc nhiều URL cùng miền; metric chính ở đây tính **theo dòng**, không phải bình quân mỗi domain. Trùng lặp được giữ nên một nhóm nhiều dòng có thể ảnh hưởng mạnh hơn.

URL HTTP(S) có scheme, authority/host, path và query; một trang có HTTPS không tự chứng minh là an toàn. Empty path và `/` có thể tương đương theo quy tắc chuẩn hóa HTTP nhưng có điều kiện; phương thức yêu cầu và nội dung thực không có trong dữ liệu, nên không suy ra mọi cặp đã đổi chuỗi đều giữ nhãn. Không mặc định xóa query, đổi host, đổi HTTP↔HTTPS hay chuẩn hóa các path khác là an toàn. [RFC 3986 §6.2.3](https://www.rfc-editor.org/rfc/rfc3986#section-6.2.3), [RFC 9110 §4.2.3](https://www.rfc-editor.org/rfc/rfc9110#section-4.2.3).

### 0.2. Split domain, ngưỡng và rò rỉ

Chia theo registrable-domain bằng Public Suffix List offline (kể cả private suffix), dùng một seed cho cả A/B. Tỷ lệ 70/15/15 là mục tiêu **theo nhóm**, không phải cam kết theo số dòng hoặc tỷ lệ lớp. Một group không đi qua các tập train/validation/test, kể cả khi xuất hiện ở cả hai nguồn. Nhóm theo domain giúp hạn chế rò rỉ domain, nhưng không chứng minh độc lập theo campaign, kit, chủ thể, thời gian hay hosting; private suffix và dữ liệu PSL cũng ảnh hưởng kết quả. Duplicate trong một partition vẫn được giữ.

Mỗi model chỉ học trên train của nguồn; `StandardScaler` thuộc pipeline của LinearSVC và chỉ `fit` trên source train. Validation nguồn chọn threshold trên các ranh giới score, giữ điểm hòa cùng nhóm, tối đa recall với FPR ≤1% nếu đủ 100 benign và 30 nhóm benign. Nếu không có bằng chứng đủ hoặc không có ngưỡng hữu hạn phù hợp, code dùng fallback có ghi lại; không thể mặc định fallback đáp ứng 1%. Các ngưỡng có trong lần chạy được chọn tại validation nguồn, rồi giữ cố định khi mô tả validation đích. Kết quả source-validation có thiên lệch lạc quan vì cùng dữ liệu chọn ngưỡng và báo điểm; validation đích dùng nhãn để mô tả sau khi test A/B từng được xem nên không phải kiểm định xác nhận. [DomainBed: model selection](https://arxiv.org/abs/2007.01434).

### 0.3. Đặc trưng và mô hình

- **V0** có 17 đặc trưng lexical: độ dài URL/host/path/query, chữ số/chữ cái, dấu câu, cờ HTTPS và entropy ký tự của chuỗi. V1 chỉ bỏ cờ HTTPS; các đặc trưng khác vẫn có thể mã hóa scheme/path gián tiếp. **V2** chỉ có chín số đo hostname. **H+S/H+P/H+Q** lần lượt thêm cờ HTTPS, mô tả path hoặc query vào V2; chỉ thêm một nhóm trong từng thí nghiệm và giữ nguyên nhãn/dòng. Không được đồng nhất H+P với V3 chuẩn hóa root.
- **Entropy ký tự** của một chuỗi được tính `H = −Σ p(c) log₂ p(c)` với `p(c)` là tần suất ký tự trong chính chuỗi; đó chỉ là thước đo độ đa dạng ký tự, không phải entropy bảo mật, không tự chứng minh URL độc hại. Các feature không quan sát nội dung website.
- **Random Forest (RF)** gộp nhiều cây quyết định, mỗi cây học từ mẫu bootstrap và một tập đặc trưng ứng viên ngẫu nhiên ở các nút; phân chia giảm độ hỗn tạp theo cấu hình thư viện. Điểm của RF là trung bình tỷ lệ lớp ở các lá, không tự động là xác suất đã hiệu chỉnh trên nguồn mới. Ở đây dùng 150 cây và seed 42; quan trọng là cờ HTTPS/path có thể trở thành shortcut liên quan cách thu thập, không nhất thiết là nguyên nhân phishing. [scikit-learn RF](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html).
- **LinearSVC** tạo score tuyến tính `f(x)=w·x+b` sau chuẩn hóa và dùng hàm mất mát margin. Với nhãn `y∈{−1,+1}`, một dạng khái quát của mục tiêu L2/squared-hinge là `½||w||² + CΣ max(0,1−y f(x))²`; chi tiết xử lý intercept/solver theo `liblinear` của phiên bản thư viện. Margin không phải xác suất. Threshold được chọn riêng, không nhất thiết bằng 0. [scikit-learn LinearSVC](https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html).

### 0.4. Chỉ số, ngưỡng và prevalence

Với phishing là lớp dương: TP = phishing được báo, FN = phishing bị bỏ sót, FP = benign bị báo nhầm, TN = benign không bị báo. Do đó `recall = TP/(TP+FN)`, `FPR = FP/(FP+TN)`, `precision = TP/(TP+FP)` và `F1 = 2TP/(2TP+FP+FN)`; mẫu số bằng 0 được xử lý theo quy ước thư viện. Accuracy một mình dễ gây hiểu nhầm khi lớp mất cân bằng. FPR là tỷ lệ trong **nhóm benign**, không phải tỷ lệ sai trên mọi URL; recall là tỷ lệ trong **nhóm phishing**. Threshold thay đổi cả hai.

ROC-AUC tổng hợp thứ hạng score trên toàn bộ dải FPR; AUC cao không bảo đảm recall cao tại vùng FPR ≤1%. Average precision (AP) là tổng các mức precision có trọng số theo phần tăng recall, **không mặc định bằng** diện tích hình thang PR-AUC; AP và precision phụ thuộc tỷ lệ lớp dương. Chỉ số partial AUC chuẩn hóa theo scikit-learn tại FPR≤1% khác AUC toàn miền; mức ngẫu nhiên chuẩn hóa là 0,5, không phải 0. Lưới ROC/PR và recall oracle trên validation đích trong JSON là mô tả dùng nhãn đích, không phải threshold chọn từ nguồn. [scikit-learn AP](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html), [ROC-AUC](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html), [Saito & Rehmsmeier, 2015](https://doi.org/10.1371/journal.pone.0118432).

Với prevalence giả định `π`, nếu TPR và FPR giữ nguyên, `precision = π·TPR / (π·TPR + (1−π)·FPR)`. Ví dụ **chỉ để minh họa**: π=1%, TPR=90%, FPR=1% cho khoảng 90 TP, 99 FP trên 10.000 URL và precision ≈47,62%. Không phải dự báo vận hành: khi đổi nguồn hoặc thời gian, cả TPR/FPR cũng có thể đổi. Điểm số/hiệu chỉnh xác suất, chọn threshold và thiết kế lượng cảnh báo là ba vấn đề liên quan nhưng không đồng nhất. [scikit-learn calibration](https://scikit-learn.org/stable/modules/calibration.html).

### 0.5. Dataset shift, độ lệch phân bố và bootstrap

Khác `P(Y)` là thay đổi prevalence; khác `P(X|Y)` là thay đổi phân bố đặc trưng theo lớp; khác `P(Y|X)` có thể liên quan concept shift hoặc quy trình gán nhãn. Các hiện tượng có thể cùng xảy ra; EDA hai nguồn không phân định duy nhất cơ chế. Tương quan feature–nhãn, impurity importance và chênh lệch subgroup không tự chứng minh quan hệ nhân quả. [Arp và cộng sự, 2022](https://www.usenix.org/conference/usenixsecurity22/presentation/arp); [Geirhos và cộng sự, shortcut learning](https://arxiv.org/abs/2004.07780).

Phần EDA dưới dùng **Jensen–Shannon divergence** theo log₂ trên histogram phân loại cố định, `JS(P,Q)=½ KL(P||M)+½ KL(Q||M)`, `M=(P+Q)/2`; mỗi hạng có xác suất 0 đóng góp 0. Chỉ số đối xứng nằm trong [0,1] bit: 0 là cùng tỷ trọng trên *các bin đã chọn*, 1 là không chồng lấp trên các bin. Đây là divergence, **không phải p-value, khoảng tin cậy hay độ chính xác**; có thể đổi khi đổi bin. EDA chia theo nhãn dùng nhãn validation đích và mang tính hậu nghiệm.

Bootstrap trong thí nghiệm lấy lại **domain groups** có hoàn lại và dùng cùng các group cho hai view; tính Δ candidate trừ baseline. Khoảng percentile 95% từ 200 mẫu lặp là khá thô và chỉ biểu diễn biến động lấy mẫu group đích khi model/ngưỡng đã cố định; không bao phủ uncertainty huấn luyện, lựa chọn sau quan sát, source mới hay campaign/time shift. Nhiều phép so sánh không được hiệu chỉnh và không tạo ra kiểm chứng độc lập. [scikit-learn permutation importance: giới hạn diễn giải feature](https://scikit-learn.org/stable/modules/permutation_importance.html).

<!-- CO-SO-LY-THUYET END -->

## 1. Cách tính “phần trăm cải thiện”

Với metric cũ `x` và mới `y`, **chênh lệch điểm phần trăm** = `(y − x) × 100`; **thay đổi tương đối** = `(y − x)/x × 100%` (không xác định nếu `x=0`). Bảng ghi **điểm phần trăm / % tương đối**; mọi chênh lệch tính từ giá trị chưa làm tròn, nên phép trừ hai số đã hiển thị có thể lệch 0,01 điểm. FPR thấp hơn tốt hơn, nên dấu âm là giảm false positive; recall, F1, AP và AUC cao hơn thường tốt hơn, dấu dương là tăng metric. Một metric cải thiện không đồng nghĩa toàn bộ mô hình tốt hơn; lưu ý đánh đổi và nguồn gốc mẫu.

Ví dụ V2 LinearSVC A→B: FPR 92,39% → 0,78% là **−91,61 điểm phần trăm**, hay **giảm 99,16% tương đối**; recall lại giảm từ 98,68% xuống 30,96% (−67,72 điểm phần trăm). Không gọi 99,16% là mức cải thiện chung.

### Kết quả cũ V1/V2 so với V0, cùng model và validation đích

Bảng dùng trực tiếp JSON ablation trước, không so kết quả test với validation. Mỗi ô thay đổi = **điểm phần trăm / % tương đối**.

| Model | Chiều | Biến thể | FPR cũ → mới | Δ FPR | Recall cũ → mới | Δ Recall | F1 cũ → mới | Δ F1 |
|---|---|---|---|---|---|---|---|---|
| RF | A → B | V1 | 93.75% → 93.84% | +0.09 / +0.09% | 98.78% → 98.83% | +0.05 / +0.05% | 22.31% → 22.30% | -0.01 / -0.03% |
| RF | A → B | V2 | 93.75% → 18.65% | -75.10 / -80.11% | 98.78% → 74.26% | -24.52 / -24.83% | 22.31% → 47.77% | +25.46 / +114.14% |
| RF | B → A | V1 | 0.69% → 0.67% | -0.01 / -2.17% | 35.17% → 30.89% | -4.28 / -12.18% | 51.68% → 46.86% | -4.81 / -9.31% |
| RF | B → A | V2 | 0.69% → 0.97% | +0.29 / +42.03% | 35.17% → 24.93% | -10.24 / -29.11% | 51.68% → 39.49% | -12.19 / -23.59% |
| LinearSVC | A → B | V1 | 92.39% → 89.44% | -2.95 / -3.19% | 98.68% → 97.56% | -1.12 / -1.14% | 22.54% → 22.88% | +0.34 / +1.50% |
| LinearSVC | A → B | V2 | 92.39% → 0.78% | -91.61 / -99.16% | 98.68% → 30.96% | -67.72 / -68.63% | 22.54% → 45.31% | +22.77 / +101.01% |
| LinearSVC | B → A | V1 | 0.52% → 0.17% | -0.35 / -66.67% | 31.29% → 30.56% | -0.74 / -2.36% | 47.41% → 46.72% | -0.69 / -1.45% |
| LinearSVC | B → A | V2 | 0.52% → 1.37% | +0.84 / +161.90% | 31.29% → 30.04% | -1.25 / -3.99% | 47.41% → 45.54% | -1.87 / -3.94% |

Theo chiều B→A, V2 làm FPR RF tăng tương đối 42,03% và FPR LinearSVC tăng 161,90% từ nền nhỏ; recall/F1 đều giảm. Vì vậy không thể nói hostname-only cải thiện nhất quán ở hai chiều. AP và ROC-AUC cho từng ô nằm ở báo cáo/JSON trước; AP phụ thuộc prevalence.

<!-- EDA-CHI-TIET START -->
## 1A. EDA chi tiết: chất lượng, cấu trúc và dịch chuyển A/B

**Nguồn và giới hạn tái tạo:** phần này chỉ tổng hợp lại `lexical_summary` train/validation từ [JSON chẩn đoán cũ](KET-QUA-CHAN-DOAN-CHEO-DATASET.json) và subgroup validation từ [JSON thí nghiệm thành phần](KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json), cả hai cùng hash đầu vào. File chẩn đoán cũ cũng chứa số liệu test từng được xem; script nạp file aggregate nhưng **lọc bỏ các dòng test**, không tính lại test hoặc đọc CSV trong bước bổ sung này. Nguồn A/môi trường tạm của lần chạy trước không còn trong phiên hiện tại, nên không tuyên bố vừa kiểm tra lại dữ liệu gốc hay tạo phân vị mới. Script [build_eda_component_summary.py](../scripts/build_eda_component_summary.py) tạo [JSON EDA dẫn xuất](hinh-eda-thanh-phan/EDA-THANH-PHAN-AGGREGATE.json) và hai hình từ aggregate, không mở URL hay tải dữ liệu.

### 1A.1. Cỡ mẫu, mất cân bằng và domain

| Nguồn | Tập | Benign | Phishing | Tổng dòng | Phishing / tổng | Nhóm benign | Nhóm phishing |
|---|---|---:|---:|---:|---:|---:|---:|
| A | train | 94,562 | 71,320 | 165,882 | 42.99% | 92,478 | 45,869 |
| A | validation | 20,128 | 14,495 | 34,623 | 41.87% | 19,839 | 9,844 |
| B | train | 69,910 | 13,085 | 82,995 | 15.77% | 60,643 | 4,849 |
| B | validation | 15,028 | 2,051 | 17,079 | 12.01% | 13,017 | 1,045 |

Số group ở hai lớp không cộng được thành tổng group vì một domain có thể chứa cả hai nhãn. Ví dụ B-train phishing có 13.085 dòng nhưng 4.849 domain groups: trung bình theo lớp khoảng 2,70 dòng/group; đây không chứng minh mọi group có cùng kích thước. B-validation có 12,01% phishing, thấp hơn A-validation 41,87%; vì thế precision/AP/F1 giữa hai đích chịu ảnh hưởng prevalence khác nhau, trong khi FPR có mẫu số là benign. Việc tỷ lệ lệch giữa train/validation cũng phù hợp với split theo group không stratify theo dòng, không đủ để kết luận nguyên nhân duy nhất.

Các kiểm tra cũ loại 1.392 URL không hỗ trợ từ A và 40 từ B; sau loại tương ứng 234.403 và 116.560 dòng. Audit cũ trên **toàn bộ phân vùng**, gồm test, ghi 595 canonical URL và 7.135 domain groups xuất hiện ở cả A/B, 2.604 duplicate rows toàn cục; split toàn cục giữ cùng group cùng partition. Các con số overlap này là chất lượng dữ liệu đã quan sát trước, không phải chỉ số EDA train-only mới và không chứng minh độc lập theo campaign. Bộ parser offline từ chối một số dạng như IP/credential/host không hợp lệ; kết quả không đại diện các URL đã loại.

### 1A.2. Phân bố path, HTTPS, query và độ dài

Tỷ lệ tính theo **từng lớp**; `path khác rỗng = chỉ / + non-root`. Root `/` không có nghĩa là toàn URL không có query. Độ dài là số ký tự chuỗi theo Python, không phải byte mạng; bảng chỉ có trung vị, không có IQR/p95.

| Nguồn | Tập | Lớp | Số dòng | HTTPS | Path rỗng | Chỉ `/` | Non-root | Query không rỗng | Trung vị URL | Trung vị path |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | train | benign | 94,562 | 100.00% | 100.00% | 0.00% | 0.00% | 0.00% | 27 | 0 |
| A | train | phishing | 71,320 | 48.53% | 40.57% | 33.80% | 25.64% | 5.89% | 34 | 1 |
| A | validation | benign | 20,128 | 100.00% | 100.00% | 0.00% | 0.00% | 0.00% | 27 | 0 |
| A | validation | phishing | 14,495 | 50.42% | 39.16% | 30.00% | 30.85% | 4.73% | 35 | 1 |
| B | train | benign | 69,910 | 34.84% | 10.99% | 65.79% | 23.22% | 1.98% | 26 | 1 |
| B | train | phishing | 13,085 | 92.52% | 7.12% | 38.46% | 54.42% | 14.89% | 38 | 6 |
| B | validation | benign | 15,028 | 35.41% | 10.67% | 65.15% | 24.17% | 1.90% | 26 | 1 |
| B | validation | phishing | 2,051 | 89.08% | 9.95% | 25.21% | 64.85% | 15.70% | 37 | 7 |

![EDA phân bố path theo nguồn và lớp trên train](hinh-eda-thanh-phan/eda-path-train.svg)

![EDA HTTPS và query theo nguồn và lớp trên train](hinh-eda-thanh-phan/eda-https-query-train.svg)

- **A-train benign**: 100% HTTPS và 100% path rỗng; **B-train benign**: 34,84% HTTPS và 89,01% path khác rỗng. Cùng một nhãn nhưng biểu diễn rất khác nhau. Trên A-train phishing, HTTPS là 48,53%; B-train phishing là 92,52% — quan hệ HTTPS với nhãn đảo chiều giữa hai nguồn. Đây là dấu hiệu shortcut có thể xảy ra, không chứng minh HTTPS gây lỗi hoặc nhãn sai.
- A-train phishing có query không rỗng 5,89%; B-validation phishing 15,70%, tăng 9,81 điểm phần trăm. Trong khi B-validation benign chỉ 1,90% có query. Chênh lệch gợi ý query có thông tin trong hai nguồn này, nhưng **không** chứng minh query tổng quát hoặc tác động nhân quả. Tần suất và nội dung query là hai thứ khác nhau; EDA này không xuất tên/tham số query.
- B-train phishing có trung vị URL 38 ký tự và path 6; A-train phishing lần lượt 34 và 1. Một trung vị không cho biết phân tán hay đuôi dài; không suy ra histogram, p95 hay kiểm định từ hai con số đó. Bảng ở trên cũng không tách root có query/không query.

### 1A.3. Định lượng dịch chuyển theo lớp: JS divergence

So sánh `source train` với `target validation` **cùng nhãn**. Path có 3 bin `rỗng / chỉ / / non-root`; scheme có 2 bin `HTTP / HTTPS`; query có 2 bin `rỗng / không rỗng`. Các bin này được tính từ tỷ lệ aggregate đã có, không có raw URL. Target validation có nhãn: đây là EDA sau quan sát, không phải lựa chọn zero-shot trên cohort chưa biết. JS thấp chỉ có nghĩa là tỷ trọng trong vài bin này gần nhau; không khẳng định các đặc trưng khác giống nhau.

| Train → validation | Lớp | JS path (bit) | JS scheme (bit) | JS query (bit) |
|---|---|---:|---:|---:|
| A → A | benign | 0.0000 | 0.0000 | 0.0000 |
| A → A | phishing | 0.0026 | 0.0003 | 0.0005 |
| A → B | benign | 0.7468 | 0.4387 | 0.0095 |
| A → B | phishing | 0.1397 | 0.1470 | 0.0186 |
| B → A | benign | 0.7415 | 0.4443 | 0.0100 |
| B → A | phishing | 0.1156 | 0.1708 | 0.0220 |
| B → B | benign | 0.0001 | 0.0000 | 0.0000 |
| B → B | phishing | 0.0150 | 0.0026 | 0.0001 |

Ở benign, A-train→B-validation có JS path **0,7468 bit** và scheme **0,4387 bit**, so với 0 theo ba bin tương ứng A-train→A-validation; ở phishing cùng chiều, hai JS là **0,1397** và **0,1470**. Khác biệt theo lớp và theo chiều phù hợp với giả thuyết lệch format; không phải kiểm định giả thuyết hoặc số đo tác động nhân quả. JS query A→B benign là 0,0095, nhưng tỷ trọng query thấp không có nghĩa query không quan trọng tại operating point FPR nhỏ. Các bin được xác định sau khi tập A/B đã được xem, và không có khoảng tin cậy cho JS.

### 1A.4. Liên hệ EDA với lỗi theo nhóm benign trên B-validation

Trong B-validation benign có 1.604 dòng path rỗng, 9.791 dòng chỉ `/`, 3.633 dòng non-root; 9.707 dòng HTTP và 5.321 dòng HTTPS. Các nhóm này đều đáp ứng ngưỡng suppress ≥30 dòng và ≥5 domains trong output cũ. Bảng sau là tỷ lệ **dự đoán phishing** trong từng subgroup benign của model train A, với threshold chọn trên A-validation: tức FPR có điều kiện trong từng subgroup, không phải FPR tổng.

| Model | View | Path rỗng | Chỉ `/` | Non-root | HTTP | HTTPS |
|---|---|---:|---:|---:|---:|
| RF | V0 | 41.46% | 100.00% | 100.00% | 100.00% | 82.35% |
| RF | V2 | 26.12% | 20.08% | 11.51% | 16.62% | 22.36% |
| RF | H+S | 48.00% | 77.41% | 69.69% | 100.00% | 22.06% |
| RF | H+P | 20.20% | 100.00% | 100.00% | 96.12% | 83.03% |
| RF | H+Q | 26.12% | 20.73% | 17.01% | 19.02% | 22.95% |
| LinearSVC | V0 | 28.68% | 100.00% | 100.00% | 100.00% | 78.50% |
| LinearSVC | V2 | 1.18% | 0.76% | 0.66% | 0.79% | 0.75% |
| LinearSVC | H+S | 29.30% | 70.52% | 66.42% | 100.00% | 1.52% |
| LinearSVC | H+P | 1.25% | 100.00% | 100.00% | 95.47% | 78.50% |
| LinearSVC | H+Q | 1.18% | 1.48% | 6.47% | 3.34% | 1.41% |

V0 và H+P đều gắn phishing 100% benign ở hai subgroup path có nội dung; V2 giảm mạnh ở các subgroup đó. H+S dự đoán phishing 100% benign HTTP cho cả hai model; nhưng scheme, path, hostname và nguồn có thể tương quan, nên bảng không chứng minh chỉ scheme hay path gây lỗi. Ở H+Q, LinearSVC gắn phishing 6,47% benign non-root, so với 0,66% ở V2; tỷ lệ chung H+Q 2,66% khác tỷ lệ subgroup vì trọng số các subgroup khác nhau. Không dùng thông tin này để chọn lại threshold hoặc mở test.

### 1A.5. Còn thiếu gì để gọi là EDA đầy đủ?

Từ aggregate hiện có **không thể** tái tạo histogram độ dài, IQR/p95, tương quan giữa các feature ở cùng dòng, ma trận path×scheme×query, số URL/campaign theo domain, thời gian thu thập, tần suất domain mới, hay kiểm chứng nhãn/nội dung. Không nội suy các con số đó từ trung vị hay tần suất biên. Để phân tích thêm cần người dùng cấp lại A đúng hash và môi trường tương thích; đăng ký protocol riêng, chỉ dùng dữ liệu được phép, kiểm group nhỏ và không xuất URL/domain thô. Cohort C độc lập vẫn cần được chốt riêng.
<!-- EDA-CHI-TIET END -->

## 2. Ba thực nghiệm mới: tách nhóm đặc trưng

Protocol đã ghi trước lần chạy: [PROTOCOL-THUC-NGHIEM-THANH-PHAN-VALIDATION.md](PROTOCOL-THUC-NGHIEM-THANH-PHAN-VALIDATION.md).

- **H+S:** V2 (hostname) cộng một cờ HTTPS.
- **H+P:** V2 cộng tám đặc trưng path; không dùng scheme/query/port/fragment. Path rỗng và `/` vẫn khác nhau, do đó có thể tái tạo shortcut.
- **H+Q:** V2 cộng tám đặc trưng query; không dùng scheme/path/port/fragment.

Không sửa URL hay nhãn, không gộp mẫu. V3 chuẩn hóa root **vẫn bị chặn** vì xung đột nhãn; ba biến thể này không phải V3. Cùng hai file/hash/split global domain seed 42; parser URL và tính group offline. Audit đọc chuỗi URL test để kiểm partition/collision nhưng không truy cập trường nhãn test; CSV parser vẫn parse toàn bộ dòng, không phải khóa bảo mật. Không trích feature hoặc score test. Chỉ fit source train, chọn threshold trên source validation; 20 model RF 150 cây/LinearSVC, 40 ô validation, 48 cặp bootstrap. Tái fit V0/V2 khớp toàn bộ ô trước trong sai số số học `1e−12` (có sai khác dấu phẩy động rất nhỏ); test không được đánh giá lại.

### Số liệu validation chéo (đơn vị %)

Threshold chọn tại validation nguồn theo FPR ≤1% nếu đủ mẫu/nhóm; không bảo đảm FPR ở đích. F1/AP/AUC chuyển sang thang 0–100 để cùng đơn vị bảng; AP không phải accuracy và phụ thuộc tỷ lệ lớp. B-validation 12,01% phishing; A-validation 41,87%.

| View | Model | Train → validation | Threshold | FPR | Recall | Precision | F1 | AP | ROC-AUC |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| V0 | RF | A → B | 0.1384 | 93.75% | 98.78% | 12.57% | 22.31% | 12.38% | 51.72% |
| V0 | RF | B → A | 0.6733 | 0.69% | 35.17% | 97.36% | 51.68% | 78.73% | 79.04% |
| V0 | LinearSVC | A → B | -0.6909 | 92.39% | 98.68% | 12.72% | 22.54% | 18.69% | 45.97% |
| V0 | LinearSVC | B → A | 0.1533 | 0.52% | 31.29% | 97.74% | 47.41% | 64.95% | 54.54% |
| V2 | RF | A → B | 0.8922 | 18.65% | 74.26% | 35.21% | 47.77% | 32.55% | 82.51% |
| V2 | RF | B → A | 0.8058 | 0.97% | 24.93% | 94.86% | 39.49% | 73.17% | 73.16% |
| V2 | LinearSVC | A → B | 0.5272 | 0.78% | 30.96% | 84.44% | 45.31% | 52.19% | 79.64% |
| V2 | LinearSVC | B → A | -0.1255 | 1.37% | 30.04% | 94.06% | 45.54% | 75.34% | 73.37% |
| H+S | RF | A → B | 0.7756 | 72.40% | 76.16% | 12.55% | 21.55% | 11.76% | 50.25% |
| H+S | RF | B → A | 0.7295 | 3.20% | 26.44% | 85.62% | 40.41% | 61.76% | 56.86% |
| H+S | LinearSVC | A → B | 0.2904 | 65.13% | 37.84% | 7.35% | 12.30% | 19.03% | 38.92% |
| H+S | LinearSVC | B → A | 0.0825 | 1.85% | 27.56% | 91.48% | 42.36% | 61.85% | 49.28% |
| H+P | RF | A → B | 0.7057 | 91.48% | 98.20% | 12.78% | 22.61% | 12.52% | 52.29% |
| H+P | RF | B → A | 0.6733 | 0.53% | 30.59% | 97.67% | 46.59% | 79.64% | 79.78% |
| H+P | LinearSVC | A → B | 0.0224 | 89.46% | 97.71% | 12.97% | 22.90% | 27.16% | 76.69% |
| H+P | LinearSVC | B → A | 0.1063 | 0.60% | 33.78% | 97.61% | 50.19% | 80.55% | 78.22% |
| H+Q | RF | A → B | 0.8858 | 20.41% | 82.25% | 35.49% | 49.58% | 33.92% | 84.33% |
| H+Q | RF | B → A | 0.7944 | 0.97% | 26.40% | 95.15% | 41.33% | 73.94% | 73.84% |
| H+Q | LinearSVC | A → B | 0.5084 | 2.66% | 43.93% | 69.31% | 53.77% | 57.28% | 83.56% |
| H+Q | LinearSVC | B → A | -0.0416 | 0.85% | 28.95% | 96.06% | 44.49% | 76.28% | 74.06% |

![FPR và recall theo biến thể](hinh-thuc-nghiem-thanh-phan/component-fpr-recall.png)

![F1 và AP theo biến thể](hinh-thuc-nghiem-thanh-phan/component-f1-ap.png)

### Thay đổi mới so với V2, cùng model/chiều

Mỗi ô là **điểm phần trăm / % tương đối**; tăng FPR là xấu, ngay cả khi F1 hoặc recall tăng.

| Model | Chiều | View | Δ FPR | Δ Recall | Δ F1 | Δ AP | Δ ROC-AUC |
|---|---|---|---|---|---|---|---|
| RF | A → B | H+S | +53.75 / +288.19% | +1.90 / +2.56% | -26.21 / -54.88% | -20.79 / -63.86% | -32.27 / -39.10% |
| RF | A → B | H+P | +72.83 / +390.47% | +23.94 / +32.24% | -25.15 / -52.66% | -20.03 / -61.53% | -30.22 / -36.62% |
| RF | A → B | H+Q | +1.76 / +9.42% | +8.00 / +10.77% | +1.82 / +3.80% | +1.37 / +4.19% | +1.81 / +2.19% |
| RF | B → A | H+S | +2.23 / +228.57% | +1.51 / +6.06% | +0.92 / +2.33% | -11.41 / -15.59% | -16.30 / -22.28% |
| RF | B → A | H+P | -0.45 / -45.92% | +5.66 / +22.69% | +7.10 / +17.98% | +6.47 / +8.84% | +6.62 / +9.05% |
| RF | B → A | H+Q | -0.00 / -0.51% | +1.46 / +5.87% | +1.84 / +4.66% | +0.77 / +1.06% | +0.68 / +0.92% |
| LinearSVC | A → B | H+S | +64.35 / +8265.81% | +6.87 / +22.20% | -33.01 / -72.85% | -33.16 / -63.53% | -40.72 / -51.13% |
| LinearSVC | A → B | H+P | +88.68 / +11390.60% | +66.75 / +215.59% | -22.40 / -49.45% | -25.03 / -47.95% | -2.96 / -3.71% |
| LinearSVC | A → B | H+Q | +1.88 / +241.03% | +12.97 / +41.89% | +8.47 / +18.69% | +5.09 / +9.75% | +3.92 / +4.92% |
| LinearSVC | B → A | H+S | +0.48 / +35.27% | -2.48 / -8.27% | -3.18 / -6.99% | -13.50 / -17.91% | -24.09 / -32.83% |
| LinearSVC | B → A | H+P | -0.77 / -56.36% | +3.73 / +12.42% | +4.64 / +10.20% | +5.21 / +6.91% | +4.85 / +6.61% |
| LinearSVC | B → A | H+Q | -0.51 / -37.45% | -1.10 / -3.65% | -1.05 / -2.31% | +0.94 / +1.25% | +0.70 / +0.95% |

### Kiểm tra trên validation nguồn đã chọn threshold

Đây **không phải** đánh giá độc lập, vì source-validation vừa dùng để chọn threshold. Bảng chỉ giúp thấy khả năng phù hợp nguồn và ngưỡng; toàn bộ ô và subgroup có trong JSON.

| View | Model | Nguồn | Threshold | FPR | Recall | F1 | AP | ROC-AUC |
|---|---|---|---:|---:|---:|---:|---:|---:|
| V0 | RF | A | 0.1384 | 0.84% | 99.22% | 99.03% | 99.70% | 99.65% |
| V0 | RF | B | 0.6733 | 0.99% | 78.84% | 84.73% | 90.28% | 97.06% |
| V0 | LinearSVC | A | -0.6909 | 0.87% | 98.75% | 98.77% | 99.68% | 99.60% |
| V0 | LinearSVC | B | 0.1533 | 1.00% | 53.53% | 66.57% | 81.02% | 95.33% |
| V2 | RF | A | 0.8922 | 0.99% | 49.93% | 66.00% | 82.80% | 80.87% |
| V2 | RF | B | 0.8058 | 1.00% | 30.67% | 44.45% | 56.99% | 83.42% |
| V2 | LinearSVC | A | 0.5272 | 1.00% | 28.50% | 43.88% | 74.83% | 73.57% |
| V2 | LinearSVC | B | -0.1255 | 1.00% | 32.81% | 46.83% | 54.82% | 82.74% |
| H+S | RF | A | 0.7756 | 1.00% | 85.28% | 91.37% | 96.51% | 96.09% |
| H+S | RF | B | 0.7295 | 0.99% | 40.81% | 55.12% | 68.06% | 89.13% |
| H+S | LinearSVC | A | 0.2904 | 1.00% | 69.04% | 81.02% | 92.41% | 90.50% |
| H+S | LinearSVC | B | 0.0825 | 0.99% | 37.01% | 51.30% | 67.58% | 91.87% |
| H+P | RF | A | 0.7057 | 1.00% | 68.38% | 80.56% | 89.03% | 87.11% |
| H+P | RF | B | 0.6733 | 1.00% | 66.65% | 76.63% | 85.31% | 95.12% |
| H+P | LinearSVC | A | 0.0224 | 0.99% | 66.08% | 78.92% | 87.51% | 84.25% |
| H+P | LinearSVC | B | 0.1063 | 1.00% | 38.37% | 52.68% | 76.73% | 93.58% |
| H+Q | RF | A | 0.8858 | 1.00% | 51.27% | 67.17% | 83.30% | 81.31% |
| H+Q | RF | B | 0.7944 | 1.00% | 34.13% | 48.26% | 65.00% | 89.10% |
| H+Q | LinearSVC | A | 0.5084 | 1.00% | 32.13% | 48.13% | 76.17% | 74.68% |
| H+Q | LinearSVC | B | -0.0416 | 1.00% | 40.22% | 54.53% | 63.80% | 87.63% |

## 3. Bootstrap: biến thể mới so với V2

Ghép cặp theo registrable domain, 200 mẫu lặp, model/threshold cố định; tất cả 200 mẫu hợp lệ ở mỗi cặp. Bảng là khoảng percentile 95% cho **chênh lệch điểm phần trăm** (candidate − V2), chỉ các ô validation chéo. Hai đuôi với 200 lặp còn thô; không bao gồm bất định chọn mô hình/threshold, huấn luyện, dataset mới, thời gian hoặc campaign; nhiều so sánh không hiệu chỉnh. Đây không phải xác nhận độc lập hay bằng chứng nhân quả.

| Model | Chiều | View | Δ FPR [2,5%; 97,5%] (điểm %) | Δ Recall [2,5%; 97,5%] (điểm %) | Δ F1 [2,5%; 97,5%] (điểm %) |
|---|---|---|---|---|---|
| RF | A → B | H+S | [+52.29; +54.79] | [+1.00; +3.01] | [-29.35; -22.15] |
| RF | B → A | H+S | [+2.02; +2.43] | [-0.89; +4.22] | [-2.03; +4.11] |
| LinearSVC | A → B | H+S | [+62.74; +65.53] | [+4.75; +9.78] | [-42.77; -23.86] |
| LinearSVC | B → A | H+S | [+0.38; +0.57] | [-3.61; -1.47] | [-4.46; -2.00] |
| RF | A → B | H+P | [+71.74; +73.93] | [+14.39; +35.46] | [-30.43; -18.51] |
| RF | B → A | H+P | [-0.57; -0.33] | [+2.10; +8.32] | [+2.79; +10.43] |
| LinearSVC | A → B | H+P | [+88.10; +89.21] | [+55.59; +76.35] | [-37.33; -7.19] |
| LinearSVC | B → A | H+P | [-0.90; -0.67] | [-2.61; +9.40] | [-2.59; +10.83] |
| RF | A → B | H+Q | [+1.52; +1.99] | [+1.84; +18.33] | [-1.22; +7.55] |
| RF | B → A | H+Q | [-0.05; +0.04] | [+0.54; +2.62] | [+0.65; +3.30] |
| LinearSVC | A → B | H+Q | [+1.62; +2.11] | [+5.42; +22.47] | [-1.06; +17.69] |
| LinearSVC | B → A | H+Q | [-0.61; -0.43] | [-3.41; +0.49] | [-3.91; +0.86] |

## 4. Đọc kết quả và giới hạn

1. **H+Q, A→B:** so với V2, RF recall 74,26% → 82,25% (+8,00 điểm phần trăm), FPR 18,65% → 20,41% (+1,76 điểm), F1 47,77% → 49,58%. Với LinearSVC, recall 30,96% → 43,93% (+12,97 điểm; +41,89% tương đối), F1 45,31% → 53,77% (+18,69% tương đối), nhưng FPR 0,78% → 2,66% (+1,88 điểm; +241,03% tương đối). Khoảng bootstrap ghép cặp cho SVC A→B là Δrecall [+5,42; +22,47] điểm, ΔFPR [+1,62; +2,11] điểm; ΔF1 [−1,06; +17,69] điểm còn bao gồm 0. Tăng F1 quan sát được đi kèm tăng cảnh báo sai; không được coi đây là đạt mục tiêu FPR 1%.
2. **H+S, A→B:** so với V2, FPR RF tăng từ 18,65% lên 72,40%, LinearSVC tăng từ 0,78% lên 65,13%. HTTPS có thể mang shortcut theo nguồn; chỉ từ các ablation này không thể gán toàn bộ hiệu ứng là nhân quả hoặc coi tác động tương tự trên nguồn khác.
3. **H+P, A→B:** recall RF đạt 98,20% nhưng FPR 91,48%; LinearSVC recall 97,71% nhưng FPR 89,46%. Path chưa chuẩn hóa có thể mang dấu vết format. Chiều B→A khác: RF H+P so V2 giảm FPR 0,97% → 0,53% và tăng recall 24,93% → 30,59%; nhưng recall vẫn thấp hơn V0 RF 35,17%. Không có phương án nào thắng đồng đều hai chiều và mọi metric.
4. Tỷ lệ tương đối có thể rất lớn khi nền gần 0 (ví dụ FPR V2 LinearSVC 0,78%); luôn kèm giá trị tuyệt đối. AP phụ thuộc tỷ lệ phishing; A/B khác prevalence, nên không so trực tiếp AP giữa hai đích để quy hết khác biệt cho model.
5. Kết quả đã ảnh hưởng bởi việc quan sát A/B trước đó. Bootstrap chỉ đo biến động lấy mẫu group đích có điều kiện; group domain không bảo đảm độc lập theo campaign/thời gian. Có 3 biến thể × nhiều model/chiều/metric; không hiệu chỉnh đa so sánh. Không chọn mô hình theo test cũ, không khẳng định đã tìm model tối ưu.
6. Subgroup được suppress trực tiếp khi dưới 30 dòng hoặc 5 domain, nhưng tổng/nhóm bổ sung và đường cong vẫn có thể cho phép suy luận; không có bảo đảm ẩn danh. Không công khai file/ảnh mới nếu chưa rà soát và được đồng ý riêng.

## 5. Tái hiện và tiếp theo

- [JSON kết quả tổng hợp](KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json): 40 ô, subgroup, 48 phép ghép cặp so với V0/V2, CI và thay đổi tương đối; không có URL/domain, model hay score từng dòng. `scripts/run_component_ablation.py` yêu cầu hai file đúng hash và output mới; `scripts/plot_component_ablation.py` chỉ đọc JSON.
- Cố định kế hoạch mới trước khi đánh giá cohort C độc lập, tách campaign/thời gian và được phê duyệt. Chưa có/không tự tải cohort C. Cần kiểm precision và số alert ở prevalence thực, kiểm độ ổn định theo seed và domain; threshold phải được thiết kế riêng, không lấy FPR dưới 1% của một ô làm cam kết vận hành.
- Đối chiếu nhãn V3 riêng tư và được phê duyệt trước khi xử lý; không ngầm bỏ/gộp/đổi nhãn. Chưa thực hiện P4 pooled/adaptation có nhãn target.

**Môi trường thí nghiệm trước:** NumPy 1.26.4, scikit-learn 1.9.1, tldextract 5.3.0, seed 42, RF 150 cây, 2 threads, bootstrap 200, runtime 305,95 giây. Suite offline khi đó **73/73** test pass (5 test mới); không chạy lại toàn suite trong phiên bổ sung EDA vì môi trường tạm không còn. Các kiểm thử EDA mới chỉ dùng thư viện chuẩn, không thay thế kiểm định bên ngoài.
