# แผน Work 339: สตัดี `aero_lap_race` (แถว 8b ของแผน)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_339_aero-lap-race-study-plan.md`

Status: Completed

## วัตถุประสงค์

ลงทะเบียนสตัดี `aero_lap_race` ในทะเบียนสตัดีของ workbench และเชื่อมกับโมเดล
Level-0 `formula_ultimate.physics.aero_lap.simulate_aero_lap_race` (Work 338)
เพื่อให้ `GET /api/studies/aero_lap_race` และ `POST /api/runs` ใช้งานได้ ด้วย
พารามิเตอร์ หน่วย เมตริก และช่องเทเลเมทรีตาม `auto-loop-workbench/GOAL.md`
หัวข้อ "Vehicle models"

## ขอบเขต

- `src/formula_ultimate/workbench/studies.py`: สเปก `AERO_LAP_RACE` ใหม่
  (13 พารามิเตอร์ตามหน่วยใน GOAL, 9 เมตริกตามทิศทางใน GOAL, เมตริกหลัก
  `race_time_s`, claim level มีคำว่า `Level-0` และ `synthetic`, คำอธิบายระบุ
  1 L = 0.001 m^3) และ `aero_lap_inputs`
- `src/formula_ultimate/workbench/executors.py`: `run_aero_lap_study` และรายการ
  `EXECUTORS["aero_lap_race"]` ช่องเทเลเมทรี `distance_m`, `speed_mps`, `x_m`,
  `y_m`, `downforce_n`, `fuel_remaining_l`, `lap`, `mass_kg`; การลดจำนวนจุดให้
  ไม่เกิน 5000 จุดยังอยู่ใน `runs.py`
- ไฟล์ใหม่ `tests/test_workbench_aero_lap_study.py` (ข้ามเมื่อไม่มี FastAPI)

## ค่าเริ่มต้น (สังเคราะห์ ทั่วไป)

750 kg, CdA 1.1 m^2, ClA 3.0 m^2, mu 1.6, 400 kW, Crr 0.012, ประสิทธิภาพ 0.30,
60 L, 3.2e7 J/L, 0.75 kg/L, 10 รอบ, 1.2 kg/m^3, ระยะก้าว 5 m การทดลอง
(`artifacts/probe339.py`) ได้ประมาณ 3.6 L ต่อรอบ ผล `finished` ใช้เวลาจริง
0.09 s สำหรับ 10 รอบ

## การตรวจสอบ

- `python -m unittest tests.test_workbench_aero_lap_study tests.test_workbench_studies tests.test_workbench_runs`
- `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_vehicles.py`
  และบันทึกว่าการทดสอบใดผ่าน (การทดสอบสตัดีและรันที่ไม่มี `vehicle_id` ควรผ่าน
  ส่วนการทดสอบรถเดโมรอแถว 8c)
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gate 1 และ 2 ต้องผ่าน) แล้วรัน verify เต็ม (Gate 3 ยังล้มจนกว่าจะถึง 8c)

## เกณฑ์ความสำเร็จ

`test_study_schema` ของชุดทดสอบรับรองยานพาหนะผ่าน การทดสอบหน่วยใหม่ผ่าน
Gate 1 และ 2 ผ่าน และไม่มีชุดทดสอบเดิมถดถอย

## ความเสี่ยง

- ผู้ให้บริการแชตจำลอง (fake) จับคู่ id ของสตัดีในข้อความ id ใหม่ต้องไม่ทำให้
  การทดสอบแชตเดิมพัง
- `race_laps` ที่ไม่เป็นจำนวนเต็มเป็นตัวเลขในขอบเขต แต่โมเดลปฏิเสธ ต้องจบเป็น
  `invalid` พร้อมข้อความของโมเดล ห้ามปัดเศษ

## สิ่งที่ไม่ทำ

API ยานพาหนะ รถเดโม และ `vehicle_id` ในรัน (แถว 8c); UI (แถว 8d, 8e);
การแก้ไขใด ๆ ใน `physics/aero_lap.py`
