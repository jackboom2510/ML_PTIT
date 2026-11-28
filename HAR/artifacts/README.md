# Artifact HTML cho HAR

Hai trang HTML độc lập, không cần server hoặc thư viện bên ngoài:

1. [`nghien-cuu-har.html`](nghien-cuu-har.html): danh mục nguồn đã khảo sát, lọc theo loại và ghi chú từng nguồn.
2. [`phan-cong-har.html`](phan-cong-har.html): bản nháp phân việc cho ba người; điền dataset, model, tài nguyên và ghi chú.

Mở tệp bằng trình duyệt hoặc cung cấp nội dung HTML cho Claude để thử hiển thị như artifact (tùy môi trường, chưa kiểm trên Claude). **Không tự truy cập nguồn hoặc chạy thí nghiệm.** Tóm tắt có nguồn chỉ để bắt đầu; kiểm paper/code gốc, split và quyền trước sử dụng. Danh mục không ngụ ý đã tái lập.

Thay đổi lưu ở `localStorage` nếu trình duyệt cho phép, chỉ theo máy/trình duyệt/nguồn gốc; không tự đồng bộ. Có thể xuất JSON, gửi qua kênh cho phép rồi nhập trên máy khác; nhập thay thế dữ liệu đang có sau xác nhận. Xuất Markdown tạo nội dung để sao chép thủ công. Sandbox có thể chặn localStorage hoặc tải file; khi đó sao chép Markdown, không mặc định đã lưu. Không nhập secrets hoặc dữ liệu cá nhân không cần thiết; rà soát JSON trước chia sẻ. Hai tệp dùng khóa lưu riêng cho HAR, không đọc dữ liệu cũ của NIDS.
