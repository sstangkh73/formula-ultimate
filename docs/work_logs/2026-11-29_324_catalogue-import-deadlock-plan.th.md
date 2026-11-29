# แผน Work 324: deadlock ของ lazy import ในแค็ตตาล็อก (บั๊ก 324)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_324_catalogue-import-deadlock-plan.md`

Status: Completed

## Objective

การเรียก `list_circuits` และ `list_corridors` ครั้งแรกพร้อมกันต้องไม่ยก
`_DeadlockError` หรือ `KeyError` จากการ import รายงานปัญหา:
`docs/problem_reports/2026-11-29_324_catalogue-lazy-import-deadlock.md`

## Scope and planned files

- `src/formula_ultimate/workbench/catalogues.py`: ย้าย import ฟิสิกส์สามจุด
  ระดับฟังก์ชันไปไว้ระดับโมดูล
- ใหม่ `tests/test_workbench_catalogue_concurrency.py`: regression test แบบ
  subprocess (ใช้แค่ standard library ไม่ต้องมี FastAPI) ล้มบนโค้ดเดิม
- รายงานปัญหา แผนนี้ ผลลัพธ์ ไฟล์ progress (อังกฤษและไทย)

## Validation

- `python -m unittest tests.test_workbench_catalogue_concurrency tests.test_workbench_catalogues -v`
- พิสูจน์ว่าเทสต์ใหม่ล้มกับ `catalogues.py` เดิม (ไม่ใช้ stash: รันกับสำเนา
  `git show HEAD:...` ใน `artifacts/`)
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gate 1 และ 2) แล้วตามด้วย verify เต็มเพราะแตะ API

## Success criteria

เทสต์ใหม่ผ่าน 5 จาก 5 ครั้งเมื่อแก้แล้ว และล้มบนโค้ดเดิม Gate 1 และ 2 ผ่าน

## Risks

- deadlock ขึ้นกับจังหวะเวลา เทสต์ใช้ 8 เธรดและ barrier และทำซ้ำหลายรอบใน
  subprocess เดียวเพื่อให้เชื่อถือได้
- โมดูล workbench อื่น (`executors.py`, `studies.py`) ใช้รูปแบบ lazy เดียวกัน
  และรันในเธรดของ run manager อยู่นอกขอบเขตงานนี้ บันทึกเป็นงานต่อไป
  เว้นแต่เทสต์จะแสดงว่าล้ม

## Non-goals

ไม่เปลี่ยนฟิสิกส์ ไม่เปลี่ยนรูปแบบ API ไม่เปลี่ยน UI
