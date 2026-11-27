# Tổng quan các phương án NIDS đã công bố gần đề tài

**Ngày khảo sát:** 27/11/2026. **Trạng thái:** tài liệu nghiên cứu và phương án đề xuất, chưa chọn thiết kế cuối, chưa huấn luyện hay tái lập các bài. Đọc trang nhà xuất bản, tóm tắt và các phần phương pháp/kết quả liên quan khi truy cập được; riêng XGTFormer chỉ đọc được phần giới thiệu/tóm tắt. Đây là khảo sát có chọn lọc theo mức gần đề tài, không phải systematic review hay danh sách toàn bộ nghiên cứu.

**Từ khóa tìm kiếm chính:** `UNSW-NB15 CICIDS2017 intrusion detection machine learning deep learning XGBoost`, `feature selection stacking`, `lightweight CNN`, `transformer XGBoost`; ưu tiên bài gốc, nguồn nhà xuất bản và thông tin dữ liệu từ tác giả. Ưu tiên nguồn nghiên cứu trên cả UNSW-NB15 và CICIDS2017, đồng thời nêu rõ nghiên cứu chỉ dùng một trong hai. Tìm riêng IDS2025 theo tên và người công bố; trong các kết quả đã kiểm tra chưa tìm được công trình NIDS có thể xác minh đã sử dụng chính tệp địa phương, không kết luận chưa tồn tại công trình nào như vậy.

**Cảnh báo khi đọc kết quả:** số liệu dưới đây thuộc công bố gốc, không phải số liệu dự án. Dataset, bản sao, chia tập, cách gộp nhãn, tiêu chí chọn mô hình và độ đo có thể khác; không được xếp hạng phương pháp bằng cách so các con số từ những bài khác protocol. Kết quả tốt trong dataset không tự chứng minh hiệu quả mạng thực tế, trên bộ khác, hay phát hiện tấn công zero-day.

## 1. Alsaffar và cộng sự (2024): chọn đặc trưng + stacking RF/CatBoost/XGBoost/MLP

**Công bố:** Alsaffar, A. M., Nouri-Baygi, M. & Zolbanin, H. M., “Shielding networks: enhancing intrusion detection with hybrid feature selection and stack ensemble learning”, *Journal of Big Data* 11, 133 (2024), [DOI 10.1186/s40537-024-00994-7](https://link.springer.com/article/10.1186/s40537-024-00994-7). Nguồn: bài báo gốc toàn văn truy cập mở.

**Thiết kế:** UNSW-NB15 và CICIDS2017; nhị phân và đa lớp. Nhóm dùng mutual information kết hợp Boruta để chọn đặc trưng; RF, CatBoost, XGBoost là base learners, MLP là meta-learner trong stacked ensemble, mô tả five-fold CV cho base learners. Nhóm gộp các nhãn DoS và Web Attack trong CICIDS2017. Bài báo nói gộp train/test và chia lại ngẫu nhiên 80% train, 20% cho test/validation; vì vậy không coi kết quả như đánh giá trên split UNSW chính thức. Bài mô tả MLP meta-learner **một lớp ẩn**, nên bản thân lựa chọn đó không thay thế yêu cầu xây và đánh giá riêng một mô hình học sâu nhiều lớp của đề tài.

**Kết quả tác giả báo cáo:** nhị phân UNSW accuracy 95,34%, F1 93,62%, FPR 4,2%; đa lớp UNSW accuracy 84,88%, F1 84,15% với 27 đặc trưng. Riêng CICIDS2017 đa lớp accuracy/F1 99,92% với 37 đặc trưng. Không coi F1 đa lớp nêu trong bài là macro-F1 nếu chưa xác minh loại trung bình trong mã/chi tiết. Máy báo cáo 32 GB RAM, RTX 3070 8 GB; không suy diễn thời gian có thể chạy trong sandbox 3,85 GiB.

**Có thể học:** so sánh ensemble với từng thành phần riêng trên cùng dữ liệu, báo cáo nhị phân/đa lớp và FPR; phân tích tính hữu ích của chọn đặc trưng. **Giới hạn khi vận dụng:** bài không đủ rõ trong phần đã đọc việc fit mọi bước lọc/chuẩn hóa chỉ trong train từng fold; cần kiểm chứng trước khi tái lập, không khẳng định đã có leakage. Đối với đề tài, fit selector/encoder/scaler bên trong từng fold và tạo dự đoán out-of-fold cho meta-learner; không train meta-learner bằng dự đoán in-sample của base learners. Chưa mặc định cần MI-Boruta vì có thể tốn chi phí và không thay thế phân tích lỗi.

## 2. Alsubaei (2025): XGBoost so với mạng neural tối ưu

**Công bố:** Alsubaei, F. S., “Smart deep learning model for enhanced IoT intrusion detection”, *Scientific Reports* 15, 20577 (2025), [DOI 10.1038/s41598-025-06363-5](https://www.nature.com/articles/s41598-025-06363-5). Nguồn: bài báo gốc truy cập mở.

**Thiết kế:** NSL-KDD, UNSW-NB15, CICIDS2017; tác giả khảo sát XGBoost và sequential neural network có tối ưu siêu tham số, nhiều bước tiền xử lý, tập trung phân loại đa lớp. Tác giả báo cáo tối ưu bằng grid search và thay đổi activation, regularization. Tóm tắt báo cáo accuracy mạng tối ưu 96,80% trên UNSW-NB15, 99,53% trên CICIDS2017; đây là kết quả của pipeline và dữ liệu theo bài, **không đủ để kết luận mạng hơn XGBoost trong protocol dự án**.

**Có thể học:** đặt ML cây boosting cạnh mạng fully connected để trả lời câu hỏi liệu độ phức tạp mạng có thực sự cần thiết; báo cáo chi phí tuning, FPR và từng lớp. **Giới hạn:** cần kiểm tra chi tiết bản dữ liệu, trình tự chia/preprocessing và ngân sách grid-search trước khi chọn sao chép; kiểm thử nhiều benchmark riêng không phải cross-dataset transfer. Các tập do CIC/UNSW phát hành trong môi trường tạo dữ liệu có kiểm soát; không coi điểm benchmark là bằng chứng triển khai IoT thực.

## 3. Xu & Fan (2022): Logarithmic Autoencoder + XGBoost

**Công bố:** Xu, W. & Fan, Y., “Intrusion Detection Systems Based on Logarithmic Autoencoder and XGBoost”, *Security and Communication Networks* (2022), article 9068724, [DOI 10.1155/2022/9068724](https://onlinelibrary.wiley.com/doi/10.1155/2022/9068724). Nguồn: bài báo gốc truy cập mở.

**Thiết kế:** UNSW-NB15 và CICIDS2017. LogAE học biểu diễn/tái dựng; tác giả kết hợp từng giá trị input và bản tái dựng bằng trung bình rồi dùng XGBoost phân loại. Bài chia 30% dữ liệu cho train LogAE và 70% cho dữ liệu classifier, sau đó chia dữ liệu classifier 60/40 train/test. Tác giả báo cáo accuracy 95,11% UNSW và 99,92% CIC; các con số không trực tiếp so sánh với các split khác.

**Có thể học:** thử **mô hình lai** sử dụng học sâu cho biểu diễn rồi ML để phân loại; đối chứng XGBoost không có AE. **Giới hạn:** LogAE có lớp logarithm/exponential và quy tắc kết hợp riêng; không gọi một autoencoder thường + XGBoost là tái lập nguyên văn. Tác giả thử nhiều kiến trúc AE và mô tả chọn theo MAE; phải kiểm tra chi tiết cách chọn trước khi khẳng định tái lập. Với đề tài phải tách test trước mọi bước học AE, fit AE/tiền xử lý trên train và chọn bằng validation; extra AE tăng chi phí và cần kiểm tra xử lý đặc trưng có giá trị âm/vô hạn. Thí nghiệm này không tự chứng minh phát hiện tấn công chưa thấy.

## 4. Anwar và cộng sự (2026): 1D-CNN nhẹ cho flow

**Công bố:** Anwar, R. W., Abrar, M., Salam, A. & Ullah, F., “A lightweight 1D convolutional neural network for malicious network traffic detection on heterogeneous benchmark datasets”, *Array* 30, 100925 (2026), [DOI 10.1016/j.array.2026.100925](https://www.sciencedirect.com/science/article/pii/S2590005626002481). Nguồn: bài báo gốc truy cập mở. Bài dùng **CSE-CIC-IDS2018, không phải CICIDS2017**, và UNSW-NB15.

**Thiết kế:** phân loại nhị phân; 1D-CNN gồm 2 lớp tích chập 32/16 filters, global average pooling và sigmoid. Bài xử lý lệch lớp bằng trọng số và SMOTE có điều kiện trên train, chọn ngưỡng theo balanced accuracy trên validation. Tác giả còn mô tả thí nghiệm đa lớp riêng bằng MLP trên CSE-CIC-IDS2018. Tóm tắt báo cáo ROC-AUC 0,9782 và 0,9990 tương ứng; số cụ thể trong mô tả hình ở bài có làm tròn/khác nhẹ, không nên dùng số này để so trực tiếp.

**Có thể học:** kiến trúc nhỏ, báo cáo PR/ROC, ma trận nhầm lẫn và chọn ngưỡng trên validation, dùng UNSW để đối chiếu. Bài có đường dẫn tới notebook trong mục data availability nhưng chưa kiểm tra khả năng tải/tái lập. **Hạn chế quan trọng:** trong mục 3.1–3.2 bài mô tả lọc tương quan, min–max và one-hot rồi mới chia tập; nếu các phép được fit trên toàn bộ dữ liệu trước split thì có rò rỉ thông tin test, dù bài tuyên bố tránh leakage. Cần xác minh notebook trước khi kết luận về triển khai thực tế của tác giả. Tỷ lệ split mô tả 70%, 7,8%, 19,6% cũng không cộng thành 100%; cần đối chiếu mã. Vector feature được xem là pseudo-sequence, **không phải chuỗi thời gian thật**; thứ tự cột có thể tác động CNN. Với đề tài, fit feature filtering/scaler/encoder trên train, không copy trình tự mơ hồ.

## 5. Zhou, Zhu & Cheng (2026): Transformer + XGBoost fusion

**Công bố:** Zhou, H., Zhu, H. & Cheng, H., “XGTFormer: A Hybrid Transformer-Boosted Model for Effective Network Intrusion Detection”, *Algorithms and Architectures for Parallel Processing*, ICA3PP 2025/LNCS 16385, 255–271, xuất bản trực tuyến 2026, [DOI 10.1007/978-981-95-8414-7_15](https://link.springer.com/chapter/10.1007/978-981-95-8414-7_15). Nguồn bài hội nghị; **chỉ đọc được tóm tắt/trang giới thiệu có giới hạn truy cập**.

**Thiết kế theo tóm tắt:** CICIDS2017 và UNSW-NB15; biểu diễn feature tokenizer + Transformer và XGBoost, fusion xác suất có trọng số, huấn luyện có trọng số lớp. Tóm tắt báo cáo accuracy/F1 0,9974/0,9779 cho CICIDS2017 và 0,8584/0,8903 cho UNSW-NB15; chưa rõ loại F1 và chi tiết chia tập trong phần truy cập. Vì thế không coi đây là bằng chứng so sánh ngang hàng hoặc thiết kế đã sẵn sàng tái lập.

**Có thể học:** phương án kết hợp Transformer bảng và cây boosting, phù hợp hướng học sâu nâng cao. **Giới hạn:** cần truy cập toàn văn, kiểm tra mã, điều kiện train/fusion và tài nguyên; nếu không đủ, chỉ xem là ý tưởng. Hệ tương tự do nhóm tự thiết kế phải được gọi là **lấy cảm hứng**, không tuyên bố tái lập XGTFormer. Chọn trọng số fusion trên validation hoặc out-of-fold, không tối ưu trên test. Tùy ngân sách, chỉ so sánh FT-Transformer với XGBoost và MLP mà chưa fusion.

## 6. Sajid và cộng sự (2024): CNN–LSTM và XGBoost–LSTM

**Công bố:** Sajid, M. và cộng sự, “Enhancing intrusion detection: a hybrid machine and deep learning approach”, *Journal of Cloud Computing* 13, 123 (2024), [DOI 10.1186/s13677-024-00685-x](https://link.springer.com/article/10.1186/s13677-024-00685-x). Bài báo gốc truy cập mở.

**Thiết kế:** bốn bộ gồm CICIDS2017, UNSW-NB15, NSL-KDD, WSN-DS; tác giả đề xuất XGBoost/CNN để lựa chọn/trích xuất đặc trưng kết hợp LSTM cho phân loại, đánh giá nhị phân và đa lớp. Có thể tham khảo tổ chức mô hình lai và bảng đánh giá.

**Giới hạn:** việc dùng LSTM không tự chứng minh đầu vào là chuỗi sự kiện theo thời gian thực. Phải xác minh cách tạo thứ tự, ý nghĩa các bước thời gian, chia theo nhóm/phiên và rò rỉ trước khi tuyên bố học hành vi thời gian hoặc áp dụng trên file XLSX không thấy timestamp. Các mô hình lai cần nhiều bước và tài nguyên; đối chứng CNN/MLP và LSTM riêng là cần thiết nếu thử.

## 7. Nghiên cứu về độ tin cậy đánh giá

- **Mondragon và cộng sự (2025):** [Advanced IDS](https://link.springer.com/article/10.1007/s10489-025-06422-4), *Applied Intelligence*, benchmark 14 dataset, bảy nhóm thuật toán, dùng train/validation/test và macro-F1. Đây là nguồn cho cách tổ chức benchmark, không phải đảm bảo bộ chia được tạo từ mọi nguồn của đề tài.
- **Cantone, Marrocco & Bria (2024):** [On the Cross-Dataset Generalization of Machine Learning for Network Intrusion Detection](https://arxiv.org/abs/2402.10974), *IEEE Access*, DOI 10.1109/ACCESS.2024.3472907. Bốn bộ liên quan CIC/LycoS; nhóm báo cáo điểm cao cùng dataset nhưng các phép cross-dataset trong nghiên cứu thường giảm mạnh. Nghiên cứu **không dùng UNSW** như một trong bốn bộ; đây là bằng chứng về rủi ro transfer nói chung, không dự đoán mức giảm của đề tài.
- **Engelen và cộng sự (2021):** [Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study](https://intrusion-detection.distrinet-research.be/WTMC2021/Resources/wtmc2021_Engelen_Troubleshooting.pdf) và **Lanvin và cộng sự (2022/2023):** [Errors in the CICIDS2017 Dataset](https://hal.science/hal-03775466/file/CRiSIS_2022_Maxime_Lanvin.pdf) phân tích những hạn chế của bộ CICIDS2017. Không tự suy ra tất cả lỗi này có mặt trong bất cứ biến thể cụ thể nào, cũng không coi biến thể tên IDS2025 đã sửa hết lỗi.

## 8. Liên hệ với ba nguồn đã chọn

- **UNSW-NB15 và CICIDS2017:** có nhiều công bố cùng dùng cả hai; chọn bài [Alsaffar 2024](https://link.springer.com/article/10.1186/s40537-024-00994-7) làm nền so sánh mô hình/stacking và [Xu & Fan 2022](https://onlinelibrary.wiley.com/doi/10.1155/2022/9068724) làm tham khảo mô hình lai. Hai bài thực hiện đánh giá riêng, không tự chứng minh khả năng chuyển bộ.
- **`IDS2025.xlsx` địa phương:** chưa có đối chiếu checksum với [bản phát hành Mendeley IDS2025](https://data.mendeley.com/datasets/pkskt3fv3v/1). Trang Mendeley mô tả dataset dẫn xuất CICIDS2017, nhưng không thể gắn chắc danh tính đó cho tệp local trước khi kiểm tra. Chưa tìm được bài NIDS đã xác minh dùng đúng tệp local. Áp dụng phương pháp công bố trên file là **thử nghiệm mới của đề tài**, không phải tái lập số liệu của các bài trên.
- CIC và IDS2025 có thể chia sẻ các mẫu hoặc tương đương sau biến đổi; không coi phép chuyển giữa chúng là kiểm thử độc lập, cần đối chiếu provenance/trùng lặp. Nhãn và đơn vị/đặc trưng UNSW–CIC cũng chưa được xác minh tương thích.

## 9. Các hướng nghiên cứu khả thi để lựa chọn — chưa phê duyệt

### Hướng A: Benchmark có phân tích lỗi — người dùng đồng ý chọn làm trọng tâm

Cùng chia dữ liệu và protocol trên mỗi nguồn, so sánh baseline Logistic/RF, XGBoost và MLP nhiều lớp ẩn; đánh giá binary, cân nhắc multiclass sau khi chốt. Kế thừa tư duy benchmark của Mondragon và so sánh ML/DL của Alsubaei, **không phải tái lập nguyên văn**. Điểm nhấn là FP/FN, hỗ trợ từng lớp, FPR và chi phí thay vì chỉ accuracy. Dễ điều chỉnh cho CPU; vẫn cần pilot và kế hoạch nguồn lực, không khẳng định chắc 1–2 tuần sẽ chạy xong full data.

### Hướng B: Mô hình lai có đối chứng

Lấy cảm hứng Xu & Fan, so sánh XGBoost đơn, MLP đơn và AE + XGBoost; fit AE trong train, chọn cấu hình trên validation, báo cáo ảnh hưởng việc thêm AE, chi phí. Có thể khảo sát stacking lấy cảm hứng Alsaffar thay cho AE, nhưng phải dùng OOF và đối chứng base; hai phương án không phải cùng một mô hình. Không cần bắt buộc sao chép LogAE khi chưa kiểm tra đầy đủ chi tiết; nếu AE cơ bản là **biến thể**, không gọi là LogAE-XGBoost.

### Hướng C: Transformer cho dữ liệu bảng

Lấy cảm hứng Zhou và cộng sự, so sánh MLP, XGBoost, FT-Transformer, có thể thử fusion sau khi chọn trọng số trên validation. Chỉ đưa FT-Transformer/fusion vào kế hoạch chính nếu pilot và quyền truy cập mã/tài liệu phù hợp; không coi là tái lập XGTFormer hoặc đảm bảo hiệu năng. Khuyến nghị Kaggle GPU khi sẵn, có đường CPU dự phòng; chưa có xác nhận tài nguyên người dùng.

**Chung cho ba hướng:** không chia tùy tiện theo thời gian khi không có metadata, fit các phép biến đổi/SMOTE/chọn đặc trưng trên train từng fold, giữ test cho đánh giá cuối, đánh giá rare class bằng support và bất định. Thử nghiệm chuyển bộ chỉ thực hiện khi ngữ nghĩa, đơn vị, provenance và nguy cơ trùng mẫu đã được xác minh. Kết quả là kết quả thực nghiệm khi thực sự chạy, không phải số liệu trích dẫn từ bài báo.
