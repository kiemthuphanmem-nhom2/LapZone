# Kiểm thử, testcase và Postman

## Nguồn testcase và phạm vi

Blackbox: `reports/blackbox/TestPlan.docx`, `TestCase.xlsx`, `TestReport.docx`, `QA_Review_Report.md`; bộ thực thi `qa_tests/run_all_testcases.py`; generator `qa_tests/build_postman.py`. Whitebox: `reports/whitebox/whitebox_testing_plan.md`, `TestCase_WhiteBox.xlsx`, `WhiteBox_TestReport.md`; danh mục ca `qa_tests/whitebox_specs.py` (92 TC, Q01–Q15), runner `run_whitebox_tests.py`, generator Excel/Postman. Cả hai bộ bao phủ 5 module: xác thực; sản phẩm/danh mục; giỏ/thanh toán; hồ sơ/đơn; admin. Testcase phải có ID, tiền điều kiện, input, hành động, expected HTTP/body/DB side effect, actual, trạng thái và liên kết chức năng/nhánh. Giữ mã TC để so sánh với báo cáo.

## Cô lập và trình tự chạy

1. Tạo DB QA riêng (`lapzone_qa_test` cho blackbox, `lapzone_wb_test` cho whitebox), cấu hình API tương ứng và nạp `sql/full_setup_and_reset.sql` ngay trước **mỗi** lượt chạy. Script reset mẫu `qa_tests/reset_test_db.sh` hiện gắn cứng đường dẫn PostgreSQL 18 Windows, user postgres và DB blackbox; chỉnh theo máy, kiểm tra target trước khi xóa schema.
2. Start API blackbox tại `http://localhost:5999` vì `run_all_testcases.py` gắn cứng URL và `psql.exe`; runner nhận đường dẫn JSON output: `python qa_tests/run_all_testcases.py qa_tests/results-local.json`. Muốn chạy cổng khác, sửa hằng `B` hoặc nâng script thành tham số. Chạy tuần tự vì nhiều ca tạo/sửa dữ liệu.
3. Reset DB whitebox riêng; start API với connection string của DB đó tại `http://localhost:5094`; `python qa_tests/run_whitebox_tests.py http://localhost:5094`. Kết quả ghi `qa_tests/whitebox_results.json`. `python qa_tests/build_whitebox_excel.py` tạo `TestCase_WhiteBox.xlsx` tại gốc từ specs và kết quả. Coverage nếu cần dùng `dotnet-coverage` tạo Cobertura, file `qa_tests/whitebox_coverage.cobertura.xml`; báo cáo lịch sử không thay thế phép đo mới.
4. Blackbox generator đọc **`TestCase.xlsx` tại gốc**, nhưng bản phân phối đang ở `reports/blackbox/TestCase.xlsx`. Copy file về gốc hoặc sửa biến `XLSX` trong `qa_tests/build_postman.py`, rồi chạy `python qa_tests/build_postman.py`. `qa_tests/verify_newman.py` cũng đọc file gốc. Whitebox generator cần `TestCase_WhiteBox.xlsx` tại gốc: `python qa_tests/build_whitebox_postman.py`.
5. Import environment `postman/LapZoneAPI.postman_environment.json` và collection full của từng bộ hoặc 5 collection module tương ứng. Chạy full **theo thứ tự**, sau reset DB riêng, không chạy blackbox và whitebox đồng thời trên cùng DB. Environment/collection mặc định `base_url=http://localhost:5084`; sửa thành port API QA đang chạy. Credential seed trong environment: user `taobattu@gmail.com`/`Abc123@`, admin `Admin@gmail.com`/`Abc123@`.

## Artifact Postman cần tạo

`postman/blackbox/LapZoneAPI_Full_TestCases.postman_collection.json` và 5 collection `01_Auth_TaiKhoan`, `02_SanPham_DanhMuc`, `03_GioHang_ThanhToan`, `04_HoSo_DonHang`, `05_QuanTri_Admin`. Whitebox: `LapZoneAPI_WhiteBox_Full.postman_collection.json` và 5 collection `01_WB_Auth_TaiKhoan` đến `05_WB_QuanTri_Admin`. Tạo environment JSON có `base_url`, `user_email`, `user_phone`, `user_password`, `admin_email`, `admin_password`, `enabled=true`. Mỗi request lưu TC ID ở đầu tên, method/path/body/header, mô tả tiền điều kiện và expected, script Postman `pm.test` kiểm HTTP/body và capture biến ID/token cho ca sau. Collection full phải có setup và thứ tự phụ thuộc phù hợp; không chỉ tạo request rỗng.

Ví dụ chạy: `newman run postman/blackbox/LapZoneAPI_Full_TestCases.postman_collection.json -e postman/LapZoneAPI.postman_environment.json --reporters cli,json --reporter-json-export newman-blackbox.json`. Sau đó `python qa_tests/verify_newman.py newman-blackbox.json` nếu đã đặt `TestCase.xlsx` ở gốc. Lặp tương tự cho whitebox trên DB mới reset; không dùng kết quả historical để khẳng định bản mới PASS.

## Rủi ro đã biết và phép kiểm tra cần giữ

Whitebox báo cáo các nhánh thực tế như cart item IDOR, checkout không transaction và đơn 0 đồng, mua vượt tồn kho, GET order công khai, JWT role cũ vẫn có hiệu lực, status không giới hạn. Đây là **baseline hiện tại**, không phải yêu cầu chất lượng mong muốn cho sản phẩm mới. Nếu agent chủ động sửa lỗi, cập nhật spec, expected testcase, collection và báo cáo thành một phiên bản khác; không gọi bản đã sửa là tái tạo hành vi y hệt.
