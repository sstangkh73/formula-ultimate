# ผลงาน Work 310: ตัวหาค่าเหมาะสมแบบกำหนด seed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_310_workbench-seeded-optimizer-result.md`

แผน: `2026-11-29_310_workbench-seeded-optimizer-plan.md` Status: Completed

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/optimizer.py` (ใหม่): `OptimizationManager`,
  `OptimizationValidationError`, `MAX_OPTIMIZATION_BUDGET = 200`,
  `MAX_OPTIMIZATION_VARIABLES = 8`, `INTERRUPTED_OPTIMIZATION_ERROR`, `_score`
- `src/formula_ultimate/workbench/app.py`: `POST /api/optimizations` (202),
  `GET /api/optimizations`, `GET /api/optimizations/{id}`; pool ของ optimizer
  ปิดก่อน pool ของรันใน lifespan
- `tests/test_workbench_optimizer.py` (ใหม่ 10 เทสต์; เทสต์ HTTP ข้ามเมื่อไม่มี FastAPI)

## ผู้ทำ

Codex เขียนโมดูล route และเทสต์จาก `artifacts/codex310_task.md`
(log `auto-loop-workbench/.loop/codex/20261129-025140.log`) Codex รัน Python
ใน sandbox ไม่ได้ (`EPERM`) Claude รีวิว diff และแก้:

- **baseline ที่ถูกย้ายเข้ากล่องไม่ได้ถูกใช้** `create` คำนวณ baseline ที่ย้ายเข้า
  กล่องของตัวแปรแต่ไม่ได้บันทึก `_optimize` จึงประเมิน base parameters ดิบ
  ถ้ากล่องไม่ครอบค่าฐาน การประเมิน baseline จะอยู่นอกขอบเขต ตอนนี้เรคคอร์ดเก็บ
  `baseline_parameters` และการค้นหาเริ่มจากค่านั้น
- ย้าย `import time` ไประดับโมดูล ลบตัวแปรที่ไม่ได้ใช้
- เทสต์: ข้อความ error ต้องระบุชื่อพารามิเตอร์, กรณีตัวแปรซ้ำ, ไม่มีการบันทึก
  optimization หลังคำขอที่ถูกปฏิเสธ, รัน baseline เองมีค่าที่ถูกย้ายแล้ว,
  การโหลดใหม่แสดงทั้งสองเรคคอร์ด, การตรวจ HTTP สำหรับ `metric`, `direction`,
  `claim_level`, 422 นอกขอบเขตที่ระบุชื่อพารามิเตอร์ และ budget 1 → 422

## การตัดสินใจ

- อัลกอริทึม: baseline ต่อด้วยตัวอย่างสุ่มสม่ำเสมอแบบกำหนด seed `(budget - 1) // 2`
  จุด แล้วเป็น (1+1) evolution strategy รอบจุดที่ดีที่สุดในพิกัด normalise
  (ก้าว 0.2, ×1.5 เมื่อสำเร็จ, ×0.6 เมื่อไม่สำเร็จ, ต่ำสุด 1e-3, สูงสุด 0.5)
  ใช้ numpy `default_rng(seed)` เท่านั้น เป็นการค้นหาเฉพาะที่ ผลคือ "ดีกว่า baseline"
  ไม่ใช่จุดเหมาะสมที่สุดที่พิสูจน์แล้ว
- ค่าฐานที่อยู่นอกกล่องของตัวแปรจะถูกย้ายไปขอบกล่องที่ใกล้ที่สุดสำหรับการประเมิน
  baseline และระบุใน `projected_variables`; `base_parameters` ของคำขอยังคงเดิม
  ในเรคคอร์ด ขอบเขตของผู้ใช้ไม่ถูก clamp: ขอบเขตนอกขอบเขต study ให้ 422
- การประเมินที่ failed, invalid หรือไม่จำกัดได้คะแนน `+inf` ยังแสดงพร้อมสถานะและ
  error และ optimization ยังจบเป็น `completed` ถ้าไม่มีค่าจำกัดเลย `best` คือ baseline
- optimization ที่ยัง `queued`/`running` ตอนโหลดใหม่กลายเป็น `failed` พร้อม
  `INTERRUPTED_OPTIMIZATION_ERROR` และไม่ถูกทำต่อ

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python -m unittest tests.test_workbench_optimizer -v` | 0 | `Ran 10 tests`, `OK` |
| `python -m unittest auto-loop-workbench/acceptance/test_workbench_api.py -k test_optimizer -k test_sweeps` | 0 | `Ran 2 tests`, `OK` |
| `python -m unittest tests.test_workbench_sweeps tests.test_workbench_runs` | 0 | `Ran 22 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 PASS (`Ran 1262 tests`, `OK (skipped=11)`); Gate 3 FAIL (`Ran 14 tests`, `failures=1` เหลือเพียง `test_assistant`); ยังไม่ถึง Gate 4 และ 5 |

verify เต็มรวม gate ของ `-RegressionOnly` (1 และ 2) แล้ว จึงไม่ได้รันซ้ำ

## ข้อจำกัด

- ไม่มีการยกเลิก optimization ของ `corridor_lap` ใช้ราว 43 วินาทีต่อการประเมิน
  และการปิดแอปจะรอให้ optimization ที่กำลังรันใช้ budget จนหมด
- วัตถุประสงค์เดียว (primary metric ของ study) ผลเป็น Level-0 เท่านั้น
- รายงาน bridge-test ของ 308 ยังเปิดอยู่; verify ของ runner อาจยังล้มที่ Gate 2
  ขณะที่ shell ของเอเจนต์ผ่าน

## งานต่อไป

- Work 311: AI assistant (`POST /api/assistant/explain`, provider `fake` และ
  `anthropic`, 503 ที่ระบุ `ANTHROPIC_API_KEY`)
