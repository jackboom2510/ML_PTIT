# Alam et al. — E2Phish: ensemble và giải thích

**Bài gốc:** Rizwan Alam, Amisha Khune, Tejas V. Kalal & Aditya Nautiyal, *E2Phish: Explainable Ensemble Machine Learning Model for Enhanced Phishing URL Detection*, IEEE CICT 2024, [DOI](https://doi.org/10.1109/CICT64037.2024.10899721), [trang IEEE](https://ieeexplore.ieee.org/abstract/document/10899721). Xuất hiện IEEE Xplore 2025; hội nghị 2024. **Tra cứu:** 2026-11-27. Đọc cho thành viên 1/2/3 nếu muốn ensemble; hiện không phải model bắt buộc. IEEE chỉ cho xem abstract/introduction, **không khẳng định đã đọc toàn văn**.

## Phương pháp, dữ liệu và mức xác minh

IEEE abstract mô tả hard/soft voting và stacking, mutual information chọn feature, giải thích bằng SHAP/LIME/PDP; không nêu split, thành phần feature hay số liệu cụ thể. [Trang IEEE](https://ieeexplore.ieee.org/abstract/document/10899721) trực tiếp dẫn [repo E2Phish](https://github.com/tejas-kalal/E2Phish), nên quan hệ paper–repo được xác nhận bởi chính abstract, không chỉ repo tự nhận. README repo nêu dữ liệu 10.000 mẫu, 50 feature và cân bằng, MI giảm xuống 32; stacking base NB/SVM/DT → meta LR. Các chi tiết này là **repo tự mô tả**, chưa đối chiếu paper đầy đủ hoặc code chạy.

README báo stacking accuracy 97%, precision 96%, recall 98%, F1 97% và tốt hơn voting; chưa xác nhận nguồn feature URL-only, split, domain overlap, selection, test leakage hoặc quy tắc threshold; tuyệt đối không dùng các giá trị này như kết quả của nhóm hay bằng chứng cross-dataset. [README](https://github.com/tejas-kalal/E2Phish).

## Phê bình và cơ chế

Stacking tạo meta-features từ dự đoán base; nếu meta-LR học dự đoán **in-sample** từ base đã fit đúng các mẫu đó, có rủi ro overfit/leak. Đây là nguy cơ thiết kế chung, không phải cáo buộc repo E2Phish; cần kiểm mã để biết cách tác giả làm. MI nếu fit toàn bộ trước split cũng có nguy cơ leakage. SHAP/LIME/PDP giải thích dự đoán có điều kiện theo giả định công cụ, không chứng minh feature là nguyên nhân phishing. [IEEE abstract](https://ieeexplore.ieee.org/abstract/document/10899721).

## Cách thử nếu đủ tài nguyên

Trên từng source, tạo group-disjoint out-of-fold predictions cho base models từ source-train; fit selector/imputer/scaler **trong mỗi inner fold**, rồi fit meta-LR trên các out-of-fold predictions; fit lại base trên source-train và chọn ngưỡng/hyperparameter với source-val trước khi đánh giá các test đã khóa. Đặt cả baseline đơn lẻ và ensemble trên cùng manifest và giới hạn budget, báo wall-clock. Chỉ làm khi được duyệt vì đây là thêm model, không thay hai ML học phần/aux hiện hành. Notebook [base models](https://github.com/tejas-kalal/E2Phish/blob/main/Base_ML_Models.ipynb) chỉ đọc tham khảo; API GitHub trước đó không nhận diện license, cần xác minh quyền trước khi sao chép. Chưa tải data/chạy notebook.
