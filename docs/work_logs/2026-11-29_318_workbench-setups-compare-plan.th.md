# แผนงาน Work 318: บันทึก โหลด และเทียบความต่างของ setup และการเปรียบเทียบ run พร้อมค่าต่างและกราฟ telemetry ซ้อนกัน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_318_workbench-setups-compare-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 4 แถว "315"
(บันทึก/โหลด setup และ diff, การซ้อนเปรียบเทียบ run พร้อมค่าต่าง)
หมายเลขงานเลื่อนไปสาม จึงใช้หมายเลข 318

## วัตถุประสงค์

- workspace Setup: วิวพอร์ตแสดงแผง setup (`setups-panel`) ผู้ใช้พิมพ์ชื่อ
  (`setup-name`) แล้วบันทึกค่าในฟอร์มของ study ที่เลือก (`setup-save`,
  `POST /api/setups`) ปุ่มถูกปิดเมื่อชื่อว่างหรือฟอร์มมี error รายการ setup
  ของ study ที่เลือก (`setup-item`, จาก `GET /api/setups`) มีปุ่มโหลด
  (`setup-load`) ที่ใส่พารามิเตอร์ของ setup ลงในฟอร์ม (draft และ applied)
  select สองตัว (`setup-diff-a`, `setup-diff-b`) เลือก setup ที่จะเทียบ
  ตาราง diff (`setup-diff`) แสดงทุกพารามิเตอร์พร้อม label, หน่วย, ค่าทั้งสอง
  และค่าต่าง โดยทำเครื่องหมายแถวที่ต่างกัน error ของ API ถูกแสดง ไม่ถูกซ่อน
- workspace Results: วิวพอร์ตแสดงแผงเปรียบเทียบ (`compare-panel`) ผู้ใช้ติ๊ก
  run ที่จบแล้วของ study เดียวกัน (`compare-select-<run_id>`; run ของ study
  อื่นจาก run แรกที่ติ๊กจะถูกปิด) แล้วกด `compare-run` (ใช้ได้เมื่อมี 2 ถึง 10
  run) ซึ่งเรียก `GET /api/compare` ตาราง (`compare-table`) แสดงทุก metric
  พร้อมหน่วย ค่าหนึ่งค่าต่อ run และ `delta_from_first` ค่า null แสดงเป็น `—`
  select ช่องสัญญาณ (`compare-channel`) และ SVG ซ้อน (`compare-overlay`,
  หนึ่ง `path` ต่อ run ที่มี telemetry) พล็อตช่องสัญญาณนั้นเทียบกับ `time_s`
  ของ run ที่เปรียบเทียบ แสดงระดับข้อกล่าวอ้าง Level-0

## ขอบเขตและไฟล์ที่วางแผน

- Codex เขียน: `ui/src/setups/diff.ts`, `ui/src/setups/SetupsPanel.tsx`,
  `ui/src/results/ComparePanel.tsx`, `ui/src/results/overlay.ts`,
  `ui/src/shell/Shell.tsx`, `ui/src/App.tsx`, `ui/src/api/types.ts`
  (ค่า compare ที่เป็น null ได้), `ui/src/shell/shell.css`, ไฟล์ทดสอบใหม่
- Claude: spec, review, เอกสาร, commit ไม่มีการเปลี่ยน dependency, API หรือฟิสิกส์

## การตรวจสอบ

- `npm --prefix ui run build` และ `npm --prefix ui run test` ออกด้วย 0
  ไฟล์ทดสอบเดิมไม่เปลี่ยน
- `verify.ps1 -RegressionOnly` โดยย้าย `ui/node_modules` ออกชั่วคราว
  (รายงาน 312 ที่ยังเปิด) แล้วรัน Gate 3 และ Gate 4 โดยตรง

## เกณฑ์ความสำเร็จ

Gate 1–4 ผ่าน Vitest ครอบคลุม: แถว diff และค่าต่าง; การบันทึกส่งค่าปัจจุบัน
และรีเฟรชรายการ; ปุ่มบันทึกถูกปิดเมื่อชื่อว่างหรือฟอร์มมี error; การโหลดเติมฟอร์ม;
ปุ่ม compare ต้องมี 2 run ขึ้นไปของ study เดียวกัน; ตารางแสดงค่า ค่าต่าง และ `—`
สำหรับ null; กราฟซ้อนวาดหนึ่ง path ต่อ run; error ของ API มองเห็นได้

## ความเสี่ยง

- การโหลด setup ต้องไม่ถูกย้อนกลับโดย effect ใน Shell ที่รีเซ็ตฟอร์มเมื่อ
  study เปลี่ยน: จึงแสดงเฉพาะ setup ของ study ที่เลือก
- การดึง telemetry สำหรับกราฟซ้อนอาจมีหลายครั้ง: ดึงเฉพาะ run ที่เปรียบเทียบ
  ไม่เกิน 10

## สิ่งที่ไม่ทำ

การโหลด setup ข้าม study, การเปลี่ยนชื่อหรือลบ setup (ไม่มี API),
เมนูคลิกขวา, การส่งออกผลเปรียบเทียบ, การเปลี่ยน API หรือฟิสิกส์ใด ๆ
