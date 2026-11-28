# Bản PDF của chín bài trong Research Atlas

Thư mục này là danh mục nguồn và giấy phép, **chưa chứa PDF**. Môi trường thực hiện lần này đọc được nội dung qua công cụ duyệt web nhưng không tải được tệp nhị phân trực tiếp từ các máy chủ xuất bản, nên chưa thể đưa PDF vào Git. Các link có thể thay đổi hoặc bị chặn theo mạng/tài khoản. Repo ML_PTIT là private; mỗi thành viên cần được cấp quyền GitHub để đọc các file nằm trong repo.

## Các bản có thể tải từ nguồn gốc và chia sẻ theo CC BY 4.0

Các bản sau có thông tin giấy phép công khai cho phép phân phối lại, với điều kiện ghi công, dẫn giấy phép, nêu thay đổi (nếu có) và kiểm tra quyền với nội dung bên thứ ba. Chỉ lưu đúng bản nêu dưới đây, giữ nguyên PDF; không suy giấy phép này cho phiên bản khác.

| STT | Bài và phiên bản | PDF nguồn gốc | Căn cứ giấy phép |
|---|---|---|---|
| 01 | Mia, Derakhshan & Pritom (2024), arXiv v2, *Can Features for Phishing URL Detection Be Trusted Across Diverse Datasets?* | [PDF](https://arxiv.org/pdf/2411.09813v2) | [Trang arXiv v2](https://arxiv.org/abs/2411.09813v2), CC BY 4.0 |
| 02 | Aljofey et al. (2020), *An Effective Phishing Detection Model Based on Character Level Convolutional Neural Network from URL*, Electronics 9(9), 1514. DOI 10.3390/electronics9091514 | [PDF](https://www.mdpi.com/2079-9292/9/9/1514/pdf) | [Bài gốc](https://www.mdpi.com/2079-9292/9/9/1514), CC BY 4.0 |
| 03 | Rashid et al. (2024), *Phishing URL detection generalisation using Unsupervised Domain Adaptation*, Computer Networks 245, 110398. DOI 10.1016/j.comnet.2024.110398 | [PDF](https://www.sciencedirect.com/science/article/pii/S1389128624002305/pdfft?pid=1-s2.0-S1389128624002305-main.pdf) | [Bài gốc](https://www.sciencedirect.com/science/article/pii/S1389128624002305), CC BY 4.0 |
| 04 | Linh & Hung (2025), *A feature-engineered dataset of benign and phishing URLs for machine learning and large language models evaluation*, Data in Brief 63, 112162. DOI 10.1016/j.dib.2025.112162 | [PDF](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552964/pdf/main.pdf) | [Bài gốc tại PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552964/), CC BY 4.0 |

Giấy phép chung: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Lưu nguyên bản, không sửa đổi; thông tin tác giả và nguồn nêu ở bảng trên. Hình/bảng có bản quyền bên thứ ba có thể có điều kiện riêng.

Trên máy có kết nối tới các trang nguồn, có thể dùng Python 3 chạy:

```bash
python3 Phishing/research/reference-pdfs/download_open_pdfs.py
```

Script chỉ tải bốn bản trong bảng, kiểm tra dấu hiệu tệp PDF, không ghi đè file đã có và báo lỗi riêng từng URL. File được tải về máy chạy script, **không tự commit hoặc upload**. Kiểm tra bằng trình đọc PDF trước khi thêm vào repo; nếu bị chặn, hãy tải thủ công từ link trong bảng và cung cấp file qua Arena để xử lý tiếp.

## Các bài chưa có bản được phép lưu vào repo

| STT | Bài | Truy cập để đọc | Vì sao chưa lưu PDF |
|---|---|---|---|
| 05 | Prakongsin & Kanjanasurat (2025) | [HTML ACM](https://dl.acm.org/doi/10.1145/3760622.3760637) | HTML đã xem; chưa xác minh được giấy phép phân phối PDF cụ thể. |
| 06 | Le et al. (2018), URLNet | [arXiv v2 PDF](https://arxiv.org/pdf/1802.03162v2) | arXiv ghi giấy phép phân phối không độc quyền cho arXiv; chưa xác minh quyền đăng lại của bên thứ ba. |
| 07 | Champa et al. (2026), Battling Phish | [Abstract ACM](https://dl.acm.org/doi/10.1145/3748522.3779846) | Chưa lấy/kiểm được toàn văn và quyền phân phối. |
| 08 | Alam et al. (2024), E2Phish | [Abstract IEEE](https://ieeexplore.ieee.org/abstract/document/10899721) | IEEE yêu cầu đăng nhập hoặc mua để xem tiếp; chưa xác minh quyền phân phối. |
| 09 | Grinsztajn et al. (2022) | [arXiv v1 PDF](https://arxiv.org/pdf/2207.08815v1) | arXiv ghi giấy phép phân phối không độc quyền cho arXiv; chưa xác minh quyền đăng lại của bên thứ ba. |

Bản mở để đọc không tự động cho phép đăng lại. Có thể bổ sung khi tìm được bản khác có giấy phép thích hợp hoặc được tác giả/nhà xuất bản cho phép. Không vượt paywall hay thay thế bằng tài liệu của bài khác.
