"""Build report copies with evidence-grounded dataset rationale and complete metrics.

Reads earlier aggregate JSON only. Model-comparison tables are reconstructed
from the original experiment records; their displayed earlier values are
validated before replacement. No test-driven model selection is performed.
"""
from pathlib import Path
import json,re,shutil,zipfile
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'bao-cao-tien-xu-ly-roc'
DATA=HERE.parents[2]/'du-an/thanh-vien/tv3-thai/ghi-chu'
# HERE.parents[2] is Phishing/docs, hence parent is Phishing
if not DATA.exists():raise RuntimeError(DATA)

def load(n):return json.loads((DATA/n).read_text(encoding='utf-8'))
base=load('KET-QUA-CHAN-DOAN-CHEO-DATASET.json')['results']
tuned=load('KET-QUA-KIEM-DINH-SIEU-THAM-SO.json')['results']
abl=load('KET-QUA-ABLATION-VALIDATION.json')['cells']
comp=load('KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json')['cells']
clean=json.loads((PREV/'KET-QUA-TIEN-XU-LY-ROC.json').read_text(encoding='utf-8'))

def index(rows, fields):
 out={}
 for x in rows:
    key=tuple(x[k] for k in fields)
    if key in out:raise ValueError(('duplicate key',key))
    out[key]=x
 return out
B=index(base,('source','target','model'))
T=index([r for r in tuned if r['partition']=='test'],('source','target','model','variant'))
V=index([r for r in abl if r['status']=='ok'],('source','target','model','view'))
C=index([r for r in comp if r['status']=='ok'],('source','target','model','view'))
G=index(clean['original_on_clean_test'],('source','target','model'))
N=index(clean['cleaned_on_clean_test'],('source','target','model'))
METRICS=['f1','precision','recall','fpr','roc_auc','average_precision']
HEADER=['Mô hình','Train → đích','Cấu hình','F1','P','R','FPR','ROC-AUC','AP']

DATA_RATIONALE=[
 'Lý do chọn: PhiUSIIL (A) và URL-Phish v2 (B) đều cung cấp chuỗi URL và nhãn nhị phân phishing/benign. Sau ánh xạ nhãn về 1 phishing, 0 benign, cùng một bộ trích xuất URL-only và cùng quy trình huấn luyện có thể chạy theo hai chiều A→B và B→A. Đây là điều kiện so sánh cùng bài toán, không chứng minh nhãn hai nguồn có chất lượng hoặc thời điểm tương đồng.',
 'Đặc điểm chung quan sát trên train gốc, sau lọc URL không hỗ trợ: cả hai nguồn đều có hai lớp và có thể tính cùng 17 đặc trưng lexical. Phishing có URL trung vị dài hơn benign: A 34 so với 27 ký tự, B 38 so với 26; hostname trung vị A 22 so với 19, B 20 so với 16. Tỷ lệ URL có chữ số ở phishing/benign tương ứng A 47,27%/2,65% và B 57,50%/4,26%. Đây là chênh lệch mô tả trong từng nguồn, không chứng minh mọi phishing dài hay có chữ số.',
 'Khác biệt có thể gây shortcut: trên train A, HTTPS xuất hiện ở 100% benign và 48,53% phishing; ở B là 34,84% benign và 92,52% phishing — chiều liên hệ với nhãn đảo ngược. Path rỗng ở A benign là 100% nhưng B benign khoảng 10,99%; path khác rỗng và khác / ở phishing là A 25,64%, B 54,42%. Query ở phishing là A 5,89%, B 14,89%. Các tỷ lệ là theo dòng trong từng nhóm nguồn–nhãn, không phải theo miền; mô tả trên dữ liệu baseline gốc còn trùng.',
 'Khác biệt tỷ lệ lớp cũng làm thay đổi precision/F1: train A có 71.320/165.882 phishing (42,99%), train B 13.085/82.995 (15,77%); test A 13.738/33.898 (40,53%), test B 1.433/16.486 (8,69%). Vì thế khi so F1 giữa đích, báo kèm precision, recall và cỡ mẫu; không diễn giải toàn bộ chênh lệch là do mô hình hoặc domain shift.',
 'Kết luận về tính phù hợp: hai bộ đủ tương đồng về đầu vào và nhãn để khảo sát chuyển nguồn, đồng thời khác nhau về phân bố cấu trúc để phép thử có ý nghĩa. Tuy nhiên 595 URL chuẩn hóa và 7.135 miền đăng ký cùng xuất hiện trong cả hai nguồn; chia miền toàn cục giữ một miền trong một phân vùng, nhưng baseline còn duplicate trong phân vùng. Đối chứng bảo thủ sau đó loại các miền chung và trùng trong nguồn, đổi quần thể test; cả hai kết quả phải được ghi riêng. Chưa xác nhận độc lập xuất xứ, giai đoạn, chiến dịch hoặc tính đại diện; không gọi kết quả là kiểm định độc lập hay chứng minh tổng quát cho mọi nguồn.'
]
FEATURES=[
 ('url_length','Số ký tự toàn URL; mô tả độ dài tổng thể, nhạy với cách ghi và cắt chuỗi.'),
 ('host_length','Số ký tự hostname đã phân tích; phản ánh độ dài tên miền/subdomain, không chứng minh giả mạo.'),
 ('path_length','Số ký tự path; đo phần sau hostname, phân biệt path rỗng và /.'),
 ('query_length','Số ký tự query, không gồm dấu ? phân cách; có thể phản ánh tham số nhưng cũng phụ thuộc cách thu thập.'),
 ('digits','Số ký tự thỏa isdigit trên toàn URL; không chỉ đếm số trong hostname.'),
 ('letters','Số ký tự thỏa isalpha trên toàn URL; có thể tương quan mạnh với độ dài.'),
 ('dot','Số dấu chấm trong toàn URL; có thể phản ánh cấu trúc nhiều thành phần, không phải số subdomain chính xác.'),
 ('hyphen','Số dấu gạch nối trong toàn URL; cách đặt tên và path đều có thể ảnh hưởng.'),
 ('underscore','Số dấu gạch dưới trong toàn URL; có thể xuất hiện trong đường dẫn hoặc tham số.'),
 ('slash','Số dấu / trên toàn URL, bao gồm hai dấu trong ://; nhạy với dấu / cuối và chuẩn hóa nguồn.'),
 ('question','Số dấu ? trên toàn URL; gợi ý phân cách query nhưng không đồng nhất với độ dài query.'),
 ('equal','Số dấu = trên toàn URL; thường đi cùng tham số, cũng có thể nằm ở phần khác.'),
 ('ampersand','Số dấu & trên toàn URL; có thể phản ánh nhiều tham số, không phải số tham số chính xác.'),
 ('percent','Số dấu % trên toàn URL; có thể gợi ý mã hóa phần trăm, không xác thực mã hóa.'),
 ('at','Số dấu @ trên toàn URL; có thể xuất hiện trong nhiều thành phần, không đủ để xác định phishing.'),
 ('https','Cờ 1 nếu scheme là HTTPS, 0 nếu không; chỉ phản ánh chuỗi, không bảo đảm website an toàn.'),
 ('entropy','Entropy Shannon theo tần suất ký tự của toàn chuỗi; mô tả độ phân tán ký tự, không phải bằng chứng mã độc.'),
]
FEATURE_TEXT=[
 'Hai dataset không dùng nguyên bộ cột số có sẵn: RF và LinearSVC tính lại 17 đặc trưng dưới đây cùng một cách từ URL. CharCNN thay vào đó nhận chuỗi ký tự (baseline gốc cắt theo độ dài học từ train); không khẳng định CNN dùng trực tiếp 17 cột. Các quan hệ giữa đặc trưng thường tương quan, ví dụ độ dài URL với chữ cái và path.',
 'Bảng diễn giải ý nghĩa cú pháp và rủi ro, không phải bảng xếp hạng tầm quan trọng. Các đặc trưng này có thể đồng thời chứa tín hiệu hợp lệ và dấu vết nguồn. Ví dụ HTTPS có liên hệ nhãn trái chiều giữa A/B, còn slash và path phân bố khác nhau; bỏ chúng có thể giảm shortcut nhưng cũng bỏ thông tin và không bảo đảm cải thiện. Ý nghĩa theo mô hình chỉ được mô tả qua các thực nghiệm và SHAP đã thực hiện, không suy quan hệ nhân quả.'
]
METRIC_TEXT='F1 lớp phishing là chỉ số chính để đọc và so sánh mô hình trong từng tập đích; precision (P), recall (R), FPR, ROC-AUC và average precision (AP) được báo đầy đủ để thấy đánh đổi và khả năng xếp hạng. Tất cả sáu cột đều là %, kể cả AUC/AP. F1/P/R/FPR phụ thuộc ngưỡng; ROC-AUC/AP dùng score không phụ thuộc một ngưỡng. AP là average precision, không mặc định đồng nhất với diện tích PR tính bằng nội suy khác. F1 nhạy với tỷ lệ lớp. Ngưỡng các mô hình cũ vẫn được chọn bằng tối đa recall dưới ràng buộc FPR trên validation nguồn; CV cũ chọn AP, không phải F1; các bảng theo fold chỉ ghi AP do chỉ AP được lưu cho từng fold, không suy ra các metric khác. Không thay đổi lịch sử thí nghiệm hoặc lựa chọn theo test.'


def get_unique(doc,text):
 x=[p for p in doc.paragraphs if p.text==text]
 if len(x)!=1:raise AssertionError((text,len(x)))
 return x[0]

def before(anchor,text,style=None):
 p=anchor.insert_paragraph_before(text,style=style)
 return p

def add_table_before(doc,anchor,head,rows,widths=None):
 t=doc.add_table(rows=1,cols=len(head));t.style='Table Grid';t.autofit=False
 for i,x in enumerate(head):t.rows[0].cells[i].text=x
 for row in rows:
    cells=t.add_row().cells
    for i,x in enumerate(row):cells[i].text=str(x)
 for row in t.rows:
    for idx,cell in enumerate(row.cells):
        if widths:cell.width=Inches(widths[idx])
        for p in cell.paragraphs:
            p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0)
            for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(8 if len(head)>3 else 10)
 for c in t.rows[0].cells:
    for r in c.paragraphs[0].runs:r.bold=True
 anchor._p.addprevious(t._tbl);return t

def fmt(v):return f'{100*v:.2f}'.replace('.',',')
def metric_row(model,source,target,variant,r):
 return [model,source+'→'+target,variant]+[fmt(r[k]) for k in METRICS]

def check_old_value(text,value):
 # Old tables have two-decimal percent rounding. Allow at most 0.011 percentage points.
 if abs(float(text.replace(',','.'))-100*value)>.011:raise AssertionError(('old metric mismatch',text,value))

def build_metric_table(doc,table):
 cells=[[c.text.strip() for c in r.cells] for r in table.rows];header=cells[0]
 before_el=table._tbl.getprevious();caption=before_el.xpath('string(.)').strip()
 if header[:3]==['Mô hình','Dataset train','Dataset test'] and header[3]=='Precision':
    kind='base';field_idx={'precision':3,'recall':4,'f1':5,'fpr':6}
 elif header[:4]==['Mô hình','Dataset train','Dataset test','Cấu hình']:
    kind='tuned';field_idx={'recall':4,'f1':5,'fpr':6}
 elif header[:4]==['Mô hình','Dataset train','Dataset validation','Cấu hình']:
    kind='view';field_idx={'recall':4,'f1':5,'fpr':6}
 else:return None
 rows=[]
 for cell in cells[1:]:
    model,source,target=cell[:3]
    if kind=='base':variant='Gốc';r=B[source,target,model]
    elif kind=='tuned':
        variant=cell[3];r=T[source,target,model,{'Baseline':'baseline','Sau CV':'tuned'}[variant]]
    else:
        variant=cell[3];idx=C if ('H+' in caption) else V
        r=idx[source,target,model,variant]
    for key,i in field_idx.items():check_old_value(cell[i],r[key])
    rows.append(metric_row(model,source,target,variant,r))
 # Create at end then reposition before old table, maintaining captions and surrounding section.
 new=doc.add_table(rows=1,cols=len(HEADER));new.style='Table Grid';new.autofit=False
 for cell,txt in zip(new.rows[0].cells,HEADER):cell.text=txt
 for row in rows:
    for cell,txt in zip(new.add_row().cells,row):cell.text=txt
 for row in new.rows:
    for i,cell in enumerate(row.cells):
        cell.width=Inches([.82,.72,.70,.55,.55,.55,.55,.68,.55][i])
        for p in cell.paragraphs:
            p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0)
            for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(8)
 for cell in new.rows[0].cells:
    for run in cell.paragraphs[0].runs:run.bold=True
 table._tbl.addprevious(new._tbl);table._tbl.getparent().remove(table._tbl)
 return caption,rows

def clean_table(doc,table):
 old=[[c.text.strip() for c in row.cells] for row in table.rows]
 assert old[0][:3]==['Train→test','Mô hình','N test']
 rows=[]
 for v in old[1:]:
    source,target=v[0].split('→');model=v[1]
    for label,ix in [('Gốc',G),('Mới',N)]:
        r=ix[source,target,model]
        assert r['support']==int(v[2]);rows.append(metric_row(model,source,target,label,r))
    assert abs(float(v[3])-G[source,target,model]['f1'])<.000051
    assert abs(float(v[4])-N[source,target,model]['f1'])<.000051
 anchor=table._tbl.getnext();p=doc.add_paragraph();table._tbl.addprevious(p._p)
 add_table_before(doc,p,HEADER,rows,[.82,.72,.70,.55,.55,.55,.55,.68,.55]);p._p.getparent().remove(p._p)
 table._tbl.getparent().remove(table._tbl)
 return rows

def replace_image(doc):
 ps=doc.paragraphs;found=0
 for i,p in enumerate(ps):
    if p._p.xpath('.//a:blip') and i+1<len(ps) and re.search(r'Hình (5|4)\.1\. FPR của các baseline',ps[i+1].text):
        p.clear();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(HERE/'f1-baseline-tong-hop.png'),width=Inches(6.0))
        ps[i+1].text=re.sub('FPR của các baseline','F1 lớp phishing của các baseline',ps[i+1].text);found+=1
 if found!=1:raise AssertionError(('figure count',found))
 for p in doc.paragraphs:
    if p.text=='Hình 5.1. Tỷ lệ cảnh báo nhầm của ba baseline trên test A/B':p.text='Hình 5.1. F1 lớp phishing của ba baseline trên test A/B'

def insert_sections(doc,detailed):
 a=get_unique(doc,'3.4. Huấn luyện baseline, kiểm định và đối chứng' if detailed else '3.5. Phân bố nhãn và độ dài URL')
 before(a,'Đặc trưng chung, khác biệt và lý do chọn A/B','Heading 3')
 for para in DATA_RATIONALE:before(a,para)
 a=get_unique(doc,'2.2. Các mô hình' if detailed else '4.4. Cách chọn siêu tham số, mô hình và ngưỡng')
 before(a,'Ý nghĩa các đặc trưng URL được sử dụng','Heading 3');before(a,FEATURE_TEXT[0])
 add_table_before(doc,a,['Đặc trưng','Ý nghĩa và giới hạn'],FEATURES,[1.35,5.0])
 before(a,FEATURE_TEXT[1])
 a=get_unique(doc,'2.4. Cơ sở lý thuyết SHAP' if detailed else '2.3. Kiến thức mở rộng ngoài chương trình')
 before(a,'Quy ước metric: F1 là chỉ số chính','Heading 3');before(a,METRIC_TEXT)
 for p in doc.paragraphs:
    if p.text.startswith('Bảng dưới đối chiếu trên cùng test đã lọc;'):
        p.text='Bảng dưới đối chiếu trên cùng test đã lọc; gốc dùng train và biểu diễn ban đầu, mới dùng train đã lọc và hostname che cấu trúc. Mỗi cấu hình có F1, P, R, FPR, ROC-AUC, AP theo %. N test B = 14.315; N test A = 31.781.'
    if 'báo PR-AUC/FPR/recall' in p.text:
        p.text=p.text.replace('báo PR-AUC/FPR/recall','báo F1/precision/recall/FPR/AP')

tables_by_caption={}
for file,dest,detailed in [('Bao-cao-theo-mau-tien-xu-ly-roc.docx','Bao-cao-theo-mau-so-sanh-dataset-f1.docx',False),('Bao-cao-chi-tiet-tien-xu-ly-roc.docx','Bao-cao-chi-tiet-so-sanh-dataset-f1.docx',True)]:
 d=Document(PREV/file);replace_image(d)
 found=0
 for table in list(d.tables):
    h=[c.text.strip() for c in table.rows[0].cells]
    if h[:3]==['Train→test','Mô hình','N test']:
        rows=clean_table(d,table)
        if not detailed:tables_by_caption['clean']=rows
        found+=1
    else:
        r=build_metric_table(d,table)
        if r:
            caption,rows=r;found+=1
            if not detailed:tables_by_caption[caption]=rows
 assert found==(17 if not detailed else 9),(file,found)
 insert_sections(d,detailed)
 d.save(HERE/dest)
 print(dest,'updated metric tables:',found)

# Sync the LaTeX version to the same quantitative records.
latex=HERE/'latex';shutil.copytree(PREV/'latex',latex,dirs_exist_ok=True)
shutil.copy2(HERE/'f1-baseline-tong-hop.png',latex/'hinh/f1-baseline-tong-hop.png')
t=latex/'bao-cao.tex';tex=t.read_text(encoding='utf-8')
def esc(s):
 s=s.replace('\\',r'\textbackslash{}').replace('&',r'\&').replace('%',r'\%').replace('_',r'\_').replace('#',r'\#')
 return s.replace('→',r'\ensuremath{\rightarrow}').replace('≤',r'\ensuremath{\leq}')
tex=tex.replace('hinh/fpr-baseline.png','hinh/f1-baseline-tong-hop.png').replace('Hình 5.1. FPR của các baseline','Hình 5.1. F1 lớp phishing của các baseline')
marker='\\subsection*{3.5. Phân bố nhãn và độ dài URL}'
assert tex.count(marker)==1
tex=tex.replace(marker,'\\subsection*{Đặc trưng chung, khác biệt và lý do chọn A/B}\n\n'+'\n\n'.join(map(esc,DATA_RATIONALE))+'\n\n'+marker)
marker='\\section*{4.4. Cách chọn siêu tham số, mô hình và ngưỡng}';assert tex.count(marker)==1
feature='\\subsection*{Ý nghĩa các đặc trưng URL được sử dụng}\n\n'+esc(FEATURE_TEXT[0])+'\n\n{\\small\n\\begin{longtable}{p{.19\\textwidth}p{.75\\textwidth}}\nĐặc trưng & Ý nghĩa và giới hạn \\\\ \\hline\n'
for name,meaning in FEATURES:feature+=esc(name)+' & '+esc(meaning)+' \\\\ \n'
feature+='\\end{longtable}}\n\n'+esc(FEATURE_TEXT[1])+'\n\n'
tex=tex.replace(marker,feature+marker)
marker='\\section*{2.3. Kiến thức mở rộng ngoài chương trình}';assert tex.count(marker)==1
tex=tex.replace(marker,'\\subsection*{Quy ước metric: F1 là chỉ số chính}\n\n'+esc(METRIC_TEXT)+'\n\n'+marker)

def latex_table(rows,caption):
 out='{\\scriptsize\n\\setlength{\\tabcolsep}{2pt}\n\\begin{longtable}{@{}p{.14\\textwidth}p{.1\\textwidth}p{.1\\textwidth}*{6}{>{\\raggedleft\\arraybackslash}p{.095\\textwidth}}@{}}\n'
 out+='\\caption{'+esc(caption)+'}\\\\\n\\hline\n'
 out+='Mô hình & Train/đích & Cấu hình & F1 & P & R & FPR & ROC-AUC & AP \\\\ \\hline\n\\endfirsthead\n'
 out+='Mô hình & Train/đích & Cấu hình & F1 & P & R & FPR & ROC-AUC & AP \\\\ \\hline\n\\endhead\n'
 for r in rows:out+=' & '.join(map(esc,r))+' \\\\ \\hline\n'
 return out+'\\end{longtable}\n}'
# Exact caption anchors from the DOCX; replace just the corresponding LaTeX longtable block.
for cap,rows in tables_by_caption.items():
 if cap=='clean':continue
 capesc=esc(cap);needle='\\caption{'+capesc+'}'
 if tex.count(needle)!=1:raise AssertionError(('latex caption',cap,tex.count(needle)))
 loc=tex.index(needle);start=tex.rfind('{\\footnotesize\n',0,loc);end=tex.find('\\end{longtable}\n}',loc)
 if start<0 or end<0:raise AssertionError(cap)
 end+=len('\\end{longtable}\n}')
 tex=tex[:start]+latex_table(rows,cap)+tex[end:]
marker='\\begin{center}\n\\begin{tabular}{llrrrrr}'
assert tex.count(marker)==1
start=tex.index(marker);end=tex.index('\\end{center}',start)+len('\\end{center}')
tex=tex[:start]+latex_table(tables_by_caption['clean'],'Đối chiếu trên cùng test đã lọc (\\%)'.replace('\\%','%'))+tex[end:]
tex=tex.replace('Các chỉ số là tỷ lệ 0–1; N giống nhau trong từng cặp.','Các chỉ số đều theo phần trăm; N test A là 31.781, N test B là 14.315.')
tex=tex.replace('báo PR-AUC/FPR/recall','báo F1/precision/recall/FPR/AP')
t.write_text(tex,encoding='utf-8')
with zipfile.ZipFile(HERE/'Bao-cao-LaTeX-so-sanh-dataset-f1.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(latex.rglob('*')):
    if p.is_file():z.write(p,p.relative_to(latex))
print('LaTeX synchronized metric tables:',len(tables_by_caption))
