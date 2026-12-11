# 03. Hợp đồng API, dữ liệu và xử lý

Base URL local `http://localhost:5084`. JSON camelCase, UTF-8. Auth header `Authorization: Bearer <JWT>`. `page` zero-based, `size` mặc định 12 (product) hoặc 20 (admin), giới hạn 1–100; response phân trang `{itemsKey,currentPage,totalPages,totalElements}`. `totalPages=ceil(totalElements/size)`, bằng 0 khi không có dòng. Giá VND là decimal, không dùng float để tính tiền.

## Endpoint

| Method | Path | Auth | Request → response 200/201 | Lỗi chính |
|---|---|---|---|---|
| POST | `/api/auth/register` | public | `{fullName,email,phone,password,confirmPassword,address?}` → `{message,userId}` | 400/409 |
| POST | `/api/auth/login` | public | `{emailOrPhone,password}` → `{token,fullName,role,userId}` | 401 |
| GET | `/api/categories` | public | mảng `{id,name}` | — |
| GET | `/api/products`, `/api/search` | public | query `query?`, `keyword?`, `categoryId?`, `minPrice?`, `maxPrice?`, `cpu?`, `gpu?`, `ram?`, `storage?`, `screen?`, `sort=newest|price_asc|price_desc`, `page=0`, `size=12` → `{products,currentPage,totalPages,totalElements}` | 400 invalid range/sort/page |
| GET | `/api/products/{id:int}` | public | `{product,relatedProducts}` | 404 |
| GET | `/api/cart` | JWT | `{items,total}` | 401 |
| POST | `/api/cart/add` | JWT | `{productId,quantity=1}` → `{success:true}` | 400/401/404 |
| PUT | `/api/cart/update` | JWT | `{cartItemId,quantity}` → `{success:true}` | 400/401/404 |
| DELETE | `/api/cart/{cartItemId}` | JWT | `{success:true}` | 401/404 |
| POST | `/api/checkout/process` | public hoặc JWT | `{customerName,customerPhone,address,paymentMethod,selectedCartItemIds?}` **hoặc** `{...,buyNowProductId,buyNowQuantity?}` → `{orderId,total,paymentMethod,lookupToken?}` | 400/401/404/409 |
| GET | `/api/profile` | JWT | `{id,fullName,email,phone,address,role}` | 401/404 |
| PUT | `/api/profile` | JWT | `{fullName,phone,address}` → `{success:true}` | 400/401/404/409 |
| POST | `/api/orders/lookup` | public | `{orderId,customerPhone}` → `{orderId,lookupToken}` | 404 |
| GET | `/api/orders/{id:int}` | owner/admin hoặc lookup token | order và `details` | 401/403/404 |
| GET | `/api/admin/dashboard/revenue` | ADMIN | `{revenue}` tháng hiện tại | 401/403 |
| GET | `/api/admin/dashboard/stats` | ADMIN | `{productCount,categoryCount,orderCount,userCount,revenue,recentOrders}` | 401/403 |
| GET | `/api/admin/categories` | ADMIN | mảng category | 401/403 |
| POST | `/api/admin/categories/save` | ADMIN | `{id?,name}` → `{success:true,id}` | 400/409 |
| DELETE | `/api/admin/categories/{id}` | ADMIN | `{success:true}` | 400 FK/404 |
| POST | `/api/admin/products/save` | ADMIN | `{id?,name,price,stock,image?,categoryId,cpu?,ram?,storage?,gpu?,screen?,battery?,audio?,ports?,wireless?,weight?,color?,conditionStatus?,warranty?,moreInfo?}` → `{success:true,id}` | 400/404/409 |
| DELETE | `/api/admin/products/{id}` | ADMIN | `{success:true}` | 400 FK/404 |
| GET | `/api/admin/orders` | ADMIN | `keyword?`, `status?`, `startDate?`, `endDate?`, `page=0`, `size=20` → `{orders,currentPage,totalPages,totalElements}` | 400 |
| PUT | `/api/admin/orders/status` | ADMIN | `{orderId,newStatus}` → `{success:true}` | 400/404/409 |
| GET | `/api/admin/users` | ADMIN | `keyword?`, `page=0`, `size=20` → `{users,currentPage,totalPages,totalElements}` | 400 |
| PUT | `/api/admin/users/role` | ADMIN | `{userId,role}` → `{success:true}` | 400/403/404 |
| DELETE | `/api/admin/users/{id}` | ADMIN | `{success:true}` | 400/403/404 |

`lookupToken` là JWT riêng, 15 phút, claim `order_id`, purpose `order_lookup` (không có role/user auth), được gửi bằng header `X-Order-Lookup-Token` khi GET chi tiết. Checkout của khách cũng cấp token này để hiển thị đơn mới. JWT đăng nhập mang claim name identifier=user ID, role, issuer, audience, expiry. Secret lấy từ config.

## Lược đồ PostgreSQL

Tạo 8 bảng với tên cột snake_case: `users(id serial PK, full_name varchar(255) not null, email varchar(255) unique not null, phone varchar(20) unique, password varchar(255) not null, address text, role varchar(20) not null default 'USER')`; `categories(id serial PK, name varchar(255) unique not null)`; `products(id serial PK, name varchar(255) not null, price numeric(14,2) not null, stock int not null default 0, image varchar(500), category_id int not null FK categories)`; `product_details(id serial PK, product_id int unique not null FK products on delete cascade, cpu/ram/storage/gpu/screen/battery/audio/ports/wireless varchar(255), weight varchar(50), color/condition_status/warranty varchar(100), more_info text)`; `product_images(id serial PK, product_id int not null FK products on delete cascade, image_url varchar(500) not null)`; `cart_items(id serial PK, user_id int not null FK users on delete cascade, product_id int not null FK products on delete cascade, quantity int not null, unique(user_id,product_id))`; `orders(id serial PK, user_id int null FK users, customer_name varchar(255) not null, customer_phone varchar(20) not null, address text not null, payment_method varchar(20) not null, total_amount numeric(14,2) not null, status varchar(50) not null, order_date timestamp not null default current_timestamp)`; `order_details(id serial PK, order_id int not null FK orders on delete cascade, product_id int not null FK products, quantity int not null, price numeric(14,2) not null)`. Check constraints giá/stock/quantity không âm hoặc dương đúng ngữ cảnh. Index category sản phẩm, order_date/status, cart user, order detail order.

## Thuật toán repository/service/SQL

Tạo hàm PostgreSQL theo nhóm dưới đây hoặc SQL tham số hóa có hành vi tương đương; whitebox phải phủ nhánh C# **và** SQL. Không nối input người dùng thành SQL.

| Nhóm | Hàm/hành vi bắt buộc |
|---|---|
| Category | get all, get by id, insert/update theo id nullable, delete có FK handling |
| Product | get by id JOIN category/detail/images; related cùng category trừ id, ORDER BY id DESC LIMIT 4; search có tất cả filter, `ILIKE`, sort `newest` theo id DESC, giá ASC/DESC, `COUNT(*) OVER()`, LIMIT/OFFSET; insert/update product và upsert detail; delete |
| User/auth | tìm email/phone, check trùng, register, get profile không hash, update profile, search users phân trang, update role, delete |
| Cart | lấy item JOIN product để có giá/stock hiện hành; add trùng cộng số lượng đến stock; update quantity hoặc delete khi 0; remove, tất cả mutation có `user_id` ownership |
| Order | tạo order theo paymentMethod; thêm detail dùng giá snapshot và trừ stock trong transaction; lấy order/detail; xóa cart item đã thanh toán; lọc admin theo keyword/status/date; cập nhật trạng thái; doanh thu tháng dùng `COALESCE(SUM(total_amount),0)` của trạng thái hợp lệ |

Product JSON: `id,name,price,stock,image,categoryId,categoryName,cpu,ram,storage,gpu,screen,battery,audio,ports,wireless,weight,color,conditionStatus,warranty,moreInfo,images`. Cart item: `id,productId,productName,quantity,price,image,stock`. Order: `id,totalAmount,status,orderDate,customerName,customerPhone,address,paymentMethod,userId,details`; detail: `id,productId,productName,productImage,quantity,price`. User JSON không bao giờ có `password`.

## Trường hợp biên bắt buộc

Đăng nhập email dùng trim/lowercase; phone trim. Search `keyword` khác rỗng thắng `query`; minPrice > maxPrice trả 400; unknown sort 400; page âm/size 0 trả 400. Cart update/delete cross-user không được đổi dữ liệu. Checkout cart ID không tồn tại/không thuộc user trả 404, không tạo đơn 0 đồng; quantity vượt tồn kho trả 409, rollback; paymentMethod lạ trả 400. Order detail không lộ thông tin khi chỉ biết ID. Admin đổi trạng thái sai chuỗi trả 409. Các trường bắt buộc null/blank trả 400.
