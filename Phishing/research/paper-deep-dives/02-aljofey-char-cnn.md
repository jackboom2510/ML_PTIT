# Aljofey et al. — CNN ký tự cho phishing URL

**Bài gốc:** Aljofey, Jiang, Qu, Huang & Niyigena (2020), *An Effective Phishing Detection Model Based on Character Level Convolutional Neural Network from URL*, Electronics 9(9), 1514, [DOI/toàn văn](https://www.mdpi.com/2079-9292/9/9/1514). **Tra cứu:** 2026-11-27. Đọc chính: thành viên 3 (CNN), thành viên 1–2 tham khảo RF/LR/XGBoost. Một nguồn chính; độ tin cậy vừa về báo cáo của tác giả, chưa tái lập.

## Bài toán và dữ liệu

Bài đề xuất phân loại phishing từ chuỗi URL mà không tải nội dung trang hoặc gọi dịch vụ ngoài. D1 do tác giả thu từ nhiều nguồn; D2–D4 lấy từ các corpus nghiên cứu trước, có PhishTank và các nguồn benign khác nhau. Tác giả nói loại URL lặp và không còn hoạt động, bỏ tiền tố `http://`, `https://`, `www.`, sau đó random split; việc lọc sống có thể tạo sai lệch chọn mẫu, và mô tả không chứng minh split tách registrable domain. Nhiều tập có thể chia sẻ nguồn PhishTank nên không mặc định độc lập. [§4.1](https://www.mdpi.com/2079-9292/9/9/1514#sec4dot1-electronics-09-01514).

## Phương pháp

Theo §3.2, URL thành chuỗi ký tự, pad/cắt đến L=200; phần mô tả nêu bảng chữ cái, UNK và one-hot, còn §3.2.2 mô tả embedding layer chuyển biểu diễn thưa thành dense, rồi **7 convolutional layers**, pooling, ba FC với dropout và softmax 2 lớp. Bài cũng có cách diễn đạt khác về số FC/UNK giữa các đoạn: cần kiểm sơ đồ/mã trước khi tái lập; không kết luận model chỉ dùng one-hot mà không có embedding. Đề xuất nhóm một Conv1D + global pooling đơn giản hơn nhiều, không gọi là bản tái lập của paper. [§3.2](https://www.mdpi.com/2079-9292/9/9/1514#sec3dot2-electronics-09-01514).

So sánh dùng bốn họ biểu diễn: character TF-IDF, character embedding, character counts, lexical thủ công; các classifier gồm NB, LR, RF, XGBoost, DNN và CNN nhưng không phải mọi classifier dùng cùng representation. Vì vậy khác biệt kết quả không cô lập được riêng ảnh hưởng thuật toán. [§§3.3–4.3](https://www.mdpi.com/2079-9292/9/9/1514).

## Kết quả và đánh giá phản biện

Tác giả báo accuracy CNN 95,02% D1, 98,58% D2, 95,46% D3 và 95,22% D4; tại §4.3 cùng bài viết 95,41% trên D3 nên tồn tại bất nhất, phải đối chiếu bảng gốc trước khi trích số D3. Trên D2, tác giả nêu batch 128, 20 epoch và 89 phút trong môi trường của họ; đây không phải ước lượng runtime của nhóm. Bài §4.2 ghi sai công thức TPR (mẫu số FP+TN) dù phần trước định nghĩa recall đúng: phải dùng TP/(TP+FN), không sao chép công thức sai. [§4](https://www.mdpi.com/2079-9292/9/9/1514#sec4-electronics-09-01514).

Random split không đo cross-dataset hoặc domain-disjoint, và giá trị cùng nguồn không bảo đảm chuyển nguồn; đối chiếu [Rashid et al.](https://doi.org/10.1016/j.comnet.2024.110398). Bài không chứng minh baseline CNN sẽ thắng ML nhóm; rủi ro URL bị cắt làm mất tín hiệu path/query.

## Cách dùng cho đồ án

TV3 đề xuất URL → tokenizer cố định hoặc học train-only → PAD/UNK → embedding → Conv1D → pooling → binary head; chọn chiều dài, regularization, checkpoint bằng source train/val. Báo truncation trên test nhưng không dùng số test để sửa cutoff. Tất cả model dùng chung test manifest; CNN và RF khác representation phải nói rõ. Multi-kernel hoặc nhánh lexical là mở rộng chốt trước test, báo cả bản cơ bản; test đã dùng phát triển phải thay test độc lập. [Protocol nhóm](../../docs/PHAN-CONG-VA-MO-HINH.md). Code tác giả chưa xác minh/không chạy; hyperparameter gốc là gợi ý chứ không bảo đảm hợp nguồn nhóm.
