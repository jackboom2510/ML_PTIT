# Nghiên cứu sâu: dataset và phương pháp nhận diện hoạt động từ cảm biến điện thoại

**Ngày truy cập:** 2026-11-27. **Loại:** tổng quan học thuật và kỹ thuật định hướng đồ án. **Câu hỏi:** Các tổng quan/benchmark nào cung cấp bức tranh rộng về dataset smartphone HAR? Các nghiên cứu cụ thể đã làm gì, nhóm ba người có thể điều chỉnh hay mở rộng như thế nào mà vẫn dùng các mô hình đã học?

**Phạm vi và giả định:** Nhận biết hoạt động vận động bằng cảm biến smartphone, không xử lý ảnh; đề xuất hướng dùng ML cổ điển và tùy chọn học sâu, tối thiểu hai bộ theo yêu cầu môn và mục tiêu ba bộ dễ tiếp cận. Không tự chốt dataset, model, lịch hay phân công; không tự chạy thực nghiệm. Sản phẩm mở rộng [báo cáo trước](2026-11-27-academic-har-cam-bien-dien-thoai.md), không thay thế.

**Phương pháp:** Tìm trực tiếp theo các trục: tổng quan và benchmark dataset, nguồn dataset gốc, phương pháp/đánh giá, mã và khả năng tái lập; đối chiếu nguồn gốc và ghi rõ điểm chưa xác minh. Đây là khảo sát có chọn lọc, không tự nhận tổng quan hệ thống đầy đủ PRISMA. Không có sub-agent; tìm kiếm được thực hiện trực tiếp. Chưa tải dataset, chạy notebook/mô hình, đo RAM hay thời gian. Các đề xuất chưa phải kết quả nhóm hay tuyên bố mới toàn cầu.

## 1. Các tổng quan ban đầu

Tổng quan [Gomaa & Khamis (2023)](https://doi.org/10.1007/s00521-023-08863-9) thảo luận bảng dataset, đặc trưng thủ công, transfer và triển khai sensor; bao gồm cả wearable nên không được xem mọi dataset đều là smartphone. [Systematic review npj (2021)](https://www.nature.com/articles/s41746-021-00514-4) khảo sát 108 bài smartphone HAR đến 12/2020, nhấn mạnh thu thập, tiền xử lý và ứng dụng sức khỏe; đây là tổng quan về các nghiên cứu, không phải danh sách đầy đủ mọi dataset.

Benchmark [DAGHAR (2024)](https://www.nature.com/articles/s41597-024-03951-4) chuẩn hóa nhiều dataset smartphone để đánh giá theo miền và có KNN, Random Forest, SVM cùng các model DL. Cần đọc kỹ phiên bản nguồn, khác biệt nhãn, và chia nhóm trước khi dùng kết quả của benchmark. Các phần dưới đối chiếu những phát hiện với nguồn phát hành và bài gốc; các điểm chưa xác minh được ghi rõ.

### Đính chính cần lưu ý: DAGHAR không phải sáu lần thu thập độc lập

DAGHAR nêu sáu **miền/view**: KU-HAR, MotionSense, RealWorld-thigh, RealWorld-waist, UCI và WISDM. Hai miền RealWorld lấy từ cùng bộ và các vị trí được ghi đồng thời, không phải hai cohort độc lập; phải kiểm tra subject/session chéo vị trí trước mọi khẳng định transfer. Phần UCI của DAGHAR sử dụng phiên bản **updated/HAPT**, không mặc định tương đương file UCI-HAR gốc đã cắt cửa sổ 2,56 giây. Tác giả phân chia theo người và cân bằng lớp trong từng split, kể cả test, nên metric trên bản đó không phản ánh mặc nhiên tần suất đời sống. [DAGHAR, Methods](https://www.nature.com/articles/s41597-024-03951-4); [nguồn RealWorld](https://www.uni-mannheim.de/dws/research/projects/activity-recognition/dataset/dataset-realworld/). Chưa kiểm manifest split cross-position trong tệp thực.

## 2. Bài tổng quan / benchmark nên đọc trước

| Nguồn và loại | Nhóm có thể khai thác gì? | Phạm vi và giới hạn |
|---|---|---|
| [Lima et al. (2019), *Human Activity Recognition Using Inertial Sensors in a Smartphone: An Overview*](https://doi.org/10.3390/s19143213) | Sơ đồ sensor → segmentation → time/frequency features → ML/DL; bảng dataset, thảo luận smartphone và năng lượng. Phù hợp viết chương cơ sở. | Tổng quan từ 2019; bảng có cả IMU/wearable không phải điện thoại. Kiểm metadata từng bộ ở nguồn gốc. |
| [Straczkiewicz et al. (2021), *A systematic review of smartphone-based HAR methods for health research*](https://doi.org/10.1038/s41746-021-00514-4) | Tổng quan hệ thống 108 bài đến 12/2020: nơi mang điện thoại, sensor, thu thập, tiền xử lý, phân loại và khoảng cách tới đời thực. | 108 là số **bài**, không phải 108 dataset hay mô hình. Phạm vi thiên về health research; cần cập nhật nghiên cứu gần đây. |
| [Gomaa & Khamis (2023), *A perspective on HAR from inertial motion data*](https://doi.org/10.1007/s00521-023-08863-9) | Danh mục dataset IMU, feature engineering, transfer, inference và bảo mật. Đây là điểm xuất phát tốt để mở rộng ngoài ba bộ đang có. | Gồm cả smartphone và wearable; tác giả nêu đây là một góc nhìn chứ không bao quát toàn bộ HAR. |
| [Qureshi et al. (2025), *A systematic literature review on HAR using smart devices*](https://doi.org/10.1007/s10462-025-11275-x) | Tổng hợp công trình 2021–2024, bảng dataset, CNN/LSTM/Transformer và thách thức; dùng lần theo paper được trích. | Tổng hợp smart device chứ không riêng điện thoại. Thông tin bảng có thể khác ấn bản gốc; chẳng hạn PAMAP2 theo [UCI](https://archive.ics.uci.edu/dataset/231/pamap2+physical+activity+monitoring) có 9 người và là IMU chuyên dụng; không dùng số 10 hay gán smartphone. |
| [Napoli et al. (2024), DAGHAR](https://doi.org/10.1038/s41597-024-03951-4) | Khảo sát **hơn 40 dataset**, nêu tiêu chí chọn và các bộ bị loại; chuẩn hóa sáu miền và đánh giá KNN, RF, SVM, MLP và DL. [Bảng tiêu chí](https://www.nature.com/articles/s41597-024-03951-4/tables/1), [bảng nhãn](https://www.nature.com/articles/s41597-024-03951-4/tables/3). | Benchmark không phải 6 cohort độc lập; RealWorld hai vị trí từ cùng nguồn. Thử cross-domain phải kiểm ID trùng. Bản UCI là cập nhật/HAPT; test được cân bằng. |
| [Burzer et al. (2026), HARENA v2](https://arxiv.org/abs/2606.13194v2), [mã](https://github.com/teco-kit/HARena) | Preprint báo 29 dataset, 16 kiến trúc neural và 3 baseline cổ điển, so sánh người mới và chi phí edge; hữu ích để tra danh mục và thiết kế đánh giá. | **Preprint**, chưa xác nhận đã bình duyệt; không phải toàn smartphone. Con số theo phiên bản v2 09/11/2026, không phải kết quả nhóm; chưa kiểm chạy repo. |
| [Micucci et al. (2017), UniMiB SHAR](https://doi.org/10.3390/app7101101) | Paper gốc của dataset đồng thời lập bảng các bộ HAR smartphone, so sánh KNN, SVM, ANN, RF với random CV và leave-one-subject-out. | Hữu ích cả overview lẫn thực nghiệm; bộ gồm 9 hoạt động và 8 ngã mô phỏng. Kết luận không chứng minh phát hiện ngã thực sự. |

**Cách đọc:** bắt đầu bảng/tiêu chí DAGHAR và survey Gomaa để lấy danh sách ứng viên, sau đó xác minh bằng UCI, nhóm phát hành và paper gốc. Không đếm một repo đã chuẩn hóa, một bản mirror Kaggle, hay phiên bản con của cùng dataset là một lần thu thập độc lập. Hai nguồn 2021 và 2024 đều ủng hộ rủi ro khái quát hóa; mức tin cậy **cao** cho nhận định đó, nhưng không có cơ sở kết luận model cụ thể chắc chắn giảm bao nhiêu trong mọi bối cảnh.

## 3. Bản đồ dataset rộng hơn ba bộ ban đầu

Thông tin sau là metadata tại nguồn, **không đồng nghĩa đã tải được tệp hoặc có quyền tái phân phối**. Phân loại *mức ưu tiên* theo tính phù hợp của dự án, không phải đo runtime.

| Nguồn gốc / bài gốc | Thiết bị, cỡ và nhãn | Giá trị cho nhóm | Truy cập và nguy cơ |
|---|---|---|---|
| [UCI HAR v1](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones) | Điện thoại gắn eo, 30 người; sáu lớp; 50 Hz. | Khởi đầu 561 feature cho LR/SVM/RF và các cửa sổ tín hiệu cho CNN; split gốc theo người. | ZIP 58,2 MB theo UCI; tín hiệu window đã xử lý, không ghép tùy tiện như raw. Trang UCI ghi CC BY 4.0; kiểm tài liệu kèm bản thực tải. |
| [HAPT / UCI 341](https://archive.ics.uci.edu/dataset/341/smartphone+based+recognition+of+human+activities+and+postural+transitions) | Cùng dự án UCI, 30 người, 6 hoạt động cơ bản + 6 chuyển tư thế, 50 Hz. | Có raw theo trial và nhãn start/end; phù hợp khảo sát cửa sổ hay chuyển tư thế. | UCI liệt kê ZIP 75,9 MB, CC BY 4.0; **bản cập nhật của UCI**, không tính là dataset thu thập độc lập thứ hai và tránh trùng nếu train/test chéo hai phiên bản. |
| [MotionSense](https://github.com/mmalekzadeh/motion-sense) | iPhone 6s túi trước, 24 người, 6 lớp, 50 Hz; Core Motion. | Thử ML đặc trưng và CNN 1D trên dữ liệu theo trial; có thông tin người. | ZIP DeviceMotion 73.696.396 byte theo GitHub API; Zenodo DAGHAR ghi bản MotionSense Kaggle phân phối ODbL; repo mã MIT không mặc định là license data. Kiểm từng nguồn và quyền. |
| [WISDM 2019 UCI 507](https://archive.ics.uci.edu/dataset/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset) | 51 người, 18 hoạt động, phone và watch, 20 Hz danh định; accel/gyro. | Chọn **phone**, nhãn rộng và khác thiết bị; đánh giá theo người. | ZIP 295,4 MB. Nhiều hoạt động bàn tay khó cảm nhận bằng phone trong túi; timestamps thực có thể lệch, thiếu mẫu. [DAGHAR](https://www.nature.com/articles/s41597-024-03951-4) báo WISDM có tần số tức thời không đồng đều trong phân tích của họ. |
| [WISDM Activity Prediction v1.1](https://www.cis.fordham.edu/wisdm/dataset.php) | Phone accel, 6 nhãn; trang mô tả user ID 1–36, có bản raw và transformed. | Phương án nhẹ hơn 2019 và có nhiều mã ví dụ. | **Không phải WISDM 2019**. Actitracker unlabeled transformed có nhãn dự đoán của hệ thống, không phải ground truth. Giữ README khi chia sẻ theo yêu cầu nguồn. |
| [KU-HAR v5](https://github.com/Niloy333/KU-HAR), [bài gốc](https://doi.org/10.1016/j.patrec.2021.02.024) | Smartphone accel/gyro, 90 người, 18 lớp, tín hiệu nội suy 100 Hz; 1.945 bản ghi, 20.750 subsample. | Đa dạng lớp, có [notebook RF tác giả](https://www.kaggle.com/code/niloy333/har-classification-using-randomforest) và DAGHAR. | 75 nam/15 nữ, 18–34 tuổi theo paper/README; không đại diện mọi dân số. Notebook tác giả chia ngẫu nhiên **subsample**, không chứng minh unseen-subject. CSV 20.750 hàng được mô tả có class/độ dài/serial; **chưa xác minh serial khôi phục ID người** — không hứa subject split từ file này. Dùng bản gốc hoặc DAGHAR nếu xác minh được manifest. Nguồn công bố Mendeley/Kaggle; chưa tải. |
| [UniMiB SHAR](https://doi.org/10.3390/app7101101) | Smartphone accel, 30 người, 11.771 đoạn, 9 ADL + 8 ngã, mỗi đoạn 151 mẫu/trục tại 50 Hz. | Bài gốc đã so RF, SVM, KNN và LOSO; có subject ID theo paper. | Các đoạn gắn sự kiện, không phải giám sát liên tục. Ngã mô phỏng không chứng minh phát hiện ngã thực. Trang tải gốc nêu trong paper chưa được kiểm truy cập trực tiếp; trạng thái license bản tải chưa rõ. |
| [HHAR UCI 344](https://archive.ics.uci.edu/dataset/344/heterogeneity+activity+recognition) | 9 người; sáu lớp; 8 điện thoại thuộc 4 dòng và 4 watch; accel/gyro lấy theo mức thiết bị cho phép. | Kiểm khác thiết bị, có ID user/model/device. Chỉ dùng phone nếu giữ phạm vi. | ZIP phần hoạt động 741,1 MB; 9 người ít cho tách đồng thời người/thiết bị; kiểm giao thoa user-device, missing và định nghĩa class. CC BY 4.0 theo UCI. |
| [RealWorld HAR, Mannheim](https://www.uni-mannheim.de/dws/research/projects/activity-recognition/dataset/dataset-realworld/) | 15 người, 8 hoạt động, 7 vị trí **ghi đồng thời**; đa sensor. | Nghiên cứu thay đổi vị trí thay vì ghép các bộ không kiểm soát. DAGHAR chọn thigh và waist. | Trang liệt kê ~3,5 GB và video dùng gán nhãn; nhóm có thể chỉ dùng tín hiệu, không xử lý video. Kiểm thiết bị/loại sensor của từng vị trí trước gọi smartphone, quyền và tải thực. Không coi 2 vị trí là 2 cohort khác người. |
| [RealLifeHAR, Garcia-Gonzalez et al. (2020)](https://doi.org/10.3390/s20082200) | 19 người theo bài, phone cá nhân; inactive, active, walking, driving; có accel/gyro/magnetometer/GPS. | Phản ánh kịch bản tự nhiên hơn, so SVM là khởi điểm thực tế. | Nhãn khác bài toán ngồi/đứng; không bắt buộc dùng GPS. [Đính chính](https://doi.org/10.3390/s20164650) đổi cách cắt window, loại phiên lỗi và thay số kết quả; dataset sửa là [v2](https://data.mendeley.com/datasets/3xm88g6m6d/2), chưa kiểm tải. Không dùng bản cũ làm kết quả cuối. |
| [HAR-PMD, Woo et al. (2026)](https://doi.org/10.1038/s41597-025-06527-y), [Zenodo](https://zenodo.org/records/7939223) | Phone 120 người, thêm watch cho 60; sáu hoạt động di chuyển/công cụ, trong và ngoài nhà. | Có ví dụ RF/SVM/XGBoost/CNN/LSTM và chia theo người; mở rộng tính bao trùm. | Tác giả cho biết **người không khuyết tật mô phỏng động tác/dụng cụ**, không phải xác thực lâm sàng với đối tượng thật. ZIP 7,3 GB, cần cân nhắc dung lượng; CC BY 4.0 theo nguồn, chưa tải. |
| [ExtraSensory](https://www.kaggle.com/datasets/yvaizman/the-extrasensory-dataset), [bài/dự án UCSD](https://escholarship.org/uc/item/200910xx) | 60 người, smartphone và watch, nhãn ngữ cảnh tự báo, đời thường; có tính đa nhãn. | Nguồn bổ sung tính thực tế và nghiên cứu missing/đồng thời nhiều hoạt động. | Bản Kaggle tác giả hiển thị chỉ **2/60 người**; bản đầy đủ/cấp raw phải kiểm link/quyền. Không mặc định dùng đủ 60 hoặc biến nhãn đa lớp thành một nhãn đơn giản. |

**Các quan hệ cần đánh dấu:** UCI HAR/HAPT là cùng họ; WISDM 2019 và [SIDDHA](https://doi.org/10.1038/s41597-026-06860-w) cùng dữ liệu gốc vì SIDDHA là bản tái dựng, không phải thu thập mới; hai vị trí RealWorld cùng người/phiên; DAGHAR là bản xử lý các nguồn gốc, không phải dataset độc lập với chúng. WISDM v1.1 và 2019 là ấn bản khác nhau; **chưa xác minh người tham gia có trùng giữa các dự án**. PAMAP2, MHEALTH, OPPORTUNITY là nguồn sensor/wearable: dùng để tham khảo các survey, không mô tả là smartphone.

### Đánh giá tính dễ tiếp cận và ưu tiên đề xuất

Phương án nhỏ dễ bắt đầu: **UCI HAR + MotionSense**, sau đó thêm **WISDM 2019 phone** hoặc **KU-HAR qua DAGHAR** nếu kiểm được subject ID. Với câu hỏi thay đổi model điện thoại: **HHAR** phù hợp hơn nhưng chỉ có 9 người và file lớn. Với bối cảnh ít kiểm soát: RealLifeHAR/ExtraSensory có giá trị nhưng nhãn, tài nguyên và cách truy cập phức tạp hơn. RealWorld hợp nghiên cứu vị trí; HAR-PMD là ứng dụng khác và rất lớn. Không chọn ba biến thể của cùng một corpus chỉ để đạt số lượng.

### DAGHAR: điểm vào tốt, nhưng không nên nhầm là dữ liệu gốc

[Zenodo DAGHAR v2](https://zenodo.org/records/13987073) liệt kê `standardized_view.zip` 191,5 MB và `baseline_view.zip` 265,7 MB cùng mã [H-IAAC/DAGHAR](https://github.com/H-IAAC/DAGHAR) MIT. Theo bài, bản standardized gồm 6 kênh accel+gyro, 20 Hz, window 3 giây không overlap; dữ liệu đã relabel, tách người và **cân bằng cả test**. Label đi/ngồi/đứng có ở mọi miền; bảng tác giả không giữ nhãn stairs cho WISDM và không có run ở UCI, nên **không giả định bốn lớp đi/ngồi/đứng/cầu thang có đủ trong bản standardized**. Muốn bốn lớp cầu thang trên WISDM cần xử lý bản gốc và kiểm `activity_key.txt`. [Bảng 3](https://www.nature.com/articles/s41597-024-03951-4/tables/3).

DAGHAR dùng gia tốc đã xử lý thành phần trọng lực; thông tin tư thế có thể bị suy giảm. Nếu chỉ đọc output cân bằng, không thể rút ra hiệu năng trong phân bố nhãn tự nhiên. Metadata subject/các ID có đủ để tự tạo split ở **từng file** hay không vẫn chưa kiểm. Riêng RealWorld-thigh/waist: cần đảm bảo người và phiên đích hoàn toàn không xuất hiện ở train nguồn nếu muốn tuyên bố **đồng thời người mới và vị trí mới**; label ID của các bộ khác cũng phải namespace tránh nhầm. Nếu chỉ giữ người giống nhau khi đổi vị trí, gọi đúng là transfer vị trí với người đã thấy, không gọi cross-subject. Chưa tải/chạy benchmark hoặc xác nhận raw vs standardized tương ứng với các file thực.

## 4. Các hướng phương pháp: từ kiến thức học phần đến mở rộng

| Hướng | Pipeline thực dụng | Ưu / nhược trong đồ án |
|---|---|---|
| Baseline đơn giản | Dự đoán lớp phổ biến; LR hoặc Decision Tree với feature. | Chạy nhanh, giải thích được; baseline lớp phổ biến cho biết accuracy có bị mất cân bằng đánh lừa không. |
| ML đặc trưng | 3 trục accel/gyro → cửa sổ → mean/std/RMS/min/max, magnitude, energy, peak frequency, spectral entropy → `StandardScaler` + Logistic/SVM/KNN; Random Forest không bắt buộc scale. | Bám kiến thức môn, thường chạy CPU; cần đảm bảo đơn vị, tần số, cách tính feature nhất quán; chọn feature bên trong CV. |
| Ensemble/boosting | RF; tùy điều kiện so thêm XGBoost, LightGBM hay CatBoost. | Có thể học phi tuyến trên feature; tuning vừa phải. Các phương pháp này **đã xuất hiện trong assignment**, không tự gắn nhãn chắc chắn ngoài môn. |
| DL chuỗi | 1D-CNN nhận ma trận thời gian × kênh, optional LSTM/GRU/TCN. | Tránh thiết kế hết feature, nhưng cần nhiều tuning và kiểm chi phí, kiến trúc; không mặc định vượt RF. 1D-CNN không dùng ảnh. |
| Transfer / domain generalization | Huấn luyện trên bộ A, đánh giá trên bộ B; khác người hoặc thiết bị/vị trí; có thể thử augmentation. | Rất sát rủi ro ứng dụng, khó vì class/đơn vị khác. Zero-shot không dùng dữ liệu target khi chọn model; adaptation với target phải ghi riêng. |
| Confidence / từ chối dự đoán | Hiệu chỉnh xác suất bằng validation tách người; cho phép “không chắc” dưới ngưỡng, đo coverage/risk. | Gần quyết định người dùng; xác suất cao không bảo đảm đúng, không tự nhận phát hiện mọi hoạt động lạ. [Roy et al. (2021)](https://doi.org/10.3390/s21196566) đã nghiên cứu calibration nên ý tưởng này không mới toàn cầu. |
| Foundation model/SSL | Encoder pretrained hoặc tự giám sát trên chuỗi và linear probe/fine-tune. | Điểm cộng tiềm năng nhưng chi phí và nguồn dữ liệu pretrain có thể gây trùng benchmark; để mở rộng, không bắt buộc. [Turdalyuly 2026](https://doi.org/10.3390/sci8110375) nêu rõ exposure và so sánh transfer. |

**Không xử lý ảnh:** CWT-CNN2D trong một số bài biến tín hiệu thành scalogram rồi dùng CNN 2D; đây không phải ảnh chụp, nhưng nhóm đã ưu tiên không làm thị giác. Chỉ trích như nghiên cứu tham khảo, không cần triển khai. “Magnitude” của vector 3 trục giảm phụ thuộc phép quay cùng gốc tọa độ, **không** bảo đảm bất biến vị trí mang máy hoặc bảo toàn thông tin tư thế.

## 5. Ma trận công trình cụ thể: đã làm gì, rút ra gì?

Đọc bảng theo hàng; các số chỉ là kết quả **tác giả báo**, không so trực tiếp hoặc coi là kỳ vọng của nhóm. “Chưa rõ” là điểm cần thành viên xác minh trong paper/code, không phải khẳng định bài thiếu thông tin.

| Công trình | Dataset, input, nhãn và protocol | Method, kết quả đã xác minh | Giới hạn / cách nhóm kế thừa |
|---|---|---|---|
| [Quiroz et al. (2018)](https://doi.org/10.1080/10798587.2017.1342400), feature selection | HARUS/UCI, 30 người, 561 đặc trưng accel/gyro và sáu hoạt động. Tóm tắt nói subject-independent; bản [toàn văn bản sao](https://www.researchgate.net/publication/318514160_Feature_Selection_for_Activity_Recognition_from_Smartphone_Accelerometer_Data) còn mô tả chia ngẫu nhiên 70/30 trên train, nên **cần kiểm kỹ từng pha train/validation/test** trước đối chiếu. | Decision Tree, SVM, NB, MLP, bagging; theo abstract bagging/MLP tốt trong các bộ feature, tín hiệu gravity giàu thông tin. | Không nên suy removal gravity luôn tốt. Nhóm thử subset time-domain + FFT hoặc feature selection chỉ trong group-CV; báo riêng static/dynamic. Chưa trích số vì điều kiện tách còn cần kiểm. |
| [Ku Abd. Rahim et al. (2018)](https://doi.org/10.3390/s18124132), ensemble | Các biến thể dữ liệu UCI, 30 người, 6 hoạt động, sensor inertial, feature preprocessing; holdout và 10-fold. | Bagging, AdaBoost, rotation forest, random subspace với SVM/RF; abstract nêu 99,22% SVM và 97,91% RF trong cấu hình random-subspace. | **Chưa xác minh** các fold/holdout có tách người hay không, không dùng điểm này làm mục tiêu người mới. UCI/HAPT cùng nguồn chứ không chứng minh đa cohort. Thay bằng cùng pipeline + GroupKFold, so LR/SVM/RF. |
| [Dehghani et al. (2019)](https://doi.org/10.3390/s19225026), thiết kế window | Dữ liệu inertial/wearable trong các thực nghiệm, so overlap và no-overlap, subject-dependent vs independent CV. | Trên các điều kiện của họ, overlap không mang lại lợi ích đáng kể khi cross-validation theo người; overlap + random fold có thể khiến điểm lạc quan. | Không chứng minh overlap vô ích trong mọi bối cảnh/độ trễ. Đề xuất no-overlap là baseline, so overlap tại **cùng split người** nếu có thời gian; đừng lấy test để chọn. |
| [Micucci et al. (2017)](https://doi.org/10.3390/app7101101), UniMiB | 30 người, accelerometer 151×3, 9 ADL và 8 loại ngã; so 5-fold cùng người và LOSO. | Raw và magnitude + RF/SVM/KNN/ANN; với bài toán 9 ADL, tác giả báo mean average accuracy khoảng **88%** (5-fold, RF raw) so **73,17%** (LOSO, RF raw). | Một minh họa ảnh hưởng split trong bộ này, không phải quy luật giảm đúng 14,83 điểm cho bộ khác. Ngã diễn xuất, không thể suy sang y tế. Có thể kế thừa phân tích tư thế/chuyển động và per-subject. |
| [Trabelsi et al. (2022)](https://hal.science/hal-03711295v1/document), so ML/DL | 6 view gồm UCI, MotionSense, WISDM phone/watch, PAMAP2, w-HAR; không toàn phone, phone/watch cùng WISDM. 70/30 theo người mỗi view; 50 Hz, 2,56 s, overlap 50%; tập combined gộp train/test từ từng view. | RF đặc trưng thống kê, CNN1D, LSTM, CNN-LSTM và CWT-CNN2D; bảng combined báo accuracy RF **74%**, CWT-CNN2D **82,5%** trong tập năm lớp mà tác giả mô tả. | Gộp các nguồn trong train **không phải** kiểm tra leave-one-dataset-out. Khi ghép WISDM phone/watch cần kiểm cùng subject có ở khác partition; paper chưa làm rõ chi tiết ánh xạ này. Mô tả văn bản lớp chung có chỗ không nhất quán (“laying” so “standing”), cần kiểm mã/nguồn trước tái lập. Không dùng kiến trúc ảnh. |
| [Napoli et al. (2024), DAGHAR](https://doi.org/10.1038/s41597-024-03951-4) | 5 nguồn, 6 view; standardized 20 Hz/3 s, lớp tùy nguồn; 70/20/10 theo người; từng partition cân bằng. | KNN/RF/SVM và 12 DL; 5 run accuracy. Bảng 9 cho RF miền MotionSense cross-dataset **82,8%** với biểu diễn frequency; trung bình các view **72,2%**. | Accuracy test cân bằng, số lớp tùy dataset; không so với macro-F1 tự nhiên. Baseline ML dùng vector tín hiệu/biểu diễn frequency, không phải thống kê thủ công. Đề xuất so thêm feature engineering và test phân bố tự nhiên, sau khi tái dựng từ nguồn gốc. |
| [Turdalyuly et al. (2026), smartphone-only](https://doi.org/10.3390/info17040368) | WISDM 2019, 18 nhãn được gộp còn 6 nhóm; GroupKFold theo người, phone accel/gyro. Có so thêm phone+watch. | CNN phone macro-F1 khoảng **0,46**; khảo sát window 2/4/6 s và sensor ablation, trong protocol này 2 s tốt nhất. | Label có các nhóm ăn/uống và chuyển động tay không giống sáu ADL UCI. 0,46 không so trực tiếp 99% ở hàng ensemble. Nếu bám smartphone, thử 1D-CNN với cùng split/nhãn/đầu vào như RF; không mặc định 2 s tối ưu. |
| [Turdalyuly et al. (2026), cross-dataset](https://doi.org/10.3390/sci8110375) | 3 nguồn smartphone + MHEALTH/PAMAP2 wearable; bốn lớp, gia tốc 3 trục, 30 Hz, 4 s, subject-disjoint. | Benchmark 10 model, gồm foundation model. Tác giả báo mean macro-F1 LODO 0,6747 MantisV2, 0,5533 CNN1D; p = 0,218 cho so sánh LODO được báo. | Không kết luận Mantis thắng có ý nghĩa thống kê; model pretrain có khả năng đã tiếp xúc benchmark. GPU L40 inference không phải đo điện thoại. Repo được nêu trong bài chưa xác nhận license code; nhóm chỉ tham khảo thiết kế, không mặc định tái sử dụng. |
| [Garcia-Gonzalez et al. (2020), RealLifeHAR](https://doi.org/10.3390/s20082200) + [đính chính](https://doi.org/10.3390/s20164650) | 19 người thu thập qua app trên điện thoại; 4 nhãn inactive/active/walking/driving và bốn nguồn cảm biến; window 20 s, overlap 19 s. | SVM, feature; đính chính thay best mean F1 thành **74,34%**, accuracy tương ứng **69,28%**, đổi cả cấu hình sensor tốt nhất. | Cần đọc định nghĩa metric và protocol gốc/correction trước so sánh; kết quả có GPS/magnetometer, không phải phone IMU-only. Nhóm học cách audit timestamps và công bố sửa sai, không chuyển điểm sang benchmark khác. |
| [Roy et al. (2021), confidence calibration](https://doi.org/10.3390/s21196566) | Bốn dataset, gồm UCI/WISDM và bộ wearable; các kiến trúc neural, nhiều độ dài window. | Deep time ensembles; authors báo ECE giảm ≥40% trong tập thử của họ. | Đây là ý tưởng đã được công bố, ensemble nhiều window có chi phí. Nhóm có thể thử hiệu chỉnh xác suất/đường risk–coverage trên RF hoặc SVM mà không khẳng định mới hay chắc chắn an toàn. |

Lưu ý thêm: [KU-HAR notebook tác giả](https://www.kaggle.com/code/niloy333/har-classification-using-randomforest) công bố RF 300 cây trên FFT 6 kênh, chia ngẫu nhiên 70/30 theo sample; accuracy khoảng 0,8985, macro-F1 0,87. Đây là ví dụ mã, không phải chứng cứ generalize sang **người chưa thấy**. Tương tự, notebook cộng đồng có thể scale toàn bộ dữ liệu trước split hoặc dùng test làm validation; phải đọc code, không sao chép mù quáng.

## 6. Đề xuất câu hỏi, điều chỉnh và ablation so với công bố

### Phương án khuyến nghị A: HAR đơn giản, kiểm soát độ tin cậy

**Người dùng và quyết định:** một người tự xem thống kê thời gian **đi / ngồi / đứng** khi mang điện thoại theo cách tương đối giống phạm vi dataset, hoặc nhà phát triển ứng dụng chọn một mô hình nhẹ. Đầu ra là nhãn cho mỗi window và tùy chọn “không chắc”; **không** coi là chẩn đoán, đếm thời gian cả ngày hay nhắc can thiệp y tế. Khi điện thoại đặt trên bàn hoặc người thực hiện lớp ngoài train, model có thể vẫn đoán sai rất tự tin.

- **Đối chứng với DAGHAR/Trabelsi:** RF trên vector tín hiệu hoặc FFT như baseline được mô tả; thêm RF, LR, SVM trên feature thống kê/time-frequency tính đồng nhất; so CNN1D tùy nguồn lực. Xem liệu feature gọn có đạt trade-off tốt khi kiểm người mới. Đây là **giả thuyết**, không hứa cải thiện accuracy.
- **Cải tiến áp dụng thực tế**: so test nguyên phân bố và test cân bằng chỉ khi dữ liệu gốc còn đủ; đo macro-F1, từng lớp/từng người, thời gian trích feature + dự đoán và kích thước model; ghi rõ phần cứng. Không suy thời gian CPU ra điện thoại.
- **Cải tiến xử lý không chắc**: hiệu chuẩn bằng người validation; chọn trước ngưỡng/coverage trên validation. Test báo coverage = số window nhận / tổng, selective risk = tỉ lệ lỗi trong phần nhận, và confusion/recall toàn bộ kể cả window bị từ chối; biểu đồ risk–coverage. Để kiểm “lớp lạ”, cần tập OOD có nhãn và chọn ngưỡng không dùng nó; thử nghiệm là tùy chọn và **không có bảo đảm** khi phân bố dịch chuyển.

### Phương án B: robust khi thay đổi điện thoại/vị trí

Đối chiếu HHAR theo model điện thoại, hoặc RealWorld hai vị trí. Trên nguồn có metadata kiểm được, làm 2 đánh giá khác nhau: (1) **vị trí mới, người cũ** và (2) **vị trí mới, người mới**, không nhầm hai câu hỏi. Với HHAR chia device và subject đồng thời có thể loại nhiều mẫu hoặc thiếu lớp; báo số người/thiết bị và hỗ trợ từng lớp, không ép thực nghiệm không khả thi. Ablation feature trục gốc vs trục + magnitude; giả thuyết magnitude hỗ trợ xoay nhưng có thể mất thông tin posture. Không tự nhận ý tưởng rotation-invariant là mới ([ví dụ 2020](https://doi.org/10.3390/s20216300)).

### Phương án C: tổng quát hóa giữa nhiều dataset

Dùng tối thiểu hai nguồn gốc khác nhau, ưu tiên ba; ánh xạ nhãn minh bạch. Trong DAGHAR, giao chắc chắn theo bảng tác giả là **sit, stand, walk**; một thí nghiệm khác có thể lấy 5 lớp trên UCI/HAPT + MotionSense sau kiểm định nghĩa. Chọn **one-source → held-out target** theo từng hướng; mở rộng leave-one-source-out. Model và scaler fit trên source, target hoàn toàn khóa; lựa chọn model/hyperparameter qua chia người bên source, hoặc dùng validation từ source khác đã định trước. Không dùng nhãn đích để chọn ngưỡng, model hay feature; nếu có dùng dữ liệu đích không nhãn để adaptation, báo riêng là **unsupervised domain adaptation** và tách sample adaptation với test; nếu có nhãn đích, ghi rõ target-supervised/few-shot. Bảng đo từng hướng chứ không chỉ trung bình vì transfer bất đối xứng.

**Ưu tiên:** A là lõi khả thi; C là phần khó/điểm cộng nếu xác minh tệp và nhãn, B chỉ khi đủ metadata/thời gian. Không bắt buộc gom cả ba. Đây là kế hoạch thực nghiệm của đồ án, **không khẳng định chưa ai công bố** feature, confidence hay transfer.

## 7. Protocol đề xuất: so sánh công bằng, không rò rỉ

### 7.1. Khóa dữ liệu và quy tắc

1. **Chốt câu hỏi và bảng nhãn** trước khi train: `nguồn`, `version/hash`, `lớp gốc`, `lớp đích`, `lý do`, `n bị loại`, `subject`, `trial`, `thiết bị/vị trí`, và giấy phép. Không gộp `running` vào `walking` chỉ vì tên gần nhau; không gọi “khác người” khi không có subject ID đáng tin.
2. Tách subject thành train/validation/test **trước** khi cắt raw thành window. UCI HAR đã cắt sẵn: dùng subject ID và split chính thức, không bẻ ngẫu nhiên các window. Không cắt qua ranh giới người, trial, file hoặc khoảng mất dữ liệu; ghi ngưỡng gap, cách xử lý timestamp trùng/mất đồng bộ. Nếu window chứa nhiều nhãn, quy định trước ngưỡng purity và báo tỉ lệ loại; không dùng nhãn ground truth để lọc data lúc dự đoán thật mà không mô phỏng được.
3. Tiền xử lý độc lập theo từng recording: đơn vị vật lý, body acceleration/total acceleration, định nghĩa kênh, orientation và filter. Nếu resample, ghi thời gian gốc, anti-alias trước downsample, interpolation, khoảng trống tối đa. Không kéo dài nội suy qua gap lớn; không mặc định native 20 Hz có cùng thông tin như 50 Hz hạ mẫu. MotionSense `userAcceleration` và UCI `total_acc` khác nhau; hoặc chọn biến tương ứng có kiểm chứng, hoặc báo thí nghiệm khác representation.
4. `fit` scaler, imputer, PCA, feature selection, class weights/resampling **chỉ trên train của từng fold**; validation/test chỉ transform. Không SMOTE trên toàn dữ liệu trước chia. Không chọn model bằng test, kể cả thông qua early stopping, threshold, cửa sổ hay feature. Tách validation theo người; nếu train-validation quá ít người/lớp, dùng GroupKFold/LOSO bên train và công bố giới hạn.
5. Một mô hình chỉ dự đoán các lớp đã train; nhãn target không nằm trong output không tự xếp vào lớp gần nhất. Nếu subset classes, lọc theo định nghĩa task và báo tỷ lệ bị loại. Dữ liệu cross-dataset phải chung lớp/kênh/đơn vị/độ dài; **cùng số cột không chứng minh cùng ý nghĩa**.
6. Cố định seed, version thư viện, manifest subject, lớp, filter và tham số; bảo đảm các model chung split, dữ liệu, nhãn và chỉ khác thành phần đang so. Phân biệt benchmark chạy độc lập từng bộ với train A → test B; với gộp nhiều nguồn, giữ ID `(nguồn, subject)` nhưng phải kiểm người xuất hiện ở nhiều nguồn có thể được nối danh tính — namespace **không** tự xử lý overlap thật.

### 7.2. Ma trận thí nghiệm tối thiểu và mở rộng

| ID | Câu hỏi & cấu hình | Baseline / biến thay đổi | Mục tiêu đầu ra |
|---|---|---|---|
| E0 | Mỗi dataset, subject-disjoint, task lớp chung khả dụng | Majority + LR + RF; feature time-domain, cùng preprocessing, 1 split test khóa và GroupKFold theo người trên train | Chứng minh pipeline chạy, macro-F1/accuracy, confusion, per-subject. Không cần cả nhóm chạy tất cả model. |
| E1 | Có thêm feature tần số / mô hình mạnh hơn giúp gì? | RF time-only vs RF time+FFT, hoặc LR vs SVM vs RF, mọi yếu tố còn lại cố định | So delta macro-F1 và chi phí CPU; chọn bằng validation, không kết luận nhân quả từ những run khác split. |
| E2 | Smartphone thiếu gyro? | Acc-only vs acc+gyro trên **cùng window và cùng người có đủ cả hai sensor**, model cố định | Thay một biến; báo mất mát/chi phí; không kết luận mọi máy đều có gyro. |
| E3, tùy chọn | DL có đáng đánh đổi? | 1D-CNN chuỗi vs RF feature; chung raw source, split, lớp, duration và sensor, budget tuning ghi rõ | Macro-F1 + thời gian train/inference, model size. Representation cố ý khác; không khẳng định khác biệt chỉ do thuật toán. |
| E4, tùy chọn | Model chịu miền mới? | A → B và B → A; chung các lớp/kênh; so baseline cùng-dataset theo người | Metric từng hướng + ma trận nhầm lẫn. Không tuning theo target. |
| E5, tùy chọn | Độ tin cậy/chậm trễ | RF trước/sau calibration; ngưỡng chọn trên validation; hoặc so 2–3 độ dài window từ raw với cùng người | Reliability, risk–coverage / chất lượng và latency. Cần có raw, không tạo window mới từ các window chồng lấn UCI v1. |

**Tối thiểu hai dataset** không yêu cầu áp tất cả thử nghiệm lên tất cả bộ. Nếu cần ba bộ: E0 cho mỗi bộ; E1 chỉ một bộ chính và kiểm lại trên một bộ khác; E3 hoặc E4 là mở rộng. Chỉ báo rằng đang so **cùng dữ liệu/split** khi đúng: LR/SVM/ RF với chung feature thì trực tiếp hơn so RF feature với CNN raw.

### 7.3. Metric, độ bất định và ý nghĩa

- **Chính:** macro-F1 theo các lớp có trong task đã công bố, support từng lớp; **phụ:** accuracy, balanced accuracy, precision/recall/F1 từng lớp và ma trận nhầm lẫn. Nếu test không có một lớp, phải ghi `undefined`, số support, và nêu rõ quy ước averaging; không báo ngầm F1 = 0 hay bỏ lớp mà không nói.
- **Theo người:** tính macro-F1/accuracy từng subject với thông tin lớp hiện diện; so phân phối trung vị, tứ phân vị, người kém nhất, số window. Kết quả gộp window và trung bình theo người trả lời hai câu hỏi khác nhau. Với subject ít lớp, nêu quy tắc averaging và không so các F1 không cùng tập lớp.
- **Sai số:** confusion normalized theo lớp, các cặp dễ nhầm như ngồi/đứng hoặc đi/cầu thang; kiểm lỗi theo sensor, vị trí, độ dài record và thời gian, nêu giả thuyết chứ không bịa nguyên nhân. Chỉ phân tích metadata tồn tại.
- **Độ tin cậy:** nhiều fold/split theo người nếu có đủ dữ liệu; báo từng fold và phương sai/độ lệch chuẩn, số người. Có thể bootstrap theo **subject**, không theo window độc lập; nhóm nhỏ thì khoảng ước lượng không ổn định. Không chọn seed tốt nhất hay làm nhiều test significance với n rất nhỏ rồi khẳng định hơn hẳn.
- **Chi phí:** mô tả CPU/GPU/RAM, phiên bản, số luồng, thời gian train và inference **bao gồm feature extraction**, kích thước model và batch size; phép đo trên laptop/Kaggle không chứng minh pin, RAM hay latency trên điện thoại. 3 s window tạo trễ thu thập ít nhất ~3 s cho dự đoán đầu tiên, chưa tính xử lý.

## 8. Kế hoạch đọc và tổng hợp cho ba thành viên

Mỗi người tự đọc nguồn gốc và tự chạy pipeline đầy đủ cho phần được giao **sau khi nhóm chốt**; phân công dưới đây là ví dụ không áp đặt người/model và không bắt tất cả chạy mọi mô hình.

| Cụm | Bộ công trình ưu tiên | Deliverable nghiên cứu | Phạm vi thử nghiệm riêng đề xuất nếu được chấp thuận |
|---|---|---|---|
| A — ML & tái lập | Quiroz, UniMiB, [KU-HAR notebook](https://www.kaggle.com/code/niloy333/har-classification-using-randomforest) | Tóm tắt feature, classifier, split, lỗi; benchmark paper vs notebook. | 1 dataset, pipeline trọn vẹn majority/LR/RF, feature, group split, báo lỗi. |
| B — đa miền & dataset | DAGHAR, nguồn UCI/HAPT, MotionSense, WISDM/HHAR | Bảng nguồn và mapping nhãn, unit, sensor, licenses, kiểm liên hệ cohort và split. | 1 dataset khác + pipeline trọn vẹn LR/RF; nếu chọn cross-dataset, hỗ trợ mapping và train A→B theo protocol đã chốt. |
| C — DL & độ tin cậy | Trabelsi, Turdalyuly smartphone-only, Roy hoặc RealLifeHAR correction | Tóm tắt CNN1D, ablation, calibration và điều kiện thực địa. | 1 dataset/setting khác + pipeline trọn vẹn baseline LR hoặc RF và 1D-CNN **hoặc** calibration; không bắt buộc cả hai. |

Các nhóm công trình có chồng lấn vừa đủ để kiểm chéo: A và B cùng rà DAGHAR split; B và C cùng rà nhãn WISDM; C và A cùng so RF/CNN. Mỗi người gửi báo cáo, config, log/manifest, metric theo định dạng chung; cả nhóm họp quyết định so sánh và hợp nhất. Ai phụ trách dataset nào cần tự xử lý đầu–cuối, không chỉ làm một công đoạn, nhưng không nhân ba toàn bộ chi phí huấn luyện. Với datasets khác nhau, phải có **ít nhất một baseline chung** và quy tắc thống nhất nếu muốn so sánh; không suy model A hơn B chỉ vì A chạy trên dataset dễ hơn.

### 8.1. Kế hoạch 1–2 tuần (gọn, ưu tiên hoàn thành)

- **Ngày 1–2:** đọc 2 survey/benchmark, mỗi người nhận 2–3 paper theo cụm, dùng mẫu bên dưới; họp chốt câu hỏi, tối thiểu 2 nguồn, 3–5 lớp khả dụng và người dùng. Chỉ tải sau khi nhóm đồng ý, kiểm license/quyền, ID người, nhãn, dung lượng.
- **Ngày 3–4:** từng người lập manifest dữ liệu, split; thống nhất đầu vào, metric, artifact. Cùng kiểm chéo 1 record và phép tính feature; chạy smoke test trên một ít dữ liệu nếu được chấp thuận.
- **Ngày 5–8:** mỗi người chạy pipeline được giao; E0 trước; chọn E1 **hoặc** một phần E2/E3. Lưu config, kết quả validation và dự đoán test khóa sau khi chọn cấu hình.
- **Ngày 9–10:** kiểm split/intersection, tổng hợp số theo người/lớp, lỗi, đo chi phí; dự thảo báo cáo, đối chiếu bài và giới hạn. Ngày 11–14 là buffer lỗi hoặc thêm 1D-CNN/cross-dataset nếu thực sự còn thời gian.

### 8.2. Kế hoạch 1 tháng (có thể mở rộng)

Tuần 1 tổng quan, kiểm truy cập và audit dữ liệu; tuần 2 E0–E1; tuần 3 chọn một trục E2/E3/E4 và lặp split nếu đủ người; tuần 4 phân tích lỗi/chi phí, so với từng paper bằng bảng điều kiện, viết và kiểm tái lập. Kế hoạch chỉ là **ước lượng**, phụ thuộc điều kiện tải, tài nguyên, kinh nghiệm; chưa benchmark CPU/Kaggle. Không yêu cầu download hoặc huấn luyện trong lượt nghiên cứu này.

### 8.3. Mẫu tóm tắt một paper

Sao chép phần sau cho từng bài; điền `chưa rõ` khi không kiểm chứng được, kèm trang/bảng/đường dẫn:

```text
Tên / tác giả / năm / DOI / loại: survey | benchmark | bài gốc | preprint | notebook
Câu hỏi và bối cảnh ứng dụng:
Dataset + version + nguồn gốc + quyền; có độc lập với bộ khác không?:
Người / môi trường / vị trí / thiết bị / tín hiệu / nhãn và cách gộp:
Unit / Hz gốc và xử lý / window, overlap, điều kiện loại:
Chia train/val/test: theo window, session, subject, device hay dataset?
Có cùng người / bản ghi / sensor đồng thời ở cả train và test không? Bằng chứng:
Feature / xử lý: bộ phận nào fit ở đâu? Model và tuning:
Metric cụ thể + số tác giả báo + bảng / bối cảnh để đọc đúng:
Code / data / license / checksum / đã xác minh tới đâu:
Hạn chế tác giả nêu / hạn chế nhóm nhận thấy / điểm chưa rõ:
Có thể tái lập gì bằng tài nguyên nhóm? Nếu không, baseline thay thế:
Đề xuất thay đổi MỘT yếu tố, đối chứng, giả thuyết, rủi ro, metric:
Câu trích dẫn hoặc link trang/bảng (tách quan sát với suy luận):
Người đọc / ngày / người kiểm chéo:
```

**Mẫu bảng đối chiếu:** `bài | nguồn/version | lớp | sensors/window | split/đơn vị độc lập | model/input | metric/test | kết quả | giới hạn | thay đổi nhóm`. Trước khi ghi “hơn paper”, phải chỉ ra nguồn và split, data distribution, metric, classes và budget **tương thích**; nếu không, viết “kết quả trong hai điều kiện khác nhau, không thể so trực tiếp”.

## 9. Câu hỏi còn mở cần nhóm quyết định

1. Nhu cầu thực tế là thống kê một vài hoạt động khi mang máy, hay so khả năng chịu đổi thiết bị/vị trí? Phạm vi không nên là theo dõi mọi hành vi.
2. Ba lớp chung của DAGHAR có đủ hữu ích cho báo cáo? Nếu muốn cầu thang/nhãn 5–6 lớp phải chọn từng bộ gốc thích hợp, đặc biệt WISDM 2019/DAGHAR khác mã hóa.
3. Nhóm chọn 2 hay 3 nguồn gốc? Ai nhận dataset nào? Chọn chỉ một mở rộng: CNN1D, cross-dataset hay confidence?
4. Có đủ dung lượng, thời gian và quyền tải/copy data không? Dataset có subject/trial mapping và lớp đủ ở mỗi split không? Nếu không, đổi nguồn hoặc giới hạn tuyên bố.
5. Chọn đo hiệu năng ở CPU nào/Kaggle ra sao; có cần demo hay chỉ proof-of-concept offline? Không hứa latency hoặc pin khi chưa có thiết bị/đo.

## 10. Truy vết, mức tin cậy và giới hạn khảo sát

- **Nguồn học thuật gốc:** các bài và DOI gắn trực tiếp ở từng hàng; survey/benchmark ở mục 2, nguồn dataset ở mục 3 và paper thực nghiệm ở mục 5. Đối với RealLifeHAR dùng correction; với HARENA ghi rõ preprint v2. Kaggle dùng như ví dụ code, không thay paper hoặc kiểm toán model.
- **Nguồn truy cập được ở mức metadata, chưa xác minh tải/code:** toàn bộ dataset trong mục 3; mức license đã phân biệt nguồn dữ liệu và code, nhưng cần kiểm từng bản, quyền tạo dữ liệu phái sinh, điều kiện redistribution. Không có dữ liệu nào được tải vào repo trong lượt này.
- **Tin cậy cao:** cần phân biệt người mới, dữ liệu mới và người cũ; window chồng lấn có thể làm leakage nếu chia ngẫu nhiên; DAGHAR hai view RealWorld cùng nguồn; thông số/nhãn theo paper gốc được trích.
- **Tin cậy trung bình:** khả năng thực thi trong đồ án với RF/SVM/CNN1D và ba bộ dự kiến — suy luận từ kích thước/tài liệu, chưa chạy. Tốt hơn về accuracy/chi phí, tính ổn định OOD, tương thích label và mức độ độc lập cohort đều cần kiểm nghiệm.
- **Giới hạn:** khảo sát có chọn lọc, không phải systematic review; không phải mọi kết quả được tái lập, một số paper chưa xác minh chi tiết split; landing page có thể thay đổi, ngày truy cập 27/11/2026. Khả năng áp dụng tới người cao tuổi, người khuyết tật hoặc bối cảnh tại Việt Nam chưa được đánh giá.
