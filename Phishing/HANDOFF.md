# Handoff — phát hiện URL phishing bằng học máy

## Trạng thái và bước tiếp theo

Yêu cầu gần nhất đã hoàn thành: bổ sung kết quả của Nguyễn Danh Thái vào mục 6 của tài liệu nhóm; sau đó rebase-merge [PR #27](https://github.com/jackboom2510/ML_PTIT/pull/27) vào `main` và xóa nhánh từ xa. Hiện không có tác vụ nghiên cứu hay chỉnh sửa nào đang chờ; hãy đợi yêu cầu tiếp theo của người dùng.

**Cảnh báo tài liệu chung:** mục lục ghi phần Thái là mục 4, nhưng tiêu đề nội dung hiện ghi mục 4 là Nguyễn Tất Thắng và mục 6 là Nguyễn Danh Thái. Nội dung thực nghiệm của Thái cũng từng được bổ sung vào 4.1–4.7 trước khi phát hiện sự không khớp; mục 6 sau đó đã được điền lại. Chưa sửa tên mục hay xử lý nội dung có thể trùng vì yêu cầu chỉ cho phép chỉnh phần của Thái. Nếu người dùng muốn đồng bộ mục lục, phân công hoặc xóa nội dung, cần xác nhận phạm vi trước khi sửa phần mang tên thành viên khác. Mục 6.6 nói rõ chưa triển khai/kiểm chứng demo, không bịa kết quả demo.

## Các tài liệu đã bàn giao

- [Tài liệu nhóm – Bản sao của Báo cáo: Phát hiện URL lừa đảo bằng học máy](https://docs.google.com/document/d/1n9B3C-6gnt00On7fPZu8Vy_YLdlrgL2CMK0kAwrImqI/edit): phần 6 của Thái đã được bổ sung 6.1–6.7, giữ phần còn lại. Quyền chỉnh sửa trước đó chỉ được người dùng cho phép đối với phần Thái; không coi đó là quyền sửa toàn bộ tài liệu cho yêu cầu mới.
- [Báo cáo theo mẫu mới nhất – nhóm đặc trưng](https://docs.google.com/document/d/1qPaAHJ7Wa0gHfrWjjbqd0M5AU6W3DxOpA1fOdI-pjGM/edit).
- [Báo cáo chi tiết mới nhất – nhóm đặc trưng](https://docs.google.com/document/d/103fM0Mk0ErIs6QRuWTPjfGfMeDjpvFT6LzooEDQHuUg/edit).
- Hai bản Word tương ứng trong workspace: `Phishing/docs/bao-cao/bao-cao-nhom-dac-trung/Bao-cao-theo-mau-nhom-dac-trung.docx` và `Bao-cao-chi-tiet-nhom-dac-trung.docx`. Chúng không được đưa vào PR #27; agent từ bản clone mới phải lấy lại từ nơi bàn giao hoặc dựng lại với đủ đầu vào, không mặc định chúng có trong Git.
- Người dùng muốn báo cáo ngắn gọn nhưng vẫn đủ chi tiết và bỏ những mục chờ thành viên khác bổ sung. Các báo cáo riêng đã được chỉnh theo yêu cầu này; không tự động áp dụng bằng cách xóa phần thành viên khác trong tài liệu chung.

## Git và workspace

- PR #27 đã rebase-merge thành commit `99c13991abfe4835a66b80de6d2161a52fc97b36` trên `main`. Nhánh remote dùng cho PR đó đã được xóa sau merge. Khi tiếp tục, kiểm tra trạng thái Git thực tế và làm theo chỉ dẫn nhánh mới nhất của môi trường; không tự chuyển nhánh.
- PR #27 gồm mã, bản thảo, giao thức và JSON tổng hợp. Không đưa các bản Word/ZIP đã xuất, hình trung gian và dataset lớn vào PR. `Phishing/docs/bao-cao/README.md` lưu ý các script/LaTeX có thể cần đầu vào nhị phân và hình không có trong Git; không tuyên bố các gói đó tự dựng được từ clone sạch.
- `git status` hiện còn nhiều tệp báo cáo/hình chưa được theo dõi và hai khác biệt dữ liệu: `Phishing/data/PhiUSIIL_Phishing_URL_Dataset.csv` hiện vắng trong working tree, `Phishing/data/URL_Phish_dataset.csv` hiện là CSV thực tế so với con trỏ LFS trên `main`. `git-lfs` không có trong môi trường vừa kiểm tra. Không `git add -A`, reset, xóa, hoặc ghi đè các tệp này chỉ để làm sạch trạng thái; trước tiên kiểm tra nhu cầu và bảo toàn dữ liệu của người dùng.
- Các đường dẫn `/tmp` và các thư mục cache có thể không còn ở phiên khác. Không coi chúng là dữ liệu lưu trữ bền vững.

## Thiết lập thực nghiệm và kết quả cần giữ đúng

- A = PhiUSIIL; B = URL-Phish v2. Nhãn được ánh xạ về 0 benign, 1 phishing. Sau lọc URL không hỗ trợ, baseline dùng 234.403 dòng A và 116.560 dòng B. Phân chia theo miền đăng ký, seed 42, tỷ lệ mục tiêu 70/15/15; miền xuất hiện ở cả hai nguồn được giữ cùng phân vùng. Thiết lập này khác `splits.csv` của Phạm Thanh Tân; không kết luận so sánh trực tiếp như thể cùng tập test.
- Hai tệp gốc có 56/26 cột gồm URL và nhãn. RF/LinearSVC tính lại 17 đặc trưng lexical từ URL: `https`, `host_length`, `path_length`, `query_length`, `url_length`, `digits`, `letters`, `entropy`, `dot`, `hyphen`, `underscore`, `slash`, `question`, `equal`, `ampersand`, `percent`, `at`. Các dấu được đếm trên **toàn URL**, `slash` gồm cả `://`. Character CNN nhận chuỗi ký tự, không nhận trực tiếp vector 17 đặc trưng. Không dùng HTML/DNS/nội dung trang.
- F1 phishing baseline trên các test đã quan sát, thứ tự A→A / A→B / B→A / B→B: RF 98,96 / 16,68 / 47,26 / 75,67%; LinearSVC 98,65 / 16,91 / 42,42 / 54,56%; CharCNN 99,16 / 16,61 / 59,27 / 82,89%. Ngưỡng được chọn trên validation nguồn; CNN baseline chỉ một epoch, chưa tuning.
- RF A→B: 14.042/15.053 benign bị báo nhầm, precision 9,11%, recall 98,26%, FPR 93,28%, ROC-AUC 0,5173. RF B→A bỏ sót 9.445/13.738 phishing, recall 31,25%, FPR 0,68%. Hai chiều có kiểu lỗi khác nhau; phân tích path là quan sát hậu nghiệm, không chứng minh nguyên nhân duy nhất.
- Trên train gốc, HTTPS benign/phishing ở A là 100%/48,53%, ở B là 34,84%/92,52%; liên hệ đảo chiều gợi ý shortcut theo nguồn, không chứng minh nhân quả. SHAP mô tả hành vi mô hình trên mẫu và nền đã chọn, không phải kiểm định nhân quả; không so trực tiếp độ lớn giữa RF và LinearSVC vì khác nền và thang.
- Thử nghiệm đối chứng riêng loại miền chung, dedup và che cấu trúc hostname làm thay đổi train, biểu diễn, ngưỡng và quần thể test. Trên cùng test đã lọc, RF A→B F1 17,47→42,12%, FPR mới vẫn 16,78%; RF B→A 45,96→43,68%. Không trộn số này với baseline gốc hoặc quy tác động cho một bước riêng. Test đã được xem, các phân tích bổ sung mang tính thăm dò; chưa có xác nhận độc lập.

## Mã, số liệu và kiểm thử

- Nguồn tổng hợp, phương pháp và protocol: `Phishing/du-an/thanh-vien/tv3-thai/ghi-chu/`, đặc biệt `KET-QUA-CHAN-DOAN-CHEO-DATASET.json`, `KET-QUA-KIEM-DINH-SIEU-THAM-SO.json`, `KET-QUA-ABLATION-VALIDATION.json`, `KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json`, `KET-QUA-SHAP-VA-EDA-DAC-TRUNG.json`.
- Code: `src/kaggle_tv3/baseline_core.py` (17 đặc trưng), `clean_cross_dataset.py`, `data_audit.py`, `url_groups.py`, `full_pipeline.py`, `scripts/run_cleaning_roc.py` và các test trong cùng thư mục `tv3-thai`.
- Bản Word mới nhất được dựng bởi `Phishing/docs/bao-cao/bao-cao-nhom-dac-trung/nhom_dac_trung.py`, phụ thuộc các DOCX tiền nhiệm trong `bao-cao-rut-gon/`; script và nhiều tệp report khác cần đầu vào/hình nằm ngoài Git. ROC là kết quả tái fit và đối chiếu, không được suy ra từ AUC hoặc confusion matrix.
- Lần gần nhất, `PYTHONPATH=/tmp/tv3-tuning-deps:Phishing/du-an/thanh-vien/tv3-thai/src python -m pytest -q Phishing/du-an/thanh-vien/tv3-thai/tests/test_clean_cross_dataset.py Phishing/du-an/thanh-vien/tv3-thai/tests/test_data_audit.py Phishing/du-an/thanh-vien/tv3-thai/tests/test_full_pipeline.py` cho **7 passed, 3 skipped, 3 subtests passed**. Thư viện trong `/tmp` có thể đã bị dọn; Python hệ thống lúc đó không có pytest.
- Hai DOCX nhóm đặc trưng đã được kiểm tra cấu trúc ZIP, số bảng/hình và một số giá trị; chưa kiểm bố cục trực quan. Các ZIP LaTeX tiền nhiệm đã kiểm integrity nhưng chưa compile vì môi trường thiếu công cụ phù hợp. Không khẳng định đã kiểm trực quan hoặc build thành công.
