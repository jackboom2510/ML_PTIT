# Assignment giảng viên: phạm vi tham khảo

Sáu tệp Markdown trong thư mục này là bản sao nguyên vẹn tài liệu người dùng cung cấp ngày 27/11/2026. Chúng dùng để hiểu kiến thức và phong cách đánh giá học phần, **không chứng minh từng thành viên đã làm thành công mọi phần** và không tự động thay thế đề bài/chấm điểm của đồ án. Cần kiểm tra quyền chia sẻ trước khi đưa các tệp ra kho hoặc không gian công khai.

| Tệp | Nội dung liên quan đề tài | Điểm có thể vận dụng |
|---|---|---|
| [Logistic-Regression.md](Logistic-Regression.md) | Logistic từ NumPy; One-vs-Rest so với multinomial, chọn ngưỡng và chi phí FP/FN. | Định nghĩa positive class và chi phí, chọn ngưỡng trên validation; loss, macro-F1, log-loss, test cuối. |
| [Random-Forest.md](Random-Forest.md) | ID3, cắt tỉa, bagging, RF, OOB, gradient boosting; assignment cho chọn GradientBoostingClassifier, **XGBoost, LightGBM hoặc CatBoost**. | Cùng split/ngân sách; OOB hợp lệ, biến thiên theo seed, diễn giải độ quan trọng cẩn thận. Những thuật toán này **đã được nêu trong assignment**, không coi là chắc chắn ngoài học phần. |
| [KNN-ProbModel.md](KNN-ProbModel.md) | KNN, khoảng cách và voting; Gaussian Naive Bayes và Gaussian hiệp phương sai đầy đủ. | Fit tiền xử lý trong từng fold, tách test; phân biệt chất lượng phân loại và xác suất. |
| [SVM.md](SVM.md) | SVM tuyến tính, kernel đa thức/RBF và ảnh hưởng scaling, C, gamma. | So sánh dưới cùng protocol; lưu ý chi phí kernel trên dữ liệu lớn. |
| [Unsupervised-Learning.md](Unsupervised-Learning.md) | K-means, phân cụm phân cấp, phần mở rộng tùy chọn là phát hiện ngoại lai. | Phân cụm đã có trong học phần; phân cụm và phân loại có giám sát không phải cùng nhiệm vụ. |
| [Linear-Regression.md](Linear-Regression.md) | Hồi quy tuyến tính, Ridge/LASSO, mở rộng hàm cơ sở và chẩn đoán phần dư. | Hỗ trợ kiến thức tối ưu/regularization; **hồi quy tuyến tính dự đoán số không phải baseline phân loại xâm nhập mặc định**. |

## Ảnh hưởng đến phương án đồ án

- Cập nhật các bản đề xuất cũ: XGBoost, LightGBM, CatBoost đã **được nêu như lựa chọn** trong bài tập gradient boosting. Không biết người học đã chọn thuật toán nào và không thể gọi bất kỳ thuật toán nào trong ba thuật toán này là chắc chắn ngoài học phần dựa trên tài liệu đã nhận.
- MLP sâu, autoencoder hoặc FT-Transformer không xuất hiện trong sáu assignment này và các phần slide đã đọc, nhưng chỉ có thể nói **chưa thấy trong tài liệu được cung cấp**, không khẳng định chúng không được dạy ở nơi khác. Việc lựa chọn phương án ML/học sâu mở rộng vẫn chờ thống nhất.
- Một số bài tập yêu cầu tự viết NumPy; đó là yêu cầu của **từng assignment**, không mặc định bắt buộc viết lại toàn bộ mô hình cho dự án nhóm. Nên kiểm tra yêu cầu chấm điểm đồ án khi có.
- Các assignment khuyến khích câu hỏi thực nghiệm, so sánh công bằng, chỉ học preprocessing trên train, lựa chọn theo validation và phân tích lỗi/giới hạn. Chi tiết protocol cho đề tài vẫn chưa được chốt.

## Kiểm tra toàn vẹn bản sao

```text
a838083d2955d750f1ee3d4bc04b140ea3cc8a0627d9dea3bd677d0759e0382b  KNN-ProbModel.md
4414ae9b65a4aeb6caab7f526e52f20d8ab256827d9d6079c2eccb92db117164  Linear-Regression.md
e4e92ce7011b8093235758494578a01c5d974ff835c146d3e70e466958c865d3  Logistic-Regression.md
10226c77f6e9ec5e1953bcbba6915df77964b99c0ba1c4b2c1ce6025f845b427  Random-Forest.md
13cfe32d83859c4731b686695ebd64751ecaaf466b37664935b9fb38ef4afcb0  SVM.md
45b0b91faeb0e5c7025db93e55b25accf503aebd21df6b8beb55313fbfc9f68c  Unsupervised-Learning.md
```

SHA-256 ghi theo bản nhận trong phiên này; nếu giảng viên gửi bản chỉnh sửa, ghi nhận là phiên bản khác thay vì âm thầm ghi đè.
