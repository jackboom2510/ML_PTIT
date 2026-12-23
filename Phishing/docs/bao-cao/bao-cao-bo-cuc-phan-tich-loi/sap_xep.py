"""Re-layout the two report deliverables and add audited cross-source error analysis.

The detailed edition is rebuilt on the seven-chapter template edition and
retains selected detail-specific analyses in the relevant main chapters.
No datasets, identifiers, individual predictions or fabricated results are written.
"""
from pathlib import Path
from io import BytesIO
import json,re,copy,shutil,zipfile
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'bao-cao-so-sanh-dataset-f1'
DATA=HERE.parents[2]/'du-an/thanh-vien/tv3-thai/ghi-chu'
J=json.loads((DATA/'KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text())
D={(r['source'],r['target'],r['model'],r['partition'],r['label']):r for r in J['score_diagnostics']}
B={(r['source'],r['target'],r['model']):r for r in J['results']}
# Recompute from archived aggregate counts and cross-check against confusion matrices.
for s,t,y,group in [('A','B',0,'has_path'),('B','A',1,'empty_path')]:
 for model in ('RF','LinearSVC','CharCNN'):
    r=D[s,t,model,'test',y]; g=r['path_subgroups'][group]
    assert 0<=g['predicted_positive']<=g['rows']
    assert sum(v['rows'] for v in r['path_subgroups'].values())==r['rows']
    assert sum(v['predicted_positive'] for v in r['path_subgroups'].values())==(B[s,t,model]['fp'] if y==0 else B[s,t,model]['tp'])
assert B['A','B','RF']['fp']==14042 and B['B','A','RF']['fn']==9445
fmt_int=lambda n:f'{n:,}'.replace(',','.')
fmt_pct=lambda n,d:f'{100*n/d:.2f}'.replace('.',',')+'%'

AB=[
 'Chiều A→B: RF baseline gốc dự đoán nhầm 14.042/15.053 benign B-test là phishing và bắt được 1.408/1.433 phishing. Precision chỉ 9,11%, recall 98,26%, F1 16,68%; RF cùng nguồn A→A đạt F1 98,96%. F1 thấp trực tiếp do lượng cảnh báo nhầm lớn so với số phishing thật trong test B (8,69%). FPR 93,28% được giữ để mô tả lỗi, không thay thế F1 làm chỉ số chính.',
 'Phân tích hậu nghiệm theo path: 13.324/15.053 benign B-test có path không rỗng (gồm cả /); RF và LinearSVC train A đánh dấu toàn bộ nhóm này là phishing, còn CNN đánh dấu 13.299. Riêng 13.324 FP của RF trong nhóm này chiếm 94,89% tổng 14.042 FP. Trên A-train, benign có path rỗng 100%; trên B-train chỉ 10,99% benign có path rỗng. Sự khác biệt phù hợp với giả thuyết shortcut do biểu diễn/nguồn, không chứng minh path là nguyên nhân duy nhất.',
 'Probe cú pháp trên A-validation benign: thêm dấu / vào 20.128 URL, RF train A đổi 19.958 dự đoán từ benign sang phishing. Đây là can thiệp vào chuỗi, chưa xác minh nội dung hoặc nhãn bất biến; nó chứng minh độ nhạy của mô hình với phép sửa đó trong mẫu kiểm tra, không chứng minh tác động nhân quả duy nhất của path hay hiệu quả sau triển khai.',
 'ROC-AUC RF giảm từ 0,9963 (A→A) xuống 0,5173 (A→B): mất khả năng xếp hạng quan sát được chứ không chỉ là vấn đề một ngưỡng. Đồng thời ngưỡng chọn từ A-validation không bảo đảm phù hợp B; tỷ lệ lớp B-test khác A-test cũng tác động precision/F1. HTTPS có quan hệ nhãn đảo chiều giữa train A/B, nhưng các đặc trưng cùng biến động nên chưa thể định lượng đóng góp nhân quả riêng của HTTPS.',
 'Bảng dưới chỉ gồm benign có path nên tỷ lệ lỗi là FP/nhóm; không thể tính F1, recall phishing, ROC-AUC hay AP cho nhóm đơn nhãn. Đối chiếu đầy đủ F1, precision, recall, FPR, ROC-AUC và AP toàn test ở mục 5.1. Mọi số liệu là baseline gốc còn trùng trong phân vùng, test đã xem; không trộn với đối chứng đã lọc.'
]
BA=[
 'Chiều B→A có kiểu lỗi ngược lại: RF baseline chỉ báo nhầm 138/20.160 benign (FPR 0,68%) nhưng bỏ sót 9.445/13.738 phishing; recall 31,25%, precision 96,89%, F1 47,26%. LinearSVC bỏ sót 10.004 và CNN bỏ sót 7.952 phishing. FPR nhỏ không thể hiện đầy đủ việc bỏ sót và không thay F1 làm chỉ số so sánh chính.',
 'Trong 5.900 phishing A-test có path rỗng, RF chỉ phát hiện 271 (4,59%) và bỏ sót 5.629 (95,41%); trong 7.838 phishing có path, RF phát hiện 4.022 (51,31%). Nhóm path rỗng chiếm 59,60% trong 9.445 FN của RF. LinearSVC và CNN cũng có tỷ lệ bỏ sót cao ở nhóm này như bảng dưới. Phân nhóm là quan sát theo nhãn và path, không phải chứng minh path gây lỗi.',
 'RF B→A đạt ROC-AUC 0,7705 nhưng F1 tại ngưỡng validation B chỉ 0,4726: score vẫn có khả năng xếp hạng ở mức nhất định, trong khi ngưỡng cố định và phân bố đích có thể góp phần gây recall thấp. Điều này không chứng minh có một ngưỡng vận hành tốt trên nguồn mới; phải chọn ngưỡng bằng dữ liệu phát triển riêng, không tối ưu trên test đã báo cáo.',
 'Trong đối chứng đã loại miền chung, trùng và che cấu trúc hostname, RF B→A F1 đổi từ 0,4596 sang 0,4368 trên cùng test đã lọc; chiều A→B đổi từ 0,1747 sang 0,4212 nhưng FPR mới vẫn 0,1678. Vì đồng thời thay tập huấn luyện, biểu diễn và ngưỡng, không thể quy chênh lệch cho một bước hoặc kết luận đã hết shortcut.',
 'Bảng dưới chỉ gồm phishing có path rỗng nên tỷ lệ lỗi là FN/nhóm; precision, F1, FPR, ROC-AUC và AP không đại diện đầy đủ cho nhóm đơn nhãn. Xem các metric toàn test tại mục 6.1. Kết quả là hậu nghiệm, chỉ một seed; cần mẫu ngoài chưa quan sát, kiểm tra nhãn, phân chia theo miền/thời gian và lặp nhiều seed trước khi kết luận nguyên nhân.'
]

def subgroup_rows(s,t,label,part):
 result=[]
 for model in ('RF','LinearSVC','CharCNN'):
    g=D[s,t,model,'test',label]['path_subgroups'][part]
    n=g['rows'];errors=g['predicted_positive'] if label==0 else n-g['predicted_positive']
    result.append([model,fmt_int(n),fmt_int(errors),fmt_pct(errors,n)])
 return result


def heading(doc,text):
 found=[p for p in doc.paragraphs if p.text==text]
 if len(found)!=1:raise ValueError((text,len(found)))
 return found[0]

def before(anchor,text,style=None):
 p=anchor.insert_paragraph_before(text,style=style)
 if text.startswith(('Hình ','Bảng ')):
    p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.left_indent=Pt(0)
 return p

def add_table(doc,anchor,heads,rows):
 t=doc.add_table(rows=1,cols=len(heads));t.style='Table Grid'
 for cell,text in zip(t.rows[0].cells,heads):cell.text=text
 for row in rows:
    for cell,text in zip(t.add_row().cells,row):cell.text=text
 anchor._p.addprevious(t._tbl);return t

def error_section(doc,source):
 if source=='A':
    a=heading(doc,'Thành viên 1: Random Forest, Logistic Regression và EBM (nguồn A) — chờ bổ sung')
    texts=AB;cap='Bảng 5.13. Benign B-test có path: cảnh báo nhầm của các baseline train A';rows=subgroup_rows('A','B',0,'has_path');heads=['Mô hình','Benign có path','Số FP','FP / nhóm']
 else:
    a=heading(doc,'Thành viên 1: Random Forest, Logistic Regression và EBM (nguồn B) — chờ bổ sung')
    texts=BA;cap='Bảng 6.12. Phishing A-test có path rỗng: bỏ sót của các baseline train B';rows=subgroup_rows('B','A',1,'empty_path');heads=['Mô hình','Phishing path rỗng','Số FN','FN / nhóm']
 before(a,'Chẩn đoán lỗi chuyển nguồn trên test baseline gốc','Heading 3')
 for text in texts:before(a,text)
 before(a,cap);add_table(doc,a,heads,rows)
 before(a,'Nguồn: KET-QUA-CHAN-DOAN-CHEO-DATASET.json, score_diagnostics; nhóm có/không có path được xác định bằng parser, theo dòng và nhãn thật.')

def move_feature_before_filter(doc):
 start=heading(doc,'Ý nghĩa các đặc trưng URL được sử dụng')._p
 end=heading(doc,'4.4. Cách chọn siêu tham số, mô hình và ngưỡng')._p
 target=heading(doc,'Tiền xử lý bảo thủ cho kiểm thử chéo — thử nghiệm riêng')._p
 block=[];curr=start
 while curr is not end:
    nxt=curr.getnext();block.append(curr);curr=nxt
 for el in block:target.addprevious(el)
 heading(doc,'3.5. Phân bố nhãn và độ dài URL').text='3.4.1. Phân bố nhãn và độ dài URL'

MAP={'5.6':'5.2','5.7':'5.3','5.8':'5.4','5.2':'5.7','5.3':'5.8','5.4':'5.9','5.5':'5.10',
     '6.3':'6.1','6.4':'6.2','6.5':'6.3','6.1':'6.4','6.2':'6.5'}
pattern=re.compile(r'Hình (5\.\d+|6\.\d+)(?!\d)')
def renumber(doc):
 for p in doc.paragraphs:
    if p._p.xpath('.//a:blip'):continue
    text=p.text
    changed=pattern.sub(lambda m:'Hình '+MAP.get(m.group(1),m.group(1)),text)
    if changed!=text:p.text=changed
 for p in doc.paragraphs:
    if p.text.startswith('ROC baseline gốc trên test cùng nguồn:'):p.text='Hình 5.5. '+p.text
    if p.text.startswith('ROC baseline gốc trên test chéo nguồn:'):p.text='Hình 5.6. '+p.text


def pair(doc,cap1,cap2):
 p1=next(p for p in doc.paragraphs if p.text.startswith(cap1));p2=next(p for p in doc.paragraphs if p.text.startswith(cap2))
 image1=p1._p.getprevious();image2=p2._p.getprevious()
 assert image1 is not None and image2 is not None and image1.xpath('.//a:blip') and image2.xpath('.//a:blip')
 # Require genuinely adjacent image/caption pairs; no narrative is moved across.
 assert p1._p.getnext() is image2
 def get_blob(img):
    rid=img.xpath('.//a:blip')[0].get(qn('r:embed'))
    return doc.part.related_parts[rid].blob
 blobs=[get_blob(image1),get_blob(image2)];caps=[p1.text,p2.text]
 t=doc.add_table(rows=1,cols=2);t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.LEFT
 pr=t._tbl.tblPr;bd=OxmlElement('w:tblBorders')
 for side in ('top','left','bottom','right','insideH','insideV'):
    e=OxmlElement('w:'+side);e.set(qn('w:val'),'nil');bd.append(e)
 pr.append(bd)
 for i,cell in enumerate(t.rows[0].cells):
    p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0)
    p.add_run().add_picture(BytesIO(blobs[i]),width=Inches(2.88))
    p=cell.add_paragraph(caps[i]);p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0)
    p.paragraph_format.space_after=Pt(0)
    for run in p.runs:run.italic=True;run.font.size=Pt(9)
 image1.addprevious(t._tbl)
 for el in (image1,p1._p,image2,p2._p):el.getparent().remove(el)


def rebuild_figure_list(doc):
 begin=heading(doc,'DANH MỤC HÌNH')._p;end=heading(doc,'DANH MỤC BẢNG')._p
 el=begin.getnext()
 while el is not end:
    nxt=el.getnext();el.getparent().remove(el);el=nxt
 # Gather current captions in document order, including nested layout tables.
 caps=[];after=False
 for child in doc.element.body:
    if child is end:after=True;continue
    if not after:continue
    for p in ([child] if child.tag==qn('w:p') else child.xpath('.//w:p')):
        text=''.join(p.xpath('.//w:t/text()'))
        if re.match(r'^Hình \d+\.\d+\.',text):caps.append(text)
 assert len(caps)==20,(len(caps),caps)
 for c in caps:before(heading(doc,'DANH MỤC BẢNG'),c)
 before(heading(doc,'DANH MỤC BẢNG'),'Cập nhật số trang sau khi dàn trang trong Word hoặc Google Docs.')
 # Rebuild the numbered table list in the same order as the captions in the body.
 first=heading(doc,'CHƯƠNG 1. GIỚI THIỆU'); el=end.getnext()
 while el is not first._p:
    nxt=el.getnext();el.getparent().remove(el);el=nxt
 caps=[];after=False
 for child in doc.element.body:
    if child is first._p:after=True;continue
    if not after:continue
    for p in ([child] if child.tag==qn('w:p') else child.xpath('.//w:p')):
        text=''.join(p.xpath('.//w:t/text()'))
        if re.match(r'^Bảng \d+\.\d+\.',text):caps.append(text)
 assert len(caps)==32,(len(caps),caps)
 for c in caps:before(first,c)
 before(first,'Cập nhật số trang sau khi dàn trang trong Word hoặc Google Docs.')

def rebuild_toc(doc):
 anchor=next(p for p in doc.paragraphs if p.text.startswith('Cập nhật mục lục trong Word'))
 for p in doc.paragraphs:
    if p.style.name not in ('Heading 1','Heading 2','Heading 3'):continue
    if not (p.text.startswith('CHƯƠNG ') or p.text in ('TÀI LIỆU THAM KHẢO','PHỤ LỤC. NGUỒN SỐ LIỆU VÀ TÁI LẬP') or re.match(r'^\d+\.\d+\.',p.text)):continue
    entry=before(anchor,p.text)
    entry.paragraph_format.first_line_indent=Pt(0)
    entry.paragraph_format.left_indent=Pt(12 if p.style.name=='Heading 2' else 24 if p.style.name=='Heading 3' else 0)
 anchor.text='Số trang cần cập nhật sau khi dàn trang; có thể thay danh sách này bằng mục lục tự động trong Word/Google Docs.'
 anchor.paragraph_format.first_line_indent=Pt(0)

def set_cell_margins(t):
 pr=t._tbl.tblPr
 mar=pr.find(qn('w:tblCellMar'))
 if mar is None:mar=OxmlElement('w:tblCellMar');pr.append(mar)
 for side,val in [('top','35'),('bottom','35'),('left','55'),('right','55')]:
    el=mar.find(qn('w:'+side))
    if el is None:el=OxmlElement('w:'+side);mar.append(el)
    el.set(qn('w:w'),val);el.set(qn('w:type'),'dxa')

def fix_tables(doc):
 maxwidth=int(doc.sections[0].page_width-doc.sections[0].left_margin-doc.sections[0].right_margin)
 for t in doc.tables:
    pr=t._tbl.tblPr;t.alignment=WD_TABLE_ALIGNMENT.LEFT;t.autofit=False
    ind=pr.find(qn('w:tblInd'))
    if ind is None:ind=OxmlElement('w:tblInd');pr.append(ind)
    ind.set(qn('w:w'),'0');ind.set(qn('w:type'),'dxa')
    cols=t._tbl.tblGrid.gridCol_lst; widths=[int(x.w or 1) for x in cols];total=sum(widths)
    # Normalize the original grid to the page text width, using 99% to avoid a spill.
    widths=[int(v/total*maxwidth*.99) for v in widths]
    for col,w in zip(cols,widths):col.w=w
    for row in t.rows:
        for i,cell in enumerate(row.cells):
            if i<len(widths):cell.width=widths[i]
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.left_indent=Pt(0);p.paragraph_format.right_indent=Pt(0)
                p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0)
    set_cell_margins(t)
 # Captions inherit the normal style's first-line indent; override explicitly.
 for p in doc.paragraphs:
    if p.text.startswith(('Bảng ','Hình ','ROC baseline')):
        p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.left_indent=Pt(0);p.paragraph_format.right_indent=Pt(0)

DETAIL=Document(PREV/'Bao-cao-chi-tiet-so-sanh-dataset-f1.docx')
def detailed_additions(doc):
 # Preserve complementary observations from the previous detailed version, in main chapters.
 items=[('3.4.1. Phân bố nhãn và độ dài URL','Trong một thí nghiệm character 3–5 gram riêng'),
        ('3.4.1. Phân bố nhãn và độ dài URL','Các bảng trong mục này tính theo từng dòng của train'),
        ('3.4.1. Phân bố nhãn và độ dài URL','A-train benign có 100% path rỗng'),
        ('3.4.1. Phân bố nhãn và độ dài URL','Trung vị độ dài URL benign/phishing'),
        ('3.4.1. Phân bố nhãn và độ dài URL','Trung vị số dấu / là 2'),
        ('Tiền xử lý bảo thủ cho kiểm thử chéo — thử nghiệm riêng','Tỷ lệ loại URL nhỏ nhưng không ngẫu nhiên'),
        ('4.2. Sự khác nhau giữa tập train và tập test','Nhóm miền đăng ký được xác định bằng Public Suffix List'),
        ('4.2. Sự khác nhau giữa tập train và tập test','Trên toàn bộ dữ liệu đã audit, kể cả test đã xem'),
        ('5.5. Giải thích mô hình bằng SHAP','Với LinearSVC train A đánh giá B, FPR giảm từ 92,39%'),
        ('5.5. Giải thích mô hình bằng SHAP','Với LinearSVC train A, đánh giá B, FPR giảm từ 92,39%'),
        ('5.5. Giải thích mô hình bằng SHAP','H+S có LinearSVC train A, đánh giá B'),
        ('5.5. Giải thích mô hình bằng SHAP','H+P với LinearSVC train A, đánh giá B'),
        ('5.5. Giải thích mô hình bằng SHAP','H+Q với LinearSVC train A đánh giá B đạt F1'),
        ('5.6. Hiệu chỉnh xác suất và conformal prediction','Các kết quả cho baseline gốc, đóng góp có dấu')]
 for dest,prefix in items:
    matches=[p.text for p in DETAIL.paragraphs if p.text.startswith(prefix)]
    assert len(matches)==1,(prefix,len(matches))
    before(heading(doc,dest),matches[0])
 # Preserve the original detailed introduction's questions without replacing the template structure.
 a=heading(doc,'CHƯƠNG 2. CƠ SỞ LÝ THUYẾT')
 before(a,'Câu hỏi nghiên cứu','Heading 3')
 p=next(p.text for p in DETAIL.paragraphs if p.text.startswith('Câu hỏi RQ1:'))
 before(a,p)
 doc.paragraphs[1].text+=' — BẢN PHÂN TÍCH CHI TIẾT'

for detail in (False,True):
 doc=Document(PREV/'Bao-cao-theo-mau-so-sanh-dataset-f1.docx')
 move_feature_before_filter(doc);error_section(doc,'A');error_section(doc,'B')
 if detail:detailed_additions(doc)
 renumber(doc)
 pair(doc,'Hình 5.3. RF baseline','Hình 5.4. RF baseline')
 pair(doc,'Hình 6.2. RF baseline','Hình 6.3. RF baseline')
 rebuild_figure_list(doc);rebuild_toc(doc);fix_tables(doc)
 dest=HERE/('Bao-cao-chi-tiet-bo-cuc-loi.docx' if detail else 'Bao-cao-theo-mau-bo-cuc-loi.docx')
 doc.save(dest)
 print(dest.name,'pictures',len(doc.inline_shapes),'tables',len(doc.tables))
