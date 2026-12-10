# Kế Hoạch Kiểm Thử Hộp Trắng (White-Box Testing) — Dự Án LapZone API

## Mục Tiêu (Goal Description)

Xây dựng và thực thi trọn vẹn quy trình **Kiểm thử Hộp trắng (White-Box Testing)** cho hệ thống **LapZone API (.NET 8 + PostgreSQL)** theo đúng chuẩn quy trình kiểm thử hộp đen đã triển khai trước đó trong dự án (`TestCase.xlsx` $\rightarrow$ `qa_tests/build_postman.py` $\rightarrow$ `postman/*.json` $\rightarrow$ chạy thật trên API/PostgreSQL $\rightarrow$ báo cáo kết quả).

Mục tiêu cụ thể:
1. **Phân tích cấu trúc mã nguồn (White-Box Design):** Vẽ Đồ thị luồng điều khiển (CFG), tính Độ phức tạp Cyclomatic $V(G)$, xác định đầy đủ tập đường cơ sở (*Basis Paths*), nhánh (*Branches*), điều kiện (*Conditions*), vòng lặp (*Loops*) và luồng dữ liệu (*Data-Flow*) cho toàn bộ **12 Controllers, 7 Services, 5 Repositories, `JwtTokenService`** và **5 file PL/pgSQL Stored Procedures**.
2. **Thiết kế bộ Test Case Hộp trắng (`TestCase_WhiteBox.xlsx`):** Tổ chức thành 5 Module + Sheet Tổng quan độ phủ (Coverage Matrix) + Sheet Tổng hợp, mỗi test case gắn chặt với dòng code, nhánh `if/else/try/catch/CASE WHEN` cụ thể.
3. **Tự động hóa và chạy thật trên Postman:** Sinh bộ Collection Postman Hộp trắng (`Zero-Config`, tự động setup dữ liệu & token) để chạy trực tiếp bằng **Postman Collection Runner**, đối chiếu kết quả thực tế và tính tỷ lệ độ phủ (**Statement Coverage**, **Branch Coverage**, **Path Coverage**).

---

## Các Quyết Định Đã Chốt Với Người Dùng

> [!NOTE]
> Kế hoạch này đã được cập nhật theo đúng 4 lựa chọn đã thống nhất:
> 1. **Phạm vi công cụ (Phương án B):** Chạy toàn bộ bộ test hộp trắng thật qua **Postman Collection Runner** (và script đối chiếu tự động) trên API .NET 8 + PostgreSQL **kèm đo Code Coverage thực tế** từ runtime .NET 8 bằng công cụ chính thức `dotnet-coverage` (xuất Cobertura XML đo chính xác % Line Coverage & Branch Coverage của từng file C# mà không cần sửa mã nguồn dự án).
> 2. **Quy ước Assertion (Lựa chọn 1):** Các `pm.test` kiểm chứng đúng **hành vi thực tế của nhánh code đang chạy** để toàn bộ bộ test hộp trắng **PASS 100%**, chứng minh đã kích hoạt và đi qua đầy đủ các nhánh/đường cơ sở. Mọi lỗi cấu trúc/thiếu kiểm soát (ví dụ: IDOR, nuốt lỗi `catch`, thiếu validate) được ghi nhận tách bạch tại cột **Ghi chú / Khiếm khuyết cấu trúc**.
> 3. **Tài liệu đầu ra:** Không tạo file HTML thuyết trình. Tập trung vào `TestCase_WhiteBox.xlsx`, bộ `postman/LapZoneAPI_WhiteBox_*.json`, script `qa_tests/*whitebox*.py` và báo cáo `WhiteBox_TestReport.md` kèm số liệu Code Coverage thực tế.
> 4. **Cấu trúc tổ chức theo Câu hỏi hệ thống (`Q01`–`Q15`):** Bổ sung cột **Câu hỏi hệ thống** vào `TestCase_WhiteBox.xlsx` và sắp xếp các Test Case theo từng nhóm câu hỏi (kết hợp câu hỏi nghiệp vụ trực quan với nhánh code hộp trắng tương ứng).

---

## Cấu Trúc Nhóm Câu Hỏi Hệ Thống (`Q01` – `Q15`)

Mỗi nhóm câu hỏi gom toàn bộ các nhánh điều khiển liên quan lại với nhau, giúp người đọc/giảng viên dễ theo dõi luồng suy nghĩ mà vẫn giữ trọn bản chất hộp trắng:

| Module | Mã câu hỏi | Câu hỏi hệ thống cần trả lời | Các nhánh hộp trắng được kích hoạt |
| :--- | :---: | :--- | :--- |
| **01. Auth** | **Q01** | Ai là người đăng nhập hệ thống và luồng xác thực rẽ nhánh ra sao? | `AuthService.LoginAsync` (`user == null`, `!BCrypt.Verify`, happy path USER/ADMIN), `sp_get_user_by_email_or_phone` (khớp Email vs khớp Phone), `AuthController.Login` (`result == null`) |
| **01. Auth** | **Q02** | Hệ thống xử lý đăng ký tài khoản mới và bắt ngoại lệ như thế nào? | `AuthService.RegisterAsync` (`Password != ConfirmPassword`, `exists == true` theo Email/Phone, tạo mới), `AuthController.Register` (2 nhánh `catch`) |
| **01. Auth** | **Q03** | Cơ chế cấp phát và kiểm soát quyền truy cập JWT (`AdminOnly` / `[Authorize]`) hoạt động qua những nhánh nào? | `JwtTokenService.GenerateToken` (claims `Sub`, `NameIdentifier`, `Role`), JWT Middleware (không token, token sai chữ ký, token hết hạn, sai Issuer, `USER` gọi Admin 403, `ADMIN` gọi Admin 200) |
| **02. Sản phẩm** | **Q04** | Hệ thống lấy danh sách danh mục và chi tiết sản phẩm theo những nhánh nào? | `CategoryController.GetAll`, `ProductService.GetDetailAsync` (`product == null` vs có `relatedProducts`), `ProductController.GetDetail` (`NotFound` vs `Ok`) |
| **02. Sản phẩm** | **Q05** | Hệ thống tìm kiếm sản phẩm ưu tiên tham số `keyword` hay `query` và lọc điều kiện `WHERE` ra sao? | `ProductController.Search` (`!IsNullOrEmpty(keyword) ? keyword : query`), `sp_search_products` (9 nhánh lọc: `keyword`, `categoryId`, `minPrice`, `maxPrice`, `cpu`, `gpu`, `ram`, `storage`, `screen`) |
| **02. Sản phẩm** | **Q06** | Hệ thống sắp xếp và tính toán phân trang sản phẩm rẽ nhánh như thế nào? | `sp_search_products` (`CASE WHEN price_asc / price_desc / newest / fallback`), `ProductRepository.SearchAsync` (`rows.Count > 0 ? total : 0`), `Math.Ceiling` |
| **03. Giỏ & TT** | **Q07** | Khi người dùng xem, thêm, cập nhật hoặc xóa giỏ hàng, hàm PL/pgSQL rẽ nhánh như thế nào? | `CartController` (4 endpoint), `sp_add_to_cart` (`existing_id IS NOT NULL` UPDATE+`LEAST` vs INSERT+`LEAST`), `sp_update_cart_quantity` (`<= 0` DELETE vs UPDATE+`LEAST`), `sp_remove_cart_item` |
| **03. Giỏ & TT** | **Q08** | Quá trình thanh toán xử lý đơn từ Giỏ hàng (`selectedCartItemIds`) qua các đường cơ sở nào? | `CheckoutController.Process` (`IsAuthenticated`), `CheckoutService.ProcessAsync` (`SelectedCartItemIds > 0`, `userId == null` 401, vòng lặp `foreach` 0 / 1 / N sản phẩm, `DeleteCartItemsAsync`) |
| **03. Giỏ & TT** | **Q09** | Quá trình thanh toán Mua ngay (`buyNowProductId`) và cập nhật tồn kho rẽ nhánh ra sao? | `CheckoutService.ProcessAsync` (`BuyNowProductId != null`, `product == null` 400, `BuyNowQuantity ?? 1` khi `null`/có giá trị, cả 2 đều trống 400, `catch(Exception)`), `sp_create_order` (`COD` vs `ELSE`), `sp_insert_order_detail` (`GREATEST(stock - qty, 0)`) |
| **04. Hồ sơ & Đơn** | **Q10** | Người dùng xem và cập nhật hồ sơ cá nhân đi qua những nhánh xử lý nào? | `UserController.GetProfile` (`user == null` 404 vs `Ok`), `UserController.UpdateProfile` (`sp_update_profile`) |
| **04. Hồ sơ & Đơn** | **Q11** | Khách hàng tra cứu và xem chi tiết đơn hàng đi qua những nhánh điều kiện nào? | `OrderService.LookupAsync` (`order == null` vs `CustomerPhone != Trim()` short-circuit `\|\|` vs khớp), `OrderController.Lookup` (`try/catch`), `OrderService.GetDetailAsync` (`order == null` vs load `Details`) |
| **05. Admin** | **Q12** | Admin xem doanh thu tháng và thống kê Dashboard thực thi nhánh SQL nào? | `AdminDashboardController.GetMonthlyRevenue` (`sp_current_month_revenue` khi 0 đơn `COALESCE` vs có đơn `'HOÀN THÀNH'`/`'ĐÃ THANH TOÁN'`), `GetStats` |
| **05. Admin** | **Q13** | Admin quản lý Danh mục (tạo mới, cập nhật, xóa) rẽ nhánh `if/else` và `try/catch` như thế nào? | `sp_save_category` (`p_id IS NULL` INSERT vs UPDATE), `AdminCategoryController.Save` (`try/catch` trùng tên), `Delete` (`try/catch` FK) |
| **05. Admin** | **Q14** | Admin quản lý Sản phẩm (tạo mới, cập nhật, xóa) rẽ nhánh và xử lý `product_details` ra sao? | `AdminProductController.Save` (`dto.Id == null` Create vs Update + `catch` FK), `sp_upsert_product_detail` (`ON CONFLICT DO UPDATE`), `Delete` (`try/catch` FK) |
| **05. Admin** | **Q15** | Admin lọc đơn hàng, cập nhật trạng thái đơn và quản lý người dùng đi qua những nhánh nào? | `AdminOrderController.Search` (`endDate.HasValue`, `sp_search_orders_paged` 4 nhánh lọc + `rows.Count == 0`), `UpdateStatus` (`!IsNullOrEmpty(NewStatus)` vs `Status`), `AdminUserController.Search/UpdateRole/Delete` (`try/catch` FK) |

---

## Tổng Quan Quy Trình 5 Giai Đoạn (Tương Đồng Quy Trình Hộp Đen)

```mermaid
flowchart LR
    G1["Giai đoạn 1\nPhân tích mã nguồn\nCFG, V(G), Branches"] --> G2["Giai đoạn 2\nThiết kế Test Case\nTestCase_WhiteBox.xlsx"]
    G2 --> G3["Giai đoạn 3\nSinh Postman Collection\nbuild_whitebox_postman.py"]
    G3 --> G4["Giai đoạn 4\nChạy thật trên Postman\nAPI .NET 8 + PostgreSQL"]
    G4 --> G5["Giai đoạn 5\nĐo độ phủ & Báo cáo\nWhiteBox_TestReport.md"]
```

---

## Giai Đoạn 1: Phân Tích Cấu Trúc Mã Nguồn & Độ Phức Tạp $V(G)$

Dưới đây là kết quả phân tích tĩnh toàn bộ các điểm quyết định (*Decision Points*) trong mã nguồn hiện tại của dự án LapZone:

### 1.1. Bảng Tổng Hợp Đối Tượng Kiểm Thử Hộp Trắng (5 Module)

| Module | File C# mục tiêu | Hàm PL/pgSQL mục tiêu | Các nhánh điều khiển chính (Decisions) | $V(G)$ tổng | Số TC dự kiến |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **01. Auth & JWT** | `AuthController.cs`<br>`AuthService.cs`<br>`JwtTokenService.cs` | `sp_get_user_by_email_or_phone`<br>`sp_check_user_exists`<br>`sp_register_user` | `Password != ConfirmPassword`; `exists == true`; `catch(ArgumentException)`; `catch(InvalidOperationException)`; `user == null`; `!BCrypt.Verify`; `result == null`; `WHERE email = p OR phone = p`; JWT claims & policy `AdminOnly` | 12 | **16 TCs** |
| **02. Sản phẩm & Danh mục** | `ProductController.cs`<br>`CategoryController.cs`<br>`ProductService.cs`<br>`ProductRepository.cs` | `sp_get_product_by_id`<br>`sp_get_related_products`<br>`sp_search_products`<br>`sp_get_categories` | `product == null`; `!IsNullOrEmpty(keyword) ? keyword : query`; `rows.Count > 0 ? total_count : 0`; 9 nhánh lọc `WHERE (p IS NULL OR ...)` trong `sp_search_products`; 3 nhánh `ORDER BY CASE WHEN` (`price_asc`, `price_desc`, `newest`/default); `Math.Ceiling` | 18 | **20 TCs** |
| **03. Giỏ hàng & Thanh toán** | `CartController.cs`<br>`CheckoutController.cs`<br>`CartService.cs`<br>`CheckoutService.cs` | `sp_get_cart_items`<br>`sp_add_to_cart`<br>`sp_update_cart_quantity`<br>`sp_remove_cart_item`<br>`sp_create_order`<br>`sp_insert_order_detail`<br>`sp_delete_cart_items` | `sp_add_to_cart`: `IF existing_id IS NOT NULL` (UPDATE + `LEAST`) vs `ELSE` (INSERT + `LEAST`); `sp_update_cart_quantity`: `IF p_quantity IS NULL OR <= 0` (DELETE) vs UPDATE; `CheckoutController`: `IsAuthenticated == true`, 3 nhánh `catch`; `CheckoutService.ProcessAsync`: `SelectedCartItemIds > 0`, `userId == null`, `BuyNowProductId != null`, `product == null`, `BuyNowQuantity ?? 1`, vòng lặp `foreach (0, 1, N items)`, `sp_create_order` (`COD` vs `ELSE`), `GREATEST(stock - qty, 0)` | 20 | **22 TCs** |
| **04. Hồ sơ & Đơn hàng** | `UserController.cs`<br>`OrderController.cs`<br>`UserService.cs`<br>`OrderService.cs` | `sp_get_user_by_id`<br>`sp_update_profile`<br>`sp_get_order_by_id`<br>`sp_get_order_details` | `UserController.GetProfile`: `user == null` (404) vs `Ok`; `OrderController.Lookup`: `try` vs `catch(KeyNotFoundException)`; `OrderService.LookupAsync`: `order == null` vs `CustomerPhone != Trim()` (Short-circuit `\|\|`) vs match; `OrderService.GetDetailAsync`: `order == null` vs load `Details` | 10 | **12 TCs** |
| **05. Quản trị Admin** | `AdminDashboardController.cs`<br>`AdminCategoryController.cs`<br>`AdminProductController.cs`<br>`AdminOrderController.cs`<br>`AdminUserController.cs` | `sp_save_category`<br>`sp_delete_category`<br>`sp_insert_product`<br>`sp_update_product`<br>`sp_upsert_product_detail`<br>`sp_search_orders_paged`<br>`sp_search_users_paged`<br>`sp_current_month_revenue`<br>`sp_delete_user` | `sp_save_category`: `p_id IS NULL` vs `ELSE`; `AdminCategoryController`: 2 khối `try/catch`; `AdminProductController.Save`: `dto.Id == null` (Create) vs `ELSE` (Update) + `catch`; `sp_upsert_product_detail`: `ON CONFLICT DO UPDATE`; `AdminOrderController.Search`: `endDate.HasValue`; `UpdateStatus`: `!IsNullOrEmpty(NewStatus) ? NewStatus : (Status ?? "")`; `sp_search_orders_paged` (4 filter `WHERE` + `rows.Count > 0`); `sp_search_users_paged`; `AdminUserController.Delete`: `try/catch`; `sp_current_month_revenue`: `COALESCE` khi 0 đơn vs có đơn `'ĐÃ THANH TOÁN'`/`'HOÀN THÀNH'` | 20 | **22 TCs** |
| **Tổng cộng** | **12 Controllers + 7 Services + 5 Repos + 1 Security** | **22 Stored Procedures** | **Phủ 100% Statement, Branch, Condition & Basis Paths** | **80** | **~92 TCs** |

### 1.2. Minh Họa Đồ Thị Luồng Điều Khiển (CFG) — `CheckoutService.ProcessAsync`

Đây là hàm phức tạp nhất hệ thống ($V(G) = 7$), cần thiết kế tối thiểu 7 đường cơ sở độc lập (*Basis Paths*):

```mermaid
flowchart TD
    N1["1. Start ProcessAsync(dto, userId)\nitems = new()"] --> D1{"2. SelectedCartItemIds\nCount > 0 ?"}
    D1 -- True --> D2{"3. userId == null ?"}
    D2 -- True --> E1["4. Throw UnauthorizedAccessException\n(HTTP 401)"]
    D2 -- False --> N5["5. GetItemsAsync(userId)\nFilter by SelectedCartItemIds"]
    D1 -- False --> D3{"6. BuyNowProductId != null ?"}
    D3 -- True --> N7["7. GetByIdAsync(BuyNowProductId)"]
    N7 --> D4{"8. product == null ?"}
    D4 -- True --> E2["9. Throw ArgumentException\n'Sản phẩm không tồn tại' (HTTP 400)"]
    D4 -- False --> N10["10. items.Add(id, BuyNowQuantity ?? 1, price)"]
    D3 -- False --> E3["11. Throw ArgumentException\n'Không có sản phẩm...' (HTTP 400)"]
    N5 --> N12["12. total = Sum(price * qty)\nCreateOrderAsync (COD vs BANK)"]
    N10 --> N12
    N12 --> L1{"13. foreach item in items\n(0 / 1 / N vòng lặp)"}
    L1 -- Next item --> N14["14. InsertOrderDetailAsync\nstock = GREATEST(stock - qty, 0)"]
    N14 --> L1
    L1 -- Done --> D5{"15. SelectedCartItemIds\nCount > 0 ?"}
    D5 -- True --> N16["16. DeleteCartItemsAsync(ids)"]
    D5 -- False --> N17["17. Return (orderId, total, paymentMethod)\n(HTTP 200)"]
    N16 --> N17
```

**Tập 7 đường cơ sở (Basis Paths) cần kiểm thử cho `CheckoutService.ProcessAsync`:**
- **Path 1 (`WB_CART_010`):** `1 → 2(T) → 3(T) → 4` (Thanh toán giỏ hàng khi chưa đăng nhập $\rightarrow$ `UnauthorizedAccessException` / 401).
- **Path 2 (`WB_CART_011`):** `1 → 2(T) → 3(F) → 5 → 12 → 13(0 vòng) → 15(T) → 16 → 17` (`SelectedCartItemIds` có ID nhưng không khớp item nào trong giỏ của user $\rightarrow$ vòng lặp `foreach` chạy 0 lần, `total = 0` — phát hiện nhánh logic rỗng).
- **Path 3 (`WB_CART_012`):** `1 → 2(T) → 3(F) → 5 → 12 → 13(1 vòng) → 14 → 15(T) → 16 → 17` (Thanh toán 1 sản phẩm từ giỏ hàng, `paymentMethod = COD`).
- **Path 4 (`WB_CART_013`):** `1 → 2(T) → 3(F) → 5 → 12 → 13(N vòng) → 14 → 15(T) → 16 → 17` (Thanh toán nhiều sản phẩm cùng lúc từ giỏ hàng, `paymentMethod = BANK` $\rightarrow$ phủ vòng lặp $N \ge 2$ và nhánh `ELSE` của `sp_create_order`).
- **Path 5 (`WB_CART_014`):** `1 → 2(F) → 6(T) → 7 → 8(T) → 9` (`BuyNowProductId` không tồn tại $\rightarrow$ `ArgumentException` / 400).
- **Path 6 (`WB_CART_015` / `016`):** `1 → 2(F) → 6(T) → 7 → 8(F) → 10 → 12 → 13(1 vòng) → 14 → 15(F) → 17` (Mua ngay: phủ cả 2 nhánh của toán tử null-coalescing `BuyNowQuantity ?? 1` khi `null` và khi có giá trị, cộng thêm nhánh chạm sàn `GREATEST(stock - qty, 0) = 0`).
- **Path 7 (`WB_CART_017`):** `1 → 2(F) → 6(F) → 11` (Không truyền cả giỏ lẫn mua ngay $\rightarrow$ `ArgumentException` / 400).

---

## Giai Đoạn 2–5: Các Thành Phần Dự Kiến Tạo Mới (Proposed Changes)

> Lưu ý: Không chỉnh sửa mã nguồn nghiệp vụ của dự án LapZone (giữ nguyên bản mã nguồn đang kiểm thử). Toàn bộ sản phẩm kiểm thử hộp trắng được đặt gọn gàng theo cấu trúc thư mục hiện có.

### 1. Bộ Đặc Tả & Bảng Test Case Hộp Trắng
#### [NEW] `TestCase_WhiteBox.xlsx` (sinh tự động bằng script Python `qa_tests/build_whitebox_excel.py`)
- Gồm 7 sheet đồng bộ cấu trúc với `TestCase.xlsx`:
  - `00_TongQuan_Coverage`: Thống kê số TC, $V(G)$, Statement Coverage %, Branch Coverage %, Path Coverage % của từng module.
  - `01_WB_Auth_TaiKhoan` (`WB_AUTH_001` .. `WB_AUTH_016`)
  - `02_WB_SanPham_DanhMuc` (`WB_PROD_001` .. `WB_PROD_020`)
  - `03_WB_GioHang_ThanhToan` (`WB_CART_001` .. `WB_CART_022`)
  - `04_WB_HoSo_DonHang` (`WB_ORD_001` .. `WB_ORD_012`)
  - `05_WB_QuanTri_Admin` (`WB_ADM_001` .. `WB_ADM_022`)
  - `06_TatCa_WhiteBox_TCs`: Tổng hợp toàn bộ ~92 TC hộp trắng.
- Các cột thiết kế chuẩn hộp trắng (có thêm cột **Câu hỏi hệ thống** và sắp xếp tuần tự theo nhóm `Q01` $\rightarrow$ `Q15`):
  `Mã TC` | `Mã Câu Hỏi` | `Câu hỏi hệ thống cần trả lời` | `Module / File nguồn` | `Hàm & Dòng code mục tiêu` | `Kỹ thuật hộp trắng` | `Nhánh / Đường đi (Branch / Path)` | `Điều kiện tiên quyết` | `Method & Endpoint` | `Dữ liệu đầu vào` | `Kết quả mong đợi (Theo nhánh code)` | `Kết quả thực tế (Chạy thật)` | `Trạng thái` | `Ghi chú / Khiếm khuyết cấu trúc`

---

### 2. Bộ Sinh & Đối Chiếu Postman Tự Động (White-Box)
#### [NEW] `qa_tests/build_whitebox_postman.py`
- Kế thừa kiến trúc helper `LIB`, `api()`, `fakeJwt()`, `setv()` từ [qa_tests/build_postman.py](file:///c:/Users/adm/Downloads/KiemThuPhanMem/LapZone/qa_tests/build_postman.py).
- Đọc trực tiếp tên, mô tả nhánh code, đường đi từ `TestCase_WhiteBox.xlsx` (Single Source of Truth).
- Sinh tự động các file Collection hộp trắng tách riêng khỏi bộ hộp đen (không ghi đè bộ hộp đen):
  - `postman/LapZoneAPI_WhiteBox_Full.postman_collection.json`
  - `postman/LapZoneAPI_WB_01_Auth_TaiKhoan.postman_collection.json`
  - `postman/LapZoneAPI_WB_02_SanPham_DanhMuc.postman_collection.json`
  - `postman/LapZoneAPI_WB_03_GioHang_ThanhToan.postman_collection.json`
  - `postman/LapZoneAPI_WB_04_HoSo_DonHang.postman_collection.json`
  - `postman/LapZoneAPI_WB_05_QuanTri_Admin.postman_collection.json`
- Mỗi Collection đều có `00_WB_AUTO_SETUP` (tự đăng nhập User/Admin, tạo dữ liệu mồi cần thiết) và hỗ trợ chạy độc lập từng Module trên **Postman Collection Runner** bằng 1 click.

#### [NEW] `qa_tests/run_whitebox_tests.py`
- Script thực thi tự động toàn bộ ~92 TC hộp trắng trực tiếp trên API thật (`http://localhost:5084`) + PostgreSQL đã reset sạch bằng `sql/full_setup_and_reset.sql`.
- Lưu kết quả thô vào `qa_tests/whitebox_results.json` và tự động cập nhật cột **Kết quả thực tế** + **Trạng thái** vào `TestCase_WhiteBox.xlsx`.

---

### 3. Báo Cáo Phân Tích Hộp Trắng & Độ Phủ (White-Box Report)
#### [NEW] `WhiteBox_TestReport.md`
- Tài liệu tổng hợp đầy đủ dùng trực tiếp cho báo cáo BTL:
  - Phân tích **CFG + $V(G)$** cho các hàm trọng tâm (kèm sơ đồ Mermaid).
  - Bảng **Traceability Matrix** ánh xạ từng nhánh `if/else/catch/CASE WHEN` trong C# & SQL tới mã `WB_*`.
  - Bảng tổng kết **Statement / Branch / Condition / Path Coverage** đạt được.
  - Danh sách các lỗi cấu trúc phát hiện qua kiểm thử hộp trắng (Dead branches, Missing validation branches, Exception swallowing, SQL NULL return behavior...).
  - Hướng dẫn chạy lại trên Postman Collection Runner.

---

## Kế Hoạch Kiểm Chứng (Verification Plan)

### Kiểm chứng tự động (Automated Verification)
1. **Khởi tạo DB sạch:** Chạy `sql/full_setup_and_reset.sql` trên PostgreSQL (hoặc DB test riêng `lapzone_qa_test` để không ảnh hưởng `lapzone_db`).
2. **Khởi chạy API thật:** `dotnet run --launch-profile http` trên cổng `5084` (hoặc cổng test riêng).
3. **Sinh & chạy kiểm thử tự động:**
   - `python qa_tests/build_whitebox_excel.py`
   - `python qa_tests/run_whitebox_tests.py` (ghi nhận HTTP status & JSON thực tế vào Excel).
   - `python qa_tests/build_whitebox_postman.py` (sinh các file Postman Collection v2.1 chuẩn xác, validate cú pháp JSON 100%).
4. **Đo Code Coverage thực tế trên .NET 8 (Phương án B):**
   - Cài công cụ chính thức của Microsoft: `dotnet tool install -g dotnet-coverage`.
   - Khởi chạy API dưới trình thu thập coverage: `dotnet-coverage collect -f cobertura -o qa_tests/whitebox_coverage.cobertura.xml "dotnet run --no-build --launch-profile http"`.
   - Thực thi trọn bộ ~92 TC hộp trắng (`python qa_tests/run_whitebox_tests.py`) rồi dừng server để `dotnet-coverage` ghi file Cobertura XML, phân tích chính xác **% Line Coverage & % Branch Coverage** cho từng file C# (`Controllers`, `Services`, `Repositories`, `Security`) và tổng hợp vào `WhiteBox_TestReport.md` và sheet `00_TongQuan_Coverage` của `TestCase_WhiteBox.xlsx`.

### Kiểm chứng thủ công trên Postman (Manual Verification)
1. Mở **Postman** $\rightarrow$ **Import** `postman/LapZoneAPI_WhiteBox_Full.postman_collection.json` (và dùng chung `postman/LapZoneAPI.postman_environment.json`).
2. Chọn Environment `LapZoneAPI Local Environment (http://localhost:5084)`.
3. Reset DB bằng `sql/full_setup_and_reset.sql` trên DBeaver (`Alt + X`).
4. Chuột phải vào từng Module (`01_WB_Auth_TaiKhoan` .. `05_WB_QuanTri_Admin`) $\rightarrow$ **Run folder** $\rightarrow$ xác nhận 100% request chạy thông suốt, không lỗi kết nối hay thiếu biến, kết quả khớp 100% với `TestCase_WhiteBox.xlsx`.
