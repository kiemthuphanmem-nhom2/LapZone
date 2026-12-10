# Báo cáo đánh giá bộ Test Case – LapZoneAPI

| Mục | Nội dung |
|---|---|
| Đối tượng | `TestCase.xlsx` (212 TC gốc, 5 module + sheet tổng hợp 06) |
| Phiên bản mã nguồn | `main` @ `81cb9ed` |
| Người review | Senior QA (Claude) – ngày 18/11/2026 |
| Phương pháp | **Vòng 1:** đọc toàn bộ Controller, Service, Repository, DTO, `sql/*.sql`, seed data và frontend; chạy thử API không có DB để kiểm chứng validation, routing và JWT. **Vòng 2:** **thực thi toàn bộ 237 TC** bằng script tự động trên API thật và PostgreSQL 18.6. |
| Môi trường chạy | API .NET 8 (bản build từ `main`, profile Development) tại `http://localhost:5999`, DB **riêng** `lapzone_qa_test` tạo từ `sql/full_setup_and_reset.sql`. DB `lapzone_db` của bạn **không bị đụng tới**. Mã nguồn dự án **không bị thay đổi**. |
| Bằng chứng | Cột I của từng TC trong Excel ghi `[Chạy thực tế 18/11/2026]` kèm HTTP status và body thực tế, sau đó là phần phân tích nguyên nhân trong code. Script và kết quả thô nằm ở thư mục [qa_tests/](qa_tests/). |

## 0. Kết quả thực thi (vòng 2, 18/11/2026)

| Module | Số TC | PASS | FAIL (Bug) | Chưa xác định |
|---|---|---|---|---|
| 01 Auth | 46 | 24 | 22 | 0 |
| 02 Sản phẩm | 46 | 34 | 11 | 1 |
| 03 Giỏ hàng & Thanh toán | 49 | 25 | 24 | 0 |
| 04 Hồ sơ & Đơn hàng | 42 | 27 | 11 | 4 |
| 05 Admin | 54 | 27 | 27 | 0 |
| **Tổng** | **237** | **137** | **95** | **5** |

**Đối chiếu với phân tích tĩnh ở vòng 1:** 231/232 TC có kết quả chạy thật trùng với trạng thái đã dự đoán. Có 2 điểm mới:

1. **TC_PROD_005 sai dữ liệu test.** Từ khóa `Dolby` chỉ nằm ở cột `audio` (12 sản phẩm), không nằm trong `more_info`. Vì vậy API trả 0 kết quả là đúng thiết kế. Đã đổi dữ liệu sang cụm *"Chi Tiết Cấu Hình"*, sau đó TC PASS.
2. **Lỗi mới TC_ADM_054 (mức Low).** `recentOrders` của `/api/admin/dashboard/stats` trả khóa chữ thường (`customername`, `totalamount`, `orderdate`) vì alias SQL không đặt trong dấu ngoặc kép. Frontend đang phải vá tạm ở `adminController.js:235`.

5 TC thiếu đặc tả yêu cầu vẫn giữ trạng thái **CHƯA XÁC ĐỊNH**: PROD_035, PROF_014, ORD_013, ORD_014, ORD_022. Kết quả chạy đã được ghi lại: ảnh phụ không được trả về; `/password` và `/cancel` trả 404; `/my` trả 400; `phone=null` được chấp nhận. Các TC này cần PO quyết định.

**Một số lỗi nghiêm trọng đã được chứng minh bằng chạy thật:**
- Đặt `buyNowQuantity=-3` tạo đơn **-73.770.000đ** và làm **tồn kho tăng** từ 19 lên 22 (CART_027).
- Mua 500 chiếc khi kho chỉ còn 3 vẫn tạo đơn **26,5 tỷ** (CART_029).
- Hai khách cùng thanh toán giỏ hàng làm **bán ra 4 chiếc** trong khi kho chỉ có 2 (CART_047).
- User A **xóa được giỏ hàng của Admin** qua `DELETE /api/cart/{id}` (CART_017) và qua checkout (CART_030, CART_046).
- Gọi `GET /api/orders/1` **không cần đăng nhập** vẫn lấy được họ tên, SĐT và địa chỉ của khách (ORD_011).
- Token ADMIN cũ **vẫn gọi được API quản trị** sau khi tài khoản đã bị hạ xuống USER (AUTH_043).
- Admin **tự xóa được chính tài khoản của mình** (ADM_045). Hủy đơn **không hoàn lại tồn kho** (ADM_033).

### 0.1 Đồng bộ Postman collection (vòng 3)

Toàn bộ `postman/*.json` đã được **sinh lại** bằng [qa_tests/build_postman.py](qa_tests/build_postman.py). Bản cũ chứa nhiều assert lệch với Excel, ví dụ TC_ADM_012 assert `409` dù kết quả thật là 400, và tên/mô tả vẫn dùng kết luận cũ.

- **Nguồn dữ liệu duy nhất.** Tên item (`TC_xxx - [Trạng thái] …`) và mô tả (điều kiện, dữ liệu, kết quả mong đợi, kết quả thực tế, ghi chú) đọc trực tiếp từ `TestCase.xlsx`. Request và assert lấy theo bộ chạy đã kiểm chứng. Sau này nếu sửa Excel, chỉ cần chạy lại `python -I qa_tests/build_postman.py`.
- **Quy ước assert.** `pm.test` kiểm tra đúng *Kết quả mong đợi*:
  - TC PASS: toàn bộ test xanh.
  - TC FAIL (Bug): có ít nhất 1 test đỏ, đó chính là bug đã ghi nhận.
  - TC CHƯA XÁC ĐỊNH: chỉ có test `INFO` ghi nhận hành vi hiện tại.
- **Cấu trúc.** 1 collection Full (237 TC) và 5 collection theo module. Mỗi collection có thư mục `00_SETUP_*` tự đăng nhập và tạo dữ liệu mồi (đơn hàng, user B), nên từng module chạy độc lập được. Biến động (`order_id`, `ci_*`, token…) được tạo trong lúc chạy, không còn ID cứng. File environment chỉ giữ `base_url` và tài khoản seed.
- **Kiểm chứng bằng Newman 6.2.1** (mỗi lần chạy đều trên DB vừa reset):

| Collection | TC | Khớp trạng thái Excel |
|---|---|---|
| Full_TestCases | 237 | **237/237** (406 request, 376 assert, 100 assert đỏ đều thuộc 95 TC FAIL) |
| 01_Auth_TaiKhoan | 46 | 46/46 |
| 02_SanPham_DanhMuc | 46 | 46/46 |
| 03_GioHang_ThanhToan | 49 | 49/49 |
| 04_HoSo_DonHang | 42 | 42/42 |
| 05_QuanTri_Admin | 54 | 54/54 |

- **Cách chạy lại:**
  1. Reset DB bằng `sql/full_setup_and_reset.sql`.
  2. Chạy collection bằng Postman Runner hoặc lệnh `newman run postman/LapZoneAPI_Full_TestCases.postman_collection.json -e postman/LapZoneAPI.postman_environment.json`.
  3. Đối chiếu kết quả với Excel bằng `python -I qa_tests/verify_newman.py <report.json>`.
- **Lưu ý:** phải reset DB trước *mỗi* lần chạy. TC_ADM_045 xóa chính tài khoản Admin (đây là bug), nên luôn được đặt cuối.

> Các mục 1–7 bên dưới là kết quả review nội dung ở vòng 1. Các kết luận "Phân tích mã nguồn" trong đó nay đều đã được xác nhận bằng chạy thật.

---

## 1. Nhận xét tổng quan

**Đánh giá chung: Khá tốt (≈ 7/10).** Bộ TC bao phủ đủ cả 5 module với nhiều loại kiểm thử (Positive, Negative, Boundary, Security). Phần lớn phân tích lỗi có căn cứ trong mã nguồn: IDOR ở giỏ hàng/đơn hàng, đặt hàng với số lượng âm, wildcard `%`/`_` trong ILIKE, phân trang `page=-1`, lỗi 500 do vượt độ dài cột. Các vấn đề chính:

1. **Sai thông điệp/cấu trúc response (≈ 30 TC).** Expected ghi những message mà code không trả về, ví dụ `'Đã thêm sản phẩm vào giỏ hàng!'` trong khi API trả `{success:true}`, hoặc tên trường `items/totalItems` trong khi API trả `products/totalElements`. Nếu chạy assertion tự động theo Expected thì các TC này sẽ fail giả.
2. **Kết luận sai về mã lỗi 500 (10 TC).** Bộ TC bỏ qua các khối `try/catch` trong `AdminCategoryController`, `AdminProductController`, `AdminUserController` và `CheckoutController`, nên ghi 500 trong khi thực tế là 400.
3. **Kết luận sai về giá trị `null` (2 TC).** Dự án bật `<Nullable>enable</Nullable>` nên ASP.NET Core tự gắn `[Required]` ngầm và chặn `null` với 400. Chuỗi rỗng `""` thì vẫn lọt qua; điều này đã được kiểm chứng bằng chạy thực tế, nên các TC chuỗi rỗng ban đầu là đúng.
4. **Đánh dấu tính năng không tồn tại là Bug (4 TC).** Đổi mật khẩu, lịch sử đơn, hủy đơn và ảnh phụ không có trong đặc tả lẫn frontend. Đây là thiếu hụt yêu cầu (gap) chứ không phải lỗi.
5. **Dữ liệu kiểm thử không thực thi được hoặc phụ thuộc ngầm.** Ví dụ: `"A"*300` không phải JSON hợp lệ; ID cứng `cartItemId: 1`; đơn hàng ID 1 chỉ tồn tại sau khi chạy TC_CART_019 vì seed không có đơn nào.
6. **Thiếu một số luồng nghiệp vụ quan trọng.** Bán vượt tồn kho qua giỏ hàng, quyền vẫn còn hiệu lực sau khi hạ role, cập nhật sản phẩm làm mất dữ liệu (xem mục 5).

### Thống kê trước / sau review

| Module | Trước (TC / PASS / FAIL) | Sau (TC / PASS / FAIL / Chưa XĐ) |
|---|---|---|
| 01 Auth | 40 / 19 / 21 | 46 / 24 / 22 / 0 |
| 02 Sản phẩm | 42 / 30 / 12 | 46 / 34 / 11 / 1 |
| 03 Giỏ hàng & Thanh toán | 44 / 22 / 22 | 49 / 25 / 24 / 0 |
| 04 Hồ sơ & Đơn hàng | 40 / 25 / 15 | 42 / 27 / 11 / 4 |
| 05 Admin | 46 / 19 / 27 | 53 / 27 / 26 / 0 |
| **Tổng** | **212 / 115 / 97** | **236 / 137 / 94 / 5** |

Trong số 212 TC gốc: **149 TC giữ nguyên**, **53 TC chỉ cần sửa nội dung** (trạng thái không đổi), **10 TC đổi trạng thái**. Bổ sung **24 TC mới**.

---

## 2. TC có kết luận sai (đã đổi trạng thái)

| Mã TC | Trước → Sau | Căn cứ |
|---|---|---|
| TC_AUTH_011 | FAIL → **PASS** | Gửi `null` thì nhận 400 ValidationProblemDetails (*"The Password field is required."*), request không tới `BCrypt.Verify`. **Đã chạy thực nghiệm.** |
| TC_ORD_008 | FAIL → **PASS** | `customerPhone: null` nhận 400 ở bước model validation, không tới `customerPhone.Trim()`. **Đã chạy thực nghiệm.** |
| TC_ADM_012 | FAIL → **PASS** | `AdminCategoryController.Delete` có `catch` nên trả 400 `'Không thể xóa! Danh mục đang chứa sản phẩm.'`, đúng với Expected. |
| TC_ADM_022 | FAIL → **PASS** | `AdminProductController.Delete` có `catch` nên trả 400 `'Không thể xóa sản phẩm.'`. |
| TC_ADM_044 | FAIL → **PASS** | `AdminUserController.Delete` có `catch` nên trả 400 `'Không thể xóa do người này đã có lịch sử mua hàng!'`. |
| TC_PROD_035 | FAIL → **CHƯA XÁC ĐỊNH** | Không có đặc tả yêu cầu trả ảnh phụ, frontend cũng không dùng `product_images`. |
| TC_PROF_014 | FAIL → **CHƯA XÁC ĐỊNH** | API đổi mật khẩu không có trong đặc tả/UI. Đây là gap yêu cầu (thực tế trả 404, đã chạy thử). |
| TC_ORD_013 | FAIL → **CHƯA XÁC ĐỊNH** | API lịch sử đơn hàng là gap yêu cầu. Thực tế trả 400 vì `my` khớp vào route `{id}` (đã chạy thử). |
| TC_ORD_014 | FAIL → **CHƯA XÁC ĐỊNH** | API hủy đơn phía khách là gap yêu cầu (404). |
| TC_ORD_022 | PASS → **CHƯA XÁC ĐỊNH** | Expected *"400 hoặc 200 tùy nghiệp vụ"* không kiểm chứng được. Ngoài ra đăng ký bắt buộc có phone nhưng cập nhật hồ sơ lại cho `phone=null`, hai quy tắc không nhất quán. Cần PO chốt. |

## 3. TC giữ trạng thái nhưng mô tả Actual sai

| Mã TC | Bộ TC ghi | Thực tế (căn cứ) | Kết luận |
|---|---|---|---|
| TC_PROD_027, TC_ADM_029, TC_ADM_038 (`size=0`) | 500 do serialize NaN | **200 OK** với `totalPages = -2147483648`. Biểu thức `(int)Math.Ceiling(0/0.0)` đã ép NaN về int trước khi serialize (đã chạy thử trên .NET 8) | Vẫn là Bug |
| TC_CART_034, 037, 044 (vượt độ dài) | 500 | **400** `{message:'Có lỗi xảy ra: 22001: value too long…'}` do `CheckoutController` có `catch(Exception)` | Bug: thiếu validate và **lộ lỗi DB ra client** |
| TC_ADM_007 (trùng tên danh mục) | 500 | **400** với message thô `23505: duplicate key…` | Bug: lộ lỗi DB |
| TC_ADM_010 (sửa danh mục không tồn tại) | 500 | **200** `{success:true, id:0}`: SQL trả NULL và Dapper `ExecuteScalarAsync<int>` trả `0` | Bug: báo thành công giả |
| TC_ADM_019 (categoryId không tồn tại) | 500 | **400** với message FK thô | Bug: lộ lỗi DB |
| TC_ADM_020 (sửa sản phẩm không tồn tại) | 500 | **400** với message FK thô | Bug (Expected 404) |
| TC_CART_041 | "400 hoặc 500" | **400** ValidationProblemDetails (đã chạy thực nghiệm) | PASS |

## 4. TC cần sửa nội dung (đã sửa trực tiếp trong file)

| Nhóm vấn đề | Mã TC | Đã sửa thành |
|---|---|---|
| Message đăng nhập sai | AUTH_004, 005, 006 | `'Sai tài khoản hoặc mật khẩu!'` (`AuthController.Login`) |
| Tên trường phân trang sản phẩm | PROD_002, 006, 008, 024, 025 | `products`, `currentPage`, `totalPages`, `totalElements` |
| 404 không có body message | PROD_037, ORD_010 | `NotFound()` trả ProblemDetails mặc định |
| Response `{success:true}` | CART_003, 011, 016; PROF_004; ORD_024; ADM_005, 013, 014, 023, 034, 039, 042, 046 | Bỏ các message không tồn tại trong code |
| Response checkout | CART_019 | `{orderId, total, paymentMethod}` (không có `message`) |
| Response Dashboard | ADM_001, ADM_002 | `{revenue}` và `{productCount, categoryCount, orderCount, userCount, revenue, recentOrders}` |
| Response đơn hàng Admin | ADM_024 | `{orders, currentPage, totalPages, totalElements}` |
| Dữ liệu không thực thi được | AUTH_030 | `"A"*300` được thay bằng mô tả kèm script `'A'.repeat(300)` |
| ID cứng / precondition mơ hồ | CART_011, 012, 013, 016 | Dùng biến `{{cart_item_id}}`, nêu rõ item thuộc sản phẩm nào |
| Phụ thuộc dữ liệu ngầm | AUTH_001, 003; ORD_001, 009; ADM_022, 044 | Ghi rõ "DB reset" hoặc "đơn được tạo bởi TC_CART_0xx" (seed **không có** đơn hàng) |
| Precondition sai dữ liệu seed | PROD_010 | Có 4 sản phẩm giá 22.990.000 (ID 1, 2, 10, 114), không chỉ 2 |
| Trùng lặp | AUTH_035 ≡ PROF_003 | Ghi chú đề xuất gộp (chưa xóa, để giữ cấu trúc) |
| Mã TC sai module | ORD_020 … ORD_024 (thực chất là test Hồ sơ) | Ghi chú đề xuất đổi sang `TC_PROF_0xx`. Chưa đổi mã vì Postman collection đang tham chiếu |

Các TC đã được xác minh đúng bằng mã nguồn và giữ nguyên gồm: IDOR giỏ hàng (CART_014, 017, 030), số lượng âm/0 (CART_006, 007, 026, 027), hết hàng (CART_008, 028, 029), FK 500 khi thêm vào giỏ (CART_009), so sánh email phân biệt hoa thường (AUTH_007, 018), wildcard (PROD_030, 031), sort sai (PROD_022), `page` vượt phạm vi (PROD_025), `page=-1` (PROD_026, ADM_028, 037), unique phone 500 (PROF_005), lộ PII đơn hàng (ORD_011, 012), admin tự hạ quyền/tự xóa (ADM_041, 045). Hash seed `Abc123@` đã được kiểm chứng khớp.

## 5. TC bổ sung (24 TC, ghi chú `[QA-REVIEW: Mới]`)

| Mã TC | Nội dung | KQ dự kiến theo code |
|---|---|---|
| AUTH_041 / 042 | JWT hết hạn / sai Issuer | PASS (401, đã chạy thử) |
| **AUTH_043** | Token cũ vẫn có quyền ADMIN sau khi bị hạ role (role chỉ lấy từ claim, không kiểm tra DB) | **FAIL**: quyền còn hiệu lực tới 120 phút |
| **AUTH_044** | Token của user đã bị xóa gọi `POST /api/cart/add` | **FAIL**: 500 do FK |
| AUTH_045 / 046 | Nội dung claim trong JWT; E2E đăng ký → đăng nhập | PASS |
| PROD_043 – 046 | Alias `query`, độ ưu tiên giữa `keyword`/`query`, `size=7` làm tròn số trang, `/api/categories` công khai | PASS |
| CART_045 | Cộng dồn số lượng vượt tồn kho | PASS (LEAST) |
| **CART_046** | `selectedCartItemIds` trộn ID của mình với ID của người khác | **FAIL**: xóa luôn giỏ của nạn nhân |
| **CART_047** | Hai user cùng thanh toán giỏ có sản phẩm stock=2 | **FAIL**: bán vượt tồn kho |
| CART_048 | Token hết hạn khi thanh toán giỏ | PASS (401, đã chạy thử) |
| CART_049 | Kiểm chứng dữ liệu đơn và tồn kho sau thanh toán | PASS |
| PROF_015 | `fullName: null` | PASS (400) |
| ORD_027 | Luồng tra cứu → xem chi tiết đơn | PASS |
| ADM_047 | Cập nhật trạng thái bằng trường `newStatus` (trường frontend dùng thật) | PASS |
| **ADM_048** | Cập nhật sản phẩm thiếu trường thì các trường khác bị ghi NULL | **FAIL**: mất dữ liệu |
| **ADM_049** | Gán role `'admin'` chữ thường thì user bị 403 | **FAIL** (403 đã chạy thử) |
| ADM_050 – 053 | Doanh thu sau khi đổi trạng thái, biên `endDate`, xóa sản phẩm/user khi có giỏ hàng | PASS |

## 6. Vùng chưa được kiểm thử / "Chưa xác định"

- **Giao diện (wwwroot, AngularJS):** bộ TC chỉ bao phủ API. Chưa có TC cho UI: interceptor 401, phân quyền menu admin, render XSS phía client. *Chưa xác định* frontend có escape dữ liệu hay không. Cần TC UI để biết các lỗi Stored XSS (AUTH_032, CART_038, PROF_011) có khai thác được thật không.
- **Không có transaction trong checkout** (`CheckoutService` tạo order rồi insert từng detail trên các connection riêng). Nếu một detail lỗi, đơn hàng sẽ bị thiếu dữ liệu. Rủi ro có căn cứ trong code nhưng khó tái hiện qua API: *Chưa xác định*.
- **Mua ngay với token hết hạn** được coi là khách vãng lai (`user_id = NULL`). Cần PO xác nhận đây có phải hành vi mong muốn.
- **Giá trong giỏ** lấy theo giá hiện tại của sản phẩm (không lưu giá lúc thêm). Cần PO xác nhận quy tắc.
- **Tìm đơn theo mã** dùng `CAST(id AS TEXT) ILIKE '%1%'` nên keyword `1` khớp cả đơn 10, 11, 21… Cần đặc tả để kết luận.
- **Rate limiting** (AUTH_013, ORD_019): đây là khuyến nghị bảo mật, không có trong đặc tả. Giữ FAIL nhưng nên ghi rõ là hạng mục NFR.

## 7. Hướng khắc phục đề xuất

**Cho bộ test case:**
1. Viết Expected theo **hợp đồng API thực tế** (status code + tên trường JSON), không giả định message.
2. Khai báo dữ liệu dùng chung một lần: thứ tự chạy, biến Postman (`{{orderId}}`, `{{cart_item_id}}`), bước reset DB bằng `sql/full_setup_and_reset.sql`.
3. Tách các TC "tính năng chưa có" sang danh sách **Gap yêu cầu**, không tính vào tỉ lệ bug.
4. Thêm cột "Cách xác minh" (Chạy thực tế / Phân tích mã nguồn) để người đọc biết độ tin cậy của từng kết luận.
5. Đồng bộ lại `postman/*.json` theo các Expected đã sửa (chưa thực hiện trong lần review này).

**Cho mã nguồn (chỉ là khuyến nghị, chưa sửa):** thêm DataAnnotations (`[Required]`, `[StringLength]`, `[Range]`, `[EmailAddress]`, `[Phone]`); thêm middleware xử lý exception toàn cục và không trả message của `PostgresException` ra client; lọc `user_id` trong các hàm `sp_update_cart_quantity`, `sp_remove_cart_item`, `sp_delete_cart_items`; kiểm tra tồn kho và dùng transaction trong checkout; validate `page >= 0` và `1 <= size <= 100`; lấy `total` bằng một truy vấn COUNT riêng; dùng `lower()` hoặc `citext` cho email; chuẩn hóa role và trạng thái đơn theo danh sách cho phép; kiểm tra quyền sở hữu ở `GET /api/orders/{id}`.

---

### Phụ lục – Bằng chứng chạy thực nghiệm (server chạy không DB, JWT ký bằng khóa trong `appsettings.json`)

```
AUTH_011  POST /api/auth/login      {null,null}             -> 400 errors.Password "required"
AUTH_009  POST /api/auth/login      {"",""}                 -> qua validation, tới DB (=> "" KHÔNG bị chặn)
ORD_008   POST /api/orders/lookup   customerPhone:null      -> 400 errors.CustomerPhone "required"
CART_041  POST /api/checkout/process customerName:null      -> 400 errors.CustomerName "required"
CART_031  POST /api/checkout/process customerName:""        -> qua validation, tới service
CART_023  POST /api/checkout/process selectedCartItemIds,no JWT -> 401 "Vui lòng đăng nhập..."
AUTH_038/ADM_003  USER token -> /api/admin/*                -> 403
AUTH_040  GET /api/auth/login                               -> 405
ORD_013   GET /api/orders/my                                -> 400 ("my" không phải int)
ORD_014 / PROF_014                                          -> 404
NEW  token hết hạn / sai issuer / sai khóa                  -> 401
NEW  token role="admin" (chữ thường) -> /api/admin/dashboard/stats -> 403
.NET 8: BCrypt.Verify("Abc123@", seed hash) = True ; (int)Math.Ceiling(0/0.0) = -2147483648
```
