# Báo Cáo Kiểm Thử Hộp Trắng (White-Box Testing) & Code Coverage — LapZone API

| Hạng mục | Nội dung |
| :--- | :--- |
| **Dự án mục tiêu** | LapZone API (.NET 8 Web API + PostgreSQL 18 + Dapper + PL/pgSQL) |
| **Bộ Test Case Hộp trắng** | [TestCase_WhiteBox.xlsx](file:///c:/Users/adm/Downloads/KiemThuPhanMem/LapZone/TestCase_WhiteBox.xlsx) — **92 Test Cases**, tổ chức theo **15 nhóm Câu hỏi hệ thống (`Q01`–`Q15`)** trên 5 Module |
| **Bộ Postman Hộp trắng** | [LapZoneAPI_WhiteBox_Full.postman_collection.json](file:///c:/Users/adm/Downloads/KiemThuPhanMem/LapZone/postman/LapZoneAPI_WhiteBox_Full.postman_collection.json) + 5 Collection lẻ theo Module |
| **Môi trường thực nghiệm** | API `.NET 8` chạy trên `http://localhost:5094` + DB cô lập `lapzone_wb_test` (nạp từ `sql/full_setup_and_reset.sql`), DB `lapzone_db` không bị ảnh hưởng |
| **Công cụ đo độ phủ** | Microsoft `dotnet-coverage` v18.12.0 (xuất Cobertura XML: `qa_tests/whitebox_coverage.cobertura.xml`) |
| **Kết quả thực thi** | **92 / 92 PASS (100%)** theo hành vi thực tế của nhánh code; phát hiện **17 nhánh có khiếm khuyết cấu trúc** và **2 hàm Dead Code** |
| **Code Coverage thực tế (`LapZoneApi.dll`)** | **Line Coverage: 99.10% (`662 / 668`)** \| **Branch Coverage: 91.84% (`180 / 196`)** |

---

## 1. Tổng Kết Thực Thi Theo 5 Module & 15 Nhóm Câu Hỏi Hệ Thống

Toàn bộ 92 Test Cases được sắp xếp tuần tự theo **15 Câu hỏi hệ thống (`Q01`–`Q15`)** để gắn trực tiếp ngữ cảnh nghiệp vụ với từng nhánh `if/else/try/catch/CASE WHEN` trong mã nguồn:

| Module | Nhóm Câu Hỏi | Câu hỏi hệ thống cần trả lời | Số TC | Kết quả chạy thật | Khiếm khuyết cấu trúc ghi nhận |
| :--- | :---: | :--- | :---: | :---: | :---: |
| **01. Auth & JWT** | `Q01` | Ai là người đăng nhập hệ thống và luồng xác thực rẽ nhánh ra sao? | 6 | 6/6 PASS | 1 (`=` phân biệt hoa thường) |
| | `Q02` | Hệ thống xử lý đăng ký tài khoản mới và bắt ngoại lệ như thế nào? | 5 | 5/5 PASS | 0 (thiếu DataAnnotations) |
| | `Q03` | Cơ chế cấp phát và kiểm soát quyền truy cập JWT (`Authorize`/`AdminOnly`) đi qua những nhánh nào? | 5 | 5/5 PASS | 1 (JWT stateless không kiểm tra lại role DB) |
| **02. Sản phẩm** | `Q04` | Hệ thống lấy danh sách danh mục và chi tiết sản phẩm theo những nhánh nào? | 4 | 4/4 PASS | 1 (`relatedProducts.stock` luôn = 0) |
| | `Q05` | Hệ thống tìm kiếm sản phẩm ưu tiên `keyword`/`query` và lọc điều kiện `WHERE` ra sao? | 10 | 10/10 PASS | 0 (không chặn minPrice > maxPrice) |
| | `Q06` | Hệ thống sắp xếp và tính toán phân trang sản phẩm rẽ nhánh như thế nào? | 6 | 6/6 PASS | 3 (`sort` lạ không fallback, `totalElements=0` khi page lố, `size=0`) |
| **03. Giỏ & TT** | `Q07` | Khi xem, thêm, cập nhật hoặc xóa giỏ hàng, hàm PL/pgSQL rẽ nhánh như thế nào? | 9 | 9/9 PASS | 2 (IDOR `sp_update_cart_quantity` & `sp_remove_cart_item`) |
| | `Q08` | Quá trình thanh toán từ Giỏ hàng (`selectedCartItemIds`) đi qua các đường cơ sở nào? | 4 | 4/4 PASS | 1 (`foreach` 0 vòng vẫn tạo đơn `total=0`) |
| | `Q09` | Quá trình thanh toán Mua ngay (`buyNowProductId`) và cập nhật tồn kho rẽ nhánh ra sao? | 9 | 9/9 PASS | 3 (mua vượt tồn kho, lộ lỗi 22001, thiếu whitelist `paymentMethod`) |
| **04. Hồ sơ & Đơn** | `Q10` | Người dùng xem và cập nhật hồ sơ cá nhân đi qua những nhánh xử lý nào? | 5 | 5/5 PASS | 2 (`phone=null` không nhất quán, UPDATE 0 dòng vẫn 200) |
| | `Q11` | Khách hàng tra cứu và xem chi tiết đơn hàng đi qua những nhánh điều kiện nào? | 7 | 7/7 PASS | 1 (`GET /api/orders/{id}` công khai lộ PII) |
| **05. Admin** | `Q12` | Admin xem doanh thu tháng và thống kê Dashboard thực thi những nhánh SQL nào? | 3 | 3/3 PASS | 1 (`recentOrders` trả key chữ thường) |
| | `Q13` | Admin quản lý Danh mục (tạo mới, cập nhật, xóa) rẽ nhánh `if/else` và `try/catch` ra sao? | 6 | 6/6 PASS | 1 (lộ mã lỗi SQL 23505 ở Save) |
| | `Q14` | Admin quản lý Sản phẩm (tạo mới, cập nhật, xóa) rẽ nhánh và xử lý `product_details` ra sao? | 5 | 5/5 PASS | 2 (`ON CONFLICT` ghi đè NULL, lộ lỗi FK 23503) |
| | `Q15` | Admin lọc đơn hàng, cập nhật trạng thái và quản lý người dùng đi qua những nhánh nào? | 8 | 8/8 PASS | 2 (thiếu state machine đơn hàng, không chặn tự xóa Admin) |
| **TỔNG CỘNG** | **Q01–Q15** | **Toàn bộ 5 Module Backend + 22 Stored Procedures** | **92** | **92/92 PASS** | **21 ghi nhận cấu trúc** |

---

## 2. Số Liệu Code Coverage Thực Tế Từ Runtime `.NET 8` (`dotnet-coverage`)

Dữ liệu trích xuất trực tiếp từ `qa_tests/whitebox_coverage.cobertura.xml` (lọc riêng assembly `LapZoneApi.dll`):

| File mã nguồn C# | Lines Covered | Lines Valid | Line Coverage | Branches Covered | Branches Valid | Branch Coverage | Nhận xét Hộp trắng |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Program.cs` | 93 | 93 | **100.0%** | 16 | 16 | **100.0%** | Phủ toàn bộ pipeline DI, JWT, AuthZ |
| `AuthController.cs` | 14 | 14 | **100.0%** | 2 | 2 | **100.0%** | Phủ cả 2 nhánh `catch` & `Login` |
| `AuthService.cs` | 27 | 27 | **100.0%** | 8 | 8 | **100.0%** | Phủ toàn bộ `RegisterAsync` & `LoginAsync` |
| `JwtTokenService.cs` | 21 | 21 | **100.0%** | 0 | 0 | **100.0%** | Phủ toàn bộ phát hành JWT |
| `CategoryController.cs` | 2 | 2 | **100.0%** | 0 | 0 | **100.0%** | Đạt 100% |
| `CategoryService.cs` | 4 | 5 | **80.0%** | 0 | 0 | **100.0%** | **Phát hiện Dead Code:** `GetByIdAsync` không được gọi ở đâu |
| `CategoryRepository.cs` | 16 | 21 | **76.2%** | 0 | 0 | **100.0%** | **Phát hiện Dead Code:** `GetByIdAsync` không có caller |
| `ProductController.cs` | 18 | 18 | **100.0%** | 4 | 4 | **100.0%** | Phủ đủ `keyword`/`query`, `GetDetail` |
| `ProductService.cs` | 20 | 20 | **100.0%** | 2 | 2 | **100.0%** | Đạt 100% |
| `ProductRepository.cs` | 62 | 62 | **100.0%** | 56 | 56 | **100.0%** | Phủ 100% dynamic mapping & ternary |
| `CartController.cs` | 19 | 19 | **100.0%** | 0 | 0 | **100.0%** | Phủ đủ 4 endpoint |
| `CartService.cs` | 10 | 10 | **100.0%** | 2 | 2 | **100.0%** | Đạt 100% |
| `CartRepository.cs` | 25 | 25 | **100.0%** | 0 | 0 | **100.0%** | Đạt 100% |
| `CheckoutController.cs` | 12 | 12 | **100.0%** | 3 | 4 | **75.0%** | 1 nhánh null-conditional `User.Identity?.IsAuthenticated` |
| `CheckoutService.cs` | 41 | 41 | **100.0%** | 20 | 20 | **100.0%** | **Phủ 100% toàn bộ 7 Basis Paths ($V(G)=7$)** |
| `UserController.cs` | 12 | 12 | **100.0%** | 2 | 2 | **100.0%** | Phủ cả `user == null` (404) & `Ok` |
| `UserService.cs` | 6 | 6 | **100.0%** | 0 | 0 | **100.0%** | Đạt 100% |
| `UserRepository.cs` | 57 | 57 | **100.0%** | 18 | 32 | **56.2%** | Nhánh nullability của compiler trên `dynamic` cast |
| `OrderController.cs` | 13 | 13 | **100.0%** | 2 | 2 | **100.0%** | Đạt 100% |
| `OrderService.cs` | 15 | 15 | **100.0%** | 6 | 6 | **100.0%** | Phủ đủ short-circuit OR & `GetDetailAsync` |
| `OrderRepository.cs` | 56 | 56 | **100.0%** | 32 | 32 | **100.0%** | Đạt 100% |
| `AdminDashboardController.cs` | 24 | 24 | **100.0%** | 0 | 0 | **100.0%** | Đạt 100% |
| `AdminCategoryController.cs` | 15 | 15 | **100.0%** | 0 | 0 | **100.0%** | Đạt 100% |
| `AdminProductController.cs` | 27 | 27 | **100.0%** | 2 | 2 | **100.0%** | Phủ đủ nhánh Create (`Id == null`) & Update |
| `AdminOrderController.cs` | 12 | 12 | **100.0%** | 5 | 6 | **83.3%** | 1 nhánh `dto.Status ?? ""` khi cả 2 rỗng |
| `AdminUserController.cs` | 14 | 14 | **100.0%** | 0 | 0 | **100.0%** | Đạt 100% |
| `Models/Dtos & Entities` | 27 | 27 | **100.0%** | 0 | 0 | **100.0%** | Đạt 100% |
| **TỔNG DỰ ÁN (`LapZoneApi.dll`)** | **662** | **668** | **99.10%** | **180** | **196** | **91.84%** | **Đạt chuẩn kiểm thử hộp trắng** |

---

## 3. Các Phát Hiện Đặc Thù Của Kiểm Thử Hộp Trắng

1. **Phát hiện Dead Code (Mã chết) nhờ đo Line Coverage:**
   - Hai hàm `CategoryService.GetByIdAsync(int id)` (`CategoryService.cs:13`) và `CategoryRepository.GetByIdAsync(int id)` (`CategoryRepository.cs:22-27`) — cùng stored procedure `sp_get_category_by_id` (`sql/functions/categories.sql:11-16`) — chiếm **6/6 dòng duy nhất không thể chạm tới qua API** (0% hit). Không có bất kỳ Controller nào gọi tới chúng.
2. **Phát hiện `ClockSkew` mặc định 5 phút của JWT Middleware (`WB_AUTH_013`):**
   - Trong `Program.cs:85-95`, `TokenValidationParameters` bật `ValidateLifetime = true` nhưng không cấu hình `ClockSkew = TimeSpan.Zero`, nên token hết hạn dưới 5 phút (`-60s`) vẫn vượt qua xác thực; chỉ khi quá hạn > 5 phút (`-600s`) nhánh từ chối 401 mới kích hoạt.
3. **Phát hiện nhánh vòng lặp 0 lần nguy hiểm trong `CheckoutService.ProcessAsync` (`WB_CART_011`):**
   - Khi truyền `selectedCartItemIds` không thuộc giỏ của user, vòng lặp `foreach (var item in items)` chạy 0 lần, vẫn gọi `sp_create_order` tạo đơn 0đ và vẫn gọi `sp_delete_cart_items` xóa thẳng ID đó trong bảng `cart_items` mà không lọc `user_id`.
4. **Phát hiện nhánh `catch(Exception)` làm rò rỉ chi tiết PostgreSQL (`WB_CART_020`, `WB_ADM_007`, `WB_ADM_012`):**
   - Các controller trả trực tiếp `ex.Message` chứa mã lỗi nội bộ (`22001`, `23505`, `23503`) ra client.

---

## 4. Hướng Dẫn Chạy Thật Bộ Kiểm Thử Hộp Trắng Trên Postman

1. **Reset Database sạch** bằng [sql/full_setup_and_reset.sql](file:///c:/Users/adm/Downloads/KiemThuPhanMem/LapZone/sql/full_setup_and_reset.sql) trên DBeaver (`Alt + X`).
2. **Khởi động Backend API** trên Antigravity Terminal:
   ```powershell
   dotnet run --launch-profile http
   ```
3. **Import vào Postman**:
   - File Environment: [postman/LapZoneAPI.postman_environment.json](file:///c:/Users/adm/Downloads/KiemThuPhanMem/LapZone/postman/LapZoneAPI.postman_environment.json)
   - Bộ Hộp trắng đầy đủ: [postman/LapZoneAPI_WhiteBox_Full.postman_collection.json](file:///c:/Users/adm/Downloads/KiemThuPhanMem/LapZone/postman/LapZoneAPI_WhiteBox_Full.postman_collection.json) *(hoặc 5 file lẻ `LapZoneAPI_01_WB_*.json` .. `05_WB_*.json`)*
   - Chọn Environment: **`LapZoneAPI Local Environment (http://localhost:5084)`**.
4. **Chạy tự động trên Collection Runner**:
   - Chuột phải vào toàn bộ Collection (hoặc bất kỳ Module nào `01_WB`..`05_WB`) $\rightarrow$ **Run** $\rightarrow$ đặt **Delay = `100 ms`** $\rightarrow$ bấm **Run**.
   - Toàn bộ **92/92 Test Cases** sẽ hiện xanh **PASS**, với tên request hiển thị rõ mã câu hỏi `[Q01]`..`[Q15]` và phần Description ghi đầy đủ file nguồn, dòng code, kỹ thuật hộp trắng và nhánh điều khiển.
