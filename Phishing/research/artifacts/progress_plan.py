"""Planning snapshot derived from the team's Phishing assignment spreadsheet.

This is a proposal, not verified progress. Member 2 = Tân, member 3 = Thái
as requested; member 1 is deliberately unassigned. Never auto-seed a database.
"""
import json
from uuid import UUID, uuid5

# task | expected output | dependencies (source: Đầu việc chi tiết, rows 3–70)
ROWS = {
1: '''Đọc assignment RF/LR và Mia; xác định URL-only và giới hạn EBM|Ghi chú ba model, nguồn và câu hỏi giảng viên|Chưa cần dataset
Kiểm metadata A/B/C: quyền, URL, nhãn, phiên bản và rủi ro|Bảng nguồn, quyền/schema; ghi rõ chưa kiểm tệp|1-01
Đề xuất group split, metric, grid RF/LR/EBM và checklist|Dự thảo để nhóm review; chưa mở test|1-02
Sau duyệt: kiểm dữ liệu được cấp, hash, nhãn, mẫu lỗi và quyền|Data card A/B/C, số lớp, mẫu loại, mapping nhãn|Gate phê duyệt
Audit overlap URL/domain, xung đột nhãn và manifest split|Bảng trùng/xung đột; không giao domain train/val/test|1-04
Kiểm parser lexical, hostname/path/query, IP, case và ký tự lạ|Test parser và schema chung; không truy cập URL|1-05
Tạo pipeline RF và imputer/scaler/LR train-only|Script/config tái lập; test chống fit scaler trên val/test|1-06; protocol khóa
Tạo EBM, kiểm version và internal bagging/validation theo group|Config, ghi sai lệch và xin duyệt phương án|1-06; EBM được duyệt
Chốt budget, seed, threshold source-val và pilot sau duyệt|Manifest model/grid, ngưỡng dự phòng và log pilot|1-07; 1-08
Train/tune RF nguồn A; khóa config/threshold, test A/B/C|Hàng RF A→A/B/C, metrics, config và log|1-09; gate test khóa
Train/tune LR nguồn A; khóa scaler/threshold, test A/B/C|Hàng LR A→A/B/C, metrics, model và threshold|1-09; gate test khóa
Train/tune EBM nguồn A, kiểm internal validation, test A/B/C|Hàng EBM A→A/B/C, giải thích và sai lệch protocol|1-09; EBM được duyệt
Train/tune RF riêng trên B, cùng cohort và budget|Hàng RF B→A/B/C và log|1-10
Train/tune LR riêng trên B, khóa preprocessing và threshold|Hàng LR B→A/B/C và log|1-11
Train/tune EBM riêng trên B và đánh giá cùng test|Hàng EBM B→A/B/C và log|1-12
Train/tune RF riêng trên C và dự đoán ba test|Hàng RF C→A/B/C; bảng RF 3×3|1-13
Train/tune LR riêng trên C và dự đoán ba test|Hàng LR C→A/B/C; bảng LR 3×3|1-14
Train/tune EBM riêng trên C và dự đoán ba test|Hàng EBM C→A/B/C; bảng EBM 3×3|1-15
Tổng hợp confusion matrix, FPR, PR-AUC, F1, uncertainty và chi phí|Ba bảng 3×3, support, threshold, lý do NA|1-16–1-18
Giải thích EBM có giới hạn; phân tích lỗi, so LR/RF với bản kiểm chéo|Báo cáo lỗi và khác biệt; không coi quan hệ là nhân quả|1-19
Đóng gói code/config/hash và review pipeline thành viên 2|Bàn giao cá nhân; checklist review và tái lập một run nếu đủ tài nguyên|1-20; đầu ra TV2
Sửa sau review; đóng góp phương pháp, kết quả và giới hạn|Bản cá nhân, báo cáo/slides và blocker còn lại|1-21''',
2: '''Đọc assignment LR/SVM, Mia và API XGBoost; so SVC với LinearSVC|Ghi chú ba model và câu hỏi xin phép LinearSVC|Chưa cần dataset
Rà metadata, nhãn, quyền các nguồn và thông tin còn thiếu|Bảng nguồn, license/schema chưa xác minh và rủi ro|2-01
Đề xuất validation, grid LR/SVM/XGB và early stopping source-val|Dự thảo config/ngưỡng chờ review và giảng viên duyệt|2-02
Sau duyệt: kiểm tệp, hash, nhãn, số mẫu và quyền|Data card riêng A/B/C, mẫu loại và mapping|Gate phê duyệt
Audit URL/domain trùng, nhãn xung đột và global group split|Báo cáo overlap, test domain không giao|2-04
Kiểm lexical extractor và normalization, không truy cập URL|Test parser và schema chung ba nguồn|2-05
Tạo imputer/scaler train-only, LR và SVM tuyến tính được duyệt|Script/config và test; SVM dùng decision score, không gọi là xác suất|2-06; protocol khóa
Tạo pipeline XGBoost, pin version và early stopping source-val|Config/test không đưa target test vào eval_set|2-06
Đăng ký budget/seed, threshold, evaluator; pilot sau duyệt|Manifest, log pilot và ngưỡng dự phòng|2-07; 2-08
Train/tune LR nguồn A; khóa scaler/threshold, test A/B/C|Hàng LR A→A/B/C, config và log|2-09; gate test khóa
Train/tune SVM nguồn A; chọn threshold decision score trên A_val|Hàng SVM A→A/B/C, score và threshold|2-09; SVM được duyệt
Train XGBoost nguồn A; early stop A_val, dự đoán A/B/C|Hàng XGB A→A/B/C, best iteration và log|2-09
Train/tune LR nguồn B; khóa scaler và threshold|Hàng LR B→A/B/C và log|2-10
Train/tune SVM nguồn B trên cùng lexical và test cohort|Hàng SVM B→A/B/C và log|2-11
Train XGBoost nguồn B với B_val; dự đoán ba test|Hàng XGB B→A/B/C và log|2-12
Train/tune LR riêng trên C; đánh giá ba test|Hàng LR C→A/B/C; bảng LR 3×3|2-13
Train/tune SVM riêng trên C; đánh giá ba test|Hàng SVM C→A/B/C; bảng SVM 3×3|2-14
Train/tune XGBoost riêng trên C; đánh giá ba test|Hàng XGB C→A/B/C; bảng XGB 3×3|2-15
Tổng hợp ba ma trận, FPR, precision/recall, PR-AUC và chi phí|Ba bảng 3×3, support/threshold, CI theo domain nếu đủ nhóm|2-16–2-18
Phân tích FP/FN, so LR/SVM với bản kiểm chéo và compute|Báo cáo lỗi, config/seed và representation|2-19
Đóng gói pipeline, config/hash; review pipeline thành viên 3|Bàn giao, checklist review và tái lập một run nếu đủ tài nguyên|2-20; đầu ra TV3
Sửa sau review; đóng góp protocol, kết quả và giới hạn|Bản cá nhân, báo cáo/slides và blocker|2-21''',
3: '''Đọc assignment RF/SVM, Aljofey và URLNet; phân biệt CNN cơ bản với paper|Ghi chú ba model và câu hỏi xin phép LinearSVC|Chưa cần dataset
Kiểm metadata, quyền, nhãn và nguồn raw URL|Bảng nguồn và rủi ro thiếu URL/label/license|3-01
Đề xuất tokenizer, sequence length, budget CNN, group split và metric|Dự thảo CNN baseline và cải tiến tùy chọn; không chọn theo test|3-02
Sau duyệt: kiểm hash, nhãn, quyền, hai lớp và chuỗi URL|Data card A/B/C, mẫu loại và mapping label|Gate phê duyệt
Audit URL/domain trùng, xung đột nhãn và split toàn nguồn|Báo cáo overlap và kiểm không giao nhóm train/val/test|3-04
Kiểm parser, ký tự, encoding, PAD/UNK và case path/query|Test parser và vocabulary train-only/fixed|3-05
Tạo RF và SVM tuyến tính cùng lexical vector, scaler fit train|Script/config tái lập; xác nhận SVM theo rubric|3-06; protocol khóa
Tạo tokenizer → embedding → Conv1D → pooling → classifier|Config, PAD/UNK, checkpoint và test không học vocab từ test|3-06; tài nguyên được duyệt
Đăng ký budget, seed, length, threshold và đo pilot sau duyệt|Manifest và thời gian/RAM/GPU; điều chỉnh nếu quá tải|3-07; 3-08
Train/tune RF nguồn A và đánh giá A/B/C|Hàng RF A→A/B/C, config và log|3-09; gate test khóa
Train/tune SVM nguồn A, threshold margin trên A_val|Hàng SVM A→A/B/C và log|3-09; SVM được duyệt
Train/tune CNN nguồn A, khóa tokenizer/length/checkpoint, test A/B/C|Hàng CNN A→A/B/C; log truncation và tài nguyên|3-09
Train/tune RF nguồn B trên cùng lexical và test cohort|Hàng RF B→A/B/C|3-10
Train/tune SVM nguồn B; khóa preprocessing và threshold|Hàng SVM B→A/B/C|3-11
Train CNN nguồn B; vocab học từ B_train nếu không cố định|Hàng CNN B→A/B/C; checkpoint và log truncation|3-12
Train/tune RF nguồn C, đánh giá ba test|Hàng RF C→A/B/C; bảng RF 3×3|3-13
Train/tune SVM nguồn C, đánh giá ba test|Hàng SVM C→A/B/C; bảng SVM 3×3|3-14
Train CNN nguồn C, khóa source-val, đánh giá ba test|Hàng CNN C→A/B/C; bảng CNN 3×3|3-15
Tổng hợp ba ma trận, metrics, FP/FN, truncation và chi phí|Ba bảng 3×3; FPR, F1, PR-AUC, support và threshold|3-16–3-18
Đánh giá kế hoạch CNN cải tiến tùy chọn multi-kernel/lexical|Chỉ so nếu đăng ký trước test; ý tưởng sau test cần test độc lập|3-19; nguồn lực/giảng viên duyệt
Đóng gói ba pipeline, checkpoint/config/hash; review thành viên 1|Bàn giao, checklist review và tái lập một run nếu đủ tài nguyên|3-19; đầu ra TV1
Sửa sau review; đóng góp CNN, so sánh và giới hạn|Bản cá nhân, báo cáo/slides và blocker|3-21''',
}

WEEK = [1]*3 + [2]*3 + [3]*3 + [4]*3 + [5]*3 + [6]*3 + [7]*2 + [8]*2
DAY = ['1–2','2–3','4–5','1–2','3–4','5','1–2','3–4','5','1–2','2–3','4–5','1–2','2–3','4–5','1–2','2–3','4–5','1–3','4–5','1–3','4–5']
STAGE = ['Khởi động', 'Audit & split', 'Pipeline & pilot', 'Nguồn A', 'Nguồn B', 'Nguồn C', 'Phân tích', 'Review & bàn giao']
NAMESPACE = UUID('2789ccba-a9fc-4bbc-a7ef-a48e4b21bb2b')

def tasks():
    result = []
    for member, block in ROWS.items():
        rows = [line.split('|') for line in block.splitlines()]
        assert len(rows) == 22 and all(len(row) == 3 for row in rows)
        for i, (title, deliverable, dependency) in enumerate(rows):
            code = f'{member}-{i+1:02}'
            reviewer = {1:'Thái (thành viên 3)', 2:'Thành viên 1 (chưa gán)', 3:'Tân (thành viên 2)'}[member]
            description = f'Timeline đề xuất: W{WEEK[i]} · ngày {DAY[i]} (tương đối, chưa cam kết).\nĐầu ra: {deliverable}.\nPhụ thuộc/gate: {dependency}.\nReviewer đề xuất: {reviewer}.'
            result.append(dict(id=str(uuid5(NAMESPACE, code)), title=f'{code} · {title}', description=description, assignee={1:None,2:'Tân',3:'Thái'}[member], status='todo', priority='medium', phase=f'TV{member} · W{WEEK[i]} · {STAGE[WEEK[i]-1]}', due_date=None))
    return result

def build(root):
    rows = tasks()
    (root/'assets'/'progress-plan.js').write_text('window.ATLAS_PROGRESS_PLAN = '+json.dumps(rows, ensure_ascii=False, indent=2)+';\n', encoding='utf-8')
    def sql(value):
        return 'NULL' if value is None else "'" + value.replace("'", "''") + "'"
    cols = ('id','title','description','assignee','status','priority','phase','due_date')
    values = ',\n'.join('  ('+', '.join(sql(task[col]) for col in cols)+')' for task in rows)
    (root/'progress'/'seed-plan.sql').write_text('-- Optional initial plan; review before applying. Never overwrites an existing matching ID.\n-- Status todo is an initial placeholder, not verified real-world progress.\nbegin;\ninsert into public.atlas_tasks ('+', '.join(cols)+') values\n'+values+'\non conflict (id) do nothing;\ncommit;\n', encoding='utf-8')
