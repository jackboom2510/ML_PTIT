# Prakongsin & Kanjanasurat — LR/RF/SVM và mutual information

**Bài gốc:** Seksit Prakongsin & Isoon Kanjanasurat (2025), *A Comparison of Machine Learning Models Based on Feature Variations for Phishing URL Detection*, ISMSI ’25, tr. 51–57, [toàn văn ACM](https://doi.org/10.1145/3760622.3760637). **Tra cứu:** 2026-11-27. Đọc cho tất cả thành viên có LR/RF/SVM. Số liệu là một nghiên cứu, tin cậy vừa về nội dung nguồn, không tái lập.

## Dữ liệu và quy trình

Tác giả mô tả tập 5.715 legitimate + 5.715 phishing, 87 feature ban đầu, thêm 43 feature từ dữ liệu bổ sung, tổng 130; sau đó bỏ string, min-max scale, chọn feature mutual information và chia train/test 80/20. Bài mô tả thứ tự preprocessing/MI trước split trong §2, nhưng không công bố đủ mã để xác minh fit thực tế; **nguy cơ leakage** cần kiểm, không khẳng định chắc xảy ra. [§§2.1–2.4](https://dl.acm.org/doi/10.1145/3760622.3760637).

Mười feature được chọn ở ngưỡng MI ≥0,22 bao gồm web traffic, Google index, domain age, HTML line length, hyperlinks và PageRank: **không phải feature chỉ trích từ raw URL**. Dù tiêu đề nêu phishing URL, bài dùng cả nội dung trang/dịch vụ ngoài. Cần kiểm khả năng ghép 43 feature theo sample cũng như nguồn/định nghĩa thực trước khi cố tái lập. [Table 3](https://dl.acm.org/doi/10.1145/3760622.3760637#tb3).

## Kết quả và giới hạn

Table 4 (10 feature) báo accuracy LR 87,62%, SVM 89,94%, RF 95,36%, NB 82,76%; F1 RF 95,18%. Với 38 feature RF đạt 96,89% và với 87 feature 97,03% theo Table 5, nên kết quả 10 feature không phải cao nhất về accuracy tuyệt đối. Paper có chỗ ghi 97,02% cho 87 feature, khác bảng 97,03%. So sánh với các nghiên cứu trước có thể khác split/preprocessing; chênh vài phần trăm không tự chứng minh một phương pháp hơn. [§3](https://dl.acm.org/doi/10.1145/3760622.3760637#tb4).

Balanced dataset và 80/20 cùng nguồn không chứng minh FPR ở deployment, domain-disjoint hay khả năng chuyển. Ngay khi dùng cùng 10 feature, hyperparameter/chi phí/seed chưa đủ rõ trong phần đọc để tuyên bố so sánh công bằng hay tái lập. Khác biệt representation so với [Aljofey](https://doi.org/10.3390/electronics9091514) ngăn so accuracy trực tiếp.

## Đề xuất nhóm

Ba thành viên có thể tham khảo MI như **ablation tùy chọn**, không sao chép mười feature ngoài phạm vi URL-only. Đặt imputation/scaling và MI trong sklearn Pipeline và fit lại trên từng source-train fold; lựa chọn số feature bằng group-validation nguồn, chốt trước test. Khi fit lại sau chọn cần nêu rõ có gộp validation hay không; không dùng MI với toàn corpus hoặc target label. Duy trì model không selection cùng budget để đo tác động. [Quy chuẩn nhóm](../../docs/PHAN-CONG-VA-MO-HINH.md); chưa xác minh code/data/giấy phép và chưa thực thi.
