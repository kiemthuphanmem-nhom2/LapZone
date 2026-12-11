# 05. Cổng nghiệm thu

Chỉ đánh dấu hoàn thành sau khi **tự chạy** trên bản dựng từ thư mục trống.

- [ ] Đủ cây file ở tài liệu 01; không có đường dẫn tới repository/mã nguồn cũ như một phụ thuộc.
- [ ] `dotnet restore`, `dotnet build` thành công; `dotnet run` lên `localhost:5084`; `/` và `/swagger` tải được.
- [ ] DB sạch nạp một lệnh, có 8 bảng, FK/index/check, 7 category, 18 product + detail/images, 2 user BCrypt; sequence đúng.
- [ ] 26 cặp method/route ở tài liệu 03 hoạt động với JSON camelCase, validation và status chính xác.
- [ ] Đủ 14 route SPA; hình/JS/CSS không 404; login, search/filter/sort/page, giỏ, checkout, lookup, profile và admin thực hiện được bằng UI.
- [ ] Kiểm tra transaction checkout và quyền sở hữu giỏ/đơn; không tạo order 0 đồng, không mua vượt stock, không lộ thông tin đơn qua ID.
- [ ] Có >=70 testcase blackbox và >=90 testcase whitebox, mã ID duy nhất, input/expected/DB assertion; runner chạy DB test cô lập và xuất kết quả thật.
- [ ] Có 12 collection Postman và environment; full/module collection import được, setup độc lập, assertion đúng và Newman chạy; số TC khớp CSV.
- [ ] Có coverage Cobertura và báo cáo line/branch với số đo thực tế; các nhánh Q01–Q15 được kiểm.
- [ ] README root có cài đặt, cấu hình, tạo DB, seed, chạy API/UI, chạy hai bộ test/Postman, tài khoản thử nghiệm, troubleshooting.
- [ ] Báo cáo cuối ghi commit, máy/phiên bản công cụ, lệnh, số pass/fail và giới hạn còn lại. Không tuyên bố "chạy ngay" nếu chưa chạy smoke test trên máy đích.
