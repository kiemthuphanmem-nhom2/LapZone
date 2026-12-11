# Đặc tả chức năng và luồng nghiệp vụ

## Vai trò và điều hướng

Khách chưa đăng nhập xem danh mục, tìm/lọc sản phẩm, chi tiết, đăng ký/đăng nhập, mua ngay, tra cứu đơn. User đã đăng nhập thêm/sửa/xóa giỏ, thanh toán giỏ, xem/sửa hồ sơ. Admin có thêm dashboard và CRUD danh mục/sản phẩm, quản lý đơn/user. Frontend dùng hash route: `/`, `/products/:id`, `/cart`, `/checkout`, `/login`, `/register`, `/profile`, `/orders/lookup`, `/orders/:id`, `/admin/dashboard`, `/admin/categories`, `/admin/products`, `/admin/orders`, `/admin/users`. Route khác về `/`. Layout và asset theo `wwwroot/index.html` và từng view tương ứng.

## F01 Đăng ký, đăng nhập, đăng xuất

Đăng ký thu họ tên, email, điện thoại, password, confirm password, địa chỉ tùy chọn. Password và confirm phải bằng nhau; email hoặc phone trùng thì 400. Password được BCrypt hash; role mặc định USER. Đăng nhập bằng email **hoặc** điện thoại và mật khẩu; sai trả 401; đúng trả token, fullName, role, userId. Frontend lưu thông tin xác thực trong localStorage, interceptor gắn `Authorization: Bearer <token>`, logout xóa trạng thái và chuyển `/login`. Email hiện được đối chiếu theo SQL hiện hữu; xem testcase để giữ hành vi trim/case tương thích.

## F02 Duyệt, tìm kiếm, lọc sản phẩm

Trang chủ lấy danh mục và danh sách sản phẩm, hiển thị phân trang. Tìm bằng `keyword` (ưu tiên) hoặc `query`; lọc categoryId, khoảng giá, cpu, gpu, ram, storage, screen; sort và page/size. Chi tiết có thông tin cấu hình, ảnh và sản phẩm cùng danh mục trừ chính nó. `GET /api/products` và `/api/search` dùng cùng logic. Giữ thứ tự sort, bộ lọc và null handling theo `sql/functions/products.sql` cùng testcase tương ứng.

## F03 Giỏ hàng

Phải có JWT. GET giỏ trả items và tổng `sum(price * quantity)`. POST thêm sản phẩm; thêm lại cộng quantity ở SQL. PUT cập nhật quantity; quantity <= 0 xóa dòng. DELETE xóa cart item. Frontend hiển thị số lượng trên header là tổng quantity, cập nhật sau thay đổi. Hành vi hiện tại của PUT/DELETE dựa vào cartItemId và không kiểm tra sở hữu; đây là khiếm khuyết được whitebox ghi nhận, không được âm thầm mô tả thành bảo vệ quyền sở hữu.

## F04 Thanh toán

Hai đường đi: (a) `selectedCartItemIds` không rỗng, yêu cầu JWT; lọc các item thuộc giỏ user rồi tính tổng; (b) `buyNowProductId`, cho khách hoặc user, quantity mặc định 1. Thiếu cả hai thì 400; sản phẩm mua ngay không tồn tại thì 400. Tạo order, tạo từng order detail và giảm stock bằng `GREATEST(stock - quantity, 0)`. Nếu thanh toán từ giỏ, xóa các cart item ID đã chọn. `COD` đặt trạng thái `CHỜ XÁC NHẬN`; giá trị khác là `CHỜ THANH TOÁN`. Trả `orderId`, `total`, `paymentMethod`. Hiện tại không có transaction bao toàn bộ thao tác, không kiểm tra tồn kho và danh sách cart ID không khớp vẫn có thể tạo đơn tổng 0; testcase whitebox cần ghi nhận đúng hành vi này.

## F05 Hồ sơ và đơn hàng

GET/PUT `/api/profile` yêu cầu JWT, dùng userId từ token; GET không trả password. Tra cứu đơn bằng orderId + customerPhone đã trim: đúng trả orderId, sai trả 404. GET `/api/orders/{id}` trả đơn và details hoặc 404. Endpoint chi tiết hiện không yêu cầu xác thực hay kiểm tra số điện thoại; không mô tả là riêng tư khi dựng lại đúng bản hiện tại.

## F06 Admin

Mọi `/api/admin/*` yêu cầu JWT role ADMIN: chưa xác thực 401, role USER 403. Dashboard có doanh thu tháng hiện tại cho đơn `ĐÃ THANH TOÁN`/`HOÀN THÀNH`, thống kê số sản phẩm/danh mục/đơn/user, doanh thu đủ kỳ và 5 đơn gần nhất. Danh mục: list, save tạo khi id null/cập nhật khi có id, delete; xóa danh mục đang có sản phẩm bị FK chặn. Sản phẩm: save tạo/cập nhật cả bảng detail, delete (FK order detail có thể chặn). Đơn: tìm theo keyword/status/ngày, phân trang; PUT status nhận `newStatus` ưu tiên, fallback `status`. User: tìm và phân trang, đổi role, xóa; đơn hàng lịch sử có thể chặn xóa. Hiện tại không có state machine kiểm soát trạng thái/role; giữ đúng testcase hiện hữu.

## Quy tắc tái tạo giao diện

Sao chép đầy đủ các template và controller/service JS, CSS, asset, nội dung thông báo, form, filter, pagination, modal và điều hướng từ `wwwroot/`. Giữ URL API tương đối để cùng origin. Một bản chỉ có backend hoặc chỉ có endpoint mà thiếu 14 route giao diện chưa hoàn thành dự án.
