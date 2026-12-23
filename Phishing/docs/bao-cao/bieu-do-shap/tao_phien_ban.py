"""Tạo bản DOCX có hình và dự án LaTeX từ nội dung báo cáo đã kiểm tra."""
from pathlib import Path
import re,shutil,zipfile
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE=Path(__file__).resolve().parent
REPORTS=HERE.parent
MODEL=REPORTS/'bao-cao-theo-mau-tieuluan'
DETAIL=REPORTS/'bao-cao-chi-tiet-shap'
LATEX=REPORTS/'bao-cao-latex'
figs={
 'https':('https-train.png','Tỷ lệ HTTPS theo nguồn và nhãn trên train; mỗi cột tính trong từng nhóm.'),
 'fpr':('fpr-baseline.png','FPR của các baseline trên test A/B đã quan sát; ngưỡng chọn trên validation nguồn.'),
 'rfaa':('shap-rf-a-a.png','SHAP của RF sau CV: train A, validation A.'),
 'rfab':('shap-rf-a-b.png','SHAP của RF sau CV: train A, validation B.'),
 'rfba':('shap-rf-b-a.png','SHAP của RF sau CV: train B, validation A.'),
 'rfbb':('shap-rf-b-b.png','SHAP của RF sau CV: train B, validation B.'),
 'svcaa':('shap-linearsvc-a-a.png','SHAP của LinearSVC sau CV: train A, validation A; thang margin.'),
 'svcab':('shap-linearsvc-a-b.png','SHAP của LinearSVC sau CV: train A, validation B; thang margin.'),
}
explain='Mỗi chấm là một dòng ẩn danh; mỗi mẫu validation gồm 100 benign và 100 phishing, được cân bằng có chủ ý. Vị trí ngang là giá trị SHAP, sắc xám thể hiện giá trị tương đối của từng đặc trưng. Không so trực tiếp SHAP RF với LinearSVC do khác thang và nền; không suy luận nhân quả.'

def add_after(anchor, kind, text=None, path=None):
 node=OxmlElement('w:p');anchor._p.addnext(node);p=Paragraph(node,anchor._parent)
 p.style='Normal';p.paragraph_format.line_spacing=1.5
 if kind=='image':
  p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(path),width=Cm(14.3))
 elif kind=='caption':
  p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run(text);r.italic=True;r.bold=False;r.font.name='Times New Roman';r.font.size=Pt(12);r.font.color.rgb=RGBColor(0,0,0)
 else:
  r=p.add_run(text);r.bold=False;r.font.name='Times New Roman';r.font.size=Pt(13)
 return p

def find(doc,text,last=False):
 matches=[p for p in doc.paragraphs if p.text==text]
 assert matches,(text,'not found')
 return matches[-1] if last else matches[0]

def insert_block(doc, anchor_text, entries, intro=None, last=False):
 a=find(doc,anchor_text,last)
 for number,key in reversed(entries):
  filename,desc=figs[key];add_after(a,'caption',f'Hình {number}. {desc}');add_after(a,'image',path=HERE/filename)
 if intro:add_after(a,'text',intro)

def replace(doc,old,new):
 for p in doc.paragraphs:
  if old in p.text:
   # These paragraphs contain one content run in the original generator.
   for run in p.runs:
    if old in run.text:run.text=run.text.replace(old,new)

def docx_main():
 d=Document(MODEL/'Bao-cao-phishing-theo-mau-Tieuluan.docx')
 replace(d,'Hình 3.1. Phân bố loại path','Hình 3.2. Phân bố loại path')
 # Danh mục hình tĩnh chưa có số trang; cập nhật lại trong Word sau khi dàn trang.
 listing=find(d,'Hình 3.2. Phân bố loại path theo nguồn và nhãn trên train')
 listing.insert_paragraph_before('Hình 3.1. Tỷ lệ URL có HTTPS theo nguồn và nhãn trên train')
 for line in reversed(['Hình 5.1. Tỷ lệ cảnh báo nhầm của ba baseline trên test A/B','Hình 5.2. SHAP RF: train A, validation A','Hình 5.3. SHAP LinearSVC: train A, validation A','Hình 5.4. SHAP RF: train A, validation B','Hình 5.5. SHAP LinearSVC: train A, validation B','Hình 6.1. SHAP RF: train B, validation A','Hình 6.2. SHAP RF: train B, validation B']):add_after(listing,'text',line)
 replace(d,'Không lưu URL, tên miền, background hay giá trị SHAP từng dòng.','Không xuất URL, tên miền, background hay bảng giá trị SHAP từng dòng; biểu đồ chấm thể hiện vị trí SHAP của từng dòng ẩn danh.')
 insert_block(d,'6.6. Giải thích mô hình bằng SHAP',[('6.1','rfba'),('6.2','rfbb')],explain)
 insert_block(d,'5.5. Giải thích mô hình bằng SHAP',[('5.2','rfaa'),('5.3','svcaa'),('5.4','rfab'),('5.5','svcab')],explain)
 insert_block(d,'5.1. So sánh các mô hình',[('5.1','fpr')])
 insert_block(d,'3.4. So sánh hai bộ dữ liệu',[('3.1','https')])
 out=MODEL/'Bao-cao-phishing-theo-mau-Tieuluan-co-bieu-do.docx';d.save(out);return out

def docx_detail():
 d=Document(DETAIL/'Bao-cao-chi-tiet-EDA-SHAP.docx')
 replace(d,'Không lưu URL, tên miền, background hay giá trị SHAP từng dòng.','Không xuất URL, tên miền, background hay bảng giá trị SHAP từng dòng; biểu đồ chấm thể hiện vị trí SHAP của từng dòng ẩn danh.')
 insert_block(d,'4.4. SHAP theo nhóm đặc trưng và nhãn',[('4.2','rfaa'),('4.3','rfab'),('4.4','rfba'),('4.5','rfbb'),('4.6','svcaa'),('4.7','svcab')],explain)
 insert_block(d,'4.1. Baseline trước kiểm định siêu tham số',[('4.1','fpr')])
 insert_block(d,'Hình 3.1. Phân bố loại path theo nguồn và nhãn trên train',[('3.2','https')])
 out=DETAIL/'Bao-cao-chi-tiet-EDA-SHAP-co-bieu-do.docx';d.save(out);return out

SPECIAL={'\\':r'\textbackslash{}','{':r'\{','}':r'\}','%':r'\%','&':r'\&','#':r'\#','_':r'\_','$':r'\$','~':r'\textasciitilde{}','^':r'\textasciicircum{}','Σ':r'\ensuremath{\Sigma}','φ':r'\ensuremath{\varphi}','₀':r'\textsubscript{0}','ₓ':r'\textsubscript{x}','ⱼ':r'\textsubscript{j}','→':r'\ensuremath{\rightarrow}','∈':r'\ensuremath{\in}','−':r'\ensuremath{-}','∪':r'\ensuremath{\cup}','≤':r'\ensuremath{\leq}','⊆':r'\ensuremath{\subseteq}'}
def esc(text):return ''.join(SPECIAL.get(ch,ch) for ch in text)
def prose(text):
 parts=re.split(r'(https?://\S+)',text)
 return ''.join(r'\url{'+p+'}' if p.startswith(('https://','http://')) else esc(p) for p in parts)

def figure(filename,caption):
 return '\n'.join([r'\begin{figure}[H]',r'\centering',r'\includegraphics[width=.95\textwidth]{hinh/'+filename+'}',r'\caption{'+esc(caption)+'}',r'\end{figure}',''])
def fig_number(key,num):return figure(figs[key][0],f'Hình {num}. '+figs[key][1])

def table(caption, rows):
 n=len(rows[0]);assert n>=2 and all(len(r)==n for r in rows)
 # Widths include intercolumn padding in the text width and scale with column count.
 width=f'{(1/n):.6f}\\textwidth-2\\tabcolsep'
 spec='|'+('|'.join([r'>{\raggedright\arraybackslash}p{\dimexpr '+width+r'\relax}']*n))+'|'
 out=[r'{\footnotesize',r'\setlength{\tabcolsep}{3pt}',r'\begin{longtable}{'+spec+'}',r'\caption{'+esc(caption)+r'}\\',r'\hline',' & '.join(map(prose,rows[0]))+r' \\ \hline',r'\endfirsthead',r'\hline',' & '.join(map(prose,rows[0]))+r' \\ \hline',r'\endhead']
 out.extend(' & '.join(map(prose,r))+r' \\ \hline' for r in rows[1:]);out.extend([r'\end{longtable}','}','']);return '\n'.join(out)

def make_latex():
 LATEX.mkdir(exist_ok=True);(LATEX/'hinh').mkdir(exist_ok=True)
 for filename,_ in figs.values():shutil.copy2(HERE/filename,LATEX/'hinh'/filename)
 shutil.copy2(REPORTS/'bao-cao-viet-moi/kien-truc-charcnn-den-trang.png',LATEX/'hinh/cnn.png')
 shutil.copy2(MODEL/'phan-bo-path-train.png',LATEX/'hinh/path.png')
 src=(MODEL/'noi-dung-day-du.md').read_text(encoding='utf-8')
 src=src.replace('Không lưu URL, tên miền, background hay giá trị SHAP từng dòng.','Không xuất URL, tên miền, background hay bảng giá trị SHAP từng dòng; biểu đồ chấm thể hiện vị trí SHAP của từng dòng ẩn danh.')
 lines=src.splitlines();out=[r'''% XeLaTeX; nội dung: noi-dung-day-du.md và các hình SHAP đã đối chiếu.
\documentclass[13pt,a4paper]{extreport}
\usepackage{fontspec}
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{TeX Gyre Termes}}
\usepackage[top=35mm,bottom=30mm,left=35mm,right=20mm]{geometry}
\usepackage{setspace,graphicx,float,longtable,array,caption,amsmath,amssymb,hyperref,fancyhdr,titlesec}
\hypersetup{hidelinks,breaklinks=true}
\setstretch{1.5}
\setlength{\parindent}{1.27cm}
\setlength{\parskip}{0pt}
\setlength{\emergencystretch}{3em}
\titleformat{\chapter}{\normalfont\Large}{\thechapter}{1em}{}
\titleformat{\section}{\normalfont\large}{\thesection}{1em}{}
\titleformat{\subsection}{\normalfont\normalsize}{\thesubsection}{1em}{}
\captionsetup{labelformat=empty,listformat=empty,font=small}
\pagestyle{fancy}\fancyhf{}\fancyhead[C]{\thepage}\renewcommand{\headrulewidth}{0pt}
\begin{document}
\begin{center}
{\Large PHÂN LOẠI URL PHISHING VÀ ĐÁNH GIÁ KHẢ NĂNG TỔNG QUÁT HÓA GIỮA HAI NGUỒN DỮ LIỆU}\\[1.5em]
BÁO CÁO TIỂU LUẬN HỌC MÁY\\[2em]
Cơ sở đào tạo: [Cần xác nhận]\\
Giảng viên hướng dẫn: [Cần xác nhận]\\
Thành viên thực hiện và mã sinh viên: [Cần xác nhận]\\
Lớp và nhóm: [Cần xác nhận]\\
Thời gian: [Cần xác nhận]
\end{center}
\clearpage
\tableofcontents
\clearpage
\renewcommand{\listfigurename}{DANH MỤC HÌNH}
\listoffigures
\clearpage
\renewcommand{\listtablename}{DANH MỤC BẢNG}
\listoftables
\clearpage''']
 # Skip the Markdown cover; it is rendered above.
 i=next(i for i,s in enumerate(lines) if s=='# LỜI CẢM ƠN')
 added=[];ntables=0
 while i<len(lines):
  line=lines[i].strip()
  if not line:i+=1;continue
  if line.startswith('# '):
   name=line[2:];out.extend([r'\chapter*{'+esc(name)+'}',r'\addcontentsline{toc}{chapter}{'+esc(name)+'}']);i+=1;continue
  if line.startswith('### '):
   name=line[4:];out.extend([r'\subsection*{'+esc(name)+'}',r'\addcontentsline{toc}{subsection}{'+esc(name)+'}']);i+=1;continue
  if line.startswith('## '):
   name=line[3:];out.extend([r'\section*{'+esc(name)+'}',r'\addcontentsline{toc}{section}{'+esc(name)+'}'])
   if name=='3.4. So sánh hai bộ dữ liệu':out.append(fig_number('https','3.1'));added.append('https')
   if name=='5.1. So sánh các mô hình':out.append(fig_number('fpr','5.1'));added.append('fpr')
   if name=='5.5. Giải thích mô hình bằng SHAP':
    out.append(prose(explain)+'\n')
    for num,key in [('5.2','rfaa'),('5.3','svcaa'),('5.4','rfab'),('5.5','svcab')]:out.append(fig_number(key,num));added.append(key)
   if name=='6.6. Giải thích mô hình bằng SHAP':
    out.append(prose(explain)+'\n')
    for num,key in [('6.1','rfba'),('6.2','rfbb')]:out.append(fig_number(key,num));added.append(key)
   i+=1;continue
  if line.startswith('[Hình 2.1:'):out.append(figure('cnn.png','Hình 2.1. Kiến trúc Character CNN baseline'));i+=1;continue
  if line.startswith('[Hình 3.1:'):out.append(figure('path.png','Hình 3.2. Phân bố loại path theo nguồn và nhãn trên train'));i+=1;continue
  if line.startswith('SHAP dựa trên giá trị Shapley,'):
   out.append(r'''SHAP dựa trên giá trị Shapley, một cách phân bổ đóng góp của từng đặc trưng cho chênh lệch giữa đầu ra mô hình và giá trị nền [8]. Với $M$ đặc trưng, mô hình giải thích một quan sát $x$ dưới dạng
\[
f(x)=\varphi_0+\sum_{j=1}^{M}\varphi_j(x).
\]
Trong đó $\varphi_0$ là giá trị nền, còn $\varphi_j$ là phần đóng góp được phân bổ cho đặc trưng $j$. Với $F$ là tập $M$ đặc trưng và $v_x(S)$ là giá trị mô hình khi biết tập con $S$ theo cách định nghĩa của bộ giải thích:
\[
\varphi_j(x)=\sum_{S\subseteq F\setminus\{j\}}
\frac{|S|!\,(M-|S|-1)!}{M!}\left[v_x(S\cup\{j\})-v_x(S)\right].
\]
Tổng lấy trên mọi tập con không chứa $j$; trọng số phản ánh các thứ tự khác nhau khi đưa đặc trưng vào mô hình.''')
   i+=1;continue
  if line.startswith('Bảng '):
   j=i+1
   while j<len(lines) and not lines[j].strip():j+=1
   if j<len(lines) and lines[j].lstrip().startswith('|'):
    rs=[]
    while j<len(lines) and lines[j].lstrip().startswith('|'):
     cells=[x.strip() for x in lines[j].strip().strip('|').split('|')]
     if not all(re.fullmatch(r'[-: ]+',c) for c in cells):rs.append(cells)
     j+=1
    out.append(table(line,rs));ntables+=1;i=j;continue
  out.extend([prose(line),'']);i+=1
 out.append(r'\end{document}')
 assert ntables==30,ntables
 assert set(added)==set(figs)
 tex='\n'.join(out)+'\n';(LATEX/'bao-cao.tex').write_text(tex,encoding='utf-8')
 (LATEX/'README.md').write_text('''# Báo cáo LaTeX\n\nNội dung theo báo cáo bảy chương, kèm 6 biểu đồ SHAP và 2 biểu đồ bổ sung. Biểu đồ chấm thể hiện từng dòng validation ẩn danh; không có URL, tên miền hay bảng score từng dòng.\n\n## Biên dịch\n\nCần XeLaTeX và các gói TeX Live thường dùng (fontspec, extsizes, geometry, setspace, graphicx, float, longtable, array, caption, amsmath, hyperref, fancyhdr, titlesec; phông TeX Gyre Termes). Từ thư mục này:\n\n```sh\nxelatex -interaction=nonstopmode -halt-on-error bao-cao.tex\nxelatex -interaction=nonstopmode -halt-on-error bao-cao.tex\n```\n\nHoặc tải toàn bộ thư mục lên Overleaf và chọn XeLaTeX. Nếu có Times New Roman, tài liệu dùng phông đó; nếu không sẽ dùng TeX Gyre Termes. Điền thông tin [Cần xác nhận] trước khi nộp. Số trang/mục lục được tính khi biên dịch.\n''',encoding='utf-8')
 with zipfile.ZipFile(REPORTS/'Bao-cao-phishing-LaTeX.zip','w',zipfile.ZIP_DEFLATED) as z:
  for f in sorted(LATEX.rglob('*')):
   if f.is_file():z.write(f,Path('bao-cao-latex')/f.relative_to(LATEX))
 return ntables,len(added)

if __name__=='__main__':
 print(docx_main());print(docx_detail());print('LaTeX tables, new figures:',make_latex())
