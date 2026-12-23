"""Build a new report and a sentence-level editorial screening from saved aggregates.

No raw data, model training, network access, or mutation of earlier reports.
Run with python-docx and Pillow available on PYTHONPATH.
"""
from pathlib import Path
from collections import Counter
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
NOTES = ROOT / 'Phishing/du-an/thanh-vien/tv3-thai/ghi-chu'
SOURCE = HERE / 'noi-dung.md'
MAIN = HERE / 'Bao-cao-phishing-viet-moi.docx'
AUDIT = HERE / 'Ra-soat-tung-cau.docx'
BASE = json.loads((NOTES / 'KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text())
ABL = json.loads((NOTES / 'KET-QUA-ABLATION-VALIDATION.json').read_text())
COMP = json.loads((NOTES / 'KET-QUA-THUC-NGHIEM-THANH-PHAN-VALIDATION.json').read_text())


def pct(x):
    return str((Decimal(str(x)) * 100).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)).replace('.', ',')


def vindex(data):
    return {(c['view'], c['model'], c['source'], c['target']): c for c in data['cells']}


a, c = vindex(ABL), vindex(COMP)
for model in ('RF', 'LinearSVC'):
    for source in ('A', 'B'):
        for target in ('A', 'B'):
            for view in ('V0', 'V2'):
                for key in ('recall', 'f1', 'fpr'):
                    assert a[view, model, source, target][key] == c[view, model, source, target][key]


def setup(doc):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(3.5), Cm(3)
    sec.left_margin, sec.right_margin = Cm(3.5), Cm(2)
    for name in ('Normal', 'Title', 'Heading 1', 'Heading 2', 'Heading 3'):
        style = doc.styles[name]
        style.font.name = 'Times New Roman'
        style.font.bold = False
        style.font.color.rgb = None
        style._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    normal = doc.styles['Normal']
    normal.font.size = Pt(13)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.first_line_indent = Cm(1.27)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for name, size in (('Heading 1',16), ('Heading 2',14), ('Heading 3',14)):
        s=doc.styles[name]; s.font.size=Pt(size); s.font.bold=False
        s.paragraph_format.first_line_indent=Pt(0)
        s.paragraph_format.keep_with_next=True
        s.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER if name=='Heading 1' else WD_ALIGN_PARAGRAPH.LEFT
    doc.styles['Heading 3'].font.italic = True
    footer=sec.footer.paragraphs[0]
    footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.first_line_indent=Pt(0)
    run=footer.add_run(); field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); run._r.addnext(field)


def set_font(run, size=None):
    run.bold=False; run.font.name='Times New Roman'
    if size: run.font.size=Pt(size)
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')


def caption(doc,text):
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.keep_with_next=True
    set_font(p.add_run(text),12)


def no_row_split(row):
    trpr=row._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))


def table(doc, name, rows, widths=None):
    caption(doc, name)
    t=doc.add_table(rows=0, cols=len(rows[0])); t.style='Table Grid'
    t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
    for i,row in enumerate(rows):
        cells=t.add_row().cells; no_row_split(t.rows[-1])
        if i==0:
            pr=t.rows[-1]._tr.get_or_add_trPr();header=OxmlElement('w:tblHeader');header.set(qn('w:val'),'true');pr.append(header)
        for j,(cell,text) in enumerate(zip(cells,row)):
            if widths: cell.width=Cm(widths[j])
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.line_spacing=1.0
            p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0)
            set_font(p.add_run(str(text)),10 if len(row)>5 else 11)


def compare(doc, variant, number):
    data = a if variant in ('V1','V2') else c
    header=['Mô hình / chiều','Recall V0','Recall '+variant,'F1 V0','F1 '+variant,'FPR V0','FPR '+variant]
    rows=[header]
    for m in ('RF','LinearSVC'):
        for s,t in (('A','A'),('A','B'),('B','A'),('B','B')):
            ref=data['V0',m,s,t]; val=data[variant,m,s,t]
            assert ref['status']=='ok' and val['status']=='ok'
            rows.append([f'{m} {s}→{t}']+[pct(x[k]) for k in ('recall','f1','fpr') for x in (ref,val)])
    table(doc, f'Bảng 3.{number}. So sánh {variant} và V0 trên validation (%)', rows, [3.25,2.02,2.02,2.02,2.02,2.02,2.02])


def include(name,doc):
    if name=='BANG_DU_LIEU':
        rows=[['Nguồn / tập','Benign','Phishing','Tổng']]
        for source in ('A','B'):
            for part,label in [('train','Train'),('validation','Validation'),('test','Test')]:
                d=BASE['audit']['class_counts'][source][part];n0,n1=d['0'],d['1']
                rows.append([source+' / '+label,f'{n0:,}'.replace(',','.'),f'{n1:,}'.replace(',','.'),f'{n0+n1:,}'.replace(',','.')])
        table(doc,'Bảng 2.1. Quy mô dữ liệu sau bước kiểm tra URL',rows,[5,3,3,3])
    elif name=='BANG_BASELINE':
        rows=[['Mô hình / chiều','Precision','Recall','F1','FPR']]
        bykey={(x['model'],x['source'],x['target']):x for x in BASE['results']}
        for m in ('RF','LinearSVC','CharCNN'):
            for s,t in (('A','A'),('A','B'),('B','A'),('B','B')):
                d=bykey[m,s,t];rows.append([f'{m} {s}→{t}']+[pct(d[k]) for k in ('precision','recall','f1','fpr')])
        table(doc,'Bảng 3.1. Kết quả baseline trên test đã quan sát (%)',rows,[4,2.5,2.5,2.5,2.5])
    elif name=='HINH_CNN':
        original=HERE.parent/'bao-cao-google-drive/hinh-bo-sung/kien-truc-charcnn-baseline.png'
        gray=HERE/'kien-truc-charcnn-den-trang.png'
        with Image.open(original) as im: im.convert('L').save(gray)
        p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0)
        p.add_run().add_picture(str(gray),width=Cm(13.7))
        p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0)
        set_font(p.add_run('Hình 2.1. Sơ đồ Character CNN baseline'),12)
    else:
        view,num={'BANG_V1':('V1',2),'BANG_V2':('V2',3),'BANG_HS':('H+S',4),'BANG_HP':('H+P',5),'BANG_HQ':('H+Q',6)}[name]
        compare(doc,view,num)


def screening(sentence):
    # These are transparent editorial heuristics, not a measurement of AI origin.
    words=re.findall(r'\S+',sentence); findings=[]
    if len(words)>42: findings.append('Câu dài; cân nhắc tách nếu đọc thành tiếng thấy nặng')
    elif len(words)<6: findings.append('Câu ngắn; kiểm tra liên kết với câu trước')
    else: findings.append('Độ dài vừa; kiểm tra nhịp đọc trong đoạn')
    if re.search(r'\d',sentence): findings.append('Có số liệu hoặc ký hiệu; đối chiếu nguồn và đơn vị')
    if re.search(r'không|chưa|chỉ|cần|giới hạn',sentence,flags=re.I): findings.append('Có điều kiện hoặc giới hạn; giữ đủ khi chỉnh sửa')
    if sentence.count(';') or sentence.count(':'): findings.append('Kiểm tra dấu câu và quan hệ giữa các vế')
    if re.search(r'\b(?:FPR|F1|AP|CNN|RF|SVC|V0|V1|V2|H\+\w|URL|EDA)\b',sentence): findings.append('Thuật ngữ chuyên môn; đối chiếu danh mục viết tắt')
    return len(words),'; '.join(findings)+'.'


def main():
    text=SOURCE.read_text(encoding='utf-8');doc=Document();setup(doc)
    audit=Document();setup(audit)
    audit.add_heading('RÀ SOÁT TỪNG CÂU — BẢN VIẾT MỚI',level=1)
    audit.add_paragraph('Bản rà này liệt kê từng câu văn trong báo cáo và nêu lưu ý biên tập theo quy tắc công khai: độ dài, số liệu, điều kiện, dấu câu và thuật ngữ. Đây là sàng lọc hỗ trợ đọc lại, không phải đánh giá độc lập của biên tập viên, không đo nguồn gốc AI và không bảo đảm kết quả của công cụ phát hiện AI. Các câu trong bảng số liệu, tiêu đề, mục lục và tài liệu tham khảo được đối chiếu riêng, không chấm độ tự nhiên như câu văn.')
    current=''; count=0; seen=Counter(); reading_biblio=False
    for block in text.strip().split('\n\n'):
        if block.startswith('{{') and block.endswith('}}'):
            include(block[2:-2],doc);continue
        lines=block.splitlines()
        if all(line.startswith('#') for line in lines):
            for line in lines:
                match=re.match(r'^(#{1,3})\s+(.+)',line)
                level=len(match.group(1));heading=match.group(2)
                doc.add_heading(heading,level=level)
                current=heading
                reading_biblio=heading=='TÀI LIỆU THAM KHẢO'
            continue
        if '\n' in block and all(not line.endswith(('.', '?', '!')) for line in lines):
            for line in lines:
                p=doc.add_paragraph(line);p.paragraph_format.first_line_indent=Pt(0)
            continue
        if block.startswith('[') and re.match(r'^\[\d+\]',block):
            for line in lines:
                p=doc.add_paragraph(line);p.paragraph_format.first_line_indent=Pt(0)
            continue
        p=doc.add_paragraph(block.replace('\n',' '))
        for r in p.runs:set_font(r)
        # Explicitly exclude lists from prose sentence review.
        if current in ('DANH MỤC HÌNH','DANH MỤC BẢNG','DANH MỤC CHỮ VIẾT TẮT','MỤC LỤC') or reading_biblio: continue
        for sentence in re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-Ỹ])',block.replace('\n',' ').strip()):
            if not sentence:continue
            count+=1;seen[sentence]+=1
            length,note=screening(sentence)
            p=audit.add_paragraph();p.paragraph_format.first_line_indent=Pt(0)
            p.paragraph_format.line_spacing=1.15
            p.add_run(f'{count:03d}. [{current}] {sentence}\n').bold=False
            p.add_run(f'Nhận xét ({length} từ): {note}').italic=True
    audit.add_heading('Tổng kết rà soát',level=1)
    audit.add_paragraph(f'Đã liệt kê {count} câu văn. Có {sum(n-1 for n in seen.values() if n>1)} câu lặp nguyên văn theo phép đối chiếu ký tự. Kết quả kiểm tra không thay thế việc đọc thành tiếng, rà số liệu gốc và xác nhận nội dung của các thành viên thực hiện.')
    doc.save(MAIN);audit.save(AUDIT)
    print(f'written {MAIN} and {AUDIT}; screened {count} sentences')

if __name__=='__main__':main()
