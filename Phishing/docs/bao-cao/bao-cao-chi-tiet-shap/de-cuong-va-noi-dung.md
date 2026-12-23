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

{{FEATURE_DEFINITION}}

Entropy ký tự được tính H(x) = −Σc p(c) log₂ p(c), với p(c) là tỷ lệ xuất hiện của ký tự c trong một URL. Nó mô tả mức phân tán ký tự của chính chuỗi; không phải bằng chứng một URL độc hại. Các phép đếm tương quan: chẳng hạn độ dài URL, số chữ cái và số dấu thường thay đổi cùng nhau. Khi mô tả vai trò từng đặc trưng, cần tính đến khả năng thông tin được nhiều cột cùng biểu diễn.

## 2.2. Các mô hình

Random Forest [4] gồm nhiều cây quyết định; mỗi cây được học trên mẫu bootstrap và xem xét một tập đặc trưng ứng viên khi phân chia. Điểm lớp phishing là trung bình tỷ lệ lớp tại các lá của các cây. Baseline đã chạy dùng 150 cây, seed 42 và các mặc định còn lại theo phiên bản thư viện. Điểm này không tự bảo đảm được hiệu chỉnh xác suất cho một nguồn mới.

LinearSVC [5] học điểm tuyến tính f(x)=w·z+b với z là vector 17 đặc trưng sau StandardScaler. Scaler chỉ được fit trên train tương ứng và fit lại trong từng fold. Giá trị C điều khiển đánh đổi giữa điều chuẩn và lỗi biên; score của LinearSVC là margin, không phải xác suất. C và các tham số khác không được suy ra từ tập test.

Character CNN biểu diễn URL theo chuỗi ký tự: ASCII in được có mã riêng, ký tự khác dùng UNK, chuỗi ngắn được padding. Chiều dài lấy phân vị 95% của train nguồn và giới hạn 3–256 ký tự. Kiến trúc gồm embedding 32 chiều, Conv1d 64 bộ lọc kích thước 3, ReLU, masked max pooling, dropout 0,2 và lớp một logit. Mô hình dùng Adam learning rate 0,001, batch 256 và BCEWithLogitsLoss. Lần baseline đã lưu chỉ chạy một epoch. Đây là mô hình baseline đơn giản của nhóm, không phải toàn bộ URLNet [6].

{{CNN_FIGURE}}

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

{{CLEANING}}

Tỷ lệ loại URL nhỏ nhưng không ngẫu nhiên theo định nghĩa: parser chỉ hỗ trợ HTTP(S), host hợp lệ và miền xác định được theo danh sách hậu tố offline. URL dạng IP hoặc có thông tin đăng nhập trong authority bị loại theo quy trình. Kết quả không thể đại diện cho các loại URL đã loại. Bản sao A phục hồi trong lần kiểm định có SHA-256 khớp file trước; không phải bản tải trực tiếp từ nguồn gốc trong lần chạy phục hồi.

## 3.2. Chia tập và kiểm soát trùng lặp

Nhóm miền đăng ký được xác định bằng Public Suffix List offline, bao gồm private suffix. Một hàm băm với seed 42 phân nhóm vào train, validation và test theo tỷ lệ mục tiêu 70/15/15 theo nhóm. Cùng miền trong A và B được đưa vào cùng phân vùng; tỷ lệ dòng và lớp thực tế không nhất thiết bằng mục tiêu. Quy trình giữ bản ghi trùng trong cùng phân vùng và không dùng tên miền như một đặc trưng định danh.

{{SPLIT}}

Trên toàn bộ dữ liệu đã audit, kể cả test đã xem, có 595 URL chuẩn hóa và 7.135 nhóm miền xuất hiện ở cả A và B; 2.604 dòng là trùng lặp toàn cục theo audit. Những thống kê overlap này không phải kết quả chỉ tính trên train. Chia miền giảm rủi ro một miền nằm đồng thời ở train và test, nhưng không loại trừ liên hệ theo chiến dịch, hạ tầng hoặc thời gian, và không chứng minh hai nguồn độc lập.

## 3.3. Phân tích đặc trưng train theo nguồn và nhãn

Các bảng trong mục này tính theo từng dòng của train và tách theo nhãn thật; Q1, trung vị và Q3 là các phân vị 25%, 50% và 75%. Các dòng trùng được giữ, nên nhóm miền chứa nhiều URL có thể đóng góp nhiều hơn. Các tỷ lệ không phải ước lượng cho toàn bộ Internet. Tên A và B ở đầu cột chỉ nguồn dữ liệu; 0 là benign, 1 là phishing.

{{EDA_STRUCTURE}}

{{PATH_FIGURE}}

### 3.3.1. Scheme, path và query

HTTPS đảo chiều theo nhãn giữa hai nguồn: trong A-train, benign dùng HTTPS 100% và phishing 48,53%; trong B-train, hai tỷ lệ là 34,84% và 92,52%. Điều này cho thấy cùng một cờ có thể tương quan khác nhau với nhãn ở hai mẫu. Nó không chứng minh HTTPS khiến mô hình sai, bởi các cột khác cũng thay đổi theo nguồn.

A-train benign có 100% path rỗng; B-train benign có 10,99% path rỗng, 65,79% path chỉ gồm / và 23,22% path khác. Query không rỗng ở A-train benign/phishing lần lượt 0%/5,89%, còn B là 1,98%/14,89%. Phishing có tỷ lệ query cao hơn benign ở cả hai train, nhưng nội dung query chưa được phân tích trong bảng này. Trung vị path và các tỷ lệ cần được đọc đồng thời, vì trung vị không thể hiện hết nhóm thiểu số.

### 3.3.2. Độ dài, hostname, ký tự và entropy

{{EDA_QUANTILES}}

Tỷ lệ khác 0 bổ sung cho các đặc trưng có trung vị và tứ phân vị đều bằng 0, đặc biệt là query và các dấu ít xuất hiện. Ví dụ, trung vị query bằng 0 không có nghĩa không có URL nào chứa query.

{{EDA_NONZERO}}

Trung vị độ dài URL benign/phishing là 27/34 ký tự ở A và 26/38 ở B. Với hostname, các trung vị tương ứng là 19/22 và 16/20. Phân vị cho thấy các khoảng vẫn chồng lấp: độ dài lớn không tự chứng minh phishing. Số chữ số khác 0 ở 2,65% benign so với 47,27% phishing của A; các tỷ lệ ở B là 4,26% và 57,50%. Đây là số chữ số trong toàn URL, không khẳng định chữ số nằm ở hostname.

Trung vị số dấu / là 2 ở benign A, 3 ở phishing A và 3 ở cả hai lớp B. Dấu / bao gồm hai dấu trong phần scheme, không chỉ dấu phân cách path. Entropy trung vị A benign/phishing xấp xỉ 3,87/4,06; B benign/phishing xấp xỉ 3,78/4,18. Do tương quan giữa độ dài, thành phần và số ký tự, không nên xem mỗi cột là một bằng chứng độc lập.

### 3.3.3. Đặc trưng ký tự chung và riêng

Trong một thí nghiệm character 3–5 gram riêng, danh sách tối đa 10.000 đặc trưng chọn từ train của từng nguồn có 6.121 đặc trưng chung và 3.879 chỉ nằm trong danh sách được chọn của mỗi nguồn. “Chỉ nằm trong danh sách” không có nghĩa n-gram hoàn toàn vắng mặt ở nguồn kia: kết quả phụ thuộc cắt chuỗi, min_df và giới hạn top-K. Việc xác định phần giao dùng train không nhãn của cả A/B nên không phải thiết lập chỉ biết nguồn huấn luyện. Thống kê này mô tả biểu diễn, không chứng minh n-gram chung là tín hiệu phishing tổng quát.

## 3.4. Huấn luyện baseline, kiểm định và đối chứng

Baseline huấn luyện riêng trên train A và train B. Mỗi mô hình nhận ngưỡng từ validation cùng nguồn và được đánh giá test A và B. Kết quả baseline cũ được giữ riêng. Trong thực nghiệm kiểm định bổ sung, RF khảo sát bốn tổ hợp max_depth ∈ {None,20}, min_samples_leaf ∈ {1,5}, giữ 150 cây; LinearSVC thử C ∈ {0,01; 0,1; 1; 10}. Ba fold StratifiedGroupKFold theo miền trên train từng nguồn được dùng để chọn AP trung bình cao nhất; scaler được fit trong từng fold. Chênh lệch AP nhỏ và ba fold không bảo đảm lựa chọn ổn định. Tất cả cấu hình trong lần chạy đều hội tụ theo cảnh báo được ghi nhận.

{{CV_GRID}}

Sau khi chọn cấu hình, mô hình được fit lại trên toàn bộ train nguồn và chọn ngưỡng riêng trên validation nguồn. Các kết quả này không được thay thế baseline cũ. Ngoài ra, các biến thể đặc trưng V1, V2, H+S, H+P, H+Q được chạy với cấu hình RF/LinearSVC của thí nghiệm đối chứng ban đầu, không phải tự động áp dụng siêu tham số mới. V1 bỏ cờ HTTPS; V2 chỉ có chín đặc trưng hostname; H+S/H+P/H+Q thêm lần lượt scheme/path/query vào nhóm hostname. V0 là mốc riêng cho từng bảng. Trừ V1, các phép so V0–biến thể thay nhiều thành phần, nên không cô lập một hiệu ứng nhân quả.

## 3.5. Thiết kế phân tích SHAP

SHAP được tính trên RF và LinearSVC V0, cả cấu hình baseline và cấu hình được chọn bằng kiểm định, với train nguồn A hoặc B. Với mỗi nguồn validation, chọn ngẫu nhiên không hoàn lại 100 benign và 100 phishing theo dòng, seed 2026; cùng một mẫu đích dùng cho các cấu hình. Việc cân bằng lớp là chủ đích để mô tả từng nhãn, không tái hiện tỷ lệ phishing trong dữ liệu. Số miền khác số dòng vì nhiều URL có thể cùng miền.

Không dùng SHAP để chọn ngưỡng hoặc chọn mô hình. Mỗi mô hình được fit lại và đối chiếu F1, recall cùng nguồn với kết quả validation đã lưu trước khi giải thích. Với từng mẫu, kiểm tra φ₀+Σφj so với score; sai số cộng tính tối đa được báo ở chương 4. Không lưu URL, tên miền, background hay giá trị SHAP từng dòng. Validation nguồn đã tham gia chọn ngưỡng, còn test từng được xem trước đó; phân tích này là hậu nghiệm, không phải xác nhận độc lập.

# CHƯƠNG 4. KẾT QUẢ VÀ THẢO LUẬN

## 4.1. Baseline trước kiểm định siêu tham số

Bảng 4.1 báo kết quả test đã được xem, mỗi dòng tách dataset train và dataset test. Các số là phần trăm tính theo dòng; precision, recall và F1 dùng phishing là lớp dương. Test của hai nguồn có tỷ lệ lớp khác nhau nên sự thay đổi precision hoặc F1 không thể quy hoàn toàn cho thay đổi mô hình.

{{BASELINE}}

RF train A đạt F1 98,96% trên test A và 16,68% trên test B. Trong 15.053 URL benign của test B, 14.042 bị RF này dự đoán là phishing, tương ứng FPR 93,28%. Ở chiều B sang A, FPR baseline RF là 0,68% nhưng recall chỉ 31,25%. Hai chiều vì vậy có kiểu lỗi khác nhau: một chiều cảnh báo nhầm nhiều, chiều kia bỏ sót nhiều phishing. Các chỉ số mô tả mẫu đã quan sát, không dự báo trực tiếp lưu lượng thực tế.

## 4.2. Kiểm định siêu tham số: so sánh cục bộ với baseline

Trong hai bảng sau, mỗi cặp cùng mô hình, dataset train và dataset test chỉ khác cấu hình baseline hay cấu hình chọn theo CV. Các ngưỡng được chọn lại riêng trên validation nguồn. Đây là so sánh cả pipeline cấu hình cộng ngưỡng, không phải tác động của riêng một siêu tham số. Những giá trị test này là thăm dò vì test đã từng được xem.

{{TUNED_RF}}

{{TUNED_SVC}}

RF sau kiểm định tăng F1 test A cùng nguồn từ 98,96% lên 99,09%; test B cùng nguồn từ 75,67% lên 76,65%. FPR test khi train A và đánh giá B vẫn ở mức 93,30%. LinearSVC có thay đổi nhỏ và F1 cùng nguồn giảm nhẹ. Trên B, C=10 chỉ hơn C=1 khoảng 0,0031 điểm phần trăm AP trung bình qua ba fold; kết quả không đủ để cho rằng C=10 tốt hơn ổn định. AP là tiêu chí chọn cấu hình, không trực tiếp tối ưu recall tại FPR thấp.

## 4.3. Thay đổi từng nhóm đặc trưng so với V0

Các bảng 4.4–4.8 dùng validation của dataset đánh giá. Mỗi cặp V0 và biến thể có cùng mô hình, dataset train và dataset validation; mỗi cấu hình được fit và chọn ngưỡng riêng. Số liệu giữ nguyên thí nghiệm đối chứng trước khi kiểm định siêu tham số. Validation cùng nguồn đã được dùng để chọn ngưỡng; validation chéo nguồn cũng đã tham gia phân tích sau khi test được xem. Mỗi bảng được đọc riêng.

### 4.3.1. V1: bỏ cờ HTTPS khỏi V0

{{ABL_V1}}

Với LinearSVC train A đánh giá B, FPR giảm từ 92,39% xuống 89,44%, còn recall giảm từ 98,68% xuống 97,56%. FPR vẫn rất cao. Bỏ một cờ không loại bỏ mọi thông tin gián tiếp về scheme vì số dấu và độ dài có thể thay đổi cùng scheme.

### 4.3.2. V2: chỉ dùng hostname

{{ABL_V2}}

Với LinearSVC train A, đánh giá B, FPR giảm từ 92,39% xuống 0,78%, nhưng recall cũng giảm từ 98,68% xuống 30,96%. Vì V2 thay toàn bộ bộ đặc trưng so với V0, chênh lệch không thể quy riêng cho việc loại path hoặc HTTPS. Ở chiều ngược lại không thể coi V2 luôn cải thiện mọi chỉ số.

### 4.3.3. H+S: hostname và scheme

{{ABL_HS}}

H+S có LinearSVC train A, đánh giá B đạt recall 37,84% và FPR 65,13%. V0 và H+S khác nhau ở nhiều nhóm, do đó bảng so với V0 không phải phép kiểm soát riêng HTTPS. Để nghiên cứu tác động thêm scheme vào hostname, cần dùng phép so H+S với V2 và vẫn xem đó là thăm dò.

### 4.3.4. H+P: hostname và path

{{ABL_HP}}

H+P với LinearSVC train A, đánh giá B đạt recall 97,71% và FPR 89,46%. Nhìn riêng recall sẽ bỏ qua tỷ lệ lớn benign bị cảnh báo nhầm. Các thống kê subgroup đã lưu cho thấy V0 và H+P gắn nhãn phishing cho toàn bộ benign B-validation có path chỉ / hoặc non-root; điều đó phù hợp với giả thuyết lệch biểu diễn, nhưng không chứng minh path là nguyên nhân duy nhất.

### 4.3.5. H+Q: hostname và query

{{ABL_HQ}}

H+Q với LinearSVC train A đánh giá B đạt F1 53,77%, recall 43,93% và FPR 2,66%; V0 đạt lần lượt 22,54%, 98,68% và 92,39%. F1 tăng nhưng recall giảm mạnh. Bootstrap ghép cặp theo nhóm miền, 200 lần, cho khoảng percentile 95% của chênh lệch F1 H+Q trừ V0 là [19,02;42,55] điểm phần trăm; với mốc V2 là [−1,06;17,69]. Bootstrap giữ cố định model và ngưỡng, không bao gồm bất định do huấn luyện lại hay chọn mô hình; 200 mẫu bootstrap cho khoảng còn thô.

## 4.4. SHAP theo nhóm đặc trưng và nhãn

Các bảng dưới trình bày ba nhóm có mean(|tổng SHAP nhóm|) lớn nhất trong từng lớp của từng mẫu validation khi dùng cấu hình đã kiểm định. Mỗi dòng có 100 URL của nhãn được ghi; số miền thực tế có thể thấp hơn. Giá trị sau tên nhóm là mức đóng góp tuyệt đối trung bình theo thang đầu ra của chính mô hình. Không so độ lớn giữa RF và LinearSVC hoặc diễn giải bảng như tầm quan trọng trên toàn bộ validation.

{{SHAP_RF}}

{{SHAP_SVC}}

Để xem bên trong các nhóm, Bảng 4.11 trình bày năm đặc trưng riêng lẻ có mean(|SHAP|) cao nhất cho từng lớp trong mẫu B-validation, khi mô hình train A. Mỗi giá trị có dấu thể hiện đóng góp trung bình so với nền của chính mô hình; không so sánh độ lớn giữa RF và LinearSVC.

{{SHAP_FEATURES}}

{{SHAP_INTERPRETATION}}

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
