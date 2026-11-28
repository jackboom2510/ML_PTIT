# Champa et al. — Battling Phish: ML/DL dưới cross-dataset

**Bài gốc:** Arifa Islam Champa, Md Fazle Rabbi & Minhaz Zibran (2026), *Battling Phish: An Empirical Comparison of ML, DL, and LLM in Phishing URL Detection Across Datasets*, SAC ’26, tr. 1038–1047, [DOI và abstract](https://doi.org/10.1145/3748522.3779846). **Tra cứu:** 2026-11-27. Áp dụng cho cả nhóm, đặc biệt thành viên 3 (DL); giới hạn **chỉ đọc abstract và metadata**, chưa đọc toàn văn. Tin cậy thấp cho chi tiết tái lập, vừa cho nội dung tóm tắt tác giả.

## Vấn đề và phương pháp được xác minh

Abstract nói tác giả thử bảy phương pháp thống kê/học để chọn 32 feature trích từ raw URL, dựa trên năm benchmark; sau đó dùng hai tập Phishing Site URLs (549.346 URL) và LegitPhish (101.219 URL) để so ML, DL, LLM train/test ở các dataset tách biệt. Không thể từ abstract xác định các feature selection này được fit ở đâu và có dùng target/test không; cũng không thể coi “disjoint datasets” chắc chắn là registrable-domain-disjoint. [Abstract ACM](https://dl.acm.org/doi/10.1145/3748522.3779846).

Tác giả báo giảm mạnh do distribution shift và nêu Res-MLP, DANN đạt accuracy lần lượt trên 72% và 62% trong cross-dataset; abstract không đủ để xác định chính xác từng hướng, class balance, threshold và mức sử dụng target của từng cấu hình. Đây không phải kết quả cho LR/RF/SVM/CNN nhóm. Bài không cho phép suy DANN là zero-shot; adaptation thường dùng target chưa nhãn, phải đọc cách triển khai trước khi gán nhãn thí nghiệm. [Abstract](https://dl.acm.org/doi/10.1145/3748522.3779846).

## Phê bình, đối chiếu và áp dụng

So sánh nhiều family hữu ích nhưng accuracy thiếu FPR/precision theo prevalence; chênh lệch có thể gồm tác động representation, source composition và compute. [Mia](https://arxiv.org/html/2411.09813v2#S3) và [Rashid](https://doi.org/10.1016/j.comnet.2024.110398) cũng cho ví dụ chuyển nguồn kém trong các thiết kế khác; không thể gộp các accuracy/F1 thành một số shift phổ quát. Bản thân feature selection dùng năm tập có thể ảnh hưởng tính độc lập; đây là **điểm cần kiểm**, không kết luận có leakage.

Trước khi xây pipeline theo bài, cần đọc toàn văn để xác nhận nguồn từng corpus, overlap, split, tuning, feature extraction, mục đích DANN, metric và tác giả dùng validation/test thế nào. Với nhóm, giữ 3×3 zero-shot theo từng hướng, feature selection train-only, cùng cohort và ghi compute. Không đưa Res-MLP/DANN/LLM vào MVP như kết quả bảo đảm. [Protocol](../../docs/PHAN-CONG-VA-MO-HINH.md). ACM liệt kê [replication package](https://doi.org/10.6084/m9.figshare.30324559.v1); chưa kiểm khả dụng/license/tính tương ứng hoặc chạy, nên không coi là tái lập hoàn tất.
