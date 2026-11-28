# Kho lưu nội dung cũ

Theo yêu cầu chuyển đề tài, ngày 27/11/2026 các tệp cũ được chuyển nguyên nội dung vào thư mục `nids_archive/`: NIDS, các tài liệu nghiên cứu hướng khác, tài liệu học phần, artifact HTML, tệp PDF và `IDS2025.xlsx`. Tên thư mục được sửa từ `nids_archieve` thành `nids_archive` ngay sau khi người dùng đính chính.

- Các tài liệu ở đây là **lịch sử**, không phải trạng thái hay chỉ đạo cho HAR. Một số đường dẫn trong tài liệu lịch sử có thể không còn đúng do thay đổi vị trí; không sửa nội dung gốc chỉ để giả vờ vẫn hoạt động.
- Nội dung 32 tệp được kiểm tra SHA-256 trước/sau lần chuyển; riêng `IDS2025.xlsx` sau đổi tên thư mục có SHA-256 `d9f1d15abb54c80ade4efd264edd3a65821b72ec9619f0a64c8ebb7587134544`.
- Tài liệu học phần chung ở [`docs/tai-lieu-giang-vien/`](docs/tai-lieu-giang-vien/README.md); kiểm tra quyền trước khi chia sẻ.
- Một số tệp ban đầu đã tracked. Git sẽ thể hiện đường dẫn cũ bị xóa và thư mục mới chưa track cho đến khi stage. Thêm archive vào `.gitignore` về sau không tự untrack file cũ hoặc loại dữ liệu khỏi lịch sử. Không có thay đổi `.gitignore` trong phiên này.
- Không chuyển `.git/` hoặc `.agents/skills/`; báo cáo HAR nay được giữ tại [`../HAR/research/`](../HAR/research/2026-11-27-academic-har-cam-bien-dien-thoai.md).
