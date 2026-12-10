# -*- coding: utf-8 -*-
"""
Thực thi toàn bộ 92 Test Cases Hộp trắng (WB_AUTH_001 .. WB_ADM_022) trên API .NET 8 thật
(đang chạy với DB lapzone_wb_test đã reset sạch bằng sql/full_setup_and_reset.sql).

Kết quả thực tế được lưu vào qa_tests/whitebox_results.json để tự động điền vào TestCase_WhiteBox.xlsx.
Chạy: python qa_tests/run_whitebox_tests.py [base_url]
"""
import sys, os, json, time, hmac, hashlib, base64
import urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "qa_tests"))
from whitebox_specs import WHITEBOX_TCS

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:5094"
JWT_KEY = "day-la-chuoi-bi-mat-toi-thieu-32-ky-tu-cho-hmacsha256"
OUT_JSON = os.path.join(ROOT, "qa_tests", "whitebox_results.json")

STATE = {}
RESULTS = {}


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def make_jwt(uid: int, role: str, iss: str = "LapZoneApi", exp_offset: int = 3600) -> str:
    h = b64u(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    p = b64u(json.dumps({
        "sub": str(uid),
        "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/nameidentifier": str(uid),
        "http://schemas.microsoft.com/ws/2008/06/identity/claims/role": role,
        "iss": iss,
        "aud": "LapZoneClient",
        "exp": int(time.time()) + exp_offset,
    }).encode())
    sig = b64u(hmac.new(JWT_KEY.encode(), f"{h}.{p}".encode(), hashlib.sha256).digest())
    return f"{h}.{p}.{sig}"


def req(method: str, path: str, body=None, token=None):
    url = BASE + path
    headers = {"Accept": "application/json"}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=10) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                j = json.loads(raw) if raw else None
            except Exception:
                j = None
            return resp.status, j, raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            j = json.loads(raw) if raw else None
        except Exception:
            j = None
        return e.code, j, raw


def record(tid: str, code: int, raw: str, ok: bool, detail: str):
    short_body = raw[:180].replace("\n", " ").replace("\r", "")
    RESULTS[tid] = {
        "status": "PASS" if ok else "FAIL",
        "http_code": code,
        "actual": f"[Chạy thực tế] HTTP {code}. {detail} | Body: {short_body}",
    }
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {tid:12} HTTP {code} — {detail}")


def cart_item_of(token: str, pid: int):
    _, j, _ = req("GET", "/api/cart", token=token)
    for it in (j or {}).get("items", []):
        if it.get("productId") == pid:
            return it
    return None


def main():
    # =========================================================================
    # MODULE 1: AUTH & JWT (WB_AUTH_001 .. WB_AUTH_016)
    # =========================================================================
    c, j, r = req("POST", "/api/auth/login", {"emailOrPhone": "taobattu@gmail.com", "password": "Abc123@"})
    if c == 200 and j:
        STATE["user_token"] = j["token"]
    record("WB_AUTH_001", c, r, c == 200 and j and j.get("role") == "USER" and j.get("userId") == 1,
           "Đăng nhập Email USER thành công, sinh JWT")

    c, j, r = req("POST", "/api/auth/login", {"emailOrPhone": "0900000001", "password": "Abc123@"})
    record("WB_AUTH_002", c, r, c == 200 and j and j.get("role") == "USER",
           "Khớp nhánh OR u.phone = p_value")

    c, j, r = req("POST", "/api/auth/login", {"emailOrPhone": "Admin@gmail.com", "password": "Abc123@"})
    if c == 200 and j:
        STATE["admin_token"] = j["token"]
    record("WB_AUTH_003", c, r, c == 200 and j and j.get("role") == "ADMIN" and j.get("userId") == 2,
           "Đăng nhập ADMIN thành công, claim Role='ADMIN'")

    c, j, r = req("POST", "/api/auth/login", {"emailOrPhone": "wb_notfound@gmail.com", "password": "Abc123@"})
    record("WB_AUTH_004", c, r, c == 401 and j and j.get("message") == "Sai tài khoản hoặc mật khẩu!",
           "Phủ nhánh short-circuit user == null")

    c, j, r = req("POST", "/api/auth/login", {"emailOrPhone": "taobattu@gmail.com", "password": "WrongPassword!"})
    record("WB_AUTH_005", c, r, c == 401 and j and j.get("message") == "Sai tài khoản hoặc mật khẩu!",
           "Phủ nhánh !BCrypt.Verify")

    c, j, r = req("POST", "/api/auth/login", {"emailOrPhone": "TAOBATTU@GMAIL.COM", "password": "Abc123@"})
    record("WB_AUTH_006", c, r, c == 401,
           "Xác nhận toán tử '=' phân biệt hoa thường trả 401 (ghi nhận khiếm khuyết)")

    c, j, r = req("POST", "/api/auth/register", {
        "fullName": "WB Mismatch", "email": "wb_mis@gmail.com", "phone": "0931000001",
        "password": "Abc123@", "confirmPassword": "Diff123@", "address": "HN"
    })
    record("WB_AUTH_007", c, r, c == 400 and j and "không khớp" in j.get("message", ""),
           "Phủ nhánh catch(ArgumentException)")

    c, j, r = req("POST", "/api/auth/register", {
        "fullName": "WB Dup Email", "email": "taobattu@gmail.com", "phone": "0931000002",
        "password": "Abc123@", "confirmPassword": "Abc123@", "address": "HN"
    })
    record("WB_AUTH_008", c, r, c == 400 and j and "đã tồn tại" in j.get("message", ""),
           "Phủ nhánh EXISTS email=p -> catch(InvalidOperationException)")

    c, j, r = req("POST", "/api/auth/register", {
        "fullName": "WB Dup Phone", "email": "wb_uniq_phone@gmail.com", "phone": "0900000001",
        "password": "Abc123@", "confirmPassword": "Abc123@", "address": "HN"
    })
    record("WB_AUTH_009", c, r, c == 400 and j and "đã tồn tại" in j.get("message", ""),
           "Phủ nhánh EXISTS phone=p -> catch(InvalidOperationException)")

    c, j, r = req("POST", "/api/auth/register", {
        "fullName": "WB New User", "email": "wb_new01@gmail.com", "phone": "0931000010",
        "password": "Password123@", "confirmPassword": "Password123@", "address": "Hà Nội"
    })
    if c == 200 and j:
        STATE["new_uid"] = j.get("userId")
    record("WB_AUTH_010", c, r, c == 200 and j and j.get("userId", 0) > 2,
           f"Đăng ký happy path thành công, userId={j.get('userId') if j else None}")

    c, j, r = req("POST", "/api/auth/login", {"emailOrPhone": None, "password": None})
    record("WB_AUTH_011", c, r, c == 400,
           "ASP.NET Core chặn non-nullable = null ở tầng Model Binding")

    c, j, r = req("GET", "/api/profile")
    record("WB_AUTH_012", c, r, c == 401, "Chặn truy cập [Authorize] khi thiếu Header Authorization")

    c, j, r = req("GET", "/api/profile", token=make_jwt(1, "USER", "LapZoneApi", -600))
    record("WB_AUTH_013", c, r, c == 401, "ValidateLifetime=true chặn JWT hết hạn")

    c, j, r = req("GET", "/api/profile", token=make_jwt(1, "USER", "EvilIssuer", 3600))
    record("WB_AUTH_014", c, r, c == 401, "ValidateIssuer=true chặn JWT sai Issuer")

    c, j, r = req("GET", "/api/admin/dashboard/stats", token=STATE["user_token"])
    record("WB_AUTH_015", c, r, c == 403, "Policy AdminOnly chặn role='USER' với 403")

    c, j, r = req("GET", "/api/admin/dashboard/revenue", token=STATE["admin_token"])
    record("WB_AUTH_016", c, r, c == 200 and j and "revenue" in j,
           "Policy AdminOnly cho phép role='ADMIN' truy cập")

    # =========================================================================
    # MODULE 2: PRODUCTS & CATEGORIES (WB_PROD_001 .. WB_PROD_020)
    # =========================================================================
    c, j, r = req("GET", "/api/categories")
    record("WB_PROD_001", c, r, c == 200 and isinstance(j, list) and len(j) == 7,
           f"Trả đúng {len(j) if isinstance(j, list) else 0} danh mục")

    c, j, r = req("GET", "/api/products/1")
    rel = (j or {}).get("relatedProducts", [])
    record("WB_PROD_002", c, r, c == 200 and j and j.get("product", {}).get("id") == 1 and 0 < len(rel) <= 4 and all(x["id"] != 1 for x in rel),
           f"Trả product id=1 và {len(rel)} relatedProducts cùng danh mục")

    c, j, r = req("GET", "/api/products/99999")
    record("WB_PROD_003", c, r, c == 404, "Phủ nhánh product == null -> NotFound 404")

    c, j, r = req("GET", "/api/products/abc")
    record("WB_PROD_004", c, r, c == 404, "Route constraint {id:int} không khớp 'abc' -> 404")

    c, j, r = req("GET", "/api/search?keyword=Dell")
    prods = (j or {}).get("products", [])
    record("WB_PROD_005", c, r, c == 200 and len(prods) > 0,
           f"Route /api/search + keyword=Dell trả {len(prods)} SP")

    c, j, r = req("GET", "/api/products?query=MacBook")
    prods = (j or {}).get("products", [])
    record("WB_PROD_006", c, r, c == 200 and len(prods) > 0,
           f"Nhánh fallback sang query=MacBook trả {len(prods)} SP")

    c, j, r = req("GET", "/api/products?keyword=Dell&query=MacBook")
    prods = (j or {}).get("products", [])
    record("WB_PROD_007", c, r, c == 200 and len(prods) > 0 and all("dell" in p["name"].lower() for p in prods),
           f"keyword ưu tiên hơn query, trả {len(prods)} SP Dell")

    c, j, r = req("GET", "/api/products?keyword=Chi%20Ti%E1%BA%BFt%20C%E1%BA%A5u%20H%C3%ACnh")
    prods = (j or {}).get("products", [])
    record("WB_PROD_008", c, r, c == 200 and len(prods) > 0,
           f"Phủ nhánh OR pd.more_info ILIKE, trả {len(prods)} SP")

    c, j, r = req("GET", "/api/products?categoryId=1")
    prods = (j or {}).get("products", [])
    record("WB_PROD_009", c, r, c == 200 and len(prods) > 0 and all(p["categoryId"] == 1 for p in prods),
           f"Lọc categoryId=1 trả {len(prods)} SP Acer")

    c, j, r = req("GET", "/api/products?minPrice=22990000&maxPrice=22990000")
    prods = (j or {}).get("products", [])
    record("WB_PROD_010", c, r, c == 200 and len(prods) == 4 and all(p["price"] == 22990000 for p in prods),
           f"Biên giá min=max=22990000 trả đúng {len(prods)} SP")

    c, j, r = req("GET", "/api/products?cpu=i7")
    prods = (j or {}).get("products", [])
    record("WB_PROD_011", c, r, c == 200 and len(prods) > 0, f"Lọc cpu=i7 trả {len(prods)} SP")

    c, j, r = req("GET", "/api/products?gpu=RTX%204060")
    prods = (j or {}).get("products", [])
    record("WB_PROD_012", c, r, c == 200 and len(prods) > 0, f"Lọc gpu=RTX 4060 trả {len(prods)} SP")

    c, j, r = req("GET", "/api/products?ram=32GB")
    prods = (j or {}).get("products", [])
    record("WB_PROD_013", c, r, c == 200 and len(prods) > 0, f"Lọc ram=32GB trả {len(prods)} SP")

    c, j, r = req("GET", "/api/products?storage=1TB&screen=OLED")
    prods = (j or {}).get("products", [])
    record("WB_PROD_014", c, r, c == 200 and len(prods) > 0, f"Lọc storage=1TB & screen=OLED trả {len(prods)} SP")

    c, j, r = req("GET", "/api/products")
    prods = (j or {}).get("products", [])
    ids = [p["id"] for p in prods]
    record("WB_PROD_015", c, r, c == 200 and len(prods) == 12 and j["totalElements"] == 40 and j["totalPages"] == 4 and ids == sorted(ids, reverse=True),
           f"Mặc định newest, size=12, totalElements={j['totalElements']}, totalPages={j['totalPages']}")

    c, j, r = req("GET", "/api/products?sort=price_asc&size=10")
    prices = [p["price"] for p in (j or {}).get("products", [])]
    record("WB_PROD_016", c, r, c == 200 and len(prices) == 10 and prices == sorted(prices),
           "CASE WHEN price_asc sắp xếp giá tăng dần")

    c, j, r = req("GET", "/api/products?sort=price_desc&size=10")
    prices = [p["price"] for p in (j or {}).get("products", [])]
    record("WB_PROD_017", c, r, c == 200 and len(prices) == 10 and prices == sorted(prices, reverse=True),
           "CASE WHEN price_desc sắp xếp giá giảm dần")

    c, j, r = req("GET", "/api/products?sort=unknown_sort")
    record("WB_PROD_018", c, r, c == 200 and len((j or {}).get("products", [])) == 12,
           "Phủ nhánh cả 3 CASE WHEN đều NULL -> vẫn trả 200 OK")

    c, j, r = req("GET", "/api/products?keyword=WB_NO_MATCH_9999")
    record("WB_PROD_019", c, r, c == 200 and j["totalElements"] == 0 and j["products"] == [],
           "Phủ nhánh rows.Count == 0 -> totalElements=0")

    c, j, r = req("GET", "/api/products?page=5&size=7")
    record("WB_PROD_020", c, r, c == 200 and j["totalPages"] == 6 and len(j["products"]) == 5,
           "Math.Ceiling(40/7.0)=6, trang cuối có 5 SP")

    # =========================================================================
    # MODULE 3: CART & CHECKOUT (WB_CART_001 .. WB_CART_022)
    # =========================================================================
    utok = STATE["user_token"]
    c, j, r = req("GET", "/api/cart", token=utok)
    record("WB_CART_001", c, r, c == 200 and j["items"] == [] and j["total"] == 0,
           "Giỏ hàng trống -> items=[], total=0")

    c, j, r = req("POST", "/api/cart/add", {"productId": 101, "quantity": 2}, token=utok)
    it101 = cart_item_of(utok, 101)
    STATE["ci_101"] = it101["id"] if it101 else 0
    record("WB_CART_002", c, r, c == 200 and it101 and it101["quantity"] == 2,
           f"Nhánh ELSE INSERT sp_add_to_cart -> ci_101={STATE['ci_101']}, qty=2")

    c, j, r = req("POST", "/api/cart/add", {"productId": 101, "quantity": 1}, token=utok)
    it101 = cart_item_of(utok, 101)
    record("WB_CART_003", c, r, c == 200 and it101 and it101["quantity"] == 3,
           "Nhánh IF UPDATE sp_add_to_cart -> cộng dồn qty từ 2 lên 3")

    c, j, r = req("POST", "/api/cart/add", {"productId": 1, "quantity": 99}, token=utok)
    it1 = cart_item_of(utok, 1)
    STATE["ci_1"] = it1["id"] if it1 else 0
    record("WB_CART_004", c, r, c == 200 and it1 and it1["quantity"] == 2,
           "LEAST(99, stock=2) kẹp quantity=2")

    c, j, r = req("GET", "/api/cart", token=utok)
    record("WB_CART_005", c, r, c == 200 and len(j["items"]) == 2 and j["total"] > 0,
           f"GetCartAsync Sum trên 2 SP = {j['total']}")

    c, j, r = req("PUT", "/api/cart/update", {"cartItemId": STATE["ci_101"], "quantity": 4}, token=utok)
    it101 = cart_item_of(utok, 101)
    record("WB_CART_006", c, r, c == 200 and it101 and it101["quantity"] == 4,
           "sp_update_cart_quantity nhánh UPDATE -> qty=4")

    c, j, r = req("PUT", "/api/cart/update", {"cartItemId": STATE["ci_1"], "quantity": 500}, token=utok)
    it1 = cart_item_of(utok, 1)
    record("WB_CART_007", c, r, c == 200 and it1 and it1["quantity"] == 2,
           "sp_update_cart_quantity LEAST(500, 2) = 2")

    c, j, r = req("PUT", "/api/cart/update", {"cartItemId": STATE["ci_1"], "quantity": 0}, token=utok)
    it1 = cart_item_of(utok, 1)
    record("WB_CART_008", c, r, c == 200 and it1 is None,
           "sp_update_cart_quantity nhánh <= 0 tự động DELETE & RETURN")

    c, j, r = req("DELETE", f"/api/cart/{STATE['ci_101']}", token=utok)
    it101 = cart_item_of(utok, 101)
    record("WB_CART_009", c, r, c == 200 and it101 is None,
           "CartController.Remove -> sp_remove_cart_item xóa thành công")

    # Checkout Basis Paths
    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "Guest", "customerPhone": "0901112223", "address": "HN",
        "paymentMethod": "COD", "selectedCartItemIds": [1]
    })
    record("WB_CART_010", c, r, c == 401, "Basis Path 1: selectedCartItemIds không JWT -> 401")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "WB Zero Loop", "customerPhone": "0900000001", "address": "HN",
        "paymentMethod": "COD", "selectedCartItemIds": [999999]
    }, token=utok)
    record("WB_CART_011", c, r, c == 200 and j and j.get("total") == 0,
           "Basis Path 2: foreach 0 vòng lặp -> tạo đơn total=0")

    # Setup 1 item in cart for Path 3
    req("POST", "/api/cart/add", {"productId": 101, "quantity": 1}, token=utok)
    ci1 = cart_item_of(utok, 101)["id"]
    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "User Seed", "customerPhone": "0900000001", "address": "HN",
        "paymentMethod": "COD", "selectedCartItemIds": [ci1]
    }, token=utok)
    record("WB_CART_012", c, r, c == 200 and j and j.get("total", 0) > 0 and cart_item_of(utok, 101) is None,
           f"Basis Path 3: foreach 1 vòng (COD), orderId={j.get('orderId') if j else None}, đã xóa cart item")

    # Setup 2 items in cart for Path 4
    req("POST", "/api/cart/add", {"productId": 101, "quantity": 1}, token=utok)
    req("POST", "/api/cart/add", {"productId": 102, "quantity": 1}, token=utok)
    ci2a = cart_item_of(utok, 101)["id"]
    ci2b = cart_item_of(utok, 102)["id"]
    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "User Seed", "customerPhone": "0900000001", "address": "HN",
        "paymentMethod": "BANK", "selectedCartItemIds": [ci2a, ci2b]
    }, token=utok)
    record("WB_CART_013", c, r, c == 200 and j and j.get("paymentMethod") == "BANK" and cart_item_of(utok, 101) is None,
           f"Basis Path 4: foreach N=2 vòng (BANK), orderId={j.get('orderId') if j else None}")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "Guest", "customerPhone": "0901112223", "address": "HN",
        "paymentMethod": "COD", "buyNowProductId": 99999, "buyNowQuantity": 1
    })
    record("WB_CART_014", c, r, c == 400 and j and "không tồn tại" in j.get("message", ""),
           "Basis Path 5: buyNowProductId không tồn tại -> 400")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "Le Van A", "customerPhone": "0901234567", "address": "123 Cầu Giấy, HN",
        "paymentMethod": "COD", "buyNowProductId": 102, "buyNowQuantity": 2
    })
    if c == 200 and j:
        STATE["order_id"] = j["orderId"]
    record("WB_CART_015", c, r, c == 200 and j and j.get("orderId", 0) > 0,
           f"Basis Path 6a: Mua ngay Guest qty=2, orderId={STATE.get('order_id')}")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "User Seed", "customerPhone": "0900000001", "address": "HN",
        "paymentMethod": "BANK", "buyNowProductId": 117, "buyNowQuantity": None
    }, token=utok)
    record("WB_CART_016", c, r, c == 200 and j and j.get("orderId", 0) > 0,
           "Basis Path 6b: BuyNowQuantity ?? 1 mặc định = 1 và gắn userId=1")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "Guest", "customerPhone": "0901112223", "address": "HN",
        "paymentMethod": "COD"
    })
    record("WB_CART_017", c, r, c == 400 and j and "Không có sản phẩm" in j.get("message", ""),
           "Basis Path 7: Không có giỏ lẫn buyNow -> nhánh else 400")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "Guest", "customerPhone": "0901112223", "address": "HN",
        "paymentMethod": "COD", "selectedCartItemIds": []
    })
    record("WB_CART_018", c, r, c == 400, "Pattern { Count: > 0 } = False với mảng rỗng [] -> 400")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "WB Floor", "customerPhone": "0901112223", "address": "HN",
        "paymentMethod": "COD", "buyNowProductId": 109, "buyNowQuantity": 10
    })
    _, p109, _ = req("GET", "/api/products/109")
    record("WB_CART_019", c, r, c == 200 and p109 and p109["product"]["stock"] == 0,
           "GREATEST(3 - 10, 0) kẹp stock SP 109 về 0")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "WB Catch", "customerPhone": "0123456789012345678912345", "address": "HN",
        "paymentMethod": "COD", "buyNowProductId": 102, "buyNowQuantity": 1
    })
    record("WB_CART_020", c, r, c == 400 and j and "Có lỗi xảy ra" in j.get("message", ""),
           "Phủ nhánh catch(Exception) thứ 3 trong CheckoutController (PostgresException 22001)")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": None, "customerPhone": "0901234567", "address": "HN",
        "paymentMethod": "COD", "buyNowProductId": 102, "buyNowQuantity": 1
    })
    record("WB_CART_021", c, r, c == 400, "Model Binding chặn customerName=null -> 400")

    c, j, r = req("POST", "/api/checkout/process", {
        "customerName": "WB Else Pay", "customerPhone": "0901234567", "address": "HN",
        "paymentMethod": "VNPAY", "buyNowProductId": 103, "buyNowQuantity": 1
    })
    oid_vp = (j or {}).get("orderId")
    _, od_vp, _ = req("GET", f"/api/orders/{oid_vp}") if oid_vp else (0, None, "")
    record("WB_CART_022", c, r, c == 200 and od_vp and od_vp.get("status") == "CHỜ THANH TOÁN",
           "Nhánh ELSE của sp_create_order gán status='CHỜ THANH TOÁN'")

    # =========================================================================
    # MODULE 4: PROFILE & ORDERS (WB_ORD_001 .. WB_ORD_012)
    # =========================================================================
    atok = STATE["admin_token"]
    c, j, r = req("GET", "/api/profile", token=utok)
    record("WB_ORD_001", c, r, c == 200 and j and j.get("id") == 1 and "password" not in j,
           "GetProfile nhánh user != null, ẩn password ([JsonIgnore])")

    # Setup deleted user token
    _, reg_d, _ = req("POST", "/api/auth/register", {
        "fullName": "WB Del User", "email": "wb_del_u@gmail.com", "phone": "0931000099",
        "password": "Abc123@", "confirmPassword": "Abc123@", "address": "HN"
    })
    _, log_d, _ = req("POST", "/api/auth/login", {"emailOrPhone": "wb_del_u@gmail.com", "password": "Abc123@"})
    del_tok = log_d["token"]
    req("DELETE", f"/api/admin/users/{reg_d['userId']}", token=atok)

    c, j, r = req("GET", "/api/profile", token=del_tok)
    record("WB_ORD_002", c, r, c == 404, "GetProfile nhánh user == null -> 404 NotFound")

    c, j, r = req("PUT", "/api/profile", {
        "fullName": "User Seed WB", "phone": "0900000001", "address": "456 Nguyễn Trãi, Hà Nội"
    }, token=utok)
    record("WB_ORD_003", c, r, c == 200 and j and j.get("success") is True,
           "UpdateProfile happy path -> 200 OK")

    c, j, r = req("PUT", "/api/profile", {"fullName": "User Seed", "phone": None, "address": None}, token=utok)
    record("WB_ORD_004", c, r, c == 200 and j and j.get("success") is True,
           "UpdateProfile nullable Phone?=null & Address?=null -> 200 OK")
    # Restore user 1 phone
    req("PUT", "/api/profile", {"fullName": "User Seed", "phone": "0900000001", "address": "123 Đường Láng, Hà Nội"}, token=utok)

    c, j, r = req("PUT", "/api/profile", {"fullName": "Ghost", "phone": "0939998887", "address": "HN"}, token=del_tok)
    record("WB_ORD_005", c, r, c == 200 and j and j.get("success") is True,
           "sp_update_profile UPDATE 0 dòng vẫn trả 200 OK (ghi nhận khiếm khuyết)")

    oid = STATE["order_id"]
    c, j, r = req("POST", "/api/orders/lookup", {"orderId": oid, "customerPhone": "0901234567"})
    record("WB_ORD_006", c, r, c == 200 and j and j.get("orderId") == oid,
           f"OrderService.LookupAsync khớp orderId={oid} & SĐT")

    c, j, r = req("POST", "/api/orders/lookup", {"orderId": oid, "customerPhone": "  0901234567  "})
    record("WB_ORD_007", c, r, c == 200 and j and j.get("orderId") == oid,
           "customerPhone.Trim() loại bỏ khoảng trắng thành công")

    c, j, r = req("POST", "/api/orders/lookup", {"orderId": 99999, "customerPhone": "0901234567"})
    record("WB_ORD_008", c, r, c == 404, "Phủ nhánh short-circuit order == null -> catch(KeyNotFoundException) 404")

    c, j, r = req("POST", "/api/orders/lookup", {"orderId": oid, "customerPhone": "0999999999"})
    record("WB_ORD_009", c, r, c == 404, "Phủ nhánh vế phải OR CustomerPhone != Trim() -> 404")

    c, j, r = req("GET", f"/api/orders/{oid}")
    record("WB_ORD_010", c, r, c == 200 and j and j.get("id") == oid and len(j.get("details", [])) > 0,
           f"OrderService.GetDetailAsync trả đơn {oid} kèm {len(j['details'])} details")

    c, j, r = req("GET", "/api/orders/99999")
    record("WB_ORD_011", c, r, c == 404, "OrderService.GetDetailAsync nhánh order == null -> 404")

    c, j, r = req("GET", "/api/orders/abc")
    record("WB_ORD_012", c, r, c == 400, "Route {id} với 'abc' -> model binding trả 400")

    # =========================================================================
    # MODULE 5: ADMIN (WB_ADM_001 .. WB_ADM_022)
    # =========================================================================
    c, j, r = req("GET", "/api/admin/dashboard/revenue", token=atok)
    record("WB_ADM_001", c, r, c == 200 and j and j.get("revenue") == 0,
           f"sp_current_month_revenue COALESCE(NULL, 0) = {j.get('revenue') if j else None}")

    c, j, r = req("GET", "/api/admin/dashboard/stats", token=atok)
    record("WB_ADM_002", c, r, c == 200 and j and all(k in j for k in ("productCount", "categoryCount", "orderCount", "userCount", "revenue", "recentOrders")),
           "AdminDashboardController.GetStats trả đủ 6 trường thống kê")

    # Mark order_id as HOÀN THÀNH to cover revenue > 0
    req("PUT", "/api/admin/orders/status", {"orderId": oid, "newStatus": "HOÀN THÀNH"}, token=atok)
    c, j, r = req("GET", "/api/admin/dashboard/revenue", token=atok)
    record("WB_ADM_003", c, r, c == 200 and j and j.get("revenue", 0) > 0,
           f"sp_current_month_revenue SUM > 0 = {j.get('revenue') if j else None}")

    c, j, r = req("GET", "/api/admin/categories", token=atok)
    record("WB_ADM_004", c, r, c == 200 and isinstance(j, list) and len(j) == 7,
           "AdminCategoryController.GetAll trả 7 danh mục")

    c, j, r = req("POST", "/api/admin/categories/save", {"id": None, "name": "WB Category New"}, token=atok)
    STATE["cat_id"] = (j or {}).get("id")
    record("WB_ADM_005", c, r, c == 200 and j and j.get("id", 0) > 7,
           f"sp_save_category nhánh IF p_id IS NULL -> tạo cat_id={STATE['cat_id']}")

    c, j, r = req("POST", "/api/admin/categories/save", {"id": STATE["cat_id"], "name": "WB Category Updated"}, token=atok)
    record("WB_ADM_006", c, r, c == 200 and j and j.get("id") == STATE["cat_id"],
           "sp_save_category nhánh ELSE UPDATE thành công")

    c, j, r = req("POST", "/api/admin/categories/save", {"id": None, "name": "Acer"}, token=atok)
    record("WB_ADM_007", c, r, c == 400 and j and j.get("success") is False,
           "AdminCategoryController.Save phủ nhánh catch(Exception) 23505")

    c, j, r = req("DELETE", f"/api/admin/categories/{STATE['cat_id']}", token=atok)
    record("WB_ADM_008", c, r, c == 200 and j and j.get("success") is True,
           "AdminCategoryController.Delete nhánh try thành công")

    c, j, r = req("DELETE", "/api/admin/categories/1", token=atok)
    record("WB_ADM_009", c, r, c == 400 and j and j.get("success") is False,
           "AdminCategoryController.Delete phủ nhánh catch FK 23503")

    c, j, r = req("POST", "/api/admin/products/save", {
        "id": None, "name": "WB Laptop New", "price": 25000000, "stock": 10,
        "image": "assets/wb.jpg", "categoryId": 1, "cpu": "Core i7", "ram": "16GB", "storage": "512GB"
    }, token=atok)
    STATE["prod_id"] = (j or {}).get("id")
    record("WB_ADM_010", c, r, c == 200 and j and j.get("id", 0) > 118,
           f"AdminProductController.Save nhánh CreateAsync -> prod_id={STATE['prod_id']}")

    c, j, r = req("POST", "/api/admin/products/save", {
        "id": STATE["prod_id"], "name": "WB Laptop Updated", "price": 26000000, "stock": 15,
        "image": "assets/wb.jpg", "categoryId": 1, "cpu": "Core i9", "ram": "32GB", "storage": "1TB"
    }, token=atok)
    record("WB_ADM_011", c, r, c == 200 and j and j.get("id") == STATE["prod_id"],
           "AdminProductController.Save nhánh UpdateAsync + ON CONFLICT DO UPDATE")

    c, j, r = req("POST", "/api/admin/products/save", {
        "id": None, "name": "WB Bad Cat", "price": 15000000, "stock": 5, "categoryId": 99999
    }, token=atok)
    record("WB_ADM_012", c, r, c == 400 and j and j.get("success") is False,
           "AdminProductController.Save phủ nhánh catch(Exception) FK")

    c, j, r = req("DELETE", f"/api/admin/products/{STATE['prod_id']}", token=atok)
    record("WB_ADM_013", c, r, c == 200 and j and j.get("success") is True,
           "AdminProductController.Delete nhánh try thành công")

    c, j, r = req("DELETE", "/api/admin/products/102", token=atok)
    record("WB_ADM_014", c, r, c == 400 and j and j.get("success") is False,
           "AdminProductController.Delete phủ nhánh catch FK order_details")

    c, j, r = req("GET", "/api/admin/orders?page=0&size=15", token=atok)
    record("WB_ADM_015", c, r, c == 200 and j and j.get("totalElements", 0) > 0,
           f"AdminOrderController.Search nhánh endDate.HasValue=False, total={j['totalElements']}")

    c, j, r = req("GET", "/api/admin/orders?keyword=0901234567&status=HO%C3%80N%20TH%C3%80NH&startDate=2025-01-01&endDate=2027-12-31", token=atok)
    record("WB_ADM_016", c, r, c == 200 and j and j.get("totalElements", 0) >= 1,
           f"AdminOrderController.Search phủ endDate.HasValue=True & cả 4 bộ lọc SQL")

    c, j, r = req("GET", "/api/admin/orders?keyword=WB_NO_ORDER_9999", token=atok)
    record("WB_ADM_017", c, r, c == 200 and j and j.get("totalElements") == 0 and j.get("orders") == [],
           "OrderRepository.SearchPagedAsync nhánh rows.Count == 0")

    c, j, r = req("PUT", "/api/admin/orders/status", {"orderId": oid, "newStatus": "ĐANG GIAO"}, token=atok)
    record("WB_ADM_018", c, r, c == 200 and j and j.get("success") is True,
           "AdminOrderController.UpdateStatus nhánh !IsNullOrEmpty(NewStatus) = True")

    c, j, r = req("PUT", "/api/admin/orders/status", {"orderId": oid, "status": "HOÀN THÀNH"}, token=atok)
    record("WB_ADM_019", c, r, c == 200 and j and j.get("success") is True,
           "AdminOrderController.UpdateStatus nhánh fallback sang dto.Status")

    c, j, r = req("GET", "/api/admin/users?keyword=taobattu&page=0&size=15", token=atok)
    # Also trigger rows.Count == 0 branch in UserRepository.SearchPagedAsync
    c0, j0, _ = req("GET", "/api/admin/users?keyword=WB_NO_USER_9999&page=0&size=15", token=atok)
    record("WB_ADM_020", c, r, c == 200 and j and len(j.get("users", [])) >= 1 and c0 == 200 and j0["totalElements"] == 0,
           "UserRepository.SearchPagedAsync phủ cả 2 nhánh rows.Count > 0 và == 0")

    # UpdateRole + Delete try branch on newly registered user
    temp_uid = STATE.get("new_uid")
    req("PUT", "/api/admin/users/role", {"userId": temp_uid, "role": "USER"}, token=atok)
    c, j, r = req("DELETE", f"/api/admin/users/{temp_uid}", token=atok)
    record("WB_ADM_021", c, r, c == 200 and j and j.get("success") is True,
           f"AdminUserController.UpdateRole + Delete nhánh try thành công cho userId={temp_uid}")

    c, j, r = req("DELETE", "/api/admin/users/1", token=atok)
    record("WB_ADM_022", c, r, c == 400 and j and j.get("success") is False,
           "AdminUserController.Delete phủ nhánh catch FK orders.user_id")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=2)

    passed = sum(1 for v in RESULTS.values() if v["status"] == "PASS")
    failed = sum(1 for v in RESULTS.values() if v["status"] == "FAIL")
    print(f"\n=== SUMMARY: {passed}/{len(WHITEBOX_TCS)} PASS, {failed} FAIL ===")
    sys.exit(0 if failed == 0 and passed == len(WHITEBOX_TCS) else 1)


if __name__ == "__main__":
    main()
