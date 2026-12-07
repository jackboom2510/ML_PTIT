# Phishing — tổng quát hóa giữa nhiều bộ dữ liệu

Hướng đề xuất: nghiên cứu khả năng tổng quát hóa các mô hình ML phát hiện website lừa đảo trên nhiều bộ dữ liệu. MVP khuyến nghị sử dụng **URL-only**, trích cùng một bộ đặc trưng từ URL gốc; đây là đề xuất cho nhóm ba người, chưa được phê duyệt và chưa có thực nghiệm.

- [Khung thư mục dự án và báo cáo chung](du-an/README.md): không gian thực hiện riêng cho @Thắng, @Tân, @Thái, cùng thư mục dùng chung và nội dung báo cáo.
- [Phân công pipeline và lựa chọn mô hình](docs/PHAN-CONG-VA-MO-HINH.md): mỗi thành viên làm hai ML học phần và một model phụ qua pipeline đầy đủ trên ba nguồn; tài liệu và notebook gắn theo từng người. TV1 là @Thắng theo xác nhận mới nhất, dù một số tài liệu cũ còn ghi chưa gán.
- [Nghiên cứu phương pháp và tài liệu training](research/2026-11-27-academic-mo-hinh-va-training.md): bài công bố, notebook, giới hạn và cách áp dụng cho LR, RF, SVM, EBM, XGBoost, CNN.
- [Thư viện artifact HTML tương tác](research/artifacts/index.html): chín trang nghiên cứu có phân tích theo phần của bài gốc, tình trạng nguồn/repo, tìm kiếm và biểu đồ. Mở bằng trình duyệt, giữ nguyên thư mục `assets` (bao gồm font Noto có giấy phép OFL). Ghi chú theo section, chưa phải đối chiếu đầy đủ từng trang PDF; hai bài chỉ tiếp cận được abstract. Sửa nội dung trong `research/artifacts/reading_notes.py` và `build.py`, rồi chạy `python3 Phishing/research/artifacts/build.py` để tạo lại HTML.
- [Ghi chú nghiên cứu trước đây](research/paper-deep-dives/README.md): bản Markdown lưu bối cảnh và đối chiếu; artifact HTML bổ sung phân tích sâu và nêu trạng thái truy cập nguồn.
- [Nghiên cứu sâu datasets, công trình và cross-evaluation](research/2026-11-27-academic-dataset-cross-evaluation.md): danh mục nguồn, giấy phép/nhãn cần xác minh, ma trận 3×3, leave-one-dataset-out và đánh giá.
- [Nghiên cứu ban đầu và đối chiếu HAR](research/2026-11-27-academic-phishing-da-bo-du-lieu.md): giữ để tra lại bối cảnh và nguồn trước đây.
- [HAR](../HAR/README.md) và [chỉ mục chung](../README.md).

Bộ đề xuất A/B/C là PhiUSIIL, URL-Phish v2 và CompPhish v4; chỉ thực hiện nếu sau khi được duyệt đã xác minh tệp, nhãn, license, overlap và số mẫu hai lớp. Không truy cập URL phishing hoặc thực thi HTML trong dữ liệu; không commit dữ liệu gốc, secrets hay output lớn. Đánh giá zero-shot không dùng dữ liệu hoặc nhãn target để fit/chọn model; target test phải không giao nhóm domain với source train/validation theo protocol đã khóa.
