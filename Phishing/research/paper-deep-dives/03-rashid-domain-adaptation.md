# Rashid et al. — transfer và unsupervised domain adaptation

**Bài gốc:** Rashid, Doyle, Han & Seneviratne (2024), *Phishing URL detection generalisation using Unsupervised Domain Adaptation*, Computer Networks 245, 110398, [toàn văn và DOI](https://doi.org/10.1016/j.comnet.2024.110398). **Tra cứu:** 2026-11-27. Đọc cho thành viên 1/3 RF và CNN; cả nhóm dùng phân biệt zero-shot/UDA. Một công trình, chưa tái lập.

## Vấn đề và thiết kế

Bài hỏi vì sao detector URL chuyển nguồn kém và liệu căn chỉnh phân phối cải thiện được không. Ba dataset ISCX, EBBU, HISPAR-Phishstats (HP); bốn mô hình URLNet, URLTran, CatchPhish và PhishRF; tác giả dùng split random 60/20/20 cho train/validation/test, không thấy bằng chứng domain-disjoint. CatchPhish dùng RF với lexical, vocabulary TF-IDF và brand; PhishRF có handcrafted features, không phải hai model RF cùng feature. [§§4–5](https://www.sciencedirect.com/science/article/pii/S1389128624002305#sec5).

## Kết quả baseline và phân tích

Theo Table 2, PhishRF train ISCX cho F1 1,00 trên ISCX test, 0,68 trên EBBU và 0,67 trên HP; số này thuộc protocol và nhãn tác giả, không phải performance A/B/C. Chênh lệch cùng nguồn/chuyển nguồn khuyến khích báo cả chiều thay vì chỉ average. Bài [Mia et al.](https://arxiv.org/html/2411.09813v2#S3) cũng quan sát cross-source kém trong setting khác; hai công trình không chứng minh mọi model đều giảm. [Rashid Table 2](https://www.sciencedirect.com/science/article/pii/S1389128624002305#tbl2).

Tác giả phân tích từ mới/trái nhãn và kiểm định sign test; với feature RF, chọn top feature theo mean decrease impurity rồi dùng Mann–Whitney trên 100 điểm được lấy mẫu để xem khác biệt phân phối. Một p-value không có ý nghĩa **không chứng minh hai phân phối bằng nhau**; nhiều phép kiểm và chọn feature, ảnh hưởng prevalence, grouping hay confounder khiến kết luận nguyên nhân cần thận trọng. Xem [§6](https://www.sciencedirect.com/science/article/pii/S1389128624002305#sec6).

## UDA khác zero-shot thế nào?

Trong §7, tác giả sửa prefix và match phân phối độ dài path của source theo **phân phối path của target test không nhãn**; đây là transductive UDA, không phải test hoàn toàn chưa được dùng. Tác giả giả định thay đổi path không làm mất tín hiệu phishing, nhưng điều này có thể sai cho những URL chứa tín hiệu ở path. Không bê phương pháp này vào baseline zero-shot của nhóm. [§7](https://www.sciencedirect.com/science/article/pii/S1389128624002305#sec7).

## Thực hành nhóm

Chốt source-train/source-val, đăng ký preprocessing, chọn model/ngưỡng chỉ từ nguồn; kiểm cùng target-test cho 6 hướng transfer. Nếu sau này nghiên cứu UDA, lấy **target adaptation không nhãn tách biệt** với target final-test theo domain/time, ghi rõ số lượng target dùng và so zero-shot theo cùng cohort. Không điều chỉnh raw URL hoặc nhãn theo cách có thể biến đổi ngữ nghĩa nếu chưa xác thực. Báo FPR, recall, PR-AUC và uncertainty theo domain; không suy nguyên nhân từ correlation. Xem [protocol](../../docs/PHAN-CONG-VA-MO-HINH.md). Công cụ, dữ liệu và mã tác giả chưa được nhóm chạy hoặc kiểm license.
