# 04. Testcase, whitebox, Postman và báo cáo

Agent phải **tự viết** testcase, runner và collection từ đặc tả này. Tất cả test chạy trên DB test riêng vừa reset từ seed; sắp thứ tự setup trước ca phụ thuộc dữ liệu. Kết quả phải đo trên bản vừa tạo.

## Định dạng testcase

Tạo `qa_tests/testcases_blackbox.csv` và `testcases_whitebox.csv` UTF-8 với cột `id,module,feature,title,precondition,method,path,headers,body,expected_status,expected_json,expected_db,technique,branch,actual_status,actual_json,result,defect`. Tạo báo cáo Markdown ở `reports/blackbox/TestReport.md`, `reports/whitebox/TestReport.md` với môi trường, thời điểm, commit, số pass/fail, danh sách fail, cách tái hiện. Runner xuất JSON máy đọc được, exit code 1 khi fail. Với test DB side effect, truy vấn DB sau API; không chỉ kiểm HTTP 200. Với test auth, kiểm quyền và không rò hash/PII.

## Ma trận blackbox tối thiểu

Mỗi dòng là nhóm ca cần tách thành testcase riêng (mã `TC_<MODULE>_001...`), gồm happy path, lỗi và biên. Ít nhất 70 ca tổng cộng; mọi endpoint trong hợp đồng API có >=1 ca tích cực và >=1 ca quyền/validation nếu áp dụng.

| Module | Ca phải có |
|---|---|
| AUTH | login email user, phone user, admin; sai mật khẩu/email; email hoa/space được chuẩn hóa; thiếu field; register đúng; confirm sai; email trùng; phone trùng; password yếu; token hợp lệ/hết hạn/chữ ký sai; USER gọi admin 403; anonymous gọi protected 401; logout UI |
| PROD | list category 7 dòng; product ID có/không có; related tối đa 4, không lặp chính nó; search tên/mô tả; `keyword` ưu tiên `query`; từng filter category/min/max/cpu/gpu/ram/storage/screen; kết hợp filter; sort 3 kiểu; phân trang trang đầu/cuối/rỗng; size/page/range/sort sai; ảnh và UI chi tiết |
| CART | GET rỗng/tổng; add mới/add trùng/cap stock; sản phẩm không tồn tại, quantity 0; update tăng/giảm/xóa quantity 0; DELETE; USER B không được sửa/xóa item USER A; anonymous 401; header cart count khớp |
| CHECKOUT | mua ngay guest/user, quantity mặc định; checkout 1/n item trong giỏ; COD/BANK status; tổng/giá snapshot/stock/cart side effect; thiếu sản phẩm; selected IDs rỗng/lạ/của user khác; anonymous checkout giỏ; quantity vượt stock; payment lạ; khách thiếu tên/phone/address; rollback khi lỗi; guest xem đơn qua lookup token |
| ORDER | lookup đúng/sai order ID/sai phone/phone trim; GET order owner/admin/vé hợp lệ; anonymous chỉ ID bị chặn; vé hết hạn/sai order bị chặn; details đúng line total; profile GET/PUT, dữ liệu null/invalid, JWT user khác, không có password |
| ADMIN | dashboard số lượng/doanh thu tháng và all-time; category create/update/duplicate/delete có và không FK; product create/update detail/delete có và không FK; orders filter keyword/status/date, page rỗng; status hợp lệ/sai chuỗi; user search/role/delete, cấm tự xóa/tự hạ role, cấm xóa người có đơn; USER 403 trên mọi nhóm admin |

## Ma trận whitebox tối thiểu

Tạo mã `WB_<MODULE>_001...`, ít nhất 90 ca. Mỗi ca ghi rõ file/hàm/điều kiện hoặc đường đi, technique, input, expected, cách xác nhận DB. 15 nhóm câu hỏi Q01–Q15:

| Q | Mục tiêu nhánh/đường đi |
|---|---|
| Q01 | login user có/không, password đúng/sai, email/phone |
| Q02 | register confirm đúng/sai, trùng/không trùng, BCrypt |
| Q03 | JWT hợp lệ/sai chữ ký/hết hạn, role USER/ADMIN, lookup token khác auth token |
| Q04 | category list; product có/không, related 0/1/n |
| Q05 | từng nhánh `keyword`/`query` và filter NULL/có giá trị; AND kết hợp |
| Q06 | 3 sort, page đầu/ngoài phạm vi, size biên, COUNT tổng đúng |
| Q07 | cart add mới/trùng/cap stock, update >0/=0, remove, ownership đúng/sai |
| Q08 | checkout cart 1/n, ID rỗng/sai, user không đăng nhập, rollback |
| Q09 | mua ngay product đúng/sai, quantity mặc định/0/vượt stock, COD/BANK, stock floor |
| Q10 | profile có/không user, update hợp lệ/trùng phone/null, không lộ hash |
| Q11 | lookup hai vế điều kiện sai/đúng; owner/admin/guest token; order có/không details |
| Q12 | doanh thu 0/>0, tháng hiện tại và tháng khác, dashboard 5 đơn mới |
| Q13 | category insert/update/duplicate/FK delete |
| Q14 | product insert/update/upsert detail/delete/FK, rollback |
| Q15 | orders filter có/không/endDate cuối ngày/status transition; users search có/không/role/delete FK/self-protection |

Đo line/branch coverage C# bằng `dotnet-coverage` hoặc Coverlet, xuất Cobertura XML, ghi tử số/mẫu số và phần chưa phủ. SQL branches kiểm bằng các ca API + truy vấn DB; không suy từ C# coverage. Mục tiêu line >=85%, branch >=75% đối với backend tự viết; các nhánh nghiệp vụ quan trọng ở bảng trên phải được kiểm trực tiếp. Không làm test chỉ lặp lại code mà không có oracle độc lập.

## Postman phải tự sinh

Tạo `postman/LapZone.postman_environment.json` theo Postman schema: `base_url=http://localhost:5084`, `user_email=taobattu@gmail.com`, `user_phone=0900000001`, `user_password=Abc123@`, `admin_email=Admin@gmail.com`, `admin_password=Abc123@`; biến runtime `user_token`, `admin_token`, `product_id`, `cart_item_id`, `order_id`, `lookup_token`. Không ghi JWT cố định vào file. Hai collection full `blackbox/LapZone_BlackBox_Full.postman_collection.json`, `whitebox/LapZone_WhiteBox_Full.postman_collection.json`; mỗi bộ thêm 5 collection module theo AUTH, PROD, CART_CHECKOUT, PROFILE_ORDER, ADMIN (tổng 12). Full collection gồm setup login/capture token/ID và ca theo thứ tự. Module collection cũng phải chạy độc lập sau reset/setup nội bộ.

Mỗi request: tên bắt đầu bằng TC ID; đúng method/path/query/body, description có tiền điều kiện và expected; `pm.test` kiểm HTTP status, JSON schema/field/value, side effect qua request xác minh sau đó; pre-request tạo dữ liệu động, không phụ thuộc ID ngẫu nhiên. Dùng collection/environment variables, không hardcode port/token. Ví dụ:

```javascript
pm.test('HTTP 200', () => pm.response.to.have.status(200));
const body = pm.response.json();
pm.test('Có token và role USER', () => {
  pm.expect(body.token).to.be.a('string').and.not.empty;
  pm.expect(body.role).to.eql('USER');
});
pm.collectionVariables.set('user_token', body.token);
```

Trước mỗi bộ: reset DB test, start API với connection string DB đó, chỉnh environment `base_url`, chạy `newman run <full_collection> -e postman/LapZone.postman_environment.json --reporters cli,json --reporter-json-export reports/<suite>/newman.json`. Generator Python phải tạo JSON hợp lệ, import vào Postman không lỗi, số request TC khớp CSV, mỗi TC có ít nhất một assertion, không chỉ folder hoặc request trống. Script đối chiếu Newman JSON với CSV và báo thiếu/trùng/không chạy/FAIL. Sau Newman, ghi report từ kết quả thật.
