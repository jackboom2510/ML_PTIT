# Kiểm định siêu tham số baseline RF và LinearSVC

## 1. Phạm vi và quy trình

Thực nghiệm bổ sung được chốt trong `PROTOCOL-KIEM-DINH-SIEU-THAM-SO.md` trước khi tính kết quả. Hai file đầu vào khớp SHA-256 và audit của baseline cũ; A được phục hồi từ bản sao công khai trên GitHub, không phải bản được tải trực tiếp từ nguồn phát hành trong lần chạy này. Không lưu URL, tên miền, dự đoán từng dòng hoặc mô hình trong báo cáo. CNN không được huấn luyện, thay đổi hay kiểm định trong thực nghiệm này.

Mỗi nguồn A/B được chọn riêng bằng StratifiedGroupKFold ba fold trên train theo miền đăng ký (seed 42); giữ 17 đặc trưng V0 và fit scaler trong từng fold. Chọn cấu hình có AP trung bình cao nhất; độ lệch chuẩn dưới đây là giữa ba fold, không phải khoảng tin cậy. Khi bằng điểm, dùng thứ tự cấu hình đã chốt. Không có cấu hình bị loại do cảnh báo hội tụ. AP là tiêu chí xếp hạng, không trực tiếp tối ưu recall tại FPR thấp.

Sau khi chọn, fit lại trên train nguồn; chọn ngưỡng riêng trên validation nguồn để tối đa recall với FPR ≤ 1% (dùng lại quy tắc và fallback của baseline). Khóa mọi mô hình và ngưỡng trước khi tính test. Các tỷ lệ trong bảng là phần trăm; chênh lệch là điểm phần trăm.

## 2. Kết quả chọn siêu tham số trên train

Bảng 1. AP của từng fold kiểm định (%, bốn chữ số thập phân để thấy chênh lệch chọn mô hình); dấu * chỉ cấu hình được chọn.

| Nguồn | Mô hình | Cấu hình | Fold 1 | Fold 2 | Fold 3 | Trung bình | Độ lệch chuẩn |
|---|---|---|---:|---:|---:|---:|---:|
| A | RF | max_depth=None, min_samples_leaf=1 | 99,7263 | 99,6693 | 99,6595 | 99,6850 | 0,0294 |
| A | RF | max_depth=None, min_samples_leaf=5 | 99,8366 | 99,7775 | 99,7742 | 99,7961 | 0,0287 |
| A | RF | max_depth=20, min_samples_leaf=1 | 99,8161 | 99,7553 | 99,7645 | 99,7786 | 0,0268 |
| A | RF | max_depth=20, min_samples_leaf=5 * | 99,8423 | 99,7884 | 99,7851 | 99,8053 | 0,0262 |
| A | LinearSVC | C=0.01 * | 99,7355 | 99,7041 | 99,6675 | 99,7024 | 0,0278 |
| A | LinearSVC | C=0.1 | 99,7332 | 99,7023 | 99,6597 | 99,6984 | 0,0302 |
| A | LinearSVC | C=1.0 | 99,7325 | 99,7015 | 99,6514 | 99,6951 | 0,0334 |
| A | LinearSVC | C=10.0 | 99,7303 | 99,7014 | 99,6521 | 99,6946 | 0,0323 |
| B | RF | max_depth=None, min_samples_leaf=1 | 78,0040 | 91,4339 | 88,2384 | 85,8921 | 5,7283 |
| B | RF | max_depth=None, min_samples_leaf=5 | 82,6916 | 93,0204 | 92,1134 | 89,2751 | 4,6700 |
| B | RF | max_depth=20, min_samples_leaf=1 | 82,9128 | 93,0517 | 91,2252 | 89,0632 | 4,4125 |
| B | RF | max_depth=20, min_samples_leaf=5 * | 82,9550 | 93,0667 | 92,5500 | 89,5239 | 4,6497 |
| B | LinearSVC | C=0.01 | 76,4937 | 72,7889 | 88,4741 | 79,2522 | 6,6940 |
| B | LinearSVC | C=0.1 | 76,6418 | 72,9100 | 88,5034 | 79,3517 | 6,6481 |
| B | LinearSVC | C=1.0 | 76,7062 | 72,9742 | 88,5914 | 79,4240 | 6,6590 |
| B | LinearSVC | C=10.0 * | 76,5770 | 73,0281 | 88,6760 | 79,4271 | 6,6986 |

Các fold của B có AP dao động khá lớn; ba fold chưa đủ để khẳng định độ ổn định tổng quát. Chênh lệch AP trung bình giữa các giá trị C rất nhỏ, đặc biệt ở B; lựa chọn này là cao nhất trong lưới đã thử, không chứng minh C đó tốt nhất nói chung.

## 3. Đối chiếu từng mô hình với baseline

Baseline được huấn luyện lại với cùng 17 đặc trưng và quy tắc ngưỡng, không ghi đè kết quả cũ. Tất cả tám ô test RF/LinearSVC tái lập đúng ma trận nhầm lẫn và ngưỡng cũ; các chỉ số còn lại khớp trong sai số tuyệt đối 10⁻⁸. Mỗi bảng dưới giữ cố định nguồn huấn luyện và mô hình; baseline và cấu hình chọn có ngưỡng riêng. Thứ tự trong mỗi ô là F1 / recall / FPR / AP.

### RF huấn luyện trên A

Cấu hình chọn: `max_depth=20, min_samples_leaf=5`.

| Tập đánh giá | Baseline: F1 / recall / FPR / AP | Sau kiểm định: F1 / recall / FPR / AP |
|---|---:|---:|
| validation A→A | 99,03 / 99,22 / 0,84 / 99,70 | 99,10 / 99,23 / 0,75 / 99,81 |
| validation A→B | 22,31 / 98,78 / 93,75 / 12,38 | 22,29 / 98,73 / 93,76 / 11,67 |
| test A→A | 98,96 / 99,14 / 0,84 / 99,68 | 99,09 / 99,29 / 0,75 / 99,79 |
| test A→B | 16,68 / 98,26 / 93,28 / 8,97 | 16,74 / 98,67 / 93,30 / 8,20 |

### LinearSVC huấn luyện trên A

Cấu hình chọn: `C=0.01`.

| Tập đánh giá | Baseline: F1 / recall / FPR / AP | Sau kiểm định: F1 / recall / FPR / AP |
|---|---:|---:|
| validation A→A | 98,77 / 98,75 / 0,87 / 99,68 | 98,69 / 98,77 / 0,99 / 99,69 |
| validation A→B | 22,54 / 98,68 / 92,39 / 18,69 | 22,54 / 98,68 / 92,40 / 16,19 |
| test A→A | 98,65 / 98,58 / 0,88 / 99,68 | 98,53 / 98,60 / 1,06 / 99,68 |
| test A→B | 16,91 / 98,26 / 91,78 / 13,29 | 16,90 / 98,26 / 91,80 / 12,29 |

### RF huấn luyện trên B

Cấu hình chọn: `max_depth=20, min_samples_leaf=5`.

| Tập đánh giá | Baseline: F1 / recall / FPR / AP | Sau kiểm định: F1 / recall / FPR / AP |
|---|---:|---:|
| validation B→A | 51,68 / 35,17 / 0,69 / 78,73 | 55,81 / 38,81 / 0,20 / 79,99 |
| validation B→B | 84,73 / 78,84 / 0,99 / 90,28 | 85,96 / 80,89 / 1,00 / 92,69 |
| test B→A | 47,26 / 31,25 / 0,68 / 75,61 | 50,93 / 34,27 / 0,21 / 76,90 |
| test B→B | 75,67 / 68,60 / 1,21 / 81,69 | 76,65 / 69,64 / 1,15 / 84,27 |

### LinearSVC huấn luyện trên B

Cấu hình chọn: `C=10.0`.

| Tập đánh giá | Baseline: F1 / recall / FPR / AP | Sau kiểm định: F1 / recall / FPR / AP |
|---|---:|---:|
| validation B→A | 47,41 / 31,29 / 0,52 / 64,95 | 47,25 / 31,16 / 0,51 / 64,92 |
| validation B→B | 66,57 / 53,53 / 1,00 / 81,02 | 66,44 / 53,39 / 1,00 / 81,03 |
| test B→A | 42,42 / 27,18 / 0,66 / 60,91 | 42,30 / 27,07 / 0,63 / 60,89 |
| test B→B | 54,56 / 42,78 / 1,34 / 65,93 | 54,53 / 42,43 / 1,26 / 65,91 |

## 4. Nhận xét và giới hạn

- RF chọn `max_depth=20, min_samples_leaf=5` cho cả A và B trong lưới đã thử. Ở test cùng nguồn, F1 A→A tăng từ 98,96% lên 99,09%; B→B tăng từ 75,67% lên 76,65%. Các ngưỡng được chọn riêng và tập test đã được xem trước, nên đây là kết quả thăm dò.
- Ở chiều A→B, FPR test của RF vẫn khoảng 93% và của LinearSVC khoảng 92%; kiểm định theo AP trên train nguồn không giải quyết được vấn đề cảnh báo nhầm chéo nguồn trong lần thử này.
- RF B→A có F1 test từ 47,26% lên 50,93%, còn recall từ 31,25% lên 34,27%; đây vẫn là sự đánh đổi trong mẫu đã xét, không chứng minh hiệu quả trên nguồn mới.
- LinearSVC chọn C=0,01 cho A và C=10 cho B; F1 test cùng nguồn thay đổi ít hoặc giảm nhẹ. Không nên kết luận thuật toán nào tốt hơn chỉ từ lưới và một phép chia này.
- Validation nguồn tham gia chọn ngưỡng; test A/B đã từng được xem và dùng trong quá trình nghiên cứu. Chưa có test độc lập mới; không suy diễn nhân quả hay ý nghĩa thống kê, và không cam kết FPR đích ≤1%.
- Các so sánh là thăm dò và có nhiều phép thử; không có điều chỉnh bội số hoặc khoảng bất định do huấn luyện lại/chọn cấu hình. Nên xác nhận bằng dữ liệu mới và nhiều phép chia/hạt giống khi có điều kiện.

## 5. Tái lập

- Phiên bản: Python 3.11.2; NumPy 1.26.4; scikit-learn 1.9.1; tldextract 5.3.0; 2 luồng RF; tổng 167.45 giây trên môi trường đã chạy.
- Lệnh: `PYTHONPATH=<deps>:Phishing/du-an/thanh-vien/tv3-thai/src python Phishing/du-an/thanh-vien/tv3-thai/scripts/run_baseline_tuning.py --phiusiil <file-A-khop-sha256> --url-phish <file-B-khop-sha256> --output <file-json-moi> --threads 2`.
- Kết quả chi tiết từng fold, thời gian fit, ngưỡng, ma trận nhầm lẫn và audit: `KET-QUA-KIEM-DINH-SIEU-THAM-SO.json`.
- Nguồn phục hồi A: `https://github.com/xxxinmeng02/phiusiil-phishing`, file `CSCloud_data/data/original/phiusiil.zip`, blob `75c1ef5c27ded1a59d1e82f0abb74358b16fd5c2`; file CSV giải nén khớp SHA-256 đã ghi trong protocol. Nguồn này là bản sao, không tự xác nhận quyền sử dụng.
