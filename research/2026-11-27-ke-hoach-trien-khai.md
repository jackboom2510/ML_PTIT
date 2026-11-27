# Phương án triển khai đề tài NIDS

**Trạng thái:** đề xuất để thảo luận, cập nhật ngày 27/11/2026; chưa chốt toàn bộ thiết kế, chưa tải dữ liệu mới hoặc chạy thực nghiệm. Đề tài, dữ liệu, rủi ro và tài liệu tham khảo: [nghiên cứu sơ bộ](2026-11-27-academic-nids-ml.md). Thuật ngữ đã thống nhất: [glossary](GLOSSARY.md).

## 1. Phạm vi đã được đồng ý

- Dùng **ba nguồn**: UNSW-NB15; CICIDS2017 từ CIC/UNB; và `IDS2025.xlsx` đang có trong kho. Đây là ba nguồn/đầu vào cần khảo sát, **không phải khẳng định ba bộ độc lập**. Theo mô tả bản công bố, IDS2025 dẫn xuất từ CICIDS2017; chưa chứng minh tệp trong kho trùng bản đó.
- Người dùng xác nhận **benchmark và phân tích lỗi là trọng tâm**; so sánh trong từng bộ, phân tích dự đoán sai. Kiểm thử chuyển bộ chỉ thực hiện khi kiểm chứng được tính tương thích và thiết kế tránh rò rỉ; không hứa trước kết quả. Đề xuất AE + XGBoost chưa được xác nhận.
- Có mô hình học phần, thêm ít nhất một phương pháp ML ngoài học phần và một phương pháp học sâu. Người dùng chưa chọn chính xác thuật toán hay quy mô thử nghiệm.
- Nhóm ba người, mỗi người làm toàn bộ pipeline; người dùng đề xuất mỗi người chọn dataset và mô hình để giảm tải. Cách phân công, mô hình chung và ma trận thí nghiệm chưa chốt; xem [phân công](../docs/PHAN-CONG-NHOM.md). Những lịch/mô hình ở dưới chỉ là ví dụ, không bắt mỗi người chạy toàn bộ.
- Hai thời hạn để lập phương án: **1–2 tuần** hoặc **1 tháng**. Hai nền tảng: **Kaggle** hoặc **CPU cục bộ**. Đây là bốn phương án kế hoạch, không phải cam kết thời gian chạy máy chưa đo.

## 2. Đề xuất kỹ thuật chung — chờ xác nhận

### Mô hình và câu hỏi nghiên cứu

- **Trong học phần:** baseline dự đoán lớp đa số; logistic regression; Random Forest; và ít nhất một lựa chọn bổ sung trong KNN, Gaussian Naive Bayes, SVM tuyến tính. KNN và SVM kernel có thể tốn thời gian trên tập lớn; cần pilot, giới hạn hoặc lấy mẫu huấn luyện có ghi nhận thay vì tùy ý loại bỏ sau khi xem test.
- **Boosting trong tài liệu assignment:** XGBoost (gradient-boosted trees) có thể so sánh với Random Forest và các baseline trên cùng protocol và cùng tập huấn luyện. Cơ sở: Chen & Guestrin (2016), [XGBoost](https://doi.org/10.1145/2939672.2939785). **Đính chính:** `Random-Forest.md` cho phép chọn XGBoost, LightGBM hoặc CatBoost cho bài gradient boosting; không tính XGBoost là chắc chắn ngoài học phần. Phương pháp mở rộng ngoài tài liệu học phần vẫn cần lựa chọn, có thể khảo sát mô hình học sâu bảng hoặc một phương án khác chưa xuất hiện trong tài liệu đã cung cấp.
- **Học sâu:** MLP feed-forward có từ hai lớp ẩn trở lên, sử dụng PyTorch, mini-batch và early stopping trên validation. MLP phù hợp dữ liệu bảng và có thể chạy CPU hoặc GPU, tránh giả định các cột bảng là chuỗi thời gian. Khởi điểm dự kiến hai lớp ẩn, kích thước nhỏ, learning rate và số epoch chặn trước; cấu hình được chốt sau pilot và chỉ chọn bằng validation. [Nghiên cứu feed-forward trên UNSW-NB15/NSL-KDD](https://doi.org/10.3390/jcp3030023) là ví dụ, không phải kết quả của dự án; không hứa MLP thắng.
- Đề xuất nhiệm vụ chung **Normal/Attack**, thêm phân loại đa lớp theo nhãn riêng từng bộ nếu đủ thời gian và mẫu. Một nhãn gộp của IDS2025 không tương đương mặc nhiên với nhãn chi tiết CICIDS2017 hoặc nhãn UNSW. Việc ưu tiên nhị phân/đa lớp đang chờ người dùng quyết định.

### Ba bộ và ranh giới đánh giá

1. **UNSW-NB15:** kiểm tra và ghi nguồn, giấy phép, tải xuống, SHA-256, schema, phân bố và chất lượng; ưu tiên split train/test do tác giả cung cấp, sau đó lấy validation chỉ từ train. Không mặc định split này phản ánh thời gian. Loại ID và các cột nhãn không phải đích.
2. **CICIDS2017:** dùng bản flow CSV chính thức, giữ thông tin nguồn/ngày khi có để đánh giá rủi ro phân chia; không đưa cột định danh hoặc nhãn đích vào đặc trưng. Chọn protocol sau khi kiểm tra nhãn, dữ liệu trùng và nguồn; thời gian/ngày chỉ dùng làm thông tin chia hoặc phân tích khi có cơ sở, không bảo đảm mỗi ngày có đủ lớp.
3. **Tệp `IDS2025.xlsx`:** đọc tệp đang có, kiểm tra `NaN`/`Infinity`, nhãn, lấy mẫu và lịch sử. Đối chiếu tệp công bố Mendeley bằng checksum/schema khi khả thi và lưu kết luận; nếu không kiểm chứng được, vẫn có thể phân tích tệp địa phương như **nguồn chưa xác minh xuất xứ**, không gắn nhãn là bản Mendeley chắc chắn. Không đẩy dữ liệu lên Kaggle trước khi kiểm tra quyền và phương án truy cập.
4. **Phụ thuộc và rò rỉ giữa CICIDS2017–IDS2025:** không dùng cặp này làm bằng chứng chuyển sang bộ độc lập. Split ngẫu nhiên riêng từng nguồn không ngăn các mẫu tương ứng xuất hiện giữa test của nguồn này và train của nguồn kia. Đánh giá từng nguồn độc lập nhưng diễn giải có phụ thuộc; nếu có thí nghiệm chuyển qua nguồn, kiểm tra nguồn gốc, các bản ghi trùng/biến đổi và provenance, không công bố “transfer độc lập” chỉ nhờ hai tên tệp. Không xây giả thuyết không trùng khi chưa có thông tin đối chiếu.

### Quy trình tái lập

- Khóa dữ liệu/phiên bản/hash; xác định đích, nhãn gộp, đặc trưng và cách xử lý thiếu/vô hạn. Kiểm tra mẫu trùng và lớp hiếm, ghi số lượng trước/sau; không xóa bản ghi hợp lệ một cách mù quáng.
- Chia train/validation/test trước khi fit bất kỳ bước tiền xử lý hoặc lấy mẫu; fit encoder, imputer, scaler và resampling trên train tương ứng mỗi fold. Test chỉ sử dụng cho đánh giá cuối và không làm cơ sở chọn mô hình/ngưỡng.
- Dùng cùng train, validation, test, định nghĩa nhãn và giới hạn số mẫu cho các mô hình trong một so sánh; ghi thời gian, RAM, phiên bản và seed. Nếu có so sánh chi phí ở các mức mẫu khác nhau phải công bố khác biệt, không coi đó là đối chứng công bằng mặc định.
- Độ đo nhị phân: confusion matrix, precision, recall, F1, false positive rate, PR/average precision và ROC-AUC khi hợp lệ. Đa lớp: macro-F1, weighted-F1 và từng lớp với support. Tập test không bị cân bằng lại; nếu nguồn đã được lấy mẫu thì không diễn giải precision như thể nó phản ánh tỷ lệ tấn công thực tế.
- Phân tích FP/FN theo lớp và nhóm dữ liệu có thể kiểm chứng; ghi giới hạn mẫu rất hiếm (tệp XLSX có 29 dòng Infiltration). Với phân lớp nhiều loại, nêu rõ cách xử lý lớp quá hiếm và zero division; không hứa ước lượng đáng tin cậy khi test chỉ có vài mẫu.
- Xuất bảng metrics, confusion matrices, cấu hình, log và hướng dẫn tái lập; lưu source code/notebook, **không commit dataset lớn, output nặng, checkpoint hay secrets**. Xác minh điều khoản dữ liệu và tránh public lại dữ liệu khi chưa có quyền.
- Nếu được duyệt, thử nghiệm transfer chỉ khi có bảng mapping đặc trưng có cùng đơn vị/quy trình/nhãn, ngăn chồng lấn dữ liệu, và báo cáo mô hình trong bộ trên cùng tập đặc trưng. Nếu không đạt thì ghi lý do, không thay bằng phép ghép cột theo tên.

## 3. Phương án nền tảng

### A. Kaggle Notebook

1. Tạo notebook riêng, thêm dữ liệu từ nguồn hợp lệ qua Input/private dataset hoặc cơ chế tải được phép; kiểm tra license, nguồn bản sao, SHA-256 và dung lượng. Internet/nguồn tải có thể bị giới hạn; không dựa vào một bản Kaggle do bên thứ ba đăng nếu chưa kiểm chứng. Công bố hay tải lên cần phù hợp điều kiện của từng bộ.
2. Bắt đầu bằng CPU cho khảo sát, baseline và XGBoost. Chỉ bật GPU nếu môi trường/quota có sẵn và mã PyTorch thực sự sử dụng GPU; MLP vẫn có thể chạy CPU. Cấu hình/khả dụng/quota khác nhau theo tài khoản và thời điểm, kiểm tra giao diện thực tế; không hứa có GPU hoặc nêu định mức như cam kết.
3. Chạy từng bộ/mô hình thành các lượt ngắn, lưu cấu hình và kết quả/checkpoint theo phiên bản để tiếp tục khi phiên kết thúc; xuất notebook, metrics và checkpoint cần thiết ra nơi lưu bền vững được phép. Không đặt token hay thông tin tài khoản vào notebook/output. Không mặc định file tạm ngoài thư mục làm việc được giữ sau phiên.
4. Giới hạn RAM và dung lượng; tập lớn đọc theo chunk hoặc dùng định dạng trung gian phù hợp, pilot số mẫu định trước rồi mới mở rộng. So sánh thời gian chỉ trong cùng môi trường và công bố loại CPU/GPU.

Nguồn: [Kaggle notebooks](https://www.kaggle.com/docs/notebooks) và [hướng dẫn sử dụng GPU hiệu quả](https://www.kaggle.com/docs/efficient-gpu-usage); nội dung phần cứng/quota trong tài liệu có thể thay đổi nên kiểm tra tại lúc chạy. Không giả định agent đã có quyền đăng nhập tài khoản Kaggle của người dùng.

### B. CPU cục bộ

1. Thiết lập Python, môi trường và package versions có thể tái lập; dữ liệu/outputs ở thư mục không đưa vào Git. Kiểm tra đường tải chính thức, checksum và bộ nhớ/dung lượng trống.
2. Dự kiến sandbox hiện có khoảng 2 CPU, 3,85 GiB RAM, không thấy GPU (đã quan sát, có thể thay đổi; chưa biết cấu hình máy của người dùng). Pilot với mẫu train chọn theo seed và quy tắc cố định, theo dõi peak RAM/thời gian; xử lý CICIDS2017 theo chunk; chọn kiểu dữ liệu và bộ mã hóa phù hợp, tránh dense matrix quá lớn. Tập test xác định trước và báo cáo rõ mọi giới hạn lấy mẫu.
3. Logistic/Gaussian NB/RF và XGBoost giới hạn worker; MLP batch nhỏ trên CPU, early stopping. Cắt giảm lưới tham số và số lần lặp nếu quá thời gian, không cắt bộ dữ liệu hoặc test một cách không báo cáo. Nếu một mô hình vượt tài nguyên, đánh dấu không hoàn thành và lý do, không tạo số liệu giả.
4. Ghi output/checkpoint ra thư mục riêng, đo thời gian và bộ nhớ. Không cam kết chạy toàn bộ CICIDS2017 trong RAM máy này trước khi pilot.

### So sánh nhanh

| Tiêu chí | Kaggle | CPU cục bộ |
|---|---|---|
| Điểm mạnh | Môi trường notebook và có thể có GPU cho MLP; tùy tài khoản/quota | Kiểm soát môi trường, dễ làm việc với dữ liệu có sẵn |
| Rủi ro | Quota, phiên gián đoạn, xác minh tài khoản/quyền dữ liệu và xuất kết quả | RAM/thời gian, cài đặt phụ thuộc, đặc biệt trên CICIDS2017 đầy đủ |
| Chốt tối thiểu | Từng nguồn, cùng split; CPU + MLP trên GPU nếu sẵn | Từng nguồn, cùng split; giới hạn ngân sách/mẫu được công bố; MLP CPU |
| Tái lập | Lưu phiên bản notebook, input, cấu hình và output ra nơi bền vững | Lưu mã, cấu hình môi trường, hash dữ liệu và output ngoài Git |

## 4. Kế hoạch thời gian

Các mốc dưới đây là **lịch công việc ước tính, không phải kết quả đo**; chồng lấn soạn báo cáo với khảo sát và chạy. Nếu việc tải/quyền/số máy không đáp ứng, thu hẹp lưới tham số hoặc chuyển phần mở rộng thành giới hạn được báo cáo, không bỏ ba nguồn hay một nhóm phương pháp đã yêu cầu.

### Gói 1–2 tuần — mức tối thiểu có kiểm soát

- **Ngày 1–2:** chốt protocol, quyền dữ liệu; kiểm tra tệp địa phương, tải hai nguồn còn lại nếu khả dụng, kiểm chứng schema/hash và phụ thuộc giữa CIC/IDS2025. Khóa phiên bản input. Chọn giải pháp lấy mẫu trước khi chạy nếu không đủ RAM.
- **Ngày 3–4:** EDA ba nguồn, chia tập, pipeline không rò rỉ; baseline đa số, logistic và RF; kiểm thử pipeline trên một mẫu nhỏ. Nếu một nguồn chưa tải được, nêu blocker và xử lý sớm, không tuyên bố hoàn thành.
- **Ngày 5–7:** XGBoost và MLP hai lớp ẩn; lựa chọn hạn chế trên validation, chạy test cuối theo protocol được chốt; xuất số liệu/biểu đồ và ghi cấu hình. Thêm Gaussian NB nếu khả thi.
- **Ngày 8–10:** phân tích sai, so sánh công bằng, viết chương dữ liệu/phương pháp/kết quả. Hoàn tất tóm tắt, kết luận, tài liệu tham khảo và tái lập. Với hạn 1 tuần, phần ngày 8–10 phải dồn/chạy song song, giảm tuning và phạm vi đa lớp có xác nhận.
- **Ngày 11–14 nếu có:** chạy lại một số seed hoặc kiểm thử có nhóm/thời gian khi có metadata tin cậy; thử multiclass và transfer nếu điều kiện cho phép; rà soát, hoàn thiện báo cáo.

**Kaggle + 1–2 tuần:** ưu tiên CPU cho baselines, GPU cho MLP nếu được chọn và sẵn; tách job theo dataset, lưu checkpoint/output và dự phòng CPU. **CPU cục bộ + 1–2 tuần:** giảm lưới và số lần lặp, dùng mẫu train có quy tắc chung nếu full data không đủ tài nguyên; cả nhóm vẫn giữ ba nguồn và các nhóm phương pháp đã yêu cầu, không mặc định từng người phải chạy XGBoost và MLP; đánh dấu rõ bất kỳ job thất bại hoặc hạn chế dữ liệu.

### Gói 1 tháng — mở rộng độ tin cậy

- **Tuần 1:** thống nhất thiết kế, kiểm nguồn/giấy phép và phụ thuộc, EDA, split, hoàn thiện pipeline; viết tổng quan và dữ liệu.
- **Tuần 2:** baseline học phần, XGBoost, MLP; thí nghiệm nhị phân và, nếu khả thi, đa lớp; tuning có ngân sách thống nhất, chọn theo validation.
- **Tuần 3:** kiểm tra độ ổn định bằng các seed/split thích hợp, nhóm/thời gian khi dữ liệu cho phép, phân tích lỗi và ảnh hưởng mất cân bằng; khảo sát transfer đủ điều kiện, nếu không thì ghi hạn chế. Phân tích khác biệt CICIDS2017 và IDS2025 như nguồn liên quan, không gán chênh lệch cho một nguyên nhân nếu nhiều yếu tố cùng thay đổi.
- **Tuần 4:** đánh giá test cuối theo protocol khóa trước, hoàn thiện bảng/hình, báo cáo thực nghiệm đầy đủ, tái lập và rà soát trích dẫn/giới hạn.

**Kaggle + 1 tháng:** thời gian dự phòng cho phiên/quota, nhiều lượt thử đã định trước, lưu đầu ra phiên; không mặc định accelerator sẵn. **CPU cục bộ + 1 tháng:** cùng tiêu chí, chạy lần lượt, đo tài nguyên sau pilot để quyết định full data, sampling và số seed. Ưu tiên chất lượng protocol hơn mở rộng số kiến trúc.

## 5. Sản phẩm dự kiến và tiêu chí hoàn thành

- Báo cáo có cấu trúc tiểu luận/đồ án: tổng quan, dữ liệu, phương pháp, thiết kế, kết quả thực nghiệm thực, phân tích lỗi, giới hạn, kết luận, tài liệu tham khảo và phụ lục tái lập; không coi mẫu tham khảo là quy định bắt buộc.
- Mã/notebook tái lập, môi trường và cấu hình, nguồn/hash dữ liệu, log; không chứa dữ liệu lớn hoặc secrets trong Git.
- Với từng nguồn: biên bản kiểm dữ liệu, split và phân bố; đánh giá từng mô hình đã thống nhất trên cùng protocol; ma trận nhầm lẫn và bảng chỉ số. Với đa lớp có từng lớp và support; nếu chỉ thực hiện nhị phân thì ghi rõ phạm vi.
- Tối thiểu có mô hình học phần, một ML ngoài học phần và một phương pháp học sâu. Nếu tài nguyên/quyền hoặc nguồn không cho phép một bước, công bố blocker; không điền kết quả giả và không tuyên bố đủ tiêu chí khi thiếu.
- Nêu rõ quan hệ CICIDS2017/IDS2025 và tình trạng xác minh tệp; transfer hoặc temporal chỉ báo cáo khi thực sự có thiết kế và kết quả hợp lệ.

## 6. Cần chốt ở các vòng tiếp theo

Lựa chọn nền tảng và lịch; phạm vi nhị phân/đa lớp; bộ mô hình và mức ưu tiên; sau đó mới chốt chi tiết split, ngân sách tuning, tính hợp lệ chuyển bộ, định dạng báo cáo và điều kiện đánh giá. Chỉ triển khai sau khi các bên xác nhận hiểu biết chung.
