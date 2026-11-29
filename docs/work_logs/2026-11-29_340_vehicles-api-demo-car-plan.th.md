# แผนงาน Work 340: API ยานพาหนะและรถเดโม (แถวแผน 8c)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_340_vehicles-api-demo-car-plan.md`

Status: Completed (ดู `2026-11-29_340_vehicles-api-demo-car-result.th.md`)

## วัตถุประสงค์

สร้างแถว 8c ของ `docs/plans/workbench_ui_v1/PLAN.md`: ที่เก็บยานพาหนะแบบถาวร,
API ยานพาหนะตาม `auto-loop-workbench/GOAL.md` หัวข้อ "Vehicle models",
`vehicle_id` ใน run, ยานพาหนะในตัว `demo_vehicle` ที่ใช้ค่าสังเคราะห์ทั่วไป และ
ไฟล์ `.glb` low-poly ที่สร้างด้วยโปรแกรม (ตัวถังและล้อสี่ล้อ เรขาคณิตต้นฉบับ)
รวมถึงเครื่องมือของผู้ช่วย AI สำหรับทุก route ใหม่

## ขอบเขตและไฟล์ที่วางแผน

- ไฟล์ใหม่ `src/formula_ultimate/workbench/vehicles.py`: `VehicleStore` ใต้
  `<data_dir>/vehicles/`, การตรวจไฟล์ยานพาหนะ (`VehicleValidationError` ระบุชื่อฟิลด์),
  การตรวจ header ของ `.glb`, record ของรถเดโม, `vehicle_sha256`
- ไฟล์ใหม่ `src/formula_ultimate/workbench/demo_model.py`: ตัวสร้าง `.glb` ของรถเดโม
  แบบ deterministic ด้วย Python ล้วน (binary glTF 2.0, หนึ่ง mesh ต่อชิ้น, ไม่เกิน 2 MB)
- ไฟล์ใหม่ `scripts/make_demo_vehicle_glb.py`: เขียน `.glb` ของรถเดโมไปยัง path
  (ค่าเริ่มต้นใต้ `artifacts/`) เพื่อให้โมเดล "สร้างโดยสคริปต์ของโปรเจกต์"
- `src/formula_ultimate/workbench/runs.py`: `submit(..., vehicle=None)`, ใช้พารามิเตอร์
  ของยานพาหนะเป็นฐาน, มี `vehicle_id`/`vehicle_name` ใน record (null เมื่อไม่มียานพาหนะ)
  และใน `list()`
- `src/formula_ultimate/workbench/app.py`: route ยานพาหนะเจ็ด route และการจัดการ
  `vehicle_id` ใน `POST /api/runs` (404 เมื่อไม่รู้จัก, 422 ระบุ `vehicle_id` เมื่อ study ไม่ตรง)
- `src/formula_ultimate/workbench/tools.py`: เครื่องมือสำหรับ route ยานพาหนะ;
  `start_run` รับ `vehicle_id`
- ไฟล์ใหม่ `tests/test_workbench_vehicles_store.py` (ข้ามเมื่อไม่มี FastAPI)

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_vehicles_store`
2. `python -m unittest discover -s auto-loop-workbench/acceptance -p "test_workbench_vehicles.py"`
   และ `-p "test_workbench_ai_tools.py"` (ต้องผ่านทั้งคู่)
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
4. รัน `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` แบบเต็ม และบันทึกผลแต่ละ gate
   คาดว่า Gate 5 `vehicle.spec.ts` จะยังล้มเหลวจนกว่าจะถึงแถว 8d

## เกณฑ์ความสำเร็จ

ชุด acceptance ยานพาหนะทั้งหมดและชุด AI tools ผ่าน; Gate 1-3 ผ่าน;
เทสต์ runs เดิมไม่เปลี่ยนและผ่าน

## ความเสี่ยง

- `.glb` ของรถเดโมต้องเป็น glTF 2.0 ที่ถูกต้องและมี mesh; ตรวจโดยการ parse ในเทสต์
  (header, JSON chunk, การจัดแนว BIN chunk, ขอบเขตของ accessor)
- route อัปโหลด raw body เป็น async; เครื่องมือเรียก store โดยตรงแต่ระบุ route ใน `api`
- run ของรถเดโมใช้เวลาหลายวินาทีต่อครั้ง; acceptance มีขีดจำกัด 300 s

## สิ่งที่ไม่ทำ

- ไม่มี UI (แถว 8d) ไม่มีคู่มือ (แถว 8e)
- โมเดล 3D ไม่เปลี่ยนผลลัพธ์ใด ๆ ไม่มีค่าจากรถ ทีม หรือแบรนด์จริง
- ไม่เปลี่ยนโมเดลฟิสิกส์
