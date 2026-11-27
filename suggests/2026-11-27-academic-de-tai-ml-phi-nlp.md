# Các hướng đề tài ML ngoài NLP, thị giác và NIDS

**Ngày khảo sát:** 27/11/2026. **Trạng thái:** đề xuất, chưa chọn đề tài, chưa tải dữ liệu, chưa chạy hoặc đo thời gian. Dựa trên context đã cung cấp: khác các đề tài mẫu nếu có thể, tối thiểu hai bộ dữ liệu tự tìm, nhóm ba người, mỗi người làm toàn bộ pipeline, có benchmark và phân tích lỗi. Không coi những đề tài dưới đây đã được giảng viên duyệt. Hạn 1–2 tuần/1 tháng và CPU/Kaggle là các kịch bản tham khảo chứ chưa phải điều kiện đã chốt.

**Phạm vi:** nghiên cứu ưu tiên ML cơ bản; không đề xuất xử lý văn bản tự nhiên hay mô hình thị giác máy tính. Các gợi ý trước đó về học sâu/ML mở rộng là yêu cầu đã nêu trong bối cảnh dự án cũ; cần xác nhận xem còn áp dụng sau khi đổi đề tài, không tự giả định chỉ ML cơ bản là đủ điều kiện chấm điểm. Nếu vẫn cần, bổ sung MLP nhỏ trên dữ liệu bảng hoặc mạng chuỗi trên event log; chưa cần kiến trúc phức tạp.

## Tóm tắt lựa chọn

| Hướng | Hai bộ và đích | ML cơ bản | Khả thi tương đối | Cảnh báo lớn |
|---|---|---|---|---|
| **Dự đoán bước tiếp theo trong quy trình hỗ trợ kỹ thuật** | Helpdesk và BPI 2013 Incidents; hoạt động tiếp theo | Decision Tree, Random Forest, Logistic đa lớp | Cao–trung bình | Tạo đặc trưng tiền tố và chia theo case; nội dung mỗi bước là mã sự kiện, không dùng văn bản ticket. |
| **Chẩn đoán lỗi thiết bị** | AI4I 2020, APS Failure; mỗi bộ có định nghĩa lỗi riêng | Logistic, RF, SVM | Cao–trung bình | AI4I mô phỏng, APS negative là lỗi khác chứ không phải xe khỏe. Gần đề tài cảm biến IoT trong danh sách mẫu, hỏi GV. |
| **Dự đoán sản phẩm lỗi trong sản xuất** | SECOM, Bosch Production Line | Logistic, RF | Trung bình | Bosch rất lớn, SECOM ít mẫu lỗi; quá trình sản xuất có dữ liệu đo nên có thể bị xem gần cảm biến IoT. |
| **Phân loại mã độc từ đặc trưng tĩnh** | EMBER 2018, BODMAS | Logistic, RF, LightGBM | Trung bình–thấp | Dataset lớn, quản lý an toàn; vẫn thuộc an ninh mạng, có thể không đủ khác hướng cũ theo mong muốn. |
| **Dự đoán chất lượng rượu vang** | Wine Quality đỏ và trắng | Linear/Ridge, KNN, RF, SVR | Cao về kỹ thuật, **đủ hai bộ: chưa chắc** | Hai bảng cùng dự án/địa bàn, chỉ là hai tập liên quan; phải hỏi GV có tính là hai bộ không. |

Xếp hạng là **phán đoán có điều kiện**, không phải kết quả thực nghiệm, không cam kết hai tập luôn độc lập hoặc được GV chấp thuận. Hướng quy trình hỗ trợ kỹ thuật là lựa chọn nên khảo sát trước nếu mục tiêu là tránh hẳn đề tài mẫu và tập trung ML; hướng lỗi thiết bị có bảng rõ ràng hơn nhưng gần mẫu “phân tích cảm biến IoT”.

## 1. Dự đoán bước tiếp theo của quy trình xử lý yêu cầu

**Đề tài đề xuất:** “So sánh các mô hình học máy dự đoán bước xử lý tiếp theo trong quy trình hỗ trợ kỹ thuật.” Một *case* là một yêu cầu hỗ trợ, gồm chuỗi sự kiện. Từ các bước đã xảy ra, dự đoán **mã bước tiếp theo**. Đây là phân loại đa lớp từ dữ liệu sự kiện có cấu trúc, không đọc nội dung tự do và không phải NIDS.

**Hai nguồn.** [BPI Challenge 2013 Incidents](https://data.4tu.nl/articles/dataset/BPI_Challenge_2013_incidents/12693914/1) là log quản lý sự cố IT; [Helpdesk event log](https://data.4tu.nl/articles/dataset/12675977) thuộc quy trình ticket của một công ty phần mềm. [Nghiên cứu benchmark](https://arxiv.org/pdf/2009.13251) trình bày cả Helpdesk và BPI 2013 Incidents; Helpdesk có khoảng 4.580 case/21.348 event và BPI Incidents khoảng 7.554 case/65.533 event theo phiên bản xử lý của nghiên cứu. Các bài dùng cách lọc/lifecycle khác nhau cho Helpdesk, nên số case/event phải đếm lại từ file đã chọn; chưa thử tải/kiểm license trong môi trường chạy.

**Đã công bố.** [Rama-Maneiro và cộng sự, tổng quan/benchmark](https://arxiv.org/pdf/2009.13251) khảo sát dự đoán hoạt động tiếp theo trên nhiều event logs, nêu các phương pháp thống kê và học sâu; [Evermann và cộng sự](https://arxiv.org/pdf/1612.04600) dùng RNN cho BPI 2013 và các log khác. Đây là ví dụ đã công bố; Logistic/Random Forest trên đặc trưng tiền tố bên dưới là **đề xuất cho nhóm**, không gán chúng cho từng bài khi chưa kiểm lại.

**Pipeline đề xuất.** Mỗi case xếp sự kiện theo timestamp với quy tắc xử lý đồng thời; mỗi tiền tố đầu vào chỉ gồm bước đã xảy ra, đích là bước kế tiếp hoặc kết thúc theo quy ước đã chốt. Vector hóa bằng one-hot bước cuối, số lần từng loại bước xuất hiện, độ dài tiền tố và thời gian đã trôi qua nếu có tại thời điểm dự đoán. So sánh baseline dự đoán bước phổ biến theo bước cuối, Logistic đa lớp, cây quyết định, Random Forest; dùng validation để chọn tham số. Đo accuracy, macro-F1, F1/support từng bước, confusion matrix và lỗi với bước hiếm hoặc case dài.

**Rủi ro:** chia theo case **trước khi sinh prefix** để tiền tố của cùng case không rơi vào cả train/test; nếu dùng time split, ghi quy tắc cho case giao nhau theo mốc thời gian và bảo đảm không dùng sự kiện xảy ra sau thời điểm dự đoán. Không dùng thời gian kết thúc, tổng số bước hay trạng thái cuối của case như feature tương lai. Từ các log khác doanh nghiệp/hoạt động, báo cáo từng bộ, không tự ghép nhãn hay coi điểm khác dataset là so mô hình. Phân tích rare classes trong train và support test; xử lý nhãn chưa thấy được quy định trước.

## 2. Chẩn đoán lỗi thiết bị: AI4I và Scania APS

**Đề tài đề xuất:** “So sánh các mô hình ML cơ bản cho chẩn đoán trạng thái lỗi thiết bị từ dữ liệu vận hành.” Dùng dữ liệu bảng, không cần xây thiết bị IoT. Tuy nhiên dữ liệu có nguồn từ đo đạc/vận hành nên **có thể bị xem là tương tự đề tài mẫu về cảm biến IoT**; chỉ chọn nếu nhóm/giảng viên đồng ý sự khác biệt.

**Nguồn 1 — [AI4I 2020, UCI](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset):** 10.000 bản ghi **tổng hợp**, gồm nhiệt độ, tốc độ, mô-men, độ mòn dụng cụ và nhãn failure; các loại lỗi được xây dựng bằng các quy tắc sinh, có thành phần ngẫu nhiên. Đây là dữ liệu mô phỏng, không phải dữ liệu quan sát từ nhà máy. Các cột chỉ thị loại failure không được cho vào X nếu target là machine failure; xem lại những điểm không nhất quán nhãn theo phiên bản thực tải.

**Nguồn 2 — [APS Failure at Scania Trucks, UCI](https://archive.ics.uci.edu/dataset/421/aps+failure+at+scania+trucks):** 60.000 train, 16.000 test theo trang nguồn; train 1.000 positive. **Positive** là lỗi linh kiện thuộc APS; **negative** là xe có các lỗi không liên quan APS, không phải tập xe khỏe. Đặc trưng được ẩn danh, có thiếu giá trị, gồm các chỉ số/bins. Bài toán là phân biệt các lỗi APS và không-APS trong tập được chọn; không được mô tả như phân loại lỗi/bình thường nói chung. IDA2016Challenge và APS Failure là các bản liên quan tới cùng nguồn Scania, không lấy hai bản này làm hai nguồn độc lập ([UCI](https://archive.ics.uci.edu/ml/datasets/IDA2016Challenge)).

**Phương án công bố.** UCI dẫn bài giới thiệu AI4I của Matzka, *Explainable Artificial Intelligence for Predictive Maintenance Applications* (2020), mô tả bộ và bối cảnh giải thích. [Nghiên cứu về Scania APS](https://doi.org/10.3390/electronics14244957) thảo luận mất cân bằng và cost-sensitive evaluation. Các hướng Logistic, Random Forest, class weights và chọn ngưỡng ở đây là kế hoạch thực nghiệm cho nhóm, không phải hứa tái lập số liệu của bài.

**Pipeline và tiêu chí:** baseline lớp đa số; Logistic + scaling sau imputation, Decision Tree, Random Forest; có thể thử Linear SVM nếu RAM cho phép. Chỉ fit imputer/scaler/selection và resampling trên train từng fold; giữ test APS chính thức, tách validation từ train. Chọn threshold trên validation; báo precision, recall, F1 lỗi, average precision, confusion matrix. Với APS có thể báo chi phí tham khảo **10 × FP + 500 × FN** theo [định nghĩa UCI](https://archive.ics.uci.edu/dataset/421/aps+failure+at+scania+trucks), không mặc định con số này là chi phí nhà máy thật. Dự báo sớm trước lỗi cần timestamp, nhãn và feature thực sự có trước lỗi; hai bộ ở đây không đủ bằng chứng để bảo đảm *early warning*.

## 3. Dự đoán sản phẩm lỗi theo dữ liệu sản xuất

**Đề tài đề xuất:** “So sánh ML và xử lý dữ liệu thiếu trong kiểm soát chất lượng sản xuất.” Bài toán binary pass/fail của hai quy trình khác nhau, không phải phân tích ảnh. Tuy vậy dữ liệu có nguồn đo/sensor, khả năng trùng phạm vi đề tài mẫu IoT cần kiểm tra.

**Nguồn 1 — [SECOM, UCI](https://archive.ics.uci.edu/dataset/179/secom):** 1.567 mẫu, 591 đặc trưng, 104 fail theo trang nguồn, nhiều biến và thiếu dữ liệu. Nhãn hiếm dẫn đến test nhỏ, độ bất định cao; timestamp có thể dùng khảo sát chia theo thời gian nhưng không tự giả định split là độc lập hoặc khẳng định dự đoán trước lỗi.

**Nguồn 2 — [Bosch Production Line Performance](https://www.kaggle.com/competitions/bosch-production-line-performance):** dữ liệu sản xuất quy mô lớn có nhãn lỗi; [Park & Baek, 2026](https://www.mdpi.com/2075-1702/14/7/716) đã nghiên cứu Bosch và thí nghiệm bổ sung trên SECOM. Bài so sánh Logistic, Random Forest và LightGBM, missingness indicators và ngưỡng chọn bằng validation. Bosch cần Kaggle/điều khoản cuộc thi; dữ liệu lớn, không đảm bảo đủ RAM hay tải thành công. Competition test có thể không công bố nhãn, nên lấy test cuối từ **training có nhãn** trước khi tuning, không giả định nhãn hidden có sẵn.

**Thiết kế đề xuất.** Mô hình đa số, Logistic có trọng số lớp và Random Forest; mỗi tập fit imputer, lọc cột thiếu, feature selection bên trong train/fold, so sánh có/không missing indicator, đánh giá average precision, recall lỗi, precision, F1 và support. Với Bosch, pilot nhỏ và đọc cột theo chunk; nếu cần lấy mẫu huấn luyện, quyết định seed/tiêu chí từ đầu và giữ đánh giá có phân bố đại diện cho phạm vi đã xác định. Không so precision từ test được cân bằng nhân tạo như thực tế. Chỉ kết luận ở mức dataset và đặc trưng quan sát được, không mặc định đã xác định nguyên nhân lỗi.

## 4. Phân loại mã độc từ đặc trưng tĩnh

**Đề tài đề xuất:** “Benchmark mô hình ML cơ bản phát hiện tệp Windows có đặc trưng giống mã độc.” Đây **không phải phát hiện xâm nhập mạng**: đầu vào là đặc trưng của file PE, không phải network flow. Nhưng vì vẫn là an ninh mạng, chỉ nên đưa vào shortlist nếu người dùng muốn giữ lĩnh vực này.

**Hai nguồn.** [EMBER](https://github.com/elastic/ember) có các đặc trưng đã trích xuất và [bài Anderson & Roth](https://arxiv.org/abs/1804.04637) mô tả bản gốc gồm nhãn malicious/benign và unlabeled; cần xác định đúng bản 2018 và chỉ dùng nhãn hợp lệ cho supervised. [BODMAS](https://github.com/whyisyoung/BODMAS) mô tả 57.293 mẫu malware, 77.142 benign, vector đã trích xuất và metadata. Các bản release và số chiều cần đối chiếu schema/version. BODMAS có timestamp nhưng theo [paper](https://conferences.computer.org/sp/pdfs/spw/2021/893400a078.pdf), benign có thể có thời gian thu thập khác, không mô tả đơn giản cả hai lớp đều mới trong 2019–2020. Kiểm hash trùng, feature extractor và định nghĩa timestamp trước so sánh thời gian hay cross-dataset.

**Phương án công bố.** EMBER dùng LightGBM với đặc trưng tĩnh và so với MalConv; BODMAS khảo sát mô hình theo thời gian. Từ đó đề xuất Logistic, RF và LightGBM trên vector, cùng test cố định trong từng bộ; chọn ngưỡng trên validation, báo precision/recall, PR-AUC, FPR, ROC-AUC và thời gian, tránh diễn giải malware prevalence thực tế từ tỷ lệ dataset. Chỉ dùng feature vectors, **không tải/chạy file malware**; kiểm nguồn, quyền và lưu trữ an toàn. Với dataset lớn chỉ dùng mẫu train được quy định trước, test nguyên vẹn nếu đủ tài nguyên; không hứa chạy được đầy đủ trên CPU thấp.

## 5. Dự đoán điểm chất lượng rượu từ chỉ số hóa lý — dễ nhưng cần xác nhận hai bộ

[UCI Wine Quality](https://archive.ics.uci.edu/dataset/186/wine+quality) phân phối hai bảng `red` 1.599 và `white` 4.898 mẫu, cùng 11 chỉ số hóa lý và điểm chất lượng do đánh giá cảm quan. Hai bảng xuất phát từ **cùng dự án và vùng Vinho Verde**, không tự xem là hai nguồn độc lập; cần GV xác nhận hai dataset con có thỏa yêu cầu tối thiểu hai bộ hay không. Nếu yêu cầu hai bộ độc lập, **chưa có nguồn thứ hai đáp ứng chắc chắn**, không đề xuất chủ đề này như đã thỏa điều kiện. Không nhầm với UCI Wine 178 mẫu vì bộ đó dự đoán giống/nơi sản xuất, không phải chất lượng.

[Cortez và cộng sự 2009](https://doi.org/10.1016/j.dss.2009.05.016) nghiên cứu các phương pháp hồi quy trên dữ liệu này; [UCI ghi mô hình SVM được áp dụng](https://archive.ics.uci.edu/dataset/186/wine+quality). So sánh mean baseline, Linear/Ridge, KNN regression và Random Forest regression trên từng bảng, đánh giá MAE/RMSE và sai số theo vùng điểm, hoặc quy đổi thành phân lớp theo ngưỡng **được định trước** nếu có lý do. Kiểm mẫu trùng và giữ mẫu liên quan cùng split nếu có metadata, tránh suy hệ số là quan hệ nhân quả. Điểm đánh giá cảm quan là chủ quan; đề tài có thể khá phổ biến nên cần câu hỏi nghiên cứu rõ, ví dụ độ ổn định sai số theo mức chất lượng và loại rượu.

## Quy trình chung: dữ liệu, đánh giá, nhân lực

- **Tối thiểu hai bộ**: tự lấy từ nguồn hợp lệ, kiểm quyền, version, số mẫu/nhãn và tính phụ thuộc. Các chủ đề trên đa số có hai dataset khác tên và khác nguồn; chưa kiểm từng bản thực tế nên chưa khẳng định không có record trùng. Không dồn hai bộ khác nhãn vào một bảng kết quả như thể cùng test.
- **Protocol:** tách train/validation/test trước; fit imputer, scaler, feature selection và resampling trong train/fold; chọn threshold và hyperparameter chỉ theo validation. Với event logs chia theo case hoặc thời gian trước khi tạo tiền tố; dữ liệu temporal không đưa tương lai vào input. Dataset không có test gán nhãn phải dành phần test từ tập train sẵn nhãn và nói rõ.
- **Benchmark trong mỗi bộ:** baseline lớp đa số/giá trị trung bình, 2–3 mô hình học phần trên cùng split và input. Báo bảng precision/recall/F1, macro-F1 và support, confusion matrix; regression báo MAE/RMSE; khi mất cân bằng báo average precision, recall lớp hiếm, số FP/FN. Thêm chi phí theo giả định rõ nếu hợp lý. Không kết luận mô hình A tốt hơn B từ hai bộ khác nhau; không coi điểm công bố của người khác là kết quả dự án.
- **Ba người, mỗi người làm trọn pipeline:** ví dụ người A dataset 1, người B dataset 2, người C chạy lại một dataset với câu hỏi xử lý thiếu/mất cân bằng hoặc split theo nhóm/thời gian. Mỗi người từ kiểm dữ liệu, EDA, train, đánh giá, phân tích lỗi đến bàn giao; tối thiểu một baseline chung trên mỗi bộ để so sánh trong bộ. Ví dụ này chưa phải phân công đã được duyệt.
- **Tài nguyên:** dữ liệu Wine/AI4I nhỏ; SECOM nhỏ theo số dòng nhưng nhiều đặc trưng; APS vừa phải; Bosch/EMBER có thể nặng và process logs cần biến đổi prefix. Đây là đánh giá tương đối, chưa benchmark CPU/RAM. Chạy pilot có ghi thời gian, RAM, version và mẫu được chọn trước; không cam kết GPU Kaggle hoặc tốc độ.
- **Mở rộng và học sâu:** Random Forest, Logistic, SVM, KNN đã được đề cập trong tài liệu học phần; XGBoost/LightGBM/CatBoost cũng đã được nêu trong assignment và không chắc được tính là ngoài học phần. Có thể khảo sát calibration, cost-sensitive learning, kiểm tra độ bền hoặc MLP nhỏ — cần xác nhận tiêu chí giảng viên. Nếu học sâu vẫn là yêu cầu, MLP/sequence model là phần bổ sung sau baseline, không bắt cả nhóm chạy mọi model.

## Nguồn và giới hạn tra cứu

Đường dẫn nêu tại từng mục ưu tiên UCI, 4TU, tác giả công bố hoặc trang nhà xuất bản, truy cập thông qua công cụ tra cứu ngày 27/11/2026. Nhận định về kích thước/nhãn chủ yếu dựa trên tài liệu của bên công bố; khả năng download, quota, license, trùng lặp và thời gian chạy cần tự kiểm tại thời điểm thực hiện. Không có thí nghiệm hoặc dữ liệu mới nào được tải trong phiên này.
