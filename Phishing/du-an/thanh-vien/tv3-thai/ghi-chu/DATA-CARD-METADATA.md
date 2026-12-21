# Kiểm tra metadata nguồn A/B — chưa kiểm file

**Trạng thái:** chỉ thông tin do đơn vị phát hành mô tả. Chưa tải, đọc hoặc xác minh dataset; không coi số mẫu hay nhãn dưới đây là thống kê của nhóm. Phạm vi hai dataset đã được người dùng chọn, không làm C.

## A — PhiUSIIL

- Nguồn chính thức: [UCI dataset 967](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset).
- Card công bố `PhiUSIIL_Phishing_URL_Dataset.csv`, có URL; 235.795 mẫu, 100.945 phishing, 134.850 legitimate; **0 = phishing, 1 = legitimate**. Quy đổi theo mapping này chỉ sau khi kiểm file thực.
- Card công bố giấy phép CC BY 4.0; ghi công và kiểm điều kiện nội dung bên thứ ba trước khi lưu/chia sẻ trên Kaggle.
- Cột khác được mô tả lấy từ HTML hoặc derived: chỉ dùng raw URL và nhãn; trích lexical từ URL, không lấy các feature đã tính sẵn.
- Chưa có hash từ file gốc đã tải hay schema thực tế. Môi trường agent không kết nối trực tiếp được UCI để tải ZIP; yêu cầu người dùng cung cấp file từ nguồn chính thức hoặc gắn riêng lên Kaggle.

## B — URL-Phish v2

- [Card Mendeley v2](https://data.mendeley.com/datasets/65z9twcx3r/2); [metadata API của bản v2](https://data.mendeley.com/public-api/datasets/65z9twcx3r). API nêu DOI `10.17632/65z9twcx3r.2`, tên `Dataset.csv`, kích thước 15.149.338 bytes và SHA-256 **do nguồn công bố** `d68b3cd0648dcf9c775347416ad1a8995e8a025921fbe3871ca6158d4db3c3a1`.
- Metadata nêu 116.600 mẫu, 100.000 benign, 16.600 phishing; `0 = benign, 1 = phishing`, cột `url`, `dom`, `tld` và một cột nhãn. Tên chính xác cột nhãn và phân bố phải kiểm file; không dùng các feature có sẵn.
- API nguồn nêu **CC BY 4.0**, có thể cần xin thêm phép với nội dung được chỉ rõ của bên thứ ba. Phải ghi attribution, giấy phép và điều kiện trước khi chia sẻ, gắn Kaggle private hoặc xử lý file.
- Metadata [v1](https://data.mendeley.com/public-api/datasets/65z9twcx3r?version=1) mô tả 111.660 mẫu, khác v2; phản hồi hiện không có mục `files`, nên **không thể xác định qua phản hồi này liệu hai bản có cùng file hay không**. Kiểm hash và thống kê tệp v2, nếu khác metadata thì dừng, không tự gọi đúng v2.

## Gate còn thiếu

1. File chính thức, hash, schema, mapping thực, số bản ghi và vấn đề quyền nội dung bên thứ ba.
2. Audit lỗi và xung đột nhãn, URL/domain trùng toàn nguồn; quy tắc xử lý đã review.
3. Manifest toàn A/B theo registrable domain (bao gồm private suffix) và kiểm các partition, số lớp; khóa protocol và budget/threshold.
4. Model/kiểm thử và cơ chế khóa test/sign-off; lưu riêng dữ liệu nhạy cảm và output. Không truy cập URL, DNS hay HTML.
