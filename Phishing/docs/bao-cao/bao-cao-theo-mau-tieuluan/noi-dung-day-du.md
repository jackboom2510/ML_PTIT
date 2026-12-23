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

Random Forest [4] gồm nhiều cây quyết định; mỗi cây được học trên mẫu bootstrap và xem xét một tập đặc trưng ứng viên khi phân chia. Điểm lớp phishing là trung bình tỷ lệ lớp tại các lá của các cây. Baseline đã chạy dùng 150 cây, seed 42 và các mặc định còn lại theo phiên bản thư viện. Điểm này không tự bảo đảm được hiệu chỉnh xác suất cho một nguồn mới.

LinearSVC [5] học điểm tuyến tính f(x)=w·z+b với z là vector 17 đặc trưng sau StandardScaler. Scaler chỉ được fit trên train tương ứng và fit lại trong từng fold. Giá trị C điều khiển đánh đổi giữa điều chuẩn và lỗi biên; score của LinearSVC là margin, không phải xác suất. C và các tham số khác không được suy ra từ tập test.

Character CNN biểu diễn URL theo chuỗi ký tự: ASCII in được có mã riêng, ký tự khác dùng UNK, chuỗi ngắn được padding. Chiều dài lấy phân vị 95% của train nguồn và giới hạn 3–256 ký tự. Kiến trúc gồm embedding 32 chiều, Conv1d 64 bộ lọc kích thước 3, ReLU, masked max pooling, dropout 0,2 và lớp một logit. Mô hình dùng Adam learning rate 0,001, batch 256 và BCEWithLogitsLoss. Lần baseline đã lưu chỉ chạy một epoch. Đây là mô hình baseline đơn giản của nhóm, không phải toàn bộ URLNet [6].

[Hình 2.1: sơ đồ Character CNN được nhúng trong bản DOCX]

## 2.2. Các độ đo đánh giá

Với phishing là lớp dương, TP là phishing được phát hiện, FN là phishing bị bỏ sót, FP là benign bị cảnh báo nhầm, còn TN là benign không bị cảnh báo. Recall = TP/(TP+FN); precision = TP/(TP+FP); FPR = FP/(FP+TN); F1 = 2TP/(2TP+FP+FN). FPR có mẫu số là nhóm benign, không phải tổng tất cả URL. AP là tổng precision có trọng số theo phần tăng recall; AP phụ thuộc tỷ lệ lớp dương và không mặc định là diện tích hình thang của đường PR [7].

Ngưỡng cho mỗi mô hình được chọn trên validation nguồn bằng cách tối đa recall trong các ranh giới điểm thỏa FPR không quá 1%, nếu có ít nhất 100 dòng benign và 30 nhóm miền benign. Nếu điều kiện không đủ hoặc không tìm thấy ứng viên hữu hạn, mã dùng ngưỡng dự phòng và ghi phương pháp. Ngưỡng sau chọn được giữ cố định khi đánh giá trên nguồn còn lại. FPR ≤1% trên validation nguồn không bảo đảm điều kiện tương tự trên test hoặc nguồn đích. Validation nguồn vừa tham gia chọn ngưỡng vừa báo điểm nên không độc lập.

## 2.3. Kiến thức mở rộng ngoài chương trình

### 2.3.1. Giải thích dự đoán bằng SHAP

SHAP dựa trên giá trị Shapley, một cách phân bổ đóng góp của từng đặc trưng cho chênh lệch giữa đầu ra mô hình và giá trị nền [8]. Với M đặc trưng, mô hình giải thích một quan sát x dưới dạng f(x)=φ₀+Σjφj(x), trong đó φ₀ là giá trị nền, còn φj là phần đóng góp được phân bổ cho đặc trưng j. Với F là tập M đặc trưng và vₓ(S) là giá trị mô hình khi biết tập con S theo cách định nghĩa của bộ giải thích, φⱼ(x) = Σ_{S⊆F\{j}} [|S|!(M−|S|−1)!/M!] [vₓ(S∪{j})−vₓ(S)]. Tổng lấy trên mọi tập con không chứa j; trọng số phản ánh các thứ tự khác nhau khi đưa đặc trưng vào mô hình.

Định nghĩa giá trị mô hình khi một phần đặc trưng vắng mặt phụ thuộc phương pháp và tập nền. Vì vậy, SHAP không có một kết quả duy nhất tách rời lựa chọn phương pháp, phân phối nền và dữ liệu được giải thích. Giá trị dương đẩy score về phía phishing so với nền; giá trị âm kéo score theo chiều ngược lại. Dấu của SHAP không tự nói giá trị đặc trưng cao hay thấp, và không chứng minh đặc trưng gây ra hành vi phishing.

Trong nghiên cứu này, TreeExplainer [9] với tree_path_dependent giải thích đầu ra predict_proba lớp phishing của RF, dựa vào thống kê trọng số mẫu tại các nút cây đã fit trên train nguồn. LinearExplainer sử dụng masker Independent với 256 dòng train nguồn đã được chuẩn hóa để giải thích margin của LinearSVC. Giả định thay thế độc lập có thể tạo tổ hợp đặc trưng không thực tế khi các cột tương quan; phương pháp của RF và LinearSVC không dùng cùng định nghĩa nền. Giá trị SHAP RF theo thang đầu ra xác suất của mô hình còn LinearSVC theo margin, do đó không so sánh trực tiếp độ lớn giữa hai thuật toán.

Với mỗi nhóm G, báo cáo tính mean(|Σj∈G φj|) trên tập mẫu và nhãn đang xét. Các đóng góp trái dấu trong cùng nhóm có thể triệt tiêu trước khi lấy trị tuyệt đối. Đây là tổng đóng góp của các đặc trưng đã được gán vào nhóm, không phải một phép tính lại Shapley xem cả nhóm là một người chơi. SHAP mô tả hành vi mô hình đối với mẫu và nền đã chọn; không phải kiểm định nhân quả hay thước đo hiệu quả phát hiện.

### 2.3.2. Khảo sát các hướng nghiên cứu

Khảo sát dưới đây lựa chọn các công trình gần câu hỏi nghiên cứu, không phải tổng quan hệ thống. Tang và Mahmoud [10] phân loại các hướng phát hiện phishing dựa trên URL, nội dung và thông tin bên ngoài. Cách tiếp cận chỉ dùng URL giảm nhu cầu truy cập trang nhưng cũng bỏ qua thông tin nội dung có thể hữu ích.

Le và cộng sự [6] đề xuất URLNet, kết hợp CNN mức ký tự và mức từ để học biểu diễn URL. Baseline Character CNN trong báo cáo chỉ xử lý ký tự và đơn giản hơn; không coi đó là bản tái hiện URLNet. Prasad và Chandra [11] giới thiệu PhiUSIIL cùng phương pháp dùng đặc trưng URL, HTML và học tăng dần. Nghiên cứu hiện tại chỉ dùng lại chuỗi URL, nên kết quả không thể so trực tiếp với hệ thống gốc.

Rashid và cộng sự [12] nghiên cứu chuyển mô hình giữa các bộ URL phishing và thảo luận ảnh hưởng của khác biệt biểu diễn; kết quả cho thấy cần đánh giá ngoài nguồn. Nghiên cứu này trước hết giữ ngưỡng nguồn khi chuyển sang bộ đích; không gọi việc sử dụng nhãn đích để hiệu chỉnh là zero-shot. Sự khác biệt về nguồn dữ liệu, phân vùng và metric khiến điểm số giữa các công trình không thể so trực tiếp.

# CHƯƠNG 3. DỮ LIỆU

## 3.1. Nguồn dữ liệu

Nguồn A là PhiUSIIL [2], nguồn B là URL-Phish v2 [3]. Mỗi bộ cung cấp URL và nhãn nhưng có thêm những trường khác nhau; nghiên cứu chỉ lấy URL và nhãn rồi tính lại biểu diễn chung. Quy ước của A là 0 phishing, 1 legitimate; nhãn được đảo về 0 benign, 1 phishing. Với B, nhãn được ánh xạ về cùng quy ước. Bản A dùng trong lần thực nghiệm bổ sung được khôi phục từ một mirror, kiểm tra SHA-256 khớp bản thực nghiệm gốc; không tự suy ra quyền phân phối của mirror.

Bảng 3.1. Dữ liệu đầu vào và lọc URL

| Dataset | Số dòng đầu vào | URL không hỗ trợ | Số dòng giữ lại |
| --- | --- | --- | --- |
| A | 235.795 | 1.392 | 234.403 |
| B | 116.600 | 40 | 116.560 |

## 3.2. Bộ 1: PhiUSIIL

UCI mô tả bản gốc gồm 235.795 dòng, trong đó 134.850 legitimate và 100.945 phishing [2]. Sau lọc URL không hỗ trợ, thực nghiệm giữ 234.403 dòng. Không dùng các cột HTML hay điểm tính sẵn làm đầu vào. Các tỷ lệ dưới đây tính trên train, tách theo nhãn và theo dòng, không đại diện toàn bộ Internet.

Trong train A, tất cả benign có scheme HTTPS và path rỗng, trong khi tỷ lệ HTTPS của phishing là 48,53% và path rỗng là 40,57%. Sự khác biệt này mô tả dữ liệu được lấy mẫu, không phải quy tắc chung để nhận diện website an toàn.

## 3.3. Bộ 2: URL-Phish v2

Bộ B được cung cấp với URL và nhãn nhị phân; sau lọc còn 116.560 dòng. Phân bố train B khác A: benign/phishing có tỷ lệ HTTPS tương ứng 34,84%/92,52%; path rỗng 10,99%/7,12%. Tập benign B có nhiều path chỉ gồm dấu /, trong khi benign A được ghi với path rỗng. Việc hai nguồn ghi URL khác nhau có thể ảnh hưởng đến mô hình học từ chuỗi.

## 3.4. So sánh hai bộ dữ liệu

Bảng 3.2. Cấu trúc URL theo dataset và nhãn trên train (%)

| Dataset | Nhãn | HTTPS | Path rỗng | Path / | Path khác | Có query |
| --- | --- | --- | --- | --- | --- | --- |
| A | Benign | 100,00 | 100,00 | 0,00 | 0,00 | 0,00 |
| A | Phishing | 48,53 | 40,57 | 33,80 | 25,64 | 5,89 |
| B | Benign | 34,84 | 10,99 | 65,79 | 23,22 | 1,98 |
| B | Phishing | 92,52 | 7,12 | 38,46 | 54,42 | 14,89 |

[Hình 3.1: phân bố path được nhúng trong bản DOCX]

Bảng 3.3. Trung vị [Q1–Q3] của 17 đặc trưng theo dataset và nhãn trên train

| Đặc trưng | A benign | A phishing | B benign | B phishing |
| --- | --- | --- | --- | --- |
| url_length | 27 [24–30] | 34 [26–47] | 26 [22–32] | 38 [29–56] |
| host_length | 19 [16–22] | 22 [16–29] | 16 [13–20] | 20 [15–27] |
| path_length | 0 [0–0] | 1 [0–4] | 1 [1–1] | 6 [1–17] |
| query_length | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| digits | 0 [0–0] | 0 [0–5] | 0 [0–0] | 1 [0–7] |
| letters | 22 [18–25] | 25 [20–36] | 19 [16–25] | 29 [22–42] |
| dot | 2 [2–2] | 2 [2–3] | 2 [2–3] | 2 [2–2] |
| hyphen | 0 [0–0] | 0 [0–1] | 0 [0–0] | 0 [0–1] |
| underscore | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| slash | 2 [2–2] | 3 [2–3] | 3 [3–3] | 3 [3–4] |
| question | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| equal | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| ampersand | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| percent | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| at | 0 [0–0] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| https | 1 [1–1] | 0 [0–1] | 0 [0–1] | 1 [1–1] |
| entropy | 3,87 [3,73–3,99] | 4,06 [3,85–4,31] | 3,78 [3,61–3,96] | 4,18 [4,00–4,48] |

Bảng 3.4. Tỷ lệ đặc trưng khác 0 theo dataset và nhãn trên train (%)

| Đặc trưng | A benign | A phishing | B benign | B phishing |
| --- | --- | --- | --- | --- |
| url_length | 100,00 | 100,00 | 100,00 | 100,00 |
| host_length | 100,00 | 100,00 | 100,00 | 100,00 |
| path_length | 0,00 | 59,43 | 89,01 | 92,88 |
| query_length | 0,00 | 5,89 | 1,98 | 14,89 |
| digits | 2,65 | 47,27 | 4,26 | 57,50 |
| letters | 100,00 | 100,00 | 100,00 | 100,00 |
| dot | 100,00 | 100,00 | 100,00 | 100,00 |
| hyphen | 7,57 | 36,10 | 14,56 | 48,78 |
| underscore | 0,00 | 3,07 | 1,75 | 10,07 |
| slash | 100,00 | 100,00 | 100,00 | 100,00 |
| question | 0,00 | 5,94 | 1,98 | 14,91 |
| equal | 0,00 | 5,30 | 1,96 | 15,80 |
| ampersand | 0,00 | 2,49 | 0,50 | 11,05 |
| percent | 0,00 | 0,79 | 0,14 | 1,20 |
| at | 0,00 | 1,43 | 0,01 | 0,96 |
| https | 100,00 | 48,53 | 34,84 | 92,52 |
| entropy | 100,00 | 100,00 | 100,00 | 100,00 |

Trung vị độ dài URL benign/phishing là 27/34 ký tự ở A và 26/38 ở B. Tỷ lệ query không rỗng ở A benign/phishing là 0%/5,89%, ở B là 1,98%/14,89%. Trung vị không mô tả hết nhóm thiểu số; bảng tỷ lệ khác 0 bổ sung cho các đặc trưng có nhiều giá trị bằng 0. Các đặc trưng có thể tương quan, do đó không nên xem chúng là bằng chứng độc lập.

Một phân tích riêng trên danh sách tối đa 10.000 character 3–5 gram được chọn từ train mỗi nguồn cho thấy giao nhau 6.121 đặc trưng, còn 3.879 đặc trưng nằm riêng trong từng danh sách. Top-K riêng không có nghĩa đặc trưng vắng mặt hoàn toàn ở nguồn kia. Phép phân tích dùng train không nhãn của cả hai nguồn và không phải thiết lập chỉ biết nguồn huấn luyện.

# CHƯƠNG 4. PHƯƠNG PHÁP

## 4.1. Chia dữ liệu và chống rò rỉ

Nhóm miền đăng ký được xác định bằng Public Suffix List offline, bao gồm private suffix. Hàm băm seed 42 phân miền vào train, validation và test theo tỷ lệ mục tiêu 70/15/15. Cùng miền trong A và B được đưa vào cùng phân vùng; tỷ lệ dòng thực tế không nhất thiết bằng tỷ lệ mục tiêu. Bản ghi trùng được giữ trong cùng phân vùng và miền không được đưa vào như đặc trưng định danh.

Bảng 4.1. Phân bố nhãn sau lọc theo dataset và phân vùng

| Dataset | Tập | Benign | Phishing | Tổng | Phishing (%) |
| --- | --- | --- | --- | --- | --- |
| A | train | 94.562 | 71.320 | 165.882 | 42,99 |
| A | validation | 20.128 | 14.495 | 34.623 | 41,87 |
| A | test | 20.160 | 13.738 | 33.898 | 40,53 |
| B | train | 69.910 | 13.085 | 82.995 | 15,77 |
| B | validation | 15.028 | 2.051 | 17.079 | 12,01 |
| B | test | 15.053 | 1.433 | 16.486 | 8,69 |

Audit trên toàn bộ dữ liệu, kể cả test đã xem, ghi nhận 595 URL chuẩn hóa và 7.135 nhóm miền xuất hiện ở cả A và B; có 2.604 dòng trùng lặp toàn cục theo audit. Tách miền giảm nguy cơ trùng miền qua các phân vùng, nhưng chưa loại trừ liên hệ chiến dịch hoặc thời gian.

## 4.2. Sự khác nhau giữa tập train và tập test

Train dùng để fit mô hình và chọn siêu tham số bằng CV theo nhóm; validation nguồn dùng chọn ngưỡng; test dùng báo hiệu năng. Hai test có tỷ lệ lớp khác nhau, do đó precision và F1 có thể đổi theo tỷ lệ lớp ngay cả khi đặc tính phân loại khác không đổi. Báo cáo chưa thực hiện kiểm định tổng quát chênh lệch phân phối train–test cho toàn bộ đặc trưng; không coi bảng thống kê train là kết quả kiểm định này.

## 4.3. Tiền xử lý và tạo đặc trưng

Theo cấu trúc URI [1], trong ví dụ giả lập https://example.com/login?next=account, https là scheme, example.com là hostname, /login là path và next=account là query. URL không có path và URL có path chỉ gồm / được parser phân biệt; không mặc định các phép sửa chuỗi đều giữ nguyên nội dung hay nhãn. HTTPS mô tả scheme được ghi trong URL, không chứng minh website an toàn.

RF và LinearSVC dùng cấu hình V0 gồm 17 đặc trưng tính từ cùng chuỗi URL cho cả A/B. Nhóm đặc trưng, cách tính và phạm vi đo được tóm tắt trong bảng dưới đây. Những cột có sẵn khác trong dataset gốc không được dùng làm đầu vào V0. Số chữ số, chữ cái và dấu là số đếm trên toàn URL, không được hiểu là chỉ tính trong hostname hay path.

Bảng 4.2. Nhóm đặc trưng URL-only của V0

| Nhóm | Tên cột | Mô tả |
| --- | --- | --- |
| Độ dài URL | url_length | Số ký tự của toàn chuỗi |
| Hostname | host_length | Số ký tự hostname |
| Path | path_length | Số ký tự path |
| Query | query_length | Số ký tự query |
| Chữ số, chữ cái | digits; letters | Số chữ số và chữ cái trong toàn URL |
| Dấu ký tự | dot, hyphen, underscore | Số dấu chấm, gạch nối và gạch dưới trong URL |
| Dấu ký tự | slash, question, equal | Số dấu /, ? và = trong URL |
| Dấu ký tự | ampersand, percent, at | Số dấu &, % và @ trong URL |
| Scheme | https | 1 nếu scheme HTTPS, ngược lại 0 |
| Entropy | entropy | Entropy ký tự tính trong toàn chuỗi |

SHAP được tính trên RF và LinearSVC V0, cả cấu hình baseline và cấu hình được chọn bằng kiểm định, với train nguồn A hoặc B. Với mỗi nguồn validation, chọn ngẫu nhiên không hoàn lại 100 benign và 100 phishing theo dòng, seed 2026; cùng một mẫu đích dùng cho các cấu hình. Việc cân bằng lớp là chủ đích để mô tả từng nhãn, không tái hiện tỷ lệ phishing trong dữ liệu. Số miền khác số dòng vì nhiều URL có thể cùng miền.

Không dùng SHAP để chọn ngưỡng hoặc chọn mô hình. Mỗi mô hình được fit lại và đối chiếu F1, recall cùng nguồn với kết quả validation đã lưu trước khi giải thích. Với từng mẫu, kiểm tra φ₀+Σφj so với score; sai số cộng tính tối đa được báo ở chương 4. Không lưu URL, tên miền, background hay giá trị SHAP từng dòng. Validation nguồn đã tham gia chọn ngưỡng, còn test từng được xem trước đó; phân tích này là hậu nghiệm, không phải xác nhận độc lập.

## 4.4. Cách chọn siêu tham số, mô hình và ngưỡng

Baseline huấn luyện riêng trên train A và train B. Mỗi mô hình nhận ngưỡng từ validation cùng nguồn và được đánh giá test A và B. Kết quả baseline cũ được giữ riêng. Trong thực nghiệm kiểm định bổ sung, RF khảo sát bốn tổ hợp max_depth ∈ {None,20}, min_samples_leaf ∈ {1,5}, giữ 150 cây; LinearSVC thử C ∈ {0,01; 0,1; 1; 10}. Ba fold StratifiedGroupKFold theo miền trên train từng nguồn được dùng để chọn AP trung bình cao nhất; scaler được fit trong từng fold. Chênh lệch AP nhỏ và ba fold không bảo đảm lựa chọn ổn định. Tất cả cấu hình trong lần chạy đều hội tụ theo cảnh báo được ghi nhận.

Bảng 4.3. AP (%) qua ba fold train; * là cấu hình được chọn

| Dataset train | Mô hình | Cấu hình | Fold 1 | Fold 2 | Fold 3 | TB | ĐLC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | RF | max_depth=None, min_samples_leaf=1 | 99,7263 | 99,6693 | 99,6595 | 99,6850 | 0,0294 |
| A | RF | max_depth=None, min_samples_leaf=5 | 99,8366 | 99,7775 | 99,7742 | 99,7961 | 0,0287 |
| A | RF | max_depth=20, min_samples_leaf=1 | 99,8161 | 99,7553 | 99,7645 | 99,7786 | 0,0268 |
| A | RF | max_depth=20, min_samples_leaf=5 * | 99,8423 | 99,7884 | 99,7851 | 99,8053 | 0,0262 |
| A | LinearSVC | C=0.01 * | 99,7355 | 99,7041 | 99,6675 | 99,7024 | 0,0278 |
| A | LinearSVC | C=0.1 | 99,7332 | 99,7023 | 99,6597 | 99,6984 | 0,0302 |
| A | LinearSVC | C=1.0 | 99,7325 | 99,7015 | 99,6514 | 99,6951 | 0,0334 |
| A | LinearSVC | C=10.0 | 99,7303 | 99,7014 | 99,6521 | 99,6946 | 0,0323 |
| B | RF | max_depth=None, min_samples_leaf=1 | 78,0040 | 91,4339 | 88,2384 | 85,8921 | 5,7283 |
| B | RF | max_depth=None, min_samples_leaf=5 | 82,6916 | 93,0204 | 92,1134 | 89,2751 | 4,6700 |
| B | RF | max_depth=20, min_samples_leaf=1 | 82,9128 | 93,0517 | 91,2252 | 89,0632 | 4,4125 |
| B | RF | max_depth=20, min_samples_leaf=5 * | 82,9550 | 93,0667 | 92,5500 | 89,5239 | 4,6497 |
| B | LinearSVC | C=0.01 | 76,4937 | 72,7889 | 88,4741 | 79,2522 | 6,6940 |
| B | LinearSVC | C=0.1 | 76,6418 | 72,9100 | 88,5034 | 79,3517 | 6,6481 |
| B | LinearSVC | C=1.0 | 76,7062 | 72,9742 | 88,5914 | 79,4240 | 6,6590 |
| B | LinearSVC | C=10.0 * | 76,5770 | 73,0281 | 88,6760 | 79,4271 | 6,6986 |

Ngưỡng cho từng mô hình tối đa recall trên validation nguồn trong các ngưỡng có FPR ≤1%, nếu đủ tối thiểu 100 benign và 30 nhóm miền benign; nếu không đủ điều kiện, mã dùng ngưỡng dự phòng và ghi lại phương pháp. Ngưỡng được giữ khi áp sang nguồn khác. Điều kiện FPR trên validation không bảo đảm FPR tương tự trên test hay trong vận hành. Validation nguồn vừa chọn ngưỡng vừa báo điểm nên không độc lập.

# CHƯƠNG 5. KẾT QUẢ TRÊN BỘ 1 (PHIUSIIL)

## 5.1. So sánh các mô hình

Bảng dưới dùng test đã quan sát, các cột train và test được tách riêng. Chênh lệch F1 giữa hai tập còn chịu ảnh hưởng của tỷ lệ lớp.

Bảng 5.1. Baseline trên test đã quan sát (%)

| Mô hình | Dataset train | Dataset test | Precision | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | 98,77 | 99,14 | 98,96 | 0,84 |
| RF | A | B | 9,11 | 98,26 | 16,68 | 93,28 |
| LinearSVC | A | A | 98,71 | 98,58 | 98,65 | 0,88 |
| LinearSVC | A | B | 9,25 | 98,26 | 16,91 | 91,78 |
| CharCNN | A | A | 98,73 | 99,60 | 99,16 | 0,87 |
| CharCNN | A | B | 9,06 | 99,65 | 16,61 | 95,20 |

RF train A đạt F1 98,96% trên test A và 16,68% trên test B. Trong 15.053 benign B-test, 14.042 bị cảnh báo nhầm, tương ứng FPR 93,28%. CNN có F1 99,16% trên A-test và 16,61% trên B-test; đây là baseline một epoch, không đủ căn cứ kết luận về tiềm năng tốt nhất của CNN.

## 5.2. Mô hình được chọn và độ tin cậy

Không chọn một mô hình triển khai cuối cùng vì chưa có tập xác nhận độc lập. Hai bảng sau đối chiếu RF và LinearSVC với chính baseline, mỗi mô hình có ngưỡng được chọn lại riêng; thay đổi do đó bao gồm cả cấu hình lẫn ngưỡng.

Bảng 5.2. RF: baseline và sau kiểm định, trên test (%)

| Mô hình | Dataset train | Dataset test | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | Baseline | 99,14 | 98,96 | 0,84 |
| RF | A | A | Sau CV | 99,29 | 99,09 | 0,75 |
| RF | A | B | Baseline | 98,26 | 16,68 | 93,28 |
| RF | A | B | Sau CV | 98,67 | 16,74 | 93,30 |

Bảng 5.3. LinearSVC: baseline và sau kiểm định, trên test (%)

| Mô hình | Dataset train | Dataset test | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| LinearSVC | A | A | Baseline | 98,58 | 98,65 | 0,88 |
| LinearSVC | A | A | Sau CV | 98,60 | 98,53 | 1,06 |
| LinearSVC | A | B | Baseline | 98,26 | 16,91 | 91,78 |
| LinearSVC | A | B | Sau CV | 98,26 | 16,90 | 91,80 |

RF chọn max_depth=20, min_samples_leaf=5; LinearSVC chọn C=0,01. RF A→A có F1 test từ 98,96% lên 99,09%, nhưng FPR A→B sau kiểm định vẫn 93,30%. Ba fold và một seed không đủ chứng minh độ ổn định; chưa có khoảng tin cậy cho sai số test do thay đổi dữ liệu huấn luyện.

## 5.3. Quá khớp, dưới khớp và ảnh hưởng của tham số

Bảng 5.4. AP (%) qua ba fold train; * là cấu hình được chọn

| Dataset train | Mô hình | Cấu hình | Fold 1 | Fold 2 | Fold 3 | TB | ĐLC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | RF | max_depth=None, min_samples_leaf=1 | 99,7263 | 99,6693 | 99,6595 | 99,6850 | 0,0294 |
| A | RF | max_depth=None, min_samples_leaf=5 | 99,8366 | 99,7775 | 99,7742 | 99,7961 | 0,0287 |
| A | RF | max_depth=20, min_samples_leaf=1 | 99,8161 | 99,7553 | 99,7645 | 99,7786 | 0,0268 |
| A | RF | max_depth=20, min_samples_leaf=5 * | 99,8423 | 99,7884 | 99,7851 | 99,8053 | 0,0262 |
| A | LinearSVC | C=0.01 * | 99,7355 | 99,7041 | 99,6675 | 99,7024 | 0,0278 |
| A | LinearSVC | C=0.1 | 99,7332 | 99,7023 | 99,6597 | 99,6984 | 0,0302 |
| A | LinearSVC | C=1.0 | 99,7325 | 99,7015 | 99,6514 | 99,6951 | 0,0334 |
| A | LinearSVC | C=10.0 | 99,7303 | 99,7014 | 99,6521 | 99,6946 | 0,0323 |

Các giá trị AP trên ba fold cho thấy ảnh hưởng trong lưới đã thử, không chứng minh tham số tối ưu nói chung. Chưa xây dựng learning curve hay so sánh đầy đủ train–validation để chẩn đoán quá khớp hoặc dưới khớp, và không quy chênh lệch chéo nguồn đơn thuần cho một trong hai hiện tượng đó.

## 5.4. Thử nghiệm đặc trưng và độ nhạy với làm sạch

Mỗi bảng so một biến thể với V0 trên cùng mô hình, nguồn train và validation. Các mô hình dùng cấu hình đối chứng ban đầu, fit lại và chọn ngưỡng riêng. V1 bỏ cờ HTTPS; V2 dùng hostname; H+S, H+P và H+Q thêm lần lượt scheme, path và query vào hostname. Ngoại trừ V1, mỗi biến thể thay nhiều thành phần nên không cô lập một nguyên nhân.

Bảng 5.5. Đối chiếu V1 với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | V1 | 99,19 | 99,00 | 0,86 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | V1 | 98,83 | 22,30 | 93,84 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | V1 | 66,53 | 79,24 | 1,00 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | V1 | 97,56 | 22,88 | 89,44 |

Bảng 5.6. Đối chiếu V2 với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | V2 | 49,93 | 66,00 | 0,99 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | V2 | 74,26 | 47,77 | 18,65 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | V2 | 28,50 | 43,88 | 1,00 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | V2 | 30,96 | 45,31 | 0,78 |

Bảng 5.7. Đối chiếu H+S với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | H+S | 85,28 | 91,37 | 1,00 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | H+S | 76,16 | 21,55 | 72,40 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | H+S | 69,04 | 81,02 | 1,00 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | H+S | 37,84 | 12,30 | 65,13 |

Bảng 5.8. Đối chiếu H+P với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | H+P | 68,38 | 80,56 | 1,00 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | H+P | 98,20 | 22,61 | 91,48 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | H+P | 66,08 | 78,92 | 0,99 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | H+P | 97,71 | 22,90 | 89,46 |

Bảng 5.9. Đối chiếu H+Q với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | H+Q | 51,27 | 67,17 | 1,00 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | H+Q | 82,25 | 49,58 | 20,41 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | H+Q | 32,13 | 48,13 | 1,00 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | H+Q | 43,93 | 53,77 | 2,66 |

LinearSVC A→B validation: V0 có recall 98,68%, FPR 92,39%; V2 có recall 30,96%, FPR 0,78%. H+Q đạt recall 43,93%, F1 53,77% và FPR 2,66%, so với F1 22,54% của V0. Mức FPR thấp hơn đi cùng giảm recall; không thể kết luận mô hình mới tốt hơn cho mọi mục tiêu. Bootstrap ghép cặp 200 lần theo miền cho chênh lệch F1 H+Q−V0 là [19,02; 42,55] điểm phần trăm, có điều kiện mô hình và ngưỡng đã fit; không bao gồm biến thiên huấn luyện lại.

Độ nhạy với các quy tắc làm sạch chưa được thử nghiệm riêng. Việc so sánh trước và sau lọc không được suy ra từ các bảng ablation đặc trưng.

## 5.5. Giải thích mô hình bằng SHAP

Bảng 5.10. SHAP nhóm: RF sau CV, validation (100 dòng/nhãn)

| Mô hình | Dataset train | Dataset validation | Nhãn | Miền | Ba nhóm có mean(abs(ΣSHAP)) lớn nhất |
| --- | --- | --- | --- | --- | --- |
| RF | A | A | Benign | 100 | Scheme HTTPS 0,1660; Dấu ký tự 0,0923; Path 0,0913 |
| RF | A | A | Phishing | 98 | Scheme HTTPS 0,2933; Dấu ký tự 0,1583; Path 0,1245 |
| RF | A | B | Benign | 98 | Dấu ký tự 0,2098; Scheme HTTPS 0,1997; Path 0,1928 |
| RF | A | B | Phishing | 66 | Dấu ký tự 0,2773; Path 0,1917; Chữ số và chữ cái 0,0738 |

Bảng 5.11. SHAP nhóm: LinearSVC sau CV, validation (100 dòng/nhãn)

| Mô hình | Dataset train | Dataset validation | Nhãn | Miền | Ba nhóm có mean(abs(ΣSHAP)) lớn nhất |
| --- | --- | --- | --- | --- | --- |
| LinearSVC | A | A | Benign | 100 | Dấu ký tự 0,8513; Scheme HTTPS 0,4071; Chữ số và chữ cái 0,1226 |
| LinearSVC | A | A | Phishing | 98 | Dấu ký tự 1,5109; Scheme HTTPS 1,0217; Chữ số và chữ cái 0,3089 |
| LinearSVC | A | B | Benign | 98 | Dấu ký tự 1,6438; Scheme HTTPS 1,1692; Chữ số và chữ cái 0,1147 |
| LinearSVC | A | B | Phishing | 66 | Dấu ký tự 2,2713; Scheme HTTPS 0,5054; Chữ số và chữ cái 0,3978 |

Bảng 5.12. Năm đặc trưng riêng lẻ lớn nhất theo mean(abs(SHAP)), train A và validation B

| Mô hình | Dataset train | Dataset validation | Nhãn | Đặc trưng | TB trị tuyệt đối | TB có dấu |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | B | Benign | https | 0,1997 | 0,1323 |
| RF | A | B | Benign | path_length | 0,1928 | 0,1747 |
| RF | A | B | Benign | slash | 0,1781 | 0,1617 |
| RF | A | B | Benign | dot | 0,0359 | 0,0321 |
| RF | A | B | Benign | digits | 0,0153 | -0,0075 |
| RF | A | B | Phishing | path_length | 0,1917 | 0,1838 |
| RF | A | B | Phishing | slash | 0,1805 | 0,1730 |
| RF | A | B | Phishing | dot | 0,0902 | 0,0866 |
| RF | A | B | Phishing | https | 0,0731 | -0,0317 |
| RF | A | B | Phishing | digits | 0,0691 | 0,0560 |
| LinearSVC | A | B | Benign | slash | 1,6477 | 1,4515 |
| LinearSVC | A | B | Benign | https | 1,1692 | 0,8598 |
| LinearSVC | A | B | Benign | digits | 0,1647 | -0,1543 |
| LinearSVC | A | B | Benign | host_length | 0,1081 | -0,0919 |
| LinearSVC | A | B | Benign | letters | 0,0765 | 0,0514 |
| LinearSVC | A | B | Phishing | slash | 2,0745 | 1,9601 |
| LinearSVC | A | B | Phishing | digits | 0,5609 | 0,3889 |
| LinearSVC | A | B | Phishing | https | 0,5054 | -0,2436 |
| LinearSVC | A | B | Phishing | letters | 0,2278 | -0,1695 |
| LinearSVC | A | B | Phishing | question | 0,1805 | 0,1618 |

Trên RF sau CV huấn luyện A, đóng góp path có dấu trung bình ở 100 benign A-validation là -0,0913, trong khi ở 100 benign B-validation là +0,1747 theo thang đầu ra RF; các mẫu dùng cùng mô hình và cùng nền cây. Sự khác chiều này phù hợp với khác biệt path quan sát trong EDA, nhưng không chứng minh path gây ra lỗi. Với LinearSVC huấn luyện A, đóng góp có dấu trung bình của đặc trưng đếm dấu / ở hai mẫu benign A/B lần lượt là -0,8176 và +1,4515 theo margin. Dấu / được đếm trên toàn URL; không thể đồng nhất đặc trưng này với chỉ riêng path. Sai số cộng tính tuyệt đối lớn nhất trong tất cả các mẫu giải thích là 3.55e-14.

Các bảng dùng 100 dòng cho mỗi lớp trong từng tập validation, với nền và thang đo riêng theo mô hình. Giá trị nhóm là mean(abs(tổng SHAP của nhóm)), trong đó các đóng góp trái dấu có thể triệt tiêu. SHAP mô tả mô hình và mẫu được chọn, không chứng minh quan hệ nhân quả.

## 5.6. Hiệu chỉnh xác suất và conformal prediction

Chưa thực hiện hiệu chỉnh xác suất, reliability curve hoặc conformal prediction. Điểm RF không được mặc định là xác suất đã hiệu chỉnh; margin của LinearSVC không phải xác suất. Ngưỡng dự đoán là một bước khác với hiệu chỉnh xác suất.

## 5.7. Phân tích lỗi

Mô hình RF train A báo nhầm phần lớn benign của B-test, trong khi kết quả cùng nguồn cao hơn nhiều. HTTPS, cấu trúc path và phân bố ký tự cùng thay đổi giữa các nguồn; EDA, ablation và SHAP phù hợp với giả thuyết mô hình nhạy với cách ghi URL, nhưng chưa xác định được nguyên nhân duy nhất. Không công bố URL hoặc tên miền của từng trường hợp lỗi.

# CHƯƠNG 6. KẾT QUẢ TRÊN BỘ 2 (URL-PHISH V2)

## 6.1. So sánh các mô hình

Bảng 6.1. Baseline trên test đã quan sát (%)

| Mô hình | Dataset train | Dataset test | Precision | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | B | A | 96,89 | 31,25 | 47,26 | 0,68 |
| RF | B | B | 84,38 | 68,60 | 75,67 | 1,21 |
| LinearSVC | B | A | 96,54 | 27,18 | 42,42 | 0,66 |
| LinearSVC | B | B | 75,31 | 42,78 | 54,56 | 1,34 |
| CharCNN | B | A | 100,00 | 42,12 | 59,27 | 0,00 |
| CharCNN | B | B | 89,42 | 77,25 | 82,89 | 0,87 |

CNN baseline train B đạt F1 82,89% trên B-test và 59,27% trên A-test; recall chiều B→A là 42,12%. RF baseline B→A có recall 31,25%, khác với kiểu lỗi cảnh báo nhầm cao ở chiều A→B. Các kết quả là mô tả trên hai tập test đã xem.

## 6.2. Xử lý mất cân bằng lớp

B-train có 69.910 benign và 13.085 phishing; B-test có 15.053 benign và 1.433 phishing. Vì tỷ lệ lớp lệch, báo cáo dùng precision, recall, F1, FPR và AP thay cho chỉ accuracy. Chưa thực hiện so sánh có kiểm soát giữa các phương án lấy mẫu lại hay trọng số lớp; không kết luận một kỹ thuật xử lý mất cân bằng là tốt nhất.

## 6.3. Mô hình được chọn và độ tin cậy

Bảng 6.2. RF: baseline và sau kiểm định, trên test (%)

| Mô hình | Dataset train | Dataset test | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | B | A | Baseline | 31,25 | 47,26 | 0,68 |
| RF | B | A | Sau CV | 34,27 | 50,93 | 0,21 |
| RF | B | B | Baseline | 68,60 | 75,67 | 1,21 |
| RF | B | B | Sau CV | 69,64 | 76,65 | 1,15 |

Bảng 6.3. LinearSVC: baseline và sau kiểm định, trên test (%)

| Mô hình | Dataset train | Dataset test | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| LinearSVC | B | A | Baseline | 27,18 | 42,42 | 0,66 |
| LinearSVC | B | A | Sau CV | 27,07 | 42,30 | 0,63 |
| LinearSVC | B | B | Baseline | 42,78 | 54,56 | 1,34 |
| LinearSVC | B | B | Sau CV | 42,43 | 54,53 | 1,26 |

RF chọn max_depth=20, min_samples_leaf=5; LinearSVC chọn C=10. RF B→B tăng F1 test từ 75,67% lên 76,65%; B→A tăng từ 47,26% lên 50,93%, recall từ 31,25% lên 34,27%. Ngưỡng được chọn lại, các kết quả mang tính thăm dò và chưa chứng minh hiệu năng với nguồn mới.

## 6.4. Quá khớp, dưới khớp và ảnh hưởng của tham số

Bảng 6.4. AP (%) qua ba fold train; * là cấu hình được chọn

| Dataset train | Mô hình | Cấu hình | Fold 1 | Fold 2 | Fold 3 | TB | ĐLC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B | RF | max_depth=None, min_samples_leaf=1 | 78,0040 | 91,4339 | 88,2384 | 85,8921 | 5,7283 |
| B | RF | max_depth=None, min_samples_leaf=5 | 82,6916 | 93,0204 | 92,1134 | 89,2751 | 4,6700 |
| B | RF | max_depth=20, min_samples_leaf=1 | 82,9128 | 93,0517 | 91,2252 | 89,0632 | 4,4125 |
| B | RF | max_depth=20, min_samples_leaf=5 * | 82,9550 | 93,0667 | 92,5500 | 89,5239 | 4,6497 |
| B | LinearSVC | C=0.01 | 76,4937 | 72,7889 | 88,4741 | 79,2522 | 6,6940 |
| B | LinearSVC | C=0.1 | 76,6418 | 72,9100 | 88,5034 | 79,3517 | 6,6481 |
| B | LinearSVC | C=1.0 | 76,7062 | 72,9742 | 88,5914 | 79,4240 | 6,6590 |
| B | LinearSVC | C=10.0 * | 76,5770 | 73,0281 | 88,6760 | 79,4271 | 6,6986 |

AP giữa các fold B dao động đáng kể. LinearSVC C=10 đạt AP trung bình 79,4271%, chỉ hơn C=1 khoảng 0,0031 điểm phần trăm; không đủ bằng chứng để nói lựa chọn này ổn định. Chưa có learning curve hay phân tích đầy đủ để kết luận quá khớp, dưới khớp.

## 6.5. Thử nghiệm đặc trưng và độ nhạy với làm sạch

Mỗi bảng sau giữ V0 làm đối chứng riêng cho một biến thể, trên validation và cấu hình ban đầu. Ngưỡng được chọn lại cho từng mô hình; các số liệu không phải kết quả test độc lập.

Bảng 6.5. Đối chiếu V1 với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | V1 | 30,89 | 46,86 | 0,67 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | V1 | 73,09 | 81,03 | 1,00 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | V1 | 30,56 | 46,72 | 0,17 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | V1 | 47,39 | 61,36 | 0,96 |

Bảng 6.6. Đối chiếu V2 với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | V2 | 24,93 | 39,49 | 0,97 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | V2 | 30,67 | 44,45 | 1,00 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | V2 | 30,04 | 45,54 | 1,37 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | V2 | 32,81 | 46,83 | 1,00 |

Bảng 6.7. Đối chiếu H+S với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | H+S | 26,44 | 40,41 | 3,20 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | H+S | 40,81 | 55,12 | 0,99 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | H+S | 27,56 | 42,36 | 1,85 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | H+S | 37,01 | 51,30 | 0,99 |

Bảng 6.8. Đối chiếu H+P với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | H+P | 30,59 | 46,59 | 0,53 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | H+P | 66,65 | 76,63 | 1,00 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | H+P | 33,78 | 50,19 | 0,60 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | H+P | 38,37 | 52,68 | 1,00 |

Bảng 6.9. Đối chiếu H+Q với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | H+Q | 26,40 | 41,33 | 0,97 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | H+Q | 34,13 | 48,26 | 1,00 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | H+Q | 28,95 | 44,49 | 0,85 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | H+Q | 40,22 | 54,53 | 1,00 |

Các đánh đổi giữa recall và FPR cần được đọc riêng theo từng bảng; không suy rộng kết luận ở chiều A→B sang chiều B→A. Chưa có thí nghiệm thay quy tắc làm sạch để ước lượng độ nhạy của kết quả.

## 6.6. Giải thích mô hình bằng SHAP

Bảng 6.10. SHAP nhóm: RF sau CV, validation (100 dòng/nhãn)

| Mô hình | Dataset train | Dataset validation | Nhãn | Miền | Ba nhóm có mean(abs(ΣSHAP)) lớn nhất |
| --- | --- | --- | --- | --- | --- |
| RF | B | A | Benign | 100 | Scheme HTTPS 0,0507; Chữ số và chữ cái 0,0499; Entropy 0,0405 |
| RF | B | A | Phishing | 98 | Chữ số và chữ cái 0,1392; Scheme HTTPS 0,1058; Entropy 0,0751 |
| RF | B | B | Benign | 98 | Scheme HTTPS 0,0833; Entropy 0,0454; Chữ số và chữ cái 0,0453 |
| RF | B | B | Phishing | 66 | Chữ số và chữ cái 0,1719; Scheme HTTPS 0,1611; Entropy 0,1096 |

Bảng 6.11. SHAP nhóm: LinearSVC sau CV, validation (100 dòng/nhãn)

| Mô hình | Dataset train | Dataset validation | Nhãn | Miền | Ba nhóm có mean(abs(ΣSHAP)) lớn nhất |
| --- | --- | --- | --- | --- | --- |
| LinearSVC | B | A | Benign | 100 | Độ dài URL 1,5954; Chữ số và chữ cái 1,3886; Scheme HTTPS 0,5054 |
| LinearSVC | B | A | Phishing | 98 | Độ dài URL 3,3513; Chữ số và chữ cái 3,1680; Entropy 0,5761 |
| LinearSVC | B | B | Benign | 98 | Độ dài URL 2,0238; Chữ số và chữ cái 1,9851; Dấu ký tự 0,4251 |
| LinearSVC | B | B | Phishing | 66 | Độ dài URL 7,6818; Chữ số và chữ cái 7,1574; Dấu ký tự 1,1886 |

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

[1] T. Berners-Lee, R. Fielding và L. Masinter, “Uniform Resource Identifier (URI): Generic Syntax”, RFC 3986, 2005. https://www.rfc-editor.org/rfc/rfc3986
[2] UCI Machine Learning Repository, “PhiUSIIL Phishing URL Dataset”. https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
[3] Mendeley Data, “URL-Phish Dataset”, version 2. https://data.mendeley.com/datasets/65z9twcx3r/2
[4] L. Breiman, “Random Forests”, Machine Learning, 45, 5–32, 2001. https://doi.org/10.1023/A:1010933404324
[5] scikit-learn, “LinearSVC”. https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html
[6] H. Le, Q. Pham, D. Sahoo và S. C. H. Hoi, “URLNet: Learning a URL Representation with Deep Learning for Malicious URL Detection”, 2018. https://arxiv.org/abs/1802.03162
[7] T. Saito và M. Rehmsmeier, “The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets”, PLOS ONE, 2015. https://doi.org/10.1371/journal.pone.0118432
[8] S. M. Lundberg và S.-I. Lee, “A Unified Approach to Interpreting Model Predictions”, NeurIPS, 2017. https://arxiv.org/abs/1705.07874
[9] S. M. Lundberg và cộng sự, “From Local Explanations to Global Understanding with Explainable AI for Trees”, Nature Machine Intelligence, 2020. https://doi.org/10.1038/s42256-019-0138-9

[10] L. Tang và Q. H. Mahmoud, “A Survey of Machine Learning-Based Solutions for Phishing Website Detection”, Machine Learning and Knowledge Extraction, 2021. https://doi.org/10.3390/make3030034
[11] A. Prasad và S. Chandra, “PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning”, Computers & Security, 2024. https://doi.org/10.1016/j.cose.2023.103545
[12] A. Rashid và cộng sự, “Phishing URL detection generalisation using Unsupervised Domain Adaptation”, Computer Networks, 2024. https://doi.org/10.1016/j.comnet.2024.110398

# PHỤ LỤC. NGUỒN SỐ LIỆU VÀ TÁI LẬP

Các bảng được dựng từ các JSON tổng hợp KET-QUA-CHAN-DOAN-CHEO-DATASET, KET-QUA-KIEM-DINH-SIEU-THAM-SO, KET-QUA-ABLATION-VALIDATION, KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION và KET-QUA-SHAP-VA-EDA-DAC-TRUNG trong thư mục ghi-chu của dự án. Protocol tương ứng ghi seed, phiên bản, cách chọn mẫu, ngưỡng và nguồn dữ liệu. Không đưa URL thô, tên miền hay dự đoán từng dòng vào báo cáo.