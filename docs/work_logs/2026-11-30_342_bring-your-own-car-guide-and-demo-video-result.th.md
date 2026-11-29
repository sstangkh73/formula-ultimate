# ผล Work 342: คู่มือ "Bring your own car" และสคริปต์คลิปเดโม

ต้นฉบับภาษาอังกฤษ: `2026-11-30_342_bring-your-own-car-guide-and-demo-video-result.md`

Status: Completed

แผน: `2026-11-30_342_bring-your-own-car-guide-and-demo-video-plan.md`

## ไฟล์ที่เปลี่ยน

- `docs/workbench/USER_GUIDE.md`, `docs/workbench/USER_GUIDE.th.md`: แถว
  `aero_lap_race` ในตาราง studies, ข้อความชี้จาก Setup workspace ไปยังปุ่มควบคุม
  รถ และหัวข้อใหม่ 8 "Bring your own car" (รูปแบบไฟล์รถ กฎโมเดล 3D ตัวอย่างการใช้
  รถเดโม ความหมายของ Level-0 และ synthetic) นี่คือแถว 8e ของแผน
- `scripts/demo_video/demo.config.ts`, `demo.spec.ts`, `make_voiceover.py`,
  `README.md`, `README.th.md` (ใหม่)

## การตัดสินใจ

- loop (`auto-loop-workbench/run-loop.ps1`) หยุดหลังรอบที่ 4 ด้วย "goal met -
  verify passed on a clean tree in iteration 4" (HEAD `8e6c1bd`) เพราะ gate ของ
  acceptance ไม่ได้ตรวจข้อความคู่มือของ 8e owner session จึงเขียนแถว 8e เอง
- ตรวจข้อเท็จจริงในคู่มือกับโค้ดแล้ว: `validate_vehicle_file` ปฏิเสธพารามิเตอร์ที่ไม่
  รู้จัก (`nope: is not a parameter of study aero_lap_race`) และค่านอกช่วง
  (`fuel_load_l: -5.0 L is outside [0.0, 200.0]`) พารามิเตอร์ที่ไม่ใส่ใช้ค่าเริ่มต้น
  ของ study และ executor คืน outcome `fuel_exhausted` โดย `race_time_s` = null
- สคริปต์เดโมเขียนเฉพาะใน `artifacts/demo-video/` ที่ gitignored key ของ
  ElevenLabs อ่านจาก environment เท่านั้น

## การตรวจสอบ

- `python -m unittest tests.test_repository_contract`: exit 0, `Ran 6 tests ... OK`
- `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_handin.py`:
  exit 0, `Ran 2 tests ... OK`
- รันสคริปต์แล้ว (จาก `artifacts/demo-video/` เนื้อหาเดียวกัน): Playwright
  `DEMO_MODE=full` ได้ `1 passed (6.4m)` 29 ฉาก `hasVehicles` true
  `make_voiceover.py` เขียน MP4 ยาว 352.9 s (17.4 MB) ภาพตัวอย่างแสดงรถเดโมใน 3D
  แผนที่สนาม และประวัติรัน
- `git diff --cached --check`: exit 0

## ข้อจำกัด

- สคริปต์ถูกรันจาก `artifacts/demo-video/` สำเนาใน `scripts/demo_video/` ต่างกัน
  เพียง path ของผลลัพธ์ และยังไม่ได้รันจากโฟลเดอร์นั้น
- ไม่มี unit test สำหรับเครื่องมือเดโม เพราะไม่ใช่แบบจำลองฟิสิกส์
- เดโมใช้ผู้ช่วย provider แบบ fake ผลลัพธ์เป็น Level-0 แบบสังเคราะห์

## งานต่อ

ไม่มีที่จำเป็นสำหรับการส่งงาน
