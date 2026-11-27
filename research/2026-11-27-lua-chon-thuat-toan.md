# Các lựa chọn thuật toán phân loại cho NIDS

**Trạng thái:** danh sách mô hình để phỏng vấn chưa được phê duyệt và chưa chạy thí nghiệm. Cập nhật 27/11/2026. Phạm vi đã thống nhất: benchmark và phân tích lỗi là trọng tâm, có phương pháp học phần, ML ngoài học phần và ít nhất một phương pháp học sâu; đánh giá các nguồn dữ liệu riêng. Các lựa chọn về nền tảng, thời hạn, số lớp và danh sách mô hình ở vòng trước vẫn chờ xác nhận.

## Lựa chọn từ học phần

| Mô hình | Ý tưởng và lý do lựa chọn | Hạn chế hoặc điều kiện |
|---|---|---|
| Logistic Regression | Phân loại tuyến tính, baseline dễ giải thích; thường có điểm/xác suất để chọn ngưỡng. | Quan hệ phức tạp có thể không tuyến tính; cần mã hóa/chuẩn hóa phù hợp, fit bằng train. |
| Random Forest (RF) | Nhiều cây, học tương tác phi tuyến, so sánh tự nhiên với boosting. | Mức dùng RAM và thời gian phụ thuộc kích thước rừng/dữ liệu; tầm quan trọng đặc trưng không chứng minh quan hệ nhân quả. |
| Gaussian Naive Bayes | Baseline xác suất đơn giản, nhanh, có thể giải thích. | Giả định phân phối Gaussian và độc lập có điều kiện có thể không phù hợp với flow. |
| KNN | Dùng láng giềng gần trong không gian đặc trưng; bổ sung góc nhìn dựa trên khoảng cách. | Cần chuẩn hóa; trên dữ liệu lớn chi phí dự đoán cao, phải đo và báo cáo nếu lấy mẫu. |
| Linear SVM | Biên phân loại tuyến tính; so sánh với logistic. | Cần chuẩn hóa; SVM kernel có thể rất tốn tài nguyên. Điểm của Linear SVM không mặc nhiên là xác suất đã hiệu chỉnh. |

## Tăng cường gradient — đã xuất hiện trong assignment học phần

**Đính chính:** assignment `Random-Forest.md` yêu cầu huấn luyện một mô hình gradient boosting và cho phép chọn XGBoost, LightGBM hoặc CatBoost. Vì vậy không nên quảng bá các phương án dưới đây là chắc chắn ngoài học phần; việc cá nhân nào đã chọn/cài đặt phương án nào trong assignment chưa được xác minh.

| Mô hình | Thế mạnh cho bài toán bảng | Đánh đổi và cách dùng |
|---|---|---|
| XGBoost | Cây boosting, học phi tuyến/tương tác; là đối chứng tốt với RF và đã được nêu là lựa chọn trong assignment. | Cần điều chỉnh độ sâu, số cây và regularization trên validation; nhạy với chi phí tính toán, không bảo đảm thắng. [Chen & Guestrin (2016)](https://doi.org/10.1145/2939672.2939785). |
| LightGBM | Gradient boosting tối ưu hóa cho dữ liệu lớn; thêm lựa chọn nếu CICIDS2017 gây áp lực tính toán. | Cần kiểm soát độ phức tạp cây, đo RAM/thời gian; nhanh hơn XGBoost trong trường hợp này hay không phải đo. [Ke và cộng sự (2017)](https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html). |
| CatBoost | Boosting với cơ chế xử lý biến phân loại, đáng xem xét cho UNSW-NB15 có cột categorical. | Cần xác nhận schema và chọn feature hợp lệ; xử lý categorical không tự giải quyết leakage giữa các tập. Chi phí cần đo. [Prokhorenkova và cộng sự (2018)](https://proceedings.neurips.cc/paper/2018/file/14491b756b3a51daac41c24863285549-Paper.pdf). |

Ba thuật toán này cùng họ gradient boosting: thêm cả ba làm tăng ngân sách nhưng ít đa dạng họ mô hình hơn thêm một kiến trúc học sâu. Có thể chọn một làm chính và một làm mở rộng, thay vì mặc định chạy tất cả.

## Học sâu: lựa chọn thay thế hoặc bổ sung

| Mô hình | Cách dùng phù hợp | Đánh đổi |
|---|---|---|
| **MLP / mạng fully connected nhiều lớp ẩn** | Trực tiếp trên vector đặc trưng flow; điểm khởi đầu đơn giản cho CPU hoặc GPU. | Cần mã hóa biến categorical, scaling và early stopping bằng validation; không bảo đảm tốt hơn cây. [Ví dụ FFNN trên UNSW-NB15](https://doi.org/10.3390/jcp3030023). |
| **1D-CNN** | Có thể áp tích chập lên vector flow, hoặc trên một chuỗi có cấu trúc thật nếu nguồn dữ liệu hỗ trợ. Có thể dùng để so sánh với MLP. | Các cột flow không mặc nhiên có thứ tự không gian/thời gian có ý nghĩa: tích chập trên vector đặc trưng phụ thuộc cách sắp cột, không chứng minh học hành vi theo thời gian. Định nghĩa thứ tự trước và công bố; so sánh với MLP trên cùng input. [Ví dụ nghiên cứu NIDS 1D-CNN](https://www.sciencedirect.com/science/article/pii/S2590005626002481). |
| **FT-Transformer** | Transformer điều chỉnh cho dữ liệu bảng; dùng attention giữa các đặc trưng, là hướng nâng cao chưa thấy trong các tài liệu học phần hiện được cung cấp. | Huấn luyện/tuning có thể tốn hơn MLP; cần pilot để đánh giá CPU/GPU, tính ổn định và tính khả thi. Attention không tự chứng minh giải thích nhân quả. [Gorishniy và cộng sự (2021)](https://github.com/yandex-research/rtdl-revisiting-models). |
| **TabNet** | Deep learning cho bảng với attention chọn đặc trưng theo từng bước, có thể khảo sát cùng MLP. | Thêm phụ thuộc và tuning; thông tin attention không bảo đảm là giải thích nhân quả. Pilot và so sánh trên cùng split. [Arik & Pfister (2021)](https://doi.org/10.1609/aaai.v35i8.16826). |
| **LSTM/GRU** | Hữu ích khi có thể xây chuỗi flow theo phiên/thời gian với metadata và quy tắc sắp xếp đáng tin cậy. | Không xem một hàng vector hay thứ tự XLSX chưa kiểm chứng là chuỗi thời gian; cần tránh rò rỉ khi chia theo phiên. Chỉ là lựa chọn có điều kiện, không cam kết khả thi với ba input hiện tại. |

Các nhận xét về chi phí là định tính, phụ thuộc cấu hình và dữ liệu; phải pilot trước khi ước lượng. Không xem các kết quả trong bài tham khảo như kết quả thực nghiệm của đề tài hoặc bảo đảm thắng trên bộ dữ liệu của dự án.

## Các gói đề xuất

- **Gói A — cân bằng:** baseline lớp đa số, Logistic Regression, RF, Gaussian NB; XGBoost; MLP. Có các baseline từ các nhóm khác nhau và một deep learning, phù hợp ngân sách hạn chế; XGBoost đã xuất hiện trong assignment, vì vậy chưa đủ căn cứ gọi đây là phương pháp ngoài học phần. Cần chốt tính khả thi sau pilot.
- **Gói B — học sâu mở rộng:** gói A + 1D-CNN trên vector đặc trưng, kèm mô tả thứ tự cột và so sánh với MLP; không gọi đó là mô hình chuỗi thời gian. Tăng thời gian và chi phí xử lý.
- **Gói C — tabular nâng cao:** gói A + FT-Transformer; chỉ thử sau pilot cho thấy đủ ngân sách, giữ MLP làm đối chứng. Có thể thêm CatBoost hoặc LightGBM nếu còn thời gian, không mặc định chạy tất cả.

Với mọi gói, mỗi bộ được đánh giá trên split chung của chính bộ đó; chọn mô hình và ngưỡng bằng validation, test tách riêng; các bước preprocessing học từ dữ liệu chỉ fit trên train. Phép đối chiếu giữa CICIDS2017 và file IDS2025 không được coi là đánh giá trên hai nguồn độc lập. Không chạy chuyển bộ hoặc LSTM chỉ vì tên mô hình hấp dẫn; phụ thuộc việc xác minh đặc trưng/metadata phù hợp.
