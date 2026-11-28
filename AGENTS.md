# Hướng dẫn cho người và coding agent — HAR và Phishing

## Tên repository

- Repository GitHub đã đổi tên thành **`jackboom2510/ML_PTIT`** (https://github.com/jackboom2510/ML_PTIT); dùng tên này trong tài liệu và liên kết mới. Tên thư mục checkout cục bộ hoặc tên branch có thể vẫn mang tên cũ, không tự đổi chúng.

## Đọc trước

1. [Chỉ mục hai hướng](README.md), [HAR](HAR/README.md), [Phishing](Phishing/README.md) và [nghiên cứu phishing mới](Phishing/research/2026-11-27-academic-dataset-cross-evaluation.md).
2. [Trạng thái và bàn giao](HAR/docs/BAN-GIAO-AGENT.md), [phân công](HAR/docs/PHAN-CONG-NHOM.md) và [mẫu bàn giao](HAR/docs/MAU-BAN-GIAO.md).
3. [Nghiên cứu HAR](HAR/research/2026-11-27-academic-har-cam-bien-dien-thoai.md), [công trình/notebook](HAR/research/2026-11-27-cong-trinh-notebook-har.md) và [protocol đề xuất](HAR/research/2026-11-27-ke-hoach-har.md).
4. [Tài liệu học phần cũ](nids_archive/docs/tai-lieu-giang-vien/README.md): để tra nội dung, không coi mọi tiêu chí từng assignment là tiêu chí đồ án.

## Quyền tiếp cận tài liệu

- Ưu tiên tài liệu gốc hoặc bản tác giả hợp pháp mà người dùng và thành viên nhóm có thể đọc công khai. Ghi rõ bản toàn văn, chỉ abstract, cần quyền/đăng nhập hoặc chưa kiểm chứng; không coi quyền của agent là quyền của người dùng. Nếu không có toàn văn công khai, nói rõ giới hạn và đưa nguồn mở liên quan, không trình bày như thay thế cùng một bài.

## Phạm vi và an toàn

- Đề tài HAR điện thoại là hướng đang nghiên cứu; UCI HAR, MotionSense, WISDM 2019 là **đề xuất**, chưa chốt; phân công, protocol và mô hình chưa phê duyệt. Nhóm ba người, mỗi người làm pipeline trọn vẹn cho phạm vi được giao, không mặc định mọi người chạy mọi model.
- Với phishing: [phân công](Phishing/docs/PHAN-CONG-VA-MO-HINH.md) đề xuất mỗi người làm pipeline đầy đủ trên ba nguồn cho **hai model ML trong assignment và một model phụ**, theo cùng protocol; không chia người theo khâu. Kiểm bằng chứng môn học, chưa mặc định từng người đã học hay xác nhận EBM ngoài học phần. URL-only và cross-dataset là đề xuất; kiểm quyền, nhãn, nguồn và overlap, tách domain; fit/chọn model trên source train/validation, khóa target test. Không truy cập URL độc hại hay chạy HTML.
- Không tự tải dữ liệu, cài đặt, huấn luyện, thử nghiệm hoặc đánh giá cho tới khi nhóm thống nhất. Chưa có kết quả thực nghiệm của nhóm. Không bịa số liệu, quyền truy cập, tài nguyên hay tính khả dụng; trích kết quả tác giả kèm ngữ cảnh.
- Khi dùng dữ liệu HAR: tách subject train/validation/test, không dùng subject ID làm đặc trưng; tránh window chồng lấn qua partition hoặc qua ranh giới phiên. Scaler, chọn đặc trưng và các bước học thống kê chỉ fit trên train của từng fold; không chọn model bằng test. Nhãn và đơn vị giữa dataset phải kiểm thực tế trước khi transfer.
- Chỉ làm rõ ứng dụng gợi ý, không khẳng định phát hiện mọi hành vi, té ngã hoặc chẩn đoán y tế; cân nhắc quyền riêng tư và đồng thuận khi thu dữ liệu.
- Không tự commit, push, tạo PR, merge, chuyển hoặc đổi tên branch. Không ghi credential, dữ liệu lớn, checkpoint hay output nặng vào Git. Không sửa `.gitignore` nếu chưa được yêu cầu; ignore không xóa file đã track khỏi Git.
- Đọc file trước khi sửa, bảo toàn thay đổi chưa commit. File cũ được lưu tại `nids_archive/`; không xóa hoặc ghi đè. `IDS2025.xlsx` đã track trước đây, được chuyển đến archive theo yêu cầu, giữ nguyên nội dung.
- Kết thúc phiên được phép thì cập nhật bàn giao: việc đã làm, file, kiểm tra, blocker và bước tiếp. Không giả định clone/pull chuyển được file chưa commit hoặc tài nguyên trên máy khác. Kiểm tra quyền trước khi chia sẻ các assignment và dataset.
