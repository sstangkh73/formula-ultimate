# ผลลัพธ์ Work 324: deadlock ของ lazy import ในแค็ตตาล็อก (บั๊ก 324)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_324_catalogue-import-deadlock-result.md`

แผน: `2026-11-29_324_catalogue-import-deadlock-plan.md` Status: Completed
รายงานบั๊ก: `docs/problem_reports/2026-11-29_324_catalogue-lazy-import-deadlock.md` (Resolved)

## Files changed

- `src/formula_ultimate/workbench/catalogues.py`: import ฟิสิกส์
  (`load_circuit_catalog`, `integrate_corridor`, `load_corridors`) ย้ายจาก
  ในฟังก์ชันไปไว้ระดับโมดูล
- `tests/test_workbench_catalogue_concurrency.py` (ใหม่): 3 รอบในอินเทอร์พรีเตอร์
  ใหม่ แต่ละรอบเรียก `list_corridors` และ `list_circuits` จาก 8 เธรดหลัง barrier
  และตรวจว่าไม่มี exception และผลไม่ว่าง ใช้แค่ standard library จึงรันใน CI
  ได้โดยไม่ต้องมี FastAPI
- รายงานปัญหา 324 แผนและผลลัพธ์นี้ ไฟล์ progress (อังกฤษและไทย)

## Decisions

- แก้เฉพาะ `catalogues.py` ส่วน `executors.py` และ `studies.py` ยังใช้ import
  ระดับฟังก์ชัน ซึ่งรันในเธรดของ run manager และอาจชนกันแบบเดียวกันบนเซิร์ฟเวอร์
  ที่เพิ่งเริ่มเมื่อเริ่มสองการศึกษาต่างกันพร้อมกัน ยังไม่เคยเห็น บันทึกเป็นงานต่อไป
- import ระดับโมดูลคือการแก้ที่ต้นเหตุ: import เกิดครั้งเดียวในเธรดหลักเมื่อ
  `app.py` import `catalogues` ก่อนมีเธรดของคำขอใด ๆ ไม่ได้เพิ่ม lock หรือ retry

## Validation

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python artifacts/repro324.py` (โค้ดเดิม 3 ครั้ง) | 0 | 3 จาก 3 พิมพ์ `_DeadlockError(... _ModuleLock('formula_ultimate.physics.corridor') ...)` และ `KeyError('formula_ultimate.physics')` |
| `python -m unittest tests.test_workbench_catalogue_concurrency` โดยสลับ `catalogues.py` ของ HEAD เข้าไป | 1 | `FAIL` ในรอบ 1, 2 และ 3 ด้วย `_DeadlockError` |
| `python -m unittest tests.test_workbench_catalogue_concurrency tests.test_workbench_catalogues` (แก้แล้ว) | 0 | `Ran 6 tests`, `OK` |
| `python -m unittest tests.test_workbench_catalogue_concurrency` อีก 4 ครั้ง | 0 | `OK` ทุกครั้ง (รวม 5 จาก 5) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (ครั้งแรก) | 1 | Gate 2: `Missing Thai companion for ui\test-results\...\error-context.md` (ผลลัพธ์ Playwright เก่า ปัญหาที่รู้แล้ว) |
| คำสั่งเดิม หลัง `mv ui/test-results artifacts/ui-test-results-324` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 1 | Gate 1 PASS; Gate 2 `Ran 1274 tests`, `OK (skipped=11)`; Gate 3 `Ran 14 tests`, `OK`; Gate 4 `Tests 97 passed (97)`; Gate 5 `4 passed`, `1 failed`: เทสต์ 5 หมดเวลารอ `optimizer-start` (แผนแถว 317 ยังไม่สร้าง) ไม่มี `_DeadlockError` ใน log |

หลัง verify เต็ม ย้าย `ui/test-results` ไปที่ `artifacts/ui-test-results-324b`
เพื่อไม่ให้ Gate 2 ครั้งถัดไปล้ม

## Limitations

- deadlock ขึ้นกับจังหวะเวลา เทสต์ล้ม 3 จาก 3 รอบบนโค้ดเดิมในเครื่องนี้ แต่
  เครื่องที่เร็วหรือช้ากว่ามากอาจซ่อนมันได้
- ข้อกล่าวอ้าง Level-0 ไม่เปลี่ยน ไม่เปลี่ยนฟิสิกส์ รูปแบบ API หรือ UI

## Follow-up

- พิจารณาย้าย import ไประดับโมดูลแบบเดียวกันใน `executors.py` และ `studies.py`
  หากการเริ่ม run พร้อมกันแสดง error เดียวกัน
- ถัดไป: แผนแถว 317 (พื้นที่ทำงาน AI Tune)
