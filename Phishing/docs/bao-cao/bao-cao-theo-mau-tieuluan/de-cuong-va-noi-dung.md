# PHÂN LOẠI URL PHISHING VÀ ĐÁNH GIÁ KHẢ NĂNG TỔNG QUÁT HÓA GIỮA HAI NGUỒN DỮ LIỆU

BÁO CÁO TIỂU LUẬN HỌC MÁY

Cơ sở đào tạo: [Cần xác nhận]
Giảng viên hướng dẫn: [Cần xác nhận]
Thành viên thực hiện và mã sinh viên: [Cần xác nhận]
Lớp và nhóm: [Cần xác nhận]
Thời gian: [Cần xác nhận]

# LỜI CẢM ƠN

Nhóm xin cảm ơn giảng viên và những người đã hỗ trợ trong quá trình học tập, thực hiện đề tài. Thông tin cá nhân và lời cảm ơn cụ thể cần được nhóm kiểm tra, bổ sung trước khi nộp.

# CHƯƠNG 1. GIỚI THIỆU

## 1.1. Bối cảnh và bài toán

Phishing thường sử dụng thông điệp hoặc trang giả mạo để thuyết phục người dùng cung cấp thông tin. Phân loại URL có thể hỗ trợ sàng lọc trước khi truy cập, nhưng không thay thế việc xác minh website. Một cảnh báo nhầm gây phiền hà cho người dùng; một URL phishing bị bỏ sót có thể dẫn đến rủi ro. Vì vậy, accuracy đơn lẻ không đủ để đánh giá hệ thống.

Bài toán có đầu vào là chuỗi URL, nhãn 0 là benign và nhãn 1 là phishing. Nghiên cứu chỉ dùng thông tin từ chuỗi, không mở website hoặc thu thập HTML, DNS. Điểm mô hình được chuyển thành dự đoán bằng ngưỡng chọn trên validation của nguồn huấn luyện. Điểm của LinearSVC là margin, không phải xác suất đã hiệu chỉnh.

## 1.2. Mục tiêu

Nghiên cứu khảo sát tài liệu và đặc điểm dữ liệu; so sánh ba baseline khi đánh giá cùng nguồn và chéo nguồn; kiểm định siêu tham số RF và LinearSVC; phân tích từng thay đổi đặc trưng so với đối chứng; và dùng SHAP mô tả cách hai mô hình sử dụng đặc trưng. Hai bộ là PhiUSIIL (A) và URL-Phish v2 (B). Ký hiệu A→B nghĩa là train trên A và đánh giá trên B, với phân vùng cụ thể ghi riêng trong bảng.

Character CNN chỉ có baseline chạy một epoch. Không thực hiện thêm tuning hay ablation CNN. Kết quả test A/B từng được xem trước khi thiết kế các phân tích bổ sung; các so sánh vì vậy mang tính thăm dò, không phải kiểm chứng cuối cùng độc lập.

## 1.3. Quy trình thực hiện

Quy trình gồm khảo sát nguồn và nghiên cứu liên quan; chuẩn hóa nhãn, lọc URL và chia theo nhóm miền; phân tích đặc trưng train; huấn luyện và đánh giá baseline; kiểm định RF/LinearSVC và thay từng nhóm đặc trưng; cuối cùng giải thích bằng SHAP và phân tích hạn chế. Bảng hỏi người dùng không được tiến hành; phần khảo sát ở đây là khảo sát tài liệu và khảo sát dữ liệu, không có số liệu điều tra được tạo thêm.

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT

## 2.1. Các thuật toán

{{LY_THUYET_MODELS}}

{{CNN_FIGURE}}

## 2.2. Các độ đo đánh giá

{{LY_THUYET_METRICS}}

## 2.3. Kiến thức mở rộng ngoài chương trình

### 2.3.1. Giải thích dự đoán bằng SHAP

{{LY_THUYET_SHAP}}

### 2.3.2. Khảo sát các hướng nghiên cứu

Khảo sát dưới đây lựa chọn các công trình gần câu hỏi nghiên cứu, không phải tổng quan hệ thống. Tang và Mahmoud [10] phân loại các hướng phát hiện phishing dựa trên URL, nội dung và thông tin bên ngoài. Cách tiếp cận chỉ dùng URL giảm nhu cầu truy cập trang nhưng cũng bỏ qua thông tin nội dung có thể hữu ích.

Le và cộng sự [6] đề xuất URLNet, kết hợp CNN mức ký tự và mức từ để học biểu diễn URL. Baseline Character CNN trong báo cáo chỉ xử lý ký tự và đơn giản hơn; không coi đó là bản tái hiện URLNet. Prasad và Chandra [11] giới thiệu PhiUSIIL cùng phương pháp dùng đặc trưng URL, HTML và học tăng dần. Nghiên cứu hiện tại chỉ dùng lại chuỗi URL, nên kết quả không thể so trực tiếp với hệ thống gốc.

Rashid và cộng sự [12] nghiên cứu chuyển mô hình giữa các bộ URL phishing và thảo luận ảnh hưởng của khác biệt biểu diễn; kết quả cho thấy cần đánh giá ngoài nguồn. Nghiên cứu này trước hết giữ ngưỡng nguồn khi chuyển sang bộ đích; không gọi việc sử dụng nhãn đích để hiệu chỉnh là zero-shot. Sự khác biệt về nguồn dữ liệu, phân vùng và metric khiến điểm số giữa các công trình không thể so trực tiếp.

# CHƯƠNG 3. DỮ LIỆU

## 3.1. Nguồn dữ liệu

Nguồn A là PhiUSIIL [2], nguồn B là URL-Phish v2 [3]. Mỗi bộ cung cấp URL và nhãn nhưng có thêm những trường khác nhau; nghiên cứu chỉ lấy URL và nhãn rồi tính lại biểu diễn chung. Quy ước của A là 0 phishing, 1 legitimate; nhãn được đảo về 0 benign, 1 phishing. Với B, nhãn được ánh xạ về cùng quy ước. Bản A dùng trong lần thực nghiệm bổ sung được khôi phục từ một mirror, kiểm tra SHA-256 khớp bản thực nghiệm gốc; không tự suy ra quyền phân phối của mirror.

{{CLEANING}}

## 3.2. Bộ 1: PhiUSIIL

UCI mô tả bản gốc gồm 235.795 dòng, trong đó 134.850 legitimate và 100.945 phishing [2]. Sau lọc URL không hỗ trợ, thực nghiệm giữ 234.403 dòng. Không dùng các cột HTML hay điểm tính sẵn làm đầu vào. Các tỷ lệ dưới đây tính trên train, tách theo nhãn và theo dòng, không đại diện toàn bộ Internet.

Trong train A, tất cả benign có scheme HTTPS và path rỗng, trong khi tỷ lệ HTTPS của phishing là 48,53% và path rỗng là 40,57%. Sự khác biệt này mô tả dữ liệu được lấy mẫu, không phải quy tắc chung để nhận diện website an toàn.

## 3.3. Bộ 2: URL-Phish v2

Bộ B được cung cấp với URL và nhãn nhị phân; sau lọc còn 116.560 dòng. Phân bố train B khác A: benign/phishing có tỷ lệ HTTPS tương ứng 34,84%/92,52%; path rỗng 10,99%/7,12%. Tập benign B có nhiều path chỉ gồm dấu /, trong khi benign A được ghi với path rỗng. Việc hai nguồn ghi URL khác nhau có thể ảnh hưởng đến mô hình học từ chuỗi.

## 3.4. So sánh hai bộ dữ liệu

{{EDA_STRUCTURE}}

{{PATH_FIGURE}}

{{EDA_QUANTILES}}

{{EDA_NONZERO}}

Trung vị độ dài URL benign/phishing là 27/34 ký tự ở A và 26/38 ở B. Tỷ lệ query không rỗng ở A benign/phishing là 0%/5,89%, ở B là 1,98%/14,89%. Trung vị không mô tả hết nhóm thiểu số; bảng tỷ lệ khác 0 bổ sung cho các đặc trưng có nhiều giá trị bằng 0. Các đặc trưng có thể tương quan, do đó không nên xem chúng là bằng chứng độc lập.

Một phân tích riêng trên danh sách tối đa 10.000 character 3–5 gram được chọn từ train mỗi nguồn cho thấy giao nhau 6.121 đặc trưng, còn 3.879 đặc trưng nằm riêng trong từng danh sách. Top-K riêng không có nghĩa đặc trưng vắng mặt hoàn toàn ở nguồn kia. Phép phân tích dùng train không nhãn của cả hai nguồn và không phải thiết lập chỉ biết nguồn huấn luyện.

# CHƯƠNG 4. PHƯƠNG PHÁP

## 4.1. Chia dữ liệu và chống rò rỉ

Nhóm miền đăng ký được xác định bằng Public Suffix List offline, bao gồm private suffix. Hàm băm seed 42 phân miền vào train, validation và test theo tỷ lệ mục tiêu 70/15/15. Cùng miền trong A và B được đưa vào cùng phân vùng; tỷ lệ dòng thực tế không nhất thiết bằng tỷ lệ mục tiêu. Bản ghi trùng được giữ trong cùng phân vùng và miền không được đưa vào như đặc trưng định danh.

{{SPLIT}}

Audit trên toàn bộ dữ liệu, kể cả test đã xem, ghi nhận 595 URL chuẩn hóa và 7.135 nhóm miền xuất hiện ở cả A và B; có 2.604 dòng trùng lặp toàn cục theo audit. Tách miền giảm nguy cơ trùng miền qua các phân vùng, nhưng chưa loại trừ liên hệ chiến dịch hoặc thời gian.

## 4.2. Sự khác nhau giữa tập train và tập test

Train dùng để fit mô hình và chọn siêu tham số bằng CV theo nhóm; validation nguồn dùng chọn ngưỡng; test dùng báo hiệu năng. Hai test có tỷ lệ lớp khác nhau, do đó precision và F1 có thể đổi theo tỷ lệ lớp ngay cả khi đặc tính phân loại khác không đổi. Báo cáo chưa thực hiện kiểm định tổng quát chênh lệch phân phối train–test cho toàn bộ đặc trưng; không coi bảng thống kê train là kết quả kiểm định này.

## 4.3. Tiền xử lý và tạo đặc trưng

{{FEATURE_BODY}}

{{FEATURE_DEFINITION}}

{{SHAP_DESIGN}}

## 4.4. Cách chọn siêu tham số, mô hình và ngưỡng

{{TUNING_DESIGN}}

{{CV_GRID}}

Ngưỡng cho từng mô hình tối đa recall trên validation nguồn trong các ngưỡng có FPR ≤1%, nếu đủ tối thiểu 100 benign và 30 nhóm miền benign; nếu không đủ điều kiện, mã dùng ngưỡng dự phòng và ghi lại phương pháp. Ngưỡng được giữ khi áp sang nguồn khác. Điều kiện FPR trên validation không bảo đảm FPR tương tự trên test hay trong vận hành. Validation nguồn vừa chọn ngưỡng vừa báo điểm nên không độc lập.

# CHƯƠNG 5. KẾT QUẢ TRÊN BỘ 1 (PHIUSIIL)

## 5.1. So sánh các mô hình

Bảng dưới dùng test đã quan sát, các cột train và test được tách riêng. Chênh lệch F1 giữa hai tập còn chịu ảnh hưởng của tỷ lệ lớp.

{{BASELINE_A}}

RF train A đạt F1 98,96% trên test A và 16,68% trên test B. Trong 15.053 benign B-test, 14.042 bị cảnh báo nhầm, tương ứng FPR 93,28%. CNN có F1 99,16% trên A-test và 16,61% trên B-test; đây là baseline một epoch, không đủ căn cứ kết luận về tiềm năng tốt nhất của CNN.

## 5.2. Mô hình được chọn và độ tin cậy

Không chọn một mô hình triển khai cuối cùng vì chưa có tập xác nhận độc lập. Hai bảng sau đối chiếu RF và LinearSVC với chính baseline, mỗi mô hình có ngưỡng được chọn lại riêng; thay đổi do đó bao gồm cả cấu hình lẫn ngưỡng.

{{TUNED_RF_A}}

{{TUNED_SVC_A}}

RF chọn max_depth=20, min_samples_leaf=5; LinearSVC chọn C=0,01. RF A→A có F1 test từ 98,96% lên 99,09%, nhưng FPR A→B sau kiểm định vẫn 93,30%. Ba fold và một seed không đủ chứng minh độ ổn định; chưa có khoảng tin cậy cho sai số test do thay đổi dữ liệu huấn luyện.

## 5.3. Quá khớp, dưới khớp và ảnh hưởng của tham số

{{CV_GRID_A}}

Các giá trị AP trên ba fold cho thấy ảnh hưởng trong lưới đã thử, không chứng minh tham số tối ưu nói chung. Chưa xây dựng learning curve hay so sánh đầy đủ train–validation để chẩn đoán quá khớp hoặc dưới khớp, và không quy chênh lệch chéo nguồn đơn thuần cho một trong hai hiện tượng đó.

## 5.4. Thử nghiệm đặc trưng và độ nhạy với làm sạch

Mỗi bảng so một biến thể với V0 trên cùng mô hình, nguồn train và validation. Các mô hình dùng cấu hình đối chứng ban đầu, fit lại và chọn ngưỡng riêng. V1 bỏ cờ HTTPS; V2 dùng hostname; H+S, H+P và H+Q thêm lần lượt scheme, path và query vào hostname. Ngoại trừ V1, mỗi biến thể thay nhiều thành phần nên không cô lập một nguyên nhân.

{{ABL_V1_A}}

{{ABL_V2_A}}

{{ABL_HS_A}}

{{ABL_HP_A}}

{{ABL_HQ_A}}

LinearSVC A→B validation: V0 có recall 98,68%, FPR 92,39%; V2 có recall 30,96%, FPR 0,78%. H+Q đạt recall 43,93%, F1 53,77% và FPR 2,66%, so với F1 22,54% của V0. Mức FPR thấp hơn đi cùng giảm recall; không thể kết luận mô hình mới tốt hơn cho mọi mục tiêu. Bootstrap ghép cặp 200 lần theo miền cho chênh lệch F1 H+Q−V0 là [19,02; 42,55] điểm phần trăm, có điều kiện mô hình và ngưỡng đã fit; không bao gồm biến thiên huấn luyện lại.

Độ nhạy với các quy tắc làm sạch chưa được thử nghiệm riêng. Việc so sánh trước và sau lọc không được suy ra từ các bảng ablation đặc trưng.

## 5.5. Giải thích mô hình bằng SHAP

{{SHAP_RF_A}}

{{SHAP_SVC_A}}

{{SHAP_FEATURES}}

{{SHAP_INTERPRETATION}}

Các bảng dùng 100 dòng cho mỗi lớp trong từng tập validation, với nền và thang đo riêng theo mô hình. Giá trị nhóm là mean(abs(tổng SHAP của nhóm)), trong đó các đóng góp trái dấu có thể triệt tiêu. SHAP mô tả mô hình và mẫu được chọn, không chứng minh quan hệ nhân quả.

## 5.6. Hiệu chỉnh xác suất và conformal prediction

Chưa thực hiện hiệu chỉnh xác suất, reliability curve hoặc conformal prediction. Điểm RF không được mặc định là xác suất đã hiệu chỉnh; margin của LinearSVC không phải xác suất. Ngưỡng dự đoán là một bước khác với hiệu chỉnh xác suất.

## 5.7. Phân tích lỗi

Mô hình RF train A báo nhầm phần lớn benign của B-test, trong khi kết quả cùng nguồn cao hơn nhiều. HTTPS, cấu trúc path và phân bố ký tự cùng thay đổi giữa các nguồn; EDA, ablation và SHAP phù hợp với giả thuyết mô hình nhạy với cách ghi URL, nhưng chưa xác định được nguyên nhân duy nhất. Không công bố URL hoặc tên miền của từng trường hợp lỗi.

# CHƯƠNG 6. KẾT QUẢ TRÊN BỘ 2 (URL-PHISH V2)

## 6.1. So sánh các mô hình

{{BASELINE_B}}

CNN baseline train B đạt F1 82,89% trên B-test và 59,27% trên A-test; recall chiều B→A là 42,12%. RF baseline B→A có recall 31,25%, khác với kiểu lỗi cảnh báo nhầm cao ở chiều A→B. Các kết quả là mô tả trên hai tập test đã xem.

## 6.2. Xử lý mất cân bằng lớp

B-train có 69.910 benign và 13.085 phishing; B-test có 15.053 benign và 1.433 phishing. Vì tỷ lệ lớp lệch, báo cáo dùng precision, recall, F1, FPR và AP thay cho chỉ accuracy. Chưa thực hiện so sánh có kiểm soát giữa các phương án lấy mẫu lại hay trọng số lớp; không kết luận một kỹ thuật xử lý mất cân bằng là tốt nhất.

## 6.3. Mô hình được chọn và độ tin cậy

{{TUNED_RF_B}}

{{TUNED_SVC_B}}

RF chọn max_depth=20, min_samples_leaf=5; LinearSVC chọn C=10. RF B→B tăng F1 test từ 75,67% lên 76,65%; B→A tăng từ 47,26% lên 50,93%, recall từ 31,25% lên 34,27%. Ngưỡng được chọn lại, các kết quả mang tính thăm dò và chưa chứng minh hiệu năng với nguồn mới.

## 6.4. Quá khớp, dưới khớp và ảnh hưởng của tham số

{{CV_GRID_B}}

AP giữa các fold B dao động đáng kể. LinearSVC C=10 đạt AP trung bình 79,4271%, chỉ hơn C=1 khoảng 0,0031 điểm phần trăm; không đủ bằng chứng để nói lựa chọn này ổn định. Chưa có learning curve hay phân tích đầy đủ để kết luận quá khớp, dưới khớp.

## 6.5. Thử nghiệm đặc trưng và độ nhạy với làm sạch

Mỗi bảng sau giữ V0 làm đối chứng riêng cho một biến thể, trên validation và cấu hình ban đầu. Ngưỡng được chọn lại cho từng mô hình; các số liệu không phải kết quả test độc lập.

{{ABL_V1_B}}

{{ABL_V2_B}}

{{ABL_HS_B}}

{{ABL_HP_B}}

{{ABL_HQ_B}}

Các đánh đổi giữa recall và FPR cần được đọc riêng theo từng bảng; không suy rộng kết luận ở chiều A→B sang chiều B→A. Chưa có thí nghiệm thay quy tắc làm sạch để ước lượng độ nhạy của kết quả.

## 6.6. Giải thích mô hình bằng SHAP

{{SHAP_RF_B}}

{{SHAP_SVC_B}}

SHAP được tính theo từng mô hình train B, cho mẫu validation ở cả hai nguồn. Giá trị phụ thuộc dữ liệu nền và cách giải thích; không so trực tiếp độ lớn RF với LinearSVC và không xem thứ hạng mẫu nhỏ là thứ hạng ổn định trên toàn bộ dữ liệu.

## 6.7. Hiệu chỉnh xác suất và conformal prediction

Chưa tiến hành hiệu chỉnh xác suất hoặc conformal prediction cho bộ B. Không có số đo coverage, calibration error hay biểu đồ hiệu chỉnh để báo cáo.

## 6.8. Phân tích lỗi

Trong chiều B→A, recall RF baseline test là 31,25%, nghĩa là phần lớn phishing trong A-test bị bỏ sót ở ngưỡng đã chọn. Chênh lệch phân bố và tỷ lệ lớp là các yếu tố cần xem xét, nhưng kết quả hiện tại chưa chỉ ra nguyên nhân riêng cho từng lỗi. Cần một cohort mới để kiểm tra các giả thuyết này.

# CHƯƠNG 7. TỔNG HỢP, TRIỂN KHAI VÀ KẾT LUẬN

## 7.1. So sánh xu hướng giữa hai thí nghiệm

Kết quả cùng nguồn cao không bảo đảm chuyển nguồn. A→B có FPR rất cao ở RF và LinearSVC; B→A lại có recall thấp. Chọn tham số bằng AP theo ba fold chưa giải quyết được vấn đề đó. Việc thay nhóm đặc trưng có thể đổi đánh đổi giữa cảnh báo nhầm và bỏ sót, nhưng chưa có cấu hình được xác nhận là tối ưu cho dữ liệu mới.

## 7.2. Triển khai

Chưa triển khai hệ thống thực tế. Một phương án thử nghiệm cần đánh giá ở chế độ giám sát, không tự chặn chỉ dựa vào một mô hình; ghi nhận cảnh báo tổng hợp, phân quyền và bảo vệ dữ liệu. Cần xác định chi phí FP/FN, kiểm tra dữ liệu mới và hiệu chỉnh ngưỡng trên tập tách biệt trước khi cân nhắc vận hành. Không khẳng định mức FPR trên validation sẽ được duy trì.

## 7.3. Hạn chế

Hai nguồn có thể khác về cách thu thập, nhãn và thời điểm. Tách theo miền không loại trừ liên hệ chiến dịch; các dòng trùng được giữ cùng phân vùng. Test A/B đã được xem, validation cùng nguồn đã tham gia chọn ngưỡng, và các phân tích bổ sung là hậu nghiệm. Ba fold, một seed, 100 dòng mỗi lớp cho SHAP và 200 vòng bootstrap trong một phép so sánh chưa phản ánh toàn bộ bất định. CNN mới chạy một epoch; chưa khảo sát độ ổn định nền SHAP, chưa đo hiệu chỉnh xác suất, conformal hoặc learning curve.

## 7.4. Hướng phát triển

Thu thập hoặc lựa chọn cohort mới có nguồn gốc, nhãn và thời điểm xác minh; kiểm tra overlap và cố định quy trình trước khi đánh giá. Bổ sung lặp seed, phân tích theo chiến dịch và thời gian, đánh giá recall ở vùng FPR thấp và khoảng bất định phù hợp. Nếu dùng nhãn đích để điều chỉnh ngưỡng, cần tách tập calibration đích khỏi tập test và báo rõ đây không còn là zero-shot.

## 7.5. Kết luận

Nghiên cứu cho thấy mô hình có thể đạt kết quả cao cùng nguồn nhưng suy giảm mạnh khi áp sang nguồn khác. Những khác biệt về scheme và cấu trúc URL cho thấy lý do cần khảo sát dữ liệu trước khi diễn giải điểm số. Các phép kiểm định và SHAP bổ sung thông tin về hành vi mô hình, song chưa thay thế được một đánh giá độc lập trước triển khai.

# TÀI LIỆU THAM KHẢO

{{REFERENCES}}

[10] L. Tang và Q. H. Mahmoud, “A Survey of Machine Learning-Based Solutions for Phishing Website Detection”, Machine Learning and Knowledge Extraction, 2021. https://doi.org/10.3390/make3030034
[11] A. Prasad và S. Chandra, “PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning”, Computers & Security, 2024. https://doi.org/10.1016/j.cose.2023.103545
[12] A. Rashid và cộng sự, “Phishing URL detection generalisation using Unsupervised Domain Adaptation”, Computer Networks, 2024. https://doi.org/10.1016/j.comnet.2024.110398

# PHỤ LỤC. NGUỒN SỐ LIỆU VÀ TÁI LẬP

Các bảng được dựng từ các JSON tổng hợp KET-QUA-CHAN-DOAN-CHEO-DATASET, KET-QUA-KIEM-DINH-SIEU-THAM-SO, KET-QUA-ABLATION-VALIDATION, KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION và KET-QUA-SHAP-VA-EDA-DAC-TRUNG trong thư mục ghi-chu của dự án. Protocol tương ứng ghi seed, phiên bản, cách chọn mẫu, ngưỡng và nguồn dữ liệu. Không đưa URL thô, tên miền hay dự đoán từng dòng vào báo cáo.
