### 2.6. Phishing, bề mặt tấn công và phạm vi phát hiện

Phishing là hành vi lừa người dùng để thu thập thông tin, thúc đẩy giao dịch hoặc cài đặt phần mềm ngoài ý muốn bằng cách giả mạo một chủ thể đáng tin. Một chiến dịch có thể được phân phối qua email, tin nhắn, quảng cáo hoặc các kênh khác; một URL chỉ là một dấu hiệu quan sát trong toàn bộ chuỗi tấn công. Hai URL giống nhau về cú pháp có thể dẫn tới nội dung khác nhau, đổi nội dung theo thời gian hoặc phản hồi khác nhau tùy vùng, thiết bị và người truy cập. Vì vậy nhãn thu thập tại một thời điểm không mặc nhiên mô tả trạng thái vĩnh viễn.

Hệ URL-only không đọc HTML, ảnh, đăng nhập, DNS, chứng thư hoặc lịch sử tương tác; lợi ích là giảm yêu cầu truy cập website và chi phí xử lý so với hệ đa phương thức. Hạn chế là mô hình có thể bỏ sót các tín hiệu ngữ nghĩa ở trang và bị phụ thuộc cách chuỗi được ghi. Một URL có HTTPS không đồng nghĩa an toàn, một trang HTTP không mặc nhiên là phishing. Nghiên cứu này chỉ kiểm tra dữ liệu tĩnh ngoại tuyến, không mở hoặc xác minh từng URL, và không suy luận dữ liệu chứa đầy đủ mọi dạng phishing.

### 2.7. URL, hostname, PSL và chuẩn hóa dữ liệu

URL có thể được phân giải thành scheme, authority, hostname, port, path, query và fragment. Hostname nằm trong một cấu trúc phân cấp; đăng ký miền theo public suffix là một chính sách phân nhóm hữu ích nhưng không đồng nhất hoàn toàn với chủ sở hữu, chiến dịch hay hạ tầng. Private suffix cho phép các tenant được phân biệt tốt hơn trong một số dịch vụ, nhưng phiên bản PSL, IDNA và quy tắc parser có thể ảnh hưởng nhóm hợp lệ. Một URL ngoài phạm vi parser bị loại không nhất thiết là dữ liệu sai, và việc loại có thể tạo selection bias.

Để đối chiếu URL, canonicalization thường gồm chuẩn hóa chữ hoa/thường ở scheme và hostname, loại port mặc định và fragment theo policy; các bước khác như giải mã ký tự, thay query hay ghép/xóa path có thể thay ý nghĩa. HTTP có quy tắc so sánh empty path với dấu gạch chéo trong bối cảnh xác định; điều đó không chứng minh nhãn an toàn/phishing của bản ghi sau biến đổi, đặc biệt khi thiếu phương thức hoặc bằng chứng nội dung. Quy trình đã dừng V3 khi phát hiện xung đột nhãn ở key sau root-normalization; việc giữ nguyên dòng và không tự gán nhãn là một giới hạn được báo cáo, không phải bằng chứng rằng mọi key khác đã đúng.

### 2.8. Học có giám sát và mô hình hóa bài toán

Giả sử dữ liệu gồm các cặp (xᵢ, yᵢ), trong đó xᵢ là vector trích từ URL và yᵢ thuộc {0,1}; model học hàm score s(x), rồi đưa ra dự đoán dương nếu s(x) ≥ τ. Huấn luyện tìm tham số theo dữ liệu train, validation hỗ trợ quyết định như threshold hoặc siêu tham số, còn test độc lập dùng để đánh giá sau khi phương án được cố định. Fit mọi phép chuẩn hóa và vectorizer trên train để tránh rò rỉ thống kê của tập đánh giá. Tách domain giúp giảm một dạng phụ thuộc, nhưng để kiểm tra tính hữu dụng ngoài thực tế vẫn cần tách theo thời gian hoặc campaign nếu có bằng chứng cho phép.

Generalization error là sai số kỳ vọng trên phân phối mục tiêu, không thể suy ra trực tiếp từ một mẫu nhỏ hay một split duy nhất. Mô hình quá đơn giản có thể không biểu diễn được quan hệ cần thiết; mô hình quá linh hoạt có thể bám vào đặc điểm của train. Điều chỉnh độ phức tạp, chọn đặc trưng và lấy mẫu chỉ giúp theo giả định phân phối tương ứng; underfitting/overfitting không phải giải thích duy nhất của sai lệch cross-dataset. Cần phân biệt biến động ngẫu nhiên giữa các mẫu, sai lệch có hệ thống trong thu thập và thay đổi phân phối sau triển khai.

### 2.9. Cây quyết định và Random Forest

Một cây quyết định lần lượt chia không gian đặc trưng theo ngưỡng hoặc điều kiện để tạo các lá tương đối thuần. Với bài toán hai lớp, độ hỗn tạp Gini có thể viết G = 1 − p₀² − p₁²; lựa chọn điểm chia nhằm giảm độ hỗn tạp có trọng số của các nút con. Cây sâu có thể khớp các quy tắc rất riêng của nguồn. Random Forest dùng bagging: xây nhiều cây từ các mẫu bootstrap và lựa chọn ngẫu nhiên tập feature ứng viên tại mỗi nút, sau đó gộp dự đoán. Cách này thường giảm phương sai so với một cây đơn, nhưng không xóa thiên lệch cùng tồn tại trong dữ liệu train [1].

Trong thực nghiệm này RF dùng 150 cây, seed 42. Với phân loại, score `predict_proba` là trung bình tỷ lệ lớp tại lá của các cây theo implementation, không phải bằng chứng mô hình đã được hiệu chỉnh xác suất sau domain shift. Impurity importance phản ánh mức giảm tạp chất trong model đã fit và có thể thiên lệch theo số mức hoặc sự tương quan giữa feature; permutation importance phụ thuộc tập đánh giá, metric và các feature thay thế. Hai loại importance không phải can thiệp nhân quả. Thí nghiệm ablation huấn luyện lại giúp đối chiếu phụ thuộc của pipeline, nhưng thay nhiều biến đồng thời vẫn không tách được mọi nguyên nhân [2].

### 2.10. SVM tuyến tính và chuẩn hóa

Với nhãn ánh xạ tạm sang {−1,+1}, bộ phân loại tuyến tính có score f(x)=w·x+b; dấu của score so với một ngưỡng cho dự đoán. Ý tưởng margin khuyến khích điểm nằm đúng phía và cách siêu phẳng quyết định một khoảng nhất định. Soft margin dùng hàm phạt cho các trường hợp vi phạm, còn regularization kiểm soát độ lớn trọng số. LinearSVC trong pipeline dùng squared hinge loss, có thể mô tả khái quát bởi ½||w||² + CΣ max(0,1−yᵢf(xᵢ))²; công thức được viết gọn, chi tiết solver, intercept và quy ước tối ưu phụ thuộc implementation [3].

Vì các chiều như độ dài, số dấu và entropy có thang khác nhau, StandardScaler ước lượng trung bình/độ lệch trên train nguồn, rồi áp cùng phép biến đổi cho validation. Fit scaler trên toàn bộ A/B trước khi split sẽ đưa thông tin của tập sau vào quá trình học. Giá trị margin không tự là xác suất; hệ số phụ thuộc thang đo và feature tương quan nên không nên diễn giải từng hệ số như tác động độc lập. Trong nghiên cứu, ngưỡng được chọn trên source-validation, vì vậy ngưỡng của RF và LinearSVC không so sánh trực tiếp về độ lớn.

### 2.11. Character n-gram, TF–IDF và CNN: khái niệm và phạm vi

Character n-gram cắt chuỗi thành các đoạn liên tiếp có n ký tự, giúp mô tả cục bộ các mẫu viết mà không cần truy cập website. Binary n-gram ghi sự xuất hiện; TF–IDF tăng trọng số tương đối cho đơn vị phổ biến trong một chuỗi nhưng ít xuất hiện hơn trong tập huấn luyện. Vocabulary, ngưỡng tần suất và IDF phải được fit theo train của từng fold để tránh rò rỉ; feature có thể ghi nhớ tên miền hoặc cách ghi của nguồn, nên hiệu quả source cao không bảo đảm transfer. Nhánh common/unique vocabulary từng dùng văn bản train không nhãn từ cả A/B là một thiết lập adaptation không nhãn, không phải source-only.

Mạng tích chập ký tự ánh xạ ký tự thành embedding, áp dụng bộ lọc 1D trên các cửa sổ rồi gom đặc trưng để phân loại. Đệm, mask, ký tự ngoài từ vựng và chiều dài cắt là các lựa chọn kỹ thuật có thể ảnh hưởng đầu ra. Kết quả CNN trong chẩn đoán lịch sử chỉ chạy một epoch trên CPU, không tái lập trọn vẹn cấu hình Kaggle nhiều epoch; CNN và n-gram không được chạy lại trong vòng ablation thành phần V0/V2/H+S/H+P/H+Q. Không so sánh các con số như một thử nghiệm công bằng nếu điều kiện và ngân sách khác nhau [4].

### 2.12. Ma trận nhầm lẫn, ROC/PR và lựa chọn operating point

Ma trận nhầm lẫn phân biệt bốn loại kết quả thay vì gộp vào một tỷ lệ chung. FPR là xác suất dự đoán dương có điều kiện benign, recall là xác suất dự đoán dương có điều kiện phishing. Khi ngưỡng score giảm, cả TP và FP thường tăng; do điểm hòa và phân bố rời rạc, một tỷ lệ FPR chính xác có thể không đạt được với ngưỡng hữu hạn. Phép chọn trong code xét ranh giới score và giữ các điểm hòa cùng phía; nếu nguồn không đủ benign/groups hoặc không tìm được candidate phù hợp, fallback được ghi rõ và không bảo đảm FPR ≤1%.

ROC biểu diễn TPR theo FPR trên các ngưỡng và ROC-AUC đo khả năng xếp hạng tổng quát, còn đường precision–recall nhạy với tỷ lệ lớp dương. AP là tổng precision có trọng số theo bước tăng recall, không mặc định là diện tích hình thang PR-AUC [5]. Ở các hệ cảnh báo, vùng FPR nhỏ và số cảnh báo tuyệt đối có thể quan trọng hơn AUC toàn dải. Ngưỡng đạt 1% trên validation nguồn có thể vượt 1% ở đích vì phân phối score thay đổi. Sử dụng validation đích để tính đường cong oracle là mô tả có nhãn đích, không phải ngưỡng source-only.

### 2.13. Dịch chuyển dữ liệu và shortcut learning

Một benchmark có thể mang dấu vết của quy trình thu thập: nguồn benign ưu tiên homepage, còn nguồn phishing gồm URL path sâu; mô hình có thể khai thác dấu đó thay vì học đặc tính lừa đảo bền vững. Shortcut có thể hoạt động rất tốt trên dữ liệu cùng nguồn và thất bại khi điều kiện thay đổi [6]. Chênh lệch P(X|Y) theo nguồn quan sát trong EDA phù hợp giả thuyết này, nhưng EDA, impurity importance và subgroup là bằng chứng mô tả, không xác định nhân quả. Ablation có đối chứng chỉ cho biết thay đổi của một pipeline sau khi thay nhóm đặc trưng và huấn luyện lại; nó vẫn phụ thuộc seed, model, threshold và dữ liệu hiện có.

Cần tách source-only (không fit hay chọn theo dữ liệu đích), unsupervised adaptation (được dùng dữ liệu đích không nhãn theo protocol), target-calibrated (dùng validation đích có nhãn để đặt ngưỡng) và pooled supervised (dùng nhãn nhiều nguồn để học). Các chế độ thông tin không tương đương và không nên gộp thành một bảng zero-shot. Phân tích ở báo cáo dùng validation đích có nhãn để mô tả, trong khi A/B test đã xem trước khi thiết kế các vòng thăm dò; do đó chưa có bằng chứng xác nhận trên một môi trường hoàn toàn độc lập [7].

### 2.14. EDA, uncertainty và an toàn diễn giải

EDA phân biệt chất lượng file, số lượng theo lớp, độ dài, cấu trúc path/query/scheme, group domain và độ lệch giữa nguồn. Thống kê theo lớp cần kèm số dòng và số group; một domain chứa nhiều URL có thể chi phối kết quả tính theo dòng. Trung vị không thể khôi phục phân vị 95% hay histogram; tỷ lệ biên path và scheme không thể suy ra bảng chéo path×scheme. Jensen–Shannon divergence đo khác biệt giữa các phân phối rời rạc đã chọn, phụ thuộc bin và không phải p-value; nó chỉ là mô tả hậu nghiệm trong báo cáo này.

Bootstrap ghép cặp resample domain của cùng tập đích và tính hiệu metric giữa hai model trên mỗi mẫu, bảo toàn tính ghép cặp trong từng lần lặp. Khoảng percentile 95% với 200 mẫu có hai đuôi thô, phụ thuộc giả định group và không chứa bất định của việc huấn luyện/điều chỉnh mô hình, lựa chọn sau khi xem kết quả hoặc chiến dịch mới. Nhiều so sánh có thể tạo các khác biệt có vẻ đáng chú ý do ngẫu nhiên; không hiệu chỉnh multiple testing và không diễn giải khoảng dưới đây như xác nhận triển khai [8].
