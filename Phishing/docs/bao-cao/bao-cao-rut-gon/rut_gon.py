"""Prepare concise, evidence-only editions from the previous local Word files."""
from pathlib import Path
import re, zipfile
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'bao-cao-bo-cuc-phan-tich-loi'

REMOVALS={
 'Phân công thực hiện và phạm vi kết quả',
 'Dữ liệu nguồn C (CompPhish v4) — chờ nhóm kiểm định',
 'Thành viên 1: Random Forest, Logistic Regression và EBM (nguồn A) — chờ bổ sung',
 'Thành viên 2 (@Tân): Logistic Regression, SVM và XGBoost (nguồn A) — chờ bổ sung',
 'Thành viên 1: Random Forest, Logistic Regression và EBM (nguồn B) — chờ bổ sung',
 'Thành viên 2 (@Tân): Logistic Regression, SVM và XGBoost (nguồn B) — chờ bổ sung',
 'Tổng hợp liên thành viên — chờ bổ sung',
 '5.6. Hiệu chỉnh xác suất và conformal prediction',
 '6.7. Hiệu chỉnh xác suất và conformal prediction',
}
# Remove repetition while keeping definitions, conditions, actual counts and experimental tables.
EXACT_PREFIX_DROP=(
 'zᵢⱼ = (xᵢⱼ − μⱼ)/σⱼ;  pᵢ =',
 'L(w,b) = −(1/n)',
 'μⱼ, σⱼ là trung bình và độ lệch chuẩn đặc trưng j',
 'RF A→B có 14.042 FP trên 15.053 URL lành',
 'Trong chiều B→A, recall RF baseline test là 31,25%',
 'Các bảng dùng 100 dòng cho mỗi lớp trong từng tập validation',
 'SHAP được tính theo từng mô hình train B, cho mẫu validation',
 'Trong đối chứng đã loại miền chung, trùng và che cấu trúc hostname, RF B→A F1 đổi',
)

def para_heading(doc,text):
 matches=[p for p in doc.paragraphs if p.style.name.startswith('Heading') and p.text==text]
 assert len(matches)==1,(text,len(matches))
 return matches[0]

def remove_el(el):el.getparent().remove(el)

def remove_section(doc,title):
 p=para_heading(doc,title);level=int(p.style.name[-1]);cur=p._p.getnext();els=[]
 while cur is not None:
  if cur.tag==qn('w:p'):
   pr=cur.pPr;sty=pr.pStyle.val if pr is not None and pr.pStyle is not None else ''
   m=re.fullmatch(r'Heading([1-6])',sty or '')
   if m and int(m.group(1))<=level:break
  els.append(cur);cur=cur.getnext()
 # Sections removed here contain only text, never tables or images.
 assert all(el.tag==qn('w:p') and not el.xpath('.//a:blip') for el in els),title
 for el in els:remove_el(el)
 remove_el(p._p)

METRICS=(
 'Lấy phishing làm lớp dương, ma trận nhầm lẫn có hàng là nhãn thật và cột là dự đoán: [[TN, FP], [FN, TP]]. Precision = TP/(TP+FP); recall = TP/(TP+FN); F1 = 2TP/(2TP+FP+FN); FPR = FP/(FP+TN); accuracy = (TP+TN)/N. Các tỷ số có mẫu bằng 0 được quy ước 0 trong pipeline. F1 của lớp phishing là chỉ số so sánh chính; precision, recall, FPR, ROC-AUC và average precision (AP) bổ sung thông tin về đánh đổi và khả năng xếp hạng. F1 và AP phụ thuộc tỷ lệ lớp; AP không mặc định là diện tích hình thang của đường PR [7].',
 'Ngưỡng baseline tối đa recall trên validation nguồn với FPR ≤ 1%, nếu có ít nhất 100 dòng benign và 30 nhóm miền benign; nếu không đủ điều kiện hoặc không có ứng viên hữu hạn, mã dùng ngưỡng dự phòng và ghi phương pháp. Ngưỡng được giữ cố định trên test cùng nguồn và chéo nguồn; FPR trên validation không bảo đảm được duy trì ở đích. Group 3-fold CV cho RF/LinearSVC chọn cấu hình theo AP; đây là kiểm định siêu tham số, không phải kiểm thử chéo nguồn. Các bảng fold chỉ báo AP đã lưu, còn bảng test báo F1, precision, recall, FPR, ROC-AUC và AP; không suy thêm metric chưa đo.'
)

def simplify_metrics(doc):
 p=para_heading(doc,'2.2. Các độ đo đánh giá')
 target=para_heading(doc,'2.3. Kiến thức mở rộng ngoài chương trình')
 el=p._p.getnext();to_remove=[]
 while el is not target._p:
  assert el.tag==qn('w:p') and not el.xpath('.//a:blip')
  to_remove.append(el);el=el.getnext()
 for el in to_remove:remove_el(el)
 for text in METRICS:target.insert_paragraph_before(text)

def rebuild_toc(doc):
 a=para_heading(doc,'MỤC LỤC')._p;b=para_heading(doc,'LỜI CẢM ƠN')
 el=a.getnext()
 while el is not b._p:
  nxt=el.getnext();remove_el(el);el=nxt
 for p in doc.paragraphs:
  if p.style.name not in ('Heading 1','Heading 2','Heading 3'):continue
  if not (p.text.startswith('CHƯƠNG ') or p.text in ('TÀI LIỆU THAM KHẢO','PHỤ LỤC. NGUỒN SỐ LIỆU VÀ TÁI LẬP') or re.match(r'^\d+\.\d+\.',p.text)):continue
  e=b.insert_paragraph_before(p.text);e.paragraph_format.first_line_indent=Pt(0)
  e.paragraph_format.left_indent=Pt(12 if p.style.name=='Heading 2' else 24 if p.style.name=='Heading 3' else 0)
 e=b.insert_paragraph_before('Số trang cần cập nhật sau khi dàn trang; có thể thay bằng mục lục tự động.');e.paragraph_format.first_line_indent=Pt(0)

def shorten(doc):
 for title in REMOVALS:remove_section(doc,title)
 simplify_metrics(doc)
 for p in list(doc.paragraphs):
  if p.text.startswith(EXACT_PREFIX_DROP):remove_el(p._p);continue
  if p.text.startswith('Cơ sở đào tạo: [Cần xác nhận]'):
   remove_el(p._p);continue
  if p.text.startswith('Nhóm xin cảm ơn giảng viên và những người đã hỗ trợ'):
   p.text='Nhóm xin chân thành cảm ơn giảng viên và những người đã hỗ trợ trong quá trình học tập và thực hiện đề tài.'
  if p.style.name.startswith('Heading') and p.text in ('5.7. Phân tích lỗi','6.8. Phân tích lỗi'):
   p.text=p.text.replace('5.7.','5.6.').replace('6.8.','6.7.')
  if '@Thái' in p.text:p.text=p.text.replace(' của @Thái','').replace(' baseline @Thái',' baseline')
  if 'mục 5.7' in p.text or 'mục 6.8' in p.text:
   p.text=p.text.replace('mục 5.7','mục 5.6').replace('mục 6.8','mục 6.7')
 rebuild_toc(doc)

for edition in ('theo-mau','chi-tiet'):
 src=SRC/f'Bao-cao-{edition}-bo-cuc-loi.docx';doc=Document(src)
 before=sum(len(p.text) for p in doc.paragraphs)
 shorten(doc)
 out=HERE/f'Bao-cao-{edition}-rut-gon.docx';doc.save(out)
 d=Document(out)
 assert zipfile.ZipFile(out).testzip() is None
 assert len(d.inline_shapes)==20 and len(d.tables)==36
 assert sum(1 for p in d.paragraphs if p.style.name=='Heading 1' and p.text.startswith('CHƯƠNG '))==7
 text='\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(c.text for t in d.tables for r in t.rows for c in r.cells)
 for forbidden in ('chờ bổ sung','chờ nhóm kiểm định','________________','[Chèn','@Tân','@Thái','thành viên 1','thành viên 2'):
  assert forbidden.lower() not in text.lower(),forbidden
 for necessary in ('14.042/15.053','9.445/13.738','3-fold CV','17 đặc trưng','16,68%','47,26%','0,5173','0,7705'):
  assert necessary in text,necessary
 for t in d.tables:
  for r in t.rows:
   for cell in r.cells:
    for p in cell.paragraphs: assert p.paragraph_format.first_line_indent.pt==0
 print(out.name, 'body chars',before,'→',sum(len(p.text) for p in d.paragraphs),'images',len(d.inline_shapes),'tables',len(d.tables))
