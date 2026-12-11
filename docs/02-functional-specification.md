# 02. Đặc tả chức năng và luồng nghiệp vụ

## Vai trò và màn hình

| Vai trò | Quyền | Màn hình |
|---|---|---|
| Khách | Duyệt/tìm sản phẩm, đăng ký/đăng nhập, mua ngay, tra cứu đơn | Trang chủ, chi tiết, đăng nhập, đăng ký, checkout, tra cứu/chi tiết đơn |
| USER | Quyền khách + giỏ, checkout giỏ, hồ sơ | Giỏ, checkout, hồ sơ |
| ADMIN | Quyền user + quản trị | Dashboard, danh mục, sản phẩm, đơn hàng, người dùng |

Route SPA: `#!/`, `#!/products/:id`, `#!/cart`, `#!/checkout`, `#!/login`, `#!/register`, `#!/profile`, `#!/orders/lookup`, `#!/orders/:id`, `#!/admin/dashboard`, `#!/admin/categories`, `#!/admin/products`, `#!/admin/orders`, `#!/admin/users`. Route lạ về trang chủ. Header có logo, thanh tìm kiếm, link danh mục, đăng nhập/đăng xuất, tên user, số lượng hàng trong giỏ; admin có menu quản trị. Footer có liên hệ, chính sách, mạng xã hội. Responsive trên desktop/mobile. Ngôn ngữ UI tiếng Việt, giá định dạng VND.

## F01. Tài khoản

Đăng ký: form họ tên, email, số điện thoại, mật khẩu, xác nhận, địa chỉ tùy chọn. Bắt buộc tên/email/phone/password; email đúng định dạng; phone 10–11 số; password tối thiểu 8 ký tự; xác nhận trùng. Email chuẩn hóa trim + lowercase trước khi lưu, phone trim. Email/phone trùng trả 400. Hash BCrypt. Thành công báo và chuyển login. Login bằng email hoặc phone + password; sai trả 401 với thông báo chung. Đúng trả JWT chứa user ID và role, lưu `jwt_token`, `user_role`, `full_name`, `user_id` vào localStorage; chuyển trang trước đó hoặc trang chủ. Interceptor gắn token cho API cần xác thực; 401 do token hết hạn xóa trạng thái và chuyển login. Logout xóa bốn key và chuyển login. Không gửi hash về trình duyệt.

## F02. Danh mục và sản phẩm

Trang chủ hiển thị danh mục, danh sách sản phẩm (ảnh, tên, giá, stock, nút xem/mua), ô tìm kiếm, filter category, min/max price, CPU/GPU/RAM/storage/screen, sort mới nhất/giá tăng/giá giảm, phân trang. `keyword` ưu tiên `query`; tìm không phân biệt hoa thường trong tên và mô tả. Kết quả trống có empty state. Chi tiết: ảnh chính và gallery, cấu hình đầy đủ, giá/stock, số lượng, nút thêm giỏ và mua ngay, tối đa 4 sản phẩm liên quan cùng danh mục. Stock 0 vô hiệu hóa mua.

## F03. Giỏ

Chỉ USER/ADMIN đăng nhập mới dùng. Thêm sản phẩm hợp lệ với quantity >= 1; nếu đã có dòng cùng product thì cộng, giới hạn ở stock. GET giỏ trả giá hiện hành, line subtotal và tổng `Σ price*quantity`; header đếm tổng quantity. Cập nhật quantity >0 giới hạn stock; quantity 0 xóa; DELETE xóa item. Mỗi thao tác sửa/xóa phải xác minh item thuộc user lấy từ JWT; item của người khác trả 404/403 và không đổi DB. Product không tồn tại hoặc stock 0 trả 400/404 rõ ràng. UI cho chọn từng item để checkout, cập nhật tổng được chọn.

## F04. Thanh toán

Hai nguồn: (A) danh sách `selectedCartItemIds` không rỗng, bắt buộc JWT, tất cả item phải thuộc user; (B) `buyNowProductId` và `buyNowQuantity` (mặc định 1), khách có thể mua. Không được gửi cả hai nguồn hoặc không có nguồn; trả 400. Tên/phone/address bắt buộc; paymentMethod chỉ `COD` hoặc `BANK`. Kiểm tra quantity >=1, stock đủ, tổng >0. Trong **một transaction DB**: khóa product rows, tạo order, tạo details với giá snapshot, trừ stock, xóa đúng cart items đã chọn, commit; lỗi rollback toàn bộ. COD → `CHỜ XÁC NHẬN`, BANK → `CHỜ THANH TOÁN`. Trả orderId/total/paymentMethod. UI cho nhập thông tin giao hàng, chọn phương thức, xem tóm tắt và chuyển chi tiết đơn sau thành công. Không tích hợp cổng thanh toán thật; BANK chỉ ghi nhận chờ thanh toán.

## F05. Hồ sơ và đơn

GET/PUT profile chỉ cho JWT của chính user; cập nhật họ tên, phone, address; không cho sửa email/role qua endpoint này. Tra cứu đơn công khai bằng orderId + customerPhone: so khớp phone sau trim; sai hoặc không có đơn trả 404. Chi tiết đơn chỉ xem khi có JWT của chủ đơn/admin **hoặc** vé tra cứu ngắn hạn trả từ lookup; khách mua không tài khoản được xem qua vé đó. Không để GET orderId đơn thuần lộ PII. Chi tiết hiển thị trạng thái, khách/địa chỉ, các dòng, tổng và phương thức.

## F06. Quản trị

Mọi `/api/admin/*` yêu cầu JWT role ADMIN; chưa đăng nhập 401, USER 403. Dashboard có số sản phẩm/danh mục/đơn/user, tổng doanh thu của đơn `ĐÃ THANH TOÁN`/`HOÀN THÀNH`, doanh thu tháng hiện tại và 5 đơn gần nhất. Danh mục: list, tạo, sửa, xóa; tên unique; danh mục có sản phẩm không xóa được và trả 400. Sản phẩm: tạo/sửa thông tin chính và cấu hình chi tiết, ảnh, xóa; sản phẩm đã có order details không xóa được và trả 400. Đơn: tìm keyword (mã, tên, phone), status, ngày bắt đầu/kết thúc bao gồm cuối ngày, phân trang; đổi trạng thái chỉ qua chuỗi `CHỜ XÁC NHẬN` → `ĐANG GIAO` → `HOÀN THÀNH` hoặc `CHỜ THANH TOÁN` → `ĐÃ THANH TOÁN` → `ĐANG GIAO` → `HOÀN THÀNH`; trạng thái hủy chỉ từ trạng thái chờ, có chính sách hoàn stock và test. User: tìm theo tên/email/phone, đổi USER/ADMIN, xóa; cấm tự xóa/tự hạ role admin đang đăng nhập, không xóa user có đơn lịch sử.

Quy định chính xác cho hủy đơn: từ `CHỜ XÁC NHẬN` hoặc `CHỜ THANH TOÁN` được chuyển `ĐÃ HỦY`; hoàn tồn kho đúng một lần trong transaction, rồi không cho chuyển trạng thái tiếp. Test cả hủy thành công và hủy lặp để tránh hoàn kho hai lần.

## Quy tắc lỗi và trải nghiệm

API lỗi trả JSON `{message,code}` nhất quán, không lộ stack trace/SQL. Validation 400, không xác thực 401, thiếu quyền 403, không tìm thấy 404, xung đột dữ liệu 409 khi thích hợp. Form hiển thị lỗi sát trường, trạng thái loading, thông báo thành công; không nuốt lỗi. UI gọi API cùng origin bằng URL `/api/...`.
