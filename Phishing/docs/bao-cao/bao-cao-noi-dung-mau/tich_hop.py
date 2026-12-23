"""Tái tạo hai bản Word và bản XeLaTeX từ báo cáo gốc; chèn trực tiếp vào chương."""
from pathlib import Path
from docx import Document
from docx.shared import Cm,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from hashlib import sha256
import ast,zipfile,re,shutil,importlib.util
P=Path(__file__).resolve().parent; R=P.parent
module=ast.parse((R/'bao-cao-mo-rong/tao_bo_sung.py').read_text())
T=next(ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign) and any(getattr(x,'id','')=='texts' for x in n.targets))
# Bố cục thêm theo vai trò được ghi trong kế hoạch; TV1 chưa được gán tên.
BLANK1=[('h','Thành viên 1: Random Forest, Logistic Regression và EBM — chờ bổ sung'),('p','Theo bảng phân công đề xuất, thành viên 1 tự thực hiện toàn bộ pipeline cho RF, Logistic Regression và EBM trên A/B/C; danh tính TV1 và việc duyệt EBM cần nhóm xác nhận. Không gán tên hoặc khẳng định đã hoàn tất.'),('p','RF — nguồn huấn luyện và đích, split, cấu hình, ngưỡng, F1/precision/recall/FPR và TN/FP/FN/TP: __________________________'),('p','Logistic Regression — nguồn huấn luyện và đích, split, cấu hình, ngưỡng, F1/precision/recall/FPR và TN/FP/FN/TP: __________________________'),('p','EBM — trạng thái phê duyệt; cấu hình/bagging, nguồn, ngưỡng, chỉ số và ma trận nhầm lẫn: __________________________'),('p','[Chèn các hình EDA, biểu đồ F1, ma trận nhầm lẫn, giải thích và nhận xét thực tế; ghi đường dẫn bằng chứng, model–source–target và ngưỡng.]')]
BLANK2=[('h','Thành viên 2 (@Tân): Logistic Regression, SVM và XGBoost — chờ bổ sung'),('p','Theo phân công đề xuất, @Tân tự thực hiện toàn bộ pipeline cho Logistic Regression, SVM tuyến tính và XGBoost trên A/B/C, đồng thời review pipeline thành viên 3. Các kết quả dưới đây chưa được cung cấp.'),('p','Logistic Regression — nguồn huấn luyện và đích, split, cấu hình, ngưỡng, F1/precision/recall/FPR và TN/FP/FN/TP: __________________________'),('p','SVM tuyến tính — phiên bản, scaler, C, nguồn/đích, ngưỡng margin, chỉ số và ma trận nhầm lẫn: __________________________'),('p','XGBoost — cấu hình, early stopping trên validation nguồn, nguồn/đích, ngưỡng, chỉ số và ma trận nhầm lẫn: __________________________'),('p','[Chèn hình EDA, F1, ma trận nhầm lẫn và phân tích lỗi thực tế; ghi mã, seed, nguồn và bằng chứng review.]')]
AUDIT=[('h','Dữ liệu nguồn C (CompPhish v4) — chờ nhóm kiểm định'),('p','Nguồn C là ứng viên theo kế hoạch, chưa xác nhận quyền sử dụng, mapping nhãn, audit, tệp hay đủ hai lớp. Không đưa vào các kết quả A/B đã thực hiện.'),('p','Thành viên 1 / @Tân / @Thái bổ sung: phiên bản, quyền, hash, số lớp, xử lý URL, kiểm trùng và split: __________________________'),('p','[Chèn EDA và kết quả các hướng A/B/C sau khi có bằng chứng; ô chưa chạy giữ trống.]')]
ASSIGN=[('h','Phân công thực hiện và phạm vi kết quả'),('p','Kế hoạch đề xuất: thành viên 1 (chưa gán tên) phụ trách RF, Logistic Regression, EBM; thành viên 2 @Tân phụ trách Logistic Regression, SVM tuyến tính, XGBoost; thành viên 3 @Thái phụ trách RF, SVM tuyến tính, Character CNN. Mỗi người thực hiện pipeline đầy đủ, không chia cứng một người chỉ làm dữ liệu hoặc báo cáo. Protocol A/B/C và việc gán TV1 cần nhóm phê duyệt.'),('p','Phần đã có trong tài liệu này là kết quả của @Thái trên A/B; chỉ có baseline CNN một epoch. Kết quả của TV1, @Tân và nguồn C được chừa trống. Các mô hình trùng nhau dùng để kiểm chéo, không tự xem là phép thử độc lập.'),('p','Thành viên 1 / MSSV: __________; @Tân / MSSV: __________; @Thái / MSSV: __________. Trạng thái phê duyệt, đối chiếu và đường dẫn minh chứng: __________________________')]
def theo_nguon(items, source):
 return [(k, v.replace(' — chờ bổ sung', f' (nguồn {source}) — chờ bổ sung').replace('trên A/B/C', f'với nguồn huấn luyện {source}').replace('nguồn huấn luyện và đích', f'nguồn huấn luyện {source} và từng đích').replace('nguồn/đích', f'nguồn {source}/từng đích')) for k,v in items]
REVIEW=[('h','Tổng hợp liên thành viên — chờ bổ sung'),('p','Nhóm bổ sung đối chiếu RF TV1–@Thái, Logistic Regression TV1–@Tân và SVM @Tân–@Thái; chỉ so trực tiếp khi manifest, nguồn/đích, feature, cấu hình và seed tương thích. Khác biệt/giới hạn: __________________________'),('p','Tổng hợp F1 lớp phishing, precision, recall, FPR và confusion matrix cho từng model–source–target; so sánh 3×3 chỉ khi đủ dữ liệu thật, không suy kết quả từ ô thiếu. Biểu đồ và nhận xét: __________________________')]
fig_numbers={'eda-phan-bo-nhan.png':('3.3','3.3'),'eda-do-dai-url.png':('3.4','3.4'),'f1-train-a.png':('5.6','4.8'),'cm-rf-a-a.png':('5.7','4.9'),'cm-rf-a-b.png':('5.8','4.10'),'f1-train-b.png':('6.3','4.11'),'cm-rf-b-a.png':('6.4','4.12'),'cm-rf-b-b.png':('6.5','4.13')}
def entries(ix,detail=False):
 a=[]
 for i in ix:
  k,v=T[i]
  if k=='s':continue
  if k=='i':
   name,cap=v.split('|');cap=re.sub(r'Hình PL\.\d+', 'Hình '+fig_numbers[name][int(detail)],cap);a.append(('i',name+'|'+cap))
  else:a.append((k,v))
 return a

def blocks(detail):
 if not detail:
  return [ ('CHƯƠNG 2. CƠ SỞ LÝ THUYẾT',ASSIGN),('2.2. Các độ đo đánh giá', [('h','2.1.1. Cơ sở toán học của các mô hình')]+entries([1,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22])),('2.3. Kiến thức mở rộng ngoài chương trình',[('h','2.2.1. Ma trận nhầm lẫn, F1 và chọn ngưỡng')]+entries([3,4,5,6,7,23,24,25])),('CHƯƠNG 4. PHƯƠNG PHÁP',[('h','3.5. Phân bố nhãn và độ dài URL')]+entries([30,31,32,33,34])+AUDIT),('5.2. Mô hình được chọn và độ tin cậy',[('h','5.1.1. F1 và ma trận nhầm lẫn baseline của @Thái')]+entries([35,38,39,40,41])),('CHƯƠNG 6. KẾT QUẢ TRÊN BỘ 2 (URL-PHISH V2)',theo_nguon(BLANK1,'A')+theo_nguon(BLANK2,'A')),('6.2. Xử lý mất cân bằng lớp',[('h','6.1.1. F1 và ma trận nhầm lẫn baseline của @Thái')]+entries([36,37,42,43,44])),('CHƯƠNG 7. TỔNG HỢP, TRIỂN KHAI VÀ KẾT LUẬN',theo_nguon(BLANK1,'B')+theo_nguon(BLANK2,'B')),('7.2. Triển khai',REVIEW) ]
 return [ ('CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ PHƯƠNG PHÁP',ASSIGN),('2.3. Chỉ số đánh giá và chọn ngưỡng',[('h','2.2.1. Công thức các mô hình')]+entries([1,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22],True)),('2.4. Cơ sở lý thuyết SHAP',[('h','2.3.1. Ma trận nhầm lẫn, F1 và chọn ngưỡng')]+entries([3,4,5,6,7,23,24,25],True)),('3.4. Huấn luyện baseline, kiểm định và đối chứng',[('h','3.3.4. Phân bố nhãn và độ dài URL')]+entries([30,31,32,33,34],True)+AUDIT),('4.2. Kiểm định siêu tham số: so sánh cục bộ với baseline',[('h','4.1.1. F1 và ma trận nhầm lẫn baseline @Thái')]+entries([35,38,39,40,41,36,37,42,43,44],True)),('KẾT LUẬN VÀ HƯỚNG TIẾP TỤC',BLANK1+BLANK2+REVIEW)]

def add_before(anchor,kind,v):
 if kind=='i':
  name,cap=v.split('|');p=anchor.insert_paragraph_before();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(P/'hinh'/name),width=Cm(13))
  q=anchor.insert_paragraph_before(cap);q.alignment=WD_ALIGN_PARAGRAPH.CENTER
  for run in q.runs:run.italic=True;run.font.size=Pt(12)
  return
 p=anchor.insert_paragraph_before(v);p.style='Heading 3' if kind=='h' else 'Normal';p.paragraph_format.line_spacing=1.5
 if kind=='e':p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 for run in p.runs:run.font.name='Times New Roman';run.bold=False

def word(source,out,detail):
 doc=Document(source)
 # Ảnh cũ được giữ nguyên dữ liệu nhưng thay bảng màu tại tầng media theo hash.
 for p in doc.paragraphs:
  for run in p.runs:
   if 'sắc xám thể hiện giá trị tương đối' in run.text:
    run.text=run.text.replace('sắc xám thể hiện giá trị tương đối','màu xanh–hồng thể hiện giá trị tương đối')
 for anchor,items in blocks(detail):
  ps=[p for p in doc.paragraphs if p.text==anchor and p.style.name.startswith('Heading')];assert len(ps)==1,(anchor,len(ps))
  for k,v in items:add_before(ps[0],k,v)
 # Bổ sung danh mục hình tĩnh nếu tài liệu gốc có.
 if not detail:
  anchor=next(p for p in doc.paragraphs if p.text=='DANH MỤC BẢNG')
  for name,(a,b) in fig_numbers.items():add_before(anchor,'p','Hình '+a+'. '+name.replace('.png','').replace('-',' '))
 temp=P/'_temp.docx';doc.save(temp)
 original={}
 for f in (R/'bieu-do-shap').glob('*.png'):original[sha256(f.read_bytes()).hexdigest()]=f.name
 original[sha256((R/'bao-cao-viet-moi/kien-truc-charcnn-den-trang.png').read_bytes()).hexdigest()]='cnn.png'
 original[sha256((R/'bao-cao-theo-mau-tieuluan/phan-bo-path-train.png').read_bytes()).hexdigest()]='path.png'
 with zipfile.ZipFile(temp) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
  replaced=[]
  for info in z.infolist():
   data=z.read(info.filename)
   if info.filename.startswith('word/media/') and sha256(data).hexdigest() in original:
    name=original[sha256(data).hexdigest()];f=P/'hinh'/name
    assert f.exists(),f;data=f.read_bytes();replaced.append(name)
   w.writestr(info,data)
 temp.unlink();assert len(replaced)==10,replaced
 d=Document(out);assert len(d.inline_shapes)==18
 print(out.name,'images=',len(d.inline_shapes),'tables=',len(d.tables),'recolored=',replaced)
word(R/'bao-cao-theo-mau-tieuluan/Bao-cao-phishing-theo-mau-Tieuluan-co-bieu-do.docx',P/'Bao-cao-theo-mau-noi-dung-mau.docx',False)
word(R/'bao-cao-chi-tiet-shap/Bao-cao-chi-tiet-EDA-SHAP-co-bieu-do.docx',P/'Bao-cao-chi-tiet-noi-dung-mau.docx',True)
# Dự án LaTeX dùng cùng vị trí trong bản bảy chương và công thức toán native từ bản đã xây dựng.
spec=importlib.util.spec_from_file_location('latex_original',R/'bieu-do-shap/tao_phien_ban.py'); old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
allmath=next(ast.literal_eval(n.value.args[0]) for n in module.body if isinstance(n,ast.Assign) and any(getattr(x,'id','')=='maths' for x in n.targets)); assert len(allmath)==12,len(allmath)
mathmap=dict(zip([4,5,6,9,10,13,16,17,20,21,24,27],allmath)); eq={T[i][1]:m for i,m in mathmap.items()}
def latex(items):
 out=[]
 for k,v in items:
  if k=='h':out.append(r'\subsection*{'+old.esc(v)+'}')
  elif k=='i':
   f,c=v.split('|');out.append(old.figure(f,c))
  elif k=='e':out.append(r'\['+eq[v]+r'\]')
  else:out.append(old.prose(v)+'\n')
 return '\n'.join(out)+'\n'
tex=(R/'bao-cao-latex/bao-cao.tex').read_text().replace('sắc xám thể hiện giá trị tương đối','màu xanh–hồng thể hiện giá trị tương đối')
for anchor,items in blocks(False):
 cmd=(r'\chapter*{' if anchor.startswith('CHƯƠNG') else r'\section*{')+old.esc(anchor)+'}'
 assert tex.count(cmd)==1,(anchor,tex.count(cmd));tex=tex.replace(cmd,latex(items)+cmd)
L=P/'latex';(L/'hinh').mkdir(parents=True,exist_ok=True)
for f in (R/'bao-cao-latex/hinh').glob('*.png'):shutil.copy2(P/'hinh'/f.name,L/'hinh'/f.name)
for f in (P/'hinh').glob('*.png'):shutil.copy2(f,L/'hinh'/f.name)
(L/'bao-cao.tex').write_text(tex);(L/'README.md').write_text('Biên dịch XeLaTeX hai lần (hoặc Overleaf chọn XeLaTeX). Nội dung, hình màu và các phần chờ bổ sung được đặt vào chương. Chưa kiểm chứng biên dịch trong môi trường hiện tại.\n')
with zipfile.ZipFile(P/'Bao-cao-LaTeX-noi-dung-mau.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in L.rglob('*'):
  if f.is_file():z.write(f,Path('latex')/f.relative_to(L))
print('LaTeX:',tex.count(r'\begin{figure}'),'figures, ZIP test',zipfile.ZipFile(P/'Bao-cao-LaTeX-noi-dung-mau.zip').testzip())
