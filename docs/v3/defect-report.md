# Defect Report – Kiểm thử mở rộng sau EduLend v2

Baseline: commit `c647919dfcc63882e4cb72fd8d12c2480c841af2`. Oracle: FL01 §1.2, REQ-04 và REQ-12. Báo cáo mười lỗi v1 được giữ nguyên tại [Defect Report v1](../defect-report.md).

## DEF-11 — Unicode không hợp lệ làm hỏng trạng thái phiếu
- Severity / Priority: Major / P1; REQ-04, REQ-12.
- Reproduce: Fixture account đăng nhập sv01 trên server reset; create tạo phiếu item 5 (NORMAL), số lượng 1, ngày hôm nay, 3 ngày, mục đích hợp lệ. Tồn trước request lỗi là 3. TC-173/174/175 lần lượt thêm U+D800, U+DC00, U+DC00 rồi U+D800 vào purpose; gửi JSON ASCII escape, đọc lại danh sách và tồn. TC-191/192 gọi fixture actual_service với purpose thêm U+D800/U+DFFF.
- Expected: 400 JSON đối với JSON chứa chuỗi không biểu diễn được bằng UTF-8; dữ liệu giữ nguyên. Gọi trực tiếp service với purpose sai: 422, trường purpose.
- Actual: TC-173–175: POST 500, GET loans 500, available=2 (JUnit readback). TC-191/192: assertion loan_errors ở dòng 20 thất bại; không khẳng định service đã được gọi trong lần RED.
- Root cause: JSON decoder chấp nhận surrogate đơn, loan_errors chỉ kiểm chiều dài, service lưu phiếu trước khi response UTF-8 được tạo.
- Fix: Kiểm tra dữ liệu JSON trước khi xử lý; kiểm tra khả năng mã hóa UTF-8 của purpose tại tầng nghiệp vụ.
- Retest: TC-173–175, TC-191–192; đối chứng Unicode hợp lệ TC-184–187, TC-193–194.
- Lý do Severity/Priority: Major vì phiếu lỗi có thể làm hỏng danh sách và giữ tồn kho; P1 vì ảnh hưởng tính toàn vẹn dữ liệu và giao dịch mượn.
- Test: tests/api/test_unicode_and_json.py:10–57, test_invalid_json_keeps_state; tests/unit/test_unicode_validation.py:11–26, test_invalid_unicode_rejected_before_storage.
- Locator: v2: app/server.py:91–100 (read_json), 114–116 (send_json); app/rules.py:70–73 (loan_errors); app/service.py:65–72,81–88 (create),38–41 (MemoryRepo.add). v3: app/server.py:119–149 (read_json, validate_json); app/rules.py:73–78 (loan_errors).
- Kết quả: RED 5 FAIL; GREEN 5 PASS (TC-173–175,191–192). API readback POST=400, GET loans=200, available=3; phiếu hợp lệ ban đầu không đổi, ID kế tiếp liên tục. Unit GREEN kiểm tra 422, fields purpose, kho phiếu rỗng và available=4. TC-184–187,193–194 là 6 ca đối chứng PASS cả hai phiên.

v2 — app/rules.py:70–73

```python
 70      purpose = data.get("purpose")
 71      if not isinstance(purpose, str) or not 10 <= len(purpose.strip()) <= 200:
 72          errors["purpose"] = "Mục đích dài 10–200 ký tự"
 73      return errors
```

v2 — app/service.py:38–41

```python
 38      def add(self, loan):
 39          loan["id"] = len(self.loans) + 1
 40          self.loans[loan["id"]] = loan
 41          return loan
```

v2 — app/server.py:114–116

```python
114      def send_json(self, status, body, headers=()):
115          self.reply(status, "application/json; charset=utf-8",
116                     json.dumps(body, ensure_ascii=False).encode(), headers)
```

v3 — app/rules.py:73–78

```python
 73      else:
 74          try:
 75              purpose.encode("utf-8")
 76          except UnicodeEncodeError:
 77              errors["purpose"] = "Mục đích chứa ký tự Unicode không hợp lệ"
 78      return errors
```

v3 — app/server.py:119–129

```python
119      def read_json(self, raw):
120          if not raw:
121              return {}
122          try:
123              body = json.loads(raw)
124              self.validate_json(body)
125          except (ValueError, RecursionError):
126              raise AppError(400, "JSON không hợp lệ")
127          if not isinstance(body, dict):
128              raise AppError(400, "Body phải là object")
129          return body
```

## DEF-12 — JSON không hợp lệ hoặc không an toàn được chấp nhận
- Severity / Priority: Major / P1; REQ-12.
- Reproduce: Dùng cùng fixture account/create và item 5. TC-176: photo.name surrogate; 177: key surrogate; 178–180: NaN, Infinity, -Infinity; 181: extra=1e999; 182: mảng lồng 1500 cấp; 183: byte FF. TC-204/205 chạy riêng tài khoản sv01, depth 100/101 (root=0).
- Expected: 400 JSON, không tạo phiếu hoặc giữ thêm thiết bị.
- Actual: TC-176–182: POST 201, GET loans 200, available=2. TC-205: POST 201 thay vì 400. TC-183,188,189,204 là đối chứng PASS trên v2.
- Root cause: json.loads không tự loại mọi chuỗi surrogate hay số không hữu hạn; không có giới hạn độ sâu ứng dụng.
- Fix: Duyệt giá trị và key JSON, kiểm tra UTF-8, số hữu hạn, giới hạn độ sâu; lỗi parse/RecursionError trả 400.
- Retest: TC-176–183, TC-188–189, TC-204–205.
- Lý do Severity/Priority: Major vì dữ liệu không hợp lệ được chấp nhận và giữ thiết bị; P1 vì vi phạm hợp đồng API và có nguy cơ lỗi xử lý dữ liệu.
- Test: tests/api/test_unicode_and_json.py:15–57,75–83,91–109; test_invalid_json_keeps_state, test_auth_before_invalid_unicode, test_json_depth_boundary.
- Locator: v2 app/server.py:91–100 read_json; v3 app/server.py:119–149 read_json/validate_json; MAX_JSON_DEPTH=100.
- Kết quả: RED 8 FAIL: TC-176–182,205; GREEN 8 PASS. TC-176–182 readback POST=400, GET loans=200, available=3; TC-205 400, danh sách rỗng và available=4; TC-204 201, danh sách 1 phiếu. TC-183/188/189/204 vẫn PASS.

v2 — app/server.py:91–100

```python
 91      def read_json(self, raw):
 92          if not raw:
 93              return {}
 94          try:
 95              body = json.loads(raw)
 96          except ValueError:
 97              raise AppError(400, "JSON không hợp lệ")
 98          if not isinstance(body, dict):
 99              raise AppError(400, "Body phải là object")
100          return body
```

v3 — app/server.py:132–149

```python
132      def validate_json(body):
133          # Chỉ chấp nhận dữ liệu JSON có thể biểu diễn hợp lệ; giới hạn độ sâu
134          # lớn hơn nhiều so với schema phiếu mượn để tránh lỗi khi xử lý.
135          pending = [(body, 0)]
136          while pending:
137              value, depth = pending.pop()
138              if depth > MAX_JSON_DEPTH:
139                  raise ValueError("JSON quá sâu")
140              if isinstance(value, str):
141                  value.encode("utf-8")
142              elif isinstance(value, float) and not math.isfinite(value):
143                  raise ValueError("Số không hữu hạn")
144              elif isinstance(value, dict):
145                  for key, child in value.items():
146                      key.encode("utf-8")
147                      pending.append((child, depth + 1))
148              elif isinstance(value, list):
149                  pending.extend((child, depth + 1) for child in value)
```

## DEF-13 — ID số cực dài gây 500
- Severity / Priority: Major / P1; REQ-12.
- Reproduce: Fixture guest, GET /api/items/ với 4500 chữ số 9; dùng check xác minh status và ERROR schema.
- Expected: 404 JSON.
- Actual: TC-190: 500 thay vì 404 ở baseline.
- Root cause: int() chuyển ID vượt giới hạn số chữ số.
- Fix: Bắt ValueError riêng tại bước chuyển tham số route.
- Retest: TC-190.
- Lý do Severity/Priority: Major do request sai gây lỗi máy chủ thay vì phản hồi hợp đồng; P1 để API xử lý input biên nhất quán.
- Test: tests/api/test_unicode_and_json.py:86–88, test_TC_190_oversized_numeric_id.
- Locator: v2 app/server.py:88 route; v3 app/server.py:112–116 route; bắt ValueError riêng khi chuyển route parameter.
- Kết quả: RED 1 FAIL; GREEN 1 PASS, HTTP 404 và ERROR schema.

v2 — app/server.py:87–89

```python
 87              self.body = self.read_json(raw)
 88              return action(self, *(int(g) if g.isdigit() else g for g in match.groups()))
 89          raise AppError(405 if known else 404, "Phương thức không hỗ trợ" if known else "Không tìm thấy")
```

v3 — app/server.py:112–116

```python
112              try:
113                  args = [int(g) if g.isdigit() else g for g in match.groups()]
114              except ValueError:
115                  raise AppError(404, "Không tìm thấy")
116              return action(self, *args)
```

## DEF-14 — Framing HTTP sai làm mất hoặc trả sai phản hồi
- Severity / Priority: Major / P1; REQ-12.
- Reproduce: Fixture fresh, HTTPConnection timeout 3s; POST /api/login; TC-195 Content-Length abc, body rỗng; 196 -1, body rỗng; 197 10, body hai byte; 198 hai header 0 và 2, body hai byte; 199 Transfer-Encoding chunked, body kết thúc chunk. Shutdown chiều ghi, đọc response, kiểm status, Content-Type, error và không có traceback.
- Expected: 400 JSON, không traceback.
- Actual: TC-195 RemoteDisconnected; TC-196–199 HTTP 422 thay vì 400.
- Root cause: Đọc và chuyển Content-Length trước khung bắt lỗi, không đối chiếu độ dài thực nhận.
- Fix: Kiểm tra header framing và độ dài trước xử lý; đóng kết nối khi dữ liệu không hợp lệ.
- Retest: TC-195–199.
- Lý do Severity/Priority: Major vì request sai mất phản hồi hoặc nhận phản hồi sai hợp đồng; P1 để xử lý framing nhất quán trước nghiệp vụ.
- Test: tests/api/test_http_boundaries.py:12–37, test_invalid_framing.
- Locator: v2 app/server.py:53–57 handle_any; v3 app/server.py:55–72 handle_any.
- Kết quả: RED 5 FAIL; GREEN 5 PASS, 400 JSON và không có traceback theo assertion của test.

v2 — app/server.py:53–57

```python
 53          size = int(self.headers.get("Content-Length") or 0)
 54          if size > MAX_BODY:
 55              self.close_connection = True
 56              return self.send_json(413, {"error": "Dữ liệu quá lớn"})
 57          raw = self.rfile.read(size)
```

v3 — app/server.py:55–65

```python
 55          lengths = self.headers.get_all("Content-Length", [])
 56          try:
 57              if self.headers.get("Transfer-Encoding") or len(lengths) > 1:
 58                  raise ValueError
 59              length = lengths[0].strip() if lengths else "0"
 60              if not re.fullmatch(r"[0-9]+", length):
 61                  raise ValueError
 62              size = int(length)
 63          except ValueError:
 64              self.close_connection = True
 65              return self.send_json(400, {"error": "Độ dài body không hợp lệ"})
```

v3 — app/server.py:66–72

```python
 66          if size > MAX_BODY:
 67              self.close_connection = True
 68              return self.send_json(413, {"error": "Dữ liệu quá lớn"})
 69          raw = self.rfile.read(size)
 70          if len(raw) != size:
 71              self.close_connection = True
 72              return self.send_json(400, {"error": "Body không đầy đủ"})
```

## DEF-15 — Phương thức HTTP không hỗ trợ trả 501 HTML
- Severity / Priority: Major / P1; REQ-12.
- Reproduce: Fixture guest; OPTIONS/TRACE/HEAD /api/items (TC-200/201/202). Hai phương thức đầu kiểm 405 và ERROR schema; HEAD kiểm 405, Content-Type JSON và body rỗng.
- Expected: 405; Content-Type JSON; HEAD không có body theo ngữ nghĩa HTTP.
- Actual: TC-200/201: 501 và phản hồi HTML; TC-202: 501, dừng tại assertion status, không khẳng định Content-Type đã được kiểm trong lần RED.
- Root cause: BaseHTTPRequestHandler mặc định tạo lỗi HTML với phương thức chưa có handler.
- Fix: Trả 405 JSON tại nhánh lỗi 501 của API, không ghi body cho HEAD.
- Retest: TC-200–202.
- Lý do Severity/Priority: Major do phản hồi vi phạm hợp đồng API; P1 để bảo đảm client phân tích lỗi nhất quán, kể cả HEAD.
- Test: tests/api/test_http_boundaries.py:40–55, test_unsupported_method, test_TC_202_head_method.
- Locator: v2 app/server.py:72,112 (handler/reply mặc định); v3 app/server.py:89–96 send_error,161–162 reply.
- Kết quả: RED 3 FAIL; GREEN 3 PASS, 405 JSON; riêng HEAD body rỗng.

v2 — app/server.py:72–72

```python
 72      do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_any
```

v2 — app/server.py:111–112

```python
111          self.end_headers()
112          self.wfile.write(data)
```

v3 — app/server.py:89–96

```python
 89      def send_error(self, code, message=None, explain=None):
 90          # BaseHTTPRequestHandler mặc định trả 501 HTML cho phương thức lạ.
 91          path = getattr(self, "path", "")
 92          if code == 501 and path.startswith("/api/"):
 93              self.set_cookie = None
 94              self.close_connection = True
 95              return self.send_json(405, {"error": "Phương thức không hỗ trợ"})
 96          super().send_error(code, message, explain)
```

v3 — app/server.py:161–162

```python
161          if self.command != "HEAD":
162              self.wfile.write(data)
```

## Trạng thái kiểm thử cục bộ

RED: 22 FAIL, 11 PASS (33 ca); GREEN: 33/33 PASS. Trong 33 ca có TC-203 đối chứng ảnh sai phần mở rộng, PASS cả RED và GREEN. Kiểm tra isolation trên commit 55da7afb: 33 ca chạy riêng, 33 PASS; mỗi lượt thu đúng 1 test, không lỗi hoặc skip. DEF-11–DEF-15: retest PASS. CI PR #2: 248/248 PASS, 12/12 REQ đạt. Xem [retest](retest.md) và [RTM](summary.md).
