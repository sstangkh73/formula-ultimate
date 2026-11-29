# ผลลัพธ์ Work 339: สตัดี `aero_lap_race` (แถว 8b ของแผน)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_339_aero-lap-race-study-result.md`

แผน: `2026-11-29_339_aero-lap-race-study-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/studies.py`: สเปก `AERO_LAP_RACE` ใหม่
  (13 พารามิเตอร์ตามหน่วยใน GOAL, 9 เมตริกตามทิศทางใน GOAL, เมตริกหลัก
  `race_time_s`, claim level มี `Level-0` และ `synthetic`, คำอธิบายมี
  "1 L = 0.001 m^3") ลงทะเบียนใน `STUDIES`; ฟังก์ชันใหม่
  `aero_lap_inputs(parameters)` แปลงเป็น `AeroLapInputs`
- `src/formula_ultimate/workbench/executors.py`: `run_aero_lap_study` และ
  `EXECUTORS["aero_lap_race"]` ช่อง `distance_m`, `speed_mps`, `x_m`, `y_m`,
  `downforce_n`, `fuel_remaining_l`, `lap`, `mass_kg`; replay มีชื่อสนาม
  ความยาวรอบ ระยะก้าว จำนวนรอบ และ seed; residuals มีค่าสูงสุดและค่าคงเหลือ
  พลังงานรายรอบ
- ไฟล์ใหม่ `tests/test_workbench_aero_lap_study.py` (11 การทดสอบ: executor 7
  และ HTTP 4 ที่ข้ามเมื่อไม่มี FastAPI)

## การตัดสินใจ

- ค่าเริ่มต้นเป็นค่าสังเคราะห์ทั่วไปจากบันทึก Work 338 (750 kg, CdA 1.1,
  ClA 3.0, mu 1.6, 400 kW, Crr 0.012, ประสิทธิภาพ 0.30, 60 L, 3.2e7 J/L,
  0.75 kg/L, 10 รอบ, 1.2 kg/m^3, 5 m) รันค่าเริ่มต้นจบการแข่งขันโดยใช้
  ประมาณ 3.6 L ต่อรอบ
- ขอบเขต `fuel_load_l` คือ [0, 200] L; 0 L ใช้ได้และจบทันทีเป็น
  `fuel_exhausted` ซึ่งเป็นผลที่ถูกต้อง
- ไม่ปัดเศษ `race_laps`: ค่าที่ไม่เป็นจำนวนเต็มส่งต่อให้โมเดล ซึ่งยก
  `AeroLapInputError` และรันจบเป็น `invalid` พร้อมข้อผิดพลาดที่ระบุ `race_laps`
- โมเดลเป็นแบบกำหนดแน่นอน seed ถูกบันทึกใน `replay` เท่านั้น
- ไม่ดักจับ `AeroLapNumericalError` ตัวจัดการรันจึงบันทึกเป็น `failed`
- ไม่ได้รัน `verify.ps1` เต็ม: ทราบอยู่แล้วว่า Gate 3 ล้มจนถึงแถว 8c การรัน
  เต็มจะรัน Gate 2 ซ้ำ (11 นาที) แล้วหยุดที่ Gate 3 จึงรัน Gate 3 โดยตรงแทน
  (ด้านล่าง) ไม่ได้รัน Gate 4 และ 5 (ไม่มีการเปลี่ยน UI)

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
| --- | --- | --- |
| `python -m unittest tests.test_workbench_aero_lap_study tests.test_workbench_studies tests.test_workbench_runs tests.test_workbench_chat` | 0 | `Ran 57 tests`, `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_vehicles.py` | 1 | `Ran 22 tests`, `FAILED (failures=14, errors=1)`; ผ่าน 7 รวม `test_study_schema` และ `AeroLapPhysics` ทั้ง 4 |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1351 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 1 | `Ran 45 tests`, `FAILED (failures=14, errors=1)`; ทุกความล้มเหลวอยู่ใน `VehicleContract` (verify ล่าสุดของ runner มี 18) |

ความล้มเหลว 15 รายการที่เหลือคือ 404 จาก `/api/vehicles` และ
`KeyError: 'vehicle_id'` ในระเบียนรัน: แถว 8c ของแผน

## ผู้ทำ

Codex เขียนโค้ดตามสเปกและการทดสอบจาก `artifacts/codex339_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-231806.log`) sandbox ของ Codex รัน
การทดสอบ HTTP ไม่ได้ (`WinError 5`) Claude เขียนสเปก เลือกค่าเริ่มต้นจากการ
ทดลองโมเดล (`artifacts/probe339.py`) ตรวจ diff และรันการทดสอบทั้งหมด ไม่มีการ
แก้หลังรีวิว

## ข้อจำกัด

- Level-0 สนามสังเคราะห์เท่านั้น ยังไม่มีที่เก็บยานพาหนะ `POST /api/runs`
  จึงยังไม่สนใจ `vehicle_id`
- แผนที่สนามและมุมมอง 3D ใน Circuit workspace ยังไม่แสดงรัน `aero_lap_race`
  (แถว 8d/8e)

## งานต่อไป

Work 340 แถว 8c: API ยานพาหนะ รถเดโมและไฟล์ `.glb` ของมัน
`vehicle_id`/`vehicle_name` ในรัน และเครื่องมือของผู้ช่วยสำหรับเส้นทางใหม่
