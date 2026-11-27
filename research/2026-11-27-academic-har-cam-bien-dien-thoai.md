# Nghiên cứu: nhận biết hoạt động từ cảm biến điện thoại

**Ngày nghiên cứu:** 27/11/2026. **Bối cảnh:** đồ án cuối kỳ, nhóm ba người; không xử lý ảnh; ưu tiên ít nhất ba tập dữ liệu dễ tiếp cận, mô hình ML cổ điển và học sâu. **Câu hỏi trọng tâm:** học máy có khả thi cho bài toán này không?

**Phương pháp và giới hạn:** tìm, đọc và đối chiếu trang của đơn vị phát hành dữ liệu, bài báo và kho mã công khai. Kết luận dưới đây là tổng hợp tài liệu, không phải kết quả thí nghiệm của nhóm. Chưa tải bộ dữ liệu, xác nhận toàn vẹn file, chạy mã, huấn luyện, kiểm thử điện thoại hay đo chi phí thực tế. Ngày truy cập các nguồn: 27/11/2026.

## 1. Kết luận điều hành

**Có, học máy khả thi và có bằng chứng thực nghiệm cho đồ án**, nếu phạm vi là phân loại một số hoạt động vận động đã định nghĩa từ gia tốc điện thoại, với nhãn đáng tin và điều kiện mang máy tương đối rõ ràng. Bài toán là **phân loại chuỗi thời gian đa lớp**, không phải xử lý hình ảnh. Có thể làm baseline ML bằng Random Forest, SVM hoặc Logistic Regression trên đặc trưng, rồi so sánh với CNN 1D hoặc LSTM trên chuỗi.

**Không suy ra:** điện thoại luôn biết con người đang làm gì, đo chính xác toàn bộ hành vi cả ngày, phát hiện té ngã, hay có thể giám sát y tế đáng tin. Ba bộ đề xuất thu trong điều kiện có kiểm soát; số người hạn chế, tư thế đặt máy khác nhau, thiếu hoạt động ngoài nhãn. Chia theo người và phân tích khi đổi dataset cần được coi trọng hơn việc đạt một con số accuracy cao.

**Khuyến nghị chọn đề tài:** *Nhận biết một số hoạt động vận động cơ bản từ cảm biến điện thoại: so sánh học máy truyền thống và học sâu, đánh giá tổng quát hóa theo người*. Có thể bổ sung thử nghiệm khác dataset nếu thời gian cho phép. Mức khó ước tính **3,5/5**, với ba bộ dữ liệu, một baseline cổ điển và một CNN 1D; **không phải thời gian hoặc điểm đã đo**.

## 2. Ứng dụng, đầu vào và giới hạn

- **Người dùng:** người muốn xem lại mức vận động của chính mình; demo dự kiến chỉ hỗ trợ trong một phiên mà người dùng chủ động mang điện thoại và biết điều kiện đo.
- **Quyết định:** tham khảo lịch sử hoạt động ước tính để tự quyết định nghỉ hoặc đi lại; kết quả chỉ gợi ý, người dùng có thể xác nhận/sửa. Không đưa cảnh báo y khoa hay quyết định tự động ảnh hưởng sức khỏe.
- **Input:** chuỗi gia tốc ba trục, tùy chọn tốc độ quay ba trục, lấy mẫu theo thời gian; metadata dataset/session/người cần để tách dữ liệu, **không** dùng subject ID làm đặc trưng dự đoán.
- **Output:** nhãn của mỗi cửa sổ, chẳng hạn *đi bộ, ngồi, đứng, cầu thang*; có thể xem phân phối dự đoán và thông tin chất lượng để kiểm tra. Một ngưỡng xác suất thấp chỉ là heuristic chưa chứng minh phát hiện hoạt động lạ; cần test riêng trước khi gọi là bộ nhận diện unknown.
- **Ranh giới:** khi không mang máy, đang đi xe, đổi tư thế máy, trong lúc chuyển hoạt động, thiếu cảm biến hoặc ngoài tập nhãn, hệ thống có thể sai. Nhắc ngồi lâu từ một dự đoán đơn lẻ sẽ không đáng tin. Tổng thời lượng bị ảnh hưởng bởi overlap, cửa sổ không chắc chắn, và khoảng không có máy, nên không cộng trực tiếp số cửa sổ chồng lấn để kết luận thời gian.

Android mô tả accelerometer có trọng lực, đơn vị m/s², gyroscope rad/s; không phải thiết bị nào cũng có gyro. Điện thoại đo chuyển động của **máy**, không trực tiếp đo hành động của người. [Tài liệu Android](https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion). Một nghiên cứu khác đã mô tả ứng dụng Android HAR, nhưng đó là bằng chứng tồn tại giải pháp, không phải kiểm chứng app của nhóm hay đảm bảo cho người cao tuổi Việt Nam. [Voicu và cộng sự, 2019](https://www.mdpi.com/1424-8220/19/3/458).

## 3. Bằng chứng: có thật sự dùng ML được không?

| Nguồn | Thiết kế và kết quả liên quan | Cách hiểu đúng |
|---|---|---|
| [Trabelsi, Françoise, Bellik (2022), MOCO](https://doi.org/10.1145/3537972.3537996); [bản thảo toàn văn](https://hal.science/hal-03711295v1/document) | So Random Forest trên đặc trưng với CNN1D, LSTM và các phương pháp khác; tác giả nói chia 70/30 theo **người**. Bảng riêng từng bộ, toàn bộ nhãn: RF **86,00%** UCI HAR, **91,52%** MotionSense, **38,52%** WISDM phone; CNN1D tương ứng 92,2%, 82,6%, 29,8%. | Bằng chứng cụ thể rằng ML cổ điển hoạt động, không đảm bảo luôn thắng deep learning. Số người, nhãn và thu thập khác nhau; 18 lớp WISDM khác 6 lớp MotionSense. Không đối chiếu từng con số như thí nghiệm kiểm soát. |
| [Turdalyuly và cộng sự (2026)](https://www.mdpi.com/2413-4155/8/11/375) | Năm bộ, bốn lớp chung, gia tốc 3 trục, 5 fold tách theo người; có đánh giá chuyển dataset. CNN1D Macro-F1 trung bình **0,7232** trong benchmark từng bộ; **0,5533** trong thử nghiệm để một dataset ra ngoài theo giao thức riêng. | Minh họa chuyển miền khó hơn, không chứng minh mọi bộ đều giảm hay áp mục tiêu cho nhóm. Một số bộ là wearable, không phải điện thoại. Điểm trung bình tính theo bộ; khác thiết kế với bài 2022. |
| [Tổng quan npj Digital Medicine (2021)](https://www.nature.com/articles/s41746-021-00514-4) | Tổng hợp 108 bài về HAR điện thoại, đề cập hạn chế về khác biệt người dùng, vị trí/hướng, sự đa dạng dữ liệu. | Độ tin cậy cao về bối cảnh và rủi ro, không xác nhận mức chính xác trong thực tế của mô hình cụ thể. |
| [Voicu và cộng sự (2019)](https://doi.org/10.3390/s19030458) | Tác giả mô tả hệ thống nhận biết sáu hoạt động bằng cảm biến smartphone và ứng dụng Android, thử trên dữ liệu nội bộ và bộ ngoài. | Cho thấy ý tưởng ứng dụng khả thi về nguyên tắc; cần kiểm chứng lại tương thích cảm biến, đối tượng và điều kiện thực tế. |

Độ tin cậy **cao** cho kết luận tồn tại bài toán, nhãn và mô hình khả thi trong điều kiện công bố; **trung bình** cho khả năng hoàn thành đồ án theo kế hoạch; **thấp/chưa có bằng chứng trực tiếp** cho chất lượng trên điện thoại của nhóm, người dùng mới ở Việt Nam và theo dõi cả ngày. Không so sánh accuracy bài 2022 với Macro-F1 bài 2026 như cùng một chỉ số/giao thức.

## 4. Ba dataset đề xuất

| Dataset | Người, cảm biến và nhãn | Cách tiếp cận / quy mô | Điều cần lưu ý |
|---|---|---|---|
| [UCI HAR](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones) | 30 người, Galaxy S II gắn eo, accel + gyro 50 Hz; đi, lên/xuống cầu thang, ngồi, đứng, nằm. | ZIP 58,2 MB theo UCI; 10.299 cửa sổ 2,56 giây, chồng lấn 50%; kèm 561 đặc trưng, nhãn và subject ID. Train/test gốc tách theo người. | Không gọi window inertial signals là dòng thô liên tục: chúng đã lọc/cắt cửa sổ. Nên dùng split gốc, chia tiếp train theo người để validation. HAPT là bản cập nhật liên quan, không tính như một dataset thu thập độc lập. |
| [MotionSense](https://github.com/mmalekzadeh/motion-sense) | 24 người, iPhone 6s túi trước, 50 Hz; xuống/lên cầu thang, đi, chạy chậm, ngồi, đứng, 15 trial. | Trang [data của tác giả](https://github.com/mmalekzadeh/motion-sense/tree/master/data) có ZIP; GitHub API ghi `A_DeviceMotion_data.zip` 73.696.396 byte, accel 20.665.167 byte, gyro 20.681.440 byte. | Một môi trường và điện thoại, chưa phản ánh mọi thực tế. DeviceMotion có tín hiệu Core Motion đã xử lý như userAcceleration/gravity: kiểm định nghĩa và đơn vị, không đồng nhất máy móc với total acceleration UCI. Repository có MIT cho mã, cần kiểm tra quyền/điều kiện dữ liệu riêng trước khi chia sẻ. |
| [WISDM 2019, UCI 507](https://archive.ics.uci.edu/dataset/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset) | 51 người, điện thoại trong túi và đồng hồ, accel + gyro 20 Hz; 18 hoạt động. | ZIP 295,4 MB theo UCI, dữ liệu từng người, thiết bị, cảm biến. Dùng **phone/accelerometer** trước, bỏ watch. | Mã nhãn cần đọc `activity_key.txt`; dữ liệu tách tệp giữa các sensor, tần số thực và timestamps có thể không đều. Không nhập nhầm WISDM v1.1 sáu lớp. Các hoạt động tay như đánh răng không chắc quan sát được qua điện thoại trong túi. |

UCI ghi CC BY 4.0 cho UCI HAR và WISDM 2019; ghi nguồn và kiểm tra tài liệu đi kèm từng bản tải trước phân phối, nhất là nếu điều kiện bản cũ khác trang hiện hành. Các tệp đã thấy trong metadata/trang phát hành, **chưa kiểm tải hoặc đọc trực tiếp**. Không đưa data thô vào Git; lưu đường dẫn, phiên bản, checksum sau tải. Không dùng PAMAP2 làm bộ smartphone: [PAMAP2](https://archive.ics.uci.edu/dataset/231/pamap2+physical+activity+monitoring) là IMU đeo cổ tay/ngực/cổ chân và cảm biến nhịp tim.

### Nhãn chung đề xuất

Thực nghiệm từng dataset có thể giữ toàn bộ nhãn gốc; nếu làm nghiên cứu *chuyển giữa ba dataset*, đề xuất 4 lớp chung: **đi bộ, ngồi, đứng, cầu thang**. UCI và MotionSense gộp lên/xuống cầu thang, WISDM A = walking, C = stairs, D = sitting, E = standing theo [bài 2026](https://www.mdpi.com/2413-4155/8/11/375). Xác nhận lại `activity_key.txt` và mọi ánh xạ khi tải. Lọc các lớp còn lại trước tính metric bốn lớp; đây là **closed-set**, không đo hiệu năng khi ngoài bốn lớp xuất hiện. Phải báo rõ dữ liệu bị loại và số người/cửa sổ theo lớp.

## 5. Đề xuất pipeline thí nghiệm — chưa thực hiện

### 5.1 Mức tối thiểu

1. Bắt đầu UCI HAR với split người gốc; chia nhóm người của train thành train/validation; giữ nguyên test đến lần đánh giá cuối. Hai bộ khác chia subject train/validation/test cố định; nếu số người nhỏ, dùng GroupKFold trên train để lựa chọn, giữ test riêng. Kiểm tra ID không giao nhau và số người/lớp ở mỗi partition.
2. UCI có sẵn đặc trưng 561 chiều: baseline **majority class**, Logistic Regression hoặc SVM với chuẩn hóa fitted trên train, Random Forest. Với hai bộ khác lấy thống kê cửa sổ có ý nghĩa như mean, standard deviation, RMS, phổ/tần số; chuẩn hóa/tuyển chọn đặc trưng chỉ fit trên train. So sánh trên cùng test và cùng nhãn.
3. **CNN 1D** là phương án học sâu chính: nhận các chuỗi cảm biến theo thời gian, softmax đa lớp. UCI dùng các kênh cửa sổ inertial đã tiền xử lý, không gọi là raw liên tục. Chọn checkpoint theo validation; LSTM/CNN-LSTM chỉ bổ sung khi có thời gian. Sử dụng cùng split, không ép input RF và CNN phải giống biểu diễn nhưng phải công bố sự khác biệt.
4. Giữ sampling rate, chiều dài/stride cửa sổ, lọc, số kênh, nguồn gốc và mapping từng bộ rõ ràng. Split người **trước** phân cửa sổ khi làm từ chuỗi. Với UCI đã cắt sẵn, subject ID giúp tách window theo người; không ngẫu nhiên chia window chồng lấn. Không cho phép một phiên hoặc cửa sổ chồng lấn xuất hiện chéo partition.
5. Báo Macro-F1 làm chính; thêm accuracy, F1 từng lớp, confusion matrix, support, kết quả theo người, thời gian chạy và phần cứng khi đo. Không chọn mô hình bằng test; chạy nhiều fold/seed nếu đủ thời gian, báo độ biến thiên theo người/fold thay vì coi hàng nghìn cửa sổ là các cá thể độc lập.

**Quan trọng:** đưa scaler, imputation, chọn đặc trưng, cân bằng lớp, augmentation, siêu tham số và early stopping vào training/validation thích hợp. Chỉ các transform ước lượng từ train mới áp cho validation/test. Không dùng nhãn thật của test để chọn lọc vùng dữ liệu cho một demo thực địa; nhãn chỉ dùng đánh giá offline theo giao thức đã công bố.

### 5.2 Mức mở rộng cross-dataset

Sau baseline từng bộ, chọn một thí nghiệm có kiểm soát: huấn luyện trên **MotionSense**, dùng một số người MotionSense khác làm validation, chỉ sau đó đánh giá **WISDM phone** như tập đích chưa dùng để chọn mô hình. Giữ bộ đích và lớp còn lại cố định từ trước; nói rõ kết quả chỉ là closed-set trên lớp chung, và không giả định các cohort độc lập về danh tính tuyệt đối nếu nguồn không chứng minh. Đảo chiều chỉ khi còn thời gian. Trong tập mục tiêu có người và thiết bị khác, không diễn giải thay đổi là tác động riêng của vị trí hay phần cứng.

Dùng **ba trục acceleration tương đương** là phương án giảm công ghép kênh; đối chiếu total vs user acceleration, gravity, frame trục, g vs m/s², thời gian, chất lượng, anti-alias khi hạ tần. Chỉ chuyển sang 30 Hz, 4 giây, 75% overlap nếu kiểm chứng được ý nghĩa tín hiệu và resampling. Nội suy từ 20 lên 30 Hz không tạo thông tin mới. Chia trên từng người/recording, không cửa sổ băng qua khoảng trống, ranh giới hoạt động hoặc session. Đối với UCI, 2,56 giây không đủ cho cửa sổ 4 giây nếu xử lý độc lập; không nối tùy tiện. Tác giả benchmark [công bố mã dựng lại](https://github.com/Turdalyuly/cross-dataset-har-benchmark/tree/main/preprocessing) từ các cửa sổ chồng lấn, nhưng cần tự xác minh tính liên tục và ranh giới; nếu chưa làm được, loại UCI khỏi transfer 4 giây hoặc thử khung khác và trình bày rõ giao thức. Các phép chuẩn hóa thống kê phải fit trên nguồn train; không nhìn nhãn target test để tune.

### 5.3 Phân tích lỗi và ứng dụng

Chọn nhầm lẫn ngồi/đứng và đi/cầu thang từ ma trận; xem support, thời gian tín hiệu, lỗi theo người, tần số hay vị trí có metadata, kiểm các cửa sổ chuyển hoạt động nếu được gắn nhãn. Nêu nguyên nhân là giả thuyết, không khẳng định khi dataset thiếu thông tin. Nếu thu demo riêng: tự nguyện đồng ý, không ghi nhận dữ liệu nhạy cảm không cần thiết; có nhãn độc lập và người/điện thoại chưa huấn luyện; quy định khi đặt máy xuống và hoạt động lạ. Dữ liệu cảm biến có thể phục vụ nhận dạng cá nhân, cần giới hạn lưu trữ/chia sẻ.

## 6. Tái lập, tính mới và khả năng làm trên máy

- **Bài gốc phù hợp làm điểm tựa:** Trabelsi 2022 có RF, CNN1D, LSTM và chính ba bộ đề xuất; có thể tái hiện **một phần** RF/CNN1D trên UCI và MotionSense với protocol của họ sau khi đối chiếu chi tiết, không tự nhận tái lập chính xác nếu đổi split, preprocessing hoặc thông số. CWT-CNN2D của bài chuyển tín hiệu thành biểu diễn 2D và xử lý kiểu ảnh: không bắt buộc cho đề tài không dùng ảnh; chọn CNN1D để tránh phần này. Chưa xác nhận mã chính thức của bài này.
- **Kho tham khảo:** [benchmark 2026 v1.0.0](https://github.com/Turdalyuly/cross-dataset-har-benchmark/releases/tag/v1.0.0) có preprocessing, splits, scripts và kết quả; tác giả chỉ xác nhận audit/feature replay phía tác giả, **chưa tái lập độc lập hoặc chạy huấn luyện lại toàn phần**. Training script mặc định dry-run, mô hình CNN1D có script, nhưng phải tự cài, có dữ liệu gốc; code bên thứ ba, checkpoint và dữ liệu không đi kèm. Repo ghi cần chọn license, nên kiểm tra quyền trước sao chép/sử dụng mã. Bài còn cảnh báo pretraining HART có thể đã thấy các họ dataset benchmark và đo tốc độ trên NVIDIA L40, không phải smartphone.
- **Phương án khác bài:** dùng RF + Logistic Regression/SVM so với CNN1D, ba bộ độc lập về dự án thu thập, tăng trọng tâm subject-disjoint, phân tích lỗi và một chiều cross-dataset. Đây là *mở rộng đề xuất*, không nhận là đóng góp mới toàn cầu. Nếu đổi tập, nhãn, split hay code thì gọi là tái hiện ý tưởng/so sánh, không hứa tái lập điểm gốc. Ba bộ là ba dự án khác nhau; chưa chứng minh không có người trùng giữa các dự án.
- **Tài nguyên:** dự đoán UCI 561 đặc trưng + RF/SVM và CNN1D nhỏ có thể phù hợp CPU thông thường hoặc notebook Kaggle; WISDM raw xử lý nặng hơn, có thể đọc theo người và lưu cache ngoài Git. Đây là **ước tính**, phụ thuộc RAM, số window/fold và mô hình; chưa đo. Bắt đầu với một split và tập nhỏ hợp lệ rồi mới mở rộng; tránh yêu cầu mọi người chạy toàn bộ grid/model. Ghi phiên bản Python, thư viện, random seed, manifest split, lệnh, file metric và hardware để người khác tái tạo.

### Độ khó và lịch dự kiến

| Hạng mục | Điểm / 5 | Lý do |
|---|---:|---|
| Dữ liệu | 3,5 | Ba định dạng, nhãn, 20/50 Hz và định nghĩa cảm biến khác; UCI đã cắt cửa sổ. |
| Mô hình | 3,0 | RF/SVM và CNN1D có thư viện phổ biến; tuning và chuỗi đòi hỏi cẩn trọng. |
| Đánh giá | 4,0 | Subject-disjoint, overlap, metric per-class/per-subject và domain shift dễ sai. |
| Tái lập | 3,5 | Có bài/metadata/code tham khảo nhưng phụ thuộc preprocessing, nguồn và môi trường; chưa chạy độc lập. |
| **Trung bình** | **3,5** | Ước lượng cho phạm vi tối thiểu + một mở rộng nhỏ; không phải cam kết. |

**Khung 4 tuần dự kiến**, không phải lịch đo: tuần 1 xác nhận quyền/tải dữ liệu, thống kê subject và nhãn, khóa splits; tuần 2 pipeline từng bộ + majority/RF; tuần 3 CNN1D và error analysis; tuần 4 kiểm thử tái lập, một transfer nhỏ nếu khả thi, báo cáo. Nếu chỉ 1–2 tuần, ưu tiên hai bộ bắt buộc theo yêu cầu môn, một split theo người và RF + CNN1D; thêm bộ thứ ba khi pipeline ổn thay vì hy sinh chia đúng. Không cần ba người mỗi người chạy toàn bộ grid: thống nhất pipeline/split, mỗi người có thể nhận một dataset hoặc một cấu hình chính, một người khác kiểm lệnh tái lập trên mẫu nhỏ; quyết định phân công để nhóm duyệt.

## 7. Điều kiện go/no-go trước khi cam kết

1. Kiểm thử tải ba nguồn, dung lượng sau giải nén, nhãn/ID/subject coverage và điều khoản bản dữ liệu thực nhận; chọn phương án dự phòng khi có lỗi.
2. Xác minh mỗi split có đủ người/lớp, không trùng; UCI có sẵn tín hiệu và 561 feature phù hợp. Kiểm tra train-fold preprocessing, unit và metadata trước thống nhất protocol.
3. Chạy pilot nhỏ RF + CNN1D **sau khi nhóm đồng ý**, ghi RAM/thời gian để quyết định quy mô, chưa kỳ vọng đạt % nào.
4. Nếu không chuẩn hóa được MotionSense/WISDM tin cậy, đánh giá riêng từng bộ và bỏ cross-dataset; vẫn có đề tài nhưng giảm tuyên bố khả năng dùng thực tế.
5. Nếu muốn demo điện thoại thật, kiểm các sensor, quyền, tần số thực, tiền xử lý và điện năng trên thiết bị, cộng thêm đánh giá hoạt động lạ/để máy xuống; chưa có bằng chứng các bộ benchmark đủ xác nhận app.

## Tài liệu tham khảo chính

1. Anguita và cộng sự. [Human Activity Recognition Using Smartphones, UCI](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones), bộ dữ liệu và tài liệu đi kèm.
2. Malekzadeh và cộng sự. [MotionSense](https://github.com/mmalekzadeh/motion-sense), kho phát hành dữ liệu/mã.
3. Weiss. [WISDM Smartphone and Smartwatch Activity and Biometrics Dataset](https://doi.org/10.24432/C5HK59), UCI 2019.
4. Trabelsi, Françoise, Bellik. [Sensor-based Activity Recognition using Deep Learning: A Comparative Study](https://doi.org/10.1145/3537972.3537996), MOCO 2022; [toàn văn](https://hal.science/hal-03711295v1/document).
5. Turdalyuly và cộng sự. [Cross-Dataset Human Activity Recognition with Time-Series Foundation Models](https://doi.org/10.3390/sci8110375), 2026; [release](https://github.com/Turdalyuly/cross-dataset-har-benchmark/releases/tag/v1.0.0).
6. [Systematic review of human activity recognition using smartphones](https://www.nature.com/articles/s41746-021-00514-4), npj Digital Medicine, 2021.
7. Voicu và cộng sự. [Human Physical Activity Recognition Using Smartphone Sensors](https://doi.org/10.3390/s19030458), Sensors 2019.
8. Google. [Android motion sensors](https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion), tài liệu kỹ thuật.
