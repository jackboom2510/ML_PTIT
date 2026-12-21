# TV3 — Sườn notebook Kaggle: RF, SVM và Char-CNN

**Phạm vi riêng theo yêu cầu:** hai bộ A = [PhiUSIIL (UCI)](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) và B = [URL-Phish v2 (Mendeley)](https://data.mendeley.com/datasets/65z9twcx3r/2). Đây là thay đổi phạm vi so với kế hoạch nhóm ba bộ, cần thống nhất với nhóm; không tuyên bố hoàn thành 3×3. Đây là **codebase sườn**, không có model, số liệu, dataset hay pipeline thực nghiệm hoàn chỉnh.

## Thành phần và mức hoàn thiện

| File | Nội dung | Trạng thái |
|---|---|---|
| `notebooks/00_kaggle_preflight.ipynb` | Bootstrap, cấu hình đường dẫn và kiểm tra môi trường | Có thể chạy sau khi gắn source dataset; chỉ preflight, không đọc dữ liệu |
| `notebooks/00b_uci_phiusiil.ipynb` | Nguồn A bằng `fetch_ucirepo(id=967)` | Tùy chọn, cần Internet Kaggle; chỉ tạo CSV dẫn xuất URL/nhãn, chưa audit |
| `notebooks/01_audit_split.ipynb` | Các bước audit, split theo domain toàn A/B | Hướng dẫn và lời gọi mẫu bị comment; **chưa thực hiện** |
| `notebooks/02_rf_svm.ipynb` | Hợp đồng RF/SVM | Chưa implement train/validation/lock |
| `notebooks/03_char_cnn.ipynb` | Hợp đồng CNN và padding | Chưa implement tokenizer/train/checkpoint |
| `notebooks/04_danh_gia_bao_cao.ipynb` | Gate, ma trận 2×2 và chỉ số | Chưa implement đánh giá/report |
| `configs/kaggle.example.json` | Mẫu cấu hình không chứa đường dẫn/nhãn khẳng định thật | Chỉnh trong cell notebook sau khi kiểm file; không có credential |
| `src/kaggle_tv3/setup.py` | Kiểm tra config/preflight offline, fingerprint config | Đã implement; không chứng minh quyền, đúng nhãn hay tính hợp lệ dataset |
| `src/kaggle_tv3/stages.py` | Hợp đồng các giai đoạn | Fail-closed với `NotImplementedError`, không được xem là pipeline chạy được |
| `scripts/package_kaggle.py` | Đóng gói source-only ZIP theo allowlist | Chạy thủ công trên máy; không upload hay gọi mạng |
| `tests/test_kaggle_skeleton.py` | Test offline bằng `unittest`/dữ liệu giả | Không tải, không train/đánh giá model |

## Input Kaggle do bạn cung cấp

Các notebook đã đặt `SOURCE_ROOT` là `/kaggle/input/datasets/j4cknguyn/phisingptit` và đường dẫn A/B trong `/kaggle/input/datasets/j4cknguyn/phsingdataset/`. Hãy Add Input cả hai dataset vào **mỗi notebook**, import lại phiên bản notebook mới từ repo, rồi chạy `00_kaggle_preflight.ipynb`. Preflight chỉ kiểm file/tên thư viện; chưa kiểm hash hay schema, và các trường tên cột/mapping vẫn để trống cho tới khi kiểm file thực. Không cần `00b_uci_phiusiil.ipynb` nếu file A đã mount đúng. Đường dẫn này do bạn cung cấp, chưa được kiểm trên Kaggle từ workspace.

## Chuẩn bị Kaggle — thao tác thủ công sau khi được duyệt

1. Nhóm/giảng viên duyệt phạm vi 2 bộ, protocol, cách dùng Kaggle và quyền xử lý dữ liệu trên dịch vụ bên thứ ba. Đọc license của từng phiên bản, kiểm URL/nhãn/cột thực tế và quyền upload, lưu giữ, chia sẻ; không mặc định bản mirror trên Kaggle đúng version hoặc license. Đảm bảo Kaggle Notebook và Dataset ở chế độ **Private**, kiểm tra ai có quyền truy cập; không bao giờ đưa secrets vào notebook, output hay repo.
2. Nhận file A và B hợp pháp, tự upload thành Kaggle Dataset riêng tư hoặc dùng dataset sẵn có **sau khi xác minh**. Tạo Notebook mới và dùng Add Input để gắn cả A và B. Đường dẫn do Kaggle cung cấp dưới `/kaggle/input/...`; file system input chỉ đọc. Không hard-code URL dataset hay dựa vào Kaggle mirror chưa kiểm.
3. Trên máy có bản repo hiện tại, chạy `python Phishing/du-an/thanh-vien/tv3-thai/scripts/package_kaggle.py`. Script ghi `~/tv3-kaggle-source.zip`, chỉ gồm sáu file Python và config ví dụ; không ghi đè archive có sẵn. Mở kiểm nội dung ZIP rồi upload thành **Kaggle Dataset riêng tư**, sau đó Add Input vào notebook. Đảm bảo sau khi upload có cây `src/kaggle_tv3/` và `configs/`; tùy giao diện Kaggle có thể cần giải nén ZIP trên máy trước khi upload các file. Cập nhật source dataset khi code thay đổi, gắn đúng version; Kaggle không tự đồng bộ repo.
4. Trong giao diện Kaggle import/upload lần lượt các notebook trong `notebooks/`. Mỗi notebook là một phiên riêng; gắn **ba inputs** (source, A, B) cho từng notebook, chỉnh `SOURCE_ROOT` trỏ tới thư mục chứa `src/` và `configs/` trong panel Input. Không thể import trực tiếp một notebook rồi mặc định có file Python trong repo.
5. Trong mỗi notebook, điền đường dẫn A/B, tên cột và ánh xạ nhãn vào `config` trong bộ nhớ. Mapping ví dụ là gợi ý từ metadata, cần đối chiếu file và tài liệu; nhãn nội bộ 1 = phishing, 0 = benign. Các giá trị config trong một notebook không tự tồn tại ở notebook khác: lặp lại cấu hình và đối chiếu fingerprint; về sau cần cơ chế versioned config/run manifest được review. `approval_confirmed=True` chỉ sau phê duyệt và không tự xác minh bất cứ điều gì.
6. Chạy notebook 00 trước, xác nhận preflight thấy các file và thư viện cần thiết. Preflight không cần Internet; notebook UCI 00b cần Internet khi fetch. GPU chỉ cần nếu sau này triển khai CNN và đã kiểm quota. Thiếu package thì xử lý bằng môi trường được duyệt; notebook 00b có ví dụ cài `ucimlrepo`, nhưng không tự động cài. Các version thử nghiệm và PSL snapshot chưa được xác nhận tương thích Kaggle.
7. **Chưa thể thực hiện audit/train/test** bằng sườn hiện tại. Sau khi lập trình và review `stages.py`, triển khai quản lý artifact riêng tư/manifest theo gate trước khi gọi. Trong Kaggle `/kaggle/working/` là vùng output có thể bị lưu/xuất khi commit phiên; chỉ giữ riêng tư theo quyền dữ liệu, xóa URL thô/log nhạy cảm trước khi lưu hoặc xuất bản. Trong sườn này chưa có cơ chế lưu/tải artifact giữa các notebook/session. Notebook mới không tự thừa hưởng `manifest`, checkpoint hoặc config của phiên trước.

Không yêu cầu Kaggle API token, `kaggle.json` hay thông tin đăng nhập trong repo. Các thao tác giao diện và quyền chưa được xác minh trong phiên này; người dùng cần tự thực hiện. Không dùng GitHub hoặc Kaggle công khai để lưu dataset, manifest nhạy cảm, model lớn hay secrets. Notebook phải **Clear All Outputs** trước khi chia sẻ/commit. Không bao giờ truy cập URL dữ liệu, DNS hoặc chạy HTML.

## Protocol và milestone thực hiện

- Split đề xuất train/validation/test theo registrable domain **toàn A/B**; offline PSL có version, chính sách URL lỗi/IP/label-conflict cần nhóm duyệt. Audit overlap, đảm bảo không giao group/URL giữa source train/validation và target test. Tách trước khi học bất kỳ thống kê nào; nếu thiếu hai lớp thì dừng và báo NA/gate.
- Tạo 6 model-source: RF, SVM, CNN × A/B; sau khóa đánh giá A→A, A→B, B→A, B→B cho từng model: tổng 12 ô (6 within, 6 cross), không gồm tuning. Đây là cross-dataset chứ không phải k-fold. Không chọn cấu hình hoặc threshold bằng target test.
- TODO trước dùng thực tế: adapter theo schema xác minh, audit/manifest, test không leakage, feature lexical, pipeline RF/SVM, tokenizer/padding-safe CNN, chọn model + threshold theo source validation, lock/tải artifact, evaluation 2×2, report aggregate. Chốt ngân sách và fallback threshold trước; so cùng test cohort, báo support và NA.
- Hướng dẫn trước đây [kế hoạch TV3](../../../docs/KE-HOACH-THANH-VIEN-3-THAI.md) và [protocol nhóm](../../../docs/PHAN-CONG-VA-MO-HINH.md) dùng ba nguồn; thảo luận với nhóm cách điều chỉnh báo cáo và protocol 2 nguồn này.

## Tự kiểm offline

```bash
python -m unittest discover -s Phishing/du-an/thanh-vien/tv3-thai/tests -v
```

Không tự tải file thật hoặc mở URL. Được phép chạy kiểm thử/training chỉ trên dữ liệu giả sau khi người dùng xác nhận; không xem đó là phê duyệt dữ liệu thật. Kiểm tra cú pháp notebook và gate; test không thay thế chạy Kaggle, kiểm schema dataset, audit domain hoặc kiểm tính đúng của mô hình. Trước khi upload repo/ZIP, kiểm staged diff và xóa output nhạy cảm.

## Dry-run tổng hợp đã được cho phép

`src/kaggle_tv3/synthetic_demo.py` chỉ sinh dữ liệu tổng hợp trong bộ nhớ dưới miền `.example`, không đọc dataset thật và không ghi kết quả thực nghiệm. Chạy RF, SVM và CNN PyTorch trên hai nguồn giả theo ma trận 2×2. Module này **không** thay thế pipeline thật, global PSL, kiểm quyền, test-lock hay review. Kết quả giả lập không dùng trong báo cáo.

```bash
PYTHONPATH=/tmp/tv3-deps:Phishing/du-an/thanh-vien/tv3-thai/src python -m kaggle_tv3.synthetic_demo --synthetic-only
PYTHONPATH=/tmp/tv3-deps python -m unittest discover -s Phishing/du-an/thanh-vien/tv3-thai/tests -v
```

`/tmp/tv3-deps` là cài đặt tạm trong phiên này, không nằm trong repo và không đảm bảo còn ở máy/phiên khác. Xem `configs/requirements-dryrun.lock.txt` là snapshot phiên bản của môi trường thử Linux/Python 3.11, không xác nhận tương thích Kaggle, chưa pin hash và không phải lockfile production. Trên Kaggle dùng môi trường được phê duyệt, kiểm phiên bản trước khi chạy.


### Bộ xử lý domain đang đề xuất

`src/kaggle_tv3/url_groups.py` tách URL không truy cập mạng, dùng `tldextract==5.3.0` với snapshot PSL đi kèm thư viện, không fetch và bật private suffix. Hàm phân nhóm và kiểm overlap mới chỉ là tiện ích đề xuất: không tự sinh manifest, không nối vào `stages.py`, không có chính sách đã duyệt cho các URL bị loại. Phân nhóm dựa hash nhắm 70/15/15 theo group, **không bảo đảm tỷ lệ theo dòng, hai lớp, độc lập campaign hay kiểm xung đột nhãn**. Cần xác minh tệp, chốt protocol và bổ sung test trước khi dùng trên dữ liệu thật.

```bash
PYTHONPATH=/tmp/tv3-phase0 python -m unittest Phishing/du-an/thanh-vien/tv3-thai/tests/test_url_groups.py -v
```

Phụ thuộc cài trong `/tmp/tv3-phase0` ở phiên này chỉ là tạm thời. Khi không có `tldextract`, test tương ứng báo skipped; đó **không phải** xác nhận pass.

## Lấy A qua ucimlrepo thay cho LFS

Chạy `00b_uci_phiusiil.ipynb` trên Kaggle sau khi cài/kiểm tra `ucimlrepo==0.0.7`, bật Internet và gắn source dataset phiên bản mới. File dẫn xuất chỉ có `URL`, `label_raw`; cấu hình A trong preflight: `url_column="URL"`, `label_column="label_raw"`, `label_map={"0": 1, "1": 0}`. Nguồn B vẫn cần gắn CSV làm Kaggle Input. Kiểm tra quyền và không in URL hoặc xuất công khai. Chi tiết về `/kaggle/working` khác session và cách dùng private input nằm trong notebook 00b.

Trong sandbox agent này đã thử `fetch_ucirepo(id=967)` nhưng nhận `ConnectionError` do không kết nối được máy chủ UCI; chưa có file PhiUSIIL, chưa xác minh schema thực hay chạy Kaggle. Module này chưa nối thành pipeline audit/train/test và `approval.yaml` chưa được code enforce.
