# Grinsztajn et al. — vì sao tree mạnh trên dữ liệu bảng?

**Bài gốc:** Léo Grinsztajn, Edouard Oyallon & Gaël Varoquaux (2022), *Why do tree-based models still outperform deep learning on tabular data?*, [arXiv](https://arxiv.org/html/2207.08815v1). **Tra cứu:** 2026-11-27. Bài hỗ trợ lý do thử RF/XGBoost của thành viên 1–2, không phải benchmark phishing. Một nguồn chính, các phát biểu về khả năng áp dụng ngoài nghiên cứu có độ tin cậy thấp.

## Câu hỏi và benchmark

Bài so tree ensemble với nhiều NN trên 45 dataset bảng nhiều lĩnh vực và nhiều cấu hình, tính cả chi phí tìm hyperparameter. Tiêu chí chọn gồm feature dị thể, d/n < 1/10, loại stream/time-series, loại quá nhỏ và một số tập quá dễ; thiết lập cỡ vừa cắt train về 10.000 mẫu, phân tích cỡ lớn 50.000 trong phần phụ. Đây là **phép chọn có chủ ý**, không đại diện mọi loại dữ liệu hay shift. [§3](https://arxiv.org/html/2207.08815v1#S3).

## Kết quả và giải thích

Abstract báo tree như RF/XGBoost mạnh trên tabular cỡ vừa ngay cả chưa tính ưu thế tốc độ trong benchmark của họ. Các tác giả đề xuất ba thách thức cho NN: chống feature không hữu ích, giữ định hướng trục dữ liệu và học hàm không đều. Đây là các kết luận thực nghiệm trong bộ benchmark, không phải định lý rằng tree luôn hơn neural network. [Abstract và §3](https://arxiv.org/abs/2207.08815).

Phishing nhóm có chuỗi URL và lexical features; so CNN chuỗi với tree lexical đồng thời thay cả đầu vào và kiến trúc. Benchmark ở đây chủ yếu so mô hình trên bảng, loại time series, không trực tiếp đo domain-disjoint, cross-source phishing hay CNN raw URL. [Aljofey](https://doi.org/10.3390/electronics9091514) so CNN theo representation khác và dữ liệu khác, nên hai nguồn không thể dùng để tuyên bố một họ thắng phổ quát.

## Hành động cho nhóm

Chọn RF và XGBoost làm ứng viên có cơ sở cho lexical-table, nhưng train/tune CNN và các baseline bình đẳng theo protocol, công bố ngân sách và representation; tính thời gian inference, training và tuning thực tế, không dự đoán trước. Nếu cần cô lập ảnh hưởng kiến trúc, bổ sung MLP trên **cùng lexical vector** và RF/XGB trên cùng vector; muốn so chuỗi thì cần đối chứng n-gram + LR/SVM. Các ablation là tùy chọn sau khi duyệt, không sửa mục tiêu bằng target test. [Quy chuẩn](../../docs/PHAN-CONG-VA-MO-HINH.md). Mã/dữ liệu benchmark chưa được nhóm tải hay kiểm license.
