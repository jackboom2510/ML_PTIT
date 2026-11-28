# Bàn giao người và agent — HAR điện thoại

**Cập nhật 27/11/2026; chỉ phản ánh các bước đã làm đến thời điểm ghi.** Đọc `git status --short --branch` khi bắt đầu phiên mới; không giả định nội dung chưa commit đã có trên máy khác.

## Cập nhật tổ chức hai hướng

Hai thư mục dự án hiện nằm trong cùng repo: [HAR](../README.md) và [Phishing](../../Phishing/README.md). [Báo cáo phishing mở rộng](../../Phishing/research/2026-11-27-academic-dataset-cross-evaluation.md) bổ sung ít nhất ba dataset ứng viên và protocol 3×3/LODO. Dataset chưa tải, tính độc lập và license cần kiểm; chưa chốt nhóm hay chạy model. File HAR cũ đã chuyển vào HAR/, file phishing cũ vào Phishing/; các hướng dẫn dưới là lịch sử thời điểm ghi. HTML vẫn giữ nguyên; nên xuất JSON dự phòng localStorage trước khi thay đổi đường dẫn hoặc trình duyệt.

## Bổ sung lịch sử: hướng phishing đang so sánh

Người dùng bổ sung đề xuất phát hiện website/URL phishing trên nhiều bộ dữ liệu và PDF mô tả hướng làm; đã viết [nghiên cứu sâu và so sánh với HAR](../../Phishing/research/2026-11-27-academic-phishing-da-bo-du-lieu.md). Đây là phương án để nhóm cân nhắc, **chưa thay thế lựa chọn HAR**, chưa được giảng viên phê duyệt, chưa tải dataset hay thực nghiệm. PDF đề xuất UCI Phishing Websites + PhiUSIIL nhưng bản UCI cũ chỉ công bố đặc trưng đã mã hóa, chưa chứng minh mapping tương thích. Cặp ứng viên PhiUSIIL + URL-Phish v2 có URL để tính chung feature, cần xác nhận việc tải, license, nhãn và overlap; hỏi giảng viên trước khi thay cặp. Không truy cập URL phishing và không dùng test để chọn model.

## 1. Trạng thái và yêu cầu

- Nhóm ba người, mỗi người làm trọn pipeline của phạm vi được giao; đề xuất chia dataset/mô hình để không bắt ai chạy tất cả, nhưng chưa chốt thành viên, model hay tập dữ liệu. Cần ít nhất hai dataset theo yêu cầu đồ án; mục tiêu nghiên cứu hướng này là ba dataset dễ tiếp cận.
- Người dùng chọn hướng **nhận biết hoạt động từ cảm biến điện thoại**, muốn làm tài liệu tổng hợp tương tự NIDS. Chưa thống nhất protocol chi tiết, ứng dụng, ngân sách, máy, deadline, hay lựa chọn cuối.
- Đã nghiên cứu tài liệu và đối chiếu notebook; **chưa tải dữ liệu HAR, chạy code/model, tạo kết quả hoặc kiểm app**. Chỉ bắt đầu thí nghiệm khi được nhóm đồng ý.
- Dữ liệu cũ đã chuyển vào [`nids_archive/`](../../nids_archive/README.md); `.git/` và `.agents/` giữ tại chỗ. Đã xác minh SHA-256 32 file khi chuyển; `IDS2025.xlsx` hash `d9f1d15abb54c80ade4efd264edd3a65821b72ec9619f0a64c8ebb7587134544`. `.gitignore` chưa sửa theo yêu cầu.

## 2. Tài liệu chủ động

| File | Nội dung |
|---|---|
| [README](../../README.md), [AGENTS.md](../../AGENTS.md) | Chỉ mục, quy tắc và ranh giới dự án. |
| [Nghiên cứu](../research/2026-11-27-academic-har-cam-bien-dien-thoai.md) | Tính khả thi, ba nguồn UCI HAR/MotionSense/WISDM 2019, nguy cơ, nguồn gốc. |
| [Nguồn tương tự](../research/2026-11-27-cong-trinh-notebook-har.md) | Bài báo, notebook Kaggle, mã GitHub, hạn chế tái lập. |
| [Protocol](../research/2026-11-27-ke-hoach-har.md) | Đề xuất phân lớp, subject-disjoint, leakage, đánh giá và kế hoạch. |
| [Phân công](PHAN-CONG-NHOM.md), [mẫu bàn giao](MAU-BAN-GIAO.md) | Khung nhóm, run record; chưa gán người. |
| [Artifact HTML](../artifacts/README.md) | Ghi chú nghiên cứu và phân công tự chứa; localStorage không tự đồng bộ. |
| [Assignment](../../nids_archive/docs/tai-lieu-giang-vien/README.md) | Nội dung học phần và quyền chia sẻ cần kiểm tra. |

## 3. Quyết định cần thống nhất

1. Phạm vi lớp và mục đích sử dụng; chỉ smartphone hay tính cả wearable; chính xác hai/ba bộ và phiên bản.
2. Mô hình ML học phần, ít nhất một phương pháp ML mở rộng ngoài học phần và một phương án học sâu; XGBoost/LightGBM/CatBoost đã được nhắc trong assignment, không chắc tính là ngoài học phần. Kiểm tra tiêu chí với giảng viên.
3. Phân công từng người, máy/quota, split, số lượt thử, model chung, tiêu chí so sánh, nguồn và quyền. Các ví dụ trong tài liệu chỉ là đề xuất.
4. Có làm chuyển bộ hoặc demo thật không; không coi benchmark offline là bằng chứng đã triển khai IoT hay hiệu quả y tế.

## 4. Chuyển giao giữa máy

- File chưa commit **không có trong clone/pull**. Nếu được phép, chuyển snapshot tài liệu qua kênh nhóm, xác minh SHA-256 và quyền chia sẻ, so sánh nội dung trước khi chép để tránh ghi đè. Không đóng gói `.git`, secrets, data lớn hoặc assignment nếu chưa có quyền. Artifact HTML và dữ liệu JSON người dùng nhập phải chuyển riêng; localStorage theo trình duyệt.
- Chỉ commit/push theo yêu cầu người dùng và quy tắc branch môi trường. Việc di chuyển mới có thể hiển thị dạng xóa/thêm trước khi stage; Git nhận diện rename theo độ tương đồng. **Ignore không loại file đang tracked hay lịch sử dữ liệu lớn.**
- Khi được duyệt làm thực nghiệm: sử dụng [mẫu bàn giao](MAU-BAN-GIAO.md), ghi nguồn/hash, split theo người, seed, cấu hình, môi trường, metric thực, đường dẫn output và tình trạng. Review chéo mà không bắt mọi thành viên chạy cả grid.
