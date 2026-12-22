# Báo cáo thực nghiệm URL phishing A/B

## Sản phẩm

- `Bao-cao-phan-loai-URL-phishing.docx`: bản Word chỉnh sửa được; có mục lục dạng field. Trong Microsoft Word, mở file, chọn **Ctrl+A → F9** để cập nhật mục lục, trường và số trang sau khi sửa.
- `Bao-cao-phan-loai-URL-phishing.pdf`: bản PDF 20 trang có mục lục, đánh số trang và các biểu đồ. PDF và DOCX được **tạo riêng từ cùng nội dung và số liệu** bởi script, không phải PDF render trực tiếp từ Word; cách dàn trang và một số câu giới thiệu trên bìa/trang đầu có thể khác. Nếu sửa Word, cần xuất lại PDF từ Word khi nộp.
- `hinh/01_...png` đến `09_...png`: chín hình tổng hợp dùng trong báo cáo. `hinh/logo-ptit.png` được trích từ bìa PDF mẫu do người dùng cung cấp; kiểm tra sự phù hợp và quyền sử dụng trước khi phát hành.
- `tao_bao_cao.py`: tạo hình, Word và PDF từ ba JSON kết quả tổng hợp hiện có; **không chạy lại huấn luyện và không đọc dataset**.
- `kiem_tra_bao_cao.py`: kiểm tra cấu trúc, các bảng dữ liệu, thông số tiêu biểu, ảnh và văn bản PDF/Word.

## Trước khi nộp

Bìa dùng nhận diện PTIT theo mẫu tham khảo; **cần xác nhận trường, khoa, môn, giảng viên, nhóm/lớp, MSSV, tháng/năm và phân công thực tế**. Tên ba thành viên theo ghi nhận đối chiếu trong workspace; vai trò TV1/TV2 là đề xuất, không khẳng định đã hoàn thành. Cập nhật mục lục Word và rà lại toàn bộ định dạng sau khi chỉnh sửa.

Đây là báo cáo kết quả thực nghiệm **TV3 trên hai nguồn A/B, 2×2**, không tuyên bố bao phủ toàn bộ bài làm của các thành viên khác hoặc dữ liệu thứ ba. Test đã từng được xem, một seed, CNN một epoch; chưa có xác nhận trên cohort độc lập. Bản báo cáo không chứa dataset hay danh sách URL/domain thô. Các JSON đầu vào là dữ liệu tổng hợp mà người dùng đã cho phép công khai; việc dùng/chia sẻ dataset gốc phải tuân thủ quyền và điều kiện của từng nguồn.

## Tái tạo (Python)

Cần các thư viện `numpy`, `matplotlib`, `python-docx`, `reportlab`; kiểm tra thêm dùng `pymupdf`. Các phiên bản đã dùng trong môi trường tạo báo cáo: `numpy 2.4.6`, `matplotlib 3.11.2`, `python-docx 1.2.0`, `reportlab 5.2.0`, `pymupdf 2.3`. PDF dùng font DejaVu Serif từ `/usr/share/fonts/truetype/dejavu/`; nếu máy khác có đường dẫn font khác, sửa phần đăng ký font trong script. Các JSON phải tồn tại tại `Phishing/du-an/thanh-vien/tv3-thai/ghi-chu/`, với nội dung tương ứng lần chạy đã báo cáo.

Từ thư mục gốc repo:

```bash
python -m pip install numpy==2.4.6 matplotlib==3.11.2 python-docx==1.2.0 reportlab==5.2.0 pymupdf==2.3
python Phishing/docs/bao-cao/bao-cao-cross-dataset/tao_bao_cao.py
python Phishing/docs/bao-cao/bao-cao-cross-dataset/kiem_tra_bao_cao.py
```

Script **ghi đè** DOCX, PDF và chín hình nên sao lưu các chỉnh sửa thủ công trước khi chạy. Nội dung phân tích và một số số liệu mô tả trong script dựa trên lần chạy đã chẩn đoán; không thay JSON khác rồi mặc định coi phần văn xuôi vẫn đúng. Script kiểm fingerprint nguồn JSON và các bất biến cơ bản, nhưng không thay thế việc review nội dung, quyền dữ liệu và xác minh trên dữ liệu/cấu hình mới. Để tái lập *huấn luyện* thay vì chỉ tạo báo cáo, xem `BAO-CAO-CHAN-DOAN-CHEO-DATASET.md` và các runner cùng thư mục TV3; cần cung cấp file đầu vào hợp lệ riêng tư.
