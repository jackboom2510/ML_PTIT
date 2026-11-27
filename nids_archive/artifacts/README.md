# Hai Claude Artifact cho đề tài NIDS

Mỗi file là **HTML độc lập**, không cần framework, cài đặt hay server:

1. [`nghien-cuu-nids.html`](nghien-cuu-nids.html): đọc, lọc và ghi chú sáu công trình đã khảo sát; thêm nguồn thủ công, mở Google Scholar để tìm thêm, xuất/nhập JSON và tạo ghi chú Markdown.
2. [`phan-cong-nhom.html`](phan-cong-nhom.html): nhập tên, dataset, mô hình, tài nguyên và trạng thái của ba thành viên; kiểm tra nguồn còn thiếu, xuất/nhập JSON và tạo bản bàn giao Markdown.

## Dùng trong Claude hoặc trên máy

- Để dùng dưới dạng HTML artifact trong Claude, cung cấp **nội dung một file HTML cho mỗi artifact** và yêu cầu Claude hiển thị nội dung đó dưới dạng HTML artifact. Cách tạo/hiển thị, sandbox và hỗ trợ JavaScript tùy phiên bản/giao diện Claude; các file này không được tự động xuất bản vào tài khoản Claude của bạn.
- Có thể tải file về và mở trực tiếp bằng trình duyệt hiện đại. Mỗi artifact tự chứa CSS/JavaScript, không tải thư viện bên ngoài. Chỉ các liên kết tìm kiếm và nguồn gốc cần mạng.
- Thay đổi được lưu vào `localStorage` nếu môi trường cho phép, **chỉ trên trình duyệt/nguồn gốc đó**. Một số sandbox hoặc chế độ riêng tư có thể chặn lưu trữ, clipboard hay tải tệp; nếu tính năng bị chặn, mở file trong trình duyệt thông thường. Nếu clipboard bị chặn, chọn và sao chép Markdown từ ô hiện ra.
- Để chuyển máy: xuất JSON, chuyển qua kênh nhóm được phép, rồi dùng nút nhập. **Nhập sẽ thay thế** dữ liệu cục bộ sau khi xác nhận, không tự hợp nhất. Chuyển file HTML không mang theo ghi chú hoặc kế hoạch đã nhập; cần xuất JSON riêng. Không nhập dữ liệu nhạy cảm, mật khẩu hay token.

## Phạm vi và cảnh báo

- Artifact nghiên cứu **không phải công cụ tìm kiếm tự động hay AI agent**, không truy cập/đọc nguồn trong nền. Liên kết Google Scholar là điểm bắt đầu tìm kiếm; người dùng phải mở nguồn gốc và kiểm chứng trích dẫn/phương pháp. Không coi nội dung tóm tắt là kết quả thực nghiệm hoặc bằng chứng tái lập.
- Các bản ghi gốc rút từ [`research/2026-11-27-cac-phuong-an-da-cong-bo.md`](../research/2026-11-27-cac-phuong-an-da-cong-bo.md). Bài XGTFormer chỉ được đọc tóm tắt; Anwar dùng CSE-CIC-IDS2018, không phải CICIDS2017.
- Artifact phân công là **bản nháp**. Mọi người thực hiện toàn bộ pipeline nhưng có thể chọn dữ liệu và mô hình khác nhau; cấu hình thực tế, mô hình chung, deadline và protocol chưa được xác nhận. Chỉ so sánh trực tiếp khi cùng dataset, split, nhãn và cách đánh giá; khác phần cứng không tự so sánh thời gian.
- CICIDS2017 và IDS2025 có thể liên quan; chưa chứng minh tệp `IDS2025.xlsx` trong repo đúng bản phát hành Mendeley. XGBoost, LightGBM và CatBoost đã được nêu trong assignment nên không mặc định là ngoài học phần. Cần ghi rõ trạng thái đề xuất và không tự chạy thí nghiệm.
- Tệp JSON từ artifact chứa nội dung thành viên tự nhập, có thể có thông tin cá nhân. Rà soát trước khi chia sẻ; không coi localStorage là kho bảo mật hay nơi sao lưu chung.
