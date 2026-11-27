# Thuật ngữ đề tài

## Hệ thống phát hiện xâm nhập mạng (NIDS)

Hệ thống theo dõi lưu lượng mạng để phát hiện và cảnh báo các hoạt động đáng ngờ hoặc tấn công.

## Phân loại trong từng bộ dữ liệu

Đánh giá một mô hình trên dữ liệu kiểm thử thuộc cùng bộ dữ liệu với dữ liệu huấn luyện, theo cách chia và quy trình được công bố rõ ràng.

- **Không nhầm với:** Kiểm thử chuyển bộ dữ liệu. Kết quả trong cùng bộ không tự chứng minh mô hình hoạt động tốt trên bộ khác hoặc mạng thực tế.

## Kiểm thử chuyển bộ dữ liệu

Huấn luyện mô hình bằng một bộ dữ liệu và đánh giá trên bộ khác, sau khi xác minh đặc trưng và nhãn có ngữ nghĩa tương thích.

## Báo động giả (false positive)

Lưu lượng bình thường bị mô hình dự đoán là tấn công trong bài toán phát hiện nhị phân.

## Bỏ sót tấn công (false negative)

Lưu lượng tấn công bị mô hình dự đoán là bình thường trong bài toán phát hiện nhị phân.

## Ba nguồn dữ liệu đã chọn

UNSW-NB15, dữ liệu CICIDS2017 do CIC/UNB công bố và tệp `IDS2025.xlsx` hiện có trong kho. Trang công bố IDS2025 mô tả dữ liệu dẫn xuất từ CICIDS2017, nhưng sự tương đương của tệp địa phương với bản công bố chưa được xác minh. Không mặc định ba nguồn là ba tập mẫu độc lập.
