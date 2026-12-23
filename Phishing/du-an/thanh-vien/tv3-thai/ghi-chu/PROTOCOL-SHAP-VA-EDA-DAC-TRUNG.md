# Protocol bổ sung: EDA đặc trưng V0 và giải thích SHAP

Đây là phân tích thăm dò sau khi đã xem các kết quả A/B. Không thay đổi, chọn lại ngưỡng hay chọn model bằng kết quả SHAP; không chạy hoặc biến đổi CNN. Dùng hai file đầu vào khớp SHA-256 trong `KET-QUA-CHAN-DOAN-CHEO-DATASET.json`, cùng audit và split toàn cục (tldextract 5.3.0, seed 42), nhãn 0 benign/1 phishing, loại URL không hỗ trợ và giữ bản trùng.

## EDA đặc trưng

Với từng nguồn và nhãn trên **train**, tính median, Q1, Q3, tỷ lệ khác 0 và số dòng cho từng đặc trưng trong 17 đặc trưng URL-only V0. Đặc trưng chữ số/chữ cái và dấu là số đếm trên toàn URL, không phải tính riêng theo hostname/path/query. HTTPS là cờ nhị phân; entropy là Shannon theo ký tự chuỗi, không phải entropy mật mã. Các nhóm: độ dài toàn URL; hostname; path; query; scheme; chữ cái/chữ số; dấu ký tự; entropy. Chỉ số mang tính mô tả theo dòng, duplicate được giữ; các nhóm domain có thể có nhiều dòng. Không công bố URL/domain.

## Model và mẫu giải thích

- Fit lại V0 RF và LinearSVC cho mỗi nguồn A/B với hai cấu hình: baseline gốc và cấu hình chọn bằng CV đã lưu trong `KET-QUA-KIEM-DINH-SIEU-THAM-SO.json`. Không chỉnh cấu hình khi xem SHAP; xác minh ngưỡng và metric validation cùng nguồn khớp kết quả đã lưu. Fit và scaler chỉ dùng train nguồn.
- Giải thích 100 dòng benign và 100 dòng phishing được lấy ngẫu nhiên không hoàn lại từ **validation của mỗi nguồn**, theo dòng, seed 2026. Các mô hình dùng cùng mẫu của từng đích để đối chiếu. Nếu một lớp không đủ 100 dòng, dừng. Lưu số dòng và số domain, nhưng không lưu domain hoặc danh sách mẫu. Mẫu cân bằng nhân tạo không đại diện prevalence thật. Các mô hình đều tính SHAP trên mẫu này, không chỉ các dự đoán đúng. Các dòng trong cùng miền có thể phụ thuộc; không diễn giải là 200 quan sát độc lập.
- RF: `shap.TreeExplainer` `feature_perturbation="tree_path_dependent"`, `model_output="raw"`, giải thích đầu ra `predict_proba` của lớp phishing 1; giá trị nền lấy từ thống kê số mẫu đi qua nút được lưu trong cây sau fit trên source-train, không lấy validation làm nền. Phương pháp này và các feature tương quan có thể dẫn đến phân bổ đóng góp khác so với interventional.
- LinearSVC: `shap.LinearExplainer` với masker `Independent` lấy tối đa 256 dòng train nguồn chọn không hoàn lại seed 2027, chuẩn hóa bằng scaler đã fit trên train. Giải thích `decision_function` (margin, không phải xác suất); nền là kỳ vọng trên background mẫu. Background không lấy từ target. Với đặc trưng tương quan, độc lập giả định trong phép thay thế tạo tổ hợp không thực tế và phân bổ phụ thuộc định nghĩa giá trị thiếu.
- Kiểm tra cộng tính `base + Σφ = score` cho từng mẫu (sai số tuyệt đối tối đa < 1e-5); xác nhận output class 1 và không nhầm trục. Ghi sai số, phiên bản, số mẫu/nền. Không lưu đầu vào, background, giá trị từng URL hay mô hình.

## Tổng hợp và diễn giải

Tính riêng từng tổ hợp model / cấu hình / nguồn train / nguồn validation / nhãn thật: mean(|φ_j|), mean(φ_j), và nhóm đặc trưng bằng mean(|Σ_{j thuộc nhóm} φ_j|), mean(Σφ_j). Tổng theo nhóm trước khi lấy trị tuyệt đối cho phép đóng góp trái dấu triệt tiêu; không diễn giải là tổng mean(|φ|) của từng feature. Dấu dương làm tăng score phishing so với giá trị nền, không đồng nghĩa đặc trưng có giá trị cao hay gây ra phishing. Tách nhãn, không suy rộng tỷ trọng mẫu cân bằng sang tập thật. Điểm RF theo xác suất model, SVC theo margin: không so sánh trực tiếp độ lớn giữa hai model. Hai phương pháp/nền khác nhau, dữ liệu tương quan và mối quan hệ theo miền ảnh hưởng SHAP; đây không phải nhân quả, không phải xác nhận hệ thống hay nghiên cứu độ ổn định SHAP. Các validation nguồn được dùng để chọn ngưỡng, test A/B cũng đã từng xem; mọi kết luận là hậu nghiệm thăm dò.
