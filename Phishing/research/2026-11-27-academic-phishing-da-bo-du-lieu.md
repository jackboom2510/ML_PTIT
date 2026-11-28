# Nghiên cứu sâu: tổng quát hóa phát hiện website lừa đảo trên nhiều bộ dữ liệu

**Ngày nghiên cứu:** 27/11/2026 (theo ngày phiên làm việc). **Loại:** tổng quan học thuật và nghiên cứu thiết kế thực nghiệm; có đối chiếu với HAR. **Trạng thái:** đề xuất chưa được nhóm phê duyệt, không phải kết quả huấn luyện hoặc đánh giá thực tế.

**Phạm vi:** Nhóm ba người, tối thiểu hai bộ dữ liệu; ưu tiên ML trong học phần, có thể bổ sung phương pháp mới/học sâu; phân tích lỗi và tính khả thi CPU/Kaggle. Mục tiêu nghiên cứu mô hình học trên một nguồn và đánh giá nguồn khác, không chỉ huấn luyện riêng trên nhiều bộ. Đề xuất URL-only là giả định kỹ thuật nhằm có feature chung và tránh truy cập trang độc hại; không mặc định là lựa chọn cuối cùng. So sánh với phương án HAR đã nghiên cứu.

**Phương pháp và giới hạn:** Đọc tài liệu người dùng cung cấp, tìm các tổng quan, paper gốc, trang phát hành và code liên quan; đối chiếu provenance, feature, split và khả năng áp dụng. Đây là khảo sát có chọn lọc, không phải systematic review; nguồn và trạng thái xác minh được ghi ở các mục dưới. Không có công cụ sub-agent; tìm kiếm trực tiếp. Chưa tải dữ liệu phishing, truy cập website độc hại, huấn luyện mô hình hay đo thời gian/chi phí.

## 1. Kết luận nhanh và cách hiểu đề tài

**Đề xuất có điều kiện:** nếu nhóm thích an ninh mạng, ML dạng bảng và một câu hỏi nghiên cứu rõ ràng, chọn hướng **phát hiện URL phishing và kiểm tra chuyển nguồn**, với **PhiUSIIL + URL-Phish v2** là cặp ứng viên chính, sau khi xác nhận tải được dữ liệu, license và tính trùng lặp. Nếu ưu tiên thực nghiệm ít vướng nguồn gốc/nhãn, phạm vi đã có tài liệu và nền tảng sẵn, **HAR là phương án an toàn hơn**; nhưng cross-dataset HAR cũng khó do phải đồng nhất cảm biến, lớp hoạt động và chia theo người. Không tự coi phương án nào là quyết định của nhóm hoặc giảng viên.

- Trọng tâm: **một pipeline cố định học trên A rồi áp dụng sang B chưa thấy**, so với test trong A và ngược lại. Hai mô hình được huấn luyện độc lập trên A và B không tự chứng minh model chuyển được nguồn.
- PDF đề xuất UCI Phishing Websites + PhiUSIIL, DT/RF/LR/SVM/KNN, feature selection, SHAP và demo. Đó là bản đề xuất đề tài, **không phải rubric hay xác nhận yêu cầu chính thức của giảng viên**. Không dùng điểm 7/10, 9/10 trong PDF làm số đo đã kiểm chứng.
- Rào cản lớn nhất của cặp trong PDF là **tương thích feature và không có URL gốc trong bản phát hành UCI cũ**; so sánh chỉ dựa tên cột không đủ. URL-Phish v2 được nêu ở trang 3 PDF là phương án phù hợp hơn để trích feature chung cùng PhiUSIIL.
- Kết quả tốt trong tập benchmark **không chứng minh an toàn khi triển khai**; phân bố, nguồn benign/phishing, nhãn và định dạng URL đều có thể tạo shortcut. Tên chính xác hơn nếu giới hạn URL-only: “Nghiên cứu khả năng tổng quát hóa của mô hình học máy trong phát hiện **URL** lừa đảo trên nhiều bộ dữ liệu”. Xin xác nhận nếu tên đăng ký bắt buộc giữ “website”.

## 2. Đối chiếu PDF và bộ dữ liệu

Bản PDF đính kèm `BTL học máy.pdf` có 3 trang: mô tả hai bộ UCI, kiểm thử cùng và khác dataset, feature selection, SHAP; trang cuối dẫn thêm URL-Phish v2; trang 2 dẫn dự án `efedegismis` và nhiều repo khác. PDF không cung cấp nội dung rubric, thời hạn, yêu cầu tính điểm hay bằng chứng rằng nhóm đã làm dự án được dẫn.

| Bộ | Thông tin nguồn công bố | Thực dụng cho câu hỏi cross-dataset | Trạng thái kiểm tra |
|---|---|---|---|
| [UCI Phishing Websites](https://archive.ics.uci.edu/dataset/327/phishing+websites), 2015 | 11.055 dòng, 30 feature dạng số đã mã hóa; nguồn được ghi gồm PhishTank, MillerSmiles, Google search; CC BY 4.0. Files chính thức gồm ARFF và tài liệu mô tả, không liệt kê file URL gốc. | Có thể làm **baseline độc lập** trên feature có sẵn. Không thể tính lại lexical features giống PhiUSIIL từ bộ phát hành chính thức nếu không có URL. Chỉ thử transfer với subset được đối chiếu **định nghĩa, ngưỡng, mã hóa và chiều nhãn** cho từng feature; chỉ dùng nếu chứng minh được, không hứa mapping khả thi. | Đã đọc trang UCI, chưa tải ARFF hay xác minh các ngưỡng từng cột; không khẳng định dữ liệu gốc chưa từng tồn tại ở nơi khác. Không đo overlap domain được nếu thiếu URL. |
| [PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset), 2024 | 235.795 dòng: 134.850 legitimate, 100.945 phishing; 54 feature theo UCI, gồm `URL`, `Domain`, lexical, HTML và feature suy ra; nhãn **1 legitimate, 0 phishing**. CSV 54,2 MB, nén 14,7 MB; CC BY 4.0. | Dùng `URL` để tính cùng extractor; bỏ `FILENAME` và không mặc định dùng cột HTML hay điểm thống kê được tính sẵn. Xem [paper gốc Prasad & Chandra](https://doi.org/10.1016/j.cose.2023.103545). | Đã đọc UCI metadata, chưa tải CSV hay kiểm thời điểm từng URL, nhãn, hash, overlap. License yêu cầu ghi nguồn. |
| [URL-Phish v2](https://data.mendeley.com/datasets/65z9twcx3r/2), 2026 | Theo metadata của nguồn được lập chỉ mục: 116.600 URL, 100.000 benign, 16.600 phishing; `url`, `dom`, `tld`, 22 feature số; nhãn **0 benign, 1 phishing**; PhishTank giai đoạn 11/2024–09/2025 và ROR/trusted domains. [Paper data](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552964/) mô tả **v1** 111.660 URL, không phải số của v2. | Cặp chính với PhiUSIIL do cả hai nêu giữ URL; đảo nhãn PhiUSIIL rồi tính chung feature từ URL. Dữ liệu benign tập trung nguồn được tin cậy còn phishing từ feed → rủi ro học nguồn/định dạng chứ không phải bản chất lừa đảo. | Trang Mendeley hiển thị qua công cụ chỉ phần khung, thông tin v2 đến từ [metadata lập chỉ mục](https://data.mendeley.com/datasets/65z9twcx3r/2); **chưa tải, chưa xác thực từng cột/license ở file v2**. Một repo bên thứ ba ghi CC BY 4.0, nhưng cần xác nhận trực tiếp trước tái phân phối. |
| [LegitPhish v2](https://www.sciencedirect.com/science/article/pii/S2352340925006961), 2025 | Paper nêu 101.219 dòng, 63.678 phishing + 37.540 legitimate = **101.218**, và nhãn 0 phishing/1 legitimate; nêu full URL. Phishing từ feed và UCI; benign từ search/website uy tín. | Ứng viên tập C hay thay thế nếu v2 không tải được; nhất thiết kiểm overlap với PhiUSIIL vì có nhắc đến UCI. | Mâu thuẫn số một dòng chưa tự giải quyết. [Repo nghiên cứu](https://github.com/ITR-Ruddro/Learning-the-Template-Not-the-Threat-Format-Shortcuts-in-Cross-Dataset-Phishing-URL-Detection) báo một dòng thiếu nhãn: là báo cáo bên thứ ba, chưa kiểm file. Xác nhận license và version trước dùng. |
| [PhishVN](https://pmc.ncbi.nlm.nih.gov/articles/PMC13572074/), Data in Brief 2026; [data v4](https://data.mendeley.com/datasets/b97hxbxtpd/4) | 53.116 bản ghi: 36.706 phishing/abuse, 16.410 legitimate; lõi 18.997 bản ghi verified + bronze mở rộng, source/tier, URL và feature; tác giả có [code](https://github.com/vuthainguyen1602/phishvn). | Tập C mở rộng bối cảnh Việt Nam; có thể dùng để phân tích khác biệt quốc gia/nguồn và confidence tier, **không xem nhãn abuse luôn là credential phishing**. Bài mô tả phần lớn dữ liệu là bare domain, khác full URL; gần như toàn bộ path/query trống. | Paper và repo mô tả data CC BY 4.0, code MIT; HTML/screenshot companion **gated**, không cần dùng. Một số nhóm không có event date được chia ngẫu nhiên theo group, nên không gọi toàn bộ split là temporal. Chưa kiểm file/overlap. |
| [ISCX-URL2016](https://www.unb.ca/cic/datasets/url-2016.html) | Trang UNB mô tả ~10.000 phishing OpenPhish, >35.300 benign Alexa cùng malware/spam/defacement. | Có thể lọc rõ phishing vs benign, không tự gộp mọi malware thành phishing. Bộ cũ nhưng phù hợp phân tích shift. | Chưa kiểm file, schema, quyền tải, license hay overlap; nguồn cũng nêu crawl benign, khác với domain gốc. |

**Chọn bộ không đồng nghĩa đã độc lập**: kho phát hành khác ≠ nguồn thu thập khác; UCI cũ và URL-Phish đều có liên hệ PhishTank, LegitPhish nêu UCI, benign thường từ danh sách phổ biến. Ghi phiên bản, ngày tải, SHA-256 và provenance của từng lớp; xin phép/ghi credit theo license, không đẩy URL thô hay dữ liệu lớn vào Git nếu chưa thống nhất.

**Nhãn chuẩn dự kiến:** `phishing=1`, `benign=0`. Bảng biến đổi per-dataset phải đi kèm kiểm đếm và kiểm tra thực tế; với dữ liệu đa lớp chỉ giữ đúng phishing/benign, không đổi tất cả malicious thành phishing. Bỏ/kiểm riêng nhãn thiếu và URL có nhãn mâu thuẫn; không quyết định chỉ dựa vào độ dài dataset.

## 3. Tài liệu học thuật và dự án nên đọc

Các số sau là **kết quả tác giả**, trên dữ liệu và protocol của họ, không phải kỳ vọng cho nhóm, không so điểm giữa paper nếu split/nhãn khác nhau.

| Công trình | Thiết kế / phát hiện liên quan | Cách áp dụng và giới hạn |
|---|---|---|
| [Tang & Mahmoud (2021), survey](https://doi.org/10.3390/make3030034) | Tổng quan thu thập dữ liệu, URL, nội dung trang, đặc trưng ngoài và ML phát hiện phishing. | Dùng cho cơ sở lý thuyết và phân biệt URL-only với website content; tài liệu 2021, không đại diện mọi dataset mới. |
| [Rashid, Doyle, Han & Seneviratne (2024)](https://doi.org/10.1016/j.comnet.2024.110398), *Computer Networks* — link PDF | Ba tập ISCX, EBBU, HISPAR-Phishstats; so URLNet/URLTran và RF; trong bảng baseline, PhishRF huấn luyện ISCX có F1 **1,00** trên ISCX test, **0,68** trên EBBU và **0,67** trên HP. Các tác giả phân tích khác biệt path/prefix và thử unsupervised domain adaptation. | Ví dụ cốt lõi của transfer gap và nguồn shortcut, không phải kết quả cho cặp PhiUSIIL/URL-Phish. Tác giả dùng split ngẫu nhiên 60/20/20; UDA sử dụng dữ liệu target không nhãn nên **không phải zero-shot**. Nhóm ưu tiên baseline zero-shot trước UDA. |
| [Mia et al. (2025), ACM](https://doi.org/10.1145/3704522.3704532); [bản tác giả](https://arxiv.org/html/2411.09813v2) | D1/D2, 20 feature được đối chiếu thủ công; XGBoost và SHAP. Cùng nguồn dùng feature chung accuracy 92%/93%; cross nguồn D1→D2 51%, D2→D1 59%. | Nghiên cứu gần câu hỏi feature selection/SHAP. Mapping thủ công và SMOTE train D1 có thể ảnh hưởng, có feature không chỉ lexical; không suy mọi mô hình/dataset sẽ giảm mức đó. Merged training dùng hai nguồn nên không phải zero-shot. |
| [Yi, Omotosho & Balogun (2025/2026)](https://doi.org/10.1002/spy2.70175) | RF/XGBoost/LightGBM, SHAP và bốn tập test; abstract báo accuracy trung bình >94%. | Một kết quả khác trong protocol khác, không đối lập hay bác bỏ hai nghiên cứu trên. Kiểm thành phần lớp, nguồn và feature từng tập; nếu tập chỉ có phishing thì FPR/accuracy hai lớp không xác định. Không chọn mô hình chỉ bằng trung bình của các bộ có thành phần khác nhau. |
| [*Battling Phish*, ACM SAC](https://doi.org/10.1145/3748522.3779846) | Abstract mô tả 32 feature từ URL, hai corpus và so ML/DL/LLM dưới cross-dataset; báo hiệu năng giảm khi shift. | Xác nhận câu hỏi này **đã có công bố**, không hứa mới toàn cầu. Abstract và bảng kết quả của bài không chứng minh pair đang đề xuất sẽ có cùng mức giảm. DL/LLM không cần cho MVP. |
| [PhreshPhish, preprint v2](https://arxiv.org/html/2507.10854v2) | Bộ/benchmark nhấn mạnh chất lượng nhãn, lọc leakage, temporal split và base rate; dữ liệu trên Hugging Face theo tác giả. | Dùng làm tham khảo về đánh giá nghiêm ngặt, không mặc định quyền truy cập hoặc phù hợp phần cứng; timestamp/nhãn cần kiểm riêng. |
| [PhishVN, Data in Brief (2026)](https://doi.org/10.1016/j.dib.2026.113195) | Group theo registrable domain, nguồn/tier, và audit 200 mẫu; 149/200 có thể kết luận sau phân xử, noise 12/99 ở positive được giải quyết, đồng thời một phần abuse không phải credential phishing. | Gợi ý phân tích lớp, nguồn và nhãn; các con số audit chỉ cho mẫu và điều kiện tác giả, không ngoại suy cho tất cả tập dữ liệu. |

### Đọc code từ PDF — tham khảo, không phải bảo chứng tái lập

1. [efedegismis/phishing-detection](https://github.com/efedegismis/phishing-detection), README và `src/feature_extractor.py`: theo tác giả, train Kaggle 450.176 URL, test PhiUSIIL bằng **19 feature URL tính chung**, bốn model LR, linear SVM, RF, XGBoost. README báo phishing recall RF từ 97,12% trên test nguồn xuống 65,74% trên PhiUSIIL. Đây là số tự báo, chưa chạy; chưa thấy kiểm overlap URL/domain trong README, cần audit code/split trước coi là transfer độc lập. README dùng **0 phishing, 1 legitimate**; F1 tổng trong bảng có thể không là phishing-F1. GitHub API không nhận diện license: không tự sao chép code nếu chưa có quyền.
2. [AcademicResearcherCode/phishingurldetection](https://github.com/AcademicResearcherCode/phishingurldetection): README mô tả pipeline inspect → prepare → feature → train → shift/ablation, PhiUSIIL + Kaggle malicious-URLs, có normalized URL control; không phân phối raw dataset. License không được GitHub nhận diện; chưa chạy hay kiểm class mapping và leakage. Thích hợp đọc để thiết kế thí nghiệm.
3. Các link còn lại trong PDF là dự án demo/điều tra khác nhau, **không mặc định được peer review, dùng đúng protocol hoặc có quyền tái sử dụng**. Ví dụ [yongzhe0712](https://github.com/yongzhe0712/phishing-url-detector) nhấn mạnh XAI/shortcut và [UtkarshOver9000](https://github.com/UtkarshOver9000/phishvpn-detection) có MIT theo metadata; cần đọc code, nguồn dữ liệu và kiểm license trước khi dùng. Các repo chỉ làm demo không thay thế bài báo có split kiểm chứng.

## 4. Thiết kế thí nghiệm đề xuất — không chạm target khi chọn model

### 4.1. Câu hỏi và giả thuyết

- **RQ1:** Trong cùng điều kiện biểu diễn URL, hiệu năng thay đổi thế nào giữa test cùng nguồn và chuyển sang nguồn khác?
- **RQ2:** Feature lexical đơn giản, bỏ nhóm dễ thể hiện format, và model khác nhau ảnh hưởng transfer thế nào?
- **RQ3 (mở rộng):** Phân bố URL/nguồn nhãn, lớp, độ dài path và top feature giải thích được những kiểu lỗi nào? XAI là mô tả, không chứng minh nhân quả.
- **Giả thuyết cần kiểm nghiệm:** cross-dataset có thể thấp hơn in-dataset, HTTPS/scheme/path có thể bị shortcut; không giả định phải giảm hay RF chắc chắn thắng. Hai dataset không đại diện toàn bộ Internet, hiệu ứng nguồn lẫn thời gian/label shift.

### 4.2. Lập tập và ngăn leakage

1. **Đóng băng data:** mỗi file, version, ngày, hash; đếm thiếu/không parse, lớp gốc và lớp chuẩn; metadata nguồn và thời gian. URL là dữ liệu nhạy cảm/độc hại: xử lý như **chuỗi**, không click, tải nội dung, DNS hay WHOIS; không hiển thị URL thực clickable trong báo cáo, mask/hash nếu cần.
2. **Một parser/extractor chung:** định nghĩa nhất quán scheme/thiếu scheme, IDN/punycode, case host, port, IP, path, query, escape; log lỗi. Giữ URL thô để đối chiếu an toàn. Không chuẩn hóa xóa dấu hoặc ép `http`/`https` rồi coi URL khác nhau chắc chắn giống nhau: tách `key` để audit khỏi chuỗi dùng tính feature. Ghi quy tắc và kiểm bằng test chuỗi vô hại.
3. **Tách nhóm trước fit:** suy registrable domain qua [Public Suffix List](https://publicsuffix.org/learn/), pin version và ghi policy ICANN/private suffix; shared hosting (vd. các tenant trên một nền tảng) và IP cần quy tắc nhóm riêng đã công bố. `GroupShuffleSplit` hay `StratifiedGroupKFold` nếu khả thi; kiểm số nhóm và số hai lớp mỗi split, không đảm bảo stratify hoàn hảo. Không đưa domain ID, nguồn, nhãn hay timestamp vào feature.
4. **Audit trùng giữa corpus trước khi đánh giá:** báo exact URL, URL-normalized và registrable-domain overlap, tính theo từng lớp, kiểm xung đột nhãn; báo số và tỷ lệ bị loại. Tạo một partition toàn cục theo domain trên A+B để các domain cùng nhóm không rơi vào các vai trò đối nghịch; bảo đảm A train/validation không chồng URL hay nhóm với target B test và ngược lại. Khóa assignment/hash trước khi huấn luyện; B test không dùng để chọn feature/model. Nếu quá nhiều shared-hosting hoặc mất lớp/không còn đủ dữ liệu thì nêu rõ, làm thêm audit host và dừng sửa theo kết quả target. Báo cả hiệu ứng lọc đối với phân bố, tránh gọi tất cả phần còn lại độc lập tuyệt đối.
5. **Không có timestamp đáng tin:** không gọi split là temporal hoặc claim dự báo mới theo thời gian. Nếu có timestamp được kiểm chứng cho cả lớp, thử split theo thời gian **và** group ở một thiết kế riêng, công bố các mẫu thiếu timestamp và xung đột. Khác dataset chỉ là hỗn hợp source, thời gian, cách thu thập và nhãn, không chứng minh nguyên nhân riêng.

### 4.3. Bảng ma trận đánh giá

A = PhiUSIIL, B = URL-Phish v2, sau audit và chia train/val/test theo nhóm. Các phép so phải dùng cùng extractor, lớp positive và metric.

| Model fit và chọn chỉ từ | Test cùng nguồn | Test chuyển nguồn không fit/tune | Cần ghi |
|---|---|---|---|
| `A_train`, chọn trên `A_val` | `A_test` | `B_test` | A→A và A→B; báo phân bố thực sau lọc của mỗi test. |
| `B_train`, chọn trên `B_val` | `B_test` | `A_test` | B→B và B→A; so A→B với B→B trên **cùng B_test**, B→A với A→A trên **cùng A_test**. |

Trong một hướng, **không dùng target train/val/test để fit scaler, chọn feature, model, hyperparameter hoặc ngưỡng**, kể cả chọn dựa trên kết quả nhiều lần nhìn target test. Model chạy theo hướng ngược lại dùng phần train/val của nguồn tương ứng. Cần tách kế hoạch và khóa mô hình/hyperparameter trước khi mở các kết quả test. Chênh lệch giữa hai model trên cùng target gợi ý ảnh hưởng huấn luyện khác nguồn nhưng còn lẫn khác kích thước, tỷ lệ lớp và chất lượng dữ liệu; chênh test A vs B còn lẫn base rate. Tùy chọn so **cùng số mẫu train** trên tập con đã định sẵn để kiểm ảnh hưởng quy mô.

Tập C (nếu có): kiểm A→C hoặc B→C sau khóa mô hình và audit overlap, báo nguyên lớp/tier. Không gọi C độc lập nếu chung nguồn hoặc domain. Nếu train hỗn hợp A+B, test phải là C hoặc A_test/B_test chưa từng xuất hiện trong train, validation; đó là **multi-source training**, không phải zero-shot với từng nguồn đã thấy.

### 4.4. Feature, model và kiểm soát tài nguyên

- **Feature cơ sở từ URL:** độ dài URL/host/path/query, số chữ số và tỷ lệ, số `.` `-` `@` `?` `=` `%`, số subdomain dựa PSL, có host là IP, entropy chuỗi, có scheme HTTPS. Ghi chính xác định nghĩa, xử lý URL không có scheme và mẫu parser không thành công. Tránh `TLDLegitimateProb`/các xác suất tổng hợp sẵn, HTML, source, nhãn, timestamp, ID, reputation hoặc cột cần tương tác live trong MVP; không khẳng định chúng chắc chắn leakage nếu chưa kiểm cách tạo. Không fit whitelist/ngưỡng thống kê trên toàn dữ liệu.
- **Ablation định trước:** full lexical vs bỏ `scheme/HTTPS`, và/hoặc bỏ nhóm path/query; chỉ tính lại feature theo cùng định nghĩa và train lại trên nguồn. Thêm so sánh format (domain-only vs full URL) và phân phối theo lớp *mang tính mô tả sau khóa*, vì loại scheme không xóa mọi source bias. Chọn feature bằng univariate hoặc model-based trong từng fold train; định số feature, validation và seed từ trước. Không hứa ablation sẽ cải thiện transfer.
- **Model tối thiểu:** majority-class baseline, Logistic Regression (`imputer→scaler→LR`), Decision Tree và Random Forest. `LinearSVC` + scaler là lựa chọn so SVM; nếu cần xác suất/calibration phải fit trên validation nguồn, không mặc định decision score là xác suất. Boosting/XGBoost là lựa chọn trong bài tập học phần; thử khi có thời gian, không gọi là ngoài môn chỉ vì tên nâng cao. KNN/RBF-SVM trên hàng trăm nghìn dòng có thể tốn nhiều RAM/thời gian; nếu thêm thì giới hạn tập train theo **group**, seed và giữ target test nguyên vẹn, ghi cấu hình. Không ước tính GPU, RAM hay thời gian trước khi benchmark.
- **Nếu giảng viên yêu cầu mở rộng ML và học sâu:** cân nhắc Explainable Boosting Machine (EBM), đã được [Mia et al.](https://arxiv.org/html/2411.09813v2) thử trong tập mô hình, và MLP trên lexical features hoặc character-CNN nhận chuỗi URL; fit tokenizer/vocabulary và early stopping chỉ trên train/validation nguồn, cùng target test với baseline. EBM/MLP/CNN **chưa thấy trong sáu assignment đã nhận**, không chứng minh chưa từng được dạy; xin giảng viên xác nhận tiêu chí “ngoài học phần”, giấy phép thư viện và tài nguyên trước khi cam kết. Đây là phương án mở rộng, không mặc định tốt hơn RF hay là đóng góp mới.
- Đặt toàn bộ imputation, scaling, feature selection, resampling và calibration trong sklearn Pipeline, fit **train của từng fold**; nếu dùng class weight hay SMOTE thì fit train, không resample validation/test. Test mỗi model giống cohort và quy trình; không yêu cầu tất cả thành viên chạy mọi model.

### 4.5. Metrics, phân tích lỗi và độ không chắc chắn

Phishing = positive. Công bố confusion matrix TP/FP/FN/TN, số mẫu mỗi lớp, **precision, recall, F1 phishing, FPR = FP/(FP+TN), PR-AUC**, có thể thêm ROC-AUC, balanced accuracy và MCC; PR-AUC/F1 phụ thuộc tỷ lệ lớp, còn FPR không cho biết precision khi prevalence thay đổi. Chọn ngưỡng 0,5 hoặc ngưỡng theo mục tiêu bằng **validation nguồn**, giữ nguyên trên target; nêu FPR và recall tại ngưỡng đó. Một tập chỉ có phishing chỉ báo recall/FN, không có FPR, ROC-AUC, PR-AUC hai lớp hợp lệ.

Lặp group splits/seed nếu khả thi, báo mean và độ phân tán, kèm CI bootstrap **theo domain** chứ không coi mọi URL cùng domain độc lập; với target cố định, bootstrap chỉ đo bất định lấy mẫu target, không bao quát biến thiên do train. Mô tả FP (benign bị gắn phishing) và FN, theo nhóm nguồn/format/tier nếu có, không lộ URL/PII. SHAP/permutation importance trên mẫu hợp lý sau khi khóa model; ghi background, output, seed và cỡ mẫu. So feature importance giữa A/B là mô tả phụ thuộc model, tương quan và cách lấy mẫu, **không chứng minh feature gây ra phishing**. Khi dùng test để giải thích, không quay lại chọn model bằng test.

**Base rate minh họa, không phải dự báo thực tế:** giả sử 10.000 URL, phishing 1% (100 mẫu), recall 90% → TP=90; nếu FPR 1% trên 9.900 benign → FP=99; precision = 90/(90+99) ≈ **47,6%**. Tỷ lệ 1% chỉ là giả định; khi prevalence khác, precision thay đổi dù TPR/FPR giữ nguyên.

## 5. So sánh với HAR đã nghiên cứu

Tham khảo [tổng quan HAR](../../HAR/research/2026-11-27-academic-har-tong-quan-dataset-phuong-phap.md), [protocol HAR](../../HAR/research/2026-11-27-ke-hoach-har.md). So sánh này là đánh giá định tính theo phạm vi đề xuất, không phải đo thời gian/công sức thực tế.

| Tiêu chí | Phishing URL / cross-dataset | HAR cảm biến điện thoại |
|---|---|---|
| Bài toán | Nhị phân URL nghi phishing, an ninh, target nguồn mới. | Đa lớp hoạt động từ accelerometer/gyro; target người, thiết bị hay bộ mới. |
| Input và thống nhất | Có thể trích từ raw URL bằng một parser chung; rào cản provenance, nhãn, định dạng và URL trùng. UCI cũ thiếu raw URL. | Sensor time-series, đơn vị, tần số, vị trí mang, cửa sổ và nhãn phải đồng nhất; giữa các dataset khó hơn chỉ dùng bảng feature sẵn. |
| Leakage | Domain/campaign/URL, source shortcut, trùng giữa tập, tính feature biết nhãn. | Người/phiên, window overlap, cùng cohort ở hai view, scaler/feature trước split. |
| Mô hình học phần | LR, DT, RF, linear SVM; KNN/SVM phi tuyến nặng trên data lớn. | LR, RF, SVM/KNN với feature chuỗi; 1D-CNN tùy chọn, không cần ảnh. |
| Đánh giá | F1/recall phishing, FPR, PR-AUC, precision theo prevalence, transfer A↔B. | Macro-F1, per-class/subject, confusion matrix, group/subject split, LODO nếu làm transfer. |
| Tính thực tế | Chống lừa đảo rõ ràng; URL-only nhanh về mặt thiết kế nhưng không hiểu nội dung và có nguy cơ gắn nhầm site hợp lệ. | Theo dõi vận động, rõ ứng dụng; cần tôn trọng dữ liệu cá nhân và không suy ra chẩn đoán y tế. |
| Demo | Ô nhập URL → feature offline → cảnh báo có điều kiện; không tự mở trang. | Minh họa dự đoán trên mẫu sensor đã có; app thu sensor thực tăng công việc, cần đồng thuận. |
| Rủi ro đồ án | Data bias/label và licensing; nếu ép dùng đúng UCI cũ + PhiUSIIL, mapping có thể chặn transfer. | Nhiều xử lý time-series/sensor và khớp lớp; repo đã có kế hoạch, bài đọc, công cụ và quy tắc split. |
| Nhóm 3 người | Khả thi với 2 raw-URL dataset, 2–3 model và một ablation; nâng cao SHAP/C chỉ khi đủ nguồn lực. | Khả thi nếu giới hạn lớp/sensor/dataset; cross-dataset đầy đủ có thể khó hơn, within-dataset subject-disjoint là bước dự phòng. |

**Đề xuất lựa chọn:** nghiêng về phishing nếu nhóm đồng ý **URL-only**, xác nhận chọn URL-Phish v2 thay vai trò UCI cũ trong cặp transfer, và kiểm khả dụng/nhãn/license trước khi đăng ký; giữ UCI cũ là baseline bổ sung khi thời gian cho phép. Nghiêng về HAR nếu muốn tận dụng nghiên cứu, tránh xử lý URL độc hại và giữ đề tài hiện có; đặt mục tiêu subject-disjoint trước, cross-dataset là phần mở rộng. Cần hỏi giảng viên liệu bắt buộc hai dataset **đúng tên trong PDF** hay chỉ cần nhiều dataset; nếu bắt buộc cặp cũ, làm proof-of-concept mapping được chứng minh trước khi cam kết.

## 6. Lộ trình và phân công tham khảo

Chưa gán người, lịch hay quyết định. Phần phân công được cập nhật theo yêu cầu: **mỗi người thực hiện pipeline trọn vẹn cho hai ML học phần và một mô hình phụ trên cả ba nguồn**, theo [phân công và quy chuẩn mới](../docs/PHAN-CONG-VA-MO-HINH.md); bản lộ trình hai nguồn dưới đây giữ lại làm bối cảnh ban đầu.

1. **Cổng khả thi:** xin ý kiến giảng viên về đổi bộ/tên URL; kiểm tải PhiUSIIL và URL-Phish v2, license, URL/label, số hai lớp; audit overlap ban đầu và quyết định go/no-go. Nếu v2 không có quyền/không tải được: kiểm LegitPhish hoặc PhishVN, không tuyên bố khả thi trước khi kiểm; nếu không có cặp raw URL thì nghiên cứu trong từng bộ và ghi không đo transfer.
2. **MVP:** thống nhất parser/tests/định nghĩa, group split và ma trận đánh giá; LR, DT, RF + majority; hai chiều A↔B, F1/recall/FPR/PR-AUC và lỗi. Lưu config, seed, manifest, môi trường, bảng kết quả, không commit dữ liệu nặng.
3. **Mở rộng vừa sức:** feature selection theo train-fold, format ablation, group bootstrap, SHAP trên mẫu. Theo kế hoạch cập nhật, mỗi người làm đầy đủ pipeline trên A/B/C cho model của mình; audit, phân tích và báo cáo đều là phần của từng pipeline, với review/tái chạy chéo thay vì chia silo theo khâu. Đối với phiên bản lịch sử hai nguồn, xem [quy chuẩn ba nguồn mới](../docs/PHAN-CONG-VA-MO-HINH.md).
4. **Demo tùy chọn:** mô hình đã khóa + offline URL parser, không mở URL hay gửi đến API; giao diện nói rõ “chỉ dự đoán theo mẫu, không bảo đảm an toàn”. Không lưu URL đầu vào mặc định; giới hạn độ dài đầu vào, escape khi hiển thị. Không hứa mức tin cậy vận hành, cảnh báo thật hay thay thế bảo vệ trình duyệt.

## 7. Nguồn, độ tin cậy và điểm cần xác minh

Các nguồn liên kết ngay trong từng bảng, truy cập ngày **27/11/2026** theo ngày phiên; nhiều trang là tài liệu chính thức/bài công bố, còn repo phản ánh tự báo, cần tự audit. UCI metadata có độ tin cậy cao cho số lượng/nhãn/version đã ghi nhưng không đảm bảo chất lượng ground truth; bài học thuật có giá trị trong protocol của tác giả; GitHub và bản lập chỉ mục Mendeley hỗ trợ tìm kiếm, không thay giấy phép gốc. Không có systematic review, không chạy mô hình, không xác nhận đã tái lập các con số.

**Độ tin cậy của tổng hợp:** cao rằng transfer có thể kém trong *một số thiết lập đã công bố*, vì [Rashid et al.](https://doi.org/10.1016/j.comnet.2024.110398) và [Mia et al.](https://doi.org/10.1145/3704522.3704532) đều quan sát điều đó với các tập/protocol khác nhau; không suy ra mọi cặp dữ liệu. Trung bình đối với khả thi của PhiUSIIL + URL-Phish v2 vì metadata nêu URL gốc nhưng chưa mở/tải file. Thấp đối với giấy phép v2 và lượng dữ liệu còn lại sau lọc trùng vì chưa xác minh trực tiếp. [Yi et al.](https://doi.org/10.1002/spy2.70175) báo kết quả trung bình cao ở điều kiện khác; sự khác biệt về cohort, cách tính và protocol không cho phép gộp số liệu thành một kết luận phổ quát.

**Checklist trước khi thực hiện:**
- [ ] Giảng viên xác nhận mục tiêu/cặp dataset và cách giới hạn URL-only.
- [ ] Tải và kiểm version/cột `URL`, `label`, license của URL-Phish v2; xác minh nhãn, tỷ lệ, thiếu và lỗi parsing của cả hai tập.
- [ ] Xác định overlap URL/domain, shared-hosting, cách xử lý nhãn xung đột và tính khả dụng split có hai lớp; pin PSL.
- [ ] Công bố parser/feature spec, ma trận split, preprocessing, nguồn validation và cách chọn threshold; khóa test trước thử.
- [ ] Benchmark tài nguyên thực tế và kiểm chéo các thành viên; không dựa vào kết quả paper hoặc project như kết quả của nhóm.
