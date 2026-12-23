# BÁO CÁO ĐỒ ÁN TỐT NGHIỆP
# PHÂN LOẠI URL PHISHING VÀ ĐÁNH GIÁ CHÉO NGUỒN DỮ LIỆU

Cơ sở đào tạo: [Cần xác nhận]
Ngành/chuyên ngành: [Cần xác nhận]
Giảng viên hướng dẫn: [Cần xác nhận]
Sinh viên thực hiện, mã sinh viên: [Cần xác nhận]
Thời gian thực hiện: [Cần xác nhận]

# LỜI CẢM ƠN

Nhóm xin cảm ơn giảng viên hướng dẫn và những người đã hỗ trợ trong quá trình thực hiện đề tài. Nhóm mong nhận được ý kiến góp ý để tiếp tục hoàn thiện báo cáo và phương pháp đánh giá.

# TÓM TẮT

Đề tài khảo sát khả năng phân loại địa chỉ URL phishing khi dữ liệu huấn luyện và dữ liệu đánh giá đến từ hai nguồn khác nhau. Nguồn A là PhiUSIIL, còn nguồn B là URL-Phish. Nhóm xây dựng các mô hình Random Forest, LinearSVC và mạng tích chập một chiều trên chuỗi ký tự URL. Đầu vào chỉ gồm chuỗi URL; hệ thống không truy cập trang web, nội dung HTML hay thông tin DNS.

Kết quả baseline cho thấy hiệu quả trên cùng nguồn không phản ánh đầy đủ hiệu quả khi chuyển nguồn. Với Character CNN, F1 trên test A→A đạt 99,16%, nhưng giảm còn 16,61% trên test A→B; FPR tương ứng ở chiều A→B là 95,20%. Sau đó, nhóm tiến hành các thí nghiệm thay đổi nhóm đặc trưng với Random Forest và LinearSVC trên tập validation. Các biến thể này được so sánh riêng với cấu hình V0, không phải thí nghiệm ablation của CNN.

Kết quả A/B đã được quan sát trước khi thiết kế các thí nghiệm bổ sung. Vì vậy, các so sánh trong báo cáo chỉ có tính thăm dò, chưa đủ để khẳng định khả năng triển khai hoặc khái quát sang nguồn dữ liệu mới. CompPhish được trình bày như một nguồn có thể dùng cho bước đánh giá tiếp theo; nhóm chưa có kết quả thực nghiệm của nguồn này.

# MỤC LỤC

Lời cảm ơn
Tóm tắt
Danh mục hình
Danh mục bảng
Danh mục chữ viết tắt
Chương 1. Tổng quan đề tài
Chương 2. Cơ sở lý thuyết và phương pháp
Chương 3. Kết quả và thảo luận
Chương 4. Kết luận và kiến nghị
Tài liệu tham khảo

Số trang và mục lục tự động cần được cập nhật sau khi nhóm hoàn tất dàn trang.

# DANH MỤC HÌNH

Hình 2.1. Sơ đồ Character CNN baseline

# DANH MỤC BẢNG

Bảng 2.1. Quy mô dữ liệu sau bước kiểm tra URL
Bảng 3.1. Kết quả baseline trên test đã quan sát
Bảng 3.2. So sánh V1 và V0 trên validation
Bảng 3.3. So sánh V2 và V0 trên validation
Bảng 3.4. So sánh H+S và V0 trên validation
Bảng 3.5. So sánh H+P và V0 trên validation
Bảng 3.6. So sánh H+Q và V0 trên validation

# DANH MỤC CHỮ VIẾT TẮT

CNN: mạng nơ-ron tích chập.
EDA: phân tích dữ liệu thăm dò.
F1: trung bình điều hòa của precision và recall.
FPR: tỷ lệ dự đoán nhầm URL benign thành phishing.
RF: Random Forest.
SVC: bộ phân loại véc-tơ hỗ trợ.
URL: địa chỉ tài nguyên thống nhất.

# CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI

## 1.1. Bối cảnh và lý do chọn đề tài

Phishing thường sử dụng những địa chỉ và trang web giả mạo để hướng người dùng đến nơi thu thập thông tin hoặc thực hiện hành vi bất lợi. Việc kiểm tra URL có thể hỗ trợ sàng lọc ban đầu, nhất là khi cần xử lý nhiều địa chỉ trước khi truy cập nội dung trang. Tuy nhiên, chỉ dựa vào URL không thể xác định chắc chắn ý định của một website hay thay thế toàn bộ các biện pháp kiểm tra khác.

Các bộ dữ liệu công khai được thu thập vào những thời điểm và theo những cách khác nhau. Do đó, một mô hình có điểm số cao trên dữ liệu cùng nguồn vẫn có thể gặp nhiều lỗi khi dùng với dữ liệu từ nguồn khác. Đề tài tập trung vào khoảng cách này thay vì chỉ chọn mô hình có điểm số cao nhất trên một tập kiểm thử.

## 1.2. Mục tiêu và câu hỏi nghiên cứu

Mục tiêu thứ nhất là xây dựng các mô hình phân loại URL-only và đo kết quả trên dữ liệu cùng nguồn lẫn khác nguồn. Mục tiêu thứ hai là khảo sát sự thay đổi kết quả khi thay nhóm đặc trưng của RF và LinearSVC. Hai mục tiêu này dẫn đến ba câu hỏi: dữ liệu hai nguồn có những khác biệt nào đáng chú ý; mức sai lệch khi chuyển nguồn lớn đến đâu; và kết quả thay đổi thế nào khi đối chiếu từng biến thể đặc trưng với V0?

Báo cáo trả lời các câu hỏi bằng số liệu đã lưu từ những lần chạy trước. Không có mô hình hay phép thử mới nào được thực hiện trong lần biên soạn này. Những kết quả chưa có, trong đó có đánh giá của nhóm trên CompPhish và ablation CNN, không được suy diễn từ kết quả hiện hữu.

## 1.3. Phạm vi và đóng góp

Đơn vị quan sát là một dòng URL kèm nhãn benign hoặc phishing. Nhóm dùng các nguồn PhiUSIIL và URL-Phish, chia dữ liệu theo nhóm miền đăng ký và đánh giá theo bốn chiều A→A, A→B, B→A, B→B. Mũi tên chỉ nguồn huấn luyện ở bên trái và nguồn đánh giá ở bên phải.

Đóng góp của báo cáo là hệ thống lại quy trình, trình bày kết quả baseline và tách riêng từng phép so sánh biến thể với thực nghiệm chính. Việc phân tích nhấn mạnh sự đánh đổi giữa phát hiện phishing và cảnh báo nhầm, thay vì xem một chỉ số đơn lẻ là kết luận cuối cùng. Kết quả chỉ đại diện cho dữ liệu, cách chia và cấu hình đã sử dụng.

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ PHƯƠNG PHÁP

## 2.1. Bài toán phân loại URL

Bài toán được mô hình hóa thành phân loại nhị phân: nhãn 0 biểu thị benign và nhãn 1 biểu thị phishing. Với mỗi URL, mô hình tạo một điểm số; điểm số bằng hoặc vượt ngưỡng sẽ được dự đoán là phishing. Nhãn phản ánh quy ước của bộ dữ liệu tại thời điểm thu thập, không bảo đảm trạng thái của website ở mọi thời điểm.

URL gồm nhiều thành phần như scheme, hostname, path và query [1]. Các thành phần này có thể chứa thông tin hữu ích nhưng cũng có thể phản ánh cách thu thập riêng của từng nguồn. Vì vậy, khi một đặc điểm đi kèm kết quả tốt, cần kiểm tra xem mô hình có dựa quá nhiều vào dấu hiệu riêng của tập dữ liệu hay không.

## 2.2. Dữ liệu và chia tập

Nhóm sử dụng PhiUSIIL làm nguồn A và URL-Phish làm nguồn B [2], [3]. Sau khi loại những URL không được parser hỗ trợ, hai nguồn còn lần lượt 234.403 và 116.560 dòng. Quy ước nhãn của nguồn A được đảo về cùng quy ước 0 benign, 1 phishing; nguồn B đã dùng quy ước này.

{{BANG_DU_LIEU}}

Các miền đăng ký được phân vào train, validation và test theo cùng một quy tắc băm toàn cục với seed 42. Tỷ lệ mục tiêu theo nhóm là 70/15/15; số dòng thực tế không nhất thiết đúng tỷ lệ này. Cách chia giúp hạn chế việc cùng một miền xuất hiện ở nhiều tập, kể cả khi miền đó có trong cả hai nguồn. Bản ghi trùng được giữ lại theo quy trình đã lưu.

Bước kiểm tra ghi nhận 595 URL chuẩn hóa và 7.135 nhóm miền xuất hiện ở cả hai nguồn. Việc hai nguồn khác tên không đồng nghĩa với chúng hoàn toàn độc lập. Cách chia theo nhóm giảm một dạng rò rỉ, nhưng không loại trừ mọi quan hệ theo thời gian, chiến dịch hoặc quy trình thu thập.

## 2.3. Đặc trưng và mô hình

Cấu hình V0 cho RF và LinearSVC gồm 17 đặc trưng lexical tính từ chuỗi URL. Các đặc trưng bao gồm độ dài URL và một số thành phần, số chữ số, số chữ cái, số lần xuất hiện của các dấu, cờ HTTPS và entropy ký tự. Chúng không sử dụng nội dung trang hoặc dữ liệu mạng ngoài URL.

Random Forest tổng hợp dự đoán từ nhiều cây quyết định; lần chạy sử dụng 150 cây với seed 42 [4]. LinearSVC tìm một ranh giới phân loại tuyến tính trong không gian đặc trưng; dữ liệu được chuẩn hóa bằng StandardScaler chỉ fit trên train của nguồn tương ứng [5]. Điểm của hai mô hình không tự động là xác suất đã hiệu chỉnh cho một nguồn mới.

Mô hình Character CNN nhận ký tự URL dưới dạng chỉ số. Ký tự ASCII in được có mã riêng, ký tự ngoài tập này dùng mã chưa biết, còn chuỗi ngắn được đệm. Độ dài đầu vào được chọn theo phân vị 95% của train nguồn và giới hạn từ 3 đến 256 ký tự. Kiến trúc gồm embedding 32 chiều, lớp Conv1d 64 bộ lọc với kernel 3, ReLU, masked max pooling, dropout 0,2 và lớp đầu ra một logit. Mô hình dùng Adam, learning rate 0,001, batch size 256 và hàm mất mát BCEWithLogitsLoss. Lần baseline đã lưu thực chạy một epoch. Đây là CNN baseline của nhóm, không phải bản triển khai đầy đủ URLNet [6]. Sơ đồ kiến trúc được trình bày ở Hình 2.1.

{{HINH_CNN}}

## 2.4. Chỉ số và lựa chọn ngưỡng

Recall là tỷ lệ URL phishing được nhận diện đúng trong số URL phishing; precision là tỷ lệ dự đoán phishing thực sự mang nhãn phishing. F1 là trung bình điều hòa của precision và recall. FPR đo tỷ lệ URL benign bị dự đoán nhầm là phishing. Ngoài ra, AP và ROC-AUC mô tả khả năng xếp hạng điểm số; AP phụ thuộc tỷ lệ lớp dương trong tập đánh giá [7].

Mỗi mô hình được huấn luyện trên train của một nguồn. Khi có ít nhất 100 mẫu benign và 30 nhóm benign trong validation nguồn, ngưỡng được chọn để tối đa recall với FPR không quá 1% trên tập đó. Nếu không đủ điều kiện hoặc không tìm được ngưỡng phù hợp, quy trình dùng ngưỡng dự phòng và ghi lại phương pháp. Ngưỡng được cố định khi đánh giá nguồn khác; ràng buộc 1% ở validation nguồn không bảo đảm FPR của nguồn đích cũng dưới 1%.

## 2.5. Thiết kế thí nghiệm thay đổi đặc trưng

V0 giữ nguyên 17 đặc trưng và là mốc đối chiếu trong từng bảng. V1 bỏ riêng cờ HTTPS khỏi V0. V2 thay bộ đặc trưng bằng chín đặc trưng hostname. H+S dùng hostname và cờ HTTPS; H+P dùng hostname cùng tám đặc trưng path; H+Q dùng hostname cùng tám đặc trưng query.

Mỗi cấu hình RF hoặc LinearSVC được huấn luyện lại và chọn ngưỡng riêng trên validation nguồn. Bởi vậy, chênh lệch giữa các bảng phản ánh kết quả của cả pipeline trong điều kiện đã chạy, không chỉ tác động nhân quả của một đặc trưng. Ngoại trừ V1, các biến thể thay nhiều thành phần so với V0. Với V1, những đặc trưng còn lại vẫn có thể chứa thông tin gián tiếp về scheme.

Phương án V3 chuẩn hóa path gốc chưa được chạy do phát hiện xung đột nhãn trên khóa sau chuẩn hóa ở dữ liệu phát triển. Nhóm không tự đổi nhãn, gộp mẫu hoặc loại mẫu để tạo kết quả. Các biến thể trong mục này chỉ áp dụng cho RF và LinearSVC; chưa có kết quả ablation tương ứng cho Character CNN.

# CHƯƠNG 3. KẾT QUẢ VÀ THẢO LUẬN

## 3.1. Quan sát dữ liệu ban đầu

Thống kê đã lưu cho thấy cấu trúc URL khác nhau đáng kể giữa các nguồn. Chẳng hạn, trong nhóm benign của A-train, các URL được thống kê đều dùng HTTPS và không có path; điều này không có nghĩa mọi URL benign ngoài thực tế đều có cấu trúc như vậy. Ở B-train, tỷ lệ HTTPS của nhóm benign là 34,84% và tỷ lệ path không rỗng là 89,01%.

Những khác biệt này gợi ý rằng một mô hình có thể học cả tín hiệu gắn với cách xây dựng dữ liệu. Chỉ từ EDA không thể xác định chính xác đặc điểm nào gây ra lỗi khi chuyển nguồn. Các thống kê được trích từ kết quả tổng hợp đã lưu; dữ liệu gốc nguồn A không còn sẵn trong môi trường biên soạn để kiểm tra lại từng dòng.

## 3.2. Baseline trên tập test đã được quan sát

Bảng 3.1 trình bày kết quả của lần chạy baseline đã lưu. Các giá trị là phần trăm; FPR càng thấp thì tỷ lệ cảnh báo nhầm trong nhóm benign càng thấp. Những tập test này đã được xem trước khi thiết kế các thí nghiệm bổ sung, nên không còn là tập xác nhận độc lập cho các lựa chọn về sau.

{{BANG_BASELINE}}

Với RF, F1 giảm từ 98,96% ở A→A xuống 16,68% ở A→B, trong khi FPR ở A→B là 93,28%. LinearSVC và Character CNN cũng có FPR cao ở chiều A→B. Chiều B→A có đặc điểm khác: FPR thấp hơn nhưng recall của cả ba mô hình đều giảm. Vì vậy, cần xem đồng thời chiều đánh giá và nhiều chỉ số, thay vì kết luận rằng một nguồn luôn khó hơn theo mọi tiêu chí.

## 3.3. So sánh từng biến thể với V0 trên validation

Các bảng sau dùng cùng mô hình, nguồn huấn luyện và nguồn validation trong từng dòng. Mỗi ô là tỷ lệ phần trăm, làm tròn hai chữ số. V0 và biến thể được huấn luyện lại, chọn ngưỡng riêng; cùng nguồn validation cũng đã tham gia chọn ngưỡng nên không phải đánh giá độc lập.

### 3.3.1. V1: bỏ cờ HTTPS

V1 giữ các đặc trưng V0 còn lại và bỏ cờ HTTPS. Đây là phép thay đổi hẹp nhất trong các biến thể được báo cáo, nhưng không loại hết mọi dấu vết liên quan đến scheme. Bảng 3.2 trình bày kết quả so với V0.

{{BANG_V1}}

Với LinearSVC ở chiều A→B, FPR giảm từ 92,39% xuống 89,44%, còn recall giảm từ 98,68% xuống 97,56%. Mức FPR vẫn cao trên tập validation đích; kết quả này chưa cho thấy chỉ riêng việc bỏ cờ HTTPS giải quyết được vấn đề chuyển nguồn.

### 3.3.2. V2: chỉ dùng hostname

V2 dùng chín đặc trưng hostname thay cho toàn bộ bộ 17 đặc trưng của V0. Vì cả biểu diễn thay đổi, không thể quy kết chênh lệch trong Bảng 3.3 cho riêng path hoặc scheme.

{{BANG_V2}}

Ở chiều LinearSVC A→B, V2 có FPR 0,78% so với 92,39% của V0. Đổi lại, recall giảm từ 98,68% xuống 30,96%. Đây là sự đánh đổi trong một điều kiện thăm dò cụ thể, không phải bảo đảm rằng hostname-only sẽ phù hợp với nguồn khác.

### 3.3.3. H+S: hostname và scheme

H+S thêm cờ HTTPS vào nhóm hostname. Khi đối chiếu với V0 ở Bảng 3.4, nhiều thành phần khác của URL vẫn khác nhau giữa hai cấu hình.

{{BANG_HS}}

Ở chiều LinearSVC A→B, FPR của H+S là 65,13% và recall là 37,84%. Kết quả cho thấy cấu hình này vẫn tạo nhiều cảnh báo nhầm trên validation B; không thể chỉ từ phép so sánh này kết luận HTTPS là nguyên nhân duy nhất.

### 3.3.4. H+P: hostname và path

H+P kết hợp hostname với tám đặc trưng path. Phép so sánh ở Bảng 3.5 giữ V0 làm mốc, nhưng không cô lập được tác động riêng của từng đặc trưng path.

{{BANG_HP}}

Trên LinearSVC A→B, H+P đạt recall 97,71% và FPR 89,46%. Giá trị FPR cao cho thấy việc giữ được nhiều phishing trong điều kiện này đi kèm lượng lớn cảnh báo nhầm đối với benign.

### 3.3.5. H+Q: hostname và query

H+Q kết hợp hostname với tám đặc trưng query. Trong Bảng 3.6, với LinearSVC A→B, biến thể này đạt F1 53,77%, recall 43,93% và FPR 2,66%, so với F1 22,54%, recall 98,68% và FPR 92,39% của V0.

{{BANG_HQ}}

F1 cao hơn đi cùng recall thấp hơn nhiều; do đó H+Q không tốt hơn V0 theo mọi chỉ số. Khoảng bootstrap ghép cặp 95% cho chênh lệch F1 H+Q trừ V0 ở chiều LinearSVC A→B là khoảng 19,02 đến 42,55 điểm phần trăm. Nếu lấy V2 làm mốc, khoảng tương ứng là −1,06 đến 17,69 điểm phần trăm và bao gồm 0. Hai khoảng dùng hai mốc khác nhau; không được gán nhận xét của mốc này cho mốc kia.

## 3.4. Giới hạn và thảo luận

Bootstrap lấy mẫu lại nhóm miền của validation đích 200 lần, dùng cùng mẫu cho hai cấu hình và giữ nguyên mô hình cùng ngưỡng. Khoảng thu được mô tả bất định lấy mẫu có điều kiện trên tập đích. Nó không bao gồm biến động do huấn luyện lại, lựa chọn cấu hình, nguồn dữ liệu mới hay thay đổi theo thời gian.

Các thí nghiệm bổ sung được xây dựng sau khi nhóm đã xem test A/B. Validation nguồn vừa tham gia chọn ngưỡng vừa được báo kết quả cùng nguồn; validation đích có nhãn được dùng để mô tả chéo nguồn. Những điều này làm hạn chế khả năng diễn giải kết quả như một phép xác nhận độc lập. Các kết quả so sánh nhiều biến thể cũng chưa được điều chỉnh cho việc thực hiện nhiều phép so sánh.

CompPhish version 4 có mô tả công khai về URL và đặc trưng trang [8], [9]. Tuy nhiên, hiện chưa có kết quả nhóm chạy trên nguồn này trong tài liệu kết quả được sử dụng. Không nên suy từ metadata của CompPhish rằng một cấu hình đã tổng quát tốt trên nguồn thứ ba.

# CHƯƠNG 4. KẾT LUẬN VÀ KIẾN NGHỊ

## 4.1. Kết luận

Báo cáo đã trình bày ba baseline phân loại URL và các phép so sánh thay nhóm đặc trưng cho RF, LinearSVC. Trong các kết quả đã lưu, hiệu quả cùng nguồn cao hơn không bảo đảm hiệu quả chéo nguồn tốt. Đặc biệt, chiều A→B có FPR lớn ở cả ba baseline test.

Các biến thể hostname và thành phần URL tạo ra những mức đánh đổi khác nhau giữa recall, F1 và FPR. Kết quả không xác định được một cấu hình tốt nhất cho mọi nguồn hoặc mọi yêu cầu vận hành. Với CNN, nhóm mới có baseline đã lưu; chưa có kết quả ablation để đưa vào các bảng so sánh biến thể.

## 4.2. Hướng tiếp tục

Trước khi thử nguồn thứ ba, cần xác nhận quyền sử dụng, kiểm tra nhãn và mức trùng URL hoặc miền với A/B. Nhóm nên xác định trước giả thuyết, đặc trưng, cách chọn ngưỡng và tiêu chí đánh giá, sau đó giữ riêng một tập xác nhận theo nguồn hoặc thời gian. Cần báo cả precision, recall, FPR và số lượng cảnh báo trong bối cảnh tỷ lệ phishing thực tế, thay vì chọn mô hình chỉ theo F1.

Với CNN, nếu tiếp tục khảo sát thành phần URL, cần định nghĩa cách thay đổi chuỗi đầu vào riêng cho mô hình ký tự. Phép bỏ một cờ số của RF/SVC không có tương đương trực tiếp trong chuỗi ký tự. Mọi thí nghiệm mới cần được tách rõ với baseline đã có và báo đầy đủ cách xử lý nhãn cùng giới hạn đánh giá.

# TÀI LIỆU THAM KHẢO

[1] T. Berners-Lee, R. Fielding và L. Masinter, “Uniform Resource Identifier (URI): Generic Syntax”, RFC 3986, 2005. https://www.rfc-editor.org/rfc/rfc3986
[2] UCI Machine Learning Repository, “PhiUSIIL Phishing URL Dataset”. https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
[3] Mendeley Data, “URL-Phish Dataset”, version 2. https://data.mendeley.com/datasets/65z9twcx3r/2
[4] L. Breiman, “Random Forests”, Machine Learning, 45, 5–32, 2001. https://doi.org/10.1023/A:1010933404324
[5] scikit-learn, “LinearSVC”. https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html
[6] H. Le, Q. Pham, D. Sahoo và S. C. H. Hoi, “URLNet: Learning a URL Representation with Deep Learning for Malicious URL Detection”, 2018. https://doi.org/10.48550/arXiv.1802.03162
[7] T. Saito và M. Rehmsmeier, “The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets”, PLOS ONE, 2015. https://doi.org/10.1371/journal.pone.0118432
[8] R. Goenka, “CompPhish”, version 4, Mendeley Data, 2026. https://doi.org/10.17632/fmbs4kp9wz.4
[9] R. Goenka, M. Chawla và N. Tiwari, “CompPhish: A comprehensive dataset for diversified phishing detection”, Data in Brief, 69, 113219, 2026. https://doi.org/10.1016/j.dib.2026.113219

# GHI CHÚ HOÀN THIỆN

Thông tin bìa, danh sách thành viên và thời gian cần nhóm xác nhận. Số trang, mục lục và danh mục bảng cần cập nhật sau khi mở bản tài liệu và hoàn tất dàn trang. Các tệp JSON kết quả và mã nguồn đã lưu là căn cứ để đối chiếu thêm khi chuẩn bị bản nộp.
