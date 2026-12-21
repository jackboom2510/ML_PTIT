# Bước 0 — Đối chiếu và bàn giao tạm thời của TV3

**Trạng thái: CHƯA HOÀN THÀNH — chờ quyết định phạm vi, gate và triển khai/kiểm thử.** Tài liệu đính kèm yêu cầu dừng tại Phase 0, không tự xem đề xuất là đã được phê duyệt.

## Đối chiếu những điểm quan trọng

| Vấn đề | Nguồn / hiện trạng | Quyết định hoặc giới hạn |
|---|---|---|
| Số dataset | Yêu cầu trực tiếp ngay trước: A PhiUSIIL + B URL-Phish v2, 2×2. Prompt đính kèm, phân công repo và Google Sheet: thêm C CompPhish v4, 3×3. | Người dùng đã chọn A/B, 2×2 cho TV3; khác đề xuất chung 3×3, cần nhóm cập nhật protocol/report. Không tuyên bố hoàn thành 3×3. |
| Nhân sự | Sheet Tổng quan: Nguyễn Tất Thắng là TV1, Phạm Thanh Tân TV2, Nguyễn Danh Thái TV3; bản `PHAN-CONG-VA-MO-HINH.md` và `progress_plan.py` cũ còn chưa gán TV1. | Cập nhật theo xác nhận gần nhất của người dùng: @Thắng TV1, @Tân TV2, @Thái TV3. Chưa sửa bản cũ ở lượt này. |
| Vai trò | Các nguồn đều đề xuất TV3 RF/SVM tuyến tính/Char-CNN; 2 review 3, 3 review 1. | Không suy ra đã duyệt cách dùng LinearSVC hay có kết quả. |
| Lịch | Sheet có W1–W8; prompt mới yêu cầu không dùng lịch trong điều phối. | Bỏ mốc ngày trong `state.json` mới; không xóa/sửa Sheet hay tiến độ đã có. |
| Nhãn, quyền và bản dataset | Tài liệu trong repo là metadata, file URL-Phish v1/v2 và mapping cần kiểm; không có bằng chứng kiểm tệp trong lượt này. | Để G1 chưa duyệt; không suy ra quyền upload lên Kaggle hay nhãn thật. |
| Ngưỡng | Repo và prompt ưu tiên source-validation: AP chọn model, ngưỡng recall tối đa với FPR ≤1%, có điều kiện đủ mẫu và fallback. | Chưa có phê duyệt về số âm/domain tối thiểu, fallback hay phiên bản SVM. |
| Khóa test | `approval.yaml` do lượt này tạo chỉ là biểu mẫu; notebook cũ kiểm `approval_confirmed` trong JSON riêng, stage hiện là stub. | Hai cơ chế chưa đồng bộ, chưa có test-lock/sign-off/kiểm một lần hay UI. Không dùng bất cứ cái nào như biện pháp bảo mật. |
| Thực thi dry-run | Prompt đề nghị train/evaluate synthetic. `AGENTS.md` hiện ghi không cài đặt, train, thử nghiệm hoặc đánh giá đến khi nhóm thống nhất. | Người dùng đã cho phép cài dependency và chạy dry-run giả lập; đã cài tạm vào /tmp/tv3-deps và chạy thử. Không suy ra dữ liệu thật, protocol hay G0–G3 đã được nhóm duyệt. |

## Bằng chứng đã kiểm / chưa kiểm

- Đã xem `AGENTS.md`, tài liệu phân công/kế hoạch TV3, README dự án và mã `progress_plan.py`; đã đọc một phần các skill nghiên cứu/đọc paper. Không có công cụ điều phối sub-agent độc lập trong phiên, nên không thể khẳng định có multi-agent hay critic độc lập.
- Đã đọc Google Sheet được tạo ở lượt trước: tab Tổng quan và đầu việc TV3 qua connector; truy vấn nhiều tab bị cắt, vì vậy **chưa xác minh trọn vẹn** tab Mốc tiến độ/Tài liệu và không khẳng định đã đọc Excel gốc. Không sửa Sheet.
- Atlas live chưa được kiểm ở lượt này; workspace có artifact HTML tương ứng nhưng không chứng minh bản deploy trùng phiên bản. Chưa kiểm toàn bộ nghiên cứu, skill, nguồn tài liệu gốc hoặc làm lại nghiên cứu học thuật.
- `state.json`: 22 đầu việc từ snapshot `progress_plan.py`, status mặc định chưa kiểm chứng, **không đồng bộ** Sheet/Atlas. `gates/approval.yaml`: G0 đã ghi nhận người dùng xác nhận dự án cá nhân, G1–G3 chưa đủ bằng chứng; file chưa được đọc/enforce bởi code. Hai file chỉ là ghi nhận, không có tác dụng bảo mật.
- Sườn notebook `kaggle_tv3/stages.py` vẫn `NotImplementedError` cho audit, train và evaluate. Đã chạy demo synthetic A/B (12 ô), kiểm thử tiêm lỗi giao nhóm và padding; chưa có audit PSL hoặc tập T-* đầy đủ. Snapshot dependency là lock phiên bản không có hash, không xác nhận cho Kaggle. Chưa có UI, ảnh chụp, test-lock, critic độc lập, pilot thực hay pipeline thật. Chưa đủ điều kiện sign-off Phase 0.

## Chờ người dùng/nhóm làm rõ

1. Đã chọn hai nguồn A/B với 2×2. Có manifest toàn nguồn đã được nhóm review chưa?
2. Đã duyệt G0/G1, quyền dữ liệu, quyền lưu/chạy trên Kaggle private và nơi lưu riêng chưa? Nếu chưa, giữ nguyên false. G2/G3 có bằng chứng gì chưa?
3. Được dùng LinearSVC thay SVC tuyến tính không; framework CNN đã chọn PyTorch. Kaggle CPU/RAM/GPU/quota nào có thể dùng?
4. Tiêu chí threshold FPR, số negative/group tối thiểu, fallback, xử lý IP/localhost/private suffix, overlap, CI/seed và kế hoạch CNN cải tiến/LODO cần nhóm quyết định khi đến gate tương ứng.
5. Đã cho phép dry-run và cài dependency; người dùng muốn thử dữ liệu thật nhưng chưa xác nhận nhóm đã phê duyệt G0–G3, quyền Kaggle và manifest. Cần xác nhận từng điều kiện trước khi tải/chạy.

## Bước tiếp

Sau khi làm rõ phạm vi và được phép, thiết kế protocol và gate đọc từ một nguồn duy nhất, triển khai/kiểm thử an toàn với dữ liệu giả, tạo UI/sign-off cùng cơ chế kiểm hash và kiểm bằng chứng; không tự ký, không công bố kết quả giả. Dữ liệu thật, huấn luyện và test chờ gate tương ứng và sự đồng thuận của nhóm. Không tự commit/push.

## Kiểm thử synthetic trong phiên

- `PYTHONPATH=/tmp/tv3-deps:Phishing/du-an/thanh-vien/tv3-thai/src python -m kaggle_tv3.synthetic_demo --synthetic-only`: chạy xong 12 ô giả, không lưu metric vào báo cáo. Dữ liệu `.example` do code tạo trong bộ nhớ; RF, SVC và CNN PyTorch là mẫu minh họa.
- `PYTHONPATH=/tmp/tv3-deps python -m unittest discover -s Phishing/du-an/thanh-vien/tv3-thai/tests -v`: 8 test đạt. Có test tiêm domain trùng train/test xác nhận `verify_split` từ chối; test padding/UNK và test chặn socket. Đây không phải toàn bộ T-*, không phải critic độc lập hoặc kiểm chứng protocol production.
- Không tải/đọc dataset thật; `stages.py` vẫn chặn `NotImplementedError` sau kiểm config, UI/sign-off và đánh giá thật chưa implement.

## Cập nhật metadata và công cụ URL-only

- Đã xác nhận metadata từ UCI và API Mendeley: [data card và nguồn](DATA-CARD-METADATA.md). Mendeley v2 công bố hash, chưa kiểm file. Không thể xác nhận tính giống nhau giữa file v1/v2 từ metadata v1 không có danh sách file.
- Người dùng cho biết làm cá nhân, đồng ý ý tưởng, chọn A/B, LinearSVC và PyTorch. Đã ghi G0 theo ý kiến người dùng; G1–G3 vẫn false vì chưa có tệp, audit/manifest, pipeline thực, test lock và sign-off.
- Đã thêm `src/kaggle_tv3/url_groups.py`: parser và nhóm theo PSL snapshot tldextract 5.3.0, private suffix và không kết nối mạng; **chưa nối** pipeline thật. Bốn test synthetic cho parser, chặn socket, private suffix và tiêm overlap đạt trong lượt này. Tổng 12 test: 9 đạt, 3 synthetic RF/SVM/CNN bị skip vì `/tmp/tv3-deps` của lượt trước không còn; lần trước 8 test khi có môi trường đầy đủ đều đạt.
- Download từ UCI trực tiếp trong sandbox không thành công; chỉ những host được cho phép mới có outbound. Không tự lấy bản mirror chưa xác minh hay nói đã chạy dữ liệu thật. Hãy cung cấp hai tệp CSV gốc hoặc gắn input lên Kaggle riêng tư; hiện chưa có connector Kaggle hay quyền điều khiển tài khoản.

## Cập nhật nguồn A qua ucimlrepo

- Theo yêu cầu người dùng, đã thử `ucimlrepo==0.0.7`, `fetch_ucirepo(id=967)` từ sandbox: `ConnectionError: Error connecting to server`; không thu được dữ liệu A.
- Đã thêm notebook `00b_uci_phiusiil.ipynb`, module `uci_source.py` và test mock; nguồn A có thể dùng CSV dẫn xuất tại `/kaggle/working` cùng session hoặc private Kaggle input ở session khác. Chỉ lưu URL và nhãn gốc, không xem hay truy cập URL. Hash được in là hash file dẫn xuất.
- URL-Phish đã được đưa vào `Phishing/data/URL_Phish_dataset.csv` ở lượt trước và khớp LFS pointer/Mendeley hash; chưa thực hiện audit hay train. Dataset chưa được commit trong workspace.
- Đã kiểm offline 16 test: 13 PASS, 3 SKIP vì thiếu PyTorch/scikit-learn; các test UCI dùng mock, không xác nhận mạng UCI hay Kaggle hoạt động. Các stage thực và gate enforcement vẫn chưa implement.

## Xác nhận G0/G1/G2 và tiến độ triển khai

Người dùng xác nhận toàn bộ G0/G1/G2; `approval.yaml` ghi nhận ý kiến này, không khẳng định agent đã kiểm thực tế quyền, hash hoặc manifest. G3 vẫn chưa được xác nhận. Đã triển khai audit/split ban đầu tại `data_audit.py` và notebook 01, kiểm bằng CSV tổng hợp; chưa chạy trên input Kaggle. Manifest chỉ trong bộ nhớ và có URL nhạy cảm. RF, LinearSVC, CNN, test-lock và evaluator vẫn chưa triển khai, không có kết quả thực. Cần cập nhật source package trên Kaggle trước khi chạy notebook mới.

## Pipeline gộp một notebook

Người dùng yêu cầu bỏ chờ xác nhận và thêm notebook gộp. Đã thêm `05_toan_bo_pipeline.ipynb` và baseline `full_pipeline.py`: kiểm file, audit global, RF/LinearSVC/CNN, validation threshold, đánh giá 12 ô và JSON tổng hợp. Notebook không dùng approval thủ công hoặc G3; chỉ cố định model/ngưỡng trong RAM trước test, không phải khóa bảo mật. Test synthetic không network: 23 test đạt. Chưa chạy kết hợp dữ liệu thật/Kaggle. URL-Phish local có 116.600 dòng, 40 URL parser không hỗ trợ, 1.383 dòng trùng URL chuẩn hóa; chỉ thống kê tổng hợp một nguồn. Notebook 05 loại và báo URL không hỗ trợ; stop khi nhãn sai/xung đột. Cần upload lại source package lên Kaggle.

## Biểu đồ và notebook thay thế

Theo yêu cầu, đã thêm các biểu đồ aggregate vào notebook 05; notebook 06 nhúng đầy đủ code phiên bản thư viện, notebook 07 tự triển khai CART/RF, linear hinge SVM và CNN bằng NumPy (bao gồm backprop). Bản 07 dùng sampling train/validation và CPU nên khác protocol hiệu năng bản thư viện. Ba notebook kiểm hash, domain split và không truy cập URL; chỉ vẽ sau test. Test offline gồm finite-difference gradient, padding, xếp hạng có ties, synthetic 2×2 và smoke-test biểu đồ. Chưa chạy A/B thật trên Kaggle.

## Bổ sung EDA train-only

Notebook 05/06/07 có EDA sau audit và trước train: phân bố nhãn, độ dài URL, quy mô nhóm domain và tỷ lệ HTTPS theo lớp; JSON và PNG chỉ chứa thống kê tổng hợp, không in URL/domain. Bản scratch mô tả toàn train trước sampling. Test synthetic kiểm EDA bất biến khi thay đổi validation/test, kiểm hình và thực thi ba notebook; chưa chạy cả hai dataset thật trên Kaggle. Audit vẫn đọc dữ liệu nguồn và kiểm lớp các partition.

## EDA nâng cao: tổng quan A/B và train-only

Đã bổ sung trên notebook 05/06/07: profile chất lượng toàn file gốc (bao gồm test tương lai, không dùng chọn model), overlap và xung đột nhãn, thiếu theo chỉ số cột; EDA train-only về đặc trưng lexical, Pearson và JS divergence theo bin. Báo cáo và đồ thị tổng quan lưu trước audit để vẫn dùng khi audit dừng. Test kiểm tổng hợp, hash, mâu thuẫn, không in URL và cô lập validation/test. Chưa chạy cả hai dataset thật hoặc xác minh trên Kaggle.
