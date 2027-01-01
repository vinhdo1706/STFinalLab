# Kiểm thử mở rộng – RED và Retest

- [PR #2](https://github.com/vinhdo1706/STFinalLab/pull/2)
- [CI RED](https://github.com/vinhdo1706/STFinalLab/actions/runs/53217801009), commit test-only `dcb21c63c40ed908fb209ef01bc39d40587c940b`.
- CI RED: 245 test, 224 PASS, 21 FAIL; Unit 136/138 PASS, API 77/96 PASS, Playwright 9/9 PASS, Selenium 2/2 PASS. Kiểm tra độ đầy đủ báo cáo: đạt. REQ-04, REQ-12 không đạt, NO-GO.
- Local retest sau sửa: 33/33 PASS. Ba ca kiểm tra bổ sung TC-203–205 được chạy trên baseline riêng: toàn bộ 33 ca cho 22 FAIL, 11 PASS trước sửa.
- Local regression Unit/API hai lần: 237/237 PASS mỗi lần, 139 Unit và 98 API.
- Coverage app.rules 65/65 (100%); mutation 6/6 KILLED.
- Báo cáo lịch sử v1/v2 không bị thay thế.

## CI sau sửa

- [CI GREEN](https://github.com/vinhdo1706/STFinalLab/actions/runs/53218111349), commit `f9d816572a3cf9dbe54cd0b783ced148da4b771e`.
- 248/248 PASS; 139 Unit, 98 API, 9 Playwright, 2 Selenium; 0 FAIL/ERROR/SKIP, 12/12 REQ đạt. 21/21 node lỗi ở CI RED đã PASS; 3 ca bổ sung sau CI RED cũng PASS.
- 57 phép đo tạo phiếu trong JUnit CI; tối đa 17.360 ms, tất cả dưới 500 ms.
- Artifact gốc: [test-report](https://github.com/vinhdo1706/STFinalLab/actions/runs/53218111349/artifacts/18431589172), SHA-256 `5a2f4074c8f3472a95f598865ddd12e3b6ef552a0323513818a1bbfb1eb9d483`.
- [Summary/RTM](summary.md), [Dashboard](dashboard.html): sao chép nguyên bản từ artifact đã kiểm tra.
