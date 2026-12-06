# Kết nối bảng tiến độ Atlas công khai

**Chọn avatar chỉ là giao diện, không phải xác thực hay phân quyền. Lựa chọn lưu trong sessionStorage của tab, không xác minh ai đang dùng và không được ghi nhận là tác giả của thay đổi. Bảng được thiết kế công khai:** bất kỳ người nào biết project URL và public key (hai giá trị nằm trong trang) có thể đọc, tạo, sửa và xóa mọi task qua giao diện hoặc API. Người ngoài có thể spam, xóa sạch, sửa hàng loạt hoặc vượt qua kiểm tra xung đột của giao diện; không có danh tính người sửa hay lịch sử khôi phục. Không đưa thông tin nhạy cảm vào bảng. Cân nhắc sao lưu, theo dõi và hạn chế lạm dụng trước khi dùng chính thức. Chính sách này áp dụng riêng cho `atlas_tasks`, không mở các bảng khác.

Bảng chỉ có giao diện cho đến khi cấu hình; các task mẫu là gợi ý, không được lưu và không phải tiến độ nhóm. Polling mỗi 30 giây khi mở và có nút làm mới; không phải realtime socket.

## Dự án và cấu hình

1. Tạo/chọn Supabase project **riêng cho Atlas**. Không sửa các project hiện hữu. Kiểm tra chi phí, quota và điều khoản.
2. Trong SQL editor, áp dụng `schema.sql` đúng một lần vào project riêng **mới/chưa có bảng này**. Script bật RLS và cho `anon` lẫn `authenticated` đọc, tạo, cập nhật và xóa mọi task. Không có hạn chế theo email. SQL này dành cho setup mới, không phải migration cho bảng sẵn có; nếu đã áp dụng schema khác thì cần kiểm tra và tạo migration riêng để không mất dữ liệu. Chưa áp dụng script ở bất kỳ project nào.
3. Điền **Project URL** và **publishable key** (hoặc legacy anon key) vào `../assets/progress-config.js`. Hai giá trị là công khai trong trình duyệt. **Không đưa service_role, secret key, access token hay mật khẩu vào file, Git hoặc chat.**
4. Build `PYTHONDONTWRITEBYTECODE=1 python Phishing/research/artifacts/build.py`, kiểm thử `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s Phishing/research/artifacts/tests -v`, rồi triển khai lại Atlas theo pipeline hiện có. Thay đổi trên nhánh không tự cập nhật trang đã publish nếu chưa merge/deploy.
5. Trên bản HTTPS, kiểm tra không đăng nhập vẫn đọc/thêm/sửa/xóa, kiểm tra hai trình duyệt đồng bộ, lọc, mất mạng và thử xung đột. Dùng dữ liệu test không nhạy cảm. Giao diện kiểm tra revision khi sửa/xóa để giảm ghi đè vô tình nhưng **không phải** biện pháp bảo mật; người gọi API có thể bỏ qua revision. Task mẫu không tự nhập vào DB.

Chưa thiết lập sao lưu/khôi phục, kiểm duyệt, giới hạn tốc độ hay nhật ký lịch sử. Mọi người có thể xem và sửa kể cả khi họ không thuộc nhóm, và nội dung đã ghi có thể bị công cụ tìm kiếm hoặc bên thứ ba lưu lại. Nếu cần quyền riêng tư hoặc quy trách nhiệm thì không dùng chế độ này.

## Kế hoạch ban đầu

Giao diện khi chưa cấu hình hiển thị bản kế hoạch 66 đầu việc tóm lược từ sheet **ML_PTIT — Phân công chi tiết Phishing**, không phải dữ liệu đã đồng bộ. Thành viên 2 là Tân (LR/SVM/XGBoost), thành viên 3 là Thái (RF/SVM/CNN), thành viên 1 chưa gán. W1–W8 là mốc tương đối trong bản đề xuất, không phải hạn cam kết; tình trạng chưa được xác minh. Mỗi người làm pipeline đầy đủ. Các công việc về dữ liệu và huấn luyện chỉ là kế hoạch, phải qua gate duyệt.

Sau khi tạo schema ở project riêng, quản trị viên có thể kiểm tra và chạy `seed-plan.sql` **một lần có chủ ý** nếu muốn nhập 66 đầu việc ban đầu vào bảng chung. Trạng thái `todo` khi nhập là mặc định, không phải xác nhận rằng chưa làm; điều chỉnh theo nhóm. Script dùng ID cố định và `ON CONFLICT DO NOTHING`, không tự cập nhật task đã có; nếu một task đã bị xóa thì chạy lại sẽ tạo lại task đó. Không chạy lại trên bảng đang sử dụng mà không rà soát. Nó không đồng bộ hai chiều với Google Sheet; sau khi nhập, chỉnh sửa bảng Atlas không đổi Sheet và ngược lại. Chưa thực hiện nhập nào trên project thật.
