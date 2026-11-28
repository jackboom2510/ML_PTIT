# Deep research từng bài — mô hình phishing

**Phạm vi:** theo lựa chọn của người dùng, các bài trước đây gắn trực tiếp với mô hình/phương pháp Phishing trong phân công và báo cáo training, cộng nghiên cứu nền tabular đã dùng để giải thích RF/XGBoost. Không bao gồm toàn bộ HAR hay mọi paper dataset chỉ được nhắc trong báo cáo cũ. Mỗi artifact là một file độc lập, phân biệt nội dung tác giả, phản biện và đề xuất nhóm. Các paper không được nhóm chạy lại, không tải data, không truy cập website độc hại; giấy phép mã/dữ liệu phải kiểm trước sao chép. Các nguồn truy cập ngày **2026-11-27**; tác giả/kết quả của từng bài không phải xác thực độc lập.

| # | Bài / tình trạng đọc | Gắn với | Artifact |
|---|---|---|---|
| 1 | Mia — toàn văn §3 | RF/LR/SVM/EBM/XGBoost, SHAP và transfer | [Đọc sâu](01-mia-shap-transfer.md) |
| 2 | Aljofey — toàn văn §§3–4 | CNN, RF/LR/XGBoost | [Đọc sâu](02-aljofey-char-cnn.md) |
| 3 | Rashid — toàn văn §§4–7 | RF/CNN, cross và UDA | [Đọc sâu](03-rashid-domain-adaptation.md) |
| 4 | Linh & Hung — toàn văn §§3–4 | RF, MiniLM+LR, URL-Phish **v1** | [Đọc sâu](04-url-phish-rf-lr.md) |
| 5 | Prakongsin & Kanjanasurat — toàn văn §§2–3 | LR/RF/SVM và MI | [Đọc sâu](05-prakongsin-mi-models.md) |
| 6 | Le et al. — preprint toàn văn §§3–4 | CNN, SVM, malicious URL | [Đọc sâu](06-urlnet.md) |
| 7 | Champa et al. — abstract; chưa đọc full text | ML/DL/LLM cross-source | [Phân tích có giới hạn](07-battling-phish.md) |
| 8 | Alam et al. — abstract IEEE và README repo; chưa đọc full text | LR/SVM/DT ensemble | [Phân tích có giới hạn](08-e2phish-ensemble.md) |
| 9 | Grinsztajn et al. — abstract và §3 | RF/XGBoost so tabular NN, không đặc thù phishing | [Đọc sâu](09-grinsztajn-tabular.md) |

**Hai phát hiện cần lưu ý:** Aljofey mô tả one-hot và embedding layer (không phải chỉ one-hot); [URL-Phish paper](04-url-phish-rf-lr.md) có số split/confusion và metric mô tả chưa nhất quán. Hai artifact chỉ dựa abstract được ghi rõ, chưa đạt mức tái lập như những bài có toàn văn. Tham chiếu [phân công hiện tại](../../docs/PHAN-CONG-VA-MO-HINH.md) và [báo cáo training](../2026-11-27-academic-mo-hinh-va-training.md).
