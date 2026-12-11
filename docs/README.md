# Bộ hồ sơ tái tạo LapZone

Tài liệu này mô tả **hành vi của mã nguồn hiện tại**. Một AI agent có thể triển khai từ đầu theo thứ tự dưới đây; khi có khác biệt giữa mô tả khái quát và hợp đồng chi tiết, ưu tiên hợp đồng chi tiết, SQL và testcase được dẫn chiếu. Không tự ý sửa các hành vi bất thường đã được testcase ghi nhận nếu mục tiêu là tái tạo tương thích.

## Thứ tự thực hiện

1. Đọc [01-architecture-and-setup.md](01-architecture-and-setup.md), tạo cấu trúc dự án, cấu hình và database; khởi động API + giao diện.
2. Đọc [02-functional-specification.md](02-functional-specification.md) và [03-api-and-data-contract.md](03-api-and-data-contract.md); triển khai đủ màn hình, luồng và endpoint.
3. Đọc [04-testing-and-postman.md](04-testing-and-postman.md); tạo testcase, script chạy, collection blackbox/whitebox và environment.
4. Đối chiếu [05-acceptance-checklist.md](05-acceptance-checklist.md) trước khi bàn giao.

## Nguồn chuẩn trong repository

| Nội dung | Nguồn để đối chiếu chính xác |
|---|---|
| Backend | `Program.cs`, `Controllers/`, `Services/`, `Repositories/`, `Models/`, `Security/` |
| Lược đồ, stored functions, dữ liệu mẫu | `sql/schema.sql`, `sql/functions/*.sql`, `sql/postgres_seed_data.sql`; bản nạp một lần: `sql/full_setup_and_reset.sql` |
| Giao diện | `wwwroot/index.html`, `wwwroot/views/`, `wwwroot/js/`, `wwwroot/css/`, `wwwroot/assets/` |
| Blackbox | `qa_tests/run_all_testcases.py`, `qa_tests/build_postman.py`, `postman/blackbox/`, `reports/blackbox/` |
| Whitebox | `qa_tests/whitebox_specs.py`, `qa_tests/run_whitebox_tests.py`, `qa_tests/build_whitebox_excel.py`, `qa_tests/build_whitebox_postman.py`, `postman/whitebox/`, `reports/whitebox/` |

Các báo cáo là ảnh chụp kết quả tại thời điểm chạy; không lấy con số PASS hay coverage lịch sử làm chứng cứ cho bản dựng mới. Agent phải chạy lại và báo kết quả thực tế. Không coi `TestCase.xlsx` hoặc `TestCase_WhiteBox.xlsx` ở thư mục gốc là có sẵn: bản hiện tại đặt trong `reports/blackbox/` và `reports/whitebox/`, trong khi một số script vẫn đọc đường dẫn gốc. Khi tái tạo, đồng bộ đường dẫn script hoặc tạo bản sao tại gốc trước khi sinh artifact.
