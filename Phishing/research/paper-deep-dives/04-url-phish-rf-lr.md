# Linh & Hung — URL-Phish v1, RF và MiniLM + LR

**Bài gốc:** Dam Minh Linh & Tran Cong Hung (2025), *A feature-engineered dataset of benign and phishing URLs for machine learning and large language models evaluation*, Data in Brief 63, 112162, [toàn văn](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552964/), [DOI](https://doi.org/10.1016/j.dib.2025.112162). **Tra cứu:** 2026-11-27. Đọc cho thành viên 1/2 (RF/LR). Nguồn chính mô tả dataset và baseline, không được nhóm xác minh bằng file hoặc thực nghiệm.

## Dataset và tín hiệu

Paper v1 mô tả 111.660 URL: 100.000 benign, 11.660 phishing; label 0 benign/1 phishing; 22 feature số, ba cột tham chiếu URL/domain/TLD và một label. Benign từ nguồn domain tin cậy, phishing PhishTank từ 2024–2025; tác giả mô tả bỏ trùng, URL sai, lower-case toàn bộ URL. Họ nói cột tham chiếu không dùng làm feature cho RF nhưng MiniLM lại dùng URL như input — đây là hai pipeline biểu diễn khác nhau. Dataset v2 là ứng viên nhóm, không được suy schema/quyền/số mẫu v1 sang v2. [§3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552964/#sec0003).

## Thiết kế và kết quả

Tác giả báo random 75/10/15, RF trên lexical số so với MiniLM embedding + LR, và §4 nêu test ROC-AUC 98,9% cho RF, 99,4% cho MiniLM+LR. Không có chứng cứ split tách domain/cross-source. Accuracy cao trong một tập không khẳng định khả năng transfer hay FPR ngoài thực tế. [§4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552964/#sec0004).

Quan trọng hơn, các số mô tả có mâu thuẫn: §4 viết confusion RF có 14.877 TN, 123 FP, 2.257 TP, 233 FN — tổng **17.490**, không bằng 15% × 111.660 = **16.749**; trong đó 2.490 positive vượt 15% × 11.660 = 1.749. Hình/nguồn có thể phản ánh split/dataset khác hoặc sai sót, chưa biết nguyên nhân. Cùng §4, đoạn mô tả precision của RF/MiniLM dường như đảo so với phần trước; abstract ghi AUC test đều trên 0,99 trong khi §4 ghi RF 0,989. Không khẳng định điều chỉnh nào là đúng khi chưa kiểm mã và dữ liệu gốc. [Paper §4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552964/#sec0004).

Nguồn benign/phishing khác nhau có thể khiến classifier học nguồn thay vì bản chất phishing. Paper nêu lower-case toàn bộ chuỗi: path/query có thể phân biệt hoa thường, nên phương pháp nhóm không nên tùy tiện lowercase chúng; nếu file v1 chỉ lưu URL đã lowercase thì không khôi phục được chuỗi gốc. Đây là nhận định protocol, không chứng minh dữ liệu cụ thể bị ảnh hưởng.

## Áp dụng và xác minh

TV1 dùng 22 loại feature là **ý tưởng**, định nghĩa extractor chung từ URL cho cả A/B/C thay vì trộn feature precomputed. TV2 dùng LR trên cùng lexical đã scale train-only; không gọi kết quả đó MiniLM+LR. Audit nhãn, normalization, overlapping URL/domain và provenance từng dataset trước chia; so FPR/PR-AUC và từng hướng, không áp kết quả paper sang dự án. [Bài dataset v1](https://doi.org/10.17632/65z9twcx3r.1) và quyền file v2 chưa được xác minh, không tải hoặc mở URL nguy hại. Xem [protocol](../../docs/PHAN-CONG-VA-MO-HINH.md).
