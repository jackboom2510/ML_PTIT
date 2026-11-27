# Bài tập lập trình: Phân cụm K-means và phân cụm phân cấp

Huấn luyện và so sánh các mô hình phân cụm K-means và phân cụm phân cấp. Giải thích cách việc chuẩn hóa thang đo đặc trưng, khởi tạo, tiêu chí liên kết và số lượng cụm ảnh hưởng đến các nhóm tìm được.

## Các bộ dữ liệu gợi ý

Chọn **một bộ dữ liệu thực tế** có **ít nhất 1.000 mẫu** và **ít nhất bốn đặc trưng dạng số**. Hoàn thành cả hai bài bằng cùng một tập quan sát và cùng các đặc trưng đã chọn.

| Bộ dữ liệu | Quy mô | Đặc trưng dạng số |
| --- | --- | --- |
| [Xác thực tiền giấy (Banknote Authentication)](https://archive.ics.uci.edu/dataset/267/banknote+authentication) | 1.372 mẫu | 4 đặc trưng dạng số |
| [Lúa gạo (Rice)](https://archive.ics.uci.edu/dataset/545/rice+cammeo+and+osmancik) | 3.810 mẫu | 7 đặc trưng dạng số |
| [Đậu khô (Dry Bean)](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset) | 13.611 mẫu | 16 đặc trưng dạng số |
| [Chất lượng rượu vang — Rượu vang trắng (Wine Quality — White Wine)](https://archive.ics.uci.edu/dataset/186/wine+quality) | 4.898 mẫu | 11 đặc trưng dạng số |
| [HTRU2](https://archive.ics.uci.edu/dataset/372/htru2) | 17.898 mẫu | 8 đặc trưng dạng số |
| [Nhận dạng quang học chữ số viết tay (Optical Recognition of Handwritten Digits)](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) | Tổng cộng 5.620 mẫu trong các tệp huấn luyện và kiểm tra được cung cấp | 64 đặc trưng ảnh dạng số |
| [Cường độ chịu nén của bê tông (Concrete Compressive Strength)](https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength) | 1.030 mẫu | 8 đặc trưng dạng số |
| [Tiếng ồn của cánh khí động (Airfoil Self-Noise)](https://archive.ics.uci.edu/dataset/291/airfoil+self+noise) | 1.503 mẫu | 5 đặc trưng dạng số |
| [Bào ngư (Abalone)](https://archive.ics.uci.edu/dataset/1/abalone) | 4.177 mẫu | 7 đại lượng đo dạng số |
| [Nhà máy điện chu trình hỗn hợp (Combined Cycle Power Plant)](https://archive.ics.uci.edu/dataset/294/combined+cycle+power+plant) | 9.568 mẫu; chỉ sử dụng một trang tính | 4 đặc trưng dạng số |

Mô tả bộ dữ liệu và giải thích lý do lựa chọn đặc trưng, cách tiền xử lý và cách thiết lập thực nghiệm. Chọn các phương án phù hợp với dữ liệu và giải thích các quyết định của bạn.

---

## Bài 1 — Phân cụm K-means (40 điểm)

Huấn luyện mô hình **KMeans** bằng scikit-learn. Khảo sát ảnh hưởng của việc chuẩn hóa thang đo đặc trưng, số lượng cụm và cách khởi tạo đến kết quả.

- Thử nghiệm với các giá trị **K** khác nhau. Sử dụng inertia (tổng bình phương khoảng cách từ các điểm đến tâm cụm tương ứng), điểm silhouette và các biểu đồ trực quan hóa cụm để giải thích lựa chọn của bạn.
- So sánh cách khởi tạo **ngẫu nhiên (random)** với **k-means++** và khảo sát độ ổn định qua nhiều lần chạy.
- Chọn hai đặc trưng dạng số để minh họa bằng các quan sát thực tế trong bộ dữ liệu. Thực hiện **một bước gán điểm vào cụm và một bước cập nhật tâm cụm bằng NumPy**. Trình bày kết quả gán cụm, các tâm cụm sau cập nhật và sự thay đổi của inertia. Giải thích vì sao các bước này không làm tăng giá trị hàm mục tiêu và vì sao sự hội tụ không bảo đảm tìm được nghiệm tối ưu toàn cục.

Bạn có thể sử dụng các mô hình có sẵn trong thư viện để huấn luyện; chỉ phần minh họa bước gán cụm và cập nhật tâm cụm bắt buộc phải sử dụng trực tiếp NumPy.

---

## Bài 2 — Phân cụm phân cấp và so sánh (60 điểm)

Huấn luyện mô hình **AgglomerativeClustering** bằng scikit-learn và so sánh cách phân nhóm của mô hình này với K-means ở Bài 1.

- So sánh các tiêu chí liên kết **single, complete, average và Ward**. Chọn các độ đo khoảng cách tương thích và giải thích lựa chọn của bạn.
- Vẽ biểu đồ cây phân cấp (dendrogram) cho ít nhất hai tiêu chí liên kết. Diễn giải độ cao tại các lần hợp nhất cụm và giải thích vị trí cắt cây.
- Khảo sát ảnh hưởng của tiêu chí liên kết và số lượng cụm đến kết quả. Thảo luận về độ nhạy với các điểm ngoại lai, hình dạng cụm và chi phí tính toán.

Thiết kế một phép so sánh công bằng giữa các phương pháp bằng các chỉ số đánh giá và cách trực quan hóa phù hợp. Nếu chi phí tính toán là vấn đề, bạn có thể sử dụng một tập con được chọn theo cách có thể tái lập; cần giải thích quy mô và cách chọn tập con đó.

Đưa vào một bảng so sánh tóm tắt các cấu hình, chất lượng phân cụm, kích thước các cụm và thời gian chạy. Diễn giải các cụm của phương án bạn ưu tiên dựa trên các đặc trưng gốc. Đề xuất một phương pháp dựa trên kết quả thu được, thảo luận các hạn chế của phương pháp đó và đánh giá mức độ hữu ích của các nhóm đối với bộ dữ liệu đã chọn.

---

## Phần mở rộng tùy chọn — Điền khuyết dữ liệu hoặc phát hiện ngoại lai (không tính điểm)

Chọn một ứng dụng trong bài giảng:

- **Điền khuyết dữ liệu:** Sử dụng thông tin cụm để ước lượng các giá trị bị thiếu. Thiết kế cách đánh giá bằng việc che đi các giá trị đã biết và so sánh phương pháp của bạn với một phương pháp cơ sở đơn giản.
- **Phát hiện ngoại lai:** Sử dụng khoảng cách đến các tâm cụm để xác định các quan sát bất thường. Giải thích cách tính điểm và lựa chọn ngưỡng, đồng thời diễn giải một số mẫu được đánh dấu là bất thường.

Lựa chọn và giải thích quy trình huấn luyện, đánh giá phù hợp với ứng dụng của bạn.

---

## Yêu cầu nộp bài

Nộp **một Jupyter notebook có thể chạy được cho mỗi bài**. Bao gồm mã nguồn, các biểu đồ quan trọng, bảng so sánh và phần giải thích ngắn gọn. Nêu rõ các câu hỏi thực nghiệm, giải thích lựa chọn phương pháp và cách đánh giá, đồng thời cung cấp nguồn dữ liệu cùng các chi tiết đủ để tái lập kết quả. Nếu thực hiện phần mở rộng tùy chọn, hãy đưa phần đó vào notebook thứ hai.
