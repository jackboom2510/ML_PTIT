"""Offline structural and aggregate consistency checks for report artifacts."""
from pathlib import Path
import json
import math
from docx import Document
import pymupdf

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
DATA = PROJECT / 'Phishing/du-an/thanh-vien/tv3-thai/ghi-chu'

def read(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))

def n(x):
    return f'{x:,.0f}'.replace(',', '.')

def d(x):
    return f'{x:.4f}'.replace('.', ',')

base = read('KET-QUA-CHAN-DOAN-CHEO-DATASET.json')
char = read('KET-QUA-DAC-TRUNG-CHARACTER.json')
cv = read('KET-QUA-CV-NLP.json')
assert base['source_files_sha256'] == char['source_files_sha256'] == cv['source_files_sha256']
assert [len(base['results']), len(char['results']), len(cv['test_results'])] == [12, 16, 14]
for source in (base['results'], char['results'], cv['test_results']):
    for r in source:
        assert sum(r[k] for k in ('tn', 'fp', 'fn', 'tp')) == r['support']
        assert math.isclose(r['fpr'], r['fp'] / (r['fp'] + r['tn']), abs_tol=1e-8)

word = Document(HERE / 'Bao-cao-phan-loai-URL-phishing.docx')
assert len(word.inline_shapes) == 10  # cover logo + 9 figures
assert len(word.tables) == 12
assert [(len(t.rows), len(t.columns)) for t in word.tables] == [
    (4,4),(11,2),(4,3),(3,5),(7,6),(6,3),(13,9),
    (17,9),(15,8),(15,9),(7,5),(13,7)]

def actual_rows(table):
    return {tuple(cell.text for cell in row.cells) for row in table.rows[1:]}

baseline_expected = {tuple([r['model'], r['source']+'→'+r['target'], n(r['support'])] +
                          [d(r[k]) for k in ('precision','recall','f1','fpr','average_precision','roc_auc')])
                     for r in base['results']}
assert actual_rows(word.tables[6]) == baseline_expected
model = {'LinearSVC_binary_char12':'SVM binary 1–2', 'LinearSVC_components':'SVM thành phần',
         'LinearSVC_tfidf_char35':'SVM TF-IDF 3–5', 'RF_components':'RF thành phần'}
char_expected = {tuple([model[r['model']], r['source']+'→'+r['target'], n(r['support'])] +
                      [d(r[k]) for k in ('precision','recall','f1','fpr','average_precision','roc_auc')])
                 for r in char['results']}
assert actual_rows(word.tables[7]) == char_expected
cv_expected = {tuple([r['source'],r['representation'],r['target'],n(r['support'])] +
                    [d(r[k]) for k in ('f1','fpr','average_precision','roc_auc','nonempty_document_fraction')])
               for r in cv['test_results']}
assert actual_rows(word.tables[9]) == cv_expected
confusion_expected = {tuple([r['model'],r['source']+'→'+r['target']] +
                           [n(r[k]) for k in ('tn','fp','fn','tp','support')]) for r in base['results']}
assert actual_rows(word.tables[11]) == confusion_expected
wordtext = '\n'.join(p.text for p in word.paragraphs)
for phrase in ('1. Giới thiệu về bài toán','2. Cơ sở lý thuyết','3. Thực nghiệm và kết quả',
               '0,9896','0,1668','unsupervised target-domain adaptation','[Cần xác nhận]'):
    assert phrase in wordtext, phrase

pdf = pymupdf.open(HERE / 'Bao-cao-phan-loai-URL-phishing.pdf')
assert len(pdf) >= 10
assert sum(len(page.get_images()) for page in pdf) == 10
pdftext = '\n'.join(page.get_text() for page in pdf)
for phrase in ('1. Giới thiệu về bài toán','2. Cơ sở lý thuyết','3. Thực nghiệm và kết quả',
               '0,9896','0,1668','unsupervised target-domain adaptation','[Cần xác nhận]',
               'Hình 3.9.', 'Bảng B.3.'):
    assert phrase in pdftext, phrase
for page in pdf:
    for block in page.get_text('blocks'):
        x0,y0,x1,y1 = block[:4]
        assert x0 >= 0 and y0 >= 0 and x1 <= page.rect.width and y1 <= page.rect.height
for image in (HERE/'hinh').glob('[0-9][0-9]_*.png'):
    assert image.stat().st_size > 10_000
assert len(list((HERE/'hinh').glob('[0-9][0-9]_*.png'))) == 9
print(f'PASS: 12+16+14 aggregate metric rows; 12 Word tables, 9 figures; {len(pdf)} PDF pages; PDF text bounds.')
