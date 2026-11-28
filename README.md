# Đồ án ML: hai hướng nghiên cứu

Repository có **hai thư mục dự án**, không phải hai Git repository riêng. Cả hai là hướng nghiên cứu cho nhóm ba người; phạm vi, dataset, mô hình và phân công chưa được nhóm/giảng viên chốt. Chưa tải dataset hay chạy thí nghiệm cho hai hướng.

- [HAR/](HAR/README.md) — Human Activity Recognition bằng cảm biến điện thoại, chuỗi thời gian; nghiên cứu, kế hoạch, tài liệu nhóm và công cụ HTML.
- [Phishing/](Phishing/README.md) — khả năng tổng quát hóa mô hình ML phát hiện website phishing trên nhiều dataset, trọng tâm URL-only và cross-dataset.
- [suggests/](suggests/README.md) — các gợi ý đề tài đã khảo sát trước đây.
- [nids_archive/](nids_archive/README.md) — snapshot NIDS và tài liệu học phần cũ; không xóa hay sửa tùy tiện. `IDS2025.xlsx` đã được track trước đây.
- `.agents/skills/` — skill dùng chung, không có nghĩa sub-agent đã chạy.

## Làm việc và bàn giao

Đọc [AGENTS.md](AGENTS.md), sau đó vào README của hướng liên quan; [bàn giao HAR](HAR/docs/BAN-GIAO-AGENT.md) lưu lịch sử và trạng thái cũ. File chưa commit không có trong clone/pull trên máy khác; chuyển snapshot có kiểm hash/quyền nếu cần. Các công cụ HTML lưu dữ liệu cục bộ trong trình duyệt, không tự đồng bộ: nên xuất JSON/backup trước khi dùng đường dẫn mới hoặc chuyển máy.

Không tự commit/push, tải dataset hay chạy model khi chưa được yêu cầu/thống nhất. Không đưa secrets, dữ liệu lớn, checkpoint hoặc kết quả nặng vào Git. `.gitignore` không được thay đổi trong lần tổ chức này; ignore không xóa file đã track hoặc lịch sử Git.
