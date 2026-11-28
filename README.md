# Đồ án ML: nhận biết hoạt động từ cảm biến điện thoại

Bộ tài liệu phục vụ nhóm ba người nghiên cứu **Human Activity Recognition (HAR)** từ cảm biến điện thoại. Bài toán sử dụng dữ liệu chuỗi thời gian, không phải ảnh. Kết luận nghiên cứu: ML khả thi cho một số hoạt động được định nghĩa trước, trong điều kiện thu thập cụ thể; chưa chứng minh theo dõi tin cậy trong mọi tình huống.

**Trạng thái ngày 27/11/2026:** đề tài là hướng đang nghiên cứu; phạm vi, dataset, mô hình, cách phân công và protocol cụ thể chưa được nhóm phê duyệt. Chưa tải/kiểm tra các bộ HAR, chưa huấn luyện, chưa có kết quả của nhóm. Không tự tiến hành thí nghiệm khi chưa được thống nhất.

**Hướng đang so sánh thêm:** [Nghiên cứu sâu về phát hiện URL phishing trên nhiều bộ dữ liệu](research/2026-11-27-academic-phishing-da-bo-du-lieu.md) đối chiếu với HAR; đây là đề xuất mới, chưa quyết định thay đề tài, chưa tải dữ liệu hay chạy thực nghiệm.

## Bắt đầu tại đây

1. [Bàn giao người/agent](docs/BAN-GIAO-AGENT.md) — trạng thái, quyết định mở, cách chuyển máy.
2. [Nghiên cứu chi tiết HAR](research/2026-11-27-academic-har-cam-bien-dien-thoai.md) — tính khả thi, ba nguồn, bằng chứng và rủi ro.
3. [Tổng quan dataset và phương pháp HAR](research/2026-11-27-academic-har-tong-quan-dataset-phuong-phap.md) — mở rộng các bộ dữ liệu, so sánh công trình, đề xuất thí nghiệm và kế hoạch đọc cho nhóm.
4. [Bài báo, notebook và dự án tương tự](research/2026-11-27-cong-trinh-notebook-har.md) — phân biệt bài báo với mã tham khảo, hạn chế của notebook.
5. [Kế hoạch và giao thức đề xuất](research/2026-11-27-ke-hoach-har.md) — đánh giá theo người, tránh leakage, phân tích lỗi.
6. [Phân công nhóm](docs/PHAN-CONG-NHOM.md) và [mẫu bàn giao](docs/MAU-BAN-GIAO.md) — dự thảo, chưa gán người.
7. [Thuật ngữ](research/GLOSSARY.md); [các công cụ HTML](artifacts/README.md) nếu muốn ghi chú và lập kế hoạch.

## Cấu trúc

- `research/`: nghiên cứu HAR và báo cáo so sánh hướng phishing, tài liệu tham khảo, kế hoạch và glossary.
- [`suggests/`](suggests/README.md): các báo cáo gợi ý nhiều đề tài đã khảo sát trước đó.
- `docs/`: bàn giao, kế hoạch phối hợp và mẫu ghi run.
- `artifacts/`: công cụ HTML độc lập; dữ liệu nhập chỉ lưu cục bộ, không tự đồng bộ giữa thành viên.
- `nids_archive/`: toàn bộ nội dung cũ, bao gồm NIDS, các hướng nghiên cứu trước và tài liệu giảng viên. [Chỉ mục archive](nids_archive/README.md). Tệp `IDS2025.xlsx` đã được track từ trước, không phải dữ liệu HAR.
- `.agents/skills/`: các skill dùng chung; không coi việc tồn tại skill là đã chạy skill hoặc sub-agent.

Không commit/push khi chưa có yêu cầu. Người dùng sẽ tự cập nhật `.gitignore` sau; hiện chưa thay đổi file này. Dữ liệu, kết quả nặng, checkpoint và secrets không đưa thêm vào Git. Việc dịch chuyển file đã track làm Git hiện `deleted` tại đường dẫn cũ và `untracked` tại archive cho tới khi được stage; `.gitignore` **không tự loại các file đã track hay xóa lịch sử Git**.
