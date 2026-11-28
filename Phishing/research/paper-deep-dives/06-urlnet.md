# Le et al. — URLNet: CNN ký tự và từ

**Nguồn:** Hung Le, Quang Pham, Doyen Sahoo & Steven C. H. Hoi (2018), *URLNet: Learning a URL Representation with Deep Learning for Malicious URL Detection*, [arXiv v2](https://arxiv.org/html/1802.03162v2). **Tra cứu:** 2026-11-27. Đây là preprint và bài toán **malicious URL rộng hơn phishing**; không suy kết quả sang phishing-only. Thành viên 3 đọc chính; thành viên 2 xem SVM. Một nghiên cứu chưa được nhóm tái lập.

## Thiết kế representation

Nhóm tác giả xây hai nhánh CNN ký tự và token từ URL, kết hợp đầu ra để phân loại. Ở nhánh từ, special character có thể là token riêng; embedding từ hiếm/không thấy được bổ sung bởi tổng embedding ký tự trong từ, giảm phụ thuộc vào vocabulary word. Paper mô tả nhiều kích thước kernel 3/4/5/6 với 256 filter mỗi kích thước cho nhánh từ và concatenation trước các lớp fully connected. CNN một nhánh của nhóm là model cơ bản khác; không đặt tên là URLNet đầy đủ. [§§3.3–3.4](https://arxiv.org/html/1802.03162v2#S3).

## Dữ liệu và baseline

VirusTotal queries tháng 5–6/2017: 0 blacklist được coi benign, ≥5 blacklist malicious, 1–4 loại bỏ; khoảng 94% benign, 6% malicious. Tác giả loại URL trùng, giới hạn một domain <5%, sắp xếp thời gian rồi lấy 5 triệu train từ 60% đầu, 10 triệu test từ 40% sau. Time order không đồng nghĩa domain-disjoint; nhãn blacklist là proxy và benign không nằm blacklist không đảm bảo an toàn. Baseline là L1-regularized L2-loss linear SVM trên các biến thể bag-of-words/lexical/char trigram. [§4.1–4.2](https://arxiv.org/html/1802.03162v2#S4).

## Kết quả và kiểm chứng

Table 3: train 5 triệu, URLNet Full AUC 0,9929, TPR 0,9084 tại FPR 0,01; SVM kết hợp features AUC 0,9736, TPR 0,8883 ở cùng FPR. Nhưng tại FPR 0,0001, word-only 0,7312 lớn hơn Full 0,7160: không nói Full thắng ở mọi operating point. AUC/TPR@FPR là các điểm ROC của bài, không chứng minh ngưỡng deployment đạt FPR mong muốn trên nguồn mới. [Table 3–4](https://arxiv.org/html/1802.03162v2#S4.T3).

Bài chỉ một corpus có time split, không phải ba dataset phishing độc lập; [Rashid](https://doi.org/10.1016/j.comnet.2024.110398) thử URLNet trong transfer và cho thấy cần kiểm shift. Những điều này không mâu thuẫn: nhãn, source, split và model khác nhau. Đừng copy training size hay thời gian khi nhóm chưa benchmark.

## Áp dụng

TV3 bắt đầu char-CNN đã giao, giữ train-only vocabulary và so ngưỡng từ source-validation; trước test có thể đăng ký một multi-kernel ablation trên cùng manifest. TV2 có thể thêm char n-gram + linear SVM sau MVP để so representation gần CNN, không thay SVM lexical bắt buộc. Paper dẫn [mã URLNet](https://github.com/Antimalweb/URLNet); chưa kiểm license, dữ liệu, tương thích package hay chạy. Xem [protocol nhóm](../../docs/PHAN-CONG-VA-MO-HINH.md).
