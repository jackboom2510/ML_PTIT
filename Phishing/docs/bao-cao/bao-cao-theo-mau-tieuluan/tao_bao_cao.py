"""Compile the detailed report from saved aggregates without retraining models."""
from pathlib import Path
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
NOTES=ROOT/'Phishing/du-an/thanh-vien/tv3-thai/ghi-chu'
load=lambda name:json.loads((NOTES/name).read_text(encoding='utf-8'))
base=load('KET-QUA-CHAN-DOAN-CHEO-DATASET.json')
tuning=load('KET-QUA-KIEM-DINH-SIEU-THAM-SO.json')
abl=load('KET-QUA-ABLATION-VALIDATION.json')
comp=load('KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json')
sh=load('KET-QUA-SHAP-VA-EDA-DAC-TRUNG.json')
assert len(sh['shap'])==16 and all(z['max_additivity_error']<1e-5 for z in sh['shap'])
assert sh['audit']['input_sha256']==base['audit']['input_sha256']==tuning['audit']['input_sha256']

def pnum(x,n=2):
    q=Decimal('1.'+'0'*n) if n else Decimal('1')
    return str(Decimal(str(x)).quantize(q,rounding=ROUND_HALF_UP)).replace('.',',')
def pct(x,n=2):return pnum(Decimal(str(x))*100,n)
def count(x):return f'{x:,}'.replace(',','.')
def mdtable(headers,rows):
    assert all(len(row)==len(headers) for row in rows)
    def cell(x):return str(x).replace('|','/').replace('\n',' ')
    return '| '+' | '.join(map(cell,headers))+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(cell,row))+' |' for row in rows)
def tab(caption,headers,rows):return caption+'\n\n'+mdtable(headers,rows)

features=[('Độ dài URL','url_length','Số ký tự của toàn chuỗi'),('Hostname','host_length','Số ký tự hostname'),('Path','path_length','Số ký tự path'),('Query','query_length','Số ký tự query'),('Chữ số, chữ cái','digits; letters','Số chữ số và chữ cái trong toàn URL'),('Dấu ký tự','dot, hyphen, underscore','Số dấu chấm, gạch nối và gạch dưới trong URL'),('Dấu ký tự','slash, question, equal','Số dấu /, ? và = trong URL'),('Dấu ký tự','ampersand, percent, at','Số dấu &, % và @ trong URL'),('Scheme','https','1 nếu scheme HTTPS, ngược lại 0'),('Entropy','entropy','Entropy ký tự tính trong toàn chuỗi')]
replace={}
replace['FEATURE_DEFINITION']=tab('Bảng 2.1. Nhóm đặc trưng URL-only của V0',['Nhóm','Tên cột','Mô tả'],features)
replace['CLEANING']=tab('Bảng 3.1. Dữ liệu đầu vào và lọc URL',['Dataset','Số dòng đầu vào','URL không hỗ trợ','Số dòng giữ lại'],[[s,count(base['audit']['input_rows'][s]),count(base['audit']['excluded_unsupported_urls'][s]),count(base['audit']['included_rows'][s])] for s in ('A','B')])
rows=[]
for s in ('A','B'):
 for part in ('train','validation','test'):
  d=base['audit']['class_counts'][s][part]; rows.append([s,part,count(d['0']),count(d['1']),count(d['0']+d['1']),pct(d['1']/(d['0']+d['1']))])
replace['SPLIT']=tab('Bảng 3.2. Phân bố nhãn sau lọc theo dataset và phân vùng',['Dataset','Tập','Benign','Phishing','Tổng','Phishing (%)'],rows)
lex={(r['source'],r['partition'],r['label']):r for r in base['lexical_summary']}
rows=[]
for s in ('A','B'):
 for label in (0,1):
  r=lex[s,'train',label];rows.append([s,'Benign' if label==0 else 'Phishing',pct(r['https_rate']),pct(1-r['has_any_path_rate']),pct(r['root_slash_only_rate']),pct(r['has_non_root_path_rate']),pct(r['has_query_rate'])])
replace['EDA_STRUCTURE']=tab('Bảng 3.3. Cấu trúc URL theo dataset và nhãn trên train (%)',['Dataset','Nhãn','HTTPS','Path rỗng','Path /','Path khác','Có query'],rows)
eda={(r['source'],r['label'],r['feature']):r for r in sh['eda_train']}
feature_names=['url_length','host_length','path_length','query_length','digits','letters','dot','hyphen','underscore','slash','question','equal','ampersand','percent','at','https','entropy']
rows=[]
for name in feature_names:
 vals=[]
 for s,l in [('A',0),('A',1),('B',0),('B',1)]:
  r=eda[s,l,name]; n=2 if name=='entropy' else 0
  vals.append(f"{pnum(r['median'],n)} [{pnum(r['q1'],n)}–{pnum(r['q3'],n)}]")
 rows.append([name]+vals)
replace['EDA_QUANTILES']=tab('Bảng 3.4. Trung vị [Q1–Q3] của 17 đặc trưng theo dataset và nhãn trên train',['Đặc trưng','A benign','A phishing','B benign','B phishing'],rows)
rows=[]
for name in feature_names:
 vals=[pct(eda[s,l,name]['nonzero_rate']) for s,l in [('A',0),('A',1),('B',0),('B',1)]]
 rows.append([name]+vals)
replace['EDA_NONZERO']=tab('Bảng 3.5. Tỷ lệ đặc trưng khác 0 theo dataset và nhãn trên train (%)',['Đặc trưng','A benign','A phishing','B benign','B phishing'],rows)
rows=[]
for entry in tuning['selection']:
 for candidate in entry['candidates']:
  params=', '.join(f'{k}={v}' for k,v in candidate['params'].items())
  if candidate['params']==entry['selected_params']:params+=' *'
  rows.append([entry['source'],entry['model'],params,*[pct(f['average_precision'],4) for f in candidate['folds']],pct(candidate['mean_ap'],4),pct(candidate['std_ap_population'],4)])
replace['CV_GRID']=tab('Bảng 3.6. AP (%) qua ba fold train; * là cấu hình được chọn',['Dataset train','Mô hình','Cấu hình','Fold 1','Fold 2','Fold 3','TB','ĐLC'],rows)
rows=[]
for model in ('RF','LinearSVC','CharCNN'):
 for s,t in (('A','A'),('A','B'),('B','A'),('B','B')):
  r=next(x for x in base['results'] if (x['model'],x['source'],x['target'])==(model,s,t))
  rows.append([model,s,t,*[pct(r[k]) for k in ('precision','recall','f1','fpr')]])
replace['BASELINE']=tab('Bảng 4.1. Baseline trên test đã quan sát (%)',['Mô hình','Dataset train','Dataset test','Precision','Recall','F1','FPR'],rows)
for model,key,num in [('RF','TUNED_RF','4.2'),('LinearSVC','TUNED_SVC','4.3')]:
 rows=[]
 for s,t in (('A','A'),('A','B'),('B','A'),('B','B')):
  for variant,label in (('baseline','Baseline'),('tuned','Sau CV')):
   r=next(x for x in tuning['results'] if (x['model'],x['source'],x['target'],x['variant'],x['partition'])==(model,s,t,variant,'test'))
   rows.append([model,s,t,label,*[pct(r[k]) for k in ('recall','f1','fpr')]])
 replace[key]=tab(f'Bảng {num}. {model}: baseline và sau kiểm định, trên test (%)',['Mô hình','Dataset train','Dataset test','Cấu hình','Recall','F1','FPR'],rows)
for variant,key,num in [('V1','ABL_V1','4.4'),('V2','ABL_V2','4.5'),('H+S','ABL_HS','4.6'),('H+P','ABL_HP','4.7'),('H+Q','ABL_HQ','4.8')]:
 data=abl if variant in ('V1','V2') else comp
 idx={(x['view'],x['model'],x['source'],x['target']):x for x in data['cells']}
 rows=[]
 for model in ('RF','LinearSVC'):
  for s,t in (('A','A'),('A','B'),('B','A'),('B','B')):
   for view in ('V0',variant):
    r=idx[view,model,s,t];assert r['status']=='ok'
    rows.append([model,s,t,view,*[pct(r[k]) for k in ('recall','f1','fpr')]])
 replace[key]=tab(f'Bảng {num}. Đối chiếu {variant} với V0 trên validation (%)',['Mô hình','Dataset train','Dataset validation','Cấu hình','Recall','F1','FPR'],rows)
for model,key,num in [('RF','SHAP_RF','4.9'),('LinearSVC','SHAP_SVC','4.10')]:
 rows=[]
 for s,t in (('A','A'),('A','B'),('B','A'),('B','B')):
  r=next(x for x in sh['shap'] if (x['model'],x['source'],x['target'],x['variant'])==(model,s,t,'tuned'))
  for cls in r['class_summaries']:
   top=sorted(cls['feature_groups'],key=lambda g:g['mean_absolute_shap'],reverse=True)[:3]
   val='; '.join(f"{g['group']} {pnum(g['mean_absolute_shap'],4)}" for g in top)
   rows.append([model,s,t,'Benign' if cls['label']==0 else 'Phishing',count(cls['groups']),val])
 replace[key]=tab(f'Bảng {num}. SHAP nhóm: {model} sau CV, validation (100 dòng/nhãn)',['Mô hình','Dataset train','Dataset validation','Nhãn','Miền','Ba nhóm có mean(abs(ΣSHAP)) lớn nhất'],rows)


rows=[]
for model in ('RF','LinearSVC'):
 r=next(x for x in sh['shap'] if (x['model'],x['source'],x['target'],x['variant'])==(model,'A','B','tuned'))
 for cl in r['class_summaries']:
  top=sorted(cl['features'],key=lambda f:f['mean_absolute_shap'],reverse=True)[:5]
  for f in top:
   rows.append([model,'A','B','Benign' if cl['label']==0 else 'Phishing',f['feature'],pnum(f['mean_absolute_shap'],4),pnum(f['mean_signed_shap'],4)])
replace['SHAP_FEATURES']=tab('Bảng 4.11. Năm đặc trưng riêng lẻ lớn nhất theo mean(abs(SHAP)), train A và validation B',['Mô hình','Dataset train','Dataset validation','Nhãn','Đặc trưng','TB trị tuyệt đối','TB có dấu'],rows)

def group(model,s,t,label,name):
 r=next(x for x in sh['shap'] if (x['model'],x['source'],x['target'],x['variant'])==(model,s,t,'tuned'))
 cls=next(x for x in r['class_summaries'] if x['label']==label)
 return next(x for x in cls['feature_groups'] if x['group']==name)
def feat(model,s,t,label,name):
 r=next(x for x in sh['shap'] if (x['model'],x['source'],x['target'],x['variant'])==(model,s,t,'tuned'))
 cls=next(x for x in r['class_summaries'] if x['label']==label)
 return next(x for x in cls['features'] if x['feature']==name)
a=group('RF','A','A',0,'Path')['mean_signed_shap'];b=group('RF','A','B',0,'Path')['mean_signed_shap']
c=feat('LinearSVC','A','A',0,'slash')['mean_signed_shap'];d=feat('LinearSVC','A','B',0,'slash')['mean_signed_shap']
err=max(r['max_additivity_error'] for r in sh['shap'])
replace['SHAP_INTERPRETATION']=(f"Trên RF sau CV huấn luyện A, đóng góp path có dấu trung bình ở 100 benign A-validation là {pnum(a,4)}, "
 f"trong khi ở 100 benign B-validation là +{pnum(b,4)} theo thang đầu ra RF; các mẫu dùng cùng mô hình và cùng nền cây. "
 'Sự khác chiều này phù hợp với khác biệt path quan sát trong EDA, nhưng không chứng minh path gây ra lỗi. '
 f"Với LinearSVC huấn luyện A, đóng góp có dấu trung bình của đặc trưng đếm dấu / ở hai mẫu benign A/B lần lượt là {pnum(c,4)} và +{pnum(d,4)} theo margin. "
 'Dấu / được đếm trên toàn URL; không thể đồng nhất đặc trưng này với chỉ riêng path. '
 f"Sai số cộng tính tuyệt đối lớn nhất trong tất cả các mẫu giải thích là {err:.2e}.")
old=(HERE.parent/'bao-cao-chi-tiet-shap/de-cuong-va-noi-dung.md').read_text(encoding='utf-8')
def section(start,end):
 return old.split(start,1)[1].split(end,1)[0].strip()
replace['LY_THUYET_MODELS']=section('## 2.2. Các mô hình','{{CNN_FIGURE}}')
replace['LY_THUYET_METRICS']=section('## 2.3. Chỉ số đánh giá và chọn ngưỡng','## 2.4. Cơ sở lý thuyết SHAP')
replace['LY_THUYET_SHAP']=section('## 2.4. Cơ sở lý thuyết SHAP','# CHƯƠNG 3.')
replace['FEATURE_BODY']=section('## 2.1. Thành phần URL và biểu diễn đặc trưng','{{FEATURE_DEFINITION}}').replace('Bảng 2.1.', 'bảng dưới đây.')
replace['SHAP_DESIGN']=section('## 3.5. Thiết kế phân tích SHAP','# CHƯƠNG 4.')
replace['TUNING_DESIGN']=section('## 3.4. Huấn luyện baseline, kiểm định và đối chứng','{{CV_GRID}}')
replace['REFERENCES']=section('# TÀI LIỆU THAM KHẢO','# PHỤ LỤC.')
# Split each experiment by training dataset, preserving separate train/test columns.
for key in ('BASELINE','TUNED_RF','TUNED_SVC','ABL_V1','ABL_V2','ABL_HS','ABL_HP','ABL_HQ','SHAP_RF','SHAP_SVC','CV_GRID'):
 full=replace[key]
 lines=full.splitlines(); header=next(line for line in lines if line.startswith('| '))
 columns=[x.strip() for x in header.strip('| ').split('|')]
 source_col=columns.index('Dataset train')
 for source in ('A','B'):
  selected=[]
  for line in lines:
   if not line.startswith('| '): selected.append(line);continue
   cells=[x.strip() for x in line.strip('| ').split('|')]
   if cells[source_col] in (source,'Dataset train','---'):selected.append(line)
  replace[key+'_'+source]='\n'.join(selected)

text=(HERE/'de-cuong-va-noi-dung.md').read_text(encoding='utf-8')
for _ in range(3):
 for k,v in replace.items():text=text.replace('{{'+k+'}}',v)
# Captions follow the chapter in which they appear.
chapter=0; number=0; out=[]
for line in text.splitlines():
 m=re.match(r'# CHƯƠNG (\d+)',line)
 if m: chapter=int(m.group(1)); number=0
 if re.match(r'^Bảng \d+\.\d+\.',line):
  number+=1;line=re.sub(r'^Bảng \d+\.\d+\.',f'Bảng {chapter}.{number}.',line)
 out.append(line)
text='\n'.join(out)
assert set(re.findall(r'\{\{([A-Z_]+)\}\}',text))=={'CNN_FIGURE','PATH_FIGURE'}
(HERE/'noi-dung-day-du.md').write_text(text.replace('{{CNN_FIGURE}}','[Hình 2.1: sơ đồ Character CNN được nhúng trong bản DOCX]').replace('{{PATH_FIGURE}}','[Hình 3.1: phân bố path được nhúng trong bản DOCX]'),encoding='utf-8')

D=Document();sec=D.sections[0]
sec.page_width,sec.page_height=Cm(21),Cm(29.7)
sec.top_margin,sec.bottom_margin,sec.left_margin,sec.right_margin=Cm(3.5),Cm(3),Cm(3.5),Cm(2)
sec.different_first_page_header_footer=True
hp=sec.header.paragraphs[0];hp.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');hp._p.append(field)
for name in ('Normal','Title','Heading 1','Heading 2','Heading 3'):
 st=D.styles[name];st.font.name='Times New Roman';st.font.bold=False;st.font.color.rgb=RGBColor(0,0,0)
 st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
 st.paragraph_format.first_line_indent=Pt(0) if name!='Normal' else Cm(1.27)
 st.paragraph_format.line_spacing=1.5
normal=D.styles['Normal'];normal.font.size=Pt(13);normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
for name,size in [('Heading 1',16),('Heading 2',14),('Heading 3',14)]:
 st=D.styles[name];st.font.size=Pt(size);st.paragraph_format.keep_with_next=True
 st.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER if name=='Heading 1' else WD_ALIGN_PARAGRAPH.LEFT
# Ask Word to update fields, including TOC, when opened.
settings=D.settings.element;update=OxmlElement('w:updateFields');update.set(qn('w:val'),'true');settings.append(update)

def doc_table(lines):
 vals=[[c.strip() for c in line.strip().strip('|').split('|')] for line in lines if line.startswith('|')]
 vals=[r for r in vals if not all(re.fullmatch(r'[- :]+',c or '-') for c in r)]
 cols=len(vals[0]);assert all(len(r)==cols for r in vals)
 tbl=D.add_table(rows=0,cols=cols);tbl.style='Table Grid';tbl.alignment=WD_TABLE_ALIGNMENT.CENTER;tbl.autofit=False
 if cols==8:widths=[1.5,1.7,3.0,1.8,1.8,1.8,1.8,2.1]
 elif cols==7:widths=[2.25,2.0,2.0,2.05,2.35,2.35,2.5]
 elif cols==6:widths=[1.8,1.8,2.1,1.8,1.1,6.9]
 elif cols==5:widths=[3.1,3.1,3.1,3.1,3.1]
 elif cols==4:widths=[3.5,4,4,4]
 else:widths=[3.2,5.4,6.9]
 for col,w in zip(tbl.columns,widths):col.width=Cm(w)
 for i,row in enumerate(vals):
  cells=tbl.add_row().cells
  trpr=tbl.rows[-1]._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
  if i==0:
   hdr=OxmlElement('w:tblHeader');hdr.set(qn('w:val'),'true');trpr.append(hdr)
  for j,(cell,v) in enumerate(zip(cells,row)):
   cell.width=Cm(widths[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   para=cell.paragraphs[0];para.paragraph_format.first_line_indent=Pt(0);para.paragraph_format.line_spacing=1.05
   para.paragraph_format.space_after=Pt(0);para.alignment=WD_ALIGN_PARAGRAPH.CENTER
   r=para.add_run(v);r.font.name='Times New Roman';r.font.size=Pt(11);r.bold=False
   r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
 D.add_paragraph().paragraph_format.space_after=Pt(0)

blocks=text.strip().split('\n\n');inserted_toc=False
def draw_path():
    image=Image.new('RGB',(1600,510),'white');canvas=ImageDraw.Draw(image)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
    small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30)
    canvas.text((30,12),'Phân bố path trên train theo nguồn và nhãn',font=title,fill='black')
    shades=['#e1e1e1','#999999','#3d3d3d'];labels=['Rỗng','Chỉ /','Khác /']
    for i,(s,l) in enumerate([('A',0),('A',1),('B',0),('B',1)]):
        r=lex[s,'train',l]; values=[1-r['has_any_path_rate'],r['root_slash_only_rate'],r['has_non_root_path_rate']]
        y=80+i*85;canvas.text((30,y+9),s+' — '+('benign' if l==0 else 'phishing'),font=font,fill='black')
        x=300
        for j,(value,col) in enumerate(zip(values,shades)):
            w=round(value*1160)
            if w>0:
                canvas.rectangle((x,y,x+w,y+49),fill=col,outline='black',width=2)
                if w>95:canvas.text((x+9,y+10),pct(value)+'%',font=small,fill='white' if j==2 else 'black')
            x+=w
    for i,(label,col) in enumerate(zip(labels,shades)):
        x=320+i*310;canvas.rectangle((x,448,x+35,478),fill=col,outline='black')
        canvas.text((x+45,448),label,font=small,fill='black')
    path=HERE/'phan-bo-path-train.png';image.save(path);return path

for block in blocks:
 lines=block.splitlines()
 if block=='{{PATH_FIGURE}}':
  img=draw_path();p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0);p.add_run().add_picture(str(img),width=Cm(15))
  p=D.add_paragraph('Hình 3.1. Phân bố loại path theo nguồn và nhãn trên train');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0)
  for r in p.runs:r.font.size=Pt(12);r.bold=False
  continue
 if block=='{{CNN_FIGURE}}':
  img=HERE.parent/'bao-cao-viet-moi/kien-truc-charcnn-den-trang.png'
  p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0);p.add_run().add_picture(str(img),width=Cm(13.7))
  p=D.add_paragraph('Hình 2.1. Kiến trúc Character CNN baseline');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0)
  continue
 if lines[0].startswith('|'):
  doc_table(lines);continue
 if lines[0].startswith('#'):
  for line in lines:
   m=re.match(r'^(#{1,3})\s+(.*)',line)
   if m:
    title=m.group(2)
    if title=='LỜI CẢM ƠN' and not inserted_toc:
     D.add_page_break();D.add_heading('MỤC LỤC',level=1)
     p=D.add_paragraph();p.paragraph_format.first_line_indent=Pt(0)
     fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'TOC \\o "1-3" \\h \\z \\u');p._p.append(fld)
     D.add_paragraph('Cập nhật mục lục trong Word sau khi hoàn tất dàn trang (Ctrl+A, F9).')
     D.add_page_break();inserted_toc=True
    elif title=='CHƯƠNG 1. GIỚI THIỆU':
     D.add_page_break();D.add_heading('DANH MỤC HÌNH',level=1)
     for caption in ('Hình 2.1. Kiến trúc Character CNN baseline','Hình 3.1. Phân bố loại path theo nguồn và nhãn trên train'):
      p=D.add_paragraph(caption);p.paragraph_format.first_line_indent=Pt(0)
     D.add_page_break();D.add_heading('DANH MỤC BẢNG',level=1)
     for caption in re.findall(r'^Bảng \d+\.\d+\..*$',text,re.M):
      p=D.add_paragraph(caption);p.paragraph_format.first_line_indent=Pt(0)
     D.add_page_break()
    elif title.startswith('CHƯƠNG '):D.add_page_break()
    D.add_heading(title,level=len(m.group(1)))
  continue
 if re.match(r'^Bảng \d+\.\d+\.',lines[0]):
  for line in lines:
   p=D.add_paragraph(line);p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.keep_with_next=True
   for r in p.runs:r.font.size=Pt(12);r.bold=False
  continue
 if lines[0].startswith('[') and re.match(r'^\[\d+\]',lines[0]):
  for line in lines:
   p=D.add_paragraph(line);p.paragraph_format.first_line_indent=Pt(0)
  continue
 p=D.add_paragraph(' '.join(lines))
 for r in p.runs:r.bold=False
out=HERE/'Bao-cao-phishing-theo-mau-Tieuluan.docx';D.save(out)
print(f'Written {out}; tables={len(D.tables)}, paragraphs={len(D.paragraphs)}, inline_images={len(D.inline_shapes)}; max_additivity_error={err:.3g}')
