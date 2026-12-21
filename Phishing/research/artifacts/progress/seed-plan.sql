-- Optional initial plan; review before applying. Never overwrites an existing matching ID.
-- Status todo is an initial placeholder, not verified real-world progress.
begin;
insert into public.atlas_tasks (id, title, description, assignee, status, priority, phase, due_date) values
  ('e1f5c758-ea1e-531f-8e95-1c0ad7595f5b', '1-01 · Đọc assignment RF/LR và Mia; xác định URL-only và giới hạn EBM', 'Timeline đề xuất: W1 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Ghi chú ba model, nguồn và câu hỏi giảng viên.
Phụ thuộc/gate: Chưa cần dataset.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W1 · Khởi động', NULL),
  ('89dab80a-7334-53fb-a16f-83df470bda48', '1-02 · Kiểm metadata A/B/C: quyền, URL, nhãn, phiên bản và rủi ro', 'Timeline đề xuất: W1 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Bảng nguồn, quyền/schema; ghi rõ chưa kiểm tệp.
Phụ thuộc/gate: 1-01.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W1 · Khởi động', NULL),
  ('0419e88d-d463-5a11-b7e0-750986de4a9a', '1-03 · Đề xuất group split, metric, grid RF/LR/EBM và checklist', 'Timeline đề xuất: W1 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Dự thảo để nhóm review; chưa mở test.
Phụ thuộc/gate: 1-02.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W1 · Khởi động', NULL),
  ('d027d33a-42f7-5348-a52e-7eea905b0b76', '1-04 · Sau duyệt: kiểm dữ liệu được cấp, hash, nhãn, mẫu lỗi và quyền', 'Timeline đề xuất: W2 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Data card A/B/C, số lớp, mẫu loại, mapping nhãn.
Phụ thuộc/gate: Gate phê duyệt.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W2 · Audit & split', NULL),
  ('6421bb54-2b14-5ca5-ace8-b95d0e1cd3a7', '1-05 · Audit overlap URL/domain, xung đột nhãn và manifest split', 'Timeline đề xuất: W2 · ngày 3–4 (tương đối, chưa cam kết).
Đầu ra: Bảng trùng/xung đột; không giao domain train/val/test.
Phụ thuộc/gate: 1-04.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W2 · Audit & split', NULL),
  ('431f5773-5ac7-5b9a-8ff0-19c7f3c6bcea', '1-06 · Kiểm parser lexical, hostname/path/query, IP, case và ký tự lạ', 'Timeline đề xuất: W2 · ngày 5 (tương đối, chưa cam kết).
Đầu ra: Test parser và schema chung; không truy cập URL.
Phụ thuộc/gate: 1-05.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W2 · Audit & split', NULL),
  ('a07fd5ee-097b-565c-8d97-f5c5541d200f', '1-07 · Tạo pipeline RF và imputer/scaler/LR train-only', 'Timeline đề xuất: W3 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Script/config tái lập; test chống fit scaler trên val/test.
Phụ thuộc/gate: 1-06; protocol khóa.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W3 · Pipeline & pilot', NULL),
  ('c4b4f744-7ce0-500c-9c87-02f8ff3d4b65', '1-08 · Tạo EBM, kiểm version và internal bagging/validation theo group', 'Timeline đề xuất: W3 · ngày 3–4 (tương đối, chưa cam kết).
Đầu ra: Config, ghi sai lệch và xin duyệt phương án.
Phụ thuộc/gate: 1-06; EBM được duyệt.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W3 · Pipeline & pilot', NULL),
  ('78254a17-d4eb-58ea-a392-c356becf066d', '1-09 · Chốt budget, seed, threshold source-val và pilot sau duyệt', 'Timeline đề xuất: W3 · ngày 5 (tương đối, chưa cam kết).
Đầu ra: Manifest model/grid, ngưỡng dự phòng và log pilot.
Phụ thuộc/gate: 1-07; 1-08.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W3 · Pipeline & pilot', NULL),
  ('d0f76d0e-e29e-5049-b466-40a2073eb3c0', '1-10 · Train/tune RF nguồn A; khóa config/threshold, test A/B/C', 'Timeline đề xuất: W4 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng RF A→A/B/C, metrics, config và log.
Phụ thuộc/gate: 1-09; gate test khóa.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W4 · Nguồn A', NULL),
  ('2a44f995-8f0a-546b-8487-e59d4238b3fd', '1-11 · Train/tune LR nguồn A; khóa scaler/threshold, test A/B/C', 'Timeline đề xuất: W4 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng LR A→A/B/C, metrics, model và threshold.
Phụ thuộc/gate: 1-09; gate test khóa.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W4 · Nguồn A', NULL),
  ('03794c70-842a-546c-be31-ce87ef79739c', '1-12 · Train/tune EBM nguồn A, kiểm internal validation, test A/B/C', 'Timeline đề xuất: W4 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng EBM A→A/B/C, giải thích và sai lệch protocol.
Phụ thuộc/gate: 1-09; EBM được duyệt.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W4 · Nguồn A', NULL),
  ('aa7ba8f5-3b5c-5f69-ab16-09e267b4113a', '1-13 · Train/tune RF riêng trên B, cùng cohort và budget', 'Timeline đề xuất: W5 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng RF B→A/B/C và log.
Phụ thuộc/gate: 1-10.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W5 · Nguồn B', NULL),
  ('25cadbe1-fbe5-57b2-996f-12fdbf04067b', '1-14 · Train/tune LR riêng trên B, khóa preprocessing và threshold', 'Timeline đề xuất: W5 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng LR B→A/B/C và log.
Phụ thuộc/gate: 1-11.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W5 · Nguồn B', NULL),
  ('c334f434-da28-5e70-b4b4-e0e4faf5927a', '1-15 · Train/tune EBM riêng trên B và đánh giá cùng test', 'Timeline đề xuất: W5 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng EBM B→A/B/C và log.
Phụ thuộc/gate: 1-12.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W5 · Nguồn B', NULL),
  ('b58b2938-f75a-558a-9776-dec921e35cf9', '1-16 · Train/tune RF riêng trên C và dự đoán ba test', 'Timeline đề xuất: W6 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng RF C→A/B/C; bảng RF 3×3.
Phụ thuộc/gate: 1-13.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W6 · Nguồn C', NULL),
  ('7e223cec-d94a-552c-ab3e-1be993253618', '1-17 · Train/tune LR riêng trên C và dự đoán ba test', 'Timeline đề xuất: W6 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng LR C→A/B/C; bảng LR 3×3.
Phụ thuộc/gate: 1-14.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W6 · Nguồn C', NULL),
  ('ee42e848-a366-5634-8915-68b45e6599ba', '1-18 · Train/tune EBM riêng trên C và dự đoán ba test', 'Timeline đề xuất: W6 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng EBM C→A/B/C; bảng EBM 3×3.
Phụ thuộc/gate: 1-15.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W6 · Nguồn C', NULL),
  ('f4573488-6092-53f6-b7ed-83f69b374af5', '1-19 · Tổng hợp confusion matrix, FPR, PR-AUC, F1, uncertainty và chi phí', 'Timeline đề xuất: W7 · ngày 1–3 (tương đối, chưa cam kết).
Đầu ra: Ba bảng 3×3, support, threshold, lý do NA.
Phụ thuộc/gate: 1-16–1-18.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W7 · Phân tích', NULL),
  ('236748ec-59cb-5d31-9313-1e1b7c0afe7b', '1-20 · Giải thích EBM có giới hạn; phân tích lỗi, so LR/RF với bản kiểm chéo', 'Timeline đề xuất: W7 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Báo cáo lỗi và khác biệt; không coi quan hệ là nhân quả.
Phụ thuộc/gate: 1-19.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W7 · Phân tích', NULL),
  ('eb1c653c-1188-51ae-a42d-17c8343b5c47', '1-21 · Đóng gói code/config/hash và review pipeline thành viên 2', 'Timeline đề xuất: W8 · ngày 1–3 (tương đối, chưa cam kết).
Đầu ra: Bàn giao cá nhân; checklist review và tái lập một run nếu đủ tài nguyên.
Phụ thuộc/gate: 1-20; đầu ra TV2.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W8 · Review & bàn giao', NULL),
  ('7ec21f09-891f-5926-bdff-554bbd4450c0', '1-22 · Sửa sau review; đóng góp phương pháp, kết quả và giới hạn', 'Timeline đề xuất: W8 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Bản cá nhân, báo cáo/slides và blocker còn lại.
Phụ thuộc/gate: 1-21.
Reviewer đề xuất: Thái (thành viên 3).', NULL, 'todo', 'medium', 'TV1 · W8 · Review & bàn giao', NULL),
  ('e33143ac-e660-553b-a0c9-e24abe622811', '2-01 · Đọc assignment LR/SVM, Mia và API XGBoost; so SVC với LinearSVC', 'Timeline đề xuất: W1 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Ghi chú ba model và câu hỏi xin phép LinearSVC.
Phụ thuộc/gate: Chưa cần dataset.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W1 · Khởi động', NULL),
  ('df39cca4-74ea-5e8a-ad62-bf100197f3c9', '2-02 · Rà metadata, nhãn, quyền các nguồn và thông tin còn thiếu', 'Timeline đề xuất: W1 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Bảng nguồn, license/schema chưa xác minh và rủi ro.
Phụ thuộc/gate: 2-01.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W1 · Khởi động', NULL),
  ('dc4ff5bd-8e34-5270-9b4f-135016f6402e', '2-03 · Đề xuất validation, grid LR/SVM/XGB và early stopping source-val', 'Timeline đề xuất: W1 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Dự thảo config/ngưỡng chờ review và giảng viên duyệt.
Phụ thuộc/gate: 2-02.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W1 · Khởi động', NULL),
  ('0886dcbf-2176-5a99-8b06-85bd9d566ab9', '2-04 · Sau duyệt: kiểm tệp, hash, nhãn, số mẫu và quyền', 'Timeline đề xuất: W2 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Data card riêng A/B/C, mẫu loại và mapping.
Phụ thuộc/gate: Gate phê duyệt.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W2 · Audit & split', NULL),
  ('05de5d06-ea04-5561-ad01-2ee9cf3538e1', '2-05 · Audit URL/domain trùng, nhãn xung đột và global group split', 'Timeline đề xuất: W2 · ngày 3–4 (tương đối, chưa cam kết).
Đầu ra: Báo cáo overlap, test domain không giao.
Phụ thuộc/gate: 2-04.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W2 · Audit & split', NULL),
  ('97bc77be-e20d-58bb-a8ba-55235202877a', '2-06 · Kiểm lexical extractor và normalization, không truy cập URL', 'Timeline đề xuất: W2 · ngày 5 (tương đối, chưa cam kết).
Đầu ra: Test parser và schema chung ba nguồn.
Phụ thuộc/gate: 2-05.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W2 · Audit & split', NULL),
  ('29b44777-fafa-5ac7-8da8-83993c43af5d', '2-07 · Tạo imputer/scaler train-only, LR và SVM tuyến tính được duyệt', 'Timeline đề xuất: W3 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Script/config và test; SVM dùng decision score, không gọi là xác suất.
Phụ thuộc/gate: 2-06; protocol khóa.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W3 · Pipeline & pilot', NULL),
  ('d4783cff-af9e-5df0-8d9f-be6c23110358', '2-08 · Tạo pipeline XGBoost, pin version và early stopping source-val', 'Timeline đề xuất: W3 · ngày 3–4 (tương đối, chưa cam kết).
Đầu ra: Config/test không đưa target test vào eval_set.
Phụ thuộc/gate: 2-06.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W3 · Pipeline & pilot', NULL),
  ('4f2b8634-3a9a-5384-808e-99f172b2c347', '2-09 · Đăng ký budget/seed, threshold, evaluator; pilot sau duyệt', 'Timeline đề xuất: W3 · ngày 5 (tương đối, chưa cam kết).
Đầu ra: Manifest, log pilot và ngưỡng dự phòng.
Phụ thuộc/gate: 2-07; 2-08.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W3 · Pipeline & pilot', NULL),
  ('01a40999-dc22-5315-923e-a9552e57cc54', '2-10 · Train/tune LR nguồn A; khóa scaler/threshold, test A/B/C', 'Timeline đề xuất: W4 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng LR A→A/B/C, config và log.
Phụ thuộc/gate: 2-09; gate test khóa.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W4 · Nguồn A', NULL),
  ('0d911e00-15d4-5485-a28e-5bb8c3f4027a', '2-11 · Train/tune SVM nguồn A; chọn threshold decision score trên A_val', 'Timeline đề xuất: W4 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng SVM A→A/B/C, score và threshold.
Phụ thuộc/gate: 2-09; SVM được duyệt.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W4 · Nguồn A', NULL),
  ('b8d4e8fb-a982-5fff-bf78-f310ca0da08c', '2-12 · Train XGBoost nguồn A; early stop A_val, dự đoán A/B/C', 'Timeline đề xuất: W4 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng XGB A→A/B/C, best iteration và log.
Phụ thuộc/gate: 2-09.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W4 · Nguồn A', NULL),
  ('49be6e53-77c6-5ac0-8d0b-2e0d5335fa27', '2-13 · Train/tune LR nguồn B; khóa scaler và threshold', 'Timeline đề xuất: W5 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng LR B→A/B/C và log.
Phụ thuộc/gate: 2-10.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W5 · Nguồn B', NULL),
  ('dcc6892d-6e2f-5fed-8763-23eab7a36efc', '2-14 · Train/tune SVM nguồn B trên cùng lexical và test cohort', 'Timeline đề xuất: W5 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng SVM B→A/B/C và log.
Phụ thuộc/gate: 2-11.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W5 · Nguồn B', NULL),
  ('a3b280c9-ae81-5610-869a-5e796ba0428f', '2-15 · Train XGBoost nguồn B với B_val; dự đoán ba test', 'Timeline đề xuất: W5 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng XGB B→A/B/C và log.
Phụ thuộc/gate: 2-12.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W5 · Nguồn B', NULL),
  ('9a7e3c8c-ec1a-59c2-a08d-d0c3ee9f41bb', '2-16 · Train/tune LR riêng trên C; đánh giá ba test', 'Timeline đề xuất: W6 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng LR C→A/B/C; bảng LR 3×3.
Phụ thuộc/gate: 2-13.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W6 · Nguồn C', NULL),
  ('9bd7b8a1-33a2-5a17-9584-207d18c777f3', '2-17 · Train/tune SVM riêng trên C; đánh giá ba test', 'Timeline đề xuất: W6 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng SVM C→A/B/C; bảng SVM 3×3.
Phụ thuộc/gate: 2-14.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W6 · Nguồn C', NULL),
  ('72f064cb-a120-5426-a16b-fe1a2d46aef8', '2-18 · Train/tune XGBoost riêng trên C; đánh giá ba test', 'Timeline đề xuất: W6 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng XGB C→A/B/C; bảng XGB 3×3.
Phụ thuộc/gate: 2-15.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W6 · Nguồn C', NULL),
  ('6d2cb968-1113-5592-9ee1-1bb400ea65af', '2-19 · Tổng hợp ba ma trận, FPR, precision/recall, PR-AUC và chi phí', 'Timeline đề xuất: W7 · ngày 1–3 (tương đối, chưa cam kết).
Đầu ra: Ba bảng 3×3, support/threshold, CI theo domain nếu đủ nhóm.
Phụ thuộc/gate: 2-16–2-18.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W7 · Phân tích', NULL),
  ('013c038c-d816-5cb5-8ac7-e754881ecfa2', '2-20 · Phân tích FP/FN, so LR/SVM với bản kiểm chéo và compute', 'Timeline đề xuất: W7 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Báo cáo lỗi, config/seed và representation.
Phụ thuộc/gate: 2-19.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W7 · Phân tích', NULL),
  ('7376b525-5f2d-54df-b621-36409ab35235', '2-21 · Đóng gói pipeline, config/hash; review pipeline thành viên 3', 'Timeline đề xuất: W8 · ngày 1–3 (tương đối, chưa cam kết).
Đầu ra: Bàn giao, checklist review và tái lập một run nếu đủ tài nguyên.
Phụ thuộc/gate: 2-20; đầu ra TV3.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W8 · Review & bàn giao', NULL),
  ('c08b4fe7-4456-5cab-a803-14fbb18fab04', '2-22 · Sửa sau review; đóng góp protocol, kết quả và giới hạn', 'Timeline đề xuất: W8 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Bản cá nhân, báo cáo/slides và blocker.
Phụ thuộc/gate: 2-21.
Reviewer đề xuất: Thành viên 1 (chưa gán).', 'Tân', 'todo', 'medium', 'TV2 · W8 · Review & bàn giao', NULL),
  ('d3ecb384-5bcf-5f4e-8023-2b34c697e194', '3-01 · Đọc assignment RF/SVM, Aljofey và URLNet; phân biệt CNN cơ bản với paper', 'Timeline đề xuất: W1 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Ghi chú ba model và câu hỏi xin phép LinearSVC.
Phụ thuộc/gate: Chưa cần dataset.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W1 · Khởi động', NULL),
  ('baa4cb41-4f1b-5ad9-9694-7675f23affdd', '3-02 · Kiểm metadata, quyền, nhãn và nguồn raw URL', 'Timeline đề xuất: W1 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Bảng nguồn và rủi ro thiếu URL/label/license.
Phụ thuộc/gate: 3-01.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W1 · Khởi động', NULL),
  ('b6c03c28-e7fb-59e1-a0c0-daed7d361d9c', '3-03 · Đề xuất tokenizer, sequence length, budget CNN, group split và metric', 'Timeline đề xuất: W1 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Dự thảo CNN baseline và cải tiến tùy chọn; không chọn theo test.
Phụ thuộc/gate: 3-02.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W1 · Khởi động', NULL),
  ('356bfb86-2779-585b-b511-1d1b2a603d65', '3-04 · Sau duyệt: kiểm hash, nhãn, quyền, hai lớp và chuỗi URL', 'Timeline đề xuất: W2 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Data card A/B/C, mẫu loại và mapping label.
Phụ thuộc/gate: Gate phê duyệt.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W2 · Audit & split', NULL),
  ('791dd9b1-a3d9-52e4-98fa-5e22f300c64b', '3-05 · Audit URL/domain trùng, xung đột nhãn và split toàn nguồn', 'Timeline đề xuất: W2 · ngày 3–4 (tương đối, chưa cam kết).
Đầu ra: Báo cáo overlap và kiểm không giao nhóm train/val/test.
Phụ thuộc/gate: 3-04.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W2 · Audit & split', NULL),
  ('d03d85d1-25b7-5aa7-b7b2-eae03a0938e6', '3-06 · Kiểm parser, ký tự, encoding, PAD/UNK và case path/query', 'Timeline đề xuất: W2 · ngày 5 (tương đối, chưa cam kết).
Đầu ra: Test parser và vocabulary train-only/fixed.
Phụ thuộc/gate: 3-05.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W2 · Audit & split', NULL),
  ('3e63db32-366f-5a03-86d2-df3d1a0fa48e', '3-07 · Tạo RF và SVM tuyến tính cùng lexical vector, scaler fit train', 'Timeline đề xuất: W3 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Script/config tái lập; xác nhận SVM theo rubric.
Phụ thuộc/gate: 3-06; protocol khóa.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W3 · Pipeline & pilot', NULL),
  ('f1c778ef-c60b-54f5-ac1f-f414045fff6d', '3-08 · Tạo tokenizer → embedding → Conv1D → pooling → classifier', 'Timeline đề xuất: W3 · ngày 3–4 (tương đối, chưa cam kết).
Đầu ra: Config, PAD/UNK, checkpoint và test không học vocab từ test.
Phụ thuộc/gate: 3-06; tài nguyên được duyệt.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W3 · Pipeline & pilot', NULL),
  ('d2a2461c-5b51-5e80-a012-bb5f15889d58', '3-09 · Đăng ký budget, seed, length, threshold và đo pilot sau duyệt', 'Timeline đề xuất: W3 · ngày 5 (tương đối, chưa cam kết).
Đầu ra: Manifest và thời gian/RAM/GPU; điều chỉnh nếu quá tải.
Phụ thuộc/gate: 3-07; 3-08.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W3 · Pipeline & pilot', NULL),
  ('67ec4d85-a764-5327-bf8f-fc3fb0cc858b', '3-10 · Train/tune RF nguồn A và đánh giá A/B/C', 'Timeline đề xuất: W4 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng RF A→A/B/C, config và log.
Phụ thuộc/gate: 3-09; gate test khóa.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W4 · Nguồn A', NULL),
  ('57a013bb-45f8-55e2-86d1-43144bec752c', '3-11 · Train/tune SVM nguồn A, threshold margin trên A_val', 'Timeline đề xuất: W4 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng SVM A→A/B/C và log.
Phụ thuộc/gate: 3-09; SVM được duyệt.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W4 · Nguồn A', NULL),
  ('a1d2b0b0-6016-5023-93cd-a2722caddc1f', '3-12 · Train/tune CNN nguồn A, khóa tokenizer/length/checkpoint, test A/B/C', 'Timeline đề xuất: W4 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng CNN A→A/B/C; log truncation và tài nguyên.
Phụ thuộc/gate: 3-09.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W4 · Nguồn A', NULL),
  ('45e38cd8-c0f8-5c4c-a62c-ede488989039', '3-13 · Train/tune RF nguồn B trên cùng lexical và test cohort', 'Timeline đề xuất: W5 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng RF B→A/B/C.
Phụ thuộc/gate: 3-10.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W5 · Nguồn B', NULL),
  ('e8495b59-1461-54d8-a28d-f8d004c1301a', '3-14 · Train/tune SVM nguồn B; khóa preprocessing và threshold', 'Timeline đề xuất: W5 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng SVM B→A/B/C.
Phụ thuộc/gate: 3-11.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W5 · Nguồn B', NULL),
  ('9fa7ff0f-f583-5fb7-84e1-6bcab28bfbc2', '3-15 · Train CNN nguồn B; vocab học từ B_train nếu không cố định', 'Timeline đề xuất: W5 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng CNN B→A/B/C; checkpoint và log truncation.
Phụ thuộc/gate: 3-12.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W5 · Nguồn B', NULL),
  ('65ef72d7-6b4b-5021-aa30-97c8b2fe242a', '3-16 · Train/tune RF nguồn C, đánh giá ba test', 'Timeline đề xuất: W6 · ngày 1–2 (tương đối, chưa cam kết).
Đầu ra: Hàng RF C→A/B/C; bảng RF 3×3.
Phụ thuộc/gate: 3-13.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W6 · Nguồn C', NULL),
  ('ef5f44ff-6ee7-52ae-bc18-41f9a205d778', '3-17 · Train/tune SVM nguồn C, đánh giá ba test', 'Timeline đề xuất: W6 · ngày 2–3 (tương đối, chưa cam kết).
Đầu ra: Hàng SVM C→A/B/C; bảng SVM 3×3.
Phụ thuộc/gate: 3-14.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W6 · Nguồn C', NULL),
  ('3c137846-20cb-5e12-a837-6350d8d56bf7', '3-18 · Train CNN nguồn C, khóa source-val, đánh giá ba test', 'Timeline đề xuất: W6 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Hàng CNN C→A/B/C; bảng CNN 3×3.
Phụ thuộc/gate: 3-15.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W6 · Nguồn C', NULL),
  ('c5607623-8e04-5e31-857b-117ce989bb02', '3-19 · Tổng hợp ba ma trận, metrics, FP/FN, truncation và chi phí', 'Timeline đề xuất: W7 · ngày 1–3 (tương đối, chưa cam kết).
Đầu ra: Ba bảng 3×3; FPR, F1, PR-AUC, support và threshold.
Phụ thuộc/gate: 3-16–3-18.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W7 · Phân tích', NULL),
  ('9632f503-ab75-5f8a-a03d-c6b3b515d131', '3-20 · Đánh giá kế hoạch CNN cải tiến tùy chọn multi-kernel/lexical', 'Timeline đề xuất: W7 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Chỉ so nếu đăng ký trước test; ý tưởng sau test cần test độc lập.
Phụ thuộc/gate: 3-19; nguồn lực/giảng viên duyệt.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W7 · Phân tích', NULL),
  ('cb182df5-2c87-5687-b34e-6da0cfd47206', '3-21 · Đóng gói ba pipeline, checkpoint/config/hash; review thành viên 1', 'Timeline đề xuất: W8 · ngày 1–3 (tương đối, chưa cam kết).
Đầu ra: Bàn giao, checklist review và tái lập một run nếu đủ tài nguyên.
Phụ thuộc/gate: 3-19; đầu ra TV1.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W8 · Review & bàn giao', NULL),
  ('e24f8ca1-19c8-5707-b64c-c1c7e5d421f9', '3-22 · Sửa sau review; đóng góp CNN, so sánh và giới hạn', 'Timeline đề xuất: W8 · ngày 4–5 (tương đối, chưa cam kết).
Đầu ra: Bản cá nhân, báo cáo/slides và blocker.
Phụ thuộc/gate: 3-21.
Reviewer đề xuất: Tân (thành viên 2).', 'Thái', 'todo', 'medium', 'TV3 · W8 · Review & bàn giao', NULL)
on conflict (id) do nothing;
commit;
