# Phân việc nhóm ba thành viên: mỗi người chạy trọn pipeline

**Trạng thái: khung đề xuất để phân công, chưa gán tên hay phê duyệt lịch/máy.** Người dùng xác nhận mỗi người thực hiện toàn bộ pipeline từ đầu đến cuối và đề xuất mỗi người chọn dataset và mô hình, thay vì chạy toàn bộ mô hình. Benchmark và phân tích lỗi là trọng tâm. Số mô hình dùng chung, lựa chọn cụ thể và phân bổ ba nguồn vẫn chờ thống nhất. Chưa có thí nghiệm thực tế.

## 1. Công việc mỗi thành viên đều thực hiện

Sau khi nhóm chốt thiết kế và được phép triển khai, mỗi thành viên tự thực hiện và có thể giải thích toàn bộ chu trình cho phần thí nghiệm được giao:

1. Xác minh nguồn và phiên bản dữ liệu, checksum, quyền dùng, schema và phạm vi; mô tả, khám phá chất lượng, nhãn, phân bố và rủi ro.
2. Áp dụng **protocol và split chung đã được nhóm khóa**; thiết lập môi trường, tiền xử lý đúng phạm vi train và ghi cấu hình máy/phiên bản.
3. Huấn luyện và chọn cấu hình trên validation cho các mô hình thuộc phạm vi thí nghiệm đã thống nhất; thực hiện test cuối theo quy tắc nhóm. Không lược bỏ mô hình yêu cầu chỉ vì máy yếu mà không báo nhóm.
4. Tính các chỉ số, kiểm tra ma trận nhầm lẫn, phân tích FP/FN và lớp hiếm; so sánh công bằng, ghi chi phí và hạn chế. Kết quả là số liệu thật từ lần chạy đó.
5. Lưu code/cấu hình, log và kết quả theo hợp đồng bàn giao; viết phần mô tả dữ liệu, phương pháp, kết quả và hạn chế cho phần mình, review một phần của người khác.

Các đặc điểm này là **khung trách nhiệm**, không phải chỉ dẫn bắt đầu chạy khi protocol chưa được chốt. Mỗi người làm đầy đủ pipeline không đồng nghĩa tự ý tạo pipeline xử lý khác hoặc dùng test để chọn mô hình; nếu triển khai khác nhau cần giải thích và thống nhất trước.

## 2. Đề xuất phân chia theo dataset và mô hình

Mỗi người chọn phần việc theo nguồn dữ liệu và năng lực máy; **không bắt mỗi người huấn luyện mọi mô hình của cả nhóm**. Mỗi phần vẫn đi hết pipeline: dữ liệu → chia tập/tiền xử lý → huấn luyện và chọn trên validation → test theo protocol → phân tích lỗi → báo cáo. Để cả ba nguồn đã chọn được dùng, nhóm cần phân công sao cho mỗi nguồn có người phụ trách, chứ không để mọi người vô tình chọn cùng một nguồn.

### Ma trận minh họa — chưa phân công hoặc chốt mô hình

Một phương án tiết kiệm là mỗi nguồn có **một mô hình học phần dùng chung**, thêm **một mô hình do người phụ trách chọn** và baseline dự đoán lớp đa số. Ví dụ:

| Vai trò tạm | Nguồn minh họa | Mô hình chung | Mô hình chọn thêm — ví dụ chưa chốt |
|---|---|---|---|
| Thành viên 1 | UNSW-NB15 | Logistic Regression | MLP nhiều lớp ẩn — học sâu |
| Thành viên 2 | CICIDS2017 chính thức | Logistic Regression | Isolation Forest — ML phát hiện bất thường, chưa thấy trong tài liệu học phần đã cung cấp |
| Thành viên 3 | `IDS2025.xlsx` | Logistic Regression | XGBoost — đã được nêu trong assignment học phần |

Mỗi thành viên hoàn thành trọn pipeline cho **hai mô hình được minh họa**, không phải tất cả mô hình trong bảng; baseline lớp đa số cũng được tính để thấy hiệu quả so với dự đoán tầm thường. Đây không phải phân công chính thức. Logistic có thể thay bằng một mô hình chung khác, hoặc bỏ phần chung nếu nhóm chấp nhận hạn chế so sánh; cần pilot trước để đo chi phí CICIDS2017 và quyết định lấy mẫu có quy tắc nếu cần. Isolation Forest là phát hiện bất thường **không giám sát**, không phải bộ phân loại có giám sát; nếu chọn, phải định nghĩa dữ liệu train, điểm bất thường, nhãn dương và cách chọn ngưỡng trên validation, và báo cáo rõ khác biệt nhiệm vụ/điều kiện học. XGBoost không đủ để tính riêng là ML ngoài học phần. MLP/Isolation Forest chưa thấy trong tài liệu đã nhận, nhưng chưa chứng minh vắng mặt ở toàn bộ học phần.

### Điều có thể và không thể kết luận

- **Trong từng dataset:** so sánh mô hình chung và mô hình chọn thêm bằng cùng test/split, định nghĩa nhãn và metric; tiền xử lý có thể khác nếu phù hợp từng mô hình, nhưng mọi bước fit chỉ dùng train. Chỉ so sánh cost/thời gian trực tiếp nếu cấu hình phần cứng và phép đo tương đương.
- **Giữa dataset:** mô hình chung cung cấp điểm tham chiếu cho từng nguồn, không làm các nguồn đồng phân bố hoặc độc lập. Không kết luận MLP tốt hơn Isolation Forest vì điểm được tính trên hai dataset khác nhau. Không so sánh chênh lệch một-một CICIDS2017/IDS2025 như hai nguồn độc lập; file địa phương chưa xác minh xuất xứ.
- **Mô hình chọn thêm:** chỉ có kết quả trên nguồn nó được chạy; không suy diễn hạng toàn cục hoặc kết quả cho nguồn chưa chạy. Nếu muốn so sánh trực tiếp hai mô hình tùy chọn, cần chạy cả hai trên **cùng** dữ liệu và split, có thể làm thêm một cặp đối chứng nếu đủ ngân sách.
- Nhóm nên thống nhất protocol, ít nhất một mô hình/chỉ số chung, tiêu chí chọn và ngân sách trước khi chạy. Đảm bảo toàn nhóm có mô hình học phần, phương pháp ML mở rộng ngoài học phần và ít nhất một mô hình học sâu, thay vì yêu cầu mỗi người tự chạy đủ mọi nhóm. Nếu không thể thực hiện, ghi rõ blocker.

Có thể phân công review chéo hoặc tái lập một run nếu đủ thời gian; điều này không thay thế pipeline chính của mỗi người. Tên, dữ liệu, model thực tế, số lần chạy và tài nguyên **chưa được chốt**.

## 3. Phối hợp chung dù mỗi người làm đủ pipeline

- Cùng định nghĩa câu hỏi, dữ liệu, nhãn, model list, train/validation/test, chi phí FP/FN và tiêu chí chọn; một thành viên tổng hợp biên bản, cả ba review. **Người tổng hợp là vai trò điều phối bổ sung, không thay thế công việc pipeline.** Chưa gán người cụ thể.
- Công bố version/hash input, protocol, split manifest và config chung trước khi chạy. Mọi người kiểm tra hash; nếu các bản dữ liệu khác nhau phải ghi riêng và dừng đối chiếu trực tiếp.
- Mỗi thành viên chọn thiết bị phù hợp; thay đổi batch, thread, phiên bản hoặc sample phải ghi rõ. Những khác biệt ảnh hưởng thuật toán/dữ liệu phải được nhóm phê duyệt và không coi là benchmark giống nhau.
- Trao đổi theo run ID; mô tả file, hash, nguồn lưu được phép, người liên hệ, kết quả kiểm tra và blocker trong [mẫu bàn giao](MAU-BAN-GIAO.md). Không gửi dữ liệu nhạy cảm, token hoặc đường dẫn chỉ có trên một máy như thể cả nhóm truy cập được.
- Các thành viên cùng tổng hợp báo cáo: mỗi người chịu trách nhiệm phần kết quả của mình, một người điều phối ghép bản thảo và hai người còn lại review; phần tổng hợp phân biệt dữ liệu phụ thuộc và các môi trường chạy.

## 4. Mốc dự kiến — lịch chưa được chọn

### Nếu có 1–2 tuần

- Ngày 1–2: ba người chốt nguồn, mô hình chung/mô hình tự chọn, máy, giấy phép, giao thức, câu hỏi và kiểm dữ liệu.
- Ngày 3–4: mỗi người làm EDA, split và pipeline theo protocol; phối hợp kiểm tra tránh leakage và pilot có ghi nhận.
- Ngày 5–7: mỗi người hoàn thành huấn luyện/chọn trên validation trong phần việc; khóa cấu hình và đánh giá test theo protocol; ghi log/output.
- Ngày 8–10: mỗi người phân tích lỗi, viết phần của mình và review chéo; hợp nhất báo cáo. Ngày 11–14 nếu có dùng cho tái lập, khắc phục lỗi và hoàn thiện.
- Với hạn một tuần, giảm tuning/mở rộng theo thỏa thuận, không bỏ phần pipeline của một thành viên hoặc giả mạo kết quả.

### Nếu có 1 tháng

- Tuần 1: cùng thống nhất thiết kế; mỗi người khảo sát và chuẩn bị phần dữ liệu của mình.
- Tuần 2: mỗi người chạy pipeline mô hình, lựa chọn trên validation, lưu bằng chứng.
- Tuần 3: mỗi người phân tích lỗi, kiểm độ ổn định nếu có ngân sách, review và tái lập chéo.
- Tuần 4: test cuối theo protocol đã khóa, ghép báo cáo, kiểm tra nguồn và hướng dẫn tái lập.

Các mốc chỉ là kế hoạch, chưa tính thời gian chạy thực tế. Không thực hiện thí nghiệm khi chưa có xác nhận hiểu biết chung.

## 5. Bảng phân công — nhóm điền sau khi thống nhất

| Vai trò tạm | Thành viên | Máy/CPU/RAM/GPU, lưu trữ | Kaggle/quota nếu chọn | Phần dữ liệu & mô hình | Thời hạn | Trạng thái |
|---|---|---|---|---|---|---|
| 1 | Chưa xác định | Chưa xác định | Chưa xác định | Chưa chốt | Chưa chốt | Chưa bắt đầu |
| 2 | Chưa xác định | Chưa xác định | Chưa xác định | Chưa chốt | Chưa chốt | Chưa bắt đầu |
| 3 | Chưa xác định | Chưa xác định | Chưa xác định | Chưa chốt | Chưa chốt | Chưa bắt đầu |

Không đưa mã xác thực, email riêng tư hoặc thông tin không cần thiết vào bảng công khai.
