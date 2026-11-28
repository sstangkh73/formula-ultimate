# แผนงาน Work 308: Setup และการเปรียบเทียบการรัน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_308_workbench-setups-and-compare-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1 แถว "305" (setup และ
การเปรียบเทียบการรัน) หมายเลขงานเลื่อนไป เพราะ 301 และ 307 ถูกใช้กับการแก้ลูป
แถวนี้จึงใช้หมายเลข 308

## เป้าหมาย

ให้ไคลเอนต์บันทึกชุดพารามิเตอร์ (setup) ที่มีชื่อ และยังอยู่หลังรีสตาร์ตเซิร์ฟเวอร์
และเปรียบเทียบ metric กับพารามิเตอร์ของการรันตั้งแต่สองครั้งขึ้นไป พร้อมผลต่างจาก
การรันแรก

## ขอบเขต

- `src/formula_ultimate/workbench/setups.py` (ใหม่): `SetupStore(data_dir)`
  เก็บ `<data_dir>/setups/<setup_id>.json` แบบ atomic โหลดใหม่เมื่อเริ่ม
  ตรวจ `name` (สตริงไม่ว่าง ยาวไม่เกิน 200 อักขระ) `study_id` (ไม่รู้จัก →
  `KeyError`) และ `parameters` (ผ่าน `resolve_parameters` ไม่ clamp) และเก็บ
  พารามิเตอร์ที่ resolve แล้วพร้อมค่า default
- `src/formula_ultimate/workbench/compare.py` (ใหม่): `compare_runs(records)`
  สร้าง map `metrics` และ `parameters` แต่ละชื่อ →
  `{"unit", "values", "delta_from_first"}` (metric มี `direction` ด้วย)
  delta เป็น `null` เมื่อค่าใดค่าหนึ่งเป็น `null` การรันทั้งหมดต้องเป็นการศึกษา
  เดียวกัน
- `src/formula_ultimate/workbench/app.py`: `POST /api/setups` (201),
  `GET /api/setups`, `GET /api/setups/{id}` (404 เมื่อไม่รู้จัก),
  `GET /api/compare?run_ids=a,b` (422 เมื่อ id น้อยกว่า 2 หรือมากกว่า 10 หรือ
  การศึกษาปนกัน; 404 เมื่อไม่รู้จักการรัน)
- `tests/test_workbench_setups_compare.py` (ใหม่) ข้ามเมื่อไม่มี FastAPI

## ผู้ทำ

Codex เขียนสองโมดูล route และเทสต์ตามสเปกของ Claude
(`artifacts/codex308_task.md`) Claude รีวิวด้วย `git diff` แก้ไข เขียนเอกสาร
และ commit

## สิ่งที่รวมอยู่ในงานนี้ด้วย

การ verify ครั้งล่าสุดของ runner (`last-verify.txt`, 01:49) ทำให้ Gate 2 ล้มใน
`test_workbench_loop_failover.CodexBridgeTest.test_bridge_has_quota_exit_code`
อีกครั้ง Claude พบสาเหตุ: เมื่อ `usr/bin` ของ Git ไม่ได้อยู่ต้น `PATH`
`shutil.which("bash")` จะคืนตัวเรียก WSL
`%LOCALAPPDATA%\Microsoft\WindowsApps\bash.EXE` ซึ่งเปิด path แบบ Windows ไม่ได้
ไฟล์เทสต์และ runner ได้รับการป้องกัน งานนี้จึงเปิดรายงานปัญหาและบันทึกการตัดสินใจ
ที่เจ้าของต้องทำ โดยไม่แก้เอง

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_setups_compare -v`
2. `python -m unittest tests.test_workbench_runs tests.test_workbench_studies -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` แล้วบันทึกผลแต่ละ gate

## เกณฑ์ความสำเร็จ

- เทสต์ใหม่ผ่าน Gate 1 และ 2 ผ่าน
- Gate 3: `test_setups` และ `test_compare` ผ่าน

## การทดสอบเพื่อหักล้าง

- พารามิเตอร์ setup ที่เกินขอบเขตให้ 422 ที่ระบุชื่อพารามิเตอร์ และไม่บันทึกอะไร
- แอปใหม่บน `data_dir` เดิมแสดง setup ที่บันทึกไว้
- delta ของการเปรียบเทียบเท่ากับ `b − a` จาก metric ของการรันที่เก็บไว้ และ
  metric ที่เป็น `null` ให้ delta เป็น `null` ไม่ใช่ 0

## ความเสี่ยง

- การเปรียบเทียบการรันต่างการศึกษาไม่มีความหมายร่วมของ metric จึงปฏิเสธด้วย 422
  แทนการเดา

## สิ่งที่ไม่ทำ

- ไม่มีการแก้ไขหรือลบ setup ไม่มีงาน UI ไม่เปลี่ยนฟิสิกส์ ไม่แก้เทสต์ bridge ที่ได้
  รับการป้องกัน
