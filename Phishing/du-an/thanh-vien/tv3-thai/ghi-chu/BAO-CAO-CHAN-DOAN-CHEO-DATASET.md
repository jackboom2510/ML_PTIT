# Báo cáo chẩn đoán chỉ số thấp khi chuyển dataset — TV3

## 1. Kết luận chính

Đã chạy trực tiếp trong workspace trên hai file có SHA-256 khớp cấu hình dự án. **Nguyên nhân có bằng chứng mạnh là shortcut theo hình thức URL và distribution shift giữa hai nguồn**, đặc biệt dấu `/` ở root path và tương quan HTTPS đảo chiều theo nhãn. Đây không phải chỉ là vấn đề ngưỡng: A→B có ROC-AUC của RF **0,5173**, LinearSVC **0,5053**, gần 0,5, nghĩa là xếp hạng trên toàn bộ cặp lớp gần ngẫu nhiên dù vẫn có thể có vùng precision–recall tốt hơn ngẫu nhiên. Các kết quả test đã từng được xem nên là **phân tích thăm dò**, không phải xác nhận trên cohort độc lập.

## 2. Dữ liệu, cấu hình và giới hạn

- A = PhiUSIIL; B = URL-Phish v2. Đầu vào chỉ là chuỗi URL, không truy cập URL/DNS/HTML. A ánh xạ nhãn gốc `0→phishing (1)`, `1→benign (0)`; B ánh xạ `0→benign`, `1→phishing`. Ánh xạ theo metadata, **không xác minh thủ công tính đúng của từng nhãn**.
- File A được lấy từ [mirror công khai](https://github.com/elaaatif/DATA-MINING-PhiUSIIL-Phishing-URL/blob/main/PhiUSIIL_Phishing_URL_Dataset.csv) ở dạng LF và khôi phục CRLF; SHA-256 sau chuyển đúng `a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6` của file dự án. B đang có trong workspace có SHA-256 `d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1`. Chuyển newline không thay đổi nội dung trường. Dữ liệu thực không được thêm vào báo cáo/Git. File A phục hồi được dùng từ thư mục tạm `/tmp/tv3-input`, có thể không tồn tại ở phiên sau; cần cung cấp lại file đúng hash khi tái chạy.
- Audit A: 235.795 dòng vào, loại 1.392 URL không hỗ trợ, còn **234.403**. B: 116.600 vào, loại 40, còn **116.560**. Có 595 canonical URL và 7.135 nhóm domain chung A/B; group được chia chung, không cắt ngang train/validation/test. Giữ bản trùng, tổng 2.604 dòng trùng canonical toàn cục; xung đột nhãn canonical làm pipeline dừng. Split seed 42 theo nhóm, không phân tầng, tỷ lệ thực theo dòng có thể lệch.
- Pipeline baseline của notebook 05: **RF 150 cây, LinearSVC và CharCNN**, sáu model-source, threshold chọn bằng validation nguồn với mục tiêu FPR ≤1% (nếu có đủ nhóm âm). Full tập train và test, CPU 2 threads; thời gian **106.57s**. CNN chỉ **1 epoch** thay vì tối đa 6 epoch trong notebook do ngân sách CPU, vì vậy các chỉ số CNN không phải tái lập đầy đủ kết quả Kaggle trước đó. RF/SVC có thể chênh nhẹ do môi trường/phiên bản.
- Môi trường: numpy 1.26.4, pandas 2.3.3, scikit-learn 1.9.1, PyTorch 2.2.2, tldextract 5.3.0. Một seed, không có confidence interval. Đây là cấu hình **baseline 05**. Các biến thể character của 05/06 được chạy riêng ở mục 6; group CV của 08 ở mục 7; cả hai lần chạy dùng cùng hash, seed, audit và các test cohort.

## 3. Kết quả test: 12 ô

Positive class = phishing. B-test có 1.433/16.486 = **8,69% phishing**, do đó cần đọc AP cùng prevalence. A-test có 13.738/33.898 = **40,53% phishing**. FPR = FP/(FP+TN); threshold của từng model-source được chọn trước khi tính test, không điều chỉnh theo test đích.

| Mô hình | Train → test | N | TN | FP | FN | TP | Precision | Recall | F1 | FPR | AP | ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RF | A→A | 33,898 | 19,991 | 169 | 118 | 13,620 | 0.9877 | 0.9914 | 0.9896 | 0.0084 | 0.9968 | 0.9963 |
| RF | A→B | 16,486 | 1,011 | 14,042 | 25 | 1,408 | 0.0911 | 0.9826 | 0.1668 | 0.9328 | 0.0897 | 0.5173 |
| RF | B→A | 33,898 | 20,022 | 138 | 9,445 | 4,293 | 0.9689 | 0.3125 | 0.4726 | 0.0068 | 0.7561 | 0.7705 |
| RF | B→B | 16,486 | 14,871 | 182 | 450 | 983 | 0.8438 | 0.6860 | 0.7567 | 0.0121 | 0.8169 | 0.9553 |
| LinearSVC | A→A | 33,898 | 19,983 | 177 | 195 | 13,543 | 0.9871 | 0.9858 | 0.9865 | 0.0088 | 0.9968 | 0.9961 |
| LinearSVC | A→B | 16,486 | 1,237 | 13,816 | 25 | 1,408 | 0.0925 | 0.9826 | 0.1691 | 0.9178 | 0.1329 | 0.5053 |
| LinearSVC | B→A | 33,898 | 20,026 | 134 | 10,004 | 3,734 | 0.9654 | 0.2718 | 0.4242 | 0.0066 | 0.6091 | 0.5068 |
| LinearSVC | B→B | 16,486 | 14,852 | 201 | 820 | 613 | 0.7531 | 0.4278 | 0.5456 | 0.0134 | 0.6593 | 0.9281 |
| CharCNN | A→A | 33,898 | 19,984 | 176 | 55 | 13,683 | 0.9873 | 0.9960 | 0.9916 | 0.0087 | 0.9987 | 0.9984 |
| CharCNN | A→B | 16,486 | 723 | 14,330 | 5 | 1,428 | 0.0906 | 0.9965 | 0.1661 | 0.9520 | 0.1215 | 0.6381 |
| CharCNN | B→A | 33,898 | 20,160 | 0 | 7,952 | 5,786 | 1.0000 | 0.4212 | 0.5927 | 0.0000 | 0.7516 | 0.6501 |
| CharCNN | B→B | 16,486 | 14,922 | 131 | 326 | 1,107 | 0.8942 | 0.7725 | 0.8289 | 0.0087 | 0.9097 | 0.9865 |

Điểm đáng chú ý:

- RF A→A F1 **0,9896** nhưng A→B F1 **0,1668**, FPR **93,28%**. SVC A→B FPR **91,78%**, precision **9,25%**: 13.816/15.053 URL benign bị gắn nhãn phishing. AP SVC A→B **0,1329**, cao hơn prevalence **0,0869**; AUC gần 0,5 không có nghĩa mọi vùng của precision–recall đều bằng baseline.
- Chiều ngược lại, RF B→A recall **31,25%**, SVC B→A recall **27,18%**. RF B→A ROC-AUC **0,7705** cho thấy còn tín hiệu xếp hạng nhưng operating point nguồn bỏ sót nhiều; không thể khẳng định một ngưỡng mới phù hợp đích nếu chưa có validation đích hợp lệ. SVC B→A ROC-AUC **0,5068**: chỉ thay ngưỡng không thể thay đổi AUC.
- Threshold ≤1% FPR trên **validation nguồn** không bảo đảm FPR trên test nguồn khác. Ví dụ target B-validation benign bị dự đoán phishing **93,75% RF** và **92,39% SVC** khi dùng model/ngưỡng A; đây là dịch chuyển đã xuất hiện trước test.

## 4. Dấu hiệu shortcut theo cú pháp URL

Thống kê **train**, URL gốc được giữ nguyên; `path khác rỗng` bao gồm cả root `/`.

| Nguồn/train | Nhãn | Số dòng | Path khác rỗng | Chỉ path `/` | HTTPS |
|---|---|---:|---:|---:|---:|
| A | Benign | 94,562 | 0.00% | 0.00% | 100.00% |
| A | Phishing | 71,320 | 59.43% | 33.80% | 48.53% |
| B | Benign | 69,910 | 89.01% | 65.79% | 34.84% |
| B | Phishing | 13,085 | 92.88% | 38.46% | 92.52% |

Trong A-train, **94.562/94.562 benign có path rỗng và HTTPS**. Trong B-train, **89,01% benign có path**, trong đó **65,79% chỉ là dấu `/`**, và chỉ **34,84% benign dùng HTTPS**. Chiều tương quan HTTPS theo nhãn đảo ngược: ở A, phishing dùng HTTPS **48,53%** so với benign **100%**; ở B, phishing **92,52%** so với benign **34,84%**. Đây là quan sát về tập dữ liệu, không phải quy tắc bảo mật (HTTPS hay `/` tự nó không chứng minh an toàn/phishing).

Bằng chứng bổ sung: RF train A dành khoảng **44,62%** tổng impurity importance cho cờ HTTPS, **18,64%** cho độ dài path và **16,92%** cho số dấu `/`. Hệ số SVC chuẩn hóa của HTTPS là **−0,8707** ở A và **+0,4217** ở B. Impurity importance có thiên lệch; các hệ số chịu tương quan giữa feature, không chứng minh nhân quả và không nên so sánh trực tiếp độ lớn giữa mô hình/nguồn.

Ở B-test, có **13.324 URL benign có path**: cả RF-A và SVC-A dự đoán phishing **13.324/13.324** tại ngưỡng đã khóa; CNN-A dự đoán 13.299/13.324. Đây là thống kê nhóm, không chứng minh path là đặc trưng duy nhất gây lỗi. Theo chiều ngược, A-test có **5.900 phishing path rỗng**; SVC-B chỉ phát hiện **177/5.900 (3,00%)**, RF-B **271/5.900 (4,59%)**.

## 5. Kiểm tra thay đổi một dấu `/` trên validation

Giữ nguyên model và threshold train A; chỉ xét benign validation có URL gốc **không query/fragment**. Tạo chuỗi đối chứng bằng thêm `/` vào root URL ở A hoặc bỏ `/` root ở B. Không mở URL và không xác nhận nội dung trang/nhãn sau thay đổi. Đây là **kiểm tra độ nhạy cú pháp**, không phải performance thực sau biến đổi hay bằng chứng tuyệt đối về ý nghĩa URL.

| Tập benign validation | Mô hình train A | Số URL | Dự đoán phishing trước | Sau thay đổi | Chuyển từ benign sang phishing |
|---|---|---:|---:|---:|---:|
| A, thêm `/` vào URL gốc không path | RF | 20,128 | 170 (0.84%) | 20,128 (100.00%) | 19,958 |
| A, thêm `/` vào URL gốc không path | LinearSVC | 20,128 | 176 (0.87%) | 20,128 (100.00%) | 19,952 |
| A, thêm `/` vào URL gốc không path | CharCNN | 20,128 | 195 (0.97%) | 19,921 (98.97%) | 19,726 |

| Tập benign validation | Mô hình train A | Số URL | Dự đoán phishing trước | Sau thay đổi | Chuyển từ phishing sang benign |
|---|---|---:|---:|---:|---:|
| B, bỏ `/` ở URL gốc | RF | 9,705 | 9,705 (100.00%) | 7,426 (76.52%) | 2,279 |
| B, bỏ `/` ở URL gốc | LinearSVC | 9,705 | 9,705 (100.00%) | 6,796 (70.03%) | 2,909 |
| B, bỏ `/` ở URL gốc | CharCNN | 9,705 | 9,682 (99.76%) | 7,644 (78.76%) | 2,038 |

Đối chứng cho thấy mô hình rất nhạy với một dấu `/`, và việc thêm dấu này làm gần như toàn bộ benign A bị phân loại phishing. Khi bỏ `/` ở B, vẫn còn **70–79%** bị dự đoán phishing, nên **path không giải thích toàn bộ lỗi**: những đặc trưng khác, bao gồm HTTPS và hình dạng tên/chuỗi, cũng có thể góp phần. Không dùng hai bảng này để chọn hay tuyên bố một bản sửa đã cải thiện test.

## 6. Chạy thực các đặc trưng character mới

Đã chạy đầy đủ train/validation/test cho bốn biểu diễn mới trong notebook 05/06, cùng split và threshold theo validation nguồn, **không sampling**: component + RF 150 cây, component + LinearSVC, binary character 1–2 gram + LinearSVC, TF-IDF character 3–5 gram + LinearSVC. N-gram dùng tối đa 256 ký tự đầu, `min_df=2`, giới hạn lần lượt 8.192 và 40.000 feature; vocabulary và IDF chỉ fit trên train nguồn. CPU hai threads, seed 42, thời gian **157.8s**. Đây không bao gồm CNN, vốn nằm ở bảng baseline trên.

| Mô hình/biểu diễn | Train → test | N | TN | FP | FN | TP | Precision | Recall | F1 | FPR | AP | ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| LinearSVC_binary_char12 | A→A | 33,898 | 19,946 | 214 | 59 | 13,679 | 0.9846 | 0.9957 | 0.9901 | 0.0106 | 0.9987 | 0.9984 |
| LinearSVC_binary_char12 | A→B | 16,486 | 698 | 14,355 | 1 | 1,432 | 0.0907 | 0.9993 | 0.1663 | 0.9536 | 0.1642 | 0.6559 |
| LinearSVC_binary_char12 | B→A | 33,898 | 19,956 | 204 | 6,711 | 7,027 | 0.9718 | 0.5115 | 0.6702 | 0.0101 | 0.7846 | 0.7371 |
| LinearSVC_binary_char12 | B→B | 16,486 | 14,859 | 194 | 180 | 1,253 | 0.8659 | 0.8744 | 0.8701 | 0.0129 | 0.9310 | 0.9881 |
| LinearSVC_components | A→A | 33,898 | 19,934 | 226 | 134 | 13,604 | 0.9837 | 0.9902 | 0.9869 | 0.0112 | 0.9976 | 0.9971 |
| LinearSVC_components | A→B | 16,486 | 1,069 | 13,984 | 22 | 1,411 | 0.0917 | 0.9846 | 0.1677 | 0.9290 | 0.1472 | 0.5837 |
| LinearSVC_components | B→A | 33,898 | 19,981 | 179 | 9,097 | 4,641 | 0.9629 | 0.3378 | 0.5002 | 0.0089 | 0.6646 | 0.5579 |
| LinearSVC_components | B→B | 16,486 | 14,895 | 158 | 512 | 921 | 0.8536 | 0.6427 | 0.7333 | 0.0105 | 0.8193 | 0.9596 |
| LinearSVC_tfidf_char35 | A→A | 33,898 | 20,014 | 146 | 51 | 13,687 | 0.9894 | 0.9963 | 0.9929 | 0.0072 | 0.9989 | 0.9987 |
| LinearSVC_tfidf_char35 | A→B | 16,486 | 1,566 | 13,487 | 1 | 1,432 | 0.0960 | 0.9993 | 0.1751 | 0.8960 | 0.0774 | 0.4986 |
| LinearSVC_tfidf_char35 | B→A | 33,898 | 19,872 | 288 | 6,025 | 7,713 | 0.9640 | 0.5614 | 0.7096 | 0.0143 | 0.7956 | 0.7390 |
| LinearSVC_tfidf_char35 | B→B | 16,486 | 14,876 | 177 | 66 | 1,367 | 0.8854 | 0.9539 | 0.9184 | 0.0118 | 0.9794 | 0.9966 |
| RF_components | A→A | 33,898 | 20,000 | 160 | 106 | 13,632 | 0.9884 | 0.9923 | 0.9903 | 0.0079 | 0.9971 | 0.9973 |
| RF_components | A→B | 16,486 | 998 | 14,055 | 22 | 1,411 | 0.0912 | 0.9846 | 0.1670 | 0.9337 | 0.0850 | 0.4896 |
| RF_components | B→A | 33,898 | 20,102 | 58 | 9,234 | 4,504 | 0.9873 | 0.3278 | 0.4922 | 0.0029 | 0.7783 | 0.7817 |
| RF_components | B→B | 16,486 | 14,900 | 153 | 420 | 1,013 | 0.8688 | 0.7069 | 0.7795 | 0.0102 | 0.8603 | 0.9691 |

- **A→B vẫn kém ở operating point nguồn:** F1 chỉ **0,1663–0,1751**, FPR **89,60–95,36%**. Binary 1–2 gram có ROC-AUC **0,6559**, cao hơn baseline SVC **0,5053**, nhưng FPR vẫn **95,36%** tại ngưỡng chọn trên A. TF-IDF 3–5 gram có AUC **0,4986** và AP **0,0774**, thấp hơn prevalence B-test **0,0869**. Biểu diễn character không tự động loại bỏ shortcut hoặc bảo đảm transfer.
- **B→A có tín hiệu tốt hơn trong lần chạy này:** TF-IDF 3–5 gram đạt F1 **0,7096**, recall **0,5614**, so với SVC lexical baseline **0,4242** và **0,2718**. Tuy nhiên FPR tăng từ **0,0066** lên **0,0143**; các metric phản ánh threshold khác nhau. Đây là quan sát trên test đã được xem, **không chứng minh cải thiện tổng quát** và không đủ để chọn mô hình triển khai. Cần xác nhận bằng cohort mới sau khi chốt protocol.
- Bảng đầy đủ ở [JSON tổng hợp character](KET-QUA-DAC-TRUNG-CHARACTER.json); script tái chạy `../scripts/run_character_comparison.py`. Không ghi URL, từ vựng hay score từng mẫu.

## 7. Chạy thực group cross-validation NLP theo notebook 08

Đã chạy trên hai nguồn thực với cấu hình notebook 08: **3-fold GroupKFold chỉ trong train**, character 3–5 gram, tối đa 10.000 feature/nguồn, `min_df=2`, 256 ký tự đầu, LinearSVC. Mỗi fold dựng lại vocabulary, IDF và model từ fold-train; domain giữa fold-train/heldout không giao nhau. Các ô CV dùng **ngưỡng 0 cố định**; sau đó fit lại trên full train, chọn ngưỡng từ validation nguồn rồi mới test. Chạy CPU, một seed, thời gian **341.41s**.

`full` chỉ dùng vocabulary của nguồn. `common` và `unique` dùng cả hai tập train **không nhãn** để tìm giao/hiệu, tức **unsupervised target-domain adaptation**; không được gọi là source-only. `AB/common` fit trên train **có nhãn của cả hai nguồn** nên không phải zero-shot A→B hay B→A. Top-K không phải toàn bộ từ vựng. Trên full train, mỗi nguồn có 10.000 n-gram, giao 6.121, A-only 3.879 và B-only 3.879; tên token không được lưu/in.

### Group CV trên train — ngưỡng 0

F1 TB là trung bình theo fold; SD là độ lệch chuẩn giữa ba fold, **không phải khoảng tin cậy**. FPR và AUC cũng lấy trung bình fold, không tính gộp mọi dự đoán. F1 thay đổi theo prevalence: B-heldout có fold 1: 26,806 dòng, prevalence 13.37%; fold 2: 29,043 dòng, prevalence 18.85%; fold 3: 27,146 dòng, prevalence 14.83%; B-test chỉ **8,69%**. Do cả prevalence và ngưỡng khác, không so trực tiếp F1 CV với test như cùng operating point.

| Train | Biểu diễn | Fold target | Fold hợp lệ | F1 TB ± SD | FPR TB | ROC-AUC TB |
|---|---|---|---:|---:|---:|---:|
| A | common | A | 3/3 | 0.9966 ± 0.0004 | 0.0000 | 0.9988 |
| A | common | B | 3/3 | 0.3063 ± 0.0457 | 0.8345 | 0.5448 |
| A | full | A | 3/3 | 0.9969 ± 0.0005 | 0.0001 | 0.9989 |
| A | full | B | 3/3 | 0.3080 ± 0.0467 | 0.8278 | 0.5102 |
| A | unique | A | 3/3 | 0.7581 ± 0.0020 | 0.0435 | 0.8567 |
| A | unique | B | 3/3 | 0.5942 ± 0.1466 | 0.0757 | 0.8056 |
| AB | common | A | 3/3 | 0.9555 ± 0.0091 | 0.0014 | 0.9924 |
| AB | common | B | 3/3 | 0.8439 ± 0.0325 | 0.0499 | 0.9838 |
| B | common | A | 3/3 | 0.6519 ± 0.0358 | 0.0040 | 0.7294 |
| B | common | B | 3/3 | 0.8762 ± 0.0756 | 0.0039 | 0.9947 |
| B | full | A | 3/3 | 0.6512 ± 0.0352 | 0.0032 | 0.7244 |
| B | full | B | 3/3 | 0.9179 ± 0.0084 | 0.0030 | 0.9954 |
| B | unique | A | 3/3 | 0.2444 ± 0.0624 | 0.0133 | 0.6485 |
| B | unique | B | 3/3 | 0.6045 ± 0.1695 | 0.0079 | 0.9216 |

### Test sau khi chọn ngưỡng trên validation nguồn

`Độ phủ` = tỷ lệ URL có ít nhất một n-gram active trong vocabulary của mô hình, không phải tỷ lệ token được nhận biết. Với model `AB`, threshold dùng validation gộp A+B; các model A/B dùng validation nguồn tương ứng.

| Train | Biểu diễn | Test | N | TN | FP | FN | TP | Precision | Recall | F1 | FPR | AP | ROC-AUC | Độ phủ |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | full | A | 33,898 | 19,948 | 212 | 56 | 13,682 | 0.9847 | 0.9959 | 0.9903 | 0.0105 | 0.9988 | 0.9986 | 1.0000 |
| A | full | B | 16,486 | 1,550 | 13,503 | 2 | 1,431 | 0.0958 | 0.9986 | 0.1749 | 0.8970 | 0.0792 | 0.5099 | 1.0000 |
| A | common | A | 33,898 | 19,999 | 161 | 61 | 13,677 | 0.9884 | 0.9956 | 0.9919 | 0.0080 | 0.9987 | 0.9984 | 1.0000 |
| A | common | B | 16,486 | 1,515 | 13,538 | 2 | 1,431 | 0.0956 | 0.9986 | 0.1745 | 0.8994 | 0.0815 | 0.5240 | 1.0000 |
| A | unique | A | 33,898 | 19,945 | 215 | 6,210 | 7,528 | 0.9722 | 0.5480 | 0.7009 | 0.0107 | 0.8478 | 0.8475 | 0.7991 |
| A | unique | B | 16,486 | 14,525 | 528 | 820 | 613 | 0.5372 | 0.4278 | 0.4763 | 0.0351 | 0.4049 | 0.7682 | 0.5146 |
| B | full | A | 33,898 | 19,865 | 295 | 6,446 | 7,292 | 0.9611 | 0.5308 | 0.6839 | 0.0146 | 0.7823 | 0.7219 | 1.0000 |
| B | full | B | 16,486 | 14,883 | 170 | 87 | 1,346 | 0.8879 | 0.9393 | 0.9129 | 0.0113 | 0.9733 | 0.9956 | 1.0000 |
| B | common | A | 33,898 | 19,901 | 259 | 6,401 | 7,337 | 0.9659 | 0.5341 | 0.6878 | 0.0128 | 0.7843 | 0.7277 | 1.0000 |
| B | common | B | 16,486 | 14,891 | 162 | 98 | 1,335 | 0.8918 | 0.9316 | 0.9113 | 0.0108 | 0.9700 | 0.9951 | 1.0000 |
| B | unique | A | 33,898 | 19,820 | 340 | 11,625 | 2,113 | 0.8614 | 0.1538 | 0.2610 | 0.0169 | 0.5802 | 0.6514 | 0.5034 |
| B | unique | B | 16,486 | 14,892 | 161 | 579 | 854 | 0.8414 | 0.5960 | 0.6977 | 0.0107 | 0.7461 | 0.9258 | 0.8570 |
| AB | common | A | 33,898 | 20,159 | 1 | 1,960 | 11,778 | 0.9999 | 0.8573 | 0.9231 | 0.0000 | 0.9940 | 0.9935 | 1.0000 |
| AB | common | B | 16,486 | 14,743 | 310 | 162 | 1,271 | 0.8039 | 0.8870 | 0.8434 | 0.0206 | 0.9215 | 0.9816 | 1.0000 |

- `A/full→B`: F1 **0,1749**, FPR **0,8970**, ROC-AUC **0,5099**; `A/common→B` F1 **0,1745**, FPR **0,8994**. Việc chỉ giữ common chưa giải quyết shortcut theo nguồn ở chiều này.
- `A/unique→B` đạt F1 **0,4763**, FPR **0,0351**, nhưng chỉ **51,46%** URL B-test có n-gram active; `B/unique→A` có độ phủ **50,34%** và recall **0,1538**. Các tập unique được suy ra từ train cả hai nguồn, và kết quả test là thăm dò: không nên chọn mô hình hay kết luận `unique` vượt trội chỉ từ bảng này.
- `AB/common→B` F1 **0,8434**, nhưng có nhãn train B nên **không so ngang bằng cross-dataset source-only**. Threshold pooled có FPR test B **2,06%**, không bảo đảm 1% cho từng nguồn; pooled-validation không đồng nghĩa với kiểm soát theo từng miền.
- Phân tích trùng chỉ để audit (có cả test): **595 canonical URL chung** với 595 dòng A và 604 dòng B; trùng nội bộ A là 604 canonical keys/1.230 dòng, B là 1.020 keys/2.403 dòng. Hai nhóm trùng có thể giao nhau. Lần chạy chẩn đoán này **không xuất CSV URL thô**.

Chi tiết fold, ngưỡng, số lượng feature và test: [JSON CV tổng hợp](KET-QUA-CV-NLP.json); script `../scripts/run_nlp_cv_diagnostic.py`. Không ghi URL, domain, vocabulary, model hay score từng dòng.

## 8. Hướng kiểm tra tiếp theo

1. Trước khi chọn giải pháp, xác minh provenance, quy trình thu thập, định nghĩa nhãn và tính đại diện theo thời gian/campaign. Domain split làm giảm trùng domain giữa partition nhưng không loại mọi phụ thuộc nguồn, campaign hoặc thiên lệch thu thập.
2. Thiết kế thí nghiệm **chốt trước**, so sánh baseline với nhóm đặc trưng không phụ thuộc scheme/root slash và/hoặc chuẩn hóa root URL phù hợp use case. Kiểm tra tính tương đương/nhãn của biến đổi; không giả định mọi thay đổi path/query đều bảo toàn ý nghĩa. Fit tokenizer/scaler trên train, chọn mô hình/ngưỡng chỉ bằng validation hợp lệ, báo cả AUC/AP lẫn FPR và nhóm con.
3. Xác nhận các mô hình character n-gram và 08 như các thí nghiệm riêng; common/unique dựa cả train A/B không nhãn là **adaptation**, không phải source-only. Không so kết quả NumPy subsample như cấu hình tương đương bản thư viện.
4. Sau khi đóng băng lựa chọn, đánh giá trên **cohort mới độc lập**, ưu tiên khác campaign và thời gian, có validation/calibration hợp lệ tương ứng điều kiện triển khai. Báo precision theo prevalence thực tế, support và độ bất định. Không dùng F1 hay AUC trên test đã xem để tuning.

## 9. Tái chạy và tệp kết quả

Mã: [`../scripts/diagnose_cross_domain.py`](../scripts/diagnose_cross_domain.py); JSON tổng hợp: [`KET-QUA-CHAN-DOAN-CHEO-DATASET.json`](KET-QUA-CHAN-DOAN-CHEO-DATASET.json). JSON chỉ chứa số tổng hợp, không có URL, domain, từ vựng, điểm từng dòng hay model; kết quả tổng hợp này được công khai cùng báo cáo theo lựa chọn của người dùng. Dữ liệu thô và output chứa URL vẫn phải giữ riêng tư. Mã từ chối file sai SHA và không ghi đè output. Trên máy có dependency phù hợp:

```bash
PYTHONPATH=/path/to/dependencies OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 \
python Phishing/du-an/thanh-vien/tv3-thai/scripts/diagnose_cross_domain.py \
  --phiusiil /private/PhiUSIIL_Phishing_URL_Dataset.csv \
  --url-phish /private/URL_Phish_dataset.csv \
  --output /private/diagnostics.json --trees 150 --cnn-epochs 1 --threads 2
```

Đường dẫn `/private/...` chỉ minh họa, thay bằng file có đúng hash; không commit dữ liệu hoặc công khai báo cáo nếu chính sách dữ liệu không cho phép.
