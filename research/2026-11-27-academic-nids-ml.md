---
topic: "Phát hiện xâm nhập mạng bằng học máy"
type: academic
date: 2026-11-27
status: "Nghiên cứu sơ bộ; đang phỏng vấn để chốt phạm vi"
---

# Nghiên cứu sơ bộ: Phát hiện xâm nhập mạng bằng học máy

## Cập nhật quyết định ngày 2026-11-27

Người dùng xác nhận benchmark và phân tích lỗi là hướng chính; so sánh trong từng bộ, kiểm thử chuyển bộ chỉ khi chứng minh được tương thích. Đề xuất Autoencoder + XGBoost chưa được người dùng xác nhận. Nhóm có ba thành viên, cấu hình máy khác nhau; phân công và điều kiện thực hiện còn chờ thống nhất. Yêu cầu bổ sung phương pháp ML ngoài học phần, một phương pháp học sâu và sử dụng **cả ba nguồn**: UNSW-NB15, CICIDS2017 chính thức và tệp `IDS2025.xlsx` địa phương. Hai nguồn cuối có quan hệ dẫn xuất theo mô tả của Mendeley nhưng chưa xác minh được danh tính tệp trong kho; không coi chúng là các bộ độc lập. Cần khảo sát nguồn gốc, quan hệ và nguy cơ trùng lặp trước khi so sánh. Kế hoạch triển khai theo tài nguyên và thời hạn: [phương án triển khai](2026-11-27-ke-hoach-trien-khai.md). Các lựa chọn chi tiết vẫn đang phỏng vấn; chưa chốt giao thức và chưa chạy thí nghiệm.

> **Mục tiêu theo yêu cầu:** sử dụng tối thiểu hai bộ dữ liệu tự tìm, tổng hợp kiến thức đã học, phân tích kết quả và lỗi; xem xét kiến thức ML mới; cuối cùng thực nghiệm và viết báo cáo đầy đủ cấu trúc. Các quyết định bên dưới chỉ là đề xuất, chưa được người dùng phê duyệt. **Chưa huấn luyện mô hình, chưa có kết quả thực nghiệm.**
>
> **Phương pháp:** khảo sát tài liệu có sẵn trong kho, nội dung trích xuất từ thư mục slide học phần do người dùng cung cấp, trang công bố dữ liệu và bài báo gốc. Truy cập các nguồn web ngày 2026-11-27. Do môi trường không hỗ trợ sub-agent, việc khảo sát được thực hiện bằng tìm kiếm và đọc nguồn, không phải nghiên cứu phân tán bởi nhiều agent. Đây là bản làm việc, không tự nhận là tổng quan hệ thống bao quát toàn bộ tài liệu.

## 1. Tóm tắt và kiến nghị sơ bộ

1. **Một hướng có giá trị:** nghiên cứu các bộ phân loại học máy cho dữ liệu luồng mạng, đồng thời phân tích báo động giả, bỏ sót và độ tin cậy của cách đánh giá, thay vì chỉ tìm mô hình có accuracy cao nhất. Hai bộ ứng viên là UNSW-NB15 và một bộ thuộc họ CICIDS2017. Việc chọn cụ thể chờ thống nhất và kiểm chứng nguồn gốc.
2. **Kiến thức học phần đã đọc được:** logistic regression, KNN, mô hình xác suất/Gaussian Naive Bayes, cây quyết định/Random Forest, SVM và đánh giá mô hình. Bài giảng đánh giá đề cập chia train/validation/test, F1, ROC/PR, cross-validation, rò rỉ và bootstrap. [Slides học phần do người dùng cung cấp](https://drive.google.com/drive/folders/1xRwjdp-c8Za_SeDZ9d-6JPuIPhCsVkXO) (nguồn học phần; một số lần trích xuất bị giới hạn, không suy diễn toàn bộ nội dung).
3. **Chất lượng dữ liệu quan trọng hơn việc hứa điểm cao:** hai nghiên cứu độc lập nêu vấn đề xây dựng luồng, gán nhãn và bắt gói ở CICIDS2017; không được suy ra các lỗi đó đã được sửa ở mọi biến thể. [Engelen và cộng sự (2021)](https://intrusion-detection.distrinet-research.be/WTMC2021/Resources/wtmc2021_Engelen_Troubleshooting.pdf); [Lanvin và cộng sự (2022/2023)](https://hal.science/hal-03775466/file/CRiSIS_2022_Maxime_Lanvin.pdf) (nguồn nghiên cứu gốc; mức tin cậy cao cho kết luận có vấn đề ở bộ gốc, không phải cho từng bản dẫn xuất).
4. **Cần phân biệt thực nghiệm trên hai bộ và chuyển mô hình giữa hai bộ:** chạy train/test độc lập trên từng bộ đáp ứng câu hỏi so sánh trong bộ; kiểm thử chéo train bộ A → test bộ B chỉ có nghĩa sau khi đối chiếu ngữ nghĩa, đơn vị và quy trình trích xuất đặc trưng. Không mặc định ghép hai bảng theo tên cột. [Cantone và cộng sự (2024)](https://arxiv.org/abs/2402.10974); [Sarhan và cộng sự](https://arxiv.org/pdf/2101.11315v1).
5. **Phần mở rộng nên khả thi và có đối chứng:** XGBoost phù hợp benchmark nhưng đã được nêu như lựa chọn trong assignment gradient boosting, không nên tính là chắc chắn ngoài học phần. Có thể khảo sát thêm foundation model cho dữ liệu bảng TabPFN trên mẫu huấn luyện bị giới hạn, với cùng chia dữ liệu và ngân sách so sánh; không khẳng định phương pháp nào thắng trước khi chạy. [Hollmann và cộng sự, Nature (2025)](https://www.nature.com/articles/s41586-024-08328-6). Chọn phương án sau khi biết nguồn lực và mục tiêu.

## Cập nhật khảo sát các phương án đã công bố

Xem [tổng quan các phương án NIDS đã công bố](2026-11-27-cac-phuong-an-da-cong-bo.md): so sánh công trình gốc trên UNSW-NB15/CICIDS2017 về stacking, XGBoost–neural network, autoencoder + XGBoost, CNN và Transformer, cùng giới hạn protocol và các hướng khả thi. Đây là tài liệu bổ sung, các phương án vẫn chờ lựa chọn và chưa tái lập.

## 2. Đối chiếu tài liệu người dùng và mẫu báo cáo

### Mẫu ưu tiên

Chọn **Dương Đỗ Nhuận, _Phát hiện xâm nhập mạng sử dụng học máy_, luận văn thạc sĩ PTIT, 2020**, tệp trong kho `phat_hien_xam_nhap_mang_su_dung_hoc_may_luan_van_thac_sy_ky_Z22w9mixgSOydH_035903.pdf`, làm **mẫu cấu trúc nội dung**, vì cùng cơ sở đào tạo, cùng hướng NIDS/ML, có phần mở đầu, nền tảng, phương pháp, hai bộ dữ liệu, thực nghiệm, nhận xét, kết luận và tài liệu tham khảo. Đã đọc trang bìa và mục lục trang PDF 9–10. Đây là luận văn tham khảo, **không chứng minh đây là mẫu trình bày chính thức hiện hành cho học phần**. Chỉ tham khảo bố cục, không sao chép nội dung hay số liệu.

Đối chiếu thêm `Báo cáo Bài Tập Lớn_ Phát Hiện Xâm Nhập Mạng Sử Dụng Machine Learning - ANH NINH - Studocu.pdf`: báo cáo học phần có mở đầu, lý thuyết, mô hình, dữ liệu và kết quả; nguồn thứ cấp này hữu ích để xem mức độ chi tiết nhưng không thay thế bài báo gốc hoặc quy định chính thức. `Vi FactCheck/13402-HoaT.pdf` là nghiên cứu fact-checking tiếng Việt, không phải nghiên cứu NIDS; có thể tham khảo cách tổ chức phương pháp/đánh giá, không dùng làm bằng chứng về xâm nhập mạng.

Hai bài sẵn có có giá trị đối chiếu: [Lawal và cộng sự (2025)](https://journals.nipes.org/index.php/jstrissue/article/view/2217) so sánh RF, SVM, KNN, logistic và XGBoost trên CSE-CIC-IDS2018; [Lê Anh Quân và cộng sự (2025)](https://ctujsvn.ctu.edu.vn/index.php/ctujsvn/article/view/6658) nghiên cứu nhiều mô hình học sâu trên UNSW-NB15. Kết quả công bố chỉ ứng với dữ liệu, chia tập, tiền xử lý và tài nguyên của từng nghiên cứu; không phải kết quả của đề tài này và không thể so sánh trực tiếp nếu giao thức khác nhau.

### Bố cục đề xuất cho sản phẩm cuối

- Trang bìa, tóm tắt, lời cảm ơn/cam đoan **khi được yêu cầu**, mục lục, danh mục viết tắt, hình và bảng.
- Mở đầu: bối cảnh, mục tiêu, câu hỏi nghiên cứu, đối tượng, phạm vi, đóng góp và bố cục.
- Chương 1: nền tảng NIDS, các công trình liên quan, khoảng trống và các hạn chế benchmark.
- Chương 2: hai bộ dữ liệu, nguồn gốc, định nghĩa nhãn, đặc trưng, chất lượng và kiểm tra quyền sử dụng.
- Chương 3: phương pháp ML, quy trình tiền xử lý, chia tập, điều chỉnh, thước đo và phương án tái lập.
- Chương 4: cấu hình và kết quả thực nghiệm **thực tế**, so sánh, độ bất định, phân tích FP/FN và lớp hiếm, tác động của lựa chọn thiết kế.
- Kết luận, giới hạn, hướng phát triển; tài liệu tham khảo học thuật; phụ lục cấu hình, mã và hướng dẫn tái lập.

Nếu giảng viên cung cấp quy định hoặc mẫu cụ thể, mẫu đó được ưu tiên hơn đề xuất này. Chưa có căn cứ khẳng định bắt buộc trình bày theo một quy cách hành chính cụ thể.

## 3. Các bộ dữ liệu ứng viên

### UNSW-NB15 — bộ độc lập thứ nhất

Trang chính thức UNSW mô tả dữ liệu lưu lượng hợp thành trong môi trường kiểm thử, chín nhóm tấn công, bốn tệp CSV tổng 2.540.044 dòng và hai tệp chia sẵn gồm 175.341 dòng train, 82.332 dòng test. Đây là **các phần của cùng một bộ**, không tính là hai dataset độc lập. Hướng dẫn của tác giả cho phép sử dụng học thuật và yêu cầu dẫn các công trình liên quan; cần đọc quyền sử dụng trước khi tải, chia sẻ hoặc sử dụng thương mại. [UNSW Research](https://research.unsw.edu.au/projects/unsw-nb15-dataset); [Moustafa & Slay (2015), bài gốc](https://ieeexplore.ieee.org/abstract/document/7348942) (tệp bài gốc cũng có trong kho `UNSW-NB15 network data set.pdf`). Trang trường đại học là nguồn chính cho mô tả; chưa xác minh tải được các CSV trong môi trường này.

**Điểm cần kiểm tra:** schema cụ thể của các tệp train/test, phân bố từng nhãn và tính trùng lặp; loại `id` và đảm bảo không đưa đồng thời `label`/`attack_cat` vào đặc trưng theo định nghĩa đích. Cần đánh giá tách riêng: tập chia sẵn của tác giả là một protocol, không mặc định là đánh giá theo thời gian.

### CICIDS2017 và tệp `IDS2025.xlsx` — họ dữ liệu ứng viên thứ hai

[UNB/CIC](https://www.unb.ca/cic/datasets/ids-2017.html) mô tả CICIDS2017 gồm lưu lượng trong môi trường thử nghiệm trong năm ngày tháng 7/2017, với dữ liệu PCAP và đặc trưng luồng. Thời điểm tạo và ngữ cảnh kiểm thử là giới hạn khi nói về đe dọa hiện nay; tên của bản xuất bản sau không làm dữ liệu gốc trở thành lưu lượng thu thập năm 2025.

Kiểm tra trực tiếp file `IDS2025.xlsx` trong repository: một sheet tên `sample_91830_without_text_field`, 91.830 dòng dữ liệu, 79 cột đặc trưng và cột nhãn `newLabel`. Giá trị nhãn: Normal 26.185; Dos/DDos 26.066; PortScan 25.409; Brute Force 10.201; Web Attack 2.067; Botnet ARES 1.873; Infiltration 29. Có 177 ô chuỗi `Infinity` và 77 ô chuỗi `NaN` ở hai cột Q/R. SHA-256 của tệp trong kho: `d9f1d15abb54c80ade4efd264edd3a65821b72ec9619f0a64c8ebb7587134544`. Đây là kết quả quan sát trực tiếp trên tệp địa phương, không phải số liệu thực nghiệm mô hình.

Trang công bố [Panigrahi & Borah, IDS2025, Mendeley Data, version 1](https://data.mendeley.com/datasets/pkskt3fv3v/1) giới thiệu một dataset dẫn xuất từ CICIDS2017, gộp nhãn và ghi giấy phép CC BY 4.0; trang liệt kê tệp trùng tên `IDS2025.xlsx`. **Chưa so khớp checksum hoặc nội dung file tải từ nguồn**, nên chưa thể khẳng định tệp trong kho đúng phiên bản đó. Mô tả trang có chỗ chưa nhất quán: còn placeholder tổng số dòng và nói tới các CSV theo ngày, trong khi danh mục tệp công bố hiển thị một XLSX. Trang cũng mô tả loại bỏ giá trị thiếu, trong khi file địa phương có `NaN`/`Infinity` dạng chuỗi. Vì thế phải xác minh bản gốc, cách lấy mẫu, gộp nhãn và các phép biến đổi, không coi nhãn “cân bằng/cải tiến” là đảm bảo dữ liệu sạch.

**Tác động đến thiết kế:** 29 mẫu Infiltration khiến kết quả từng lớp rất bất ổn; tệp không có cột thời gian hoặc mã nhóm rõ ràng theo header đã xem, do đó chưa thể chia theo thời gian/nhóm thực sự từ tệp này. Không coi thứ tự dòng là thời gian nếu không có bằng chứng. Nếu cần thử nghiệm theo ngày, cần quay về nguồn có metadata và kiểm tra tính khả thi.

### Các lựa chọn dự phòng

Một lựa chọn mới hơn là [MAWIFlow](https://arxiv.org/html/2506.17041v1), benchmark do nhóm tác giả tạo từ MAWILab với các mẫu khác năm, hữu ích cho bài toán trôi theo thời gian; đây là bản preprint cần kiểm tra trạng thái xuất bản, khả năng tải, nhãn bất thường và tài nguyên trước khi chọn. [Mondragon và cộng sự (2025)](https://link.springer.com/article/10.1007/s10489-025-06422-4) cung cấp benchmark so sánh 14 bộ và mã/phan chia, là nguồn lựa chọn và đối chiếu thêm. Không gộp các phiên bản hoặc tập con của cùng nguồn như thể chúng độc lập.

## 4. Cơ sở học phần và phương án mô hình

Từ nội dung slide đã trích xuất: `Slide3.pdf` trình bày logistic regression; `Slide4-KNN.pdf` trình bày KNN và ảnh hưởng chuẩn hóa, khoảng cách, k; `Slide5-Prob-model.pdf` có phân loại Gaussian/Naive Bayes; `Slide6-RandomForest.pdf` có cây quyết định và bootstrap/chọn đặc trưng; `Slide7-SVM.pdf` trình bày SVM tuyến tính và kernel; `Model-assessment.pdf` trình bày tập độc lập, CV, F1, ROC/PR và khoảng bootstrap. Nguồn: [thư mục slide học phần](https://drive.google.com/drive/folders/1xRwjdp-c8Za_SeDZ9d-6JPuIPhCsVkXO). Một số slide được trích xuất có giới hạn; kết luận này chỉ dựa trên phần đọc được.

Một ma trận ứng viên khả thi gồm baseline dự đoán lớp đa số, logistic regression, Gaussian NB, decision tree/Random Forest, SVM tuyến tính và KNN. Không nhất thiết phải chạy đầy đủ mọi mô hình nếu chi phí lớn: KNN có chi phí dự đoán theo tập huấn luyện, SVM kernel có thể khó mở rộng; nếu lấy mẫu phải báo cáo rõ và giữ so sánh công bằng. Dùng cùng định nghĩa nhãn, tách tập và protocol cho các mô hình; mã hóa biến phân loại và chuẩn hóa phù hợp từng mô hình.

**Boosting và mở rộng:** XGBoost là một ứng viên thực dụng để so với RF, logistic, SVM, nhưng đã xuất hiện như lựa chọn trong assignment gradient boosting nên không mặc định là ngoài học phần; TabPFN là hướng nền tảng mô hình bảng mới hơn nhưng nghiên cứu Nature 2025 tập trung vào dữ liệu nhỏ đến vừa và benchmark tới 10.000 mẫu, không chứng minh hiệu quả hoặc tính khả thi tự động trên dữ liệu NIDS hàng trăm nghìn dòng. Nếu thử, cần giới hạn mẫu train theo quy tắc định trước, kiểm tra tài nguyên, phiên bản, giấy phép và không so sánh bất công với baseline dùng nhiều dữ liệu hơn. [Hollmann và cộng sự (2025)](https://www.nature.com/articles/s41586-024-08328-6) (một nguồn chính; ứng dụng cụ thể trên đề tài chưa được xác minh).

## 5. Đề xuất giao thức đánh giá — chưa chốt

**Nhiệm vụ:** dự kiến phân loại nhị phân Normal/Attack là trọng tâm có thể so sánh giữa hai bộ; phân loại nhiều lớp thực hiện riêng theo nhãn của từng bộ, không đánh đồng cùng tên tấn công nếu chưa đối chiếu định nghĩa. Kết quả nhị phân không chứng minh phát hiện chính xác từng họ hay tấn công chưa từng thấy.

**Chia tập và tránh rò rỉ:** giữ test độc lập, chỉ lựa chọn mô hình và ngưỡng trên validation/CV của train; mọi phép học từ dữ liệu như imputation, scaling, one-hot, chọn đặc trưng và resampling được fit riêng trong train từng fold. Tập validation/test giữ phân bố gốc của bản dữ liệu đang đánh giá; nếu bản thân dataset đã lấy mẫu/cân bằng, vẫn không đồng nghĩa phân bố thực tế. Lập quy tắc kiểm tra trùng bản ghi và xung đột nhãn, thống kê ảnh hưởng, phòng mẫu giống hệt lọt qua tập khác; tránh tùy tiện xóa mọi mẫu trùng vốn có thể đại diện lưu lượng lặp lại. Dùng group/time split khi có metadata đáng tin cậy; nếu không, công bố hạn chế của split ngẫu nhiên.

**Độ đo:** nhị phân báo cáo ma trận nhầm lẫn, precision, recall, F1, FPR, ROC-AUC và average precision/đường PR với tỉ lệ dương tính; đa lớp bổ sung macro-F1, weighted-F1, recall/F1 và support theo lớp. Chọn ngưỡng bằng validation theo tiêu chí được thống nhất, không dùng test để chỉnh. Báo cáo thời gian, cỡ mẫu và cấu hình máy; xem xét bootstrap có điều kiện theo đơn vị độc lập phù hợp, không trình bày khoảng tin cậy theo dòng như thể các flow phụ thuộc là độc lập.

**Phân tích lỗi:** đánh giá FP và FN theo lớp, kiểu lưu lượng, confidence và nhóm/phiên nếu có; so sánh các mô hình trên cùng mẫu, kiểm tra nhãn hoặc đặc trưng nghi proxy khi có bằng chứng. Phân tích lỗi chỉ đưa ra giả thuyết về nguyên nhân nếu không có dữ liệu bổ trợ, không biến dự đoán sai thành bằng chứng khẳng định nhãn sai.

**Mở rộng cross-dataset:** xây dựng bảng định nghĩa, đơn vị và nguồn trích xuất của từng đặc trưng tương ứng; loại các cột định danh/proxy và các đặc trưng không tương thích; ánh xạ nhãn nhị phân có tài liệu. Fit toàn bộ tiền xử lý trên bộ nguồn, không học từ nhãn test bộ đích; báo cáo cùng-dataset trên cùng tập đặc trưng để làm đối chứng. Việc dùng tiền xử lý thích nghi không giám sát ở đích, nếu có, là một protocol riêng phải ghi rõ. Nếu không đủ ngữ nghĩa/đơn vị hoặc tài nguyên, bỏ thí nghiệm chuyển bộ và báo cáo lý do, không tuyên bố đã đo generalization.

Các cảnh báo này phù hợp với nghiên cứu [Engelen và cộng sự (2021)](https://intrusion-detection.distrinet-research.be/WTMC2021/Resources/wtmc2021_Engelen_Troubleshooting.pdf), [Lanvin và cộng sự (2022/2023)](https://hal.science/hal-03775466/file/CRiSIS_2022_Maxime_Lanvin.pdf) và [Cantone và cộng sự (2024)](https://arxiv.org/abs/2402.10974). Tác giả Cantone báo cáo chênh lệch lớn giữa kiểm thử cùng bộ và chuyển bộ trong các dataset nghiên cứu của họ; không mặc định cùng mức suy giảm sẽ xảy ra cho cặp dữ liệu dự kiến ở đây. [Elangovan và cộng sự (2026)](https://www.mdpi.com/1999-5903/18/4/194) nghiên cứu thêm chuyển miền và thời gian; kết quả gắn với protocol và bốn bộ của bài đó.

## 6. Giới hạn và thông tin chưa xác minh

- Mẫu luận văn PTIT đã lựa chọn là mẫu tham khảo, không phải khẳng định về mẫu chính thức cho học phần; báo cáo cuối phải tuân theo quy định của giảng viên nếu có.
- Nguồn gốc chính xác của `IDS2025.xlsx`, sampling, các sửa lỗi và checksum của file công bố chưa được xác nhận. Không có giả định là file địa phương tương đương một phiên bản chính thức.
- Chưa tải/đọc tệp CSV UNSW trong môi trường hiện tại; trang dữ liệu được đọc, nhưng tính khả dụng đường tải cần kiểm chứng khi triển khai.
- Chưa kiểm chứng đầy đủ ngữ nghĩa tương thích giữa đặc trưng của hai bộ, nên chưa cam kết thí nghiệm train A/test B.
- Máy sandbox quan sát ngày 2026-11-27 có 2 CPU, khoảng 3,85 GiB RAM, không thấy `nvidia-smi`; đây không phản ánh máy riêng của người dùng và tài nguyên có thể thay đổi. Chưa benchmark thời gian thực tế.
- Nghiên cứu các slide dựa trên văn bản trích xuất; một số lần trả về bị cắt, nên không khẳng định đã phân tích toàn bộ trang của từng tài liệu.
- Không có mô hình, kết quả, đồ thị hoặc kết luận hiệu năng thực nghiệm của đề tài trong bản này. Các lựa chọn phạm vi, nguồn lực và phương pháp vẫn cần người dùng xác nhận thông qua các vòng phỏng vấn.

## 7. Danh mục tài liệu chính

Ngày truy cập 2026-11-27; các liên kết cung cấp nguồn gốc của thông tin đã dùng, không đồng nghĩa mọi kết luận của từng bài đã được tái lập.

1. Dương Đỗ Nhuận (2020), _Phát hiện xâm nhập mạng sử dụng học máy_, luận văn thạc sĩ kỹ thuật PTIT. Bản trong kho: `phat_hien_xam_nhap_mang_su_dung_hoc_may_luan_van_thac_sy_ky_Z22w9mixgSOydH_035903.pdf`.
2. Moustafa, N. & Slay, J. (2015), _UNSW-NB15: A Comprehensive Data Set for Network Intrusion Detection Systems_, MilCIS. [IEEE](https://ieeexplore.ieee.org/abstract/document/7348942); [trang dữ liệu UNSW](https://research.unsw.edu.au/projects/unsw-nb15-dataset).
3. Sharafaldin, I., Lashkari, A. H. & Ghorbani, A. A. (2018), _Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization_, ICISSP. [Bài gốc](https://www.scitepress.org/Papers/2018/66398/66398.pdf); [trang CICIDS2017](https://www.unb.ca/cic/datasets/ids-2017.html).
4. Panigrahi, R. & Borah, S. (2025), _IDS2025 (Balanced Intrusion Detection Evaluation Dataset)_, version 1. [DOI: 10.17632/pkskt3fv3v.1](https://data.mendeley.com/datasets/pkskt3fv3v/1). Chưa xác nhận tệp địa phương trùng phiên bản.
5. Engelen, G., Rimmer, V. & Joosen, W. (2021), _Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study_. [Bài của nhóm tác giả](https://intrusion-detection.distrinet-research.be/WTMC2021/Resources/wtmc2021_Engelen_Troubleshooting.pdf).
6. Lanvin, M. và cộng sự (2022/2023), _Errors in the CICIDS2017 Dataset and the Significant Differences in Detection Performances It Makes_, CRiSIS. [HAL, gồm DOI và toàn văn](https://hal.science/hal-03775466/file/CRiSIS_2022_Maxime_Lanvin.pdf).
7. Cantone, M., Marrocco, C. & Bria, A. (2024), _On the Cross-Dataset Generalization of Machine Learning for Network Intrusion Detection_, IEEE Access. [Bản tác giả và thông tin DOI](https://arxiv.org/abs/2402.10974).
8. Mondragon, J. C. và cộng sự (2025), _Advanced IDS: a comparative study of datasets and machine learning algorithms for network flow-based intrusion detection systems_, Applied Intelligence. [DOI: 10.1007/s10489-025-06422-4](https://link.springer.com/article/10.1007/s10489-025-06422-4).
9. Lê Anh Quân và cộng sự (2025), _Giải pháp phát hiện xâm nhập mạng sử dụng mô hình học sâu_, Tạp chí Khoa học Đại học Cần Thơ. [DOI: 10.22144/ctujos.2025.093](https://ctujsvn.ctu.edu.vn/index.php/ctujsvn/article/view/6658).
10. Hollmann, N. và cộng sự (2025), _Accurate predictions on small data with a tabular foundation model_, Nature. [DOI: 10.1038/s41586-024-08328-6](https://www.nature.com/articles/s41586-024-08328-6).
11. Elangovan, R. và cộng sự (2026), _Cross-Dataset Temporal and Semantic Generalization of Intrusion Detection Models for the Future Internet_, Future Internet. [DOI: 10.3390/fi18040194](https://www.mdpi.com/1999-5903/18/4/194).
12. Schraven, J. và cộng sự (2025), _MAWIFlow Benchmark: Realistic Flow-Based Evaluation for Network Intrusion Detection_. [arXiv preprint](https://arxiv.org/html/2506.17041v1).
