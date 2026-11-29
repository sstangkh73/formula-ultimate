# ผล Work 323: ลูกทุกตัวของพื้นที่ทำงานมีคอลัมน์กริดของตัวเอง viewport จึงแสดงผล

ต้นฉบับภาษาอังกฤษ: `2026-11-29_323_work-area-grid-columns-result.md`

Status: Completed

แผน: `2026-11-29_323_work-area-grid-columns-plan.md` รายงานบั๊ก:
`docs/problem_reports/2026-11-29_323_work-area-grid-hides-viewport.md`
(Resolved, Work 323)

## ไฟล์ที่เปลี่ยน

- `ui/src/shell/Shell.tsx`: แม่แบบคอลัมน์ของ `.fu-work-area` เป็น
  `${browserWidth}px 5px minmax(0, 1fr) 5px ${propertyWidth}px` หนึ่งแทร็กต่อ
  หนึ่งลูก (browser, splitter, คอลัมน์กลาง, splitter, property panel)
- `ui/src/shell/WorkAreaGrid.test.tsx` (ใหม่): เทสต์ถดถอย 2 ตัว: จำนวนแทร็ก
  เท่ากับจำนวนลูก; คอลัมน์กลางเป็นแทร็ก `fr` เพียงตัวเดียวและเป็น
  `minmax(0, 1fr)` ส่วน browser และ property panel อยู่บนแทร็ก px แรกและสุดท้าย
- รายงานปัญหา 323 (+ `.th.md`), แผนและผลนี้ (+ `.th.md`),
  `auto-loop-workbench/progress.md` (+ `.th.md`)

## การตัดสินใจ

- แทร็กของ splitter กว้าง 5 px ตรงกับ `.fu-splitter-vertical { width: 5px }`
- แทร็กกลางเป็น `minmax(0, 1fr)` เพื่อไม่ให้เนื้อหากว้าง (กราฟ, canvas three.js)
  ดัน property panel ออกนอกจอ
- Gate 2 เจอไฟล์ `ui/test-results/*/error-context.md` สองไฟล์ที่เหลือจาก Gate 5
  ที่ล้มเหลวรอบก่อน; `tests/test_repository_contract.py` (เทสต์ที่ถูกป้องกัน)
  ไม่ยกเว้น `test-results` ไดเรกทอรีนี้เป็นผลลัพธ์ที่สร้างขึ้นและถูก gitignore
  จึงย้ายไปที่ `artifacts/w323_playwright-test-results/` เรื่องนี้ต้องให้เจ้าของ
  แก้: ดูงานต่อ

## ผู้ทำงาน

Claude เขียนการแก้และเทสต์ ตามกฎข้อยกเว้น: `bash
auto-loop-workbench/tools/codex.sh "<task>"` ถูกชั้นสิทธิ์ของเครื่องมือปฏิเสธ
สองครั้ง (`This command requires approval`) ครั้งหนึ่งด้วย path สัมพัทธ์และอีก
ครั้งด้วย path เต็ม จึงไม่มี log ของ Codex spec งานของ Codex อยู่ที่
`artifacts/codex323_task.md`

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npx vitest run src/shell/WorkAreaGrid.test.tsx` (แม่แบบเดิม) | 1 | `expected [ '220px', '1fr', '280px' ] to have a length of 5 but got 3`; `Tests 2 failed (2)` |
| คำสั่งเดียวกัน แม่แบบที่แก้แล้ว | 0 | `Tests 2 passed (2)` |
| สคริปต์วัดเลย์เอาต์ใน Edge `artifacts/diag/viewport.mjs` ที่ 1280×800 | 0 | ก่อน: พื้นที่ทำงาน `rows 24px 597px`, viewport 280×0; หลัง: `rows 621px`, `cols 220px 5px 770px 5px 280px`, viewport 770×377 |
| `python scripts/validation/check_material_publication_boundary.py` (Gate 1) | 0 | `material publication boundary: PASS` |
| `python -m unittest discover -s tests` (Gate 2) | 0 | `Ran 1273 tests`, `OK (skipped=11)` (รอบแรก: ล้ม 2 จาก `ui/test-results` ที่ค้าง ดูการตัดสินใจ) |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 0 | `Ran 14 tests`, `OK` |
| `npm run build` ใน `ui/` (Gate 4) | 0 | `built` มีแค่คำเตือนขนาด chunk |
| `npm run test` ใน `ui/` (Gate 4) | 0 | `Test Files 28 passed (28)`, `Tests 97 passed (97)` |
| `npx --prefix ui playwright test --config ui/e2e-acceptance/playwright.config.ts -g "CAD-style shell"` (Gate 5, test 1) | 0 | `ok 1 … CAD-style shell is complete (1.3s)`, `1 passed` |

`verify.ps1` เองถูกชั้นสิทธิ์ปฏิเสธใน session นี้ จึงรันคำสั่งของแต่ละ gate แยกกัน
เทสต์ Gate 5 อื่นไม่ได้รันซ้ำ; test 5 (`optimizer-start`) ยังล้มเหลวจนกว่าจะถึง
แผนแถว 317

## ข้อจำกัด

- Vitest (jsdom) ตรวจสตริงแม่แบบ ไม่ใช่เลย์เอาต์ที่คำนวณจริง เลย์เอาต์จริง
  ตรวจหนึ่งครั้งใน Edge ด้วยสคริปต์วัด
- คำกล่าวอ้าง Level-0 ไม่เปลี่ยน; ไม่เปลี่ยนฟิสิกส์หรือ API

## งานต่อ

- บั๊กใหม่ที่เห็นใน log เซิร์ฟเวอร์ของ Gate 5: คำขอแรกพร้อมกันไปที่
  `/api/circuits` และ `/api/corridors` ทำให้เกิด
  `_frozen_importlib._DeadlockError: deadlock detected by
  _ModuleLock('formula_ultimate.physics.corridor')` และ
  `KeyError: 'formula_ultimate.physics'` จากการ import แบบ lazy ใน
  `src/formula_ultimate/workbench/catalogues.py` (บรรทัด 24 และ 70) ได้ HTTP 500
  เป็นรายการถัดไป (Work 324) ตามหลักบั๊กก่อน
- เจ้าของ: `tests/test_repository_contract.py` ควรยกเว้น `test-results` และ
  `playwright-report` ด้วย (ผลลัพธ์ Playwright ที่ถูก gitignore) จนกว่าจะแก้
  Gate 5 ที่ล้มเหลวจะทำให้ Gate 2 รอบถัดไปล้มเหลว
- จากนั้นแผนแถว 317 (workspace AI Tune)
