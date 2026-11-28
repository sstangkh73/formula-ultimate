# ผลงาน Work 304: ตัวจัดการการรัน (run manager) ของ Workbench สำหรับ `full_race`

ต้นฉบับภาษาอังกฤษ: `2026-11-28_304_workbench-run-manager-result.md`

แผน: `2026-11-28_304_workbench-run-manager-plan.md` Status: Completed

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/executors.py` (ใหม่): `StudyResult`,
  `ModelInputError`, `StudyNotMappedError`, `run_full_race_study` (เรียก
  `run_full_race` ผ่าน `full_race_inputs`; เมตริก, ฟิลด์ replay, สรุป residual,
  telemetry แบบ zero-order hold ในหน่วย SI), ทะเบียน `EXECUTORS`
  (`digital_race` และ `corridor_lap` ยกข้อผิดพลาด "no model mapping yet")
- `src/formula_ultimate/workbench/runs.py` (ใหม่): `RunManager` (thread pool
  2 worker, `queued → running → completed|failed|invalid`, บันทึก JSON แบบ atomic
  ใต้ `data_dir/runs/<run_id>/`, โหลดกลับ, การรันที่ถูกขัดจังหวะแสดงเป็น `failed`
  ในหน่วยความจำเท่านั้น), `result_sha256`, `downsample_indices`,
  `downsample_telemetry` (≤ 5000 จุด เก็บจุดแรกและจุดสุดท้าย)
- `src/formula_ultimate/workbench/app.py`: `POST /api/runs` (202),
  `GET /api/runs`, `GET /api/runs/{id}`, `GET /api/runs/{id}/telemetry`, 422
  สำหรับพารามิเตอร์, `seed` และ `study_id` โดยระบุชื่อฟิลด์, 404 สำหรับ study
  หรือ run ที่ไม่รู้จัก, ปิด run pool ใน lifespan ของแอป
- `tests/test_workbench_runs.py` (ใหม่, 16 test; test HTTP ข้ามเมื่อไม่มี FastAPI)

## การตัดสินใจ

- Claude ทำเอง ไม่ใช้ Codex: งานนี้กำหนดรูปแบบเรคอร์ดการรัน การแมปสถานะ และการ
  คำนวณ hash ที่ทุกงานถัดไปต้องใช้ จึงเป็นงานออกแบบมากกว่างานเขียนโค้ดที่มีขอบเขตแคบ
- outcome ของโมเดล `finished`, `depleted`, `failed` (ความร้อน) และ `timeout`
  เป็นผลทางฟิสิกส์ของการรันที่ถูกต้องเชิงตัวเลข สถานะการรันจึงเป็น `completed`
  และ `outcome` เก็บ outcome ของโมเดล outcome `invalid` → สถานะ `invalid`
  พร้อม `error`; โมเดลปฏิเสธอินพุต → `invalid`; exception อื่นใด → `failed`
  พร้อมชนิดและข้อความ
- `race_time_s` เป็น `null` เว้นแต่การแข่งจบ
- `result_sha256` ครอบคลุม study, model version, พารามิเตอร์ที่ resolve แล้ว,
  seed, status, outcome, เมตริก และ telemetry ความละเอียดเต็ม ไม่รวม run id
  และเวลา ค่า float ที่ไม่ finite กลายเป็น `null` ก่อนคำนวณ hash
- telemetry ถูกเก็บแบบลดจุด (รายงาน `source_point_count`, `downsampled`)
  ส่วน hash ใช้ความละเอียดเต็ม
- ไม่พบชุดพารามิเตอร์ภายในขอบเขตที่ทำให้โมเดลปฏิเสธอินพุต จึงทดสอบเส้นทางนั้น
  ด้วย executor ที่ฉีดเข้าไป

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python -m unittest tests.test_workbench_runs tests.test_workbench_studies tests.test_workbench_health` | 0 | `Ran 36 tests`, `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -v` | 1 | `Ran 14 tests`, `FAILED (failures=12)`; ผ่านแล้ว: `test_health`, `test_study_schema`, `test_input_validation`, `test_run_list_and_persistence`, `test_determinism_and_sensitivity`, subtest `full_race` ของ `test_every_study_runs_with_defaults` และ `test_telemetry` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 PASS (`Ran 1205 tests`, `OK (skipped=11)`); Gate 3 FAIL ตามคาด (`failures=12` ลดจาก 19); Gate 4 และ 5 ยังไม่ถึง (สคริปต์ exit 3) |

## ข้อจำกัด

- การรัน `digital_race` และ `corridor_lap` จบเป็น `failed` ("no model mapping
  yet"); ยังไม่มี endpoint circuits และ corridors
- ไม่มี endpoint หยุด/ยกเลิก ผลลัพธ์ยังเป็น Level-0 reduced-order ไม่ได้รับการ
  ยืนยันทางฟิสิกส์

## งานต่อไป

- Work 305: executor ของ `digital_race` และ `corridor_lap`, `/api/circuits`,
  `/api/corridors`
