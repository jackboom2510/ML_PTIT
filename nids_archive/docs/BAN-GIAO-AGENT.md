# Bàn giao cho thành viên và agent trên máy khác

**Cập nhật:** 27/11/2026. Tài liệu này là trạng thái tại thời điểm ghi, không tự cập nhật theo các phiên làm việc khác; người nhận phải kiểm tra Git và nhật ký bàn giao mới nhất trước khi thao tác.

## 1. Tóm tắt dự án

Nhóm có **ba thành viên, mỗi người thực hiện pipeline trọn vẹn từ đầu tới cuối**, không chia theo công đoạn. Người dùng đề xuất mỗi người chọn dataset và mô hình để giảm khối lượng, thay vì ai cũng chạy mọi mô hình; cấu hình cụ thể và phương án đối chứng vẫn chờ chốt. Benchmark và phân tích lỗi là trọng tâm đã được người dùng đồng ý. Toàn nhóm cần dùng ba nguồn UNSW-NB15, CICIDS2017 chính thức và `IDS2025.xlsx` có sẵn, cùng mô hình học phần, ít nhất một phương pháp ML mở rộng ngoài học phần và một phương pháp học sâu. Xem [phân công](PHAN-CONG-NHOM.md).

Nhóm **chưa chốt**: chọn cách phân việc, tên/cấu hình từng máy, nền tảng, deadline, nhị phân/đa lớp, danh sách chính xác mô hình, split/metric/chi phí, ngân sách, và mô hình lai. Người dùng chỉ đồng ý benchmark và phân tích lỗi, **chưa đồng ý AE + XGBoost**. Không bắt đầu cài đặt, tải dữ liệu, huấn luyện hoặc đánh giá test theo kế hoạch cho đến khi thảo luận xong và được xác nhận hiểu biết chung. Việc tạo/cập nhật tài liệu phục vụ thảo luận là được yêu cầu.

## 2. Nguồn sự thật trong repo

| Nơi đọc | Mục đích |
|---|---|
| [`AGENTS.md`](../AGENTS.md) | Quy tắc an toàn, khoa học và phạm vi cho coding agent. |
| [`docs/PHAN-CONG-NHOM.md`](PHAN-CONG-NHOM.md) | Đề xuất phân chia dataset/mô hình, ba pipeline trọn vẹn và bảng phân công chưa gán. |
| [`docs/MAU-BAN-GIAO.md`](MAU-BAN-GIAO.md) | Mẫu cập nhật, hợp đồng kết quả/chứng cứ. |
| [`artifacts/`](../artifacts/README.md) | Hai HTML artifact hỗ trợ nghiên cứu công trình và lập phân công; dữ liệu nhập lưu cục bộ hoặc xuất JSON, không tự đồng bộ. |
| [`docs/tai-lieu-giang-vien/`](tai-lieu-giang-vien/README.md) | Sáu assignment gốc và đối chiếu nội dung. |
| [`research/2026-11-27-academic-nids-ml.md`](../research/2026-11-27-academic-nids-ml.md) | Dataset, slide Drive, mẫu báo cáo và giới hạn chứng cứ. |
| [`research/2026-11-27-cac-phuong-an-da-cong-bo.md`](../research/2026-11-27-cac-phuong-an-da-cong-bo.md) | Các nghiên cứu học thuật và hướng phương pháp tham khảo. |
| [`research/2026-11-27-ke-hoach-trien-khai.md`](../research/2026-11-27-ke-hoach-trien-khai.md) | Phương án 1–2 tuần/1 tháng, Kaggle/CPU; đề xuất, chưa chốt. |
| [`research/GLOSSARY.md`](../research/GLOSSARY.md) | Thuật ngữ đã ghi nhận. |
| [`.agents/skills/`](../../.agents/skills/) | Các skill đã lưu; availability và cách kích hoạt tùy agent, không giả định có Skill tool/sub-agent. |
| `IDS2025.xlsx` ở root | Tệp có sẵn **đã tracked**: 91.830 dòng dữ liệu, SHA-256 `d9f1d15abb54c80ade4efd264edd3a65821b72ec9619f0a64c8ebb7587134544`. Không thay đổi/xóa. |

Các assignment người dùng gửi là tài liệu tham khảo. Bài `Random-Forest.md` đã nêu XGBoost, LightGBM và CatBoost như lựa chọn gradient boosting; không tuyên bố chúng chắc chắn ngoài học phần. Xem chi tiết và SHA-256 trong tài liệu giảng viên.

## 3. Điều đã biết và rủi ro

- Không có mã mô hình, bộ test phần mềm hay kết quả thực nghiệm benchmark đã được tạo tại thời điểm này. Những con số trong tài liệu nghiên cứu là thống kê dữ liệu được quan sát hoặc số liệu của bài báo, **không phải kết quả nhóm**.
- Chưa tải/kiểm chứng toàn bộ UNSW/CIC trong phiên; nguồn tham khảo: [UNSW](https://research.unsw.edu.au/projects/unsw-nb15-dataset), [CICIDS2017](https://www.unb.ca/cic/datasets/ids-2017.html), [Mendeley IDS2025](https://data.mendeley.com/datasets/pkskt3fv3v/1). Hãy kiểm tra quyền và tính khả dụng khi được phép triển khai.
- Trang Mendeley nói IDS2025 dẫn xuất từ CICIDS2017, nhưng file local chưa được đối chiếu checksum/phiên bản. Không coi CIC và IDS2025 là hai nguồn độc lập; không mặc định file local đúng bản Mendeley.
- File local có 29 dòng Infiltration và giá trị dạng chuỗi `NaN`/`Infinity` theo khảo sát trước; các bước xử lý phải được kiểm lại và công bố. Không tự xem thứ tự dòng là thời gian.
- Sandbox quan sát trước đây có 2 CPU và khoảng 3,85 GiB RAM, không thấy GPU; đây không phải cấu hình của các máy nhóm hoặc cam kết cho phiên khác.
- Một số tài liệu nghiên cứu cũ thể hiện **đề xuất**, không phải quyết định. Ưu tiên thông tin được xác nhận tại đây và hỏi khi có xung đột; không suy ra AE + XGBoost, FT-Transformer, mô hình cụ thể hay mọi người chạy cả ba dataset đã được phê duyệt.

## 4. Chuyển giao an toàn sang máy khác

**Cảnh báo quan trọng:** tại thời điểm soạn, các thư mục `.agents/`, `docs/`, `research/` và `AGENTS.md` có thể còn là file chưa được Git theo dõi/commit. Clone hoặc `git pull` chỉ nhận trạng thái đã commit và đẩy lên, **không tự mang theo thay đổi chưa commit**. Kiểm tra `git status --short --branch` tại máy nguồn trước khi chọn cách chuyển. Không commit/push/tạo PR nếu chưa được người dùng cho phép.

**Cách A — chuyển snapshot tài liệu riêng, không cần Git** (chỉ khi được phép chia sẻ các assignment và tài liệu):

1. Từ root repo, kiểm tra `git status --short --branch`; xem lại quyền chia sẻ và nội dung trước khi đóng gói. Ví dụ tạo gói bên ngoài repo, chỉ gồm tài liệu/skills chứ không chứa dữ liệu lớn, `.git`, output hay secrets:
   ```bash
   tar -czf /tmp/nids-docs-handoff.tar.gz AGENTS.md .agents/skills docs research
   sha256sum /tmp/nids-docs-handoff.tar.gz
   ```
2. Chuyển file bằng kênh nhóm được phép, gửi SHA-256 qua kênh xác minh phù hợp. `/tmp` chỉ là vị trí tạm trên máy nguồn; file đó **không tự xuất hiện trên máy khác**.
3. Máy nhận kiểm tra checksum và nội dung danh sách bằng `tar -tzf` trước khi giải nén vào thư mục tạm; so sánh với file đang có, chỉ chép những file được thống nhất, không tự ghi đè thay đổi cục bộ. Gói không mang dataset `IDS2025.xlsx`.
4. File `IDS2025.xlsx` được track tại commit gốc; nếu máy nhận lấy được repo chứa file, kiểm tra checksum ở mục 2. Không mặc định mọi người có quyền truy cập repo hay bản dữ liệu khác. Hai nguồn còn lại lấy theo trang gốc sau khi được phép và ghi hash riêng; không public dữ liệu/assignment nếu chưa rõ quyền.

**Cách B — Git:** chỉ sau khi người dùng cho phép commit/push và trong phạm vi branch được phép của môi trường. Cần review các file chuẩn bị chia sẻ, quyền assignment, commit, push rồi cung cấp commit hash; người nhận đối chiếu commit + `git status`, đồng thời không ghi đè thay đổi local. Repo đang có tệp dữ liệu lớn đã tracked; không mở rộng danh mục dataset/checkpoints trong Git. Không giả định một `git diff` bình thường bao gồm file chưa track.

## 5. Cách bắt đầu một agent mới

1. Mở checkout/snapshot hợp lệ, đọc `AGENTS.md` và tài liệu này; xác nhận các file tồn tại, kiểm tra `git status` và tránh làm mất công việc local.
2. Đọc [phân công](PHAN-CONG-NHOM.md), [assignment](tai-lieu-giang-vien/README.md), [nghiên cứu](../research/2026-11-27-academic-nids-ml.md) và bản [công trình tương tự](../research/2026-11-27-cac-phuong-an-da-cong-bo.md).
3. Hỏi thành viên về việc được giao và quyết định còn mở; ưu tiên quyền truy cập thực tế thay vì yêu cầu mật khẩu. Không dùng kết quả do agent khác tóm tắt làm bằng chứng khi chưa truy cập được artifact hoặc nguồn.
4. Sau khi được phép và đã chốt protocol, hoàn thành **toàn bộ pipeline** cho phạm vi đã phân công, chia sẻ bằng [mẫu](MAU-BAN-GIAO.md). Báo rõ version, hash, split và giới hạn nếu một bước bị chặn.
5. Khi kết thúc phiên, cập nhật nhật ký/bàn giao với những file và kiểm tra thực sự thực hiện, điểm chưa hoàn tất, thông tin di chuyển artifact được phép. Không ghi secret hoặc dữ liệu cá nhân không cần thiết.
