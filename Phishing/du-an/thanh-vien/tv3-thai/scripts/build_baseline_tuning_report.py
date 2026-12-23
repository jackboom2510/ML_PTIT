"""Build a compact, aggregate-only Vietnamese report from recorded JSON."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / 'ghi-chu'
x = json.loads((NOTES / 'KET-QUA-KIEM-DINH-SIEU-THAM-SO.json').read_text())
old = json.loads((NOTES / 'KET-QUA-CHAN-DOAN-CHEO-DATASET.json').read_text())
assert len(x['selection']) == 4 and len(x['results']) == 32
for r in x['results']:
    if r['partition'] != 'test' or r['variant'] != 'baseline':
        continue
    prev = next(o for o in old['results'] if all(o[k] == r[k] for k in ('source', 'target', 'model')))
    assert all(prev[k] == r[k] for k in ('tn', 'fp', 'fn', 'tp'))
    assert all(abs(prev[k] - r[k]) < 1e-8 for k in
               ('threshold', 'fpr', 'precision', 'recall', 'f1', 'average_precision', 'roc_auc'))

pct = lambda v: f'{100*v:.2f}'.replace('.', ',')
pct_cv = lambda v: f'{100*v:.4f}'.replace('.', ',')
param = lambda p: ', '.join(f'{k}={v}' for k, v in p.items())
lines = ['# Kiểm định siêu tham số baseline RF và LinearSVC', '',
'## 1. Phạm vi và quy trình', '',
'Thực nghiệm bổ sung được chốt trong `PROTOCOL-KIEM-DINH-SIEU-THAM-SO.md` trước khi tính kết quả. '
'Hai file đầu vào khớp SHA-256 và audit của baseline cũ; A được phục hồi từ bản sao công khai trên GitHub, '
'không phải bản được tải trực tiếp từ nguồn phát hành trong lần chạy này. '
'Không lưu URL, tên miền, dự đoán từng dòng hoặc mô hình trong báo cáo. '
'CNN không được huấn luyện, thay đổi hay kiểm định trong thực nghiệm này.', '',
'Mỗi nguồn A/B được chọn riêng bằng StratifiedGroupKFold ba fold trên train theo miền đăng ký (seed 42); '
'giữ 17 đặc trưng V0 và fit scaler trong từng fold. Chọn cấu hình có AP trung bình cao nhất; '
'độ lệch chuẩn dưới đây là giữa ba fold, không phải khoảng tin cậy. '
'Khi bằng điểm, dùng thứ tự cấu hình đã chốt. Không có cấu hình bị loại do cảnh báo hội tụ. '
'AP là tiêu chí xếp hạng, không trực tiếp tối ưu recall tại FPR thấp.', '',
'Sau khi chọn, fit lại trên train nguồn; chọn ngưỡng riêng trên validation nguồn để tối đa recall với FPR ≤ 1% '
'(dùng lại quy tắc và fallback của baseline). Khóa mọi mô hình và ngưỡng trước khi tính test. '
'Các tỷ lệ trong bảng là phần trăm; chênh lệch là điểm phần trăm.', '',
'## 2. Kết quả chọn siêu tham số trên train', '',
'Bảng 1. AP của từng fold kiểm định (%, bốn chữ số thập phân để thấy chênh lệch chọn mô hình); dấu * chỉ cấu hình được chọn.', '',
'| Nguồn | Mô hình | Cấu hình | Fold 1 | Fold 2 | Fold 3 | Trung bình | Độ lệch chuẩn |',
'|---|---|---|---:|---:|---:|---:|---:|']
for sel in x['selection']:
    for c in sel['candidates']:
        star = ' *' if c['params'] == sel['selected_params'] else ''
        p = [pct_cv(f['average_precision']) for f in c['folds']]
        lines.append(f"| {sel['source']} | {sel['model']} | {param(c['params'])}{star} | {' | '.join(p)} | {pct_cv(c['mean_ap'])} | {pct_cv(c['std_ap_population'])} |")
lines += ['', 'Các fold của B có AP dao động khá lớn; ba fold chưa đủ để khẳng định độ ổn định tổng quát. '
'Chênh lệch AP trung bình giữa các giá trị C rất nhỏ, đặc biệt ở B; lựa chọn này là cao nhất trong lưới đã thử, '
'không chứng minh C đó tốt nhất nói chung.', '',
'## 3. Đối chiếu từng mô hình với baseline', '',
'Baseline được huấn luyện lại với cùng 17 đặc trưng và quy tắc ngưỡng, không ghi đè kết quả cũ. '
'Tất cả tám ô test RF/LinearSVC tái lập đúng ma trận nhầm lẫn và ngưỡng cũ; '
'các chỉ số còn lại khớp trong sai số tuyệt đối 10⁻⁸. '
'Mỗi bảng dưới giữ cố định nguồn huấn luyện và mô hình; baseline và cấu hình chọn có ngưỡng riêng. '
'Thứ tự trong mỗi ô là F1 / recall / FPR / AP.', '']
for source in ('A', 'B'):
    for model in ('RF', 'LinearSVC'):
        selected = next(s for s in x['selection'] if s['source'] == source and s['model'] == model)
        lines += [f'### {model} huấn luyện trên {source}', '',
                  f"Cấu hình chọn: `{param(selected['selected_params'])}`.", '',
                  '| Tập đánh giá | Baseline: F1 / recall / FPR / AP | Sau kiểm định: F1 / recall / FPR / AP |',
                  '|---|---:|---:|']
        for part in ('validation', 'test'):
            for target in ('A', 'B'):
                rs = [r for r in x['results'] if r['source'] == source and r['target'] == target
                      and r['model'] == model and r['partition'] == part]
                assert len(rs) == 2
                b = next(r for r in rs if r['variant'] == 'baseline')
                t = next(r for r in rs if r['variant'] == 'tuned')
                cell = lambda r: ' / '.join(pct(r[k]) for k in ('f1', 'recall', 'fpr', 'average_precision'))
                lines.append(f'| {part} {source}→{target} | {cell(b)} | {cell(t)} |')
        lines.append('')
lines += ['## 4. Nhận xét và giới hạn', '',
'- RF chọn `max_depth=20, min_samples_leaf=5` cho cả A và B trong lưới đã thử. '
'Ở test cùng nguồn, F1 A→A tăng từ 98,96% lên 99,09%; B→B tăng từ 75,67% lên 76,65%. '
'Các ngưỡng được chọn riêng và tập test đã được xem trước, nên đây là kết quả thăm dò.',
'- Ở chiều A→B, FPR test của RF vẫn khoảng 93% và của LinearSVC khoảng 92%; '
'kiểm định theo AP trên train nguồn không giải quyết được vấn đề cảnh báo nhầm chéo nguồn trong lần thử này.',
'- RF B→A có F1 test từ 47,26% lên 50,93%, còn recall từ 31,25% lên 34,27%; '
'đây vẫn là sự đánh đổi trong mẫu đã xét, không chứng minh hiệu quả trên nguồn mới.',
'- LinearSVC chọn C=0,01 cho A và C=10 cho B; F1 test cùng nguồn thay đổi ít hoặc giảm nhẹ. '
'Không nên kết luận thuật toán nào tốt hơn chỉ từ lưới và một phép chia này.',
'- Validation nguồn tham gia chọn ngưỡng; test A/B đã từng được xem và dùng trong quá trình nghiên cứu. '
'Chưa có test độc lập mới; không suy diễn nhân quả hay ý nghĩa thống kê, và không cam kết FPR đích ≤1%.',
'- Các so sánh là thăm dò và có nhiều phép thử; không có điều chỉnh bội số hoặc khoảng bất định do '
'huấn luyện lại/chọn cấu hình. Nên xác nhận bằng dữ liệu mới và nhiều phép chia/hạt giống khi có điều kiện.', '',
'## 5. Tái lập', '',
f"- Phiên bản: Python {x['versions']['python']}; NumPy {x['versions']['numpy']}; "
f"scikit-learn {x['versions']['scikit-learn']}; tldextract {x['versions']['tldextract']}; "
f"{x['options']['threads']} luồng RF; tổng {x['runtime_seconds']:.2f} giây trên môi trường đã chạy.",
'- Lệnh: `PYTHONPATH=<deps>:Phishing/du-an/thanh-vien/tv3-thai/src python '
'Phishing/du-an/thanh-vien/tv3-thai/scripts/run_baseline_tuning.py '
'--phiusiil <file-A-khop-sha256> --url-phish <file-B-khop-sha256> '
'--output <file-json-moi> --threads 2`.',
'- Kết quả chi tiết từng fold, thời gian fit, ngưỡng, ma trận nhầm lẫn và audit: '
'`KET-QUA-KIEM-DINH-SIEU-THAM-SO.json`.',
'- Nguồn phục hồi A: `https://github.com/xxxinmeng02/phiusiil-phishing`, '
'file `CSCloud_data/data/original/phiusiil.zip`, blob `75c1ef5c27ded1a59d1e82f0abb74358b16fd5c2`; '
'file CSV giải nén khớp SHA-256 đã ghi trong protocol. Nguồn này là bản sao, không tự xác nhận quyền sử dụng.', '']
output = NOTES / 'BAO-CAO-KIEM-DINH-SIEU-THAM-SO.md'
output.write_text('\n'.join(lines), encoding='utf-8')
print(f'Wrote {output}; original baseline reproduced across 8 test cells.')
