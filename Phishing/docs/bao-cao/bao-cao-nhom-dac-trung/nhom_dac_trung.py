"""Group the actual shared URL features, retaining the audited report and results."""
from pathlib import Path
import csv,json,zipfile
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'bao-cao-rut-gon'
REPO=HERE.parents[3]
A=Path('/tmp/phiusiil-original.csv')
B=REPO/'Phishing/data/URL_Phish_dataset.csv'
DATA=REPO/'Phishing/du-an/thanh-vien/tv3-thai/ghi-chu/KET-QUA-SHAP-VA-EDA-DAC-TRUNG.json'
with A.open(encoding='utf-8-sig',newline='') as f: ah=next(csv.reader(f))
with B.open(encoding='utf-8-sig',newline='') as f: bh=next(csv.reader(f))
assert len(ah)==56 and len(bh)==26
assert {'URL','label','URLLength','DomainLength','IsHTTPS','NoOfLettersInURL','NoOfDegitsInURL','NoOfEqualsInURL','NoOfQMarkInURL','NoOfAmpersandInURL','HasObfuscation','HasTitle','NoOfJS'}<=set(ah)
assert {'url','label','url_len','dom_len','is_https','letter_cnt','digit_cnt','eq_cnt','qm_cnt','amp_cnt','entropy','path_len','query_len'}<=set(bh)
js=json.loads(DATA.read_text()); eda={(r['source'],r['label'],r['feature']):r for r in js['eda_train']}
features=['https','host_length','path_length','query_length','url_length','digits','letters','entropy','dot','hyphen','underscore','slash','question','equal','ampersand','percent','at']
assert len(set(features))==17 and set(features)=={k[2] for k in eda}
assert [eda[s,y,'url_length']['median'] for s in ('A','B') for y in (0,1)]==[27,34,26,38]
assert [eda[s,y,'host_length']['median'] for s in ('A','B') for y in (0,1)]==[19,22,16,20]

SCHEMA=[
 ['Dữ liệu dùng chung','URL, label','url, label','Chỉ chuỗi URL và nhãn được đọc; nhãn thống nhất 1 phishing, 0 benign.'],
 ['Các cột URL có sẵn (ví dụ)','URLLength, DomainLength, IsHTTPS, NoOfLettersInURL, NoOfDegitsInURL','url_len, dom_len, is_https, letter_cnt, digit_cnt','Tên gần nghĩa nhưng chưa kiểm định tương đương cách tính; không lấy các cột này làm đầu vào trực tiếp.'],
 ['Cột riêng (ví dụ)','HasObfuscation, HasTitle, NoOfJS','path_len, query_len, entropy','A còn có trường nội dung trang; B có các trường lexical sẵn. Các trường có sẵn không được đưa trực tiếp vào V0.'],
]
GROUPS=[
 ['Giao thức','https','1 nếu scheme HTTPS; không phản ánh chứng chỉ hay nội dung.'],
 ['Hostname','host_length','Số ký tự hostname từ urlsplit; không đo entropy hay số subdomain.'],
 ['Đường dẫn','path_length','Số ký tự path; có thể chứa thư mục và tên tệp nhưng không phân biệt hai phần.'],
 ['Truy vấn','query_length','Số ký tự query, không gồm dấu phân cách ?.'],
 ['URL tổng thể','url_length; digits; letters; entropy','Độ dài; số ký tự isdigit/isalpha; entropy Shannon theo tần suất ký tự của toàn URL.'],
 ['Dấu cấu trúc','dot; hyphen; underscore; slash','Đếm lần lượt . - _ / trên toàn URL, không riêng hostname hay path.'],
 ['Dấu truy vấn / mã hóa','question; equal; ampersand; percent; at','Đếm lần lượt ? = & % @ trên toàn URL; tên nhóm chỉ gợi cách diễn giải, không giới hạn vị trí ký tự.'],
]
assert sum(len(r[1].split('; ')) for r in GROUPS)==17


def heading(doc,t):
 x=[p for p in doc.paragraphs if p.style.name.startswith('Heading') and p.text==t]; assert len(x)==1,(t,len(x));return x[0]

def caption(doc,t):
 x=[p for p in doc.paragraphs if p.text==t and p._p.getnext() is not None and p._p.getnext().tag.endswith('}tbl')];assert len(x)==1,(t,len(x));return x[0]

def before(a,text,style=None):return a.insert_paragraph_before(text,style=style)

def table(doc,anchor,heads,rows,widths):
 t=doc.add_table(rows=1,cols=len(heads));t.style='Table Grid';anchor._p.addprevious(t._tbl)
 t.alignment=WD_TABLE_ALIGNMENT.LEFT;t.autofit=False
 for row in rows:t.add_row()
 for row,vals in zip(t.rows,[heads]+rows):
  for i,(c,v) in enumerate(zip(row.cells,vals)):
   c.text=v;c.width=Inches(widths[i])
 for col,w in zip(t._tbl.tblGrid.gridCol_lst,widths):col.w=Inches(w)
 format_table(t)
 return t

def format_table(t):
 for rowidx,row in enumerate(t.rows):
  for cell in row.cells:
   for p in cell.paragraphs:
    p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.left_indent=Pt(0);p.paragraph_format.right_indent=Pt(0)
    p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(2)
    for r in p.runs:
     r.font.size=Pt(9)
     if rowidx==0:r.bold=True

def change(doc):
 # Add a native-schema comparison in the data chapter, before the distribution section.
 a=heading(doc,'3.4.1. Phân bố nhãn và độ dài URL')
 before(a,'Đối chiếu cột gốc và đầu vào dùng chung','Heading 3')
 before(a,'Bảng sau phân biệt cột sẵn có với đặc trưng thật sự sử dụng. Hai tệp gốc có lần lượt 56 cột (A) và 26 cột (B), tính cả URL và nhãn; số cột không phải số đặc trưng đưa vào mô hình.')
 cap=before(a,'Bảng 3.5. Đối chiếu cột gốc và đầu vào dùng chung của hai bộ dữ liệu')
 cap.paragraph_format.first_line_indent=Pt(0);cap.paragraph_format.left_indent=Pt(0)
 table(doc,a,['Nhóm','A: PhiUSIIL','B: URL-Phish v2','Cách sử dụng'],SCHEMA,[.91,1.58,1.61,1.94])
 before(a,'RF và LinearSVC tính lại cùng 17 đặc trưng lexical từ chuỗi URL cho cả A và B. Character CNN dùng chuỗi ký tự URL đã mã hóa, không nhận vector 17 cột; không đưa HTML, DNS hay nội dung website vào các mô hình này. Tên cột gần giống trong hai tệp không chứng minh thuật toán hoặc tiền xử lý tương đồng.')
 before(a,'Đọc theo nhóm đặc trưng: scheme HTTPS có quan hệ với nhãn đảo chiều giữa hai nguồn; nhóm path và các dấu chịu ảnh hưởng cách ghi dấu /, còn query không rỗng hiếm hơn ở A. Độ dài URL và hostname có trung vị cao hơn ở phishing trong cả hai train, nhưng phân phối có thể chồng lấp. Những khác biệt đã lượng hóa ở trên gợi ý nguy cơ shortcut, không chứng minh nguyên nhân duy nhất của lỗi hay quy tắc nhận diện chung.')
 # One list entry, after 3.4 and before chapter 4 entries.
 in_list=False;after=False;inserted=False
 for p in doc.paragraphs:
  if p.text=='DANH MỤC BẢNG':in_list=True;continue
  if p.style.name.startswith('Heading') and p.text=='CHƯƠNG 1. GIỚI THIỆU':break
  if in_list and p.text.startswith('Bảng 3.4.'):
   new=__import__('copy').deepcopy(p._p);p._p.addnext(new)
   newp=__import__('docx.text.paragraph',fromlist=['Paragraph']).Paragraph(new,p._parent)
   newp.text='Bảng 3.5. Đối chiếu cột gốc và đầu vào dùng chung của hai bộ dữ liệu'
   newp.paragraph_format.first_line_indent=Pt(0);inserted=True;break
 assert inserted
 # Replace the existing grouped V0 table, not the detailed feature glossary or results.
 cap=caption(doc,'Bảng 4.2. Nhóm đặc trưng URL-only của V0')
 el=cap._p.getnext(); matches=[t for t in doc.tables if t._tbl is el];assert len(matches)==1
 t=matches[0];oldrows=len(t.rows)
 assert oldrows==11
 for row in list(t.rows)[1:]:t._tbl.remove(row._tr)
 for row in GROUPS:t.add_row()
 for row,vals in zip(t.rows,[['Nhóm','Đặc trưng V0','Ý nghĩa / phạm vi tính']]+GROUPS):
  for cell,value in zip(row.cells,vals):cell.text=value
 format_table(t)
 # Clarify the source code behavior and location of 17 feature definitions.
 a=heading(doc,'Ý nghĩa các đặc trưng URL được sử dụng')
 before(a,'Bảng 4.2 chia 17 đặc trưng theo phạm vi cú pháp để thuận tiện đối chiếu, không theo mức quan trọng. Các dấu được đếm trên toàn URL: slash gồm cả hai dấu trong ://; path_length không tách thư mục và tên tệp. Không có các đặc trưng entropy hostname, số dấu theo thư mục/tệp, PathLevel hay Phish_hints trong V0 này.')

for edition in ('theo-mau','chi-tiet'):
 doc=Document(SRC/f'Bao-cao-{edition}-rut-gon.docx');change(doc)
 out=HERE/f'Bao-cao-{edition}-nhom-dac-trung.docx';doc.save(out)
 new=Document(out);assert zipfile.ZipFile(out).testzip() is None
 assert len(new.inline_shapes)==20 and len(new.tables)==37
 for t in new.tables:
  for row in t.rows:
   for c in row.cells:
    for p in c.paragraphs:assert p.paragraph_format.first_line_indent.pt==0
 alltext='\n'.join(p.text for p in new.paragraphs)+'\n'+'\n'.join(c.text for t in new.tables for r in t.rows for c in r.cells)
 for n in features:assert n in alltext,n
 for token in ('14.042/15.053','9.445/13.738','F1','34,84%/92,52%'):assert token in alltext
 print(out.name,len(new.tables),'tables',len(new.inline_shapes),'images')
