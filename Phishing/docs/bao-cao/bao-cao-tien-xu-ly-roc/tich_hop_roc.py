"""Insert the verified preprocessing experiment and two ROC figures into copies."""
from pathlib import Path
import json, shutil, zipfile
from docx import Document
from docx.shared import Inches

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'bao-cao-noi-dung-mau'
J=json.loads((HERE/'KET-QUA-TIEN-XU-LY-ROC.json').read_text())

def before(doc, anchor, text='', style=None):
    p=doc.add_paragraph(text,style)
    anchor._p.addprevious(p._p)
    return p

def heading(doc,text):
    matches=[p for p in doc.paragraphs if p.text==text]
    if len(matches)!=1:raise ValueError((text,len(matches)))
    return matches[0]

def figure(doc,anchor,name,caption):
    p=before(doc,anchor);p.alignment=1;p.add_run().add_picture(str(HERE/name),width=Inches(6.0))
    p=before(doc,anchor,caption);p.alignment=1

def table_results(doc,anchor):
    a={(x['source'],x['target'],x['model']):x for x in J['original_on_clean_test']}
    b={(x['source'],x['target'],x['model']):x for x in J['cleaned_on_clean_test']}
    t=doc.add_table(rows=1,cols=7);t.style='Table Grid'
    for c,txt in zip(t.rows[0].cells,['Train→test','Mô hình','N test','F1 gốc','F1 mới','AUC gốc','AUC mới']):c.text=txt
    for source,target in [('A','B'),('B','A')]:
        for model in ('RF','LinearSVC','CharCNN'):
            old=a[source,target,model];new=b[source,target,model]
            vals=[source+'→'+target,model,str(old['support'])]+[f"{v:.4f}" for v in (old['f1'],new['f1'],old['roc_auc'],new['roc_auc'])]
            for cell,v in zip(t.add_row().cells,vals):cell.text=v
    anchor._p.addprevious(t._tbl)

policy=[
 'Thử nghiệm bổ sung, tách biệt baseline gốc: dùng kiểm kê toàn cục để phát hiện miền đăng ký xuất hiện ở cả hai nguồn, sau đó loại toàn bộ dòng thuộc các miền đó ở cả A và B. Trên phần còn lại, giữ một URL chuẩn hóa cho mỗi nguồn; nếu xung đột nhãn thì dừng, không bỏ phiếu. Giữ nguyên phân vùng theo miền ban đầu; không đưa cùng miền giữa train, validation và test. Metadata nguồn/miền của toàn bộ tập chỉ phục vụ kiểm tra và loại trùng, không dùng nhãn hoặc score test để chọn mô hình.',
 'Trong 7.135 miền chung giữa A/B, loại 20.421 dòng A và 20.372 dòng B; tiếp tục loại lần lượt 469 và 1.031 bản sao URL chuẩn hóa trong từng nguồn. Còn A 213.513 dòng và B 95.157 dòng; miền chung giữa nguồn còn 0. Test A còn 31.781 dòng (18.885 benign, 12.896 phishing); test B còn 14.315 dòng (12.994 benign, 1.321 phishing). Loại toàn bộ miền chung là chính sách bảo thủ và làm thay đổi quần thể đánh giá; đây không phải kết quả của baseline gốc.',
 'Biểu diễn thử nghiệm bỏ scheme, cổng, path, query, fragment và định danh hostname: ánh xạ chữ thành a, số thành 0, giữ dấu chấm và gạch nối trong hostname rồi gắn scheme giả cố định. RF/LinearSVC tính 17 đặc trưng trên biểu diễn đó; CharCNN nhận chuỗi tương ứng. Điều này cố ý loại cả tín hiệu phishing hữu ích; độ dài, cấu trúc và tỷ lệ lớp vẫn có thể tiết lộ nguồn, do đó không bảo đảm triệt shortcut. Trên train A, 107.040/149.917 dòng rơi vào biểu diễn trùng giữa hai nhãn; train B là 43.276/66.503. Biểu diễn này chỉ là đối chứng thô, không đề xuất đưa vào vận hành.',
 'Scaler chỉ fit train; ngưỡng chọn trên validation nguồn. Cấu hình thử nghiệm: seed 42, RF 150 cây, LinearSVC, CharCNN một epoch; mỗi mô hình fit lại trên train đã lọc và được so với baseline gốc trên cùng các dòng test còn lại. Khác biệt gộp cả tập train, biểu diễn và ngưỡng; không thể gán hiệu ứng cho riêng bước loại trùng hay che đặc trưng. Không chọn phương án theo test; test đã được xem trước, cần nguồn độc lập và kiểm định lặp lại.'
]
roc_text='ROC dùng score thực của mô hình tái huấn luyện, không suy từ confusion matrix: xác suất phishing của RF, margin của LinearSVC, logit của CNN. Hash đầu vào, ngưỡng, confusion matrix, F1, ROC-AUC và AP của 12 ô được đối chiếu với baseline đã lưu. ROC/AUC tổng hợp mọi ngưỡng; F1 và FPR trong các bảng dùng ngưỡng chọn từ validation nguồn. Hai hình dùng test gốc, còn giữ duplicate cùng phân vùng, không phải test đã lọc. Test đã xem nên chỉ mang tính thăm dò.'
result=['Bảng dưới đối chiếu trên cùng test đã lọc; gốc dùng mô hình train trên dữ liệu và biểu diễn ban đầu, mới dùng train đã lọc và hostname che cấu trúc. Các chỉ số là tỷ lệ 0–1; N giống nhau trong từng cặp.',
 'Ví dụ A→B: RF F1 tăng 0,1747→0,4212, nhưng FPR vẫn 0,1678, cao hơn mục tiêu validation 0,01; không bảo đảm ngưỡng chuyển nguồn. Chiều B→A: RF F1 giảm 0,4596→0,4368. Trên test A cùng nguồn, RF F1 giảm 0,9894→0,6279 và CNN 0,9912→0,4096. Vì thế không thể kết luận phương pháp che thô tốt hơn toàn diện hoặc đã khử overfit.',
 'Số liệu thăm dò mới khác quần thể và pipeline của F1, ma trận nhầm lẫn và SHAP baseline trước đó; không thay thế chúng. Cần tập ngoài chưa dùng, báo PR-AUC/FPR/recall và khoảng bất định theo miền, đồng thời thử tách riêng từng bước tiền xử lý trước khi kết luận.' ]

for src,dest,method_anchor,roc_anchor,result_anchor in [
 ('Bao-cao-theo-mau-noi-dung-mau.docx','Bao-cao-theo-mau-tien-xu-ly-roc.docx','4.4. Cách chọn siêu tham số, mô hình và ngưỡng','5.2. Mô hình được chọn và độ tin cậy','7.2. Triển khai'),
 ('Bao-cao-chi-tiet-noi-dung-mau.docx','Bao-cao-chi-tiet-tien-xu-ly-roc.docx','3.4. Huấn luyện baseline, kiểm định và đối chứng','4.2. Kiểm định siêu tham số: so sánh cục bộ với baseline','4.5. Đe dọa đối với tính hợp lệ')]:
    doc=Document(PREV/src)
    for p in doc.paragraphs:
        if p.text.startswith('Character CNN chỉ có baseline chạy một epoch. Không thực hiện thêm tuning hay ablation CNN.'):
            p.text='Character CNN baseline chạy một epoch; không tuning CNN. Một đối chứng mới cũng huấn luyện CNN một epoch trên tập đã lọc và biểu diễn hostname che cấu trúc. Test A/B đã được xem nên các kết quả mang tính thăm dò, không phải xác nhận độc lập.'
        if p.text.startswith('Các thí nghiệm ablation và kiểm định siêu tham số chỉ áp dụng cho RF và LinearSVC.'):
            p.text='Các thí nghiệm ablation đặc trưng và kiểm định siêu tham số trước đây chỉ áp dụng cho RF và LinearSVC. Đối chứng mới huấn luyện cả CNN một epoch trên tập đã lọc và hostname che cấu trúc; không có tuning CNN. Test A/B đã được xem nên các phân tích sau đó chỉ mang tính thăm dò.'
        if p.text.startswith('Phần đã có trong tài liệu này là kết quả của @Thái trên A/B; chỉ có baseline CNN một epoch.'):
            p.text=p.text.replace('chỉ có baseline CNN một epoch','CNN baseline và đối chứng mới đều chạy một epoch')
    a=heading(doc,method_anchor);before(doc,a,'Tiền xử lý bảo thủ cho kiểm thử chéo — thử nghiệm riêng','Heading 3')
    for x in policy:before(doc,a,x)
    a=heading(doc,roc_anchor);before(doc,a,'ROC-AUC màu của baseline gốc','Heading 3');before(doc,a,roc_text)
    figure(doc,a,'roc-baseline-cung-nguon.png','ROC baseline gốc trên test cùng nguồn: A→A và B→B; đường liền train A, nét đứt train B.')
    figure(doc,a,'roc-baseline-cheo-nguon.png','ROC baseline gốc trên test chéo nguồn: A→B và B→A; đường liền train A, nét đứt train B.')
    a=heading(doc,result_anchor);before(doc,a,'Đối chiếu tiền xử lý trên cùng test đã lọc','Heading 3');before(doc,a,result[0]);table_results(doc,a)
    for x in result[1:]:before(doc,a,x)
    # Existing lists are manually maintained; insert entries without pretending to know pagination.
    if src.startswith('Bao-cao-theo-mau'):
        p=heading(doc,'DANH MỤC BẢNG');before(doc,p,'ROC baseline gốc cùng nguồn; ROC baseline gốc chéo nguồn — xem mục 5.1 (cập nhật số trang sau khi dàn trang).')
    doc.save(HERE/dest)

# Preserve the existing LaTeX layout and insert in main chapters, in a fresh copy.
latex=HERE/'latex';shutil.copytree(PREV/'latex',latex,dirs_exist_ok=True)
for n in ('roc-baseline-cung-nguon.png','roc-baseline-cheo-nguon.png'):shutil.copy2(HERE/n,latex/'hinh'/n)
tex=latex/'bao-cao.tex';s=tex.read_text()
s=s.replace('Character CNN chỉ có baseline chạy một epoch. Không thực hiện thêm tuning hay ablation CNN.', 'Character CNN baseline và đối chứng tiền xử lý mới đều chạy một epoch; không tuning CNN.')
s=s.replace('chỉ có baseline CNN một epoch', 'CNN baseline và đối chứng tiền xử lý mới đều chạy một epoch')
def escape(x):return x.replace('%',r'\%').replace('_',r'\_').replace('→',r'\ensuremath{\rightarrow}')
marker='\\section*{4.4. Cách chọn siêu tham số, mô hình và ngưỡng}'
assert s.count(marker)==1
s=s.replace(marker,'\\subsection*{Tiền xử lý bảo thủ cho kiểm thử chéo — thử nghiệm riêng}\n\n'+'\n\n'.join(map(escape,policy))+'\n\n'+marker)
marker='\\section*{5.2. Mô hình được chọn và độ tin cậy}'
assert s.count(marker)==1
figs='\\subsection*{ROC-AUC màu của baseline gốc}\n\n'+escape(roc_text)+'\n\n'
for name,caption in [('roc-baseline-cung-nguon.png','ROC baseline gốc trên test cùng nguồn'),('roc-baseline-cheo-nguon.png','ROC baseline gốc trên test chéo nguồn')]:
    figs+='\\begin{figure}[H]\n\\centering\n\\includegraphics[width=.95\\textwidth]{hinh/'+name+'}\n\\caption{'+caption+'}\n\\end{figure}\n\n'
s=s.replace(marker,figs+marker)
marker='\\section*{7.2. Triển khai}'
assert s.count(marker)==1
rows='\\begin{center}\n\\begin{tabular}{llrrrrr}\nTrain/test & Mô hình & N & F1 gốc & F1 mới & AUC gốc & AUC mới \\\\\n\\hline\n'
a={(x['source'],x['target'],x['model']):x for x in J['original_on_clean_test']};b={(x['source'],x['target'],x['model']):x for x in J['cleaned_on_clean_test']}
for source,target in [('A','B'),('B','A')]:
 for model in ('RF','LinearSVC','CharCNN'):
    old=a[source,target,model];new=b[source,target,model]
    rows+=f"{source}/{target} & {model} & {old['support']} & {old['f1']:.4f} & {new['f1']:.4f} & {old['roc_auc']:.4f} & {new['roc_auc']:.4f} \\\\\n"
rows+='\\end{tabular}\n\\end{center}\n'
s=s.replace(marker,'\\subsection*{Đối chiếu tiền xử lý trên cùng test đã lọc}\n\n'+escape(result[0])+'\n\n'+rows+'\n\n'+'\n\n'.join(map(escape,result[1:]))+'\n\n'+marker)
tex.write_text(s)
with zipfile.ZipFile(HERE/'Bao-cao-LaTeX-tien-xu-ly-roc.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(latex.rglob('*')):
    if p.is_file():z.write(p,p.relative_to(latex))
print('Finished creating two Word files and LaTeX ZIP')
