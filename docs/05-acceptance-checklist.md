# Checklist bàn giao cho AI agent

- [ ] `dotnet restore` và `dotnet build` thành công; API khởi động với DB sạch từ full setup, không thiếu function/table, Swagger truy cập được trong Development.
- [ ] Trang `/` tải được, đủ 14 route AngularJS, CSS/JS/ảnh không 404; thao tác trên UI gọi đúng API cùng origin.
- [ ] 26 cặp method/route trong [hợp đồng API](03-api-and-data-contract.md) hiện diện; phân quyền 401/403, JSON camelCase và nhánh lỗi được kiểm tra.
- [ ] Đủ 8 bảng, index, 32 hàm SQL, seed 7 danh mục + 18 sản phẩm + 2 account; kiểm tra bằng truy vấn trực tiếp sau nạp.
- [ ] Luồng đăng ký/đăng nhập; tìm sản phẩm; giỏ; mua ngay/thanh toán giỏ; tra cứu đơn; hồ sơ; dashboard và quản trị hoạt động qua UI lẫn API.
- [ ] Có testcase blackbox và whitebox, runner, báo cáo kết quả **chạy mới**; các ca DB mutation chạy trên DB QA đã reset.
- [ ] Có 2 full collection, 10 collection module và 1 environment Postman import được; request có assertion, token và biến liên ca, không phụ thuộc bí mật ngoài cấu hình đã ghi.
- [ ] Newman chạy trên bản dựng mới và đối chiếu kết quả với testcase; ghi rõ số pass/fail và các known defect, không sao chép con số lịch sử.
- [ ] Tất cả script dùng đúng đường dẫn testcase (`reports/` hoặc bản sao root), đường dẫn `psql`, DB name và port hiện hành; không còn placeholder connection string khi bàn giao môi trường chạy.

Nếu triển khai trong repository khác, chuyển toàn bộ nội dung asset, seed, testcase và generator được dẫn trong [README](README.md); chỉ viết mã theo mô tả cấp cao mà bỏ các nguồn này sẽ thiếu hành vi và dữ liệu. Chỉ đánh dấu hoàn thành khi đã chạy smoke test và kiểm thử trên máy đích, hoặc ghi rõ hạng mục nào chưa thể xác minh cùng nguyên nhân cụ thể.
