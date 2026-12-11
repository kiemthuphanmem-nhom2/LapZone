# LapZone: đặc tả dựng phần mềm từ thư mục trống

Đây là **đầu vào duy nhất** cho AI agent. Không cần repository gốc, mã nguồn, testcase, collection hoặc ảnh có sẵn. Agent phải **tự tạo** tất cả từ tài liệu này.

## Kết quả phải giao

Website bán laptop LapZone chạy tại `http://localhost:5084/`: API ASP.NET Core 8, PostgreSQL, giao diện AngularJS, dữ liệu mẫu, tài khoản user/admin, kiểm thử blackbox và whitebox, 12 collection Postman (2 full + 10 module), một environment Postman, báo cáo chạy thực tế và hướng dẫn cài đặt. Không dùng dữ liệu hoặc kết quả lịch sử thay cho kết quả chạy trên bản mới.

## Thứ tự đọc

1. [01-architecture-and-setup.md](01-architecture-and-setup.md): kiến trúc, cây file, cấu hình, lệnh chạy.
2. [02-functional-specification.md](02-functional-specification.md): vai trò, màn hình, luồng và quy tắc nghiệp vụ.
3. [03-api-and-data-contract.md](03-api-and-data-contract.md): endpoint, JSON, database và thuật toán.
4. [04-testing-and-postman.md](04-testing-and-postman.md): testcase, runner, Postman và Newman.
5. [05-acceptance-checklist.md](05-acceptance-checklist.md): tiêu chí hoàn thành.

## Chỉ thị cho agent

- Triển khai toàn bộ dự án, không dừng ở scaffold hoặc pseudocode. Mỗi API xử lý dữ liệu thật; mỗi màn hình thao tác được.
- Tự tạo seed, ảnh sản phẩm hợp pháp (SVG tự vẽ được), testcase, script, collection, environment và báo cáo. Không đòi mã nguồn cũ.
- Khi đặc tả chưa chốt một chi tiết trình bày, chọn phương án nhất quán và ghi vào `docs/implementation-decisions.md` của dự án mới. Không bỏ chức năng.
- Chạy build, server, DB sạch, smoke test, blackbox, whitebox và Newman; sửa lỗi đến khi đạt checklist hoặc ghi chặn cụ thể do môi trường.
- Các khiếm khuyết của bản lịch sử được nêu trong tài liệu phải được **sửa** ở bản xây mới; testcase xác nhận quy tắc an toàn mới. Mục tiêu là cùng chức năng, không sao chép lỗi.
