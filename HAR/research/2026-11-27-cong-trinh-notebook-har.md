# Công trình, notebook và mã tham khảo cho HAR

**Ngày 27/11/2026.** Phân biệt nghiên cứu đã công bố với notebook/dự án cộng đồng. Đã xem trang và một số cell/README; **chưa tải dataset, chạy notebook hay xác nhận kết quả/giấy phép đầy đủ**. Trích dẫn paper/dataset gốc khi dùng; kiểm quyền từng mã, bản dữ liệu và thư viện.

## 1. Bài báo

| Nguồn | Phạm vi và bằng chứng | Giá trị và giới hạn |
|---|---|---|
| [Trabelsi, Françoise, Bellik (2022), MOCO](https://doi.org/10.1145/3537972.3537996), [bản thảo](https://hal.science/hal-03711295v1/document) | RF, CNN1D, LSTM và CWT-CNN2D; UCI HAR, MotionSense, WISDM phone cùng nguồn wearable; tác giả nêu chia 70/30 theo người. | Gần đề tài nhất để tái hiện **một phần ý tưởng**; CWT-CNN2D biểu diễn tín hiệu như ảnh nên không cần dùng nếu tránh ảnh. Chưa xác nhận code chính thức. |
| [Turdalyuly và cộng sự (2026)](https://www.mdpi.com/2413-4155/8/11/375), [repo v1.0.0](https://github.com/Turdalyuly/cross-dataset-har-benchmark/releases/tag/v1.0.0) | Benchmark 5 bộ, 4 lớp, 3 trục gia tốc, chia theo người; có kiểm tra cross-dataset. | Ba bộ điện thoại cộng hai bộ wearable. Repo chỉ xác nhận audit/tái hiện feature phía tác giả; chưa huấn luyện lại toàn bộ trên máy độc lập. Cần kiểm license và phụ thuộc trước dùng. |
| [Voicu và cộng sự (2019)](https://doi.org/10.3390/s19030458) | Nhận biết hoạt động từ cảm biến smartphone, có ứng dụng Android. | Tham khảo bối cảnh ứng dụng; không chứng minh dự án nhóm đã chạy trên thiết bị. |
| [Tổng quan npj Digital Medicine (2021)](https://www.nature.com/articles/s41746-021-00514-4) | Tổng quan HAR smartphone, vấn đề vị trí, người và điều kiện sử dụng. | Dùng cho phần bối cảnh và giới hạn thay vì suy diễn accuracy sang thực địa. |

## 2. Kaggle

| Notebook | Nội dung | Lưu ý |
|---|---|---|
| [Essam Mohamed — HAR scientific perspective](https://www.kaggle.com/code/essammohamed4320/human-activity-recognition-scientific-prespective/notebook) | UCI HAR, EDA, Logistic, SVM, RF, XGBoost và các model khác. | Học EDA/baseline, tự kiểm split/validation và preprocessing trước khi tái sử dụng. |
| [Asma Houimli — Human Activity Recognition](https://www.kaggle.com/code/asmahwimli/human-activity-recognition) | UCI HAR, signals/features, GRU và fully connected. | Notebook gọi một phần tín hiệu là raw nhưng UCI đã lọc/cắt window. Kiểm cách chọn validation và không dùng test để tune. |
| [Hissain — MotionSense Using LSTM](https://www.kaggle.com/code/hissain/motionsense-dataset-using-lstm/script) | Đọc MotionSense, tạo chuỗi và LSTM. | Bản hiện tại Kaggle báo lỗi, trang hiển thị lần chạy thành công trước; code bỏ subject/session trước chia và window sau khi nối dữ liệu, không đảm bảo subject-disjoint hoặc ranh giới phiên. Chỉ học code, cần thiết kế lại split/window. |
| [Akshat Jain — WISDM phone/watch](https://www.kaggle.com/code/akshatjn000/smartphone-and-smartwatch-activity-and-biometrics) | Đọc `raw/phone/accel`, tạo window, Conv2D. | Chia ngẫu nhiên sau tạo window và dùng test làm validation; không dùng làm bằng chứng subject-disjoint, không nên bê protocol. Bài dùng Conv2D, không cần cho phạm vi CNN1D. |

## 3. Dự án GitHub

| Dự án | Dataset và phương pháp | Điều cần kiểm |
|---|---|---|
| [MotionSense HAR on Unseen People](https://github.com/isuruamarasingheu/motionsense-har-unseen-subjects) | README mô tả RF, MLP, CNN1D; 16/4/4 người; notebook EDA, pipeline, lỗi; có hướng dẫn CPU. | Gần nhất để xem toàn pipeline. Data gốc không kèm; kết quả và thời gian là của tác giả, chưa tái lập. Kiểm quyền mã/dữ liệu. |
| [WISDM smartphone time series](https://github.com/zehra-ozkan/Human-Activity-Recognition-Using-Smartphone-Sensor-Time-Series) | WISDM 2019 phone; README mô tả RF/SVM/MLP/LSTM/GRU, subject-disjoint, cửa sổ đa độ dài. | Chọn top 5 lớp trên toàn bộ 51 người, gồm ăn/uống; khác lớp đề xuất và cần xác định lớp trước hoặc chỉ dựa trên train. Repo chứa data lớn, cân nhắc quyền/dung lượng. |
| [HAR with WISDM sensor data](https://github.com/aX200800/Human-Activity-Recognition) | Notebook WISDM-51 phone, RF và CNN1D, README mô tả GroupKFold và TFLite. | Chưa kiểm toàn bộ implementation hay deploy thiết bị; kết quả khá thấp trong protocol tác giả, không áp vào nhóm. |
| [aiff22/HAR](https://github.com/aiff22/HAR) | Mã tham chiếu cho UCI HAR và WISDM bản cũ; RF, KNN, CNN. | Phụ thuộc Python 2.7 và MATLAB/Octave theo README; chi phí cập nhật cao. WISDM cũ không phải WISDM 2019. |

## 4. Sử dụng có trách nhiệm

Ưu tiên paper Trabelsi để nêu cơ sở học thuật, notebook UCI để học EDA, dự án MotionSense để tham khảo kiến trúc pipeline. Không đồng nhất accuracy khác tập lớp/split/metric; không gán kết quả nguồn là kết quả của nhóm. Notebook cảm biến không tự là hệ thống IoT hoàn chỉnh; muốn ứng dụng thật phải có thu thập, truyền/lưu, bảo mật và kiểm thử phù hợp. Không chạy mã bên ngoài trước khi kiểm quyền và được nhóm cho phép.
