# Kiểm thử mở rộng – RED và Retest

- [PR #2](https://github.com/vinhdo1706/STFinalLab/pull/2)
- [CI RED](https://github.com/vinhdo1706/STFinalLab/actions/runs/53217801009), commit test-only `dcb21c63c40ed908fb209ef01bc39d40587c940b`.
- CI RED: 245 test, 224 PASS, 21 FAIL; Unit 136/138 PASS, API 77/96 PASS, Playwright 9/9 PASS, Selenium 2/2 PASS. Kiểm tra độ đầy đủ báo cáo: đạt. REQ-04, REQ-12 không đạt, NO-GO.
- Local retest sau sửa: 33/33 PASS. Ba ca kiểm tra bổ sung TC-203–205 được chạy trên baseline riêng: toàn bộ 33 ca cho 22 FAIL, 11 PASS trước sửa.
- Local regression Unit/API hai lần: 237/237 PASS mỗi lần, 139 Unit và 98 API.
- Coverage app.rules 65/65 (100%); mutation 6/6 KILLED.
- Báo cáo lịch sử v1/v2 không bị thay thế.
