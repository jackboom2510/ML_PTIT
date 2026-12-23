# PHÂN LOẠI URL PHISHING VÀ ĐÁNH GIÁ KHẢ NĂNG TỔNG QUÁT HÓA GIỮA HAI NGUỒN DỮ LIỆU

Bản nghiên cứu chi tiết: phân tích nhóm đặc trưng, kiểm định siêu tham số và giải thích SHAP

Cơ sở đào tạo: [Cần xác nhận]
Giảng viên hướng dẫn: [Cần xác nhận]
Thành viên thực hiện và mã sinh viên: [Cần xác nhận]
Thời gian: [Cần xác nhận]

# TÓM TẮT

Nghiên cứu xem xét khả năng phân loại URL phishing khi tập huấn luyện và tập đánh giá đến từ hai bộ dữ liệu PhiUSIIL (A) và URL-Phish (B). Chỉ chuỗi URL được sử dụng; quá trình thực nghiệm không truy cập website, HTML hay DNS. Mô hình gồm Random Forest, LinearSVC với 17 đặc trưng từ vựng, và một Character CNN baseline. Việc chia dữ liệu theo nhóm miền đăng ký được áp dụng thống nhất cho cả hai nguồn. Nhóm khảo sát phân bố đặc trưng theo nguồn và nhãn, so sánh đánh giá cùng nguồn với chéo nguồn, kiểm định một lưới siêu tham số cho RF và LinearSVC, sau đó giải thích các mô hình này bằng SHAP.

Trong tập train, tỷ lệ HTTPS ở lớp benign/phishing lần lượt là 100%/48,53% của A và 34,84%/92,52% của B. Baseline RF đạt F1 98,96% trên test A cùng nguồn nhưng 16,68% khi huấn luyện A, đánh giá test B; FPR ở chiều sau là 93,28%. Sau kiểm định siêu tham số theo average precision (AP) trên ba fold train, FPR test A sang B của RF vẫn 93,30%. SHAP cho thấy các nhóm ảnh hưởng đến điểm mô hình khác nhau theo nguồn và lớp trong mẫu được giải thích. Kết quả là thăm dò: test đã được xem trước, SHAP dùng mẫu validation, và khác biệt quan sát không chứng minh quan hệ nhân quả.

# CHƯƠNG 1. TỔNG QUAN VÀ CÂU HỎI NGHIÊN CỨU

## 1.1. Bối cảnh

Phishing dùng những thông điệp hoặc trang web giả mạo để thuyết phục người dùng thực hiện hành vi bất lợi, chẳng hạn cung cấp thông tin cho bên mạo danh. Một hệ thống sàng lọc URL có thể hỗ trợ phát hiện trước khi người dùng truy cập, nhưng kết quả phân loại không thay thế việc xác minh trang web. Trong bối cảnh vận hành, bỏ sót phishing và cảnh báo nhầm URL benign là hai loại lỗi khác nhau; chỉ báo cáo accuracy khó cho thấy cả hai.

Các bộ dữ liệu công khai có thể khác nhau về thời điểm thu thập, cách chọn nguồn benign và phishing, quy ước nhãn hoặc cách ghi URL. Nếu mô hình học được sự khác nhau trong cách xây dựng một bộ dữ liệu, điểm số cao cùng nguồn chưa chắc duy trì trên bộ khác. Đề tài phân biệt hai câu hỏi: mô hình hoạt động thế nào trên phân vùng khác của cùng nguồn, và điều gì xảy ra khi đánh giá trên nguồn thứ hai.

## 1.2. Phát biểu bài toán, phạm vi và mục tiêu

Đầu vào là một chuỗi URL HTTP(S); nhãn nhị phân sau thống nhất là 0 benign và 1 phishing. Mô hình trả về điểm số, sau đó một ngưỡng xác định dự đoán. Nghiên cứu không truy cập URL và không sử dụng HTML, DNS hoặc kết quả kiểm tra mạng. Một nhãn phản ánh nhãn nguồn cung cấp, không bảo đảm trạng thái website bất biến theo thời gian.

Bốn mục tiêu là: mô tả đặc trưng chung và riêng của A/B theo lớp; xác định kết quả cùng nguồn và chéo nguồn; xem xét thay đổi khi kiểm định siêu tham số và thay nhóm đặc trưng; dùng SHAP mô tả đóng góp vào điểm số của RF và LinearSVC. Ký hiệu A→B nghĩa là huấn luyện bằng train A và đánh giá trên tập của B; tên phân vùng validation hoặc test được nêu riêng trong từng bảng. Các cột dataset train và dataset đánh giá không phải số lượng dòng.

## 1.3. Câu hỏi nghiên cứu và giới hạn thực hiện

Câu hỏi RQ1: nhóm scheme, hostname, path, query và ký tự phân bố thế nào trong hai lớp của từng nguồn? RQ2: kết quả thay đổi ra sao giữa cùng nguồn và chéo nguồn? RQ3: kiểm định một lưới siêu tham số và thay từng nhóm đặc trưng tạo ra đánh đổi gì? RQ4: các nhóm đặc trưng đóng góp thế nào vào điểm RF và LinearSVC trong những mẫu validation được giải thích?

Các thí nghiệm ablation và kiểm định siêu tham số chỉ áp dụng cho RF và LinearSVC. CNN chỉ có một baseline đã chạy một epoch; không có kết quả tuning hoặc ablation CNN. Các tập test A/B từng được quan sát trước khi thiết kế thí nghiệm bổ sung; vì vậy các phân tích sau đó không cấu thành kiểm chứng cuối cùng độc lập.

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ PHƯƠNG PHÁP

## 2.1. Thành phần URL và biểu diễn đặc trưng

Theo cấu trúc URI [1], trong ví dụ giả lập https://example.com/login?next=account, https là scheme, example.com là hostname, /login là path và next=account là query. URL không có path và URL có path chỉ gồm / được parser phân biệt; không mặc định các phép sửa chuỗi đều giữ nguyên nội dung hay nhãn. HTTPS mô tả scheme được ghi trong URL, không chứng minh website an toàn.

RF và LinearSVC dùng cấu hình V0 gồm 17 đặc trưng tính từ cùng chuỗi URL cho cả A/B. Nhóm đặc trưng, cách tính và phạm vi đo được tóm tắt trong Bảng 2.1. Những cột có sẵn khác trong dataset gốc không được dùng làm đầu vào V0. Số chữ số, chữ cái và dấu là số đếm trên toàn URL, không được hiểu là chỉ tính trong hostname hay path.

Bảng 2.1. Nhóm đặc trưng URL-only của V0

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

Entropy ký tự được tính H(x) = −Σc p(c) log₂ p(c), với p(c) là tỷ lệ xuất hiện của ký tự c trong một URL. Nó mô tả mức phân tán ký tự của chính chuỗi; không phải bằng chứng một URL độc hại. Các phép đếm tương quan: chẳng hạn độ dài URL, số chữ cái và số dấu thường thay đổi cùng nhau. Khi mô tả vai trò từng đặc trưng, cần tính đến khả năng thông tin được nhiều cột cùng biểu diễn.

## 2.2. Các mô hình

Random Forest [4] gồm nhiều cây quyết định; mỗi cây được học trên mẫu bootstrap và xem xét một tập đặc trưng ứng viên khi phân chia. Điểm lớp phishing là trung bình tỷ lệ lớp tại các lá của các cây. Baseline đã chạy dùng 150 cây, seed 42 và các mặc định còn lại theo phiên bản thư viện. Điểm này không tự bảo đảm được hiệu chỉnh xác suất cho một nguồn mới.

LinearSVC [5] học điểm tuyến tính f(x)=w·z+b với z là vector 17 đặc trưng sau StandardScaler. Scaler chỉ được fit trên train tương ứng và fit lại trong từng fold. Giá trị C điều khiển đánh đổi giữa điều chuẩn và lỗi biên; score của LinearSVC là margin, không phải xác suất. C và các tham số khác không được suy ra từ tập test.

Character CNN biểu diễn URL theo chuỗi ký tự: ASCII in được có mã riêng, ký tự khác dùng UNK, chuỗi ngắn được padding. Chiều dài lấy phân vị 95% của train nguồn và giới hạn 3–256 ký tự. Kiến trúc gồm embedding 32 chiều, Conv1d 64 bộ lọc kích thước 3, ReLU, masked max pooling, dropout 0,2 và lớp một logit. Mô hình dùng Adam learning rate 0,001, batch 256 và BCEWithLogitsLoss. Lần baseline đã lưu chỉ chạy một epoch. Đây là mô hình baseline đơn giản của nhóm, không phải toàn bộ URLNet [6].

[Hình 2.1: sơ đồ Character CNN được nhúng trong bản DOCX]

## 2.3. Chỉ số đánh giá và chọn ngưỡng

Với phishing là lớp dương, TP là phishing được phát hiện, FN là phishing bị bỏ sót, FP là benign bị cảnh báo nhầm, còn TN là benign không bị cảnh báo. Recall = TP/(TP+FN); precision = TP/(TP+FP); FPR = FP/(FP+TN); F1 = 2TP/(2TP+FP+FN). FPR có mẫu số là nhóm benign, không phải tổng tất cả URL. AP là tổng precision có trọng số theo phần tăng recall; AP phụ thuộc tỷ lệ lớp dương và không mặc định là diện tích hình thang của đường PR [7].

Ngưỡng cho mỗi mô hình được chọn trên validation nguồn bằng cách tối đa recall trong các ranh giới điểm thỏa FPR không quá 1%, nếu có ít nhất 100 dòng benign và 30 nhóm miền benign. Nếu điều kiện không đủ hoặc không tìm thấy ứng viên hữu hạn, mã dùng ngưỡng dự phòng và ghi phương pháp. Ngưỡng sau chọn được giữ cố định khi đánh giá trên nguồn còn lại. FPR ≤1% trên validation nguồn không bảo đảm điều kiện tương tự trên test hoặc nguồn đích. Validation nguồn vừa tham gia chọn ngưỡng vừa báo điểm nên không độc lập.

## 2.4. Cơ sở lý thuyết SHAP

SHAP dựa trên giá trị Shapley, một cách phân bổ đóng góp của từng đặc trưng cho chênh lệch giữa đầu ra mô hình và giá trị nền [8]. Với M đặc trưng, mô hình giải thích một quan sát x dưới dạng f(x)=φ₀+Σjφj(x), trong đó φ₀ là giá trị nền, còn φj là phần đóng góp được phân bổ cho đặc trưng j. Với F là tập M đặc trưng và vₓ(S) là giá trị mô hình khi biết tập con S theo cách định nghĩa của bộ giải thích, φⱼ(x) = Σ_{S⊆F\{j}} [|S|!(M−|S|−1)!/M!] [vₓ(S∪{j})−vₓ(S)]. Tổng lấy trên mọi tập con không chứa j; trọng số phản ánh các thứ tự khác nhau khi đưa đặc trưng vào mô hình.

Định nghĩa giá trị mô hình khi một phần đặc trưng vắng mặt phụ thuộc phương pháp và tập nền. Vì vậy, SHAP không có một kết quả duy nhất tách rời lựa chọn phương pháp, phân phối nền và dữ liệu được giải thích. Giá trị dương đẩy score về phía phishing so với nền; giá trị âm kéo score theo chiều ngược lại. Dấu của SHAP không tự nói giá trị đặc trưng cao hay thấp, và không chứng minh đặc trưng gây ra hành vi phishing.

Trong nghiên cứu này, TreeExplainer [9] với tree_path_dependent giải thích đầu ra predict_proba lớp phishing của RF, dựa vào thống kê trọng số mẫu tại các nút cây đã fit trên train nguồn. LinearExplainer sử dụng masker Independent với 256 dòng train nguồn đã được chuẩn hóa để giải thích margin của LinearSVC. Giả định thay thế độc lập có thể tạo tổ hợp đặc trưng không thực tế khi các cột tương quan; phương pháp của RF và LinearSVC không dùng cùng định nghĩa nền. Giá trị SHAP RF theo thang đầu ra xác suất của mô hình còn LinearSVC theo margin, do đó không so sánh trực tiếp độ lớn giữa hai thuật toán.

Với mỗi nhóm G, báo cáo tính mean(|Σj∈G φj|) trên tập mẫu và nhãn đang xét. Các đóng góp trái dấu trong cùng nhóm có thể triệt tiêu trước khi lấy trị tuyệt đối. Đây là tổng đóng góp của các đặc trưng đã được gán vào nhóm, không phải một phép tính lại Shapley xem cả nhóm là một người chơi. SHAP mô tả hành vi mô hình đối với mẫu và nền đã chọn; không phải kiểm định nhân quả hay thước đo hiệu quả phát hiện.

# CHƯƠNG 3. DỮ LIỆU VÀ THIẾT KẾ THỰC NGHIỆM

## 3.1. Nguồn dữ liệu và quy ước nhãn

Nguồn A là PhiUSIIL [2], nguồn B là URL-Phish phiên bản 2 [3]. PhiUSIIL chứa URL và nhiều cột mô tả khác; URL-Phish cũng có cấu trúc riêng. Để tạo đầu vào chung, nghiên cứu đọc URL và nhãn, sau đó tự tính 17 đặc trưng V0. Quy ước A gốc là 0 phishing, 1 legitimate nên được đảo về 0 benign, 1 phishing; B được ánh xạ theo quy ước chung. Không thể suy ra rằng mọi cột gốc khác nhau hoặc giống nhau nếu chưa đối chiếu schema và tài liệu nguồn.

Bảng 3.1. Dữ liệu đầu vào và lọc URL

| Dataset | Số dòng đầu vào | URL không hỗ trợ | Số dòng giữ lại |
| --- | --- | --- | --- |
| A | 235.795 | 1.392 | 234.403 |
| B | 116.600 | 40 | 116.560 |

Tỷ lệ loại URL nhỏ nhưng không ngẫu nhiên theo định nghĩa: parser chỉ hỗ trợ HTTP(S), host hợp lệ và miền xác định được theo danh sách hậu tố offline. URL dạng IP hoặc có thông tin đăng nhập trong authority bị loại theo quy trình. Kết quả không thể đại diện cho các loại URL đã loại. Bản sao A phục hồi trong lần kiểm định có SHA-256 khớp file trước; không phải bản tải trực tiếp từ nguồn gốc trong lần chạy phục hồi.

## 3.2. Chia tập và kiểm soát trùng lặp

Nhóm miền đăng ký được xác định bằng Public Suffix List offline, bao gồm private suffix. Một hàm băm với seed 42 phân nhóm vào train, validation và test theo tỷ lệ mục tiêu 70/15/15 theo nhóm. Cùng miền trong A và B được đưa vào cùng phân vùng; tỷ lệ dòng và lớp thực tế không nhất thiết bằng mục tiêu. Quy trình giữ bản ghi trùng trong cùng phân vùng và không dùng tên miền như một đặc trưng định danh.

Bảng 3.2. Phân bố nhãn sau lọc theo dataset và phân vùng

| Dataset | Tập | Benign | Phishing | Tổng | Phishing (%) |
| --- | --- | --- | --- | --- | --- |
| A | train | 94.562 | 71.320 | 165.882 | 42,99 |
| A | validation | 20.128 | 14.495 | 34.623 | 41,87 |
| A | test | 20.160 | 13.738 | 33.898 | 40,53 |
| B | train | 69.910 | 13.085 | 82.995 | 15,77 |
| B | validation | 15.028 | 2.051 | 17.079 | 12,01 |
| B | test | 15.053 | 1.433 | 16.486 | 8,69 |

Trên toàn bộ dữ liệu đã audit, kể cả test đã xem, có 595 URL chuẩn hóa và 7.135 nhóm miền xuất hiện ở cả A và B; 2.604 dòng là trùng lặp toàn cục theo audit. Những thống kê overlap này không phải kết quả chỉ tính trên train. Chia miền giảm rủi ro một miền nằm đồng thời ở train và test, nhưng không loại trừ liên hệ theo chiến dịch, hạ tầng hoặc thời gian, và không chứng minh hai nguồn độc lập.

## 3.3. Phân tích đặc trưng train theo nguồn và nhãn

Các bảng trong mục này tính theo từng dòng của train và tách theo nhãn thật; Q1, trung vị và Q3 là các phân vị 25%, 50% và 75%. Các dòng trùng được giữ, nên nhóm miền chứa nhiều URL có thể đóng góp nhiều hơn. Các tỷ lệ không phải ước lượng cho toàn bộ Internet. Tên A và B ở đầu cột chỉ nguồn dữ liệu; 0 là benign, 1 là phishing.

Bảng 3.3. Cấu trúc URL theo dataset và nhãn trên train (%)

| Dataset | Nhãn | HTTPS | Path rỗng | Path / | Path khác | Có query |
| --- | --- | --- | --- | --- | --- | --- |
| A | Benign | 100,00 | 100,00 | 0,00 | 0,00 | 0,00 |
| A | Phishing | 48,53 | 40,57 | 33,80 | 25,64 | 5,89 |
| B | Benign | 34,84 | 10,99 | 65,79 | 23,22 | 1,98 |
| B | Phishing | 92,52 | 7,12 | 38,46 | 54,42 | 14,89 |

[Hình 3.1: phân bố path được nhúng trong bản DOCX]

### 3.3.1. Scheme, path và query

HTTPS đảo chiều theo nhãn giữa hai nguồn: trong A-train, benign dùng HTTPS 100% và phishing 48,53%; trong B-train, hai tỷ lệ là 34,84% và 92,52%. Điều này cho thấy cùng một cờ có thể tương quan khác nhau với nhãn ở hai mẫu. Nó không chứng minh HTTPS khiến mô hình sai, bởi các cột khác cũng thay đổi theo nguồn.

A-train benign có 100% path rỗng; B-train benign có 10,99% path rỗng, 65,79% path chỉ gồm / và 23,22% path khác. Query không rỗng ở A-train benign/phishing lần lượt 0%/5,89%, còn B là 1,98%/14,89%. Phishing có tỷ lệ query cao hơn benign ở cả hai train, nhưng nội dung query chưa được phân tích trong bảng này. Trung vị path và các tỷ lệ cần được đọc đồng thời, vì trung vị không thể hiện hết nhóm thiểu số.

### 3.3.2. Độ dài, hostname, ký tự và entropy

Bảng 3.4. Trung vị [Q1–Q3] của 17 đặc trưng theo dataset và nhãn trên train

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

Tỷ lệ khác 0 bổ sung cho các đặc trưng có trung vị và tứ phân vị đều bằng 0, đặc biệt là query và các dấu ít xuất hiện. Ví dụ, trung vị query bằng 0 không có nghĩa không có URL nào chứa query.

Bảng 3.5. Tỷ lệ đặc trưng khác 0 theo dataset và nhãn trên train (%)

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

Trung vị độ dài URL benign/phishing là 27/34 ký tự ở A và 26/38 ở B. Với hostname, các trung vị tương ứng là 19/22 và 16/20. Phân vị cho thấy các khoảng vẫn chồng lấp: độ dài lớn không tự chứng minh phishing. Số chữ số khác 0 ở 2,65% benign so với 47,27% phishing của A; các tỷ lệ ở B là 4,26% và 57,50%. Đây là số chữ số trong toàn URL, không khẳng định chữ số nằm ở hostname.

Trung vị số dấu / là 2 ở benign A, 3 ở phishing A và 3 ở cả hai lớp B. Dấu / bao gồm hai dấu trong phần scheme, không chỉ dấu phân cách path. Entropy trung vị A benign/phishing xấp xỉ 3,87/4,06; B benign/phishing xấp xỉ 3,78/4,18. Do tương quan giữa độ dài, thành phần và số ký tự, không nên xem mỗi cột là một bằng chứng độc lập.

### 3.3.3. Đặc trưng ký tự chung và riêng

Trong một thí nghiệm character 3–5 gram riêng, danh sách tối đa 10.000 đặc trưng chọn từ train của từng nguồn có 6.121 đặc trưng chung và 3.879 chỉ nằm trong danh sách được chọn của mỗi nguồn. “Chỉ nằm trong danh sách” không có nghĩa n-gram hoàn toàn vắng mặt ở nguồn kia: kết quả phụ thuộc cắt chuỗi, min_df và giới hạn top-K. Việc xác định phần giao dùng train không nhãn của cả A/B nên không phải thiết lập chỉ biết nguồn huấn luyện. Thống kê này mô tả biểu diễn, không chứng minh n-gram chung là tín hiệu phishing tổng quát.

## 3.4. Huấn luyện baseline, kiểm định và đối chứng

Baseline huấn luyện riêng trên train A và train B. Mỗi mô hình nhận ngưỡng từ validation cùng nguồn và được đánh giá test A và B. Kết quả baseline cũ được giữ riêng. Trong thực nghiệm kiểm định bổ sung, RF khảo sát bốn tổ hợp max_depth ∈ {None,20}, min_samples_leaf ∈ {1,5}, giữ 150 cây; LinearSVC thử C ∈ {0,01; 0,1; 1; 10}. Ba fold StratifiedGroupKFold theo miền trên train từng nguồn được dùng để chọn AP trung bình cao nhất; scaler được fit trong từng fold. Chênh lệch AP nhỏ và ba fold không bảo đảm lựa chọn ổn định. Tất cả cấu hình trong lần chạy đều hội tụ theo cảnh báo được ghi nhận.

Bảng 3.6. AP (%) qua ba fold train; * là cấu hình được chọn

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

Sau khi chọn cấu hình, mô hình được fit lại trên toàn bộ train nguồn và chọn ngưỡng riêng trên validation nguồn. Các kết quả này không được thay thế baseline cũ. Ngoài ra, các biến thể đặc trưng V1, V2, H+S, H+P, H+Q được chạy với cấu hình RF/LinearSVC của thí nghiệm đối chứng ban đầu, không phải tự động áp dụng siêu tham số mới. V1 bỏ cờ HTTPS; V2 chỉ có chín đặc trưng hostname; H+S/H+P/H+Q thêm lần lượt scheme/path/query vào nhóm hostname. V0 là mốc riêng cho từng bảng. Trừ V1, các phép so V0–biến thể thay nhiều thành phần, nên không cô lập một hiệu ứng nhân quả.

## 3.5. Thiết kế phân tích SHAP

SHAP được tính trên RF và LinearSVC V0, cả cấu hình baseline và cấu hình được chọn bằng kiểm định, với train nguồn A hoặc B. Với mỗi nguồn validation, chọn ngẫu nhiên không hoàn lại 100 benign và 100 phishing theo dòng, seed 2026; cùng một mẫu đích dùng cho các cấu hình. Việc cân bằng lớp là chủ đích để mô tả từng nhãn, không tái hiện tỷ lệ phishing trong dữ liệu. Số miền khác số dòng vì nhiều URL có thể cùng miền.

Không dùng SHAP để chọn ngưỡng hoặc chọn mô hình. Mỗi mô hình được fit lại và đối chiếu F1, recall cùng nguồn với kết quả validation đã lưu trước khi giải thích. Với từng mẫu, kiểm tra φ₀+Σφj so với score; sai số cộng tính tối đa được báo ở chương 4. Không lưu URL, tên miền, background hay giá trị SHAP từng dòng. Validation nguồn đã tham gia chọn ngưỡng, còn test từng được xem trước đó; phân tích này là hậu nghiệm, không phải xác nhận độc lập.

# CHƯƠNG 4. KẾT QUẢ VÀ THẢO LUẬN

## 4.1. Baseline trước kiểm định siêu tham số

Bảng 4.1 báo kết quả test đã được xem, mỗi dòng tách dataset train và dataset test. Các số là phần trăm tính theo dòng; precision, recall và F1 dùng phishing là lớp dương. Test của hai nguồn có tỷ lệ lớp khác nhau nên sự thay đổi precision hoặc F1 không thể quy hoàn toàn cho thay đổi mô hình.

Bảng 4.1. Baseline trên test đã quan sát (%)

| Mô hình | Dataset train | Dataset test | Precision | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | 98,77 | 99,14 | 98,96 | 0,84 |
| RF | A | B | 9,11 | 98,26 | 16,68 | 93,28 |
| RF | B | A | 96,89 | 31,25 | 47,26 | 0,68 |
| RF | B | B | 84,38 | 68,60 | 75,67 | 1,21 |
| LinearSVC | A | A | 98,71 | 98,58 | 98,65 | 0,88 |
| LinearSVC | A | B | 9,25 | 98,26 | 16,91 | 91,78 |
| LinearSVC | B | A | 96,54 | 27,18 | 42,42 | 0,66 |
| LinearSVC | B | B | 75,31 | 42,78 | 54,56 | 1,34 |
| CharCNN | A | A | 98,73 | 99,60 | 99,16 | 0,87 |
| CharCNN | A | B | 9,06 | 99,65 | 16,61 | 95,20 |
| CharCNN | B | A | 100,00 | 42,12 | 59,27 | 0,00 |
| CharCNN | B | B | 89,42 | 77,25 | 82,89 | 0,87 |

RF train A đạt F1 98,96% trên test A và 16,68% trên test B. Trong 15.053 URL benign của test B, 14.042 bị RF này dự đoán là phishing, tương ứng FPR 93,28%. Ở chiều B sang A, FPR baseline RF là 0,68% nhưng recall chỉ 31,25%. Hai chiều vì vậy có kiểu lỗi khác nhau: một chiều cảnh báo nhầm nhiều, chiều kia bỏ sót nhiều phishing. Các chỉ số mô tả mẫu đã quan sát, không dự báo trực tiếp lưu lượng thực tế.

## 4.2. Kiểm định siêu tham số: so sánh cục bộ với baseline

Trong hai bảng sau, mỗi cặp cùng mô hình, dataset train và dataset test chỉ khác cấu hình baseline hay cấu hình chọn theo CV. Các ngưỡng được chọn lại riêng trên validation nguồn. Đây là so sánh cả pipeline cấu hình cộng ngưỡng, không phải tác động của riêng một siêu tham số. Những giá trị test này là thăm dò vì test đã từng được xem.

Bảng 4.2. RF: baseline và sau kiểm định, trên test (%)

| Mô hình | Dataset train | Dataset test | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | Baseline | 99,14 | 98,96 | 0,84 |
| RF | A | A | Sau CV | 99,29 | 99,09 | 0,75 |
| RF | A | B | Baseline | 98,26 | 16,68 | 93,28 |
| RF | A | B | Sau CV | 98,67 | 16,74 | 93,30 |
| RF | B | A | Baseline | 31,25 | 47,26 | 0,68 |
| RF | B | A | Sau CV | 34,27 | 50,93 | 0,21 |
| RF | B | B | Baseline | 68,60 | 75,67 | 1,21 |
| RF | B | B | Sau CV | 69,64 | 76,65 | 1,15 |

Bảng 4.3. LinearSVC: baseline và sau kiểm định, trên test (%)

| Mô hình | Dataset train | Dataset test | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| LinearSVC | A | A | Baseline | 98,58 | 98,65 | 0,88 |
| LinearSVC | A | A | Sau CV | 98,60 | 98,53 | 1,06 |
| LinearSVC | A | B | Baseline | 98,26 | 16,91 | 91,78 |
| LinearSVC | A | B | Sau CV | 98,26 | 16,90 | 91,80 |
| LinearSVC | B | A | Baseline | 27,18 | 42,42 | 0,66 |
| LinearSVC | B | A | Sau CV | 27,07 | 42,30 | 0,63 |
| LinearSVC | B | B | Baseline | 42,78 | 54,56 | 1,34 |
| LinearSVC | B | B | Sau CV | 42,43 | 54,53 | 1,26 |

RF sau kiểm định tăng F1 test A cùng nguồn từ 98,96% lên 99,09%; test B cùng nguồn từ 75,67% lên 76,65%. FPR test khi train A và đánh giá B vẫn ở mức 93,30%. LinearSVC có thay đổi nhỏ và F1 cùng nguồn giảm nhẹ. Trên B, C=10 chỉ hơn C=1 khoảng 0,0031 điểm phần trăm AP trung bình qua ba fold; kết quả không đủ để cho rằng C=10 tốt hơn ổn định. AP là tiêu chí chọn cấu hình, không trực tiếp tối ưu recall tại FPR thấp.

## 4.3. Thay đổi từng nhóm đặc trưng so với V0

Các bảng 4.4–4.8 dùng validation của dataset đánh giá. Mỗi cặp V0 và biến thể có cùng mô hình, dataset train và dataset validation; mỗi cấu hình được fit và chọn ngưỡng riêng. Số liệu giữ nguyên thí nghiệm đối chứng trước khi kiểm định siêu tham số. Validation cùng nguồn đã được dùng để chọn ngưỡng; validation chéo nguồn cũng đã tham gia phân tích sau khi test được xem. Mỗi bảng được đọc riêng.

### 4.3.1. V1: bỏ cờ HTTPS khỏi V0

Bảng 4.4. Đối chiếu V1 với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | V1 | 99,19 | 99,00 | 0,86 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | V1 | 98,83 | 22,30 | 93,84 |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | V1 | 30,89 | 46,86 | 0,67 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | V1 | 73,09 | 81,03 | 1,00 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | V1 | 66,53 | 79,24 | 1,00 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | V1 | 97,56 | 22,88 | 89,44 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | V1 | 30,56 | 46,72 | 0,17 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | V1 | 47,39 | 61,36 | 0,96 |

Với LinearSVC train A đánh giá B, FPR giảm từ 92,39% xuống 89,44%, còn recall giảm từ 98,68% xuống 97,56%. FPR vẫn rất cao. Bỏ một cờ không loại bỏ mọi thông tin gián tiếp về scheme vì số dấu và độ dài có thể thay đổi cùng scheme.

### 4.3.2. V2: chỉ dùng hostname

Bảng 4.5. Đối chiếu V2 với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | V2 | 49,93 | 66,00 | 0,99 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | V2 | 74,26 | 47,77 | 18,65 |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | V2 | 24,93 | 39,49 | 0,97 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | V2 | 30,67 | 44,45 | 1,00 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | V2 | 28,50 | 43,88 | 1,00 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | V2 | 30,96 | 45,31 | 0,78 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | V2 | 30,04 | 45,54 | 1,37 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | V2 | 32,81 | 46,83 | 1,00 |

Với LinearSVC train A, đánh giá B, FPR giảm từ 92,39% xuống 0,78%, nhưng recall cũng giảm từ 98,68% xuống 30,96%. Vì V2 thay toàn bộ bộ đặc trưng so với V0, chênh lệch không thể quy riêng cho việc loại path hoặc HTTPS. Ở chiều ngược lại không thể coi V2 luôn cải thiện mọi chỉ số.

### 4.3.3. H+S: hostname và scheme

Bảng 4.6. Đối chiếu H+S với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | H+S | 85,28 | 91,37 | 1,00 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | H+S | 76,16 | 21,55 | 72,40 |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | H+S | 26,44 | 40,41 | 3,20 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | H+S | 40,81 | 55,12 | 0,99 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | H+S | 69,04 | 81,02 | 1,00 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | H+S | 37,84 | 12,30 | 65,13 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | H+S | 27,56 | 42,36 | 1,85 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | H+S | 37,01 | 51,30 | 0,99 |

H+S có LinearSVC train A, đánh giá B đạt recall 37,84% và FPR 65,13%. V0 và H+S khác nhau ở nhiều nhóm, do đó bảng so với V0 không phải phép kiểm soát riêng HTTPS. Để nghiên cứu tác động thêm scheme vào hostname, cần dùng phép so H+S với V2 và vẫn xem đó là thăm dò.

### 4.3.4. H+P: hostname và path

Bảng 4.7. Đối chiếu H+P với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | H+P | 68,38 | 80,56 | 1,00 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | H+P | 98,20 | 22,61 | 91,48 |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | H+P | 30,59 | 46,59 | 0,53 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | H+P | 66,65 | 76,63 | 1,00 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | H+P | 66,08 | 78,92 | 0,99 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | H+P | 97,71 | 22,90 | 89,46 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | H+P | 33,78 | 50,19 | 0,60 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | H+P | 38,37 | 52,68 | 1,00 |

H+P với LinearSVC train A, đánh giá B đạt recall 97,71% và FPR 89,46%. Nhìn riêng recall sẽ bỏ qua tỷ lệ lớn benign bị cảnh báo nhầm. Các thống kê subgroup đã lưu cho thấy V0 và H+P gắn nhãn phishing cho toàn bộ benign B-validation có path chỉ / hoặc non-root; điều đó phù hợp với giả thuyết lệch biểu diễn, nhưng không chứng minh path là nguyên nhân duy nhất.

### 4.3.5. H+Q: hostname và query

Bảng 4.8. Đối chiếu H+Q với V0 trên validation (%)

| Mô hình | Dataset train | Dataset validation | Cấu hình | Recall | F1 | FPR |
| --- | --- | --- | --- | --- | --- | --- |
| RF | A | A | V0 | 99,22 | 99,03 | 0,84 |
| RF | A | A | H+Q | 51,27 | 67,17 | 1,00 |
| RF | A | B | V0 | 98,78 | 22,31 | 93,75 |
| RF | A | B | H+Q | 82,25 | 49,58 | 20,41 |
| RF | B | A | V0 | 35,17 | 51,68 | 0,69 |
| RF | B | A | H+Q | 26,40 | 41,33 | 0,97 |
| RF | B | B | V0 | 78,84 | 84,73 | 0,99 |
| RF | B | B | H+Q | 34,13 | 48,26 | 1,00 |
| LinearSVC | A | A | V0 | 98,75 | 98,77 | 0,87 |
| LinearSVC | A | A | H+Q | 32,13 | 48,13 | 1,00 |
| LinearSVC | A | B | V0 | 98,68 | 22,54 | 92,39 |
| LinearSVC | A | B | H+Q | 43,93 | 53,77 | 2,66 |
| LinearSVC | B | A | V0 | 31,29 | 47,41 | 0,52 |
| LinearSVC | B | A | H+Q | 28,95 | 44,49 | 0,85 |
| LinearSVC | B | B | V0 | 53,53 | 66,57 | 1,00 |
| LinearSVC | B | B | H+Q | 40,22 | 54,53 | 1,00 |

H+Q với LinearSVC train A đánh giá B đạt F1 53,77%, recall 43,93% và FPR 2,66%; V0 đạt lần lượt 22,54%, 98,68% và 92,39%. F1 tăng nhưng recall giảm mạnh. Bootstrap ghép cặp theo nhóm miền, 200 lần, cho khoảng percentile 95% của chênh lệch F1 H+Q trừ V0 là [19,02;42,55] điểm phần trăm; với mốc V2 là [−1,06;17,69]. Bootstrap giữ cố định model và ngưỡng, không bao gồm bất định do huấn luyện lại hay chọn mô hình; 200 mẫu bootstrap cho khoảng còn thô.

## 4.4. SHAP theo nhóm đặc trưng và nhãn

Các bảng dưới trình bày ba nhóm có mean(|tổng SHAP nhóm|) lớn nhất trong từng lớp của từng mẫu validation khi dùng cấu hình đã kiểm định. Mỗi dòng có 100 URL của nhãn được ghi; số miền thực tế có thể thấp hơn. Giá trị sau tên nhóm là mức đóng góp tuyệt đối trung bình theo thang đầu ra của chính mô hình. Không so độ lớn giữa RF và LinearSVC hoặc diễn giải bảng như tầm quan trọng trên toàn bộ validation.

Bảng 4.9. SHAP nhóm: RF sau CV, validation (100 dòng/nhãn)

| Mô hình | Dataset train | Dataset validation | Nhãn | Miền | Ba nhóm có mean(abs(ΣSHAP)) lớn nhất |
| --- | --- | --- | --- | --- | --- |
| RF | A | A | Benign | 100 | Scheme HTTPS 0,1660; Dấu ký tự 0,0923; Path 0,0913 |
| RF | A | A | Phishing | 98 | Scheme HTTPS 0,2933; Dấu ký tự 0,1583; Path 0,1245 |
| RF | A | B | Benign | 98 | Dấu ký tự 0,2098; Scheme HTTPS 0,1997; Path 0,1928 |
| RF | A | B | Phishing | 66 | Dấu ký tự 0,2773; Path 0,1917; Chữ số và chữ cái 0,0738 |
| RF | B | A | Benign | 100 | Scheme HTTPS 0,0507; Chữ số và chữ cái 0,0499; Entropy 0,0405 |
| RF | B | A | Phishing | 98 | Chữ số và chữ cái 0,1392; Scheme HTTPS 0,1058; Entropy 0,0751 |
| RF | B | B | Benign | 98 | Scheme HTTPS 0,0833; Entropy 0,0454; Chữ số và chữ cái 0,0453 |
| RF | B | B | Phishing | 66 | Chữ số và chữ cái 0,1719; Scheme HTTPS 0,1611; Entropy 0,1096 |

Bảng 4.10. SHAP nhóm: LinearSVC sau CV, validation (100 dòng/nhãn)

| Mô hình | Dataset train | Dataset validation | Nhãn | Miền | Ba nhóm có mean(abs(ΣSHAP)) lớn nhất |
| --- | --- | --- | --- | --- | --- |
| LinearSVC | A | A | Benign | 100 | Dấu ký tự 0,8513; Scheme HTTPS 0,4071; Chữ số và chữ cái 0,1226 |
| LinearSVC | A | A | Phishing | 98 | Dấu ký tự 1,5109; Scheme HTTPS 1,0217; Chữ số và chữ cái 0,3089 |
| LinearSVC | A | B | Benign | 98 | Dấu ký tự 1,6438; Scheme HTTPS 1,1692; Chữ số và chữ cái 0,1147 |
| LinearSVC | A | B | Phishing | 66 | Dấu ký tự 2,2713; Scheme HTTPS 0,5054; Chữ số và chữ cái 0,3978 |
| LinearSVC | B | A | Benign | 100 | Độ dài URL 1,5954; Chữ số và chữ cái 1,3886; Scheme HTTPS 0,5054 |
| LinearSVC | B | A | Phishing | 98 | Độ dài URL 3,3513; Chữ số và chữ cái 3,1680; Entropy 0,5761 |
| LinearSVC | B | B | Benign | 98 | Độ dài URL 2,0238; Chữ số và chữ cái 1,9851; Dấu ký tự 0,4251 |
| LinearSVC | B | B | Phishing | 66 | Độ dài URL 7,6818; Chữ số và chữ cái 7,1574; Dấu ký tự 1,1886 |

Để xem bên trong các nhóm, Bảng 4.11 trình bày năm đặc trưng riêng lẻ có mean(|SHAP|) cao nhất cho từng lớp trong mẫu B-validation, khi mô hình train A. Mỗi giá trị có dấu thể hiện đóng góp trung bình so với nền của chính mô hình; không so sánh độ lớn giữa RF và LinearSVC.

Bảng 4.11. Năm đặc trưng riêng lẻ lớn nhất theo mean(abs(SHAP)), train A và validation B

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

Các kết quả cho baseline gốc, đóng góp có dấu, cả 17 cột, giá trị nền và số miền được lưu trong JSON tổng hợp đi kèm. Với dấu trung bình, giá trị dương chỉ nói đóng góp trung bình đẩy score lên so với nền; nó không có nghĩa mọi URL trong lớp đều chịu tác động cùng chiều. Các nhóm có thể tương quan mạnh và phụ thuộc phương pháp thay thế của SHAP. Không có phép kiểm định độ ổn định theo nhiều mẫu nền, nhiều seed hay khoảng tin cậy cho xếp hạng này.

## 4.5. Đe dọa đối với tính hợp lệ

Thứ nhất, dữ liệu nguồn có thể khác nhau về nhãn và cách lấy mẫu; tỷ lệ lớp cùng nguồn và khác nguồn không tương đương nhau. Thứ hai, split domain giảm trùng theo miền nhưng chưa kiểm soát các chiến dịch và thời gian. Thứ ba, cùng validation nguồn được dùng chọn ngưỡng và báo kết quả. Thứ tư, test A/B đã được xem trước khi thiết kế một phần phân tích, nên không còn là tập xác nhận độc lập. Thứ năm, CV chỉ có ba fold và một seed; SHAP chỉ giải thích 100 dòng mỗi lớp tại mỗi đích và phụ thuộc nền. Thứ sáu, thay nhóm đặc trưng đi kèm fit và chọn ngưỡng lại; không thể kết luận tác động nhân quả của từng đặc trưng.

# KẾT LUẬN VÀ HƯỚNG TIẾP TỤC

Dữ liệu A và B cùng cho phép tính đặc trưng từ URL, nhưng phân bố scheme, path, query, độ dài và ký tự khác nhau theo lớp. Đặc biệt, quan hệ HTTPS với nhãn đảo chiều trong hai tập train. Các baseline có hiệu năng cùng nguồn và chéo nguồn khác biệt rõ; kết quả kiểm định lưới siêu tham số cho RF và LinearSVC chưa loại bỏ được FPR cao khi train A và đánh giá B. Những biến thể đặc trưng tạo đánh đổi giữa phát hiện và cảnh báo nhầm, không xác định một cấu hình tốt nhất cho mọi nguồn.

SHAP giúp mô tả cách các đặc trưng đóng góp vào score của mô hình trên mẫu validation đã chọn; nó không chứng minh nguồn gốc lỗi hoặc một quy luật về phishing. Để kiểm tra khả năng khái quát cần một nguồn hoặc khoảng thời gian chưa tham gia lựa chọn, quy tắc đánh giá được cố định trước, kiểm tra trùng lặp và nhãn, và đánh giá thêm độ ổn định qua các phép chia hoặc seed. Cần xem lại bìa, quyền sử dụng dữ liệu, tài liệu tham khảo và dàn trang trước khi nộp.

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

# PHỤ LỤC. DỮ LIỆU, MÃ VÀ ĐỐI CHIẾU

Kết quả baseline và audit: KET-QUA-CHAN-DOAN-CHEO-DATASET.json. Kiểm định siêu tham số: KET-QUA-KIEM-DINH-SIEU-THAM-SO.json và protocol tương ứng. Đối chứng: KET-QUA-ABLATION-VALIDATION.json và KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json. SHAP và thống kê đặc trưng: KET-QUA-SHAP-VA-EDA-DAC-TRUNG.json, PROTOCOL-SHAP-VA-EDA-DAC-TRUNG.md, scripts/run_shap_eda.py. Các tệp JSON không chứa URL hoặc giá trị SHAP cho từng dòng. Phiên bản thư viện, seed, độ lệch cộng tính và số mẫu được ghi trong JSON.
