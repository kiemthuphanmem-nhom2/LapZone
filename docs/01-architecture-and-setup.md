# Kiến trúc và dựng môi trường

## Stack và cấu trúc

- ASP.NET Core Web API `net8.0`, C#; `BCrypt.Net-Next 4.0.3`, `Dapper 2.1.35`, `Microsoft.AspNetCore.Authentication.JwtBearer 8.0.11`, `Npgsql 8.0.5`, `Swashbuckle.AspNetCore 6.9.0`.
- PostgreSQL; logic truy vấn đặt trong các hàm PL/pgSQL. Repository gọi hàm qua Dapper/Npgsql; service xử lý nghiệp vụ; controller ánh xạ HTTP. `Program.cs` đăng ký DI và Dapper map tên cột `snake_case` sang thuộc tính PascalCase.
- SPA AngularJS 1.8.3 + ngRoute, Bootstrap 5.3.3, Bootstrap Icons 1.11.3, jQuery 3.7.1 qua CDN; file tĩnh phục vụ trực tiếp từ `wwwroot/` bởi cùng server. Cần mạng để tải CDN hoặc tự đóng gói các thư viện này khi chạy offline.
- JWT bearer HMAC SHA256, claim user ID/role; policy `AdminOnly` yêu cầu role `ADMIN`. Pipeline: CORS, default/static files, authentication, authorization, controllers. Swagger chỉ bật trong Development.

## Cấu hình chạy ngay

1. Cài .NET SDK 8 (SDK mới hơn có thể build target net8), PostgreSQL và `psql`, Python 3 + `openpyxl`, Newman nếu chạy Postman CLI. Tạo database `lapzone_db` và user có quyền tạo bảng/hàm.
2. Sao chép cấu hình từ `appsettings.json`; thay `ConnectionStrings:DefaultConnection` bằng thông tin PostgreSQL thực tế. Đặt JWT key tối thiểu 32 byte, issuer `LapZoneApi`, audience `LapZoneClient`, hết hạn 120 phút. Dùng biến môi trường `ConnectionStrings__DefaultConnection` và `Jwt__Key` nếu không muốn ghi bí mật vào file. Không dùng chuỗi `Username=username;Password=password` mẫu nếu chưa tạo user đó.
3. Nạp **một** trong hai cách: `psql -v ON_ERROR_STOP=1 -d lapzone_db -f sql/full_setup_and_reset.sql`; hoặc theo thứ tự `sql/schema.sql`, năm file trong `sql/functions/` (`categories`, `products`, `users_auth`, `cart`, `orders`), rồi `sql/postgres_seed_data.sql`. Bản full gồm cả schema, functions, seed; không nạp seed lần thứ hai.
4. Chạy `dotnet restore`, `dotnet build`, `dotnet run --launch-profile http`. Mở `http://localhost:5084/` và `http://localhost:5084/swagger`. Launch profile `https` dùng 7204 và 5084. Nếu chạy port khác, cập nhật `base_url` Postman.
5. Kiểm tra `GET /api/categories`, `GET /api/products`, đăng nhập bằng tài khoản seed trong environment Postman. Nội dung ảnh `wwwroot/assets/` phải được sao chép nguyên đường dẫn vì seed tham chiếu tới ảnh.

## Database và phụ thuộc

Các bảng: `users` (email/phone unique, role USER mặc định), `categories` (name unique), `products` (FK category), `product_details` (1:1, FK cascade), `product_images` (1:N, FK cascade), `cart_items` (FK user/product, cascade), `orders` (FK user nullable), `order_details` (FK order cascade, product không cascade). Giá tiền `NUMERIC(14,2)`. Index cho category sản phẩm, ngày/trạng thái đơn, user giỏ và order detail. Định nghĩa cột chính xác ở `sql/schema.sql`; 22 hàm SQL là một phần hợp đồng, không được bỏ qua.

Seed mẫu có 7 danh mục, 18 sản phẩm (ID 101–118), chi tiết/ảnh, user ID 1 và admin ID 2. Tài khoản seed: `taobattu@gmail.com` / `Abc123@`, `Admin@gmail.com` / `Abc123@`. Đây chỉ là tài khoản thử nghiệm. Script reset DB có thể xóa toàn bộ schema; chỉ chạy trên DB QA riêng, không chạy trên `lapzone_db` đang có dữ liệu cần giữ.

## Cây thư mục tối thiểu

`Controllers/` (public + `Admin/`), `Services/{Interfaces,Implementations}/`, `Repositories/{Interfaces,Implementations}/`, `Models/{Dtos,Entities}/`, `Security/`, `sql/functions/`, `wwwroot/{views,js,css,assets}/`, `qa_tests/`, `postman/{blackbox,whitebox}/`, `reports/{blackbox,whitebox}/`, `docs/`, `Properties/`. Giữ `LapZoneApi.csproj`, `Program.cs`, `appsettings.json`, `LapZoneApi.http`.
