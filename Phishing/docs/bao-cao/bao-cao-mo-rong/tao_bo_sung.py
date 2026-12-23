from pathlib import Path
import json,shutil,zipfile
from docx import Document
from docx.shared import Pt,Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
P=Path(__file__).resolve().parent; R=P.parent; notes=R.parents[1]/'du-an/thanh-vien/tv3-thai/ghi-chu'
d=json.loads((notes/'KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text())
texts=[
('h','PHỤ LỤC MỞ RỘNG 1. CƠ SỞ LÝ THUYẾT VÀ KÝ HIỆU'),
('p','Xét tập học D = {(xᵢ, yᵢ)}ᵢ₌₁ⁿ, trong đó xᵢ là đặc trưng URL hoặc chuỗi ký tự, yᵢ ∈ {0,1}; 0 là lành tính, 1 là phishing. Mô hình cho điểm s(x); dự đoán 1 khi s(x) ≥ τ và 0 nếu ngược lại. τ được chọn trên validation nguồn rồi cố định trước khi đo test, không phải là xác suất đối với mọi mô hình.'),
('s','1.1. Ma trận nhầm lẫn và chỉ số'),
('p','Hàng là nhãn thật, cột là nhãn dự đoán: [[TN, FP], [FN, TP]]. TP là phishing phát hiện đúng; FN là phishing bỏ lọt; FP là URL lành bị cảnh báo nhầm; TN là URL lành nhận đúng. N = TP + TN + FP + FN.'),
('e','Accuracy = (TP + TN)/N; Precision = TP/(TP + FP); Recall = TP/(TP + FN).'),
('e','F1 = 2·Precision·Recall/(Precision + Recall) = 2TP/(2TP + FP + FN).'),
('e','FPR = FP/(FP + TN); Specificity = TN/(TN + FP).'),
('p','Chỉ số so sánh chính là F1 của lớp phishing, không phải macro-F1. Các tỷ số có mẫu bằng 0 được quy ước 0 trong pipeline. F1 cân bằng precision và recall nhưng không nêu trực tiếp số cảnh báo nhầm; do đó luôn đọc thêm FPR và số lượng TN, FP, FN, TP, nhất là khi tỷ lệ lớp thay đổi.'),
('s','1.2. Chuẩn hóa và Logistic Regression'),
('e','zᵢⱼ = (xᵢⱼ − μⱼ)/σⱼ;  pᵢ = σ(wᵀzᵢ+b) = 1/(1+exp(−wᵀzᵢ−b)).'),
('e','L(w,b) = −(1/n) Σᵢ [yᵢ log pᵢ + (1−yᵢ) log(1−pᵢ)] + λ‖w‖²₂/2.'),
('p','μⱼ, σⱼ là trung bình và độ lệch chuẩn đặc trưng j tính trên train; các tập khác chỉ biến đổi bằng tham số train. w là trọng số, b là hệ số chặn, σ là sigmoid, λ ≥ 0 kiểm soát phạt L2. Công thức này là một quy ước mục tiêu phổ biến; hệ số phạt và xử lý b phụ thuộc thư viện. Logistic Regression chỉ là lý thuyết tham khảo, không phải một baseline mới ở các hình sau.'),
('s','1.3. SVM tuyến tính'),
('e','min₍w,b₎ ½‖w‖²₂ + C Σᵢ max(0, 1 − tᵢ(wᵀzᵢ+b))²,   tᵢ = 2yᵢ − 1.'),
('p','tᵢ ∈ {−1,+1}; w và b xác định siêu phẳng; hạng bình phương là squared hinge loss, C > 0 điều khiển đánh đổi biên và lỗi. Đây là dạng nguyên lý; cấu hình mặc định/điều chuẩn intercept phụ thuộc thư viện. Baseline LinearSVC dùng StandardScaler fit trên train và decision_function làm điểm; margin không phải xác suất.'),
('s','1.4. Cây quyết định và Random Forest'),
('e','Gini(Q) = 1 − Σₖ pₖ²;  ΔG = Gini(Q) − (Nᴸ/N)Gini(Qᴸ) − (Nᴿ/N)Gini(Qᴿ).'),
('e','p̂RF(1|x) = (1/T) Σₜ₌₁ᵀ p̂ₜ(1|x).'),
('p','Q là nút chứa N mẫu, pₖ là tỷ lệ lớp k; Qᴸ, Qᴿ chứa Nᴸ, Nᴿ mẫu sau phép chia. ΔG càng lớn thì giảm tạp chất càng nhiều. T là số cây; p̂ₜ là tỷ lệ lớp 1 ở lá của cây t; RF trung bình đầu ra cây. n_estimators quy định T; max_depth giới hạn độ sâu; min_samples_leaf ràng buộc số mẫu ở lá; max_features hạn chế số đặc trưng xét mỗi phép chia. Tăng độ phức tạp có thể gây quá khớp; không đồng nhất cấu hình baseline với mô hình đã tuning.'),
('s','1.5. Character CNN và hàm mất mát'),
('e','hₖ,ᵢ = ReLU(Σⱼ₌₀ʳ⁻¹ Σ𝒅 Wₖ,ⱼ,𝒅 Eᵢ₊ⱼ,𝒅 + bₖ);   gₖ = maxᵢ hₖ,ᵢ;   s = vᵀg + c.'),
('e','ℓ(s,y) = log(1 + exp(s)) − y·s.'),
('p','E là ma trận embedding ký tự; r là độ rộng kernel; Wₖ,bₖ là trọng số và bias bộ lọc k; max-pooling lấy cực đại trên các vị trí hợp lệ; v,c tạo logit s. Hàm ℓ là binary cross-entropy viết theo logit, trong thực thi dùng dạng số ổn định. Baseline thực tế: embedding 32, 64 bộ lọc kích thước 3, dropout 0,2, Adam 0,001, 1 epoch; chiều dài cắt theo phân vị 95 train nguồn và không quá 256. Không suy ra CNN đã được tối ưu đầy đủ.'),
('s','1.6. Chọn ngưỡng, CV và AP'),
('e','τ* ∈ argmaxτ Recallval(τ), với FPRval(τ) ≤ 0,01.'),
('p','Trong baseline, ngưỡng được chọn trên validation của nguồn huấn luyện với ràng buộc FPR; số lượng nhóm âm phải đạt điều kiện tối thiểu. Ngưỡng cố định áp dụng cho cả test cùng nguồn và test nguồn còn lại. F1 là chỉ số báo cáo chính, KHÔNG phải mục tiêu chọn ngưỡng này. Với RF/SVC tuning ở phân tích riêng, group 3-fold CV dùng average precision (AP), không phải F1. AP tổng hợp precision theo các bước tăng recall; các kết quả tuning và baseline không được trộn.'),
('s','1.7. Giải thích SHAP'),
('e','f(x) = φ₀ + Σⱼ φⱼ(x);  φⱼ = Σₛ⊆F\\{j} [|S|!(M−|S|−1)!/M!]·[vₓ(S∪{j})−vₓ(S)].'),
('p','F có M đặc trưng; S là tập con không chứa j; vₓ(S) là đầu ra theo quy tắc bộ giải thích khi biết S; φ₀ là nền và φⱼ là đóng góp của đặc trưng j. Hình SHAP dùng 200 dòng validation cân bằng nhân tạo, không đại diện tỷ lệ lớp; RF giải thích xác suất đầu ra, SVC giải thích margin nên không so trực tiếp độ lớn và không suy luận nhân quả.'),
('h','PHỤ LỤC MỞ RỘNG 2. EDA VÀ BIỂU ĐỒ KẾT QUẢ BASELINE'),
('p','Nguồn A: PhiUSIIL; nguồn B: URL-Phish v2. Số liệu là aggregate của thí nghiệm baseline, seed 42, theo KET-QUA-CHAN-DOAN-CHEO-DATASET.json và KET-QUA-SHAP-VA-EDA-DAC-TRUNG.json trong ghi-chú/tv3-thai. Phân chia theo nhóm và chính sách lọc đã ghi trong báo cáo gốc. Không có URL hoặc điểm từng dòng trong hình.'),
('i','eda-phan-bo-nhan.png|Hình PL.1. Số dòng benign/phishing sau lọc theo nguồn và phân vùng; số hiển thị trên cùng mỗi cột là số phishing.'),
('p','B có ít phishing hơn benign. Vì tỷ lệ lớp khác nhau giữa nguồn và phân vùng, không thể xem F1 giữa hai test là so sánh hoàn toàn đồng nhất. Train/validation/test có mục đích khác nhau; không dùng test làm dữ liệu học hoặc chọn ngưỡng.'),
('i','eda-do-dai-url.png|Hình PL.2. Độ dài URL trên train: Q1, trung vị và Q3 của từng nhóm. Đoạn là khoảng tứ phân vị, không phải toàn bộ phân phối.'),
('p','Trung vị phishing dài hơn benign trên cả hai nguồn (A: 34 so với 27; B: 38 so với 26 ký tự). Đây là mô tả kết hợp theo nguồn và nhãn, không chứng minh quan hệ nhân quả hoặc bảo đảm tổng quát hóa.'),
('i','f1-train-a.png|Hình PL.3. F1 lớp phishing của RF, LinearSVC và CharCNN baseline: train A, test A/B; ngưỡng riêng chọn ở validation A.'),
('i','f1-train-b.png|Hình PL.4. F1 lớp phishing của các baseline: train B, test A/B; ngưỡng riêng chọn ở validation B.'),
('p','Train A cho F1 nội nguồn khoảng 98,65–99,16%, nhưng trên test B chỉ khoảng 16,61–16,91%; train B cho F1 nội nguồn 54,56–82,89%, trên test A khoảng 42,42–59,27%. Đây là kết quả thăm dò trên các test đã quan sát; không kết luận chênh lệch có ý nghĩa thống kê hoặc CNN tốt nhất sau huấn luyện đầy đủ.'),
('p','Ngưỡng validation A: RF 0,138435; LinearSVC −0,690851; CNN −3,838659. Ngưỡng validation B: RF 0,673333; LinearSVC 0,153253; CNN −0,157055. RF là điểm xác suất dự đoán, SVC là margin, CNN là logit; không so trực tiếp các ngưỡng khác thang.'),
('i','cm-rf-a-a.png|Hình PL.5. RF baseline train A, test A; ngưỡng 0,138435. Hàng nhãn thật, cột dự đoán; phần trăm chuẩn hóa theo hàng.'),
('i','cm-rf-a-b.png|Hình PL.6. RF baseline train A, test B; cùng ngưỡng 0,138435 chọn trên validation A.'),
('p','RF A→B có 14.042 FP trên 15.053 URL lành (FPR khoảng 93,28%), dù bắt được 1.408/1.433 phishing; F1 thấp do nhiều cảnh báo nhầm. Độ lệch nguồn có thể góp phần nhưng không quy kết nguyên nhân chỉ từ biểu đồ.'),
('i','cm-rf-b-a.png|Hình PL.7. RF baseline train B, test A; ngưỡng 0,673333. Hàng nhãn thật, cột dự đoán; phần trăm chuẩn hóa theo hàng.'),
('i','cm-rf-b-b.png|Hình PL.8. RF baseline train B, test B; cùng ngưỡng 0,673333 chọn trên validation B.'),
('p','RF B→A bỏ lọt 9.445/13.738 phishing, cho thấy chiều chuyển nguồn ngược có kiểu lỗi khác với A→B. Bốn ma trận là của baseline RF, không phải RF đã chọn siêu tham số. Các phân tích bổ sung được thực hiện sau khi test đã được quan sát nên chưa phải đánh giá xác nhận độc lập.'),
('h','PHỤ LỤC MỞ RỘNG 3. KHUNG DÀNH CHO CÁC THÀNH VIÊN KHÁC'),
('p','Các mục dưới đây cố ý để trống. Người phụ trách bổ sung bằng chứng và tự xác nhận; không xem đây là kết quả đã thực hiện.'),
('s','3.1. Bảng phân công'),
('p','Thành viên / MSSV: ____________________  Công việc: ____________________  Trạng thái / bằng chứng: ____________________'),
('p','Thành viên / MSSV: ____________________  Công việc: ____________________  Trạng thái / bằng chứng: ____________________'),
('p','Thành viên / MSSV: ____________________  Công việc: ____________________  Trạng thái / bằng chứng: ____________________'),
('s','3.2. Mẫu cho từng phần thực nghiệm chưa thực hiện'),
('p','Người thực hiện: __________  Thuật toán và mục tiêu: __________  Nguồn dữ liệu / phiên bản: __________  Nhãn dương: __________'),
('p','Cách làm sạch, chống trùng/rò rỉ và chia train/validation/test: __________  Số dòng từng lớp: __________  Seed/môi trường: __________'),
('p','Tiền xử lý chỉ fit train: __________  Không gian siêu tham số/CV/tiêu chí chọn: __________  Cách chọn ngưỡng: __________'),
('p','F1 lớp phishing: ______  Precision: ______  Recall: ______  FPR: ______  TN/FP/FN/TP: ______  Nguồn tệp hoặc mã tái lập: ______'),
('p','[Để trống hình EDA, hình so sánh F1, ma trận nhầm lẫn và giải thích mô hình khi có dữ liệu thật.]'),
('p','Nhận xét, hạn chế, đối chứng công bằng và hướng tiếp theo: __________________________________________________'),
('s','3.3. Tích hợp hệ thống / demo / kết luận chung'),
('p','Người phụ trách: __________  Kiến trúc / luồng dữ liệu: __________  Kiểm thử / minh chứng: __________  Hình giao diện nếu có: __________'),
('p','Rủi ro triển khai, quyền riêng tư và phương án theo dõi dữ liệu mới: __________  Kết luận chung sau khi đối chiếu tất cả thành viên: __________'),
('p','Ghi chú bàn giao: cập nhật mục lục/danh mục hình/số trang sau khi nhóm dàn trang; rà soát thông tin trang bìa, nguồn số liệu và quyền chia sẻ trước khi nộp.')]

def populate(doc):
 doc.add_page_break()
 for kind,value in texts:
  if kind in ('h','s'):
   p=doc.add_paragraph();p.paragraph_format.keep_with_next=True;r=p.add_run(value);r.bold=False;r.font.size=Pt(14 if kind=='h' else 13)
  elif kind=='i':
   f,cap=value.split('|');p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(P/'hinh'/f),width=Cm(13));q=doc.add_paragraph(cap);q.alignment=WD_ALIGN_PARAGRAPH.CENTER
  else:
   p=doc.add_paragraph(value);p.paragraph_format.line_spacing=1.5
  if kind!='i':
   for r in p.runs:r.font.name='Times New Roman';r.bold=False
   if kind=='e':p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 return doc
for source,dest in [(R/'bao-cao-theo-mau-tieuluan/Bao-cao-phishing-theo-mau-Tieuluan-co-bieu-do.docx',P/'Bao-cao-theo-mau-mo-rong.docx'),(R/'bao-cao-chi-tiet-shap/Bao-cao-chi-tiet-EDA-SHAP-co-bieu-do.docx',P/'Bao-cao-chi-tiet-mo-rong.docx')]:
 doc=populate(Document(source));doc.save(dest);print(dest,len(doc.inline_shapes),len(doc.tables))
# Một bản LaTeX mới, không ghi đè dự án đã bàn giao.
import importlib.util
spec=importlib.util.spec_from_file_location('original',R/'bieu-do-shap/tao_phien_ban.py'); original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
L=P/'bao-cao-latex-mo-rong';(L/'hinh').mkdir(parents=True,exist_ok=True)
for f in (R/'bao-cao-latex/hinh').glob('*'):shutil.copy2(f,L/'hinh'/f.name)
for f in (P/'hinh').glob('*.png'):shutil.copy2(f,L/'hinh'/f.name)
maths=iter([
r'\mathrm{Accuracy}=\frac{TP+TN}{N},\quad\mathrm{Precision}=\frac{TP}{TP+FP},\quad\mathrm{Recall}=\frac{TP}{TP+FN}',
r'F_1=\frac{2\,\mathrm{Precision}\,\mathrm{Recall}}{\mathrm{Precision}+\mathrm{Recall}}=\frac{2TP}{2TP+FP+FN}',
r'\mathrm{FPR}=\frac{FP}{FP+TN},\quad\mathrm{Specificity}=\frac{TN}{TN+FP}',
r'z_{ij}=\frac{x_{ij}-\mu_j}{\sigma_j},\quad p_i=\sigma(w^\top z_i+b)=\frac{1}{1+e^{-(w^\top z_i+b)}}',
r'L(w,b)=-\frac1n\sum_i[y_i\log p_i+(1-y_i)\log(1-p_i)]+\frac{\lambda}{2}\lVert w\rVert_2^2',
r'\min_{w,b}\;\frac12\lVert w\rVert_2^2+C\sum_i\max(0,1-t_i(w^\top z_i+b))^2,\quad t_i=2y_i-1',
r'G(Q)=1-\sum_k p_k^2,\quad\Delta G=G(Q)-\frac{N^L}{N}G(Q^L)-\frac{N^R}{N}G(Q^R)',
r'\hat p_{RF}(1\mid x)=\frac1T\sum_{t=1}^T\hat p_t(1\mid x)',
r'h_{k,i}=\operatorname{ReLU}(\sum_{j=0}^{r-1}\sum_d W_{k,j,d}E_{i+j,d}+b_k),\quad g_k=\max_i h_{k,i},\quad s=v^\top g+c',
r'\ell(s,y)=\log(1+e^s)-ys',
r'\tau^*\in\arg\max_{\tau}\;\mathrm{Recall}_{val}(\tau),\quad\mathrm{FPR}_{val}(\tau)\le 0.01',
r'f(x)=\varphi_0+\sum_j\varphi_j(x),\quad\varphi_j=\sum_{S\subseteq F\setminus\{j\}}\frac{|S|!(M-|S|-1)!}{M!}[v_x(S\cup\{j\})-v_x(S)]'])
out=[]
for kind,v in texts:
 if kind=='h':out.extend([r'\chapter*{'+original.esc(v)+'}',r'\addcontentsline{toc}{chapter}{'+original.esc(v)+'}'])
 elif kind=='s':out.append(r'\section*{'+original.esc(v)+'}')
 elif kind=='e':out.append(r'\['+next(maths)+r'\]')
 elif kind=='i':
  name,caption=v.split('|');out.append(original.figure(name,caption))
 else:out.append(original.prose(v)+'\n')
try:next(maths);raise AssertionError('Unused math')
except StopIteration:pass
src=(R/'bao-cao-latex/bao-cao.tex').read_text();assert src.count(r'\end{document}')==1
(L/'bao-cao.tex').write_text(src.replace(r'\end{document}','\n'.join(out)+'\n'+r'\end{document}'))
(L/'README.md').write_text((R/'bao-cao-latex/README.md').read_text()+'\nBản mở rộng giữ sáu hình SHAP, bổ sung tám hình EDA/F1/confusion matrix, lý thuyết và khung cộng tác. Chưa được biên dịch trong môi trường tạo tài liệu.\n')
with zipfile.ZipFile(P/'Bao-cao-phishing-LaTeX-mo-rong.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(L.rglob('*')):
  if f.is_file():z.write(f,Path('bao-cao-latex-mo-rong')/f.relative_to(L))
print('LaTeX:',len(list((L/'hinh').glob('*.png'))),'hình; ZIP test:',zipfile.ZipFile(P/'Bao-cao-phishing-LaTeX-mo-rong.zip').testzip())
