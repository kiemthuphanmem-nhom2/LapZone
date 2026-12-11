# -*- coding: utf-8 -*-
"""
Sinh trọn bộ Postman Collection Kiểm thử Hộp trắng (White-Box Testing) từ qa_tests/whitebox_specs.py
và TestCase_WhiteBox.xlsx.

Sinh ra 6 file trong thư mục postman/ (tách biệt hoàn toàn với bộ hộp đen):
  - postman/LapZoneAPI_WhiteBox_Full.postman_collection.json (92 TCs, 5 Modules)
  - postman/LapZoneAPI_WB_01_Auth_TaiKhoan.postman_collection.json (16 TCs)
  - postman/LapZoneAPI_WB_02_SanPham_DanhMuc.postman_collection.json (20 TCs)
  - postman/LapZoneAPI_WB_03_GioHang_ThanhToan.postman_collection.json (22 TCs)
  - postman/LapZoneAPI_WB_04_HoSo_DonHang.postman_collection.json (12 TCs)
  - postman/LapZoneAPI_WB_05_QuanTri_Admin.postman_collection.json (22 TCs)

Chạy: python qa_tests/build_whitebox_postman.py
"""
import os, sys, json, uuid
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "qa_tests"))
from whitebox_specs import MODULES, QUESTIONS, WHITEBOX_TCS

OUTD = os.path.join(ROOT, "postman")
SCHEMA = "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"

LIB = r"""var B = pm.variables.get('base_url') || 'http://localhost:5084';
function v(k) { return pm.collectionVariables.get(k) || pm.environment.get(k) || pm.variables.get(k) || ''; }
function setv(k, x) { pm.collectionVariables.set(k, String(x)); if (pm.environment && pm.environment.name) pm.environment.set(k, String(x)); }
function api(m, p, t, b, cb) {
  var h = { 'Accept': 'application/json', 'Content-Type': 'application/json' };
  if (t) h['Authorization'] = 'Bearer ' + v(t);
  var o = { url: B + p, method: m, header: h };
  if (b !== undefined) o.body = { mode: 'raw', raw: JSON.stringify(b) };
  pm.sendRequest(o, function (e, r) { var j = null; try { j = r.json(); } catch (x) {} cb(r ? r.code : 0, j, r); });
}
function b64u(w) { return CryptoJS.enc.Base64.stringify(w).replace(/=+$/, '').replace(/\+/g, '-').replace(/\//g, '_'); }
function makeJwt(uid, role, iss, expSec) {
  var h = b64u(CryptoJS.enc.Utf8.parse(JSON.stringify({ alg: 'HS256', typ: 'JWT' })));
  var p = b64u(CryptoJS.enc.Utf8.parse(JSON.stringify({
    sub: String(uid),
    'http://schemas.xmlsoap.org/ws/2005/05/identity/claims/nameidentifier': String(uid),
    'http://schemas.microsoft.com/ws/2008/06/identity/claims/role': role,
    iss: iss, aud: 'LapZoneClient', exp: Math.floor(Date.now() / 1000) + expSec
  })));
  var key = v('jwt_key') || 'day-la-chuoi-bi-mat-toi-thieu-32-ky-tu-cho-hmacsha256';
  return h + '.' + p + '.' + b64u(CryptoJS.HmacSHA256(h + '.' + p, key));
}
function J() { try { return pm.response.json(); } catch (e) { return null; } }
function itemOf(c, pid) { return ((c && c.items) || []).filter(function (i) { return i.productId === pid; })[0]; }
"""

AUTO_AUTH = LIB + r"""
if (!v('user_token')) {
  api('POST', '/api/auth/login', null, { emailOrPhone: v('user_email') || 'taobattu@gmail.com', password: v('user_password') || 'Abc123@' }, function (c, j) {
    if (c === 200 && j && j.token) setv('user_token', j.token);
  });
}
if (!v('admin_token')) {
  api('POST', '/api/auth/login', null, { emailOrPhone: v('admin_email') || 'Admin@gmail.com', password: v('admin_password') || 'Abc123@' }, function (c, j) {
    if (c === 200 && j && j.token) setv('admin_token', j.token);
  });
}
"""

def parse_url(raw_path: str):
    full = "{{base_url}}" + raw_path
    sp = urlsplit("http://localhost:5084" + raw_path)
    obj = {
        "raw": full,
        "host": ["{{base_url}}"],
        "path": [p for p in sp.path.split("/") if p],
    }
    if sp.query:
        q = []
        for part in sp.query.split("&"):
            if "=" in part:
                k, val = part.split("=", 1)
                q.append({"key": k, "value": val})
            else:
                q.append({"key": part, "value": ""})
        obj["query"] = q
    return obj


def make_item(name, method, path, body=None, token_var=None, pre_js=None, test_js=None, desc=""):
    headers = [{"key": "Accept", "value": "application/json"}]
    if body is not None:
        headers.append({"key": "Content-Type", "value": "application/json"})
    if token_var:
        headers.append({"key": "Authorization", "value": f"Bearer {{{{{token_var}}}}}"})
    req = {"method": method, "header": headers, "url": parse_url(path), "description": desc}
    if body is not None:
        raw = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False, indent=2)
        req["body"] = {"mode": "raw", "raw": raw, "options": {"raw": {"language": "json"}}}
    events = []
    if pre_js:
        events.append({"listen": "prerequest", "script": {"type": "text/javascript", "exec": (LIB + "\n" + pre_js).splitlines()}})
    if test_js:
        events.append({"listen": "test", "script": {"type": "text/javascript", "exec": (LIB + "\n" + test_js).splitlines()}})
    return {"name": name, "event": events, "request": req, "response": []}


# Map chi tiết Request / Pre-request / Assertion cho từng TC hộp trắng (92 TCs)
EXEC_SPEC = {
    # ---------------- MODULE 1 ----------------
    "WB_AUTH_001": dict(body={"emailOrPhone": "{{user_email}}", "password": "{{user_password}}"},
                        test="pm.test('HTTP 200 & role=USER, userId=1', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.token).to.be.a('string'); pm.expect(j.role).to.eql('USER'); pm.expect(j.userId).to.eql(1); setv('user_token', j.token); });"),
    "WB_AUTH_002": dict(body={"emailOrPhone": "{{user_phone}}", "password": "{{user_password}}"},
                        test="pm.test('HTTP 200 khớp nhánh OR u.phone', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.role).to.eql('USER'); });"),
    "WB_AUTH_003": dict(body={"emailOrPhone": "{{admin_email}}", "password": "{{admin_password}}"},
                        test="pm.test('HTTP 200 & role=ADMIN, userId=2', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.role).to.eql('ADMIN'); pm.expect(j.userId).to.eql(2); setv('admin_token', j.token); });"),
    "WB_AUTH_004": dict(body={"emailOrPhone": "wb_notfound@gmail.com", "password": "Abc123@"},
                        test="pm.test('HTTP 401 nhánh user == null', function(){ pm.response.to.have.status(401); pm.expect(J().message).to.eql('Sai tài khoản hoặc mật khẩu!'); });"),
    "WB_AUTH_005": dict(body={"emailOrPhone": "{{user_email}}", "password": "WrongPassword!"},
                        test="pm.test('HTTP 401 nhánh !BCrypt.Verify', function(){ pm.response.to.have.status(401); pm.expect(J().message).to.eql('Sai tài khoản hoặc mật khẩu!'); });"),
    "WB_AUTH_006": dict(body={"emailOrPhone": "TAOBATTU@GMAIL.COM", "password": "{{user_password}}"},
                        test="pm.test('HTTP 401 xác nhận toán tử = phân biệt hoa thường', function(){ pm.response.to.have.status(401); });"),
    "WB_AUTH_007": dict(body={"fullName": "WB Mismatch", "email": "wb_mis@gmail.com", "phone": "0931000001", "password": "Abc123@", "confirmPassword": "Diff123@", "address": "HN"},
                        test="pm.test('HTTP 400 nhánh catch(ArgumentException)', function(){ pm.response.to.have.status(400); pm.expect(J().message).to.include('không khớp'); });"),
    "WB_AUTH_008": dict(body={"fullName": "WB Dup Email", "email": "{{user_email}}", "phone": "0931000002", "password": "Abc123@", "confirmPassword": "Abc123@", "address": "HN"},
                        test="pm.test('HTTP 400 nhánh EXISTS email -> InvalidOperationException', function(){ pm.response.to.have.status(400); pm.expect(J().message).to.include('đã tồn tại'); });"),
    "WB_AUTH_009": dict(body={"fullName": "WB Dup Phone", "email": "wb_uniq_phone@gmail.com", "phone": "{{user_phone}}", "password": "Abc123@", "confirmPassword": "Abc123@", "address": "HN"},
                        test="pm.test('HTTP 400 nhánh EXISTS phone -> InvalidOperationException', function(){ pm.response.to.have.status(400); pm.expect(J().message).to.include('đã tồn tại'); });"),
    "WB_AUTH_010": dict(
        pre="var ts = Date.now(); setv('wb_reg_email', 'wb_new_' + ts + '@gmail.com'); setv('wb_reg_phone', '093' + String(ts).slice(-7));",
        body='{"fullName":"WB New User","email":"{{wb_reg_email}}","phone":"{{wb_reg_phone}}","password":"Password123@","confirmPassword":"Password123@","address":"Hà Nội"}',
        test="pm.test('HTTP 200 nhánh happy path đăng ký thành công', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.userId).to.be.above(2); setv('wb_new_uid', j.userId); });"
    ),
    "WB_AUTH_011": dict(body='{"emailOrPhone": null, "password": null}',
                        test="pm.test('HTTP 400 Model Binding chặn non-nullable = null', function(){ pm.response.to.have.status(400); });"),
    "WB_AUTH_012": dict(test="pm.test('HTTP 401 chặn thiếu Authorization header', function(){ pm.response.to.have.status(401); });"),
    "WB_AUTH_013": dict(pre="setv('wb_exp_jwt', makeJwt(1, 'USER', 'LapZoneApi', -600));", token="wb_exp_jwt",
                        test="pm.test('HTTP 401 ValidateLifetime chặn JWT hết hạn (> ClockSkew 5p)', function(){ pm.response.to.have.status(401); });"),
    "WB_AUTH_014": dict(pre="setv('wb_wrong_iss_jwt', makeJwt(1, 'USER', 'EvilIssuer', 3600));", token="wb_wrong_iss_jwt",
                        test="pm.test('HTTP 401 ValidateIssuer chặn JWT sai Issuer', function(){ pm.response.to.have.status(401); });"),
    "WB_AUTH_015": dict(token="user_token", test="pm.test('HTTP 403 Policy AdminOnly chặn role=USER', function(){ pm.response.to.have.status(403); });"),
    "WB_AUTH_016": dict(token="admin_token", test="pm.test('HTTP 200 Policy AdminOnly cho phép ADMIN', function(){ pm.response.to.have.status(200); pm.expect(J()).to.have.property('revenue'); });"),

    # ---------------- MODULE 2 ----------------
    "WB_PROD_001": dict(test="pm.test('HTTP 200 trả mảng danh mục (>=7)', function(){ pm.response.to.have.status(200); pm.expect(J()).to.be.an('array').that.has.lengthOf.at.least(7); });"),
    "WB_PROD_002": dict(test="pm.test('HTTP 200 nhánh product != null kèm relatedProducts', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.product.id).to.eql(1); pm.expect(j.relatedProducts.length).to.be.within(1,4); });"),
    "WB_PROD_003": dict(test="pm.test('HTTP 404 nhánh product == null', function(){ pm.response.to.have.status(404); });"),
    "WB_PROD_004": dict(test="pm.test('HTTP 404 route constraint {id:int}', function(){ pm.response.to.have.status(404); });"),
    "WB_PROD_005": dict(test="pm.test('HTTP 200 /api/search?keyword=Dell', function(){ pm.response.to.have.status(200); pm.expect(J().products.length).to.be.above(0); });"),
    "WB_PROD_006": dict(test="pm.test('HTTP 200 fallback tham số query=MacBook', function(){ pm.response.to.have.status(200); pm.expect(J().products.length).to.be.above(0); });"),
    "WB_PROD_007": dict(test="pm.test('HTTP 200 keyword ưu tiên hơn query', function(){ pm.response.to.have.status(200); var ps=J().products; pm.expect(ps.length).to.be.above(0); ps.forEach(function(p){ pm.expect(p.name.toLowerCase()).to.include('dell'); }); });"),
    "WB_PROD_008": dict(test="pm.test('HTTP 200 phủ nhánh OR pd.more_info ILIKE', function(){ pm.response.to.have.status(200); pm.expect(J().products.length).to.be.above(0); });"),
    "WB_PROD_009": dict(test="pm.test('HTTP 200 lọc categoryId=1', function(){ pm.response.to.have.status(200); var ps=J().products; pm.expect(ps.length).to.be.above(0); ps.forEach(function(p){ pm.expect(p.categoryId).to.eql(1); }); });"),
    "WB_PROD_010": dict(test="pm.test('HTTP 200 biên minPrice=maxPrice=22990000', function(){ pm.response.to.have.status(200); var ps=J().products; pm.expect(ps.length).to.eql(4); ps.forEach(function(p){ pm.expect(p.price).to.eql(22990000); }); });"),
    "WB_PROD_011": dict(test="pm.test('HTTP 200 lọc cpu=i7', function(){ pm.response.to.have.status(200); pm.expect(J().products.length).to.be.above(0); });"),
    "WB_PROD_012": dict(test="pm.test('HTTP 200 lọc gpu=RTX 4060', function(){ pm.response.to.have.status(200); pm.expect(J().products.length).to.be.above(0); });"),
    "WB_PROD_013": dict(test="pm.test('HTTP 200 lọc ram=32GB', function(){ pm.response.to.have.status(200); pm.expect(J().products.length).to.be.above(0); });"),
    "WB_PROD_014": dict(test="pm.test('HTTP 200 lọc storage=1TB & screen=OLED', function(){ pm.response.to.have.status(200); pm.expect(J().products.length).to.be.above(0); });"),
    "WB_PROD_015": dict(test="pm.test('HTTP 200 sort=newest mặc định, size=12', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.products.length).to.eql(12); pm.expect(j.totalElements).to.be.at.least(40); });"),
    "WB_PROD_016": dict(test="pm.test('HTTP 200 CASE WHEN price_asc', function(){ pm.response.to.have.status(200); var ps=J().products; for(var i=1;i<ps.length;i++) pm.expect(ps[i].price).to.be.at.least(ps[i-1].price); });"),
    "WB_PROD_017": dict(test="pm.test('HTTP 200 CASE WHEN price_desc', function(){ pm.response.to.have.status(200); var ps=J().products; for(var i=1;i<ps.length;i++) pm.expect(ps[i].price).to.be.at.most(ps[i-1].price); });"),
    "WB_PROD_018": dict(test="pm.test('HTTP 200 sort lạ (cả 3 CASE WHEN NULL)', function(){ pm.response.to.have.status(200); pm.expect(J().products.length).to.be.above(0); });"),
    "WB_PROD_019": dict(test="pm.test('HTTP 200 nhánh rows.Count == 0', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.products).to.eql([]); pm.expect(j.totalElements).to.eql(0); });"),
    "WB_PROD_020": dict(test="pm.test('HTTP 200 Math.Ceiling(total/7.0)', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.totalPages).to.eql(Math.ceil(j.totalElements/7)); });"),

    # ---------------- MODULE 3 ----------------
    "WB_CART_001": dict(
        token="user_token",
        pre="api('GET', '/api/cart', 'user_token', undefined, function(c,j){ ((j&&j.items)||[]).forEach(function(it){ api('DELETE','/api/cart/'+it.id,'user_token',undefined,function(){}); }); });",
        test="pm.test('HTTP 200 giỏ hàng trống (Sum = 0)', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.items).to.eql([]); pm.expect(j.total).to.eql(0); });"
    ),
    "WB_CART_002": dict(
        token="user_token", body={"productId": 101, "quantity": 2},
        test="pm.test('HTTP 200 nhánh ELSE INSERT sp_add_to_cart', function(){ pm.response.to.have.status(200); }); api('GET','/api/cart','user_token',undefined,function(c,j){ var it=itemOf(j,101); if(it) setv('wb_ci_101', it.id); });"
    ),
    "WB_CART_003": dict(
        token="user_token", body={"productId": 101, "quantity": 1},
        test="pm.test('HTTP 200 nhánh IF UPDATE cộng dồn', function(){ pm.response.to.have.status(200); }); api('GET','/api/cart','user_token',undefined,function(c,j){ var it=itemOf(j,101); pm.test('quantity SP 101 = 3', function(){ pm.expect(it && it.quantity).to.eql(3); }); });"
    ),
    "WB_CART_004": dict(
        token="user_token", body={"productId": 1, "quantity": 99},
        test="pm.test('HTTP 200 LEAST(99, stock=2)', function(){ pm.response.to.have.status(200); }); api('GET','/api/cart','user_token',undefined,function(c,j){ var it=itemOf(j,1); if(it) setv('wb_ci_1', it.id); pm.test('quantity SP 1 bị kẹp = 2', function(){ pm.expect(it && it.quantity).to.eql(2); }); });"
    ),
    "WB_CART_005": dict(
        token="user_token",
        test="pm.test('HTTP 200 GetCartAsync Sum >= 2 SP', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.items.length).to.be.at.least(2); pm.expect(j.total).to.be.above(0); });"
    ),
    "WB_CART_006": dict(
        token="user_token", body='{"cartItemId": {{wb_ci_101}}, "quantity": 4}',
        test="pm.test('HTTP 200 sp_update_cart_quantity nhánh UPDATE', function(){ pm.response.to.have.status(200); });"
    ),
    "WB_CART_007": dict(
        token="user_token", body='{"cartItemId": {{wb_ci_1}}, "quantity": 500}',
        test="pm.test('HTTP 200 sp_update_cart_quantity LEAST(500, 2)', function(){ pm.response.to.have.status(200); });"
    ),
    "WB_CART_008": dict(
        token="user_token", body='{"cartItemId": {{wb_ci_1}}, "quantity": 0}',
        test="pm.test('HTTP 200 quantity=0 nhánh DELETE & RETURN', function(){ pm.response.to.have.status(200); });"
    ),
    "WB_CART_009": dict(
        token="user_token",
        test="pm.test('HTTP 200 CartController.Remove xóa thành công', function(){ pm.response.to.have.status(200); });"
    ),
    "WB_CART_010": dict(
        body={"customerName": "Guest", "customerPhone": "0901112223", "address": "HN", "paymentMethod": "COD", "selectedCartItemIds": [1]},
        test="pm.test('HTTP 401 Basis Path 1 (userId == null)', function(){ pm.response.to.have.status(401); });"
    ),
    "WB_CART_011": dict(
        token="user_token",
        body={"customerName": "WB Zero Loop", "customerPhone": "0900000001", "address": "HN", "paymentMethod": "COD", "selectedCartItemIds": [999999]},
        test="pm.test('HTTP 200 Basis Path 2 (foreach 0 vòng -> total=0)', function(){ pm.response.to.have.status(200); pm.expect(J().total).to.eql(0); });"
    ),
    "WB_CART_012": dict(
        token="user_token",
        pre="api('POST','/api/cart/add','user_token',{productId:101,quantity:1},function(){ api('GET','/api/cart','user_token',undefined,function(c,j){ var it=itemOf(j,101); if(it) setv('wb_ck_ci1', it.id); }); });",
        body='{"customerName":"User Seed","customerPhone":"0900000001","address":"HN","paymentMethod":"COD","selectedCartItemIds":[{{wb_ck_ci1}}]}',
        test="pm.test('HTTP 200 Basis Path 3 (foreach 1 vòng COD)', function(){ pm.response.to.have.status(200); pm.expect(J().total).to.be.above(0); });"
    ),
    "WB_CART_013": dict(
        token="user_token",
        pre="api('POST','/api/cart/add','user_token',{productId:101,quantity:1},function(){ api('POST','/api/cart/add','user_token',{productId:102,quantity:1},function(){ api('GET','/api/cart','user_token',undefined,function(c,j){ var a=itemOf(j,101), b=itemOf(j,102); if(a) setv('wb_ck_ci2a', a.id); if(b) setv('wb_ck_ci2b', b.id); }); }); });",
        body='{"customerName":"User Seed","customerPhone":"0900000001","address":"HN","paymentMethod":"BANK","selectedCartItemIds":[{{wb_ck_ci2a}}, {{wb_ck_ci2b}}]}',
        test="pm.test('HTTP 200 Basis Path 4 (foreach N=2 vòng BANK)', function(){ pm.response.to.have.status(200); pm.expect(J().paymentMethod).to.eql('BANK'); });"
    ),
    "WB_CART_014": dict(
        body={"customerName": "Guest", "customerPhone": "0901112223", "address": "HN", "paymentMethod": "COD", "buyNowProductId": 99999, "buyNowQuantity": 1},
        test="pm.test('HTTP 400 Basis Path 5 (product == null)', function(){ pm.response.to.have.status(400); pm.expect(J().message).to.include('không tồn tại'); });"
    ),
    "WB_CART_015": dict(
        body={"customerName": "Le Van A", "customerPhone": "0901234567", "address": "123 Cầu Giấy, HN", "paymentMethod": "COD", "buyNowProductId": 102, "buyNowQuantity": 2},
        test="pm.test('HTTP 200 Basis Path 6a (Guest buyNow qty=2)', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.orderId).to.be.above(0); setv('wb_order_id', j.orderId); });"
    ),
    "WB_CART_016": dict(
        token="user_token",
        body={"customerName": "User Seed", "customerPhone": "0900000001", "address": "HN", "paymentMethod": "BANK", "buyNowProductId": 117, "buyNowQuantity": None},
        test="pm.test('HTTP 200 Basis Path 6b (BuyNowQuantity ?? 1)', function(){ pm.response.to.have.status(200); pm.expect(J().orderId).to.be.above(0); });"
    ),
    "WB_CART_017": dict(
        body={"customerName": "Guest", "customerPhone": "0901112223", "address": "HN", "paymentMethod": "COD"},
        test="pm.test('HTTP 400 Basis Path 7 (nhánh else)', function(){ pm.response.to.have.status(400); pm.expect(J().message).to.include('Không có sản phẩm'); });"
    ),
    "WB_CART_018": dict(
        body={"customerName": "Guest", "customerPhone": "0901112223", "address": "HN", "paymentMethod": "COD", "selectedCartItemIds": []},
        test="pm.test('HTTP 400 pattern {Count:>0} = False với []', function(){ pm.response.to.have.status(400); });"
    ),
    "WB_CART_019": dict(
        body={"customerName": "WB Floor", "customerPhone": "0901112223", "address": "HN", "paymentMethod": "COD", "buyNowProductId": 109, "buyNowQuantity": 10},
        test="pm.test('HTTP 200 GREATEST(stock - qty, 0) = 0', function(){ pm.response.to.have.status(200); }); api('GET','/api/products/109',null,undefined,function(c,j){ pm.test('stock SP 109 bị kẹp về 0', function(){ pm.expect(j.product.stock).to.eql(0); }); });"
    ),
    "WB_CART_020": dict(
        body={"customerName": "WB Catch", "customerPhone": "0123456789012345678912345", "address": "HN", "paymentMethod": "COD", "buyNowProductId": 102, "buyNowQuantity": 1},
        test="pm.test('HTTP 400 nhánh catch(Exception) thứ 3', function(){ pm.response.to.have.status(400); pm.expect(J().message).to.include('Có lỗi xảy ra'); });"
    ),
    "WB_CART_021": dict(
        body='{"customerName":null,"customerPhone":"0901234567","address":"HN","paymentMethod":"COD","buyNowProductId":102,"buyNowQuantity":1}',
        test="pm.test('HTTP 400 Model Binding chặn customerName=null', function(){ pm.response.to.have.status(400); });"
    ),
    "WB_CART_022": dict(
        body={"customerName": "WB Else Pay", "customerPhone": "0901234567", "address": "HN", "paymentMethod": "VNPAY", "buyNowProductId": 103, "buyNowQuantity": 1},
        test="pm.test('HTTP 200 nhánh ELSE sp_create_order', function(){ pm.response.to.have.status(200); });"
    ),

    # ---------------- MODULE 4 ----------------
    "WB_ORD_001": dict(token="user_token", test="pm.test('HTTP 200 GetProfile user != null, ẩn password', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.id).to.eql(1); pm.expect(j).to.not.have.property('password'); });"),
    "WB_ORD_002": dict(
        token="wb_del_token",
        pre="var ts=Date.now(), em='wb_del_'+ts+'@gmail.com', ph='094'+String(ts).slice(-7); api('POST','/api/auth/register',null,{fullName:'WB Del',email:em,phone:ph,password:'Abc123@',confirmPassword:'Abc123@',address:'HN'},function(c,rj){ api('POST','/api/auth/login',null,{emailOrPhone:em,password:'Abc123@'},function(c2,lj){ if(lj&&lj.token) setv('wb_del_token',lj.token); if(rj&&rj.userId) api('DELETE','/api/admin/users/'+rj.userId,'admin_token',undefined,function(){}); }); });",
        test="pm.test('HTTP 404 GetProfile nhánh user == null', function(){ pm.response.to.have.status(404); });"
    ),
    "WB_ORD_003": dict(token="user_token", body={"fullName": "User Seed WB", "phone": "0900000001", "address": "456 Nguyễn Trãi, Hà Nội"},
                       test="pm.test('HTTP 200 UpdateProfile happy path', function(){ pm.response.to.have.status(200); pm.expect(J().success).to.eql(true); });"),
    "WB_ORD_004": dict(token="user_token", body={"fullName": "User Seed", "phone": None, "address": None},
                       test="pm.test('HTTP 200 UpdateProfile nullable Phone & Address', function(){ pm.response.to.have.status(200); }); api('PUT','/api/profile','user_token',{fullName:'User Seed',phone:'0900000001',address:'123 Đường Láng, Hà Nội'},function(){});"),
    "WB_ORD_005": dict(token="wb_del_token", body={"fullName": "Ghost", "phone": "0939998887", "address": "HN"},
                       test="pm.test('HTTP 200 sp_update_profile 0 rows affected', function(){ pm.response.to.have.status(200); });"),
    "WB_ORD_006": dict(
        pre="if(!v('wb_order_id')){ api('POST','/api/checkout/process','user_token',{customerName:'Le Van A',customerPhone:'0901234567',address:'123 Cầu Giấy, HN',paymentMethod:'COD',buyNowProductId:102,buyNowQuantity:1},function(c,j){ if(j&&j.orderId) setv('wb_order_id',j.orderId); }); }",
        body='{"orderId": {{wb_order_id}}, "customerPhone": "0901234567"}',
        test="pm.test('HTTP 200 OrderService.LookupAsync khớp', function(){ pm.response.to.have.status(200); pm.expect(String(J().orderId)).to.eql(String(v('wb_order_id'))); });"
    ),
    "WB_ORD_007": dict(body='{"orderId": {{wb_order_id}}, "customerPhone": "  0901234567  "}',
                       test="pm.test('HTTP 200 customerPhone.Trim()', function(){ pm.response.to.have.status(200); });"),
    "WB_ORD_008": dict(body={"orderId": 99999, "customerPhone": "0901234567"},
                       test="pm.test('HTTP 404 nhánh order == null -> KeyNotFoundException', function(){ pm.response.to.have.status(404); });"),
    "WB_ORD_009": dict(body='{"orderId": {{wb_order_id}}, "customerPhone": "0999999999"}',
                       test="pm.test('HTTP 404 nhánh vế phải OR CustomerPhone != Trim()', function(){ pm.response.to.have.status(404); });"),
    "WB_ORD_010": dict(test="pm.test('HTTP 200 OrderService.GetDetailAsync trả details', function(){ pm.response.to.have.status(200); pm.expect(J().details.length).to.be.above(0); });"),
    "WB_ORD_011": dict(test="pm.test('HTTP 404 OrderService.GetDetailAsync order == null', function(){ pm.response.to.have.status(404); });"),
    "WB_ORD_012": dict(test="pm.test('HTTP 400 model binding int trên {id}', function(){ pm.response.to.have.status(400); });"),

    # ---------------- MODULE 5 ----------------
    "WB_ADM_001": dict(token="admin_token", test="pm.test('HTTP 200 sp_current_month_revenue (>=0)', function(){ pm.response.to.have.status(200); pm.expect(J().revenue).to.be.at.least(0); });"),
    "WB_ADM_002": dict(token="admin_token", test="pm.test('HTTP 200 GetStats đủ 6 trường', function(){ pm.response.to.have.status(200); var j=J(); ['productCount','categoryCount','orderCount','userCount','revenue','recentOrders'].forEach(function(k){ pm.expect(j).to.have.property(k); }); });"),
    "WB_ADM_003": dict(
        token="admin_token",
        pre="function markDone(oid){ api('PUT','/api/admin/orders/status','admin_token',{orderId:Number(oid),newStatus:'HOÀN THÀNH'},function(){}); } if(v('wb_order_id')){ markDone(v('wb_order_id')); } else { api('POST','/api/checkout/process','user_token',{customerName:'Le Van A',customerPhone:'0901234567',address:'HN',paymentMethod:'COD',buyNowProductId:102,buyNowQuantity:1},function(c,j){ if(j&&j.orderId){ setv('wb_order_id',j.orderId); markDone(j.orderId); } }); }",
        test="pm.test('HTTP 200 sp_current_month_revenue SUM > 0', function(){ pm.response.to.have.status(200); pm.expect(J().revenue).to.be.above(0); });"
    ),
    "WB_ADM_004": dict(token="admin_token", test="pm.test('HTTP 200 AdminCategoryController.GetAll', function(){ pm.response.to.have.status(200); pm.expect(J()).to.be.an('array'); });"),
    "WB_ADM_005": dict(
        token="admin_token",
        pre="setv('wb_cat_name', 'WB Category ' + Date.now());",
        body='{"id": null, "name": "{{wb_cat_name}}"}',
        test="pm.test('HTTP 200 sp_save_category IF p_id IS NULL', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.id).to.be.above(7); setv('wb_cat_id', j.id); });"
    ),
    "WB_ADM_006": dict(
        token="admin_token",
        pre="setv('wb_cat_upd', 'WB Cat Updated ' + Date.now());",
        body='{"id": {{wb_cat_id}}, "name": "{{wb_cat_upd}}"}',
        test="pm.test('HTTP 200 sp_save_category ELSE UPDATE', function(){ pm.response.to.have.status(200); pm.expect(String(J().id)).to.eql(String(v('wb_cat_id'))); });"
    ),
    "WB_ADM_007": dict(token="admin_token", body={"id": None, "name": "Acer"},
                       test="pm.test('HTTP 400 AdminCategoryController.Save catch(23505)', function(){ pm.response.to.have.status(400); pm.expect(J().success).to.eql(false); });"),
    "WB_ADM_008": dict(token="admin_token", test="pm.test('HTTP 200 AdminCategoryController.Delete try', function(){ pm.response.to.have.status(200); pm.expect(J().success).to.eql(true); });"),
    "WB_ADM_009": dict(token="admin_token", test="pm.test('HTTP 400 AdminCategoryController.Delete catch FK', function(){ pm.response.to.have.status(400); pm.expect(J().success).to.eql(false); });"),
    "WB_ADM_010": dict(
        token="admin_token",
        body={"id": None, "name": "WB Laptop New", "price": 25000000, "stock": 10, "image": "assets/wb.jpg", "categoryId": 1, "cpu": "Core i7", "ram": "16GB", "storage": "512GB"},
        test="pm.test('HTTP 200 AdminProductController.Save CreateAsync', function(){ pm.response.to.have.status(200); var j=J(); pm.expect(j.id).to.be.above(118); setv('wb_prod_id', j.id); });"
    ),
    "WB_ADM_011": dict(
        token="admin_token",
        body='{"id":{{wb_prod_id}},"name":"WB Laptop Updated","price":26000000,"stock":15,"image":"assets/wb.jpg","categoryId":1,"cpu":"Core i9","ram":"32GB","storage":"1TB"}',
        test="pm.test('HTTP 200 AdminProductController.Save UpdateAsync + ON CONFLICT', function(){ pm.response.to.have.status(200); pm.expect(String(J().id)).to.eql(String(v('wb_prod_id'))); });"
    ),
    "WB_ADM_012": dict(token="admin_token", body={"id": None, "name": "WB Bad Cat", "price": 15000000, "stock": 5, "categoryId": 99999},
                       test="pm.test('HTTP 400 AdminProductController.Save catch FK', function(){ pm.response.to.have.status(400); pm.expect(J().success).to.eql(false); });"),
    "WB_ADM_013": dict(token="admin_token", test="pm.test('HTTP 200 AdminProductController.Delete try', function(){ pm.response.to.have.status(200); pm.expect(J().success).to.eql(true); });"),
    "WB_ADM_014": dict(token="admin_token", test="pm.test('HTTP 400 AdminProductController.Delete catch FK', function(){ pm.response.to.have.status(400); pm.expect(J().success).to.eql(false); });"),
    "WB_ADM_015": dict(token="admin_token", test="pm.test('HTTP 200 AdminOrderController.Search endDate=null', function(){ pm.response.to.have.status(200); pm.expect(J().totalElements).to.be.above(0); });"),
    "WB_ADM_016": dict(token="admin_token", test="pm.test('HTTP 200 AdminOrderController.Search đủ 4 bộ lọc + endDate', function(){ pm.response.to.have.status(200); pm.expect(J().totalElements).to.be.at.least(1); });"),
    "WB_ADM_017": dict(token="admin_token", test="pm.test('HTTP 200 OrderRepository.SearchPagedAsync rows.Count == 0', function(){ pm.response.to.have.status(200); pm.expect(J().totalElements).to.eql(0); });"),
    "WB_ADM_018": dict(token="admin_token", body='{"orderId": {{wb_order_id}}, "newStatus": "ĐANG GIAO"}',
                       test="pm.test('HTTP 200 UpdateStatus nhánh !IsNullOrEmpty(NewStatus)', function(){ pm.response.to.have.status(200); pm.expect(J().success).to.eql(true); });"),
    "WB_ADM_019": dict(token="admin_token", body='{"orderId": {{wb_order_id}}, "status": "HOÀN THÀNH"}',
                       test="pm.test('HTTP 200 UpdateStatus nhánh fallback dto.Status', function(){ pm.response.to.have.status(200); pm.expect(J().success).to.eql(true); });"),
    "WB_ADM_020": dict(token="admin_token",
                       test="pm.test('HTTP 200 UserRepository rows.Count > 0', function(){ pm.response.to.have.status(200); pm.expect(J().users.length).to.be.at.least(1); }); api('GET','/api/admin/users?keyword=WB_NO_USER_9999&page=0&size=15','admin_token',undefined,function(c,j){ pm.test('UserRepository rows.Count == 0', function(){ pm.expect(c).to.eql(200); pm.expect(j.totalElements).to.eql(0); }); });"),
    "WB_ADM_021": dict(
        token="admin_token",
        pre="var ts=Date.now(), em='wb_adm_del_'+ts+'@gmail.com', ph='095'+String(ts).slice(-7); api('POST','/api/auth/register',null,{fullName:'WB Temp Del',email:em,phone:ph,password:'Abc123@',confirmPassword:'Abc123@',address:'HN'},function(c,rj){ if(rj&&rj.userId){ setv('wb_temp_uid', rj.userId); api('PUT','/api/admin/users/role','admin_token',{userId:rj.userId,role:'USER'},function(){}); } });",
        test="pm.test('HTTP 200 UpdateRole + Delete nhánh try', function(){ pm.response.to.have.status(200); pm.expect(J().success).to.eql(true); });"
    ),
    "WB_ADM_022": dict(
        token="admin_token",
        pre="api('POST','/api/checkout/process','user_token',{customerName:'User Seed',customerPhone:'0900000001',address:'HN',paymentMethod:'COD',buyNowProductId:102,buyNowQuantity:1},function(){});",
        test="pm.test('HTTP 400 AdminUserController.Delete catch FK', function(){ pm.response.to.have.status(400); pm.expect(J().success).to.eql(false); });"
    ),
}


def build_setup_folder():
    return {
        "name": "00_WB_AUTO_SETUP (Tự động Login JWT & Tạo đơn hàng mồi)",
        "item": [
            make_item(
                "[WB-SETUP 1] Đăng nhập USER & Lưu {{user_token}}", "POST", "/api/auth/login",
                body={"emailOrPhone": "{{user_email}}", "password": "{{user_password}}"},
                test_js="pm.test('Setup USER Login 200', function(){ pm.response.to.have.status(200); setv('user_token', J().token); });"
            ),
            make_item(
                "[WB-SETUP 2] Đăng nhập ADMIN & Lưu {{admin_token}}", "POST", "/api/auth/login",
                body={"emailOrPhone": "{{admin_email}}", "password": "{{admin_password}}"},
                test_js="pm.test('Setup ADMIN Login 200', function(){ pm.response.to.have.status(200); setv('admin_token', J().token); });"
            ),
            make_item(
                "[WB-SETUP 3] Tạo Đơn hàng mồi cho User 1 & Lưu {{wb_order_id}}", "POST", "/api/checkout/process",
                token_var="user_token",
                body={"customerName": "Le Van A", "customerPhone": "0901234567", "address": "123 Cầu Giấy, HN", "paymentMethod": "COD", "buyNowProductId": 102, "buyNowQuantity": 1},
                test_js="pm.test('Setup Order 200', function(){ pm.response.to.have.status(200); setv('wb_order_id', J().orderId); });"
            ),
        ]
    }


def build_module_folder(mod_key, mod_desc):
    tcs = [t for t in WHITEBOX_TCS if t["module"] == mod_key]
    items = []
    for t in tcs:
        sp = EXEC_SPEC[t["id"]]
        desc = (
            f"**Câu hỏi hệ thống ({t['q_id']}):** {QUESTIONS[t['q_id']]}\n"
            f"**File nguồn:** `{t['target_file']}`\n"
            f"**Hàm & Dòng code:** `{t['target_method']}`\n"
            f"**Kỹ thuật hộp trắng:** {t['technique']}\n"
            f"**Nhánh / Đường đi:** `{t['branch_path']}`\n"
            f"**Kỳ vọng theo nhánh code:** {t['expected_desc']}\n"
            f"**Ghi chú / Khiếm khuyết cấu trúc:** {t['defect_note']}"
        )
        items.append(make_item(
            name=f"{t['id']} [{t['q_id']}] - {t['title']}",
            method=t["method"],
            path=t["endpoint"],
            body=sp.get("body"),
            token_var=sp.get("token"),
            pre_js=sp.get("pre"),
            test_js=sp.get("test"),
            desc=desc,
        ))
    return {
        "name": f"{mod_key} ({len(items)} TCs)",
        "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": AUTO_AUTH.splitlines()}}],
        "item": items,
    }


def col_vars():
    return [
        {"key": "base_url", "value": "http://localhost:5084", "type": "string"},
        {"key": "user_email", "value": "taobattu@gmail.com", "type": "string"},
        {"key": "user_phone", "value": "0900000001", "type": "string"},
        {"key": "user_password", "value": "Abc123@", "type": "string"},
        {"key": "admin_email", "value": "Admin@gmail.com", "type": "string"},
        {"key": "admin_password", "value": "Abc123@", "type": "string"},
        {"key": "jwt_key", "value": "day-la-chuoi-bi-mat-toi-thieu-32-ky-tu-cho-hmacsha256", "type": "string"},
        {"key": "user_token", "value": "", "type": "string"},
        {"key": "admin_token", "value": "", "type": "string"},
        {"key": "wb_order_id", "value": "", "type": "string"},
    ]


def wrap_collection(name, folders):
    return {
        "info": {
            "_postman_id": str(uuid.uuid4()),
            "name": name,
            "description": "Bộ kiểm thử Hộp trắng (White-Box Testing) LapZone API — tổ chức theo 15 nhóm Câu hỏi hệ thống (Q01-Q15), 92 Test Cases phủ Statement, Branch, Condition, Loop & Basis Paths.",
            "schema": SCHEMA,
        },
        "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": AUTO_AUTH.splitlines()}}],
        "variable": col_vars(),
        "item": folders,
    }


def main():
    assert len(EXEC_SPEC) == len(WHITEBOX_TCS), f"Mismatch {len(EXEC_SPEC)} vs {len(WHITEBOX_TCS)}"

    # Full collection
    full_folders = [build_setup_folder()] + [build_module_folder(k, d) for k, d in MODULES]
    full_col = wrap_collection(f"LapZoneAPI - White-Box Test Suite ({len(WHITEBOX_TCS)} TCs | Q01-Q15)", full_folders)
    full_path = os.path.join(OUTD, "LapZoneAPI_WhiteBox_Full.postman_collection.json")
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(full_col, f, ensure_ascii=False, indent=2)
    print(f"Created {full_path}")

    # 5 standalone module collections
    for mod_key, mod_desc in MODULES:
        m_col = wrap_collection(f"LapZoneAPI - {mod_key}", [build_setup_folder(), build_module_folder(mod_key, mod_desc)])
        m_path = os.path.join(OUTD, f"LapZoneAPI_{mod_key}.postman_collection.json")
        with open(m_path, "w", encoding="utf-8") as f:
            json.dump(m_col, f, ensure_ascii=False, indent=2)
        print(f"Created {m_path}")


if __name__ == "__main__":
    main()
