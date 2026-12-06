window.ATLAS_PROGRESS_PLAN = [
  {
    "id": "e1f5c758-ea1e-531f-8e95-1c0ad7595f5b",
    "title": "1-01 · Đọc assignment RF/LR và Mia; xác định URL-only và giới hạn EBM",
    "description": "Timeline đề xuất: W1 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Ghi chú ba model, nguồn và câu hỏi giảng viên.\nPhụ thuộc/gate: Chưa cần dataset.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "89dab80a-7334-53fb-a16f-83df470bda48",
    "title": "1-02 · Kiểm metadata A/B/C: quyền, URL, nhãn, phiên bản và rủi ro",
    "description": "Timeline đề xuất: W1 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Bảng nguồn, quyền/schema; ghi rõ chưa kiểm tệp.\nPhụ thuộc/gate: 1-01.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "0419e88d-d463-5a11-b7e0-750986de4a9a",
    "title": "1-03 · Đề xuất group split, metric, grid RF/LR/EBM và checklist",
    "description": "Timeline đề xuất: W1 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Dự thảo để nhóm review; chưa mở test.\nPhụ thuộc/gate: 1-02.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "d027d33a-42f7-5348-a52e-7eea905b0b76",
    "title": "1-04 · Sau duyệt: kiểm dữ liệu được cấp, hash, nhãn, mẫu lỗi và quyền",
    "description": "Timeline đề xuất: W2 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Data card A/B/C, số lớp, mẫu loại, mapping nhãn.\nPhụ thuộc/gate: Gate phê duyệt.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "6421bb54-2b14-5ca5-ace8-b95d0e1cd3a7",
    "title": "1-05 · Audit overlap URL/domain, xung đột nhãn và manifest split",
    "description": "Timeline đề xuất: W2 · ngày 3–4 (tương đối, chưa cam kết).\nĐầu ra: Bảng trùng/xung đột; không giao domain train/val/test.\nPhụ thuộc/gate: 1-04.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "431f5773-5ac7-5b9a-8ff0-19c7f3c6bcea",
    "title": "1-06 · Kiểm parser lexical, hostname/path/query, IP, case và ký tự lạ",
    "description": "Timeline đề xuất: W2 · ngày 5 (tương đối, chưa cam kết).\nĐầu ra: Test parser và schema chung; không truy cập URL.\nPhụ thuộc/gate: 1-05.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "a07fd5ee-097b-565c-8d97-f5c5541d200f",
    "title": "1-07 · Tạo pipeline RF và imputer/scaler/LR train-only",
    "description": "Timeline đề xuất: W3 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Script/config tái lập; test chống fit scaler trên val/test.\nPhụ thuộc/gate: 1-06; protocol khóa.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "c4b4f744-7ce0-500c-9c87-02f8ff3d4b65",
    "title": "1-08 · Tạo EBM, kiểm version và internal bagging/validation theo group",
    "description": "Timeline đề xuất: W3 · ngày 3–4 (tương đối, chưa cam kết).\nĐầu ra: Config, ghi sai lệch và xin duyệt phương án.\nPhụ thuộc/gate: 1-06; EBM được duyệt.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "78254a17-d4eb-58ea-a392-c356becf066d",
    "title": "1-09 · Chốt budget, seed, threshold source-val và pilot sau duyệt",
    "description": "Timeline đề xuất: W3 · ngày 5 (tương đối, chưa cam kết).\nĐầu ra: Manifest model/grid, ngưỡng dự phòng và log pilot.\nPhụ thuộc/gate: 1-07; 1-08.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "d0f76d0e-e29e-5049-b466-40a2073eb3c0",
    "title": "1-10 · Train/tune RF nguồn A; khóa config/threshold, test A/B/C",
    "description": "Timeline đề xuất: W4 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng RF A→A/B/C, metrics, config và log.\nPhụ thuộc/gate: 1-09; gate test khóa.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "2a44f995-8f0a-546b-8487-e59d4238b3fd",
    "title": "1-11 · Train/tune LR nguồn A; khóa scaler/threshold, test A/B/C",
    "description": "Timeline đề xuất: W4 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng LR A→A/B/C, metrics, model và threshold.\nPhụ thuộc/gate: 1-09; gate test khóa.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "03794c70-842a-546c-be31-ce87ef79739c",
    "title": "1-12 · Train/tune EBM nguồn A, kiểm internal validation, test A/B/C",
    "description": "Timeline đề xuất: W4 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng EBM A→A/B/C, giải thích và sai lệch protocol.\nPhụ thuộc/gate: 1-09; EBM được duyệt.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "aa7ba8f5-3b5c-5f69-ab16-09e267b4113a",
    "title": "1-13 · Train/tune RF riêng trên B, cùng cohort và budget",
    "description": "Timeline đề xuất: W5 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng RF B→A/B/C và log.\nPhụ thuộc/gate: 1-10.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "25cadbe1-fbe5-57b2-996f-12fdbf04067b",
    "title": "1-14 · Train/tune LR riêng trên B, khóa preprocessing và threshold",
    "description": "Timeline đề xuất: W5 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng LR B→A/B/C và log.\nPhụ thuộc/gate: 1-11.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "c334f434-da28-5e70-b4b4-e0e4faf5927a",
    "title": "1-15 · Train/tune EBM riêng trên B và đánh giá cùng test",
    "description": "Timeline đề xuất: W5 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng EBM B→A/B/C và log.\nPhụ thuộc/gate: 1-12.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "b58b2938-f75a-558a-9776-dec921e35cf9",
    "title": "1-16 · Train/tune RF riêng trên C và dự đoán ba test",
    "description": "Timeline đề xuất: W6 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng RF C→A/B/C; bảng RF 3×3.\nPhụ thuộc/gate: 1-13.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "7e223cec-d94a-552c-ab3e-1be993253618",
    "title": "1-17 · Train/tune LR riêng trên C và dự đoán ba test",
    "description": "Timeline đề xuất: W6 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng LR C→A/B/C; bảng LR 3×3.\nPhụ thuộc/gate: 1-14.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "ee42e848-a366-5634-8915-68b45e6599ba",
    "title": "1-18 · Train/tune EBM riêng trên C và dự đoán ba test",
    "description": "Timeline đề xuất: W6 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng EBM C→A/B/C; bảng EBM 3×3.\nPhụ thuộc/gate: 1-15.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "f4573488-6092-53f6-b7ed-83f69b374af5",
    "title": "1-19 · Tổng hợp confusion matrix, FPR, PR-AUC, F1, uncertainty và chi phí",
    "description": "Timeline đề xuất: W7 · ngày 1–3 (tương đối, chưa cam kết).\nĐầu ra: Ba bảng 3×3, support, threshold, lý do NA.\nPhụ thuộc/gate: 1-16–1-18.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W7 · Phân tích",
    "due_date": null
  },
  {
    "id": "236748ec-59cb-5d31-9313-1e1b7c0afe7b",
    "title": "1-20 · Giải thích EBM có giới hạn; phân tích lỗi, so LR/RF với bản kiểm chéo",
    "description": "Timeline đề xuất: W7 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Báo cáo lỗi và khác biệt; không coi quan hệ là nhân quả.\nPhụ thuộc/gate: 1-19.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W7 · Phân tích",
    "due_date": null
  },
  {
    "id": "eb1c653c-1188-51ae-a42d-17c8343b5c47",
    "title": "1-21 · Đóng gói code/config/hash và review pipeline thành viên 2",
    "description": "Timeline đề xuất: W8 · ngày 1–3 (tương đối, chưa cam kết).\nĐầu ra: Bàn giao cá nhân; checklist review và tái lập một run nếu đủ tài nguyên.\nPhụ thuộc/gate: 1-20; đầu ra TV2.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W8 · Review & bàn giao",
    "due_date": null
  },
  {
    "id": "7ec21f09-891f-5926-bdff-554bbd4450c0",
    "title": "1-22 · Sửa sau review; đóng góp phương pháp, kết quả và giới hạn",
    "description": "Timeline đề xuất: W8 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Bản cá nhân, báo cáo/slides và blocker còn lại.\nPhụ thuộc/gate: 1-21.\nReviewer đề xuất: Thái (thành viên 3).",
    "assignee": null,
    "status": "todo",
    "priority": "medium",
    "phase": "TV1 · W8 · Review & bàn giao",
    "due_date": null
  },
  {
    "id": "e33143ac-e660-553b-a0c9-e24abe622811",
    "title": "2-01 · Đọc assignment LR/SVM, Mia và API XGBoost; so SVC với LinearSVC",
    "description": "Timeline đề xuất: W1 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Ghi chú ba model và câu hỏi xin phép LinearSVC.\nPhụ thuộc/gate: Chưa cần dataset.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "df39cca4-74ea-5e8a-ad62-bf100197f3c9",
    "title": "2-02 · Rà metadata, nhãn, quyền các nguồn và thông tin còn thiếu",
    "description": "Timeline đề xuất: W1 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Bảng nguồn, license/schema chưa xác minh và rủi ro.\nPhụ thuộc/gate: 2-01.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "dc4ff5bd-8e34-5270-9b4f-135016f6402e",
    "title": "2-03 · Đề xuất validation, grid LR/SVM/XGB và early stopping source-val",
    "description": "Timeline đề xuất: W1 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Dự thảo config/ngưỡng chờ review và giảng viên duyệt.\nPhụ thuộc/gate: 2-02.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "0886dcbf-2176-5a99-8b06-85bd9d566ab9",
    "title": "2-04 · Sau duyệt: kiểm tệp, hash, nhãn, số mẫu và quyền",
    "description": "Timeline đề xuất: W2 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Data card riêng A/B/C, mẫu loại và mapping.\nPhụ thuộc/gate: Gate phê duyệt.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "05de5d06-ea04-5561-ad01-2ee9cf3538e1",
    "title": "2-05 · Audit URL/domain trùng, nhãn xung đột và global group split",
    "description": "Timeline đề xuất: W2 · ngày 3–4 (tương đối, chưa cam kết).\nĐầu ra: Báo cáo overlap, test domain không giao.\nPhụ thuộc/gate: 2-04.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "97bc77be-e20d-58bb-a8ba-55235202877a",
    "title": "2-06 · Kiểm lexical extractor và normalization, không truy cập URL",
    "description": "Timeline đề xuất: W2 · ngày 5 (tương đối, chưa cam kết).\nĐầu ra: Test parser và schema chung ba nguồn.\nPhụ thuộc/gate: 2-05.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "29b44777-fafa-5ac7-8da8-83993c43af5d",
    "title": "2-07 · Tạo imputer/scaler train-only, LR và SVM tuyến tính được duyệt",
    "description": "Timeline đề xuất: W3 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Script/config và test; SVM dùng decision score, không gọi là xác suất.\nPhụ thuộc/gate: 2-06; protocol khóa.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "d4783cff-af9e-5df0-8d9f-be6c23110358",
    "title": "2-08 · Tạo pipeline XGBoost, pin version và early stopping source-val",
    "description": "Timeline đề xuất: W3 · ngày 3–4 (tương đối, chưa cam kết).\nĐầu ra: Config/test không đưa target test vào eval_set.\nPhụ thuộc/gate: 2-06.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "4f2b8634-3a9a-5384-808e-99f172b2c347",
    "title": "2-09 · Đăng ký budget/seed, threshold, evaluator; pilot sau duyệt",
    "description": "Timeline đề xuất: W3 · ngày 5 (tương đối, chưa cam kết).\nĐầu ra: Manifest, log pilot và ngưỡng dự phòng.\nPhụ thuộc/gate: 2-07; 2-08.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "01a40999-dc22-5315-923e-a9552e57cc54",
    "title": "2-10 · Train/tune LR nguồn A; khóa scaler/threshold, test A/B/C",
    "description": "Timeline đề xuất: W4 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng LR A→A/B/C, config và log.\nPhụ thuộc/gate: 2-09; gate test khóa.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "0d911e00-15d4-5485-a28e-5bb8c3f4027a",
    "title": "2-11 · Train/tune SVM nguồn A; chọn threshold decision score trên A_val",
    "description": "Timeline đề xuất: W4 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng SVM A→A/B/C, score và threshold.\nPhụ thuộc/gate: 2-09; SVM được duyệt.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "b8d4e8fb-a982-5fff-bf78-f310ca0da08c",
    "title": "2-12 · Train XGBoost nguồn A; early stop A_val, dự đoán A/B/C",
    "description": "Timeline đề xuất: W4 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng XGB A→A/B/C, best iteration và log.\nPhụ thuộc/gate: 2-09.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "49be6e53-77c6-5ac0-8d0b-2e0d5335fa27",
    "title": "2-13 · Train/tune LR nguồn B; khóa scaler và threshold",
    "description": "Timeline đề xuất: W5 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng LR B→A/B/C và log.\nPhụ thuộc/gate: 2-10.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "dcc6892d-6e2f-5fed-8763-23eab7a36efc",
    "title": "2-14 · Train/tune SVM nguồn B trên cùng lexical và test cohort",
    "description": "Timeline đề xuất: W5 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng SVM B→A/B/C và log.\nPhụ thuộc/gate: 2-11.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "a3b280c9-ae81-5610-869a-5e796ba0428f",
    "title": "2-15 · Train XGBoost nguồn B với B_val; dự đoán ba test",
    "description": "Timeline đề xuất: W5 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng XGB B→A/B/C và log.\nPhụ thuộc/gate: 2-12.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "9a7e3c8c-ec1a-59c2-a08d-d0c3ee9f41bb",
    "title": "2-16 · Train/tune LR riêng trên C; đánh giá ba test",
    "description": "Timeline đề xuất: W6 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng LR C→A/B/C; bảng LR 3×3.\nPhụ thuộc/gate: 2-13.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "9bd7b8a1-33a2-5a17-9584-207d18c777f3",
    "title": "2-17 · Train/tune SVM riêng trên C; đánh giá ba test",
    "description": "Timeline đề xuất: W6 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng SVM C→A/B/C; bảng SVM 3×3.\nPhụ thuộc/gate: 2-14.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "72f064cb-a120-5426-a16b-fe1a2d46aef8",
    "title": "2-18 · Train/tune XGBoost riêng trên C; đánh giá ba test",
    "description": "Timeline đề xuất: W6 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng XGB C→A/B/C; bảng XGB 3×3.\nPhụ thuộc/gate: 2-15.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "6d2cb968-1113-5592-9ee1-1bb400ea65af",
    "title": "2-19 · Tổng hợp ba ma trận, FPR, precision/recall, PR-AUC và chi phí",
    "description": "Timeline đề xuất: W7 · ngày 1–3 (tương đối, chưa cam kết).\nĐầu ra: Ba bảng 3×3, support/threshold, CI theo domain nếu đủ nhóm.\nPhụ thuộc/gate: 2-16–2-18.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W7 · Phân tích",
    "due_date": null
  },
  {
    "id": "013c038c-d816-5cb5-8ac7-e754881ecfa2",
    "title": "2-20 · Phân tích FP/FN, so LR/SVM với bản kiểm chéo và compute",
    "description": "Timeline đề xuất: W7 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Báo cáo lỗi, config/seed và representation.\nPhụ thuộc/gate: 2-19.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W7 · Phân tích",
    "due_date": null
  },
  {
    "id": "7376b525-5f2d-54df-b621-36409ab35235",
    "title": "2-21 · Đóng gói pipeline, config/hash; review pipeline thành viên 3",
    "description": "Timeline đề xuất: W8 · ngày 1–3 (tương đối, chưa cam kết).\nĐầu ra: Bàn giao, checklist review và tái lập một run nếu đủ tài nguyên.\nPhụ thuộc/gate: 2-20; đầu ra TV3.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W8 · Review & bàn giao",
    "due_date": null
  },
  {
    "id": "c08b4fe7-4456-5cab-a803-14fbb18fab04",
    "title": "2-22 · Sửa sau review; đóng góp protocol, kết quả và giới hạn",
    "description": "Timeline đề xuất: W8 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Bản cá nhân, báo cáo/slides và blocker.\nPhụ thuộc/gate: 2-21.\nReviewer đề xuất: Thành viên 1 (chưa gán).",
    "assignee": "Tân",
    "status": "todo",
    "priority": "medium",
    "phase": "TV2 · W8 · Review & bàn giao",
    "due_date": null
  },
  {
    "id": "d3ecb384-5bcf-5f4e-8023-2b34c697e194",
    "title": "3-01 · Đọc assignment RF/SVM, Aljofey và URLNet; phân biệt CNN cơ bản với paper",
    "description": "Timeline đề xuất: W1 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Ghi chú ba model và câu hỏi xin phép LinearSVC.\nPhụ thuộc/gate: Chưa cần dataset.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "baa4cb41-4f1b-5ad9-9694-7675f23affdd",
    "title": "3-02 · Kiểm metadata, quyền, nhãn và nguồn raw URL",
    "description": "Timeline đề xuất: W1 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Bảng nguồn và rủi ro thiếu URL/label/license.\nPhụ thuộc/gate: 3-01.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "b6c03c28-e7fb-59e1-a0c0-daed7d361d9c",
    "title": "3-03 · Đề xuất tokenizer, sequence length, budget CNN, group split và metric",
    "description": "Timeline đề xuất: W1 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Dự thảo CNN baseline và cải tiến tùy chọn; không chọn theo test.\nPhụ thuộc/gate: 3-02.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W1 · Khởi động",
    "due_date": null
  },
  {
    "id": "356bfb86-2779-585b-b511-1d1b2a603d65",
    "title": "3-04 · Sau duyệt: kiểm hash, nhãn, quyền, hai lớp và chuỗi URL",
    "description": "Timeline đề xuất: W2 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Data card A/B/C, mẫu loại và mapping label.\nPhụ thuộc/gate: Gate phê duyệt.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "791dd9b1-a3d9-52e4-98fa-5e22f300c64b",
    "title": "3-05 · Audit URL/domain trùng, xung đột nhãn và split toàn nguồn",
    "description": "Timeline đề xuất: W2 · ngày 3–4 (tương đối, chưa cam kết).\nĐầu ra: Báo cáo overlap và kiểm không giao nhóm train/val/test.\nPhụ thuộc/gate: 3-04.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "d03d85d1-25b7-5aa7-b7b2-eae03a0938e6",
    "title": "3-06 · Kiểm parser, ký tự, encoding, PAD/UNK và case path/query",
    "description": "Timeline đề xuất: W2 · ngày 5 (tương đối, chưa cam kết).\nĐầu ra: Test parser và vocabulary train-only/fixed.\nPhụ thuộc/gate: 3-05.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W2 · Audit & split",
    "due_date": null
  },
  {
    "id": "3e63db32-366f-5a03-86d2-df3d1a0fa48e",
    "title": "3-07 · Tạo RF và SVM tuyến tính cùng lexical vector, scaler fit train",
    "description": "Timeline đề xuất: W3 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Script/config tái lập; xác nhận SVM theo rubric.\nPhụ thuộc/gate: 3-06; protocol khóa.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "f1c778ef-c60b-54f5-ac1f-f414045fff6d",
    "title": "3-08 · Tạo tokenizer → embedding → Conv1D → pooling → classifier",
    "description": "Timeline đề xuất: W3 · ngày 3–4 (tương đối, chưa cam kết).\nĐầu ra: Config, PAD/UNK, checkpoint và test không học vocab từ test.\nPhụ thuộc/gate: 3-06; tài nguyên được duyệt.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "d2a2461c-5b51-5e80-a012-bb5f15889d58",
    "title": "3-09 · Đăng ký budget, seed, length, threshold và đo pilot sau duyệt",
    "description": "Timeline đề xuất: W3 · ngày 5 (tương đối, chưa cam kết).\nĐầu ra: Manifest và thời gian/RAM/GPU; điều chỉnh nếu quá tải.\nPhụ thuộc/gate: 3-07; 3-08.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W3 · Pipeline & pilot",
    "due_date": null
  },
  {
    "id": "67ec4d85-a764-5327-bf8f-fc3fb0cc858b",
    "title": "3-10 · Train/tune RF nguồn A và đánh giá A/B/C",
    "description": "Timeline đề xuất: W4 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng RF A→A/B/C, config và log.\nPhụ thuộc/gate: 3-09; gate test khóa.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "57a013bb-45f8-55e2-86d1-43144bec752c",
    "title": "3-11 · Train/tune SVM nguồn A, threshold margin trên A_val",
    "description": "Timeline đề xuất: W4 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng SVM A→A/B/C và log.\nPhụ thuộc/gate: 3-09; SVM được duyệt.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "a1d2b0b0-6016-5023-93cd-a2722caddc1f",
    "title": "3-12 · Train/tune CNN nguồn A, khóa tokenizer/length/checkpoint, test A/B/C",
    "description": "Timeline đề xuất: W4 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng CNN A→A/B/C; log truncation và tài nguyên.\nPhụ thuộc/gate: 3-09.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W4 · Nguồn A",
    "due_date": null
  },
  {
    "id": "45e38cd8-c0f8-5c4c-a62c-ede488989039",
    "title": "3-13 · Train/tune RF nguồn B trên cùng lexical và test cohort",
    "description": "Timeline đề xuất: W5 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng RF B→A/B/C.\nPhụ thuộc/gate: 3-10.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "e8495b59-1461-54d8-a28d-f8d004c1301a",
    "title": "3-14 · Train/tune SVM nguồn B; khóa preprocessing và threshold",
    "description": "Timeline đề xuất: W5 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng SVM B→A/B/C.\nPhụ thuộc/gate: 3-11.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "9fa7ff0f-f583-5fb7-84e1-6bcab28bfbc2",
    "title": "3-15 · Train CNN nguồn B; vocab học từ B_train nếu không cố định",
    "description": "Timeline đề xuất: W5 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng CNN B→A/B/C; checkpoint và log truncation.\nPhụ thuộc/gate: 3-12.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W5 · Nguồn B",
    "due_date": null
  },
  {
    "id": "65ef72d7-6b4b-5021-aa30-97c8b2fe242a",
    "title": "3-16 · Train/tune RF nguồn C, đánh giá ba test",
    "description": "Timeline đề xuất: W6 · ngày 1–2 (tương đối, chưa cam kết).\nĐầu ra: Hàng RF C→A/B/C; bảng RF 3×3.\nPhụ thuộc/gate: 3-13.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "ef5f44ff-6ee7-52ae-bc18-41f9a205d778",
    "title": "3-17 · Train/tune SVM nguồn C, đánh giá ba test",
    "description": "Timeline đề xuất: W6 · ngày 2–3 (tương đối, chưa cam kết).\nĐầu ra: Hàng SVM C→A/B/C; bảng SVM 3×3.\nPhụ thuộc/gate: 3-14.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "3c137846-20cb-5e12-a837-6350d8d56bf7",
    "title": "3-18 · Train CNN nguồn C, khóa source-val, đánh giá ba test",
    "description": "Timeline đề xuất: W6 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Hàng CNN C→A/B/C; bảng CNN 3×3.\nPhụ thuộc/gate: 3-15.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W6 · Nguồn C",
    "due_date": null
  },
  {
    "id": "c5607623-8e04-5e31-857b-117ce989bb02",
    "title": "3-19 · Tổng hợp ba ma trận, metrics, FP/FN, truncation và chi phí",
    "description": "Timeline đề xuất: W7 · ngày 1–3 (tương đối, chưa cam kết).\nĐầu ra: Ba bảng 3×3; FPR, F1, PR-AUC, support và threshold.\nPhụ thuộc/gate: 3-16–3-18.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W7 · Phân tích",
    "due_date": null
  },
  {
    "id": "9632f503-ab75-5f8a-a03d-c6b3b515d131",
    "title": "3-20 · Đánh giá kế hoạch CNN cải tiến tùy chọn multi-kernel/lexical",
    "description": "Timeline đề xuất: W7 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Chỉ so nếu đăng ký trước test; ý tưởng sau test cần test độc lập.\nPhụ thuộc/gate: 3-19; nguồn lực/giảng viên duyệt.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W7 · Phân tích",
    "due_date": null
  },
  {
    "id": "cb182df5-2c87-5687-b34e-6da0cfd47206",
    "title": "3-21 · Đóng gói ba pipeline, checkpoint/config/hash; review thành viên 1",
    "description": "Timeline đề xuất: W8 · ngày 1–3 (tương đối, chưa cam kết).\nĐầu ra: Bàn giao, checklist review và tái lập một run nếu đủ tài nguyên.\nPhụ thuộc/gate: 3-19; đầu ra TV1.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W8 · Review & bàn giao",
    "due_date": null
  },
  {
    "id": "e24f8ca1-19c8-5707-b64c-c1c7e5d421f9",
    "title": "3-22 · Sửa sau review; đóng góp CNN, so sánh và giới hạn",
    "description": "Timeline đề xuất: W8 · ngày 4–5 (tương đối, chưa cam kết).\nĐầu ra: Bản cá nhân, báo cáo/slides và blocker.\nPhụ thuộc/gate: 3-21.\nReviewer đề xuất: Tân (thành viên 2).",
    "assignee": "Thái",
    "status": "todo",
    "priority": "medium",
    "phase": "TV3 · W8 · Review & bàn giao",
    "due_date": null
  }
];
