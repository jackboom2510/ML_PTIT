# Báo cáo LaTeX

Nội dung theo báo cáo bảy chương, kèm 6 biểu đồ SHAP và 2 biểu đồ bổ sung. Biểu đồ chấm thể hiện từng dòng validation ẩn danh; không có URL, tên miền hay bảng score từng dòng.

## Biên dịch

Cần XeLaTeX và các gói TeX Live thường dùng (fontspec, extsizes, geometry, setspace, graphicx, float, longtable, array, caption, amsmath, hyperref, fancyhdr, titlesec; phông TeX Gyre Termes). Từ thư mục này:

```sh
xelatex -interaction=nonstopmode -halt-on-error bao-cao.tex
xelatex -interaction=nonstopmode -halt-on-error bao-cao.tex
```

Hoặc tải toàn bộ thư mục lên Overleaf và chọn XeLaTeX. Nếu có Times New Roman, tài liệu dùng phông đó; nếu không sẽ dùng TeX Gyre Termes. Điền thông tin [Cần xác nhận] trước khi nộp. Số trang/mục lục được tính khi biên dịch.

Bản mở rộng giữ sáu hình SHAP, bổ sung tám hình EDA/F1/confusion matrix, lý thuyết và khung cộng tác. Chưa được biên dịch trong môi trường tạo tài liệu.
