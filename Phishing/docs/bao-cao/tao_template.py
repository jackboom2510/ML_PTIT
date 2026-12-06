"""Build an editable Machine Learning report template; no experimental results are fabricated.

Build: PYTHONPATH=/path/to/python-docx python Phishing/docs/bao-cao/tao_template.py
"""
from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'Template-bao-cao-hoc-may-phishing.docx'

def field(paragraph, instruction, fallback='[Cập nhật trường trong Word]'):
    run=paragraph.add_run(); begin=OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'),'begin'); run._r.append(begin)
    ins=OxmlElement('w:instrText'); ins.set(qn('xml:space'),'preserve'); ins.text=' '+instruction+' '; run._r.append(ins)
    separate=OxmlElement('w:fldChar'); separate.set(qn('w:fldCharType'),'separate'); run._r.append(separate)
    text=OxmlElement('w:t'); text.text=fallback; run._r.append(text)
    end=OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'),'end'); run._r.append(end)

def page_format(section, kind, start=1):
    section.page_width=Mm(210); section.page_height=Mm(297)
    section.top_margin=Mm(35); section.bottom_margin=Mm(30); section.left_margin=Mm(35); section.right_margin=Mm(20)
    section.header_distance=Mm(18)
    section.header.is_linked_to_previous=False
    section.footer.is_linked_to_previous=False
    header=section.header.paragraphs[0]; header.alignment=WD_ALIGN_PARAGRAPH.CENTER
    header.paragraph_format.first_line_indent=Pt(0)
    field(header, 'PAGE', '1' if kind=='decimal' else 'i')
    node=section._sectPr.find(qn('w:pgNumType'))
    if node is None:
        node=OxmlElement('w:pgNumType'); section._sectPr.append(node)
    node.set(qn('w:fmt'),kind); node.set(qn('w:start'),str(start))

def set_run(r, size=None, bold=None, italic=None, color=None):
    r.font.name='Times New Roman'; r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
    if size is not None: r.font.size=Pt(size)
    if bold is not None: r.bold=bold
    if italic is not None: r.italic=italic
    if color: r.font.color.rgb=RGBColor.from_string(color)
    return r

def style_init(doc):
    normal=doc.styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(13)
    normal._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
    f=normal.paragraph_format; f.line_spacing=1.5; f.first_line_indent=Mm(12.7); f.space_before=Pt(0); f.space_after=Pt(0)
    f.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    for name,size,bold,italic,center in [('Heading 1',16,True,False,True),('Heading 2',14,True,False,False),('Heading 3',14,True,True,False),('Heading 4',14,False,False,False)]:
        st=doc.styles[name]; st.font.name='Times New Roman'; st.font.size=Pt(size); st.font.bold=bold; st.font.italic=italic
        st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
        f=st.paragraph_format; f.line_spacing=1.5; f.first_line_indent=Pt(0); f.space_before=Pt(6); f.space_after=Pt(3); f.keep_with_next=True
        f.alignment=WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    st=doc.styles['Caption']; st.font.name='Times New Roman'; st.font.size=Pt(12); st.font.bold=True; st.font.italic=False
    f=st.paragraph_format; f.alignment=WD_ALIGN_PARAGRAPH.CENTER; f.line_spacing=1.5; f.first_line_indent=Pt(0); f.space_after=Pt(2)
    settings=doc.settings.element; update=OxmlElement('w:updateFields'); update.set(qn('w:val'),'true'); settings.append(update)

def p(doc, text='', bold=False, align=None, indent=True, color=None):
    par=doc.add_paragraph(); par.paragraph_format.first_line_indent=Mm(12.7) if indent else Pt(0)
    if align is not None: par.alignment=align
    set_run(par.add_run(text),bold=bold,color=color)
    return par

def head(doc, text, level=1, newpage=False):
    if newpage: doc.add_page_break()
    return doc.add_paragraph(text, style=f'Heading {level}')

def owner(doc, text):
    par=p(doc,'Phụ trách đề xuất: '+text+'. [Dòng điều phối nội bộ: rà soát và xóa trước khi nộp.]',indent=False,color='53695C')
    par.paragraph_format.keep_with_next=True

def fill(doc, text): p(doc,'[CẦN ĐIỀN: '+text+']',indent=False,color='665747')

def caption(doc, label, chapter, n, title):
    par=doc.add_paragraph(style='Caption'); set_run(par.add_run(f'{label} {chapter}.{n}. {title}'),12,True)
    return par

def cant_split(row):
    trPr=row._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))

def table(doc, chapter, n, title, headers, rows):
    caption(doc,'Bảng',chapter,n,title)
    t=doc.add_table(rows=1, cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for c,text in zip(t.rows[0].cells,headers): c.text=text
    for vals in rows:
        cells=t.add_row().cells
        for c,text in zip(cells,vals): c.text=str(text)
    for i,row in enumerate(t.rows):
        cant_split(row)
        if i==0:
            trPr=row._tr.get_or_add_trPr(); hdr=OxmlElement('w:tblHeader'); hdr.set(qn('w:val'),'true'); trPr.append(hdr)
        for cell in row.cells:
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for par in cell.paragraphs:
                par.paragraph_format.first_line_indent=Pt(0); par.paragraph_format.line_spacing=1.5
                for r in par.runs: set_run(r,13,bold=i==0)
    p(doc,'Nguồn: [nhóm tự lập hoặc tài liệu gốc và trang; cập nhật sau kiểm chứng].',indent=False)
    return t

def fig(doc, chapter, n, title, contents):
    t=doc.add_table(rows=1, cols=1); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    cell=t.cell(0,0); cell.text=contents
    for par in cell.paragraphs:
        par.alignment=WD_ALIGN_PARAGRAPH.CENTER; par.paragraph_format.first_line_indent=Pt(0)
        for r in par.runs: set_run(r,13)
    caption(doc,'Hình',chapter,n,title)
    p(doc,'Nguồn: [nhóm tự xây dựng hoặc trích nguồn đã được kiểm chứng].',indent=False)

def main():
    d=Document(); style_init(d)
    first=d.sections[0]; first.page_width=Mm(210); first.page_height=Mm(297); first.top_margin=Mm(35); first.bottom_margin=Mm(30); first.left_margin=Mm(35); first.right_margin=Mm(20)
    center=WD_ALIGN_PARAGRAPH.CENTER
    p(d,'HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG',True,center,False)
    p(d,'[KHOA / BỘ MÔN]',True,center,False); p(d,'',indent=False)
    p(d,'BÁO CÁO BÀI TẬP LỚN',True,center,False)
    p(d,'HỌC PHẦN: HỌC MÁY',True,center,False); p(d,'',indent=False)
    p(d,'NGHIÊN CỨU KHẢ NĂNG TỔNG QUÁT HÓA CỦA CÁC MÔ HÌNH HỌC MÁY TRONG PHÁT HIỆN URL PHISHING TRÊN NHIỀU BỘ DỮ LIỆU',True,center,False)
    p(d,'[Tên đề tài đề xuất — chỉnh theo tên đăng ký chính thức]',align=center,indent=False)
    p(d,'',indent=False); p(d,'Giảng viên: [họ và tên]    |    Lớp: [mã lớp]',align=center,indent=False)
    p(d,'Nhóm: [tên/số nhóm]    |    Thành viên: [họ tên, MSSV]',align=center,indent=False)
    p(d,'[Địa điểm], [tháng/năm]',align=center,indent=False)
    d.add_page_break()
    p(d,'HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG',True,center,False);p(d,'[KHOA / BỘ MÔN]',True,center,False)
    p(d,'',indent=False);p(d,'BÁO CÁO BÀI TẬP LỚN HỌC PHẦN HỌC MÁY',True,center,False)
    p(d,'[TÊN ĐỀ TÀI ĐÃ ĐƯỢC DUYỆT]',True,center,False);p(d,'',indent=False)
    for text in ['Giảng viên hướng dẫn: [họ tên, học hàm/học vị nếu cần]','Lớp học phần / nhóm: [điền]','Thành viên: [Họ tên, MSSV — Tân]','Thành viên: [Họ tên, MSSV — Thái]','Thành viên: [Họ tên, MSSV — còn lại]','[Địa điểm], [tháng/năm]']:
        p(d,text,align=center,indent=False)
    front=d.add_section(WD_SECTION.NEW_PAGE); page_format(front,'lowerRoman')
    head(d,'LỜI CAM ĐOAN',1); p(d,'[Nhóm tự viết cam đoan trung thực, đúng sự thật theo yêu cầu môn học; ký xác nhận nếu giảng viên yêu cầu.]')
    head(d,'MỤC LỤC',1,True); field(d.add_paragraph(),r'TOC \o "1-3" \h \z \u','[Mở bằng Microsoft Word → Ctrl+A → F9 để cập nhật mục lục và số trang.]')
    head(d,'DANH MỤC KÝ HIỆU VÀ CHỮ VIẾT TẮT',1,True)
    t=d.add_table(rows=1,cols=2);t.style='Table Grid';t.rows[0].cells[0].text='Viết tắt';t.rows[0].cells[1].text='Giải thích'
    for a,b in [('CNN','Convolutional Neural Network'),('EBM','Explainable Boosting Machine'),('F1','F1-score'),('FPR','False Positive Rate'),('LR','Logistic Regression'),('PR-AUC','Diện tích dưới đường precision–recall (nêu cách tính)'),('RF','Random Forest'),('SVM','Support Vector Machine'),('URL','Uniform Resource Locator')]:
        c=t.add_row().cells;c[0].text=a;c[1].text=b
    for row in t.rows:
        cant_split(row)
        for cell in row.cells:
            for par in cell.paragraphs: par.paragraph_format.first_line_indent=Pt(0)
    head(d,'DANH MỤC BẢNG',1,True);p(d,'[Cập nhật số trang và tên bảng theo nội dung thực tế trong Word; không để trang danh mục rỗng.]',indent=False)
    head(d,'DANH MỤC HÌNH',1,True);p(d,'[Cập nhật số trang và tên hình/sơ đồ theo nội dung thực tế trong Word.]',indent=False)
    body=d.add_section(WD_SECTION.NEW_PAGE); page_format(body,'decimal')
    head(d,'MỞ ĐẦU',1); owner(d,'cả nhóm; người biên tập chung chưa chỉ định')
    p(d,'[Tóm tắt ngắn bối cảnh, mục tiêu, phạm vi, cách tiếp cận và bố cục. Phần này là định hướng, không khẳng định đã hoàn thành hay có kết quả.]')

    head(d,'CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI',1,True)
    for title,who,text in [
      ('1.1. Bối cảnh và bài toán','Cả nhóm','Trình bày phishing và lý do dùng URL; phân biệt website lừa đảo với phát hiện xâm nhập mạng. Dẫn nguồn gốc.'),
      ('1.2. Mục tiêu và phạm vi','Cả nhóm','Nêu mục tiêu so sánh cùng nguồn, chéo nguồn; đầu vào/đầu ra URL-only, giả định và hạn chế.'),
      ('1.3. Các công trình liên quan','Tân: LR/SVM/XGBoost; Thái: RF/SVM/CNN; thành viên 1 chưa gán: RF/LR/EBM','Đối chiếu công trình, dataset, phương pháp, đánh giá, giới hạn; phân biệt kết quả tác giả với kết quả nhóm.'),
      ('1.4. Đóng góp dự kiến và bố cục','Cả nhóm','Nêu công việc dự kiến và bố cục báo cáo; chỉ chuyển sang khẳng định khi đã thực hiện.')]:
        head(d,title,2);owner(d,who);fill(d,text)
    fig(d,1,1,'Tổng quan quy trình dự kiến','[SƠ ĐỒ ĐỀ XUẤT — chỉnh theo thực tế]\nNguồn A/B/C → kiểm tra & chuẩn hóa → phân chia → huấn luyện/validation → test → phân tích')

    head(d,'CHƯƠNG 2. CƠ SỞ LÝ THUYẾT',1,True)
    for title,who,text in [
      ('2.1. Phân loại nhị phân và đặc trưng URL','Cả nhóm','Định nghĩa mẫu, nhãn, đặc trưng lexical, score và quyết định phân loại; trích nguồn.'),
      ('2.2. Dữ liệu, validation và rò rỉ thông tin','Cả nhóm','Định nghĩa train/validation/test, group split, mất cân bằng lớp và leakage; mọi bước học fit train.'),
      ('2.3. Logistic Regression và SVM','Tân; thành viên 1 và Thái cùng đối chiếu phần model tương ứng','Cơ chế, decision score, regularization, scaler và tham số; không mặc định margin là xác suất.'),
      ('2.4. Random Forest, XGBoost và EBM','TV1 chưa gán: RF/EBM; Tân: XGBoost; Thái: RF','Nguyên lý, tham số và hạn chế; EBM cần xác nhận phù hợp yêu cầu học phần.'),
      ('2.5. Character-level 1D-CNN','Thái','Token/PAD/UNK, embedding, Conv1D, pooling, dropout và phân loại; phân biệt baseline đề xuất với mô hình paper.'),
      ('2.6. Độ đo đánh giá','Cả nhóm','Định nghĩa TP, FP, TN, FN; precision, recall, F1, FPR, PR-AUC và điều kiện không xác định.')]:
        head(d,title,2);owner(d,who);fill(d,text)
    p(d,'Precision = TP/(TP+FP); Recall = TP/(TP+FN); FPR = FP/(FP+TN); F1 = 2PR/(P+R). Khi mẫu số bằng 0, nêu quy tắc NA thay vì tự điền số.')

    head(d,'CHƯƠNG 3. DỮ LIỆU VÀ TIỀN XỬ LÝ',1,True);owner(d,'mỗi người tự audit A/B/C và pipeline của mình; cả nhóm review manifest')
    for title,text in [
      ('3.1. Nguồn dữ liệu và quyền sử dụng','A PhiUSIIL, B URL-Phish v2, C CompPhish v4 là ứng viên chưa chốt; điền bản đã kiểm và quyền chia sẻ.'),
      ('3.2. Kiểm tra và thống nhất dữ liệu','Nguồn, phiên bản, hash, URL, hai lớp, mapping nhãn, schema, mẫu lỗi; không truy cập URL hoặc thực thi HTML.'),
      ('3.3. Overlap và chia tập','Kiểm URL/domain trùng, nhãn xung đột; thống nhất group split trên toàn nguồn và xử lý trùng, không leak vào test.'),
      ('3.4. Đặc trưng và biểu diễn ký tự','Lexical features; tokenizer fixed/train-only, PAD/UNK, độ dài, truncation; không học trên validation/test.')]:
        head(d,title,2);fill(d,text)
    table(d,3,1,'Mô tả các bộ dữ liệu sau kiểm tra',['Nguồn/phiên bản','Quyền & schema','Số mẫu / hai lớp','Domain / mẫu loại'],[['A: [điền]','[chờ kiểm]','[chưa có]','[chưa có]'],['B: [điền]','[chờ kiểm]','[chưa có]','[chưa có]'],['C: [điền]','[chờ kiểm]','[chưa có]','[chưa có]']])
    fig(d,3,1,'Quy trình chia dữ liệu và chống rò rỉ','[SƠ ĐỒ CẦN VẼ]\nAudit URL/domain toàn nguồn → manifest group → train / validation / test\nFit preprocessing & vocabulary chỉ trên train; kiểm overlap trước mở test.')

    head(d,'CHƯƠNG 4. MÔ HÌNH VÀ THIẾT KẾ THỰC NGHIỆM',1,True)
    head(d,'4.1. Thiết kế tổng thể',2);owner(d,'cả nhóm');fill(d,'Trình bày quy trình, giả định và điều kiện phê duyệt dataset, model, protocol, tài nguyên trước khi chạy.')
    fig(d,4,1,'Các nhánh mô hình và tập đánh giá chung','[SƠ ĐỒ CẦN VẼ]\nURL → lexical features → LR / SVM / RF / XGBoost / EBM\nURL → tokenizer / embedding → CNN\nHai nhánh dùng cùng test manifest; representation khác nhau.')
    fig(d,4,2,'Thiết kế đánh giá 3 nguồn','[SƠ ĐỒ CẦN VẼ]\nMỗi source A/B/C: train → chọn bằng source validation → khóa config/ngưỡng → test A/B/C.')
    table(d,4,1,'Ma trận train/test theo nguồn',['Train + validation','Test A','Test B','Test C'],[['A','A → A','A → B','A → C'],['B','B → A','B → B','B → C'],['C','C → A','C → B','C → C']])
    for title,who,text in [
      ('4.2. Pipeline RF, LR và EBM — thành viên 1','Thành viên 1 chưa gán','Ghi setup, budget, validation và EBM internal validation/bagging; nhận xét nếu không kiểm soát group.'),
      ('4.3. Pipeline LR, SVM và XGBoost','Tân','Ghi scaler train-only, ngưỡng margin SVM, XGBoost early stopping bằng source validation.'),
      ('4.4. Pipeline RF, SVM và Character 1D-CNN','Thái','Ghi RF/SVM và CNN cơ bản; vocabulary, length, truncation, cấu hình và checkpoint.'),
      ('4.5. Ngân sách, ngưỡng và điều kiện so sánh','Cả nhóm','Đăng ký trước trials, seed, threshold, tiêu chí chọn và cùng target cohort; không tune theo test.'),
      ('4.6. Tái lập, an toàn và tài nguyên','Cả nhóm','Hash, phiên bản thư viện, thiết bị, chi phí và giới hạn sử dụng; không phát tán URL thô.')]:
        head(d,title,2);owner(d,who);fill(d,text)
    fig(d,4,3,'Kiến trúc Character 1D-CNN cơ bản','[SƠ ĐỒ DỰ KIẾN — xác nhận sau cấu hình]\nKý tự URL → mã hóa / PAD / UNK → embedding → Conv1D → pooling → dropout → dense / phân loại')
    table(d,4,2,'Cấu hình mô hình và ngân sách',['Thành viên/model','Input / cấu hình','Seed / tuning','Ngưỡng / tài nguyên'],[['TV1 — RF/LR/EBM','[chờ điền]','[chờ điền]','[chờ điền]'],['Tân — LR/SVM/XGB','[chờ điền]','[chờ điền]','[chờ điền]'],['Thái — RF/SVM/CNN','[chờ điền]','[chờ điền]','[chờ điền]']])

    head(d,'CHƯƠNG 5. KẾT QUẢ VÀ THẢO LUẬN',1,True)
    p(d,'CHƯA CÓ KẾT QUẢ: tất cả bảng và hình dưới đây là vị trí chờ điền; không mô phỏng số liệu hay suy đoán thành tích.',bold=True,indent=False)
    head(d,'5.1. Kiểm tra dữ liệu và điều kiện thực nghiệm',2);owner(d,'mỗi thành viên tự kiểm pipeline; nhóm đối chiếu');fill(d,'Báo số mẫu sau xử lý, overlap, domain, số lớp, lỗi và nguồn bị loại; nêu gate nếu chưa đạt.')
    head(d,'5.2. Kết quả theo mô hình và nguồn',2);owner(d,'Tân: LR/SVM/XGBoost; Thái: RF/SVM/CNN; TV1 chưa gán: RF/LR/EBM')
    p(d,'Mẫu ma trận dưới đây nhân bản cho từng model–thành viên; ghi riêng các lần chạy trùng LR/RF/SVM, không coi chúng là seed độc lập. Tổng dự kiến 27 fit cuối và 81 ô khi đủ phạm vi; chưa tính tuning.')
    table(d,5,1,'Ma trận 3×3 cho một model–thành viên [chỉ số: điền]',['Train → Test','A','B','C'],[['A','[chưa chạy]','[chưa chạy]','[chưa chạy]'],['B','[chưa chạy]','[chưa chạy]','[chưa chạy]'],['C','[chưa chạy]','[chưa chạy]','[chưa chạy]']])
    table(d,5,2,'Bảng số liệu chi tiết cho từng hướng',['Model / train → test','P / R / F1','FPR / PR-AUC','Support / ngưỡng'],[['[điền]','[chưa có]','[chưa có]','[chưa có]']])
    fig(d,5,1,'Heatmap 3×3 theo model và thành viên','[VỊ TRÍ CHỜ BIỂU ĐỒ TỪ SỐ LIỆU THẬT]\nDùng cùng chỉ số/thang màu; ghi model, người, nguồn, ngưỡng và số mẫu.')
    head(d,'5.3. So sánh và phân tích lỗi',2);owner(d,'mỗi người phân tích kết quả của mình; cả nhóm tổng hợp')
    fill(d,'So sánh trên cùng target cohort; nêu khác biệt biểu diễn, số trial và nguồn; phân tích FP/FN không đưa URL thô vào báo cáo công khai.')
    fig(d,5,2,'Confusion matrix trên các hướng tiêu biểu','[VỊ TRÍ CHỜ BIỂU ĐỒ THẬT: cùng nguồn và chéo nguồn; ghi rõ ngưỡng và support]')
    fig(d,5,3,'So sánh mô hình trên cùng hướng test','[VỊ TRÍ CHỜ BIỂU ĐỒ THẬT: ghi rõ thành viên, cấu hình, nguồn test và độ đo]')
    head(d,'5.4. Tài nguyên, bất định và giới hạn',2);owner(d,'cả nhóm');fill(d,'Tài nguyên thực đo, thời gian, trial; nếu đủ domain báo CI và phương pháp; nêu NA và dữ liệu chưa kiểm.')
    table(d,5,3,'Tài nguyên và ngân sách thực đo',['Người / model','Thiết bị','Thời gian / RAM / GPU','Số trial'],[['[điền]','[chưa đo]','[chưa đo]','[chưa đo]']])
    head(d,'5.5. Thảo luận chung',2);fill(d,'So sánh kết quả cùng/chéo nguồn, giới hạn dataset, representation và tính tái lập. Không kết luận nhân quả hay chọn model theo test.')

    head(d,'CHƯƠNG 6. KẾT LUẬN VÀ KIẾN NGHỊ',1,True);owner(d,'cả nhóm; biên tập chung chưa chỉ định')
    head(d,'6.1. Kết luận',2);fill(d,'Chỉ tóm tắt những việc và kết quả thực sự đã hoàn thành, dựa trên bảng/hình tương ứng.')
    head(d,'6.2. Hạn chế',2);fill(d,'Giới hạn quyền, dữ liệu, tài nguyên, split, đánh giá và độ tin cậy.')
    head(d,'6.3. Kiến nghị và hướng phát triển',2);fill(d,'Nếu phù hợp, CNN cải tiến hoặc LODO; chỉ khẳng định cải tiến sau đánh giá độc lập phù hợp.')
    head(d,'DANH MỤC TÀI LIỆU THAM KHẢO',1,True);owner(d,'cả nhóm; người biên tập chung chưa chỉ định')
    p(d,'[Sắp theo từng ngôn ngữ, đánh số liên tục; tác giả nước ngoài theo họ, tác giả Việt theo tên. Dùng [số] trong bài; bổ sung DOI/URL và ngày truy cập theo loại nguồn. Kiểm tra tác giả, năm, nhan đề, trang và giấy phép với tài liệu gốc.]',indent=False)
    p(d,'[Chưa đánh số tài liệu hoặc chèn citation giả; chỉ thêm nguồn đã được sử dụng và kiểm chứng.]',indent=False)
    head(d,'PHỤ LỤC',1,True)
    head(d,'PHỤ LỤC A. PHÂN CÔNG VÀ ĐÓNG GÓP',2);p(d,'Phân công model là theo xác nhận hiện có; trách nhiệm soạn mục phía trên là đề xuất điều phối, không thay thế việc mỗi người tự làm pipeline.',indent=False)
    table(d,'A',1,'Phân công pipeline và review đề xuất',['Thành viên','Model được phân công','Reviewer đề xuất','Đóng góp thực tế'],[['TV1 — chưa gán','RF / LR / EBM','Thái (TV3)','[nhóm xác nhận]'],['Tân — TV2','LR / SVM / XGBoost','TV1 chưa gán','[nhóm xác nhận]'],['Thái — TV3','RF / SVM / CNN','Tân (TV2)','[nhóm xác nhận]']])
    head(d,'PHỤ LỤC B. DATA CARD VÀ MANIFEST',2);fill(d,'Phiên bản, quyền, nhãn, hash, số liệu audit và manifest theo quyền chia sẻ; không chèn URL độc hại thô.')
    head(d,'PHỤ LỤC C. CẤU HÌNH VÀ KẾT QUẢ CHI TIẾT',2);fill(d,'Với mỗi bảng: ghi metric, seed, ngưỡng theo source-validation, số mẫu; nếu chưa chạy ghi chưa chạy, nếu không xác định nêu lý do NA. Thêm confusion matrix, PR curve/CI khi có dữ liệu.')
    combinations=[('TV1 chưa gán','RF'),('TV1 chưa gán','LR'),('TV1 chưa gán','EBM'),('Tân (TV2)','LR'),('Tân (TV2)','SVM'),('Tân (TV2)','XGBoost'),('Thái (TV3)','RF'),('Thái (TV3)','SVM'),('Thái (TV3)','Character 1D-CNN')]
    for num,(member,model) in enumerate(combinations,1):
        table(d,'C',num,f'{member} — {model}: ma trận 3×3 [ghi chỉ số]', ['Train → Test','A','B','C'], [['A','[chưa chạy]','[chưa chạy]','[chưa chạy]'],['B','[chưa chạy]','[chưa chạy]','[chưa chạy]'],['C','[chưa chạy]','[chưa chạy]','[chưa chạy]']])
        p(d,'Cấu hình, seed, threshold mỗi source, số mẫu, test manifest và vị trí log: [chờ điền].',indent=False)
    head(d,'PHỤ LỤC D. TÁI LẬP VÀ AN TOÀN',2);fill(d,'Lệnh, phiên bản, cấu hình, mã nguồn và hạn chế quyền; không đưa bí mật, URL thô hoặc tệp dữ liệu trái phép.')
    head(d,'PHỤ LỤC E. KHAI BÁO AI / PHIẾU ĐÁNH GIÁ NHÓM',2);fill(d,'Dùng khi giảng viên yêu cầu; nhóm kê khai trung thực công cụ, phạm vi, cách kiểm chứng, nhiệm vụ, đóng góp và chữ ký theo biểu mẫu chính thức.')
    d.core_properties.title='Template báo cáo học máy — Phishing URL'; d.core_properties.subject='Sườn dự thảo; chưa có số liệu thực nghiệm'
    d.save(OUT); print('Created', OUT)

if __name__ == '__main__': main()
