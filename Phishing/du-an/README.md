# Khung làm việc chung — dự án Phishing

Đây là **khung thư mục trống** để ba thành viên triển khai pipeline riêng và tổng hợp báo cáo. File `.gitkeep` chỉ giữ thư mục trong Git; không phải mã đã chạy, dữ liệu hoặc kết quả. Không tự tải dataset, cài đặt hay train cho tới khi nhóm thống nhất theo [hướng dẫn repo](../../AGENTS.md).

## Phân công

| Thư mục | Thành viên | Hai mô hình ML | Mô hình phụ |
|---|---|---|---|
| `thanh-vien/tv1-thang/` | @Thắng (TV1) | Random Forest, Logistic Regression | EBM |
| `thanh-vien/tv2-tan/` | @Tân (TV2) | Logistic Regression, SVM tuyến tính | XGBoost |
| `thanh-vien/tv3-thai/` | @Thái (TV3) | Random Forest, SVM tuyến tính | Character 1D-CNN |

Mỗi người chịu trách nhiệm **pipeline đầy đủ** cho các model mình nhận, không chia mỗi người chỉ làm một công đoạn. Những mô hình trùng nhau do từng người thực hiện để đối chiếu, không mặc định là các seed độc lập. Xem [phân công và protocol](../docs/PHAN-CONG-VA-MO-HINH.md) để biết chi tiết; tên TV1 tại đây được cập nhật theo xác nhận mới nhất của nhóm, các bản đề xuất cũ có thể vẫn ghi chưa gán. [Kế hoạch TV3](../docs/KE-HOACH-THANH-VIEN-3-THAI.md).

## Cấu trúc

```text
Phishing/du-an/
├── README.md
├── thanh-vien/
│   ├── tv1-thang/                 RF / LR / EBM
│   ├── tv2-tan/                   LR / SVM / XGBoost
│   └── tv3-thai/                  RF / SVM / Char-CNN
│       ├── configs/               Cấu hình thí nghiệm không chứa bí mật
│       ├── src/                   Pipeline cá nhân và các bước chạy
│       ├── mo-hinh/               Thư mục riêng theo model được phân công
│       ├── notebooks/             Notebook có nội dung được phép chia sẻ
│       ├── tests/                 Kiểm thử pipeline và dữ liệu giả
│       ├── ket-qua/               Chỉ bảng tổng hợp nhỏ, không nhạy cảm
│       └── ghi-chu/               Kế hoạch, quyết định, hướng dẫn tái lập
├── chung/
│   ├── configs/                   Cấu hình/chính sách chung đã review
│   ├── src/                       Parser, features, split, evaluator dùng chung
│   ├── tests/                     Kiểm thử chung bằng dữ liệu giả
│   └── tai-lieu/                  Protocol, data card và manifest mô tả an toàn
└── bao-cao/
    ├── chuong/                    Sáu thư mục nội dung theo chương
    ├── hinh/                      Hình/biểu đồ nhỏ, đã được phép chia sẻ
    ├── bang/                      Bảng tổng hợp nhỏ, không có URL thô
    ├── tai-lieu-tham-khao/        Danh mục và thông tin trích dẫn đã kiểm chứng
    └── phu-luc/                   Nội dung bổ trợ được phép chia sẻ
```

Các thư mục `configs`, `src`, `mo-hinh`, `notebooks`, `tests`, `ket-qua`, `ghi-chu` và các thư mục model đều có trong **cả ba** thư mục thành viên; cây trên chỉ mở rộng một thư mục làm ví dụ. Thư mục `mo-hinh/` dành cho **mã và mô tả**, không lưu checkpoint hay trọng số lớn vào Git. Không có môi trường, runner hay script thực nghiệm được cài đặt sẵn.

Sáu thư mục trong `bao-cao/chuong/` lần lượt là giới thiệu, cơ sở lý thuyết, dữ liệu, mô hình/thực nghiệm, kết quả và kết luận. Khung này bổ sung, **không thay thế** [template báo cáo DOCX](../docs/bao-cao/Template-bao-cao-hoc-may-phishing.docx) và [script tạo template](../docs/bao-cao/tao_template.py) hiện có. Các thành viên có thể đóng góp bản thảo Markdown theo chương; nhóm thống nhất người biên tập và đối chiếu trước khi đưa vào bản Word chung. Nếu chỉnh sửa DOCX đồng thời, thống nhất một người tích hợp để tránh xung đột file nhị phân. Bản Word trên My Drive là bản riêng, không tự đồng bộ với Git.

## Cách phối hợp

1. Nhóm xác nhận dataset, quyền sử dụng, yêu cầu môn, split, đánh giá và ngân sách trước. A/B/C là PhiUSIIL, URL-Phish v2 và CompPhish v4 **đề xuất**, chưa mặc định đã được kiểm tệp, license hay nhãn.
2. Sau khi được duyệt, mỗi người làm trong thư mục của mình; dùng lại thành phần `chung/` được review nhưng tự kiểm và thực hiện cả pipeline. Lưu config/phiên bản, seed, mục đích, script và test; chọn cấu hình bằng source train/validation, khóa target test.
3. Thay đổi `chung/` hoặc `bao-cao/` cần nhóm review vì ảnh hưởng mọi người. Ghi mã nguồn, quyết định, log tổng hợp và đóng góp của từng người; phối hợp branch/PR theo quy trình nhóm. Không coi các `.gitkeep` là công việc đã hoàn thành.
4. Tổng hợp các bảng/đồ thị chỉ khi có kết quả thật, cùng cohort và có provenance. Nếu test thiếu lớp hoặc không tính được chỉ số thì ghi NA và lý do, không tạo số giả.

## Quy tắc an toàn và chia sẻ

- Không mở URL phishing, không tải/thực thi HTML độc hại; không commit URL thô, dữ liệu, secrets, checkpoint hoặc output lớn. Không đưa dữ liệu nhạy cảm vào notebook output, log hay file metadata.
- Lưu dataset, manifest có thể nhận diện mẫu và model ở nơi lưu riêng được phép; trong repo chỉ ghi metadata, phiên bản, checksum, schema, đường dẫn/hướng dẫn chung và thống kê tổng hợp khi được phép. Kiểm license trước khi chia sẻ bất kỳ phần dữ liệu nào.
- Repository **không tự bỏ qua** các thư mục này: `.gitkeep` không phải cơ chế bảo vệ. Trước `git add`/commit, xem kỹ `git status` và staged diff; tự quản lý dữ liệu và output ngoài repo theo chính sách nhóm. Không đưa credential vào config.
- Các file dưới `ket-qua/`, `bang/`, `hinh/` chỉ được commit khi nhỏ, an toàn, được quyền chia sẻ và đã rà soát. Đây không phải kho lưu toàn bộ dữ liệu hay checkpoint.
