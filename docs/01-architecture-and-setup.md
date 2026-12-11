# 01. Kiến trúc và cài đặt từ số 0

## Công nghệ

Backend C# ASP.NET Core Web API `net8.0`; Dapper + Npgsql cho PostgreSQL; BCrypt.Net-Next để hash mật khẩu; JwtBearer HS256; Swashbuckle Swagger. Frontend AngularJS 1.8.3 với `ngRoute`, Bootstrap 5.3.3 và Bootstrap Icons. Cùng server .NET phục vụ API và SPA. URL frontend dùng hash route `#!/...`. Có thể đóng gói thư viện JS/CSS để chạy offline; nếu dùng CDN, ghi rõ cần Internet.

## Cây file cần tạo

```text
LapZone/
  LapZoneApi.csproj, Program.cs, appsettings.Example.json, appsettings.json
  Properties/launchSettings.json
  Models/Entities/{User,Category,Product,CartItem,Order,OrderDetail}.cs
  Models/Dtos/*.cs, Security/JwtTokenService.cs
  Repositories/{Interfaces,Implementations}/*.cs
  Services/{Interfaces,Implementations}/*.cs
  Controllers/{Auth,Category,Product,Cart,Checkout,User,Order}Controller.cs
  Controllers/Admin/{AdminDashboard,AdminCategory,AdminProduct,AdminOrder,AdminUser}Controller.cs
  sql/{schema,seed,full_setup_and_reset}.sql
  sql/functions/{categories,products,users_auth,cart,orders}.sql
  wwwroot/index.html, wwwroot/css/style.css
  wwwroot/js/{app.js,services/*.js,controllers/*.js}
  wwwroot/views/{product-list,product-detail,cart,checkout,login,register,profile,order-lookup,order-detail}.html
  wwwroot/views/admin/{dashboard,categories,products,orders,users}.html
  wwwroot/assets/*
  qa_tests/{testcases_blackbox.csv,testcases_whitebox.csv,run_blackbox.py,run_whitebox.py,generate_postman.py}
  postman/{LapZone.postman_environment.json,blackbox/*.postman_collection.json,whitebox/*.postman_collection.json}
  reports/{blackbox,whitebox}/*, scripts/*, docs/*, README.md
```

Controller → service → repository. Repository truy vấn DB; service xử lý nghiệp vụ; DTO định nghĩa JSON. Đăng ký DI scoped cho repository/service, JWT service singleton. Dapper map cột `snake_case` sang C# PascalCase. Middleware theo thứ tự: CORS, default/static files, authentication, authorization, controllers. Swagger chỉ ở Development. JSON camelCase.

## Cấu hình và chạy

`appsettings.Example.json`: `ConnectionStrings.DefaultConnection` dạng `Host=localhost;Port=5432;Database=lapzone_db;Username=lapzone;Password=CHANGE_ME`; `Jwt.Key` tối thiểu 32 byte, `Issuer=LapZoneApi`, `Audience=LapZoneClient`, `ExpireMinutes=120`. Bản local `appsettings.json` lấy từ example hoặc biến môi trường `ConnectionStrings__DefaultConnection`, `Jwt__Key`. Không commit bí mật sản xuất. Launch profile `http` ở `http://localhost:5084`, Development.

Cài .NET SDK 8, PostgreSQL 14+ với psql, Python 3.10+, Node.js và Newman (`npm install -g newman`), `pip install requests openpyxl`. Tạo role và DB: `CREATE ROLE lapzone LOGIN PASSWORD '...'; CREATE DATABASE lapzone_db OWNER lapzone;`. Nạp `psql -v ON_ERROR_STOP=1 -d lapzone_db -f sql/full_setup_and_reset.sql`. Sau đó `dotnet restore`, `dotnet build`, `dotnet run --launch-profile http`. Mở `/`, `/swagger`; GET `/api/categories` và login seed phải thành công. Tạo script `scripts/bootstrap` để tự động hóa các bước phù hợp hệ điều hành và dừng khi lỗi.

`full_setup_and_reset.sql` reset schema rồi nạp schema, functions, seed đúng thứ tự; chỉ dùng trên DB dev/test đã xác nhận. Tạo DB test riêng `lapzone_blackbox_test`, `lapzone_whitebox_test`; mỗi runner reset DB riêng. Không chạy test phá dữ liệu trên DB sử dụng thật.

## Seed bắt buộc

7 danh mục ID 1–7: Acer, ASUS, Dell, HP, Lenovo, MacBook, Gigabyte. 18 laptop ID 101–118, mỗi sản phẩm có tên, giá VND dương, stock >= 3, ảnh, categoryId hợp lệ, cấu hình CPU/RAM/storage/GPU/screen, ít nhất một ảnh phụ; ít nhất 2 sản phẩm mỗi danh mục, nhiều mức giá để thử filter/sort. Agent tự đặt tên/model và vẽ ảnh SVG; ghi bảng ID/tên/giá/stock tại `docs/seed-catalog.md` của dự án mới. Seed user ID 1: `User Seed`, `taobattu@gmail.com`, `0900000001`, mật khẩu `Abc123@`, role USER. Admin ID 2: `Admin Seed`, `Admin@gmail.com`, `0900000002`, cùng mật khẩu, role ADMIN. Hash bằng BCrypt, không lưu plaintext. Điều chỉnh sequence PostgreSQL sau khi chèn ID tường minh.
