# แผนงาน Work 303: ทะเบียนการศึกษา (study registry) และสคีมาพารามิเตอร์ของ Workbench

ต้นฉบับภาษาอังกฤษ: `2026-11-28_303_workbench-study-registry-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1 แถว "302" (study
registry และ parameter schema) เนื่องจาก Work 301 ถูกใช้แก้บั๊กของลูป
ทุกรายการในแผนจึงใช้หมายเลขว่างถัดไป (ดู `auto-loop-workbench/progress.md`)

## วัตถุประสงค์

อธิบายทุก study ของ workbench เป็นข้อมูล: ชื่อ ระดับการอ้างผล (claim level)
เมตริกพร้อมหน่วยและทิศทางการหาค่าเหมาะสม และสคีมาพารามิเตอร์ (name, label,
หน่วย SI, default, ขอบเขต, group, description) ให้บริการที่ `GET /api/studies`
และ `GET /api/studies/{id}` และมีฟังก์ชันแปลงพารามิเตอร์ (resolution) หนึ่งตัว
ที่ endpoint run, setup, sweep และ optimizer ในอนาคตใช้ร่วมกัน

## ขอบเขต

- `src/formula_ultimate/workbench/studies.py` (ใหม่ ไม่ขึ้นกับ numpy และ
  FastAPI): `ParameterSpec`, `MetricSpec`, `StudySpec`, ทะเบียนของ
  `full_race`, `digital_race` และ `corridor_lap`, `get_study`,
  `resolve_parameters` และ `ParameterValidationError`
- การแมป `full_race`: ฟังก์ชันที่แปลงพารามิเตอร์ที่ resolve แล้วเป็นอินพุต
  `RaceVehicle` และ `RaceControl` ของ `physics/race.py` (`run_full_race`)
  โดยใช้ public API ของโมเดลเท่านั้น run manager (รายการถัดไป) จะเรียกใช้
- `src/formula_ultimate/workbench/app.py`: route ของ study สองตัว
- `tests/test_workbench_studies.py` (ใหม่): คุณสมบัติคงที่ของสคีมา การ resolve
  และตรวจสอบค่า การแมป `full_race` สร้างอินพุตโมเดลที่ถูกต้องและการรันค่า
  default จบการแข่งขัน; การทดสอบ HTTP ข้ามเมื่อไม่มี FastAPI

## สมมติฐานทางฟิสิกส์ (ค่า default ของ `full_race`)

ใช้หน่วย SI ทั้งหมด ค่า default เป็นรถที่นั่งเดียวระดับ Level-0 ปานกลาง
ไม่ใช่ข้อมูลที่วัดจริง: มวล 800 kg, drag area 1.2 m², สัมประสิทธิ์ความต้านทาน
การหมุน 0.012, แรงขับที่สั่ง 4500 N, พลังงานบนรถ 2.0e9 J, ความร้อนทิ้ง 20 kW,
กำลังไฟเสริม 500 W, ความจุความร้อน 2.0e5 J/K, การนำความร้อนแบบ passive
100 W/K, แบบ active 500 W/K ที่คำสั่งระบายความร้อน 0.5, เริ่ม derating 360 K,
ล้มเหลว 400 K, อุณหภูมิแวดล้อมและเริ่มต้น 300 K, time step 1 s, timeout
10000 s, สนาม `monaco_2026` (รายการแรกในแคตตาล็อก) การรันต้นแบบ
(`artifacts/workbench_proto/proto_full_race.py`) ใช้เวลา 0.16 s ได้ outcome
`finished` ที่ 3371.3 s

`digital_race` และ `corridor_lap` ได้สคีมาในงานนี้ (ชุด acceptance ต้องการทั้ง
สามตัวใน `/api/studies`) ส่วนการแมปไปยังโมเดลเป็นรายการถัดไปในแผน ค่า default
ของ `corridor_lap` มาจาก `config/vehicle/integrated_level0_lap_gate_v1.json`

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_studies -v`
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` แล้วบันทึกผลแต่ละ gate

## เกณฑ์ความสำเร็จ

- การทดสอบใหม่ผ่าน; Gate 1 และ 2 ผ่าน
- Gate 3 `test_study_schema` ผ่าน การทดสอบ Gate 3 อื่นอาจยังล้มเหลว
  (endpoint การรันเป็นรายการถัดไป)

## ความเสี่ยง

- พารามิเตอร์ต้องเป็นตัวเลข (สัญญา: ไม่ใช่ตัวเลข → 422) งานนี้จึงตรึงสนามของ
  `full_race` ไว้ ตัวเลือกสนามแบบตัวเลขหรือฟิลด์แยกเหลือไว้ให้รายการถัดไป
- ชุดพารามิเตอร์ที่อยู่ในขอบเขตอาจยังถูกโมเดลปฏิเสธ (เช่น อุณหภูมิเริ่ม
  derating ≥ อุณหภูมิล้มเหลว) ต้องแสดงเป็นการรัน `invalid` ที่สังเกตได้ ไม่ใช่
  การ clamp; ขอบเขตของอุณหภูมิสองค่านี้ไม่ซ้อนกัน ช่วง default จึงถูกต้องเสมอ

## สิ่งที่ไม่ทำ

- ไม่มี run manager, telemetry หรือการเก็บถาวร (รายการถัดไป)
- ไม่แก้ `src/formula_ultimate/physics/` หรือ `simulation/`
