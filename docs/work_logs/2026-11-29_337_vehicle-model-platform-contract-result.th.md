# ผล Work 337: สัญญาสำหรับโมเดลรถที่โหลดได้ พร้อมแรงกดและน้ำมัน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_337_vehicle-model-platform-contract-result.md`

แผน: `2026-11-29_337_vehicle-model-platform-contract-plan.md`

Status: Completed

work item ของ owner session Claude เขียนสัญญาและการทดสอบ acceptance ไม่มีโค้ดของ
ฟีเจอร์ loop จะสร้าง Phase 8 ต่อ (Codex เขียน Claude ตรวจ)

## ไฟล์ที่เปลี่ยน

- `docs/plans/workbench_ui_v1/PLAN.md` และ `.th.md`: Phase 8 แถว 8a-8e และกฎ;
  สิ่งที่ไม่ทำเรื่องฟิสิกส์ระบุแบบจำลองใหม่เดียวที่อนุญาต
- `auto-loop-workbench/GOAL.md` และ `.th.md`: ประโยคข้อยกเว้นเรื่องฟิสิกส์ และหัวข้อ
  "Vehicle models" (ฟังก์ชันและสมการฟิสิกส์, study `aero_lap_race`, ไฟล์รถ, รถเดโม,
  vehicles API, test id ของ UI รถ)
- `auto-loop-workbench/acceptance/test_workbench_vehicles.py` (ใหม่): การทดสอบ
  ฟิสิกส์แบบสูตรปิด 4 ข้อ และการทดสอบ API 18 ข้อ
- `auto-loop-workbench/acceptance/e2e/vehicle.spec.ts` (ใหม่): รถเดโมใน 3D และการรัน
  ที่ลดแรงกด; การนำเข้า การอัปโหลด `.glb` และการส่งออก
- `auto-loop-workbench/progress.md` และ `.th.md`: บันทึกของ owner session
- แผนและผลนี้ (EN/TH)

## การตัดสินใจ

- เจ้าของเลือก: ไฟล์รถพร้อมโมเดล 3D; แบบจำลองรอบสนามใหม่ที่มีแรงกด; น้ำมันเป็นลิตร;
  Codex สร้างผ่าน loop
- สัญญาฟิสิกส์กำหนดสมการ (ขีดจำกัดโค้ง, ขีดจำกัดกำลังและแรงยึดเกาะ, การเบรก,
  พลังงานและมวลน้ำมัน) เพื่อให้การทดสอบสูตรปิดแม่นยำ และปล่อยให้ loop ออกแบบผังสนาม
  และค่าของรถเดโม
- การทดสอบคำนวณจากการรันรถเดโม (น้ำมันต่อรอบ) แทนตัวเลขตายตัว แบบจำลองที่ซื่อตรงซึ่ง
  มีค่ารถเดโมต่างไปจึงยังผ่าน
- โมเดล 3D ใช้แสดงผลเท่านั้น และต้องเป็นรูปทรงต้นฉบับจากสคริปต์ของโครงการ ค่าของรถ
  เป็นค่าสังเคราะห์ทั่วไป

## การตรวจสอบ

- `python -m unittest auto-loop-workbench/acceptance/test_workbench_vehicles.py`
  -> `Ran 22 tests` การทดสอบฟิสิกส์ 4 ข้อ error เพราะยังไม่มีโมดูล
  `formula_ultimate.physics.aero_lap` และการทดสอบ API 18 ข้อล้มเหลวด้วย
  `unknown study: aero_lap_race` หรือ `404 Not Found` การรันครั้งแรกพบบั๊กใน
  การทดสอบ (`TypeError: Object of type TextTestResult is not JSON serializable`
  เพราะ helper ชื่อ `run` ไปบัง `TestCase.run`) เปลี่ยนชื่อเป็น `start` ก่อนรันนี้
- `npx playwright test --config e2e-acceptance/playwright.config.ts --list`
  -> `Total: 9 tests in 4 files` รวมการทดสอบทั้งสองข้อของ `vehicle.spec.ts`
- `python -m unittest auto-loop-workbench/acceptance/test_workbench_api.py auto-loop-workbench/acceptance/test_workbench_ai_tools.py auto-loop-workbench/acceptance/test_workbench_handin.py`
  -> `Ran 23 tests`, `OK`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  -> exit 0 (regression gate 1-2 ผ่าน)

## ข้อจำกัด

- สัญญาฟิสิกส์ยังไม่ได้ตรวจกับโค้ดที่รันจริง ถ้าแบบจำลองที่ซื่อตรงทำให้การทดสอบใด
  ผ่านไม่ได้ loop ต้องรายงานในรายงานปัญหาแทนการลดความเข้มของการทดสอบ และเจ้าของ
  เป็นผู้ตัดสิน
- Gate 5 ใช้พอร์ต 8765 ถ้าแอป workbench เปิดค้างอยู่บนพอร์ตนั้น Gate 5 จะล้มเหลวเมื่อ
  loop ไปถึง

## งานต่อ

รัน loop สำหรับ Phase 8
