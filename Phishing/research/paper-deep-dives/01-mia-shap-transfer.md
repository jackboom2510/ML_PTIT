# Mia et al. — đặc trưng phishing có chuyển được giữa dataset?

**Bài gốc:** Mia, Derakhshan & Pritom, *Can Features for Phishing URL Detection Be Trusted Across Diverse Datasets? A Case Study with Explainable AI*, NSysS 2024, [DOI](https://doi.org/10.1145/3704522.3704532), [toàn văn §3–4](https://arxiv.org/html/2411.09813v2). **Tra cứu:** 2026-11-27. Thành viên 1: RF/LR/EBM; thành viên 2: LR/SVM/XGBoost. Bằng chứng trực tiếp từ một bài: tin cậy vừa cho **những gì tác giả báo**, không phải kiểm chứng độc lập.

## Câu hỏi, dữ liệu và protocol

Tác giả hỏi feature quan trọng và chiều đóng góp SHAP có thay đổi giữa nguồn, XGBoost có chuyển nguồn được không, và việc trộn dữ liệu có cải thiện không. D1 và D2 (9.716 benign, 9.715 phishing) có schema khác, gồm cả URL, domain, nội dung hoặc dịch vụ ngoài tùy dataset. **Đính chính sau khi đọc sâu:** §3.1.1 của bài ghi D1 có 88.647 dòng gồm 58.000 benign và 30.647 phishing, nhưng §3.1.4 lại ghi 88.647 benign và 30.647 phishing; không thể xác định số đúng nếu chưa đối chiếu dữ liệu gốc. Bản trước của ghi chú đã trình bày số ở §3.1.4 như chắc chắn và bỏ sót mâu thuẫn này. Chỉ 20 feature được đối chiếu thủ công là chung; trong đó có cả `url_google_index` và `qty_redirects`, nên **20 feature này không thuần URL-only**. Median imputation được mô tả, nhưng đoạn đã đọc không chỉ rõ median fit sau split; không giả định là leak hay an toàn. SMOTE được báo chỉ áp dụng train D1; split được nêu là 70/30. [Bài gốc §§3.1–3.2](https://arxiv.org/html/2411.09813v2#S3).

## Mô hình, kết quả và cách hiểu

Các tác giả so LR, DT, RF, NB, GBM, XGBoost, EBM và SVM, chọn XGBoost cho các thử nghiệm cross và SHAP. Với toàn feature của từng nguồn, Table 3 ghi accuracy XGBoost D1 97,1%, D2 99,0%; EBM 96,8% và 98,2%. Các giá trị là within-source với **schema khác nhau**, không phải benchmark EBM chuyển dataset. Trong Table 4, với 20 feature chung, XGBoost D1→D1 92%, D2→D2 93%, D1→D2 51%, D2→D1 59%; merged→merged 91%. Merged train đã chứa cả hai nguồn nên không chứng minh zero-shot tới nguồn thứ ba. [§§3.3–3.4, Tables 3–4](https://arxiv.org/html/2411.09813v2#S3).

Tác giả lấy lượng mẫu phishing và benign cân bằng từ test để giải thích TreeExplainer; feature ranking và chiều đóng góp quan sát được thay đổi. Đây là mô tả model và phân phối được chọn, **không chứng minh quan hệ nhân quả**. So các SHAP giữa model có background, feature và class khác cũng có thể gây hiểu nhầm. [§3.5](https://arxiv.org/html/2411.09813v2#S3).

## Phê bình và áp dụng

Thiết kế minh họa shift đáng kể trong hai nguồn, nhưng mapping tương đương ngữ nghĩa chưa được nhóm kiểm; random split không chứng minh domain/time disjoint; nguồn/nhãn/overlap có thể tạo shortcut. Không suy 51%/59% cho ba bộ nhóm. Bài [Rashid et al.](https://doi.org/10.1016/j.comnet.2024.110398) độc lập cũng báo giảm trong một số chuyển nguồn, củng cố nhận định **có thể giảm**, không bảo đảm mức hay chiều giảm.

Sau khi duyệt, TV1 triển khai RF/LR/EBM; TV2 triển khai LR/SVM/XGBoost với lexical extractor chung từ raw URL. Mỗi source fit/tune trên train/validation, khóa ngưỡng trước mọi test; thực hiện mỗi hướng A→B riêng và không dùng target để chọn feature. Với EBM, kiểm version/internal validation và ghi sai lệch nếu không bảo đảm group. SHAP chỉ phân tích báo cáo hoặc phát triển; nếu dùng kết quả target-test để cải tiến thì cần test độc lập mới. [Protocol nhóm](../../docs/PHAN-CONG-VA-MO-HINH.md).

**Tái lập và nguồn:** paper dẫn [kho code](https://anonymous.4open.science/r/Deviation-in-Feature-Contribution-7760/), chưa xác minh quyền/khả dụng hay chạy; nhóm chưa tải dataset hay huấn luyện. Cần kiểm mã imputation, định nghĩa feature, seed, mã nhãn và audit trùng domain trước khi tuyên bố tái lập.
