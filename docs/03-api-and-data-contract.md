# Hợp đồng API và dữ liệu

JSON dùng camelCase theo ASP.NET Core. Các endpoint nhận `Content-Type: application/json`; endpoint bảo vệ dùng `Authorization: Bearer <JWT>`. Với model binding lỗi, `[ApiController]` tự trả 400. Mã lỗi bên dưới là các nhánh controller rõ ràng; SQL exception ở vài endpoint có thể thành 500 nếu không có catch.

| Method | Endpoint | Quyền | Input / output chính | Lỗi rõ ràng |
|---|---|---|---|---|
| POST | `/api/auth/register` | public | `{fullName,email,phone,password,confirmPassword,address?}` → `{message,userId}` | 400 mismatch/trùng |
| POST | `/api/auth/login` | public | `{emailOrPhone,password}` → `{token,fullName,role,userId}` | 401 sai thông tin |
| GET | `/api/categories` | public | mảng category | — |
| GET | `/api/products`, `/api/search` | public | query `query?`, `keyword?`, `categoryId?`, `minPrice?`, `maxPrice?`, `cpu?`, `gpu?`, `ram?`, `storage?`, `screen?`, `sort=newest`, `page=0`, `size=12` → `{products,currentPage,totalPages,totalElements}` | — |
| GET | `/api/products/{id:int}` | public | `{product,relatedProducts}` | 404 |
| GET | `/api/cart` | user | `{items,total}` | 401 |
| POST | `/api/cart/add` | user | `{productId,quantity=1}` → `{success:true}` | 401 |
| PUT | `/api/cart/update` | user | `{cartItemId,quantity}` → `{success:true}` | 401 |
| DELETE | `/api/cart/{cartItemId}` | user | `{success:true}` | 401 |
| POST | `/api/checkout/process` | public / user | `{customerName,customerPhone,address,paymentMethod,selectedCartItemIds?}` **hoặc** `{...,buyNowProductId,buyNowQuantity?}` → `{orderId,total,paymentMethod}` | 400/401 |
| GET | `/api/profile` | user | hồ sơ, không password | 401/404 |
| PUT | `/api/profile` | user | `{fullName,phone?,address?}` → `{success:true}` | 401 |
| POST | `/api/orders/lookup` | public | `{orderId,customerPhone}` → `{orderId}` | 404 |
| GET | `/api/orders/{id}` | public | order cùng `details` | 404; id không phải int: 400 |
| GET | `/api/admin/dashboard/revenue` | admin | `{revenue}` của tháng hiện tại | 401/403 |
| GET | `/api/admin/dashboard/stats` | admin | `{productCount,categoryCount,orderCount,userCount,revenue,recentOrders}` | 401/403 |
| GET | `/api/admin/categories` | admin | mảng category | 401/403 |
| POST | `/api/admin/categories/save` | admin | `{id?,name}` → `{success,id}` | 400 khi SQL lỗi |
| DELETE | `/api/admin/categories/{id}` | admin | `{success}` | 400 FK |
| POST | `/api/admin/products/save` | admin | `{id?,name,price,stock,image?,categoryId,cpu?,ram?,storage?,gpu?,screen?,battery?,audio?,ports?,wireless?,weight?,color?,conditionStatus?,warranty?,moreInfo?}` → `{success,id}` | 400 SQL lỗi |
| DELETE | `/api/admin/products/{id}` | admin | `{success}` | 400 FK |
| GET | `/api/admin/orders` | admin | `keyword?`, `status?`, `startDate?`, `endDate?`, `page=0`, `size=20` → `{orders,currentPage,totalPages,totalElements}` | 401/403 |
| PUT | `/api/admin/orders/status` | admin | `{orderId,newStatus?,status?}` → `{success:true}` | 401/403 |
| GET | `/api/admin/users` | admin | `keyword?`, `page=0`, `size=20` → `{users,currentPage,totalPages,totalElements}` | 401/403 |
| PUT | `/api/admin/users/role` | admin | `{userId,role}` → `{success:true}` | 401/403 |
| DELETE | `/api/admin/users/{id}` | admin | `{success}` | 400 FK |

## Kiểu dữ liệu và quan hệ

`User`: id, fullName, email, phone, password hash (ẩn khi JSON), address, role. `Category`: id, name. `Product`: id, name, price, stock, image, categoryId; detail gồm cpu/ram/storage/gpu/screen/battery/audio/ports/wireless/weight/color/conditionStatus/warranty/moreInfo; ảnh phụ thuộc `product_images`. `CartItem`: id, userId, productId, quantity cùng dữ liệu hiển thị sản phẩm/price từ join. `Order`: id, userId nullable, customerName, customerPhone, address, paymentMethod, totalAmount, status, orderDate, details. `OrderDetail`: id, orderId, productId, quantity, price snapshot và thông tin sản phẩm từ join. Đối chiếu thuộc tính chính xác, kiểu nullable, JSON serialization trong `Models/Entities/*.cs` và câu SELECT tương ứng trong repositories.

## Hàm SQL bắt buộc (32 hàm)

Danh mục: `sp_get_categories`, `sp_get_category_by_id`, `sp_save_category`, `sp_delete_category`. Sản phẩm: `sp_get_product_by_id`, `sp_get_product_images`, `sp_get_related_products`, `sp_search_products`, `sp_insert_product`, `sp_update_product`, `sp_upsert_product_detail`, `sp_delete_product`. User: `sp_get_user_by_email_or_phone`, `sp_check_user_exists`, `sp_register_user`, `sp_get_user_by_id`, `sp_update_profile`, `sp_search_users_paged`, `sp_update_user_role`, `sp_delete_user`. Giỏ: `sp_get_cart_items`, `sp_add_to_cart`, `sp_update_cart_quantity`, `sp_remove_cart_item`. Đơn: `sp_create_order`, `sp_insert_order_detail`, `sp_get_order_by_id`, `sp_get_order_details`, `sp_delete_cart_items`, `sp_search_orders_paged`, `sp_update_order_status`, `sp_current_month_revenue`. Chữ ký và logic chính xác tại `sql/functions/*.sql`; tránh thay bằng CRUD mặc định vì bộ kiểm thử whitebox phủ các nhánh của hàm.
