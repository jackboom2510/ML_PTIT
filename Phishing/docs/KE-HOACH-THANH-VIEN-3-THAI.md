# Kế hoạch thực hiện dự án Phishing — Thành viên 3 (@Thái)

**Trạng thái:** kế hoạch đề xuất, chưa phải kết quả hoặc xác nhận tiến độ. Bộ dữ liệu, protocol, tài nguyên và điều kiện học phần cần được nhóm/giảng viên duyệt. Chưa tải dữ liệu, huấn luyện hay đánh giá trong quá trình lập kế hoạch.

**Vai trò:** @Thái tự thực hiện pipeline đầy đủ cho **Random Forest (RF), SVM tuyến tính và Character-level 1D-CNN cơ bản** trên cả ba dataset đề xuất. Người 2 (@Tân) review pipeline của Thái; Thái review pipeline người 1. Các đầu việc liên quan những thành viên khác là phối hợp/review, không thay thế phần thực hiện của Thái.

**Mục tiêu cuối:** ba ma trận 3×3 (một ma trận cho mỗi model), 9 model-source đã khóa và 27 ô đánh giá, cùng mã/config có thể tái lập, audit dữ liệu, phân tích và đóng góp vào báo cáo. Số này không bao gồm thử cấu hình, thử nghiệm pilot, seed phụ hay cải tiến CNN.

## 1. Bộ dữ liệu và điều kiện đầu vào

| Mã | Dataset đề xuất / nguồn chính thức | Dự kiến kiểm tra trước khi dùng | Rủi ro, quyết định cần xác nhận |
|---|---|---|---|
| A | [PhiUSIIL — UCI](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) | Tệp/phát hành, cột URL gốc, lớp, license; nguồn mô tả `0 = phishing`, `1 = benign`, cần xác minh trên tệp. | Nguồn mô tả có cả đặc trưng HTML/derived; không dùng các cột sẵn có trong benchmark URL-only. |
| B | [URL-Phish v2 — Mendeley](https://data.mendeley.com/datasets/65z9twcx3r/2) | Kiểm đúng v2, file URL/label, license và điều kiện chia sẻ; metadata gợi ý `1 = phishing`, `0 = benign`, cần kiểm thực tế. | Có thể lệch lớp; công thức đặc trưng có sẵn chưa chắc giống các nguồn khác. |
| C | [CompPhish v4 — Mendeley](https://data.mendeley.com/datasets/fmbs4kp9wz/4); [data paper](https://doi.org/10.1016/j.dib.2026.113219) | Kiểm đúng v4, bảng mapping URL–label, định nghĩa nhãn và license dữ liệu; nguồn v2 mô tả `1 = phishing`, `0 = benign` nhưng không mặc định đúng cho v4. | Có HTML, không mở/thực thi; chỉ dùng URL và nhãn được phép. Dataset nhỏ hơn theo metadata; kiểm lại số lớp sau lọc. |

Các bộ là **ứng viên**, không mặc định độc lập về nguồn thu thập hoặc đảm bảo quyền sử dụng; thông tin trên là metadata chưa kiểm file. Quy đổi nội bộ thống nhất **1 = phishing, 0 = benign** sau khi đối chiếu tài liệu và file; ghi mapping theo từng phiên bản. Nếu không xác minh được quyền, URL, nhãn hoặc không còn đủ hai lớp sau lọc: **dừng hướng liên quan, ghi blocker và xin nhóm quyết định**, không tự thay dataset.

**An toàn:** không truy cập URL trong dữ liệu, không chạy HTML, không đưa URL thô vào báo cáo công khai/Git. Lưu dữ liệu, manifest nhạy cảm và checkpoint ở nơi riêng được phép, không commit dữ liệu gốc, secret hay output lớn. Tài liệu dự án: [phân công và protocol](PHAN-CONG-VA-MO-HINH.md), [nghiên cứu dataset](../research/2026-11-27-academic-dataset-cross-evaluation.md), [template báo cáo](bao-cao/Template-bao-cao-hoc-may-phishing.docx).

## 2. Sản phẩm và phạm vi

1. **Data card cho A/B/C:** nguồn, version, quyền, checksum, schema/cột, nhãn gốc → chuẩn, số bản ghi/hai lớp/domain, loại bỏ, overlap và giới hạn. Số liệu chỉ điền sau khi được phép kiểm file.
2. **Manifest chung** cho từng mẫu và nhóm domain, tên partition, version/seed/quy tắc; cùng test cohort cho ba model và cả nhóm. Manifest chứa URL/ID nhạy cảm phải được bảo vệ theo quyền dataset.
3. **Ba pipeline chạy độc lập:** RF và SVM dùng cùng đặc trưng lexical; CNN dùng chuỗi ký tự của cùng URL. Các bước học từ dữ liệu chỉ fit source train; config, code, dependency versions, seed và log được bàn giao.
4. **Ba bảng 3×3 và bảng metric chi tiết:** ghi đủ source/target, model, ngưỡng, support, confusion matrix, precision/recall/F1, FPR, average precision (AP), ROC-AUC, balanced accuracy; dùng NA có giải thích khi không tính được.
5. **Phân tích và bàn giao:** hình, tài nguyên thực đo, giới hạn, hướng dẫn tái lập an toàn; review người 1 và tiếp nhận review của Tân; đóng góp cho báo cáo nhóm.

## 3. Gate trước khi chạy

- [ ] **G0 — Phê duyệt:** nhóm/giảng viên xác nhận URL-only, A/B/C, RF/SVM/CNN, yêu cầu môn và nơi lưu dữ liệu; hỏi trước nếu dùng `LinearSVC` thay ví dụ `SVC(kernel="linear")` trong assignment (hai implementation/loss không mặc định giống nhau).
- [ ] **G1 — Dữ liệu:** được phép tiếp nhận file; xác minh license, provenance, checksum, cột và định nghĩa nhãn từng phiên bản, đủ hai lớp sau audit. Không phán đoán từ tên cột.
- [ ] **G2 — Protocol:** nhóm review và khóa quy tắc chuẩn hóa, overlap, domain split, test cohort, tập đặc trưng, seed, metric, ngân sách, xử lý ngoại lệ và threshold; phân công người lưu manifest. Xác nhận thiết bị và pilot trước cam kết thời hạn.
- [ ] **G3 — Trước test:** kiểm split/overlap; khóa config, preprocessing, checkpoint, ngưỡng và danh sách các model sẽ báo. Chạy test theo quy trình nhóm đã chốt; không dùng kết quả test để thay thiết kế rồi báo như đánh giá độc lập.

## 4. Lộ trình chi tiết: 22 đầu việc

Các mốc W1–W8 là **giai đoạn tương đối** khớp bảng phân công hiện có, không phải cam kết tám tuần lịch. Nhóm có thể nén hoặc chạy song song sau khi xác nhận hạn và đo pilot, nhưng không bỏ gate. Mỗi mục mặc định chưa bắt đầu; không tự coi là tiến độ thực tế.

| Mã / giai đoạn | Việc @Thái thực hiện | Đầu ra / điều kiện hoàn tất |
|---|---|---|
| 3-01 · W1 | Đọc assignment RF/SVM, [Aljofey](https://doi.org/10.3390/electronics9091514) và [URLNet](https://arxiv.org/abs/1802.03162); phân biệt baseline 1 Conv1D với kiến trúc bài báo. | Ghi chú 3 model, câu hỏi SVM và CNN cho giảng viên. |
| 3-02 · W1 | Đối chiếu metadata A/B/C, quyền, raw URL, nhãn và rủi ro; chưa tải khi chưa duyệt. | Checklist nguồn, các điều còn chưa xác minh và người quyết định. |
| 3-03 · W1 | Đề xuất split, features, tokenizer, length, metric, budget và threshold; trao đổi với nhóm. | Protocol dự thảo, có phương án lỗi và yêu cầu G0/G2. |
| 3-04 · W2 | Sau G0/G1, kiểm file được cấp: hash, schema, nhãn, URL và dữ liệu lỗi. | Ba data card, mapping và số loại thực tế; đủ hai lớp. |
| 3-05 · W2 | Audit trùng URL/domain, xung đột nhãn và group split toàn nguồn. | Manifest phiên bản và kiểm thử các giao cắt; nhóm review G2. |
| 3-06 · W2 | Kiểm parser, chuẩn hóa an toàn, lexical schema, ký tự/encoding, PAD/UNK. | Bộ test với dữ liệu giả an toàn; kết quả kiểm thực tế chỉ ở mức thống kê. |
| 3-07 · W3 | Xây RF và SVM, cùng lexical features; imputer/scaler trong pipeline train-only. | Config/code, test không fit vào validation/test; thống nhất SVM. |
| 3-08 · W3 | Xây CNN: tokenizer → embedding → 1 Conv1D → global pooling → dropout → binary head; test padding và checkpoint. | Config/code, tokenizer cố định hoặc fit train-only, test trên chuỗi giả. |
| 3-09 · W3 | Đăng ký seed, candidate configs, budget, length, threshold và evaluator; sau duyệt đo pilot. | Manifest thí nghiệm; log pilot thời gian/RAM/GPU, quyết định ngân sách. |
| 3-10 · W4 | Train/tune RF trên A_train/A_val, khóa rồi đánh giá A/B/C_test. | Hàng A của RF, config, threshold, log; chỉ mở test sau G3. |
| 3-11 · W4 | Train/tune SVM trên A, chọn threshold từ A_val. | Hàng A của SVM, score/threshold, log. |
| 3-12 · W4 | Train/tune CNN trên A; khóa tokenizer, length, checkpoint, threshold. | Hàng A của CNN, truncation, log tài nguyên. |
| 3-13 · W5 | RF trên B; cùng test cohort và budget được đăng ký. | Hàng B của RF và log. |
| 3-14 · W5 | SVM trên B; khóa preprocessing và threshold. | Hàng B của SVM và log. |
| 3-15 · W5 | CNN trên B; nếu học vocab thì chỉ học B_train. | Hàng B của CNN, checkpoint và truncation. |
| 3-16 · W6 | RF trên C; đánh giá ba test. | Hàng C và ma trận RF đủ 3×3. |
| 3-17 · W6 | SVM trên C; đánh giá ba test. | Hàng C và ma trận SVM đủ 3×3. |
| 3-18 · W6 | CNN trên C; khóa bằng C_val và đánh giá ba test. | Hàng C và ma trận CNN đủ 3×3. |
| 3-19 · W7 | Tổng hợp ma trận, metric, lỗi FP/FN, truncation, tài nguyên; đối chiếu RF với TV1, SVM với Tân. | Ba ma trận, bảng support/ngưỡng, biểu đồ phù hợp; ghi NA và sai lệch thực tế. |
| 3-20 · W7 | Cân nhắc một CNN cải tiến nếu được duyệt và đủ máy; xem quy định test độc lập bên dưới. | Quyết định có/không, lý do, config đã đăng ký; không ảnh hưởng hoàn tất baseline. |
| 3-21 · W8 | Đóng gói pipeline và hướng dẫn; review pipeline TV1 và nhận review từ Tân. | Checklist review, log tái lập một run nếu đủ điều kiện, các blocker. |
| 3-22 · W8 | Sửa sau review; viết nội dung phương pháp, CNN, kết quả và hạn chế; đóng góp slides. | Bản bàn giao và phần báo cáo; cả nhóm xác nhận nội dung. |

**Điều phối:** bắt đầu hàng B/C khi manifest và tài nguyên sẵn sàng; có thể hoàn thiện train/validation cả 9 model-source trước khi mở các test để giảm nguy cơ điều chỉnh theo kết quả. Nếu chỉ xong hàng A thì ghi rõ *đã làm 1/3 hàng* của model, không gọi là hoàn thành 3×3.

## 5. Cách thực hiện từng bước

### 5.1. Kiểm dữ liệu, overlap và tách nhóm

1. Sau G0/G1, lưu riêng file gốc chỉ đọc; ghi nguồn, thời điểm, version, checksum và các quyền. Chỉ đọc cột URL/nhãn cần thiết, không truy cập địa chỉ.
2. Viết adapter riêng theo nguồn để xuất schema chung: `source`, `sample_id`, `url`, `label`; log dòng thiếu/malformed và quy tắc xử lý; không giữ các feature được cung cấp sẵn trong đầu vào mô hình. Lưu mapping gốc → chuẩn và audit phân phối lớp.
3. Chốt chuẩn hóa cho việc kiểm trùng: phân biệt raw URL với khóa so trùng, mô tả cách xử lý scheme/host/port, encoding; **không tự đổi hoa/thường của path/query**. Lập bảng trùng URL chính xác, domain giữa các nguồn và xung đột nhãn; thống nhất quy tắc loại/xử lý trước khi chạy. Không tự gộp các record khác nhãn.
4. Tính registrable domain bằng thư viện và phiên bản Public Suffix List được ghim; không fetch mạng lúc xử lý. Quy định riêng cho IP, localhost, hostname thiếu hợp lệ và các trường hợp không phân giải được: ví dụ loại hoặc nhóm bằng khóa riêng theo quy tắc được duyệt, ghi số lượng, không cho rò rỉ qua partition. Không gọi DNS.
5. Đề xuất chia **theo group toàn A/B/C**, cùng một domain chỉ thuộc một partition trên tất cả nguồn. Ví dụ khởi điểm 70/15/15 train/validation/test theo group; đây chỉ là mục tiêu, phải ghi seed và kiểm thực tế mỗi nguồn/partition còn hai lớp, số mẫu và group đủ; do kích thước group khác nhau tỷ lệ thực có thể khác. Nhóm xác nhận quy tắc điều chỉnh trước khi tạo manifest, không điều chỉnh theo metric test.
6. Kiểm chương trình: không có group/khóa URL trùng giữa train, validation, test trên toàn nguồn; không để source train/val giao target test; tổng số sau xử lý bằng số còn lại trong manifest; không chia test riêng cho mỗi model. Overlap audit chỉ để đảm bảo tính toàn vẹn, không dùng nhãn target test để chọn hyperparameter. Nếu test thiếu lớp, báo NA và xin quyết định.

### 5.2. RF và SVM

- Thống nhất cùng nhóm phiên bản lexical extractor từ raw URL: ví dụ độ dài, số dấu chấm, dấu gạch nối, chữ số, entropy và một số thống kê host/path/query. Ghi định nghĩa cụ thể và thứ tự feature; không dùng thông tin DNS, truy cập trang, nhãn, nguồn, hay feature tính sẵn chưa rõ provenance. Kiểm tính hữu hạn và trường hợp parser lỗi.
- **RF:** thử giới hạn `n_estimators`, `max_depth`, `min_samples_leaf`, `class_weight` theo budget đã đăng ký; xử lý thiếu bằng imputer fit train nếu cần.
- **SVM tuyến tính:** xác nhận implementation học phần, cấu hình và quyền thay thế; imputer và `StandardScaler` được fit trên train của từng fold. `decision_function` là **margin**, không mặc định là xác suất; nếu calibration được duyệt thì chỉ dùng source train/validation.
- Giữ test manifest, feature schema, seed và quy tắc ngưỡng chung. Không cần scaler cho RF trừ khi quy trình chung quy định; mọi scaler dùng cho SVM không được fit trên target.

### 5.3. Character-level 1D-CNN

- Chuẩn hóa chuỗi theo quy tắc đã khóa, giữ case path/query; tạo từ điển cố định được định nghĩa trước hoặc fit **chỉ source train**. Đảm bảo chỉ số PAD/UNK riêng, encode test ký tự lạ thành UNK.
- Chọn `max_length` hằng số đăng ký trước hoặc từ phân vị **source train**; báo tỷ lệ cắt theo partition/nguồn sau đánh giá, không dùng tỷ lệ test để thay length. Ghi quy tắc giữ đầu/cuối chuỗi.
- Kiến trúc baseline: embedding → **một Conv1D** → global max pooling → dropout → đầu ra nhị phân. Đảm bảo padding không tạo tín hiệu giả chi phối pooling: kiểm bằng unit test, và xử lý mask/chiều dài hợp lệ phù hợp framework; ghi rõ hành vi chuỗi ngắn/rỗng.
- Đăng ký trước search space và early stopping trên source validation, ví dụ embedding 32–64, filters 64–128, kernel 3–5 và Adam; đây là **gợi ý**, không phải thông số tối ưu. Lưu best checkpoint, seed, version, thiết bị, số epoch và thời gian thực tế. Đặt ngưỡng trên score validation và khóa trước test.
- CNN này không phải tái lập toàn bộ Aljofey/URLNet; hai nhánh dùng representation khác nhau nên kết quả không chứng minh riêng tác động kiến trúc.

### 5.4. Tuning, khóa và ma trận đánh giá

- Đề xuất: tối đa **4 cấu hình/model/source**, 1 seed chính; chỉ là trần minh họa, quyết định sau pilot. Chọn config theo **average precision trên source validation**; báo toàn bộ số trials và failure. Nếu dùng cùng validation để chọn threshold, nêu rủi ro overfit; có thể tách group-validation để chọn ngưỡng nếu đủ dữ liệu và đã đăng ký.
- Ví dụ quy tắc threshold: trong source validation chọn ngưỡng có recall cao nhất thỏa FPR ≤ 1%; hòa thì ưu tiên ngưỡng cao hơn. Trước chạy, nhóm phải chốt số negative và domain tối thiểu để đánh giá điều kiện này và thế nào là ngưỡng hữu dụng. Nếu không đạt, đánh dấu không đủ bằng chứng, dùng fallback đăng ký sẵn: `0.5` cho xác suất; `0` cho margin SVM chưa hiệu chuẩn. FPR ≤ 1% trên validation **không đảm bảo** trên target test.
- Model train A chỉ tune A_val, sau đó đánh giá A_test, B_test, C_test; lặp tương tự cho B và C. B/C vẫn có thể là source trong hàng riêng: zero-shot chỉ nói về **từng hướng**.

| Train / validation | Test A | Test B | Test C |
|---|---|---|---|
| A | A→A | A→B | A→C |
| B | B→A | B→B | B→C |
| C | C→A | C→B | C→C |

Nhân bảng này cho **RF, SVM, CNN**. Chi phí tối thiểu sau tuning: 3 model × 3 source = 9 fit cuối, mỗi fit 3 target = 27 ô; khoảng 36 candidate fits nếu chạy đủ 4 cấu hình, cộng tối đa 9 final refit nếu refit riêng. Early stopping, folds, seed phụ và retries có thể tăng chi phí. Nếu tái dùng candidate thay vì refit thì phải mô tả; không cộng trùng.

### 5.5. Tổng hợp và thảo luận

- Mỗi ô ghi `TP, FP, TN, FN`, support hai lớp và prevalence, phishing precision/recall/F1, FPR, AP, ROC-AUC, balanced accuracy, ngưỡng, source/target và số mẫu bị loại. Nếu thiếu lớp hoặc mẫu số bằng 0, ghi NA kèm lý do; quy định trước cách tính PR-AUC là AP.
- Tổng hợp ba heatmap 3×3; confusion matrix và so sánh model trên **cùng target cohort/hướng**. PR curve và bootstrap theo domain tùy đủ dữ liệu/tài nguyên; khoảng bootstrap test với model cố định không phản ánh biến thiên lúc train.
- Báo hardware, thời gian, peak RAM/GPU nếu đo được, trials, seed, truncation và lỗi; so RF với TV1, SVM với Tân khi config/seed/manifest tương ứng. Hai bản chạy cùng seed không phải hai mẫu thống kê độc lập.
- Không quy chênh lệch cho riêng model nếu feature, phân phối, tuning hoặc compute khác; không khẳng định CNN chắc thắng. Không đưa URL gốc vào ví dụ lỗi công khai.

## 6. Rủi ro và phương án xử lý

| Rủi ro | Cách phát hiện | Xử lý / người quyết định |
|---|---|---|
| Thiếu URL, nhãn, quyền hoặc phiên bản không khớp | G1, kiểm metadata và file | Dừng nguồn đó; hỏi nhóm/giảng viên trước khi thay hoặc thay đổi phạm vi. |
| Trùng/xung đột nhãn hoặc split mất một lớp | Audit global group + thống kê | Dừng G2; nhóm thống nhất quy tắc và tạo manifest mới trước chạy, báo số mẫu loại. |
| Máy/quota không đủ | Pilot sau duyệt, đo thực tế | Nhóm phê duyệt budget mới, phân giai đoạn A→B→C; không đổi test cohort riêng để làm đẹp kết quả. Nếu giảm train theo group phải định trước và công bố. |
| SVM không phù hợp rubric hoặc tốn tài nguyên | Xác nhận `SVC` / `LinearSVC`, pilot | Xin phép thay implementation; không khẳng định hai bản tương đương. |
| FPR validation không đáng tin hoặc metric không xác định | Kiểm support/group và mẫu số | Báo thiếu bằng chứng/NA; fallback đăng ký sẵn, không hứa FPR test. |
| CNN muốn cải tiến sau khi thấy test | So log thời điểm chốt và test | Đánh dấu exploratory; muốn khẳng định cải tiến cần target test độc lập chưa mở, audit overlap. Nếu đăng ký cả baseline/cải tiến trước test thì báo cả hai. |
| Rò rỉ file/URL hoặc phân quyền không rõ | Review nơi lưu và quyền chia sẻ | Chỉ chia sẻ theo license, giữ URL thô ngoài Git/báo cáo công khai; dùng dữ liệu giả cho test code. |

## 7. Checklist bàn giao

- [ ] Data cards A/B/C, mapping và checksum; quyền và các thay đổi protocol được xác nhận.
- [ ] Manifest phiên bản/seed, kiểm toàn nguồn không giao group, bảng overlap và số lượng trước/sau lọc; không chia sẻ manifest nhạy cảm trái quyền.
- [ ] Code RF/SVM/CNN, config, môi trường/dependency versions, script hoặc notebook tái lập, test parser/split/preprocessing/tokenizer/padding.
- [ ] 9 model-source đã khóa, threshold, tokenizer/checkpoint (lưu nơi riêng được phép), log train/validation và trial.
- [ ] 27 ô metric cho 3 bảng 3×3; bảng chi tiết, confusion matrix, support, AP, ngưỡng, lý do NA và tài nguyên; biểu đồ đúng dữ liệu thật.
- [ ] Đối chiếu RF/SVM, phân tích lỗi an toàn, giới hạn và phần báo cáo/slides; nhận review từ Tân, review TV1, ghi tình trạng tái lập và blocker.
- [ ] Không commit dataset, secret, URL thô, checkpoint hoặc output nặng; ghi đường dẫn/kênh chia sẻ nội bộ được phép thay cho nội dung nhạy cảm.
