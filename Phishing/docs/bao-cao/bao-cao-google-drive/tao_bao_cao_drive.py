"""Build an editable academic report from previously saved aggregates.

No dataset, live URL, DNS, model fitting or row-level outputs are accessed.
Requires python-docx and Pillow. Outputs files only in this report directory.
"""
from pathlib import Path
import json
import re
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
TV3=ROOT/'Phishing/du-an/thanh-vien/tv3-thai'
NOTES=TV3/'ghi-chu'
SOURCE=NOTES/'BAO-CAO-THUC-NGHIEM-THANH-PHAN-VALIDATION.md'
EDA=NOTES/'hinh-eda-thanh-phan/EDA-THANH-PHAN-AGGREGATE.json'
OUT=HERE/'Bao-cao-phishing-URL-cross-dataset-day-du.docx'
PLOTS=HERE/'hinh'
PLOTS.mkdir(parents=True,exist_ok=True)
BLUE='164968';NAVY='12344D';TEAL='217D79';LIGHT='E8F2F6';TEXT='223748'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def make_eda_figures():
    summary=json.loads(EDA.read_text(encoding='utf8'))
    rows=[r for r in summary['lexical'] if r['partition']=='train']
    font=ImageFont.truetype(FONT,24);small=ImageFont.truetype(FONT,19);bold=ImageFont.truetype(BOLD,29)
    im=Image.new('RGB',(1400,560),'white');d=ImageDraw.Draw(im)
    d.text((35,22),'Phân bố path trên train theo nguồn và lớp',font=bold,fill='#12344d')
    d.text((35,66),'Tỷ lệ theo dòng; duplicate được giữ',font=small,fill='#526776')
    colors=['#306b9a','#e59a36','#42a378']; names=['Rỗng','Chỉ /','Non-root']
    for i,r in enumerate(rows):
        y=120+i*83;label=f"{r['source']} · {'benign' if r['label']==0 else 'phishing'}"
        d.text((35,y+13),label,font=font,fill='#12344d')
        shares=[1-r['has_any_path_rate'],r['root_slash_only_rate'],r['has_non_root_path_rate']]
        x=310
        for value,color in zip(shares,colors):
            w=950*value
            if w>0:d.rectangle((int(x),y,int(x+w),y+50),fill=color)
            if w>95:d.text((int(x+w/2)-35,y+12),f'{100*value:.1f}%',font=small,fill='white')
            x+=w
    for i,(name,color) in enumerate(zip(names,colors)):
        x=315+240*i;d.rectangle((x,490,x+19,509),fill=color);d.text((x+28,486),name,font=small,fill='#12344d')
    im.save(PLOTS/'eda-path.png',optimize=True)
    im=Image.new('RGB',(1400,590),'white');d=ImageDraw.Draw(im)
    d.text((35,22),'HTTPS và query không rỗng trên train',font=bold,fill='#12344d')
    d.text((35,66),'Tỷ lệ theo lớp; không suy ra quan hệ nhân quả',font=small,fill='#526776')
    for i,r in enumerate(rows):
        y=120+i*85;d.text((35,y+14),f"{r['source']} · {'benign' if r['label']==0 else 'phishing'}",font=font,fill='#12344d')
        for j,(field,color) in enumerate((('https_rate','#306b9a'),('has_query_rate','#dd8935'))):
            v=r[field];yy=y+j*26;w=900*v
            if w>0:d.rectangle((310,yy,int(310+w),yy+19),fill=color)
            d.text((int(320+w),yy-2),f'{100*v:.1f}%',font=small,fill='#12344d')
    d.rectangle((315,505,334,524),fill='#306b9a');d.text((345,500),'HTTPS',font=small,fill='#12344d')
    d.rectangle((530,505,549,524),fill='#dd8935');d.text((560,500),'Query không rỗng',font=small,fill='#12344d')
    im.save(PLOTS/'eda-https-query.png',optimize=True)


def shade(cell,color):
    tcPr=cell._tc.get_or_add_tcPr();shd=tcPr.find(qn('w:shd'))
    if shd is None:shd=OxmlElement('w:shd');tcPr.append(shd)
    shd.set(qn('w:fill'),color)


def hyperlink(paragraph,text,url):
    rel=paragraph.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
    link=OxmlElement('w:hyperlink');link.set(qn('r:id'),rel)
    run=OxmlElement('w:r');prop=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'176B91');prop.append(color)
    underline=OxmlElement('w:u');underline.set(qn('w:val'),'single');prop.append(underline);run.append(prop)
    t=OxmlElement('w:t');t.text=text;run.append(t);link.append(run);paragraph._p.append(link)


def rich(p,text):
    text=re.sub(r'<!--.*?-->','',text).strip()
    token=re.compile(r'(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))')
    cursor=0
    for m in token.finditer(text):
        if m.start()>cursor:p.add_run(text[cursor:m.start()])
        piece=m.group()
        if piece.startswith('**'):p.add_run(piece[2:-2]).bold=True
        elif piece.startswith('`'):
            rr=p.add_run(piece[1:-1]);rr.italic=True
        else:
            label,url=re.match(r'\[([^\]]+)\]\(([^)]+)\)',piece).groups()
            if url.startswith(('http://','https://')):hyperlink(p,label,url)
            else:p.add_run(label)
        cursor=m.end()
    if cursor<len(text):p.add_run(text[cursor:])
    return p


def set_repeat_table_header(row):
    trPr=row._tr.get_or_add_trPr(); element=OxmlElement('w:tblHeader');element.set(qn('w:val'),'true');trPr.append(element)


def add_table(doc,rows):
    if len(rows)<2:return
    count=max(len(row) for row in rows)
    # Wide markdown tables are split into two printable panels. Repeat the
    # identifying columns to keep each numeric value attributable to a row.
    if count>7:
        first=rows[0]
        identity=2 if first[:3]==['Nguồn','Tập','Benign'] else 3
        remaining=count-identity
        cut=(remaining+1)//2
        for index, selection in enumerate((list(range(identity))+list(range(identity,identity+cut)),
                                           list(range(identity))+list(range(identity+cut,count)))):
            p=doc.add_paragraph();p.paragraph_format.space_before=Pt(3)
            r=p.add_run(f'Bảng (phần {index+1}/2; lặp lại cột định danh)');r.italic=True;r.font.size=Pt(8)
            add_table(doc,[[row[j] if j<len(row) else '' for j in selection] for row in rows])
        return
    table=doc.add_table(rows=0, cols=count);table.style='Table Grid';table.alignment=WD_TABLE_ALIGNMENT.CENTER
    table.autofit=True
    for i,values in enumerate(rows):
        cells=table.add_row().cells
        if i==0:set_repeat_table_header(table.rows[-1])
        for j,cell in enumerate(cells):
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if i==0:shade(cell,NAVY)
            p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(1);p.paragraph_format.space_before=Pt(1)
            val=values[j] if j<len(values) else ''
            rich(p,val)
            for r in p.runs:
                r.font.name='Arial';r.font.size=Pt(7.2 if count>=8 else 8.2 if count>=6 else 9)
                if i==0:r.bold=True;r.font.color.rgb=RGBColor(255,255,255)
            if j and count>=5:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph().paragraph_format.space_after=Pt(1)


def add_caption(doc,text):
    p=doc.add_paragraph(style='Caption');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;rich(p,text)


def render_md(doc,markdown):
    lines=markdown.splitlines();i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line or line.startswith('<!--'):i+=1;continue
        if line.startswith('|'):
            table=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                raw=lines[i].strip().strip('|');cells=[c.strip() for c in raw.split('|')]
                if not all(re.fullmatch(r':?-+:?',x.replace(' ','')) for x in cells):table.append(cells)
                i+=1
            add_table(doc,table);continue
        img=re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)',line)
        if img:
            caption,ref=img.groups()
            map_={'hinh-eda-thanh-phan/eda-path-train.svg':PLOTS/'eda-path.png',
                  'hinh-eda-thanh-phan/eda-https-query-train.svg':PLOTS/'eda-https-query.png'}
            path=map_.get(ref,NOTES/ref)
            if not path.exists():raise FileNotFoundError(f'Figure not found: {ref}')
            para=doc.add_paragraph();para.alignment=WD_ALIGN_PARAGRAPH.CENTER
            para.add_run().add_picture(str(path),width=Inches(6.3))
            add_caption(doc,caption);i+=1;continue
        if line.startswith('## '):
            h=doc.add_heading(level=1);rich(h,line[3:]);i+=1;continue
        if line.startswith('### '):
            h=doc.add_heading(level=2);rich(h,line[4:]);i+=1;continue
        if line.startswith('- '):
            para=doc.add_paragraph(style='List Bullet');rich(para,line[2:]);i+=1;continue
        para=doc.add_paragraph();rich(para,line);i+=1


def setup(doc):
    sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.left_margin=Cm(2.2);sec.right_margin=Cm(1.8);sec.top_margin=Cm(2);sec.bottom_margin=Cm(2)
    sec.different_first_page_header_footer=True
    normal=doc.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(10.5);normal.font.color.rgb=RGBColor.from_string(TEXT)
    normal.paragraph_format.space_after=Pt(5);normal.paragraph_format.line_spacing=1.15
    for name,size in [('Title',24),('Heading 1',17),('Heading 2',13),('Heading 3',11)]:
        st=doc.styles[name];st.font.name='Arial';st.font.size=Pt(size);st.font.bold=True;st.font.color.rgb=RGBColor.from_string(NAVY if name!='Heading 2' else TEAL)
        st.paragraph_format.space_before=Pt(12);st.paragraph_format.space_after=Pt(5);st.paragraph_format.keep_with_next=True
    doc.styles['Caption'].font.name='Arial';doc.styles['Caption'].font.size=Pt(9);doc.styles['Caption'].font.italic=True
    hp=sec.header.paragraphs[0];hp.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    hr=hp.add_run('BÁO CÁO NGHIÊN CỨU · PHISHING URL');hr.font.size=Pt(8);hr.font.color.rgb=RGBColor.from_string(TEAL)
    fp=sec.footer.paragraphs[0];fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
    fr=fp.add_run('Báo cáo thăm dò  |  Trang ');fr.font.size=Pt(8)
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');fp._p.append(field)


def cover(doc):
    for _ in range(3):doc.add_paragraph()
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run('BÁO CÁO NGHIÊN CỨU VÀ THỰC NGHIỆM');r.bold=True;r.font.size=Pt(14);r.font.color.rgb=RGBColor.from_string(TEAL)
    doc.add_paragraph()
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run('PHÂN LOẠI URL PHISHING\nVÀ ĐÁNH GIÁ CHÉO DATASET');r.bold=True;r.font.name='Arial';r.font.size=Pt(23);r.font.color.rgb=RGBColor.from_string(NAVY)
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run('Cơ sở lý thuyết · EDA · Ablation · Phân tích bất định');r.italic=True;r.font.size=Pt(13)
    for _ in range(4):doc.add_paragraph()
    for text in ('Đơn vị / học phần: [Cần xác nhận]','Giảng viên hướng dẫn: [Cần xác nhận]',
                 'Nhóm / thành viên thực hiện: [Cần xác nhận]','Thời gian nộp: [Cần xác nhận]'):
        p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run(text)
    doc.add_paragraph();p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run('BẢN THĂM DÒ — CHƯA XÁC NHẬN TRIỂN KHAI');r.bold=True;r.font.color.rgb=RGBColor.from_string('A54B32')
    doc.add_page_break()


INTRO='''## TÓM TẮT
Báo cáo khảo sát phân loại URL phishing trong điều kiện chéo nguồn: PhiUSIIL (A) và URL-Phish (B). Các thí nghiệm mới huấn luyện Random Forest và LinearSVC trên train nguồn, chọn ngưỡng theo validation nguồn, sau đó mô tả validation của A/B. Các biến thể V0, V1, V2, H+S, H+P và H+Q nhằm đánh giá vai trò của hostname, scheme, path và query; chuẩn hóa root V3 chưa được chạy do xung đột nhãn ở key sau chuẩn hóa.
Kết quả thăm dò đáng chú ý: LinearSVC A→B trên validation có FPR 92,39% ở V0 và 0,78% ở V2, nhưng recall giảm từ 98,68% xuống 30,96%. Thêm query vào V2 tăng recall lên 43,93% và F1 lên 53,77%, song FPR tăng lên 2,66%. Khác biệt F1 có khoảng bootstrap còn bao gồm 0; không thể rút ra một con số cải thiện chung hay một model sẵn sàng triển khai. Test A/B đã được xem trước khi thiết kế các vòng thăm dò, và chưa có cohort C độc lập.
Nguồn A và môi trường tạm của lần chạy trước không còn ở phiên bổ sung EDA; EDA được dẫn xuất từ thống kê aggregate train/validation đã lưu, không phải lần kiểm tra mới trên CSV gốc. Báo cáo này không chứa dataset, URL/domain thô, model hay score từng dòng.

## MỤC LỤC NỘI DUNG
Chương 1. Giới thiệu, mục tiêu và phạm vi\nChương 2. Cơ sở lý thuyết và phương pháp\nChương 3. Dữ liệu, thiết kế thực nghiệm và ranh giới đánh giá\nChương 4. EDA chi tiết và dịch chuyển phân bố\nChương 5. Kết quả ablation và so sánh tương đối\nChương 6. Bất định và bootstrap theo domain\nChương 7. Thảo luận, giới hạn và khuyến nghị\nChương 8. Tái hiện và hướng tiếp theo\nTài liệu tham khảo và nguồn số liệu

## DANH MỤC VIẾT TẮT
EDA: Exploratory Data Analysis — phân tích dữ liệu thăm dò.\nRF: Random Forest — rừng ngẫu nhiên.\nSVM/SVC: Support Vector Machine / Classifier — bộ phân loại dựa trên margin.\nTP, FP, TN, FN: dương tính đúng, dương tính giả, âm tính đúng, âm tính giả.\nTPR/Recall: tỷ lệ phát hiện trong nhóm phishing. FPR: tỷ lệ báo nhầm trong nhóm benign.\nROC-AUC: diện tích dưới đường cong ROC. AP: average precision. PSL: Public Suffix List. JS: Jensen–Shannon divergence.

## CHƯƠNG 1. GIỚI THIỆU, MỤC TIÊU VÀ PHẠM VI
### 1.1. Bối cảnh và vấn đề
Các chỉ số rất cao khi train và đánh giá cùng nguồn có thể che khuất khó khăn khi mô hình áp dụng lên dữ liệu từ nguồn khác. Trong kết quả lịch sử, RF A→A test có F1 0,9896 trong khi A→B test đạt 0,1668 với FPR 93,28%; đây là dữ liệu test đã xem, chỉ được nêu như bối cảnh khám phá, không dùng làm bằng chứng xác nhận giải pháp mới.
### 1.2. Câu hỏi nghiên cứu
Một là, thành phần URL và tỷ lệ lớp thay đổi như thế nào giữa A và B? Hai là, khi chỉ bỏ cờ HTTPS hoặc thay biểu diễn bằng hostname, các chỉ số theo cùng model và cùng tập validation đích thay đổi thế nào? Ba là, thêm từng nhóm HTTPS, path hoặc query vào hostname tạo ra đánh đổi nào giữa FPR, recall, F1, AP và ROC-AUC? Bốn là, những giới hạn nào ngăn kết luận triển khai hoặc gán quan hệ nhân quả?
### 1.3. Phạm vi và đóng góp
Báo cáo tổng hợp dữ liệu đã được phép sử dụng và kết quả sẵn có; không thu thập nguồn mới, không mở URL, không thực hiện thí nghiệm test mới. Đóng góp gồm diễn giải nền tảng học máy và đánh giá, EDA theo lớp/nguồn, ablation có đối chứng trên validation, khoảng bootstrap ghép cặp theo domain và kế hoạch xác nhận tiếp theo. Báo cáo không tuyên bố mô hình phát hiện mọi URL độc hại hay chứng minh nguyên nhân duy nhất của sai lệch.
'''

DESIGN='''## CHƯƠNG 3. DỮ LIỆU VÀ THIẾT KẾ THỰC NGHIỆM
### 3.1. Nguồn và nhãn
A là PhiUSIIL; nhãn gốc 0/1 được ánh xạ sang phishing/benign theo metadata. B là URL-Phish v2; nhãn gốc benign/phishing được giữ tương ứng 0/1. A có 235.795 dòng đầu vào, 1.392 URL parser không hỗ trợ và 234.403 dòng hợp lệ; B có 116.600 dòng đầu vào, 40 URL không hỗ trợ và 116.560 dòng hợp lệ. Đây là số audit cũ trên toàn file, không phải kiểm chứng lại hai file trong phiên hiện tại [9, 10].
### 3.2. Phân vùng và ranh giới
Audit trước dùng PSL offline `tldextract==5.3.0`, seed 42 và partition global theo registrable-domain; duplicate được giữ, canonical URL gốc xung đột nhãn khiến audit dừng. Runner phát triển mới đọc chuỗi URL các phân vùng để kiểm group/collision, nhưng bỏ qua trường nhãn test và URL không hỗ trợ, không trích feature/score test. CSV parser vẫn parse byte của cả dòng, vì vậy đây là ranh giới nghiên cứu trong code chứ không phải một hàng rào bảo mật hoàn chỉnh. Lần kiểm tra EDA hiện tại chỉ nạp aggregate đã có rồi lọc train/validation.
### 3.3. Quy trình và cấu hình
Thử nghiệm thành phần tái fit V0/V2 và fit ba view H+S/H+P/H+Q: 5 view × 2 model × 2 nguồn = 20 model, mỗi model đánh giá trên hai nguồn validation = 40 ô. RF dùng 150 cây; LinearSVC đi cùng scaler fit trên train. Ngưỡng được chọn độc lập trên source-validation theo quy tắc FPR ≤1% khi đủ hỗ trợ. Sau khi các model/ngưỡng được khóa trong bộ nhớ, mới mô tả các ô validation; 48 phép bootstrap so candidate với V0/V2, 200 mẫu theo domain. Những con số này được tái trình bày từ JSON, không có fit mới trong lúc dựng báo cáo.
### 3.4. Xung đột nhãn và bảo mật
Audit phát hiện key root-normalized có nhãn train/validation mâu thuẫn. V3 bị chặn; không tự đổi nhãn, xóa/gộp record hay dùng test để xử lý. H+P chỉ trích đặc trưng path gốc và không phải V3. Cỡ nhóm nhỏ được suppress theo policy cũ, song suppression không ngăn mọi suy luận từ tổng hoặc phần bù, không phải đảm bảo ẩn danh. Báo cáo chỉ chứa bảng/hình tổng hợp; quyền chia sẻ cần được người dùng quản lý trên Drive.
'''

REFERENCES='''## TÀI LIỆU THAM KHẢO VÀ NGUỒN SỐ LIỆU
[1] L. Breiman. Random Forests. Machine Learning 45, 5–32, 2001. https://doi.org/10.1023/A:1010933404324
[2] scikit-learn. Permutation feature importance: cách tính và giới hạn với đặc trưng tương quan. https://scikit-learn.org/stable/modules/permutation_importance.html
[3] scikit-learn. LinearSVC API và mô tả squared hinge/liblinear. https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html
[4] Le và cộng sự. URLNet: Learning a URL Representation with Deep Learning for Malicious URL Detection. https://arxiv.org/abs/1802.03162
[5] T. Saito, M. Rehmsmeier. The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets. PLOS ONE, 2015. https://doi.org/10.1371/journal.pone.0118432
[6] R. Geirhos và cộng sự. Shortcut Learning in Deep Neural Networks. https://arxiv.org/abs/2004.07780
[7] I. Gulrajani, D. Lopez-Paz. In Search of Lost Domain Generalization. https://arxiv.org/abs/2007.01434
[8] D. Arp và cộng sự. Dos and Don'ts of Machine Learning in Computer Security. USENIX Security 2022. https://www.usenix.org/conference/usenixsecurity22/presentation/arp
[9] UCI Machine Learning Repository. PhiUSIIL Phishing URL Dataset, dataset card và quy ước nhãn gốc. https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
[10] Mendeley Data. URL-Phish Dataset, version 2. https://data.mendeley.com/datasets/65z9twcx3r/2
[11] T. Berners-Lee và cộng sự. RFC 3986: Uniform Resource Identifier, Generic Syntax. https://www.rfc-editor.org/rfc/rfc3986
[12] R. Fielding và cộng sự. RFC 9110: HTTP Semantics, §4.2.3. https://www.rfc-editor.org/rfc/rfc9110#section-4.2.3
[13] scikit-learn. Average precision API và quy tắc tính AP. https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html
[14] scikit-learn. ROC-AUC API, standardized partial AUC. https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html
[15] scikit-learn. Probability calibration. https://scikit-learn.org/stable/modules/calibration.html
[16] PhreshPhish: nguồn thảo luận benchmark và độ độc lập theo thời gian. https://arxiv.org/html/2507.10854v1
[N1] `KET-QUA-CHAN-DOAN-CHEO-DATASET.json`: audit, lexical_summary, baseline và score diagnostics tổng hợp của lần chạy lịch sử; có chứa kết quả test đã từng được xem. Phần EDA mới lọc train/validation.
[N2] `KET-QUA-ABLATION-VALIDATION.json`: V0/V1/V2, 24 ô validation và bootstrap; V3 bị chặn theo audit.
[N3] `KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json`: 40 ô validation, 48 phép ghép cặp và subgroup cho V0/V2/H+S/H+P/H+Q.
[N4] `EDA-THANH-PHAN-AGGREGATE.json`: thống kê dẫn xuất từ [N1]/[N3], gồm 8 nhóm train/validation và JS theo ba phân hoạch cố định; không chứa dữ liệu URL thô. Nguồn, cấu hình và script tái tạo nằm trong workspace dự án; người đọc cần được cấp quyền riêng để nhận các tệp đó.
'''


def section_between(s,start,end):return s.split(start,1)[1].split(end,1)[0]


def main():
    make_eda_figures()
    src=SOURCE.read_text(encoding='utf8')
    theory=section_between(src,'<!-- CO-SO-LY-THUYET START -->','<!-- CO-SO-LY-THUYET END -->')
    theory=theory.replace('## 0. Cơ sở lý thuyết và phương pháp','## CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ PHƯƠNG PHÁP')
    for i in range(1,6):theory=theory.replace(f'### 0.{i}.',f'### 2.{i}.')
    theory+='\n'+(HERE/'LY-THUYET-BO-SUNG.md').read_text(encoding='utf8')
    eda=section_between(src,'<!-- EDA-CHI-TIET START -->','<!-- EDA-CHI-TIET END -->')
    eda=eda.replace('## 1A. EDA chi tiết: chất lượng, cấu trúc và dịch chuyển A/B','## CHƯƠNG 4. EDA CHI TIẾT VÀ DỊCH CHUYỂN PHÂN BỐ')
    for i in range(1,6):eda=eda.replace(f'### 1A.{i}.',f'### 4.{i}.')
    pct='## 1. Cách tính'+section_between(src,'## 1. Cách tính','<!-- EDA-CHI-TIET START -->')
    pct=pct.replace('## 1. Cách tính “phần trăm cải thiện”','## CHƯƠNG 5. KẾT QUẢ VÀ SO SÁNH CẢI THIỆN')
    later=src.split('<!-- EDA-CHI-TIET END -->',1)[1]
    later=later.replace('## 2. Ba thực nghiệm mới: tách nhóm đặc trưng','### 5.2. Ba thực nghiệm thành phần bổ sung')
    later=later.replace('## 3. Bootstrap: biến thể mới so với V2','## CHƯƠNG 6. BẤT ĐỊNH VÀ BOOTSTRAP THEO DOMAIN')
    later=later.replace('## 4. Đọc kết quả và giới hạn','## CHƯƠNG 7. THẢO LUẬN, GIỚI HẠN VÀ KHUYẾN NGHỊ')
    later=later.replace('## 5. Tái hiện và tiếp theo','## CHƯƠNG 8. TÁI HIỆN VÀ HƯỚNG TIẾP THEO')
    doc=Document();setup(doc);cover(doc)
    for section in (INTRO,theory,DESIGN,eda,pct,later,REFERENCES):render_md(doc,section)
    props=doc.core_properties;props.title='Phân loại URL phishing và đánh giá chéo dataset';props.subject='Cơ sở lý thuyết, EDA và ablation thăm dò';props.author='Nhóm nghiên cứu [cần xác nhận]'
    if OUT.exists():raise FileExistsError('Report already exists; refusing to overwrite')
    doc.save(OUT)
    print(f'Created {OUT} ({OUT.stat().st_size} bytes)')
    print(f'Paragraphs: {len(doc.paragraphs)}, tables: {len(doc.tables)}, figures: {len(doc.inline_shapes)}')

if __name__=='__main__':main()
