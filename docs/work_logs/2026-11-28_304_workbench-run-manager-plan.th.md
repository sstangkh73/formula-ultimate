# แผนงาน Work 304: ตัวจัดการการรัน (run manager) ของ Workbench สำหรับ `full_race`

ต้นฉบับภาษาอังกฤษ: `2026-11-28_304_workbench-run-manager-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1 แถว "303" (run
manager) แถวในแผนใช้หมายเลขงานว่างถัดไป (ดู `auto-loop-workbench/progress.md`)

## วัตถุประสงค์

ให้ไคลเอนต์เริ่มรัน `full_race` ผ่าน HTTP ตรวจสถานะ และอ่านเมตริก
ข้อมูล replay, `result_sha256` และ telemetry ได้ การรันทำงานใน thread pool
เบื้องหลัง บันทึกไว้ใต้ `data_dir` และแอปใหม่บน `data_dir` เดิมยังเห็นอยู่
ข้อผิดพลาดของโมเดลเป็นสถานะของการรันที่มองเห็นได้ ไม่ใช่ HTTP 500

## ขอบเขต

- `src/formula_ultimate/workbench/executors.py` (ใหม่): executor หนึ่งตัวต่อ
  study โดย `full_race` เรียก `run_full_race` ผ่าน `full_race_inputs` และคืน
  outcome, เมตริก, ฟิลด์ replay, telemetry ความละเอียดเต็ม และ payload
  มาตรฐานสำหรับคำนวณ hash ส่วน study ที่ยังไม่แมป (`digital_race`,
  `corridor_lap`) ยกข้อผิดพลาด "not mapped yet" ที่ชัดเจน การรันจึงจบเป็น
  `failed` พร้อม `error` นั้น (รายการถัดไปจะแมป)
- `src/formula_ultimate/workbench/runs.py` (ใหม่): `RunManager` ที่ใช้
  `ThreadPoolExecutor` สถานะ `queued → running → completed|failed|invalid`
  บันทึก JSON แบบ atomic (`data_dir/runs/<run_id>/run.json`,
  `telemetry.json`) โหลดกลับตอนเริ่ม (การรันที่ค้าง `queued`/`running`
  เพราะเซิร์ฟเวอร์หยุด จะแสดงเป็น `failed` พร้อม `error` อธิบาย)
  ลดจำนวนจุด telemetry เหลือ ≤ 5000 จุดโดยเก็บจุดแรกและจุดสุดท้าย
  `result_sha256` = SHA-256 ของ JSON มาตรฐานของ study, model version,
  พารามิเตอร์ที่ resolve แล้ว, seed, outcome, เมตริก และ telemetry ความละเอียดเต็ม
- `src/formula_ultimate/workbench/app.py`: `POST /api/runs` (202),
  `GET /api/runs`, `GET /api/runs/{id}`, `GET /api/runs/{id}/telemetry`;
  `ParameterValidationError` และ `seed` ไม่ถูกต้อง → 422 ระบุชื่อฟิลด์;
  study ที่ไม่รู้จัก → 404; ปิด executor เมื่อแอปปิด
- `tests/test_workbench_runs.py` (ใหม่): ทดสอบ manager (วงจรสถานะ,
  determinism, sensitivity, การบันทึกและโหลดกลับ, การลดจุด, อินพุตโมเดลผิด
  กลายเป็น `invalid`, exception ที่ไม่คาดคิดกลายเป็น `failed`) และทดสอบ HTTP
  ซึ่งข้ามเมื่อไม่มี FastAPI

## การแมปฟิสิกส์และสถานะ

- outcome ของ `run_full_race` คือ `finished`, `depleted`, `failed` (ความร้อน)
  และ `timeout` เป็นผลทางฟิสิกส์ของการรันที่ถูกต้องเชิงตัวเลข: สถานะ
  `completed`, `outcome` = outcome ของโมเดล และเก็บ `reason` ไว้
- outcome `invalid` (ความล้มเหลวเชิงตัวเลขระหว่างรัน) → สถานะ `invalid`,
  `error` = reason ของโมเดล `RaceInputError`/`ValueError` จากการสร้างอินพุต
  โมเดล → สถานะ `invalid` พร้อมข้อความ exception อื่นใด → `failed`
  พร้อมชนิดและข้อความ
- `race_time_s` คือเวลาเข้าเส้นชัยเฉพาะเมื่อ outcome เป็น `finished`
  มิฉะนั้นเป็น `null` (การแข่งที่ไม่จบไม่มีเวลาแข่ง) ค่าเมตริกที่ไม่ finite
  กลายเป็น `null` และระบุใน `nonfinite_metrics` ไม่ถูกซ่อน
- Telemetry: zero-order hold จุดที่ *i* คือสถานะตอนเริ่มขั้น *i* พร้อมแรง
  ที่ใช้, derating และ energy residual ของขั้นนั้น จุดสุดท้ายถือสถานะปลาย
  พร้อมค่าของขั้นสุดท้าย ช่องสัญญาณในหน่วย SI: `distance_m`, `speed_mps`,
  `remaining_energy_j`, `temperature_k`, `derating_factor`,
  `applied_tractive_force_n`, `energy_accounting_residual_j`

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_runs -v`
2. `python -m unittest tests.test_workbench_studies tests.test_workbench_health -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` แล้วบันทึกผลแต่ละ gate

## เกณฑ์ความสำเร็จ

- เทสต์ใหม่ผ่าน; Gate 1 และ 2 ผ่าน
- Gate 3: `test_input_validation`, `test_run_list_and_persistence`,
  `test_determinism_and_sensitivity` และ subtest `full_race` ของ
  `test_every_study_runs_with_defaults` และ `test_telemetry` ผ่าน เทสต์ที่ต้อง
  ใช้ study อื่น, circuits, corridors, setups, compare, sweeps, optimizer
  หรือ assistant อาจยังล้มเหลว

## ความเสี่ยง

- การรันใน thread pool กับ lifespan ของ TestClient: การปิดต้องไม่ค้าง
  manager ยกเลิก future ที่รอคิวและรอตัวที่กำลังรัน
- แอปสองตัวบน `data_dir` เดียวกัน (เทสต์ persistence ของ acceptance):
  การโหลดกลับทำเครื่องหมายการรันที่ถูกขัดจังหวะเป็น `failed` ในหน่วยความจำ
  เท่านั้น จึงไม่เขียนทับเรคอร์ดที่ manager อีกตัวยังรันอยู่
- การแสดงค่า float ใน JSON ของ CPython เป็น deterministic อินพุตเท่ากันจึงให้
  hash เท่ากัน; NaN/inf ถูกแปลงเป็น `null` ก่อนคำนวณ hash

## สิ่งที่ไม่ทำ

- ไม่แมป `digital_race`/`corridor_lap`, circuits หรือ corridors (รายการถัดไป)
- ไม่มี endpoint หยุด/ยกเลิก (รายการ UI อาจเพิ่ม)
- ไม่แก้ `src/formula_ultimate/physics/` หรือ `simulation/`
