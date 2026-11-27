# Phân việc nhóm ba thành viên: mỗi người chạy trọn pipeline

**Trạng thái: khung đề xuất để phân công, chưa gán tên hay phê duyệt lịch/máy.** Người dùng xác nhận mỗi người thực hiện toàn bộ pipeline từ đầu đến cuối; không chia người A chỉ làm dữ liệu, người B chỉ huấn luyện, người C chỉ viết báo cáo. Benchmark và phân tích lỗi là trọng tâm. Chưa có thí nghiệm thực tế.

## 1. Công việc mỗi thành viên đều thực hiện

Sau khi nhóm chốt thiết kế và được phép triển khai, mỗi thành viên tự thực hiện và có thể giải thích toàn bộ chu trình cho phần thí nghiệm được giao:

1. Xác minh nguồn và phiên bản dữ liệu, checksum, quyền dùng, schema và phạm vi; mô tả, khám phá chất lượng, nhãn, phân bố và rủi ro.
2. Áp dụng **protocol và split chung đã được nhóm khóa**; thiết lập môi trường, tiền xử lý đúng phạm vi train và ghi cấu hình máy/phiên bản.
3. Huấn luyện và chọn cấu hình trên validation cho các mô hình thuộc phạm vi thí nghiệm đã thống nhất; thực hiện test cuối theo quy tắc nhóm. Không lược bỏ mô hình yêu cầu chỉ vì máy yếu mà không báo nhóm.
4. Tính các chỉ số, kiểm tra ma trận nhầm lẫn, phân tích FP/FN và lớp hiếm; so sánh công bằng, ghi chi phí và hạn chế. Kết quả là số liệu thật từ lần chạy đó.
5. Lưu code/cấu hình, log và kết quả theo hợp đồng bàn giao; viết phần mô tả dữ liệu, phương pháp, kết quả và hạn chế cho phần mình, review một phần của người khác.

Các đặc điểm này là **khung trách nhiệm**, không phải chỉ dẫn bắt đầu chạy khi protocol chưa được chốt. Mỗi người làm đầy đủ pipeline không đồng nghĩa tự ý tạo pipeline xử lý khác hoặc dùng test để chọn mô hình; nếu triển khai khác nhau cần giải thích và thống nhất trước.

## 2. Hai cách chia việc khả thi

### Phương án A — Mỗi người dẫn một nguồn dữ liệu, chạy đầy đủ pipeline (khuyến nghị sơ bộ)

| Vai trò tạm | Phần thí nghiệm chính | Công việc trọn pipeline | Review chéo |
|---|---|---|---|
| Thành viên 1 | UNSW-NB15 | Nguồn → dữ liệu → split/preprocessing → tất cả mô hình thuộc protocol → đánh giá → phân tích lỗi → báo cáo phần mình | Thành viên 2 kiểm tra cấu hình, kết quả và chứng cứ. |
| Thành viên 2 | CICIDS2017 chính thức | Nguồn → dữ liệu → split/preprocessing → tất cả mô hình thuộc protocol → đánh giá → phân tích lỗi → báo cáo phần mình | Thành viên 3 kiểm tra cấu hình, kết quả và chứng cứ. |
| Thành viên 3 | `IDS2025.xlsx` trong kho | Nguồn → xác minh provenance → dữ liệu → split/preprocessing → tất cả mô hình thuộc protocol → đánh giá → phân tích lỗi → báo cáo phần mình | Thành viên 1 kiểm tra cấu hình, kết quả và chứng cứ. |

Ưu điểm: mỗi người có phần nghiên cứu trọn vẹn, ba nguồn đều có người chịu trách nhiệm. Rủi ro: quy mô và độ khó các nguồn không đều; một người/máy có thể quá tải. Dựa trên benchmark pilot và quyền dữ liệu, nhóm có thể hỗ trợ cùng tính toán hoặc đổi người phụ trách. **Không mặc định** mọi người chỉ được tiếp cận một nguồn, cũng không mặc định họ đã chạy cả ba nguồn.

Dự kiến thêm một **lần tái lập chéo nhỏ**: một thành viên khác chạy lại một cấu hình trên cùng nguồn/split và đối chiếu theo tiêu chí nhóm chốt; việc review không thay thế pipeline chính của từng người. Trong cùng một nguồn, mọi mô hình dùng cùng split, định nghĩa nhãn và quy tắc lấy mẫu để so sánh. Tuy nhiên, kết quả trên các nguồn khác nhau không được xem là có cùng phân bố hay độc lập.

### Phương án B — Mỗi người chạy cả ba nguồn và pipeline đầy đủ

Tất cả thành viên chuẩn bị dữ liệu, huấn luyện các mô hình đã chọn, đánh giá và viết phân tích cho **cả ba nguồn**. Lần chạy với cùng cấu hình/split giúp đánh giá tái lập giữa máy; nếu mỗi người khảo sát một nhóm cấu hình/mô hình khác, phải định nghĩa trước phần giao nhau để vẫn có đối chứng công bằng. Chỉ nên chọn sau khi biết dung lượng, CPU/GPU, quyền Kaggle, thời gian và ngân sách; chi phí nhân lên và các máy có thể không đủ RAM.

**Chưa chốt A hay B**; không có căn cứ suy ra thành viên nào muốn/máy nào đủ chạy bộ nào. Khác biệt trong báo cáo thời gian giữa máy phải đi kèm cấu hình, không diễn giải như so sánh mô hình công bằng nếu khác phần cứng.

## 3. Phối hợp chung dù mỗi người làm đủ pipeline

- Cùng định nghĩa câu hỏi, dữ liệu, nhãn, model list, train/validation/test, chi phí FP/FN và tiêu chí chọn; một thành viên tổng hợp biên bản, cả ba review. **Người tổng hợp là vai trò điều phối bổ sung, không thay thế công việc pipeline.** Chưa gán người cụ thể.
- Công bố version/hash input, protocol, split manifest và config chung trước khi chạy. Mọi người kiểm tra hash; nếu các bản dữ liệu khác nhau phải ghi riêng và dừng đối chiếu trực tiếp.
- Mỗi thành viên chọn thiết bị phù hợp; thay đổi batch, thread, phiên bản hoặc sample phải ghi rõ. Những khác biệt ảnh hưởng thuật toán/dữ liệu phải được nhóm phê duyệt và không coi là benchmark giống nhau.
- Trao đổi theo run ID; mô tả file, hash, nguồn lưu được phép, người liên hệ, kết quả kiểm tra và blocker trong [mẫu bàn giao](MAU-BAN-GIAO.md). Không gửi dữ liệu nhạy cảm, token hoặc đường dẫn chỉ có trên một máy như thể cả nhóm truy cập được.
- Các thành viên cùng tổng hợp báo cáo: mỗi người chịu trách nhiệm phần kết quả của mình, một người điều phối ghép bản thảo và hai người còn lại review; phần tổng hợp phân biệt dữ liệu phụ thuộc và các môi trường chạy.

## 4. Mốc dự kiến — lịch chưa được chọn

### Nếu có 1–2 tuần

- Ngày 1–2: ba người chốt vai trò A/B, máy, giấy phép, giao thức, câu hỏi và kiểm dữ liệu.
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
