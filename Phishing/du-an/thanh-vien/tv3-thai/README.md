# TV3 — Sườn notebook Kaggle: RF, SVM và Char-CNN

**Phạm vi riêng theo yêu cầu:** hai bộ A = [PhiUSIIL (UCI)](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) và B = [URL-Phish v2 (Mendeley)](https://data.mendeley.com/datasets/65z9twcx3r/2). Đây là thay đổi phạm vi so với kế hoạch nhóm ba bộ, cần thống nhất với nhóm; không tuyên bố hoàn thành 3×3. Đã bổ sung baseline một notebook 05; chưa chạy kiểm chứng trên Kaggle, chưa có số liệu thực. Các notebook 02–04 cũ vẫn là sườn.

## Thành phần và mức hoàn thiện

| File | Nội dung | Trạng thái |
|---|---|---|
| `notebooks/00_kaggle_preflight.ipynb` | Bootstrap, cấu hình đường dẫn và kiểm tra môi trường | Có thể chạy sau khi gắn source dataset; chỉ preflight, không đọc dữ liệu |
| `notebooks/00b_uci_phiusiil.ipynb` | Nguồn A bằng `fetch_ucirepo(id=967)` | Tùy chọn, cần Internet Kaggle; chỉ tạo CSV dẫn xuất URL/nhãn, chưa audit |
| `notebooks/01_audit_split.ipynb` | Audit, split theo domain toàn A/B | Đã triển khai bước đầu; mặc định chưa chạy; chưa xác minh dữ liệu Kaggle |
| `notebooks/02_rf_svm.ipynb` | Hợp đồng RF/SVM | Chưa implement train/validation/lock |
| `notebooks/03_char_cnn.ipynb` | Hợp đồng CNN và padding | Chưa implement tokenizer/train/checkpoint |
| `notebooks/04_danh_gia_bao_cao.ipynb` | Gate, ma trận 2×2 và chỉ số | Chưa implement đánh giá/report |
| `notebooks/05_toan_bo_pipeline.ipynb` | Audit → split → RF/LinearSVC/CNN → validation → 12 ô test → JSON | Baseline một phiên, đã test synthetic; chưa chạy Kaggle |
| `notebooks/06_pipeline_code_trong_notebook.ipynb` | Mã pipeline nhúng trong notebook, dùng sklearn/PyTorch | Không cần source package; đã test dữ liệu giả |
| `notebooks/07_pipeline_from_scratch_numpy.ipynb` | RF/SVM/CNN tự viết bằng NumPy | CPU, giới hạn mẫu train/validation; không tương đương sklearn/PyTorch |
| `configs/kaggle.example.json` | Mẫu cấu hình không chứa đường dẫn/nhãn khẳng định thật | Chỉnh trong cell notebook sau khi kiểm file; không có credential |
| `src/kaggle_tv3/setup.py` | Kiểm tra config/preflight offline, fingerprint config | Đã implement; không chứng minh quyền, đúng nhãn hay tính hợp lệ dataset |
| `src/kaggle_tv3/stages.py` | Các giai đoạn audit và hợp đồng train/evaluate | Audit bước đầu; train/evaluate vẫn `NotImplementedError` |
| `scripts/package_kaggle.py` | Đóng gói source-only ZIP theo allowlist | Chạy thủ công trên máy; không upload hay gọi mạng |
| `tests/test_kaggle_skeleton.py` | Test offline bằng `unittest`/dữ liệu giả | Không tải, không train/đánh giá model |

## Input Kaggle do bạn cung cấp

Các notebook đã đặt `SOURCE_ROOT` là `/kaggle/input/datasets/j4cknguyn/phisingptit` và đường dẫn A/B trong `/kaggle/input/datasets/j4cknguyn/phsingdataset/`. Hãy Add Input cả hai dataset vào **mỗi notebook**, import lại phiên bản notebook mới từ repo, rồi chạy `00_kaggle_preflight.ipynb`. Preflight chỉ kiểm file/tên thư viện; chưa kiểm hash hay schema, và các trường tên cột/mapping vẫn để trống cho tới khi kiểm file thực. Không cần `00b_uci_phiusiil.ipynb` nếu file A đã mount đúng. Đường dẫn này do bạn cung cấp, chưa được kiểm trên Kaggle từ workspace.

## Chuẩn bị Kaggle — thao tác thủ công sau khi được duyệt

1. Nhóm/giảng viên duyệt phạm vi 2 bộ, protocol, cách dùng Kaggle và quyền xử lý dữ liệu trên dịch vụ bên thứ ba. Đọc license của từng phiên bản, kiểm URL/nhãn/cột thực tế và quyền upload, lưu giữ, chia sẻ; không mặc định bản mirror trên Kaggle đúng version hoặc license. Đảm bảo Kaggle Notebook và Dataset ở chế độ **Private**, kiểm tra ai có quyền truy cập; không bao giờ đưa secrets vào notebook, output hay repo.
2. Nhận file A và B hợp pháp, tự upload thành Kaggle Dataset riêng tư hoặc dùng dataset sẵn có **sau khi xác minh**. Tạo Notebook mới và dùng Add Input để gắn cả A và B. Đường dẫn do Kaggle cung cấp dưới `/kaggle/input/...`; file system input chỉ đọc. Không hard-code URL dataset hay dựa vào Kaggle mirror chưa kiểm.
3. Trên máy có bản repo hiện tại, chạy `python Phishing/du-an/thanh-vien/tv3-thai/scripts/package_kaggle.py`. Script ghi `~/tv3-kaggle-source.zip`, chỉ gồm mười hai file Python và config ví dụ; không ghi đè archive có sẵn. Mở kiểm nội dung ZIP rồi upload thành **Kaggle Dataset riêng tư**, sau đó Add Input vào notebook. Đảm bảo sau khi upload có cây `src/kaggle_tv3/` và `configs/`; tùy giao diện Kaggle có thể cần giải nén ZIP trên máy trước khi upload các file. Cập nhật source dataset khi code thay đổi, gắn đúng version; Kaggle không tự đồng bộ repo.
4. Trong giao diện Kaggle import/upload lần lượt các notebook trong `notebooks/`. Mỗi notebook là một phiên riêng; gắn **ba inputs** (source, A, B) cho từng notebook, chỉnh `SOURCE_ROOT` trỏ tới thư mục chứa `src/` và `configs/` trong panel Input. Không thể import trực tiếp một notebook rồi mặc định có file Python trong repo.
5. Trong mỗi notebook, điền đường dẫn A/B, tên cột và ánh xạ nhãn vào `config` trong bộ nhớ. Mapping ví dụ là gợi ý từ metadata, cần đối chiếu file và tài liệu; nhãn nội bộ 1 = phishing, 0 = benign. Các giá trị config trong một notebook không tự tồn tại ở notebook khác: lặp lại cấu hình và đối chiếu fingerprint; về sau cần cơ chế versioned config/run manifest được review. `approval_confirmed=True` chỉ sau phê duyệt và không tự xác minh bất cứ điều gì.
6. Chạy notebook 00 trước, xác nhận preflight thấy các file và thư viện cần thiết. Preflight không cần Internet; notebook UCI 00b cần Internet khi fetch. GPU chỉ cần nếu sau này triển khai CNN và đã kiểm quota. Thiếu package thì xử lý bằng môi trường được duyệt; notebook 00b có ví dụ cài `ucimlrepo`, nhưng không tự động cài. Các version thử nghiệm và PSL snapshot chưa được xác nhận tương thích Kaggle.
7. **Notebook 05 là luồng baseline gộp mới; các notebook 02–04 cũ vẫn chưa train/test.** Cần tiếp tục lập trình và review các stage train/evaluate, quản lý artifact riêng tư/manifest theo gate trước khi gọi. Trong Kaggle `/kaggle/working/` là vùng output có thể bị lưu/xuất khi commit phiên; chỉ giữ riêng tư theo quyền dữ liệu, xóa URL thô/log nhạy cảm trước khi lưu hoặc xuất bản. Trong sườn này chưa có cơ chế lưu/tải artifact giữa các notebook/session. Notebook mới không tự thừa hưởng `manifest`, checkpoint hoặc config của phiên trước.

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

`src/kaggle_tv3/url_groups.py` tách URL không truy cập mạng, dùng `tldextract==5.3.0` với snapshot PSL đi kèm thư viện, không fetch và bật private suffix. Audit đã dùng parser này để lập manifest trong bộ nhớ và kiểm overlap; notebook 05 loại các URL không hỗ trợ, đếm theo nguồn, và dừng nếu có mâu thuẫn nhãn. Phân nhóm dựa hash nhắm 70/15/15 theo group, **không bảo đảm tỷ lệ theo dòng, hai lớp, độc lập campaign hay kiểm xung đột nhãn**. Cần xác minh tệp, chốt protocol và bổ sung test trước khi dùng trên dữ liệu thật.

```bash
PYTHONPATH=/tmp/tv3-phase0 python -m unittest Phishing/du-an/thanh-vien/tv3-thai/tests/test_url_groups.py -v
```

Phụ thuộc cài trong `/tmp/tv3-phase0` ở phiên này chỉ là tạm thời. Khi không có `tldextract`, test tương ứng báo skipped; đó **không phải** xác nhận pass.

## Lấy A qua ucimlrepo thay cho LFS

Chạy `00b_uci_phiusiil.ipynb` trên Kaggle sau khi cài/kiểm tra `ucimlrepo==0.0.7`, bật Internet và gắn source dataset phiên bản mới. File dẫn xuất chỉ có `URL`, `label_raw`; cấu hình A trong preflight: `url_column="URL"`, `label_column="label_raw"`, `label_map={"0": 1, "1": 0}`. Nguồn B vẫn cần gắn CSV làm Kaggle Input. Kiểm tra quyền và không in URL hoặc xuất công khai. Chi tiết về `/kaggle/working` khác session và cách dùng private input nằm trong notebook 00b.

Trong sandbox agent này đã thử `fetch_ucirepo(id=967)` nhưng nhận `ConnectionError` do không kết nối được máy chủ UCI; chưa có file PhiUSIIL, chưa xác minh schema thực hay chạy Kaggle. Module UCI là tùy chọn và `approval.yaml` chưa được code enforce.

## Cập nhật G0/G1/G2 và audit

Người dùng đã xác nhận G0/G1/G2 và sau đó yêu cầu bỏ qua các bước xác nhận thủ công. Notebook 05 chạy liên tục không đợi G3; không nên coi cấu hình thủ công là hàng rào bảo mật. Bằng chứng chấp thuận không thay thế việc xác minh hash, schema, quyền bên thứ ba và thực hiện audit. `approval.yaml` chỉ ghi nhận thủ công và chưa phải cơ chế khóa bảo mật.

Đã triển khai bước đầu audit/split tại `src/kaggle_tv3/data_audit.py` và notebook 01; yêu cầu `tldextract==5.3.0` để dùng PSL snapshot offline. Sau khi đóng gói và upload lại source package private, chạy notebook 01, gắn cả hai Input và chọn `RUN_AUDIT=True`. Chỉ in kết quả tổng hợp; manifest chứa URL thô trong bộ nhớ, không chia sẻ. Dừng khi hash/schema sai, URL không hợp lệ, nhãn mâu thuẫn hoặc partition thiếu lớp; chưa áp dụng chính sách tự động loại. Không có manifest lưu giữa các notebook.

Các stage trong `stages.py` và notebook 02–04 vẫn là stub, nhưng notebook 05 gọi baseline riêng trong `full_pipeline.py`. Chưa chạy toàn bộ dữ liệu thực hoặc xác minh Kaggle, chưa có kết quả thực. Không coi audit là đã hoàn thành chỉ vì có code.

## Notebook 05 — pipeline một phiên

1. Đóng gói **lại** source bằng `scripts/package_kaggle.py` (nếu ZIP cũ tồn tại hãy kiểm tra và di chuyển nó), upload version mới lên Kaggle Dataset private `phisingptit`. Source phải có `data_audit.py` và `full_pipeline.py`. Import notebook `05_toan_bo_pipeline.ipynb` mới lên Kaggle, Add Input cả source và `phsingdataset`.
2. Đảm bảo `numpy`, `scikit-learn`, `torch` và `tldextract==5.3.0` có sẵn. Bật GPU nếu cần; cài tldextract qua Internet nếu môi trường cho phép. Chạy cell từ trên xuống; không cần nút xác nhận thủ công.
3. Audit kiểm SHA-256 của hai file so với pointer trong repo và schema; loại các URL parser không hỗ trợ, thống kê số loại theo nguồn và dừng nếu nhãn sai/mâu thuẫn hoặc partition thiếu lớp. Các bản trùng được giữ và đếm; group theo PSL offline toàn A/B. Tỷ lệ phân chia theo dòng có thể lệch đáng kể.
4. RF/LinearSVC/Char-CNN train nguồn A và B, validation chọn ngưỡng theo FPR 1% nếu đủ mẫu, ngược lại có fallback. Sau khi sáu model và ngưỡng cố định trong bộ nhớ mới tính 12 ô test. Lưu JSON tổng hợp vào `/kaggle/working`, không lưu model hoặc manifest. Giữ notebook/output private; không in hoặc truy cập URL.

Đây là baseline một seed, không phải tái lập paper, không có lưu/khôi phục model, khóa test độc lập hay bảo đảm tài nguyên/thời gian. Chưa thực thi toàn pipeline trên Kaggle; chỉ kiểm offline synthetic 23 test. Với URL-Phish local đã kiểm tổng hợp 116.600 dòng, parser không hỗ trợ 40 dòng và phát hiện 1.383 dòng URL chuẩn hóa trùng; chưa audit kết hợp A/B.

## Ba phiên bản notebook và biểu đồ

- **05** dùng source package private, đã thêm biểu đồ phân bố lớp, heatmap F1/AP/FPR, confusion matrix theo từng chiều A/B. Cần upload source package mới nếu đang dùng bản cũ.
- **06** nhúng toàn bộ code dự án trong các cell, không cần Add Input source package; vẫn cần `numpy`, `scikit-learn`, `torch`, `matplotlib`, `tldextract==5.3.0` và dataset private. Đây là bản thư viện, không phải from scratch.
- **07** tự cài đặt CART/Random Forest, linear hinge-loss SVM và character CNN/backprop bằng NumPy; cần `numpy`, `matplotlib`, `tldextract==5.3.0`, **không cần sklearn/PyTorch** cho mô hình. Mặc định mỗi nguồn chỉ lấy tối đa 12.000 train, 6.000 validation theo stratified sampling và seed, test toàn bộ. Chạy CPU có thể rất chậm; kiến trúc, solver, ngân sách và mẫu khác bản 05/06 nên không coi kết quả là so sánh công bằng trực tiếp. Đồ thị bổ sung CNN train loss.

Các phiên bản dùng cùng cách kiểm hash, nhãn, PSL và domain split; dừng khi hash/schema sai hoặc nhãn mâu thuẫn. Biểu đồ chỉ tạo sau test và **không dùng để tuning**, output lưu trong `/kaggle/working/tv3-plots-*`; JSON chứa đường dẫn ảnh. Notebook và output phải riêng tư, không chứa URL thô. Mã trong notebook 06/07 là snapshot, phải cập nhật lại khi module nguồn đổi. Chưa chạy hai dataset thực trên Kaggle; test offline dùng dữ liệu giả, không khẳng định thời gian chạy hoặc kết quả thực.

## EDA cho notebook 05 / 06 / 07

Ngay sau audit và trước train, mỗi notebook tính thống kê tổng hợp **chỉ trên dòng train hợp lệ**: số dòng/lớp, URL trùng chuẩn hóa, số nhóm domain, phân vị độ dài URL và tỷ lệ HTTPS theo lớp. Bốn biểu đồ mới thể hiện nhãn train, phân bố độ dài theo lớp, kích thước nhóm domain và tỷ lệ HTTPS. Với notebook 07, EDA dùng toàn bộ train trước khi lấy mẫu; kết quả không phản ánh chính xác tập con train mô hình.

Các PNG EDA và biểu đồ kết quả nằm trong cùng thư mục riêng `/kaggle/working/tv3-plots-*`; JSON tổng hợp chứa `eda` và `eda_plot_files`. Không in hoặc lưu URL/tên domain thô; thông tin tổng hợp của nhóm nhỏ vẫn có thể nhạy cảm, cần giữ notebook và output private. Bước audit trước đó vẫn đọc cả A/B và thống kê lớp theo partition nhằm kiểm tra split; EDA chỉ truy cập giá trị của train và không dùng validation/test để chọn mô hình. Chưa chạy cả hai nguồn trên Kaggle.

## EDA nâng cao và tổng quan hai dataset

Notebook 05/06/07 hiện có hai tầng phân tích:

1. **Tổng quan chất lượng toàn bộ CSV trước audit** (có cả dòng sau này thuộc test): kiểm SHA-256, đếm dòng/cột, cột URL và nhãn theo chỉ số 1-based, nhãn đã ánh xạ/chưa ánh xạ, thiếu theo cột, dòng sai số trường, lý do URL không hỗ trợ, URL trùng, xung đột nhãn, số domain đa nhãn và overlap URL/domain A/B. Có bốn biểu đồ về nhãn, chất lượng, overlap và cột thiếu. Các tên cột/ví dụ thô không được in. JSON và PNG tổng quan được lưu trước audit, để vẫn xem được khi audit phát hiện lỗi và dừng.
2. **EDA đặc trưng train-only**: so sánh theo nguồn/lớp độ dài URL/host/path/query, tỷ lệ ký tự số/đặc biệt, entropy và số dấu chấm; tỷ lệ HTTPS/query/digit/hyphen/percent/non-ASCII; Pearson và Jensen–Shannon divergence theo bin cố định cho A/B. Ba biểu đồ bổ sung cho chỉ báo URL, tương quan và độ dịch chuyển. Không đọc validation/test cho các đặc trưng này.

Định nghĩa missing là ô rỗng hoặc NA/N/A/null/none/nan không phân biệt hoa thường; cần đối chiếu ngữ nghĩa thực tế. Overlap chỉ tính URL parse được bằng PSL offline, giữ duplicate trong thống kê đặc trưng. Pearson là mô tả, không chứng minh nhân quả; JS là divergence theo bin, không phải kiểm định. Toàn bộ bước tổng quan đầu vào gồm test chỉ để kiểm chất lượng: **không dùng nó để chọn model, feature, ngưỡng hay thay đổi split**. Scratch EDA vẫn mô tả toàn train trước sampling. Báo cáo/biểu đồ tổng hợp của nhóm nhỏ vẫn có thể nhạy cảm; giữ notebook/output private. Chưa chạy hai file thật trên Kaggle.

## Thí nghiệm character và bảng so sánh 2×2

Từ kết quả đã quan sát, các thí nghiệm sau là **thăm dò**, không phải đánh giá xác nhận trên test độc lập. Sau khi chọn thiết kế cần một cohort test mới, độc lập và tách theo domain/campaign phù hợp để xác nhận. Không khẳng định các biểu diễn mới cải thiện kết quả. Nguồn cảm hứng: [XAI Phishing notebook](https://anonymous.4open.science/r/Deviation-in-Feature-Contribution-7760/Code/XAI_Phishing.ipynb) dùng bảng đặc trưng được trích xuất trước, gồm đếm ký tự theo URL/domain/directory/file/query; notebook này không định nghĩa cách trích xuất n-gram. Các biểu diễn dưới đây chỉ lấy cảm hứng, **không tái lập** thí nghiệm XAI, và không dùng DNS/WHOIS/HTML hay feature ngoài URL.

- **05 và 06** giữ ba baseline cũ. Thêm RF và LinearSVC với đặc trưng cố định theo URL đầy đủ, host, directory, file, query: độ dài, đếm/tỷ lệ số và chữ, số nguyên âm tiếng Anh, entropy, đếm dấu; thêm HTTPS, số đoạn query, cờ non-ASCII. Path chia tại dấu `/` cuối, không URL-decode. Thêm LinearSVC với **binary character 1–2 gram** và với **TF-IDF character 3–5 gram** riêng; phân biệt hoa/thường, chỉ dùng tối đa 256 ký tự đầu, `min_df=2`, tối đa lần lượt 8.192 và 40.000 feature. Vocabulary, IDF và scaler chỉ fit trên source train; không in hoặc lưu vocabulary/model. Mặc định RF 150 cây; SVM chưa tối ưu hyperparameter. Tất cả model và ngưỡng được fit/chọn trước mọi kết quả test.
- **07** giữ các baseline NumPy, thêm ScratchRF và ScratchSVM với cùng đặc trưng theo thành phần và với tần suất từng ký tự ASCII in được (95 chiều + một bucket khác, chia cho độ dài). Không cần sklearn/PyTorch cho mô hình; pandas dùng cho bảng. Cùng seed, giới hạn và quy tắc lấy mẫu với scratch baseline. Mô hình, solver và ngân sách khác 05/06 nên không so sánh trực tiếp như phép thử ngang bằng.
- Mỗi notebook xuất **28 ô**: 12 baseline và 16 character (4 model × 2 source × 2 target). Ba CSV trong thư mục private `/kaggle/working/tv3-plots-*`: `metrics_comparison_detail.csv` (support, TN/FP/FN/TP, prevalence, accuracy, precision, recall, F1, FPR, FNR, balanced accuracy, AP, ROC-AUC, ngưỡng), `metrics_f1_2x2.csv`, `metrics_transfer_gap.csv`. JSON cũng lưu lựa chọn validation, tham số và kết quả tổng hợp. AP cần được đọc cùng prevalence; ngưỡng SVM và RF không cùng thang. Ngưỡng FPR nguồn không đảm bảo FPR đích.
- N-gram và random forest có thể tốn đáng kể RAM/CPU; giới hạn `CharacterOptions` chỉ được thay đổi trước đánh giá, không đảm bảo vừa tài nguyên Kaggle. Nếu từ vựng rỗng hoặc thiếu hai lớp, pipeline dừng thay vì âm thầm bỏ qua. Không lưu/in URL, domain, từ vựng hay điểm từng dòng. Notebook 05 cần **đóng gói và upload source version mới** (bao gồm các module `character_*`, `scratch_characters.py`, `comparison_tables.py`); 06/07 đã nhúng snapshot. Cần `pandas` cho bảng ở cả ba notebook. Giữ notebook, ảnh, JSON và CSV private.

Mã được kiểm thử offline trên dữ liệu tổng hợp; chưa chạy các biến thể mới với hai dataset thực hoặc trên Kaggle. Một seed, sampling, cohort, thời gian chạy và khác biệt nhãn/nguồn giới hạn khả năng tổng quát hóa.

## Notebook 08 — URL NLP, trùng lặp và cross-validation theo domain

`notebooks/08_nlp_cross_dataset_cv.ipynb` là thí nghiệm **độc lập, tự chứa code**, không thay 05/06/07. Cần `numpy`, `pandas`, `matplotlib`, `scikit-learn`, `tldextract==5.3.0` và hai input Kaggle private. URL là văn bản đầu vào duy nhất; không truy cập mạng, HTML, DNS hay WHOIS. Các đường dẫn và hash input giống 05–07.

### Khác biệt với tài liệu tham khảo

[XAI_Phishing.ipynb](https://anonymous.4open.science/r/Deviation-in-Feature-Contribution-7760/Code/XAI_Phishing.ipynb) so sánh **full/common/unique các cột tabular được ánh xạ thủ công**, đánh giá từng nguồn và mô hình gộp A+B. Notebook [`tarining_testing_separation.ipynb`](https://anonymous.4open.science/r/Deviation-in-Feature-Contribution-7760/Code/tarining_testing_separation.ipynb) chia từng dataset theo dòng bằng `train_test_split`, sau đó áp dụng SMOTE/undersampling cho một tập train. Quy trình dưới đây lấy cảm hứng từ so sánh đó, **không phải bản tái lập**, không dùng SMOTE cho URL hay cân bằng lại test.

1. Audit, gán nhãn và chia global 70/15/15 theo registrable domain như baseline. Dữ liệu test được giữ ngoài CV; trùng URL/nhóm được giữ trong cùng một partition. Tỷ lệ theo dòng không bảo đảm 70/15/15. Có thống kê audit bao gồm test, nhưng không dùng chúng chọn biểu diễn/mô hình.
2. Chạy **GroupKFold mặc định 3 fold, chỉ trên train**, cùng một nhóm A/B ở cùng một fold. Mỗi fold học lại từ vựng A và B từ fold-train; trong từng nguồn lấy tối đa 10.000 character 3–5 gram phổ biến (phân biệt hoa/thường, `min_df=2`, tối đa 256 ký tự đầu URL). Full là vocabulary nguồn; common là giao, A/B-unique là hiệu giữa **các vocabulary đã lọc/top-K**, không phải tất cả n-gram có thể có hoặc độc quyền thực sự của cả vũ trụ dữ liệu. IDF và SVM fit trên tập train nguồn; mô hình gộp chỉ dùng common, fit trên train A+B không cân bằng. Các tập `feature_sets_train` có chứa token nhạy cảm nên chỉ ở RAM, không in/lưu.
3. Phân loại A, B trên full/common/unique và A+B trên common; đánh giá mỗi mô hình ở A và B (14 ô/fold). CV giữ ngưỡng quyết định SVM **0 cố định**, không dùng nhãn fold-heldout chọn threshold. Bảng mean/std là trung bình theo fold, không phải khoảng tin cậy; số fold khả dụng của từng metric được ghi kèm. GroupKFold không stratify lớp hay nguồn; trường hợp thiếu lớp hoặc vocabulary rỗng ghi NA, còn thiếu hẳn source train thì dừng kèm lỗi. Thiếu group có thể cần giảm số fold *trước* chạy, không điều chỉnh dựa theo test.
4. Fit lại cùng đặc trưng trên toàn train và chọn ngưỡng từ validation nguồn A/B; pooled dùng A+B validation. Ngưỡng có fallback 0 nếu thiếu nhóm âm. Sau khi cố định mới tính 14 ô test. CV và test có thể dùng ngưỡng khác, không so sánh metric ngưỡng như cùng operating point. Bảng còn báo prevalence, FPR, AP, AUC, tỷ lệ URL có n-gram active và số n-gram active trung bình. Hệ số tuyệt đối trung bình chỉ là mô tả, không phải SHAP hay causal importance.
5. Định nghĩa common và unique **dùng văn bản train không nhãn của cả hai nguồn**, vì vậy đây là thí nghiệm *unsupervised target-domain adaptation/transductive* cho các hướng chuyển nguồn. Không có target validation/test hay nhãn target tham gia dựng vocabulary hoặc fit mô hình nguồn. Full source là đối chứng vocabulary source-only. Mô hình pooled dùng cả nhãn train A và B nên không phải zero-shot cross-domain.
6. Sau test, trích xuất hai tập dòng trùng: chung hai nguồn theo canonical URL và lặp trong từng nguồn; một dòng có thể có ở cả hai. Canonical hóa chỉ lowercase scheme/host, bỏ default port và fragment, giữ path/query; không fuzzy match hay percent-decode. Audit dừng khi cùng canonical URL có nhãn xung đột. Không xóa bản trùng khỏi train/test hoặc coi hai tập trùng là test mới.

**Dữ liệu nhạy cảm:** notebook tự xuất `SENSITIVE_cross_source_duplicate_rows.csv` và `SENSITIVE_within_source_duplicate_rows.csv` trong thư mục `/kaggle/working/tv3-nlp-*` (0700, file 0600). Hai file chứa URL thô, có thể chứa credential/secret; không mở URL, publish output hoặc đưa vào Git. Xóa an toàn khi không cần. Chúng chỉ để audit, bao gồm cả test và không được dùng để điều chỉnh mô hình. Báo cáo `nlp_cv_folds.csv`, `nlp_cv_summary.csv`, `nlp_cv_feature_counts.csv`, `nlp_test_2x2_plus_pooled.csv`, `nlp_final_training_features.csv`, `nlp_protocol_summary.json` chỉ chứa thống kê tổng hợp; vẫn giữ private. Notebook cũng lưu ba hình tổng hợp về số lượng n-gram, F1 CV và độ phủ n-gram test. Model/vocabulary/score từng URL không được ghi.

Các thiết lập cố định là exploratory vì các test này đã từng được xem; cần cohort test mới độc lập để xác nhận. Chưa chạy Kaggle hoặc hai nguồn thực cho notebook 08. Character n-gram có thể tốn nhiều RAM/CPU, `max_features` không giới hạn kích thước từ vựng trung gian; `min_df` có thể làm một nhánh rỗng. Không hứa cải thiện hoặc so sánh trực tiếp con số với bài XAI.

## Chẩn đoán kết quả cross-dataset thực

Xem [báo cáo chẩn đoán](ghi-chu/BAO-CAO-CHAN-DOAN-CHEO-DATASET.md), [JSON chỉ chứa thống kê tổng hợp](ghi-chu/KET-QUA-CHAN-DOAN-CHEO-DATASET.json) và script tái chạy `scripts/diagnose_cross_domain.py`. Đã chạy trực tiếp hai dataset trong workspace, kiểm hash, audit và chia nhóm: baseline, bốn biến thể character và group CV của notebook 08. CNN được giới hạn 1 epoch trên CPU nên không phải tái lập đầy đủ notebook Kaggle. Báo cáo và ba JSON kết quả tổng hợp của lần chạy này được công khai theo lựa chọn của người dùng; không xuất URL trùng trong lần chẩn đoán này. Dữ liệu thô và output chứa URL vẫn phải giữ riêng tư. Dấu `/` và HTTPS cho thấy shortcut theo nguồn; đối chứng dấu `/` chỉ là kiểm tra độ nhạy cú pháp, không xác nhận biến đổi bảo toàn nhãn. Test đã được quan sát, nên kết quả mang tính thăm dò và cần cohort độc lập để xác nhận. Không lưu URL hay điểm từng dòng trong báo cáo.

## Ablation validation phát triển

Xem [protocol](ghi-chu/PROTOCOL-ABLATION-VALIDATION.md), [báo cáo](ghi-chu/BAO-CAO-ABLATION-VALIDATION.md) và [JSON tổng hợp](ghi-chu/KET-QUA-ABLATION-VALIDATION.json). Lần chạy mới chỉ train và đánh giá validation V0–V2 (12 model, 24 ô); **V3 bị chặn** vì collision root-normalized khác nhãn trên train/validation. Không đọc nhãn/đánh giá test trong runner này, nhưng audit vẫn đọc URL test để phân nhóm và collision. Test A/B cũ đã xem nên mọi kết quả đều thăm dò, không thay cohort xác nhận mới. Người dùng đã đồng ý công khai các aggregate và ảnh này; suppression nhóm nhỏ không đảm bảo ẩn danh và không thay thế việc rà soát trước khi chia sẻ output khác.

Runner `scripts/run_ablation_validation.py` xác minh hash A/B, không ghi model, không ghi đè output; `scripts/plot_ablation_validation.py` chỉ đọc JSON tổng hợp. Muốn tái chạy cần tự cung cấp các file A/B đã phê duyệt và dependencies tương thích; các thư mục `/tmp` là tạm, không bảo đảm tồn tại. Không mở URL hay đưa dữ liệu thô vào Git.

## Thí nghiệm thành phần bổ sung

Xem [protocol](ghi-chu/PROTOCOL-THUC-NGHIEM-THANH-PHAN-VALIDATION.md), [so sánh và kết quả](ghi-chu/BAO-CAO-THUC-NGHIEM-THANH-PHAN-VALIDATION.md) và [JSON tổng hợp](ghi-chu/KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json): V0/V2 tái chạy và ba biến thể hostname cộng scheme, path hoặc query. Đã fit 20 mô hình, đánh giá 40 ô validation, bootstrap ghép cặp theo domain; không đánh giá lại test. Báo cáo bổ sung cơ sở lý thuyết và EDA chi tiết từ aggregate train/validation đã lưu; script `scripts/build_eda_component_summary.py` tái tạo bảng dữ liệu và hình EDA mà không đọc CSV thô. V3 vẫn bị chặn bởi xung đột nhãn root-normalized. Các kết quả là thăm dò, không đảm bảo triển khai hay xác nhận độc lập. Aggregate mới cần rà soát và phê duyệt riêng trước công khai; suppression không bảo đảm ẩn danh.
