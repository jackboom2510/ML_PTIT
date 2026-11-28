# Phân công theo pipeline đầy đủ và lựa chọn mô hình phishing

**Trạng thái:** bản đề xuất cho nhóm ba người, chưa gán tên hoặc được phê duyệt; chưa tải dữ liệu, chạy model hay có kết quả của nhóm. Tài liệu này **thay thế cách chia theo các khâu data/model/báo cáo** trong các bản đề xuất trước. Mỗi thành viên làm trọn pipeline cho mô hình mình nhận, trên cùng ba dataset và theo cùng protocol; không phải một người chỉ xử lý data, một người chỉ train, người còn lại chỉ làm báo cáo. Những việc chung như phiên bản dữ liệu/split được review cùng nhau, không thay thế trách nhiệm pipeline của cá nhân.

## 1. Phân công đề xuất: mỗi người một họ mô hình, đủ cả ba nguồn

A = PhiUSIIL, B = URL-Phish v2, C = CompPhish v4: đây là **ứng viên**, chỉ dùng khi kiểm được URL, hai lớp, license, mapping nhãn và số mẫu sau audit. Quy trình chung ở mục 2; bảng này là ví dụ, không tự gán tên hay giả định model tốt nhất.

| Thành viên | Mô hình chính | Input | Toàn bộ phần việc cá nhân |
|---|---|---|---|
| 1 | **Random Forest** | Feature lexical URL chung | Tự kiểm dữ liệu/split, xử lý, train/validation RF lần lượt trên A, B, C, khóa 3 model, đánh giá mỗi model trên 3 tập test, báo cáo và bàn giao. |
| 2 | **XGBoost** (boosted trees) | Cùng feature lexical với RF | Thực hiện đủ các bước và ma trận tương tự cho XGBoost; review chéo thành viên 1. Có thể thay bằng LightGBM/CatBoost **trước khi khóa protocol**, không cần chạy hết. |
| 3 | **Character-level 1D-CNN cơ bản** | Chuỗi URL biểu diễn theo ký tự, cùng bản URL tiền xử lý | Thực hiện đủ các bước và ma trận tương tự cho CNN; kiểm tokenizer/truncation, train/validation riêng từng source và phân tích lỗi; review chéo thành viên 2. |

Mỗi người cùng nắm dataset, audit, preprocessing, train/tune, đánh giá, phân tích và báo cáo cho mô hình của mình. Phân công theo họ mô hình, **không theo giai đoạn**. Mỗi người có thể dùng lại mã kiểm tra, parser, split manifest và evaluator được cả nhóm review thay vì tự viết ba bộ mã khác nhau. Nếu chia theo dataset và chỉ chạy model của mình trên một dataset thì **không có so sánh giữa các model trên cùng test** và không tạo ma trận cross-dataset theo mô hình.

**Baseline chung:** nhóm viết và review một pipeline majority + Logistic Regression (imputation/scaler fit train) trên feature lexical, chạy đủ A/B/C như model đối chứng dùng chung; mỗi thành viên tự tái lập ít nhất một run source đã thống nhất và kiểm hash/split/metric. Không bắt mỗi người huấn luyện mọi model. Baseline được bàn giao có người nhận trách nhiệm, không thay pipeline cá nhân. Nếu thiếu thời gian, có thể chạy majority bằng phép tính trên train, nhưng không loại LR mà vẫn gọi đã hoàn thành kế hoạch baseline này.

**Khối lượng một seed, sau tuning:** mỗi người train 3 model độc lập (`M_A`, `M_B`, `M_C`), mỗi model dự đoán 3 target test = **9 ô**, trong đó 3 within và 6 cross; tổng 3 người **9 lần fit cuối và 27 ô**, cộng LR dùng chung **3 lần fit cuối/9 ô** và majority. Số fit **không bao gồm** validation search, folds, lặp seed, ablation hay LODO: chi phí thật cao hơn. Chuẩn bị chung một lần, sau đó ba người tự kiểm manifest/version và dùng đúng input. Nếu không đủ nguồn lực, báo **chưa hoàn thành**, ưu tiên lần lượt A→A/B/C rồi B→A/B/C rồi C→A/B/C cho **cả ba model**, không tự nhận đủ 3×3. Không giảm hoặc thay target test riêng cho model tốn tài nguyên.

## 2. Một quy chuẩn pipeline áp dụng cho từng người

### 2.1. Đầu vào, nguồn và split chung

1. Cả nhóm kiểm quyền, phiên bản/hash, nhãn và dữ liệu đầu vào của A/B/C; thống nhất `1=phishing`, `0=benign`, kiểm count thực tế. Các bộ có thể cùng feed; audit exact URL, canonical URL, host và registrable-domain theo từng cặp và từng lớp, kể cả nhãn xung đột. Không tự truy cập URL, crawl, chạy HTML hoặc đưa URL thô vào Git/log công khai.
2. Tạo một global train/validation/test manifest theo nhóm domain trên toàn bộ A/B/C, cố định parser, phiên bản Public Suffix List, private suffix policy, quy tắc shared hosting/IP, canonicalization, seed và xử lý xung đột. Các domain/URL source train hoặc validation không được gặp trong target test. Đây là kiểm soát domain, **không bảo đảm campaign độc lập**. Audit có thể nhìn metadata URL/nhãn target để phát hiện trùng/xung đột; công bố quy tắc và số loại **trước khi đo**, không dùng thông tin đó để fit/chọn model hay tối ưu metric. Nếu mất một lớp hoặc cohort quá nhỏ, dừng và báo blocker, cân nhắc dataset dự phòng sau khi được duyệt.
3. Cả ba nhận **cùng manifest, cùng target-test IDs và cùng nhãn gốc đã map**; mỗi người tự kiểm hash, số lớp, số group và giao nhau train/val/test trước khi train. Lưu manifest ở nơi được phép, ưu tiên ID/hash và tránh công khai URL. Mọi đặc trưng đều suy ra offline từ cùng URL đã chuẩn hóa; không dùng source ID, nhãn, thời gian, HTML hay reputation làm input. Không mặc định URLs có HTTPS là an toàn.
4. RF/XGBoost/LR dùng **cùng extractor lexical**: độ dài URL/host/path/query, số và tỉ lệ chữ số/ký tự, số subdomain theo PSL, host IP, entropy, scheme… với định nghĩa được version pin. CNN dùng chuỗi ký tự thay vì vector này; khác input representation phải được nêu khi diễn giải, không quy mọi chênh lệch cho thuật toán. Parser lỗi và thiếu scheme phải xử lý nhất quán, giữ nguyên ý nghĩa hoa/thường của path.

### 2.2. Train và đánh giá

5. Với **mỗi model và mỗi source**, chỉ fit trên source train; imputer/scaler, class weight, oversampling, tokenizer/vocabulary và mọi bước học thống kê chỉ fit train của từng fold. Không resample validation/test. XGBoost/CNN early stopping và chọn cấu hình chỉ trên source validation; CNN có `PAD`/`UNK`, chiều dài cắt định trước hoặc suy từ train, báo tỉ lệ truncation trên từng tập mà **không điều chỉnh theo test**. Nếu dùng vocabulary cố định được định nghĩa trước không dựa corpus thì ghi rõ; nếu học vocabulary, chỉ học từ source train.
6. Khóa **cấu hình, checkpoint và ngưỡng theo source validation** trước khi mở test. Kế hoạch ví dụ: chọn threshold tối đa recall trên validation với FPR ≤ 1%; xác định quy tắc hòa (ưu tiên ngưỡng cao hơn), số negative và group cần đủ. Nếu validation không đủ lớn/không có ngưỡng hữu dụng, báo không ước lượng được mục tiêu và dùng ngưỡng dự phòng 0,5 đã đăng ký, không giả định có thể bảo đảm FPR 1%. Các score chưa hiệu chuẩn không nhất thiết là xác suất; calibration nếu có chỉ dùng source train/validation và phải cố định. Chọn metric/hyperparameter/threshold theo quy tắc đã đăng ký; nếu đặt ngưỡng khác nhau theo model thì cùng tiêu chí và cùng validation, báo giá trị từng ngưỡng. FPR của target có thể vượt 1%.
7. Đánh giá mỗi model đã khóa trên `A_test`, `B_test`, `C_test`. Model train A chỉ tune theo A; B/C là target chưa dùng để train/tune trong hướng A→B/C. Với ma trận đầy đủ, mỗi bộ vẫn là source cho một hàng khác: **zero-shot có nghĩa theo từng hướng**, không có nghĩa cả dataset chưa từng được dùng ở bất kỳ hàng nào. Không dùng kết quả test để thay parser, chọn cấu hình hay model rồi báo lại như test độc lập.

| Train/tune | Test A | Test B | Test C |
|---|---|---|---|
| A_train / A_val | A→A | A→B | A→C |
| B_train / B_val | B→A | B→B | B→C |
| C_train / C_val | C→A | C→B | C→C |

Mỗi thành viên hoàn thành **một bảng như trên cho model của mình**, cùng các tập test. Có thể đối chiếu RF/XGBoost/CNN trong **cùng ô**, cùng số mẫu train, validation, test, mục tiêu tuning và ngưỡng theo cùng quy tắc. Tài nguyên có thể khác nên ghi thêm số trials, seed, thời gian/RAM/GPU thực tế: nếu ngân sách khác hoặc representation khác, công bố và tránh khẳng định so sánh thuần kiến trúc. Số lượt thử và tiêu chí chọn cần giới hạn, đăng ký trước; ví dụ tối đa 4 cấu hình/model/source + 1 seed chính, thêm 3 seed nếu đủ máy. `4` chỉ là đề xuất, không bảo đảm cùng compute; cân nhắc ngân sách wall-clock công bằng khi có số đo pilot.

8. Báo `TP, FP, TN, FN`, support mỗi lớp, phishing precision/recall/F1, FPR, PR-AUC (nêu average precision hay phương pháp tính), ROC-AUC và balanced accuracy cho từng ô; ghi ngưỡng, prevalence và URL bị lọc. FPR phụ thuộc benign, precision phụ thuộc prevalence. Tránh chọn thắng chỉ nhờ accuracy hoặc F1 trên bộ lệch lớp. Báo cả từng chiều, worst-case và khoảng bất định bootstrap theo domain nếu đủ group; CI này chỉ phản ánh lấy mẫu test với model cố định, không bao trùm biến thiên train. Báo thất bại/NA khi thiếu lớp; không tự điền kết quả giả định.
9. Mỗi người bàn giao code/config/hash, notebook hoặc script tái lập, dataset/version/manifest, model/threshold/checkpoint, seed, tuning budget, raw aggregate metrics, bảng 3×3, thống kê lớp/domain, confusion matrix, lỗi và tài nguyên thực đo. Không bàn giao URL thô hoặc dữ liệu ngoài phạm vi quyền. Review vòng: 1→2, 2→3, 3→1, kiểm pipeline người được review và tái lập một run khi có điều kiện. Điều phối/báo cáo là việc chung sau khi từng người xong pipeline.

## 3. Vì sao chọn các model này? DL vẫn có chỗ cải thiện

- **RF** là baseline cây có khả năng học tương tác phi tuyến và dễ triển khai trên lexical features; thử các độ sâu, số cây, kích thước lá và `class_weight` theo budget source validation. Nó có thể yếu hơn boosting hoặc CNN; không cần cố tình làm RF yếu để CNN thắng.
- **XGBoost** là ứng viên mạnh cho feature bảng; tune `max_depth`, `learning_rate`, số cây và regularization/`min_child_weight`, early stopping trên source validation. Benchmark dữ liệu bảng của [Grinsztajn và cộng sự](https://arxiv.org/abs/2207.08815) cho thấy tree ensembles cạnh tranh trên nhiều dataset bảng cỡ vừa, **không chứng minh** XGBoost sẽ tốt nhất cho URL phishing hay mọi cross-dataset. Đề xuất RF/XGBoost cùng feature giúp thấy tác động họ cây; tài liệu học phần [đã nêu XGBoost/LightGBM/CatBoost](../../nids_archive/docs/tai-lieu-giang-vien/Random-Forest.md), nên xin xác nhận nếu yêu cầu ML ngoài học phần.
- **1D-CNN cơ bản**: ký tự URL → embedding → một Conv1D + global max pooling → dropout → dense binary head. Gợi ý khởi đầu: embedding 32–64 chiều, 64–128 filters, kernel 3–5, Adam, early stopping; đây là **cấu hình tham khảo, không phải tối ưu hay kết quả đo được**. Chọn sequence length từ phân vị source train hoặc hằng số định trước, không tùy chỉnh theo target. CNN học mẫu chuỗi, trong khi tree dùng feature tính tay; [URLNet](https://arxiv.org/abs/1802.03162) dùng CNN ký tự và từ cho malicious URL, còn đề xuất này **không tái lập URLNet đầy đủ**. [Rashid và cộng sự](https://doi.org/10.1016/j.comnet.2024.110398) cho thấy các model URL-only, gồm neural và feature-based, đều có thể giảm dưới shift; không suy CNN hay boosting chắc thắng.

### Đường cải thiện DL, không làm yếu baseline

1. **Bản cơ bản được tune tử tế** theo cùng budget/validation như trên, đủ regularization và early stopping. Không cố tình dùng vài epoch, cắt chuỗi quá ngắn, hoặc không tune để tạo khoảng cách giả. Đây là model DL độc lập có thể thắng hoặc thua RF/XGBoost.
2. **Mở rộng có lý do, đăng ký trước khi mở test:** CNN nhiều kernel song song (ví dụ 3/5/7) hoặc CNN + lexical-branch MLP, dùng cùng source train/val và ngưỡng; thêm dropout/regularization có kiểm soát. Nếu dùng hai nhánh, input là URL + features tính từ cùng URL; khác representation nên cần báo so sánh baseline. Chỉ chọn một cải tiến trước để tránh tăng ngân sách và nhầm tác động. Không hứa cải thiện cross-dataset; CNN có thể học shortcut domain/format và phức tạp hơn không chắc tốt hơn.
3. Muốn tuyên bố **cải tiến thực sự** trên cùng target cuối: chốt cả CNN-basic và CNN-cải-tiến, cấu hình, ngưỡng và phương pháp so sánh **trước khi mở cùng test**, báo cả hai và không chỉ chọn seed tốt. Nếu đã dùng kết quả test để nảy ý tưởng/sửa model, test đó thành tập phát triển; cần một dataset/đợt test độc lập mới được giữ kín, kiểm overlap và hai lớp, để xác nhận. Không có target độc lập thì chỉ gọi kết quả exploratory.
4. Mở rộng hơn: character n-gram TF-IDF + linear classifier làm đối chứng chung **cùng representation gần với CNN**, fit vocabulary/IDF trên source train, hoặc URLNet-like multi-kernel/char+token, hay Transformer nếu có GPU. Cần kiểm nguồn pretrained và contamination; không dùng test corpus để pretrain mà vẫn gọi zero-shot. Các lựa chọn này tăng tải, không bắt buộc cho MVP.

**Lưu ý về “kết quả tốt nhất”:** không có căn cứ bảo đảm trước mô hình nào thắng hoặc DL chắc vượt ML. Đề xuất một baseline mạnh và một deep-learning cơ bản đủ năng lực, rồi so theo cùng protocol, FPR và tính ổn định cross-source. Khi báo kết quả trên test, trình bày hết các model/các chiều và uncertainty; xếp hạng là kết quả mô tả của benchmark, không dùng cùng test để chọn model triển khai rồi tuyên bố unbiased. Muốn chọn một model triển khai cần source-validation hoặc tập chọn riêng, và final target test độc lập chưa mở.

## 4. Kế hoạch bổ sung nếu cần model ML ngoài học phần

Nếu giảng viên yêu cầu một ML ngoài học phần, hỏi trước liệu **Explainable Boosting Machine (EBM)** hay mô hình khác có được tính; [Mia và cộng sự](https://doi.org/10.1145/3704522.3704532) có xem xét các mô hình và giải thích trên các dataset phishing, không chứng minh EBM tối ưu. Nếu được duyệt và có thời gian, thành viên 2 nhận thêm **một pipeline EBM đầy đủ trên A/B/C** theo cùng quy chuẩn; không thay phần trọn vẹn của người khác. LODO (A+B→C, A+C→B, B+C→A) là mở rộng riêng: mỗi người tự train model của mình trên hai source train, chọn từ source validation, giữ dataset thứ ba ngoài fit/tune; báo lại chi phí/nguồn và audit overlap. Trong thí nghiệm LODO, không dùng target features/labels cho học/tune, ngoại trừ audit integrity có quy tắc như mục 2.1.

## 5. Trước khi bắt đầu

- [ ] Nhóm/giảng viên chọn model, phạm vi URL-only, dataset, câu hỏi nghiên cứu và yêu cầu ngoài học phần.
- [ ] Xác minh quyền/tệp/nhãn và đủ ba bộ hai lớp sau audit, đồng thuận split/feature manifest.
- [ ] Đồng thuận tiêu chí validation, threshold, ngân sách, CI và ai nhận từng model; bảo đảm mỗi người làm pipeline đầy đủ.
- [ ] Kiểm thư viện, phiên bản, máy/quota và GPU có sẵn; không cam kết thời gian khi chưa benchmark.
- [ ] Sau khi được duyệt mới bắt đầu; ghi mọi quyết định và thay đổi protocol, không sửa kết quả cuối theo test.

Tham khảo [nghiên cứu dataset và cross-evaluation](../research/2026-11-27-academic-dataset-cross-evaluation.md); [nghiên cứu ban đầu](../research/2026-11-27-academic-phishing-da-bo-du-lieu.md) lưu bối cảnh nhưng phần phân công cũ đã được điều chỉnh theo tài liệu này.
