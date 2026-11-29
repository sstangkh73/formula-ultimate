# แผน Work 332: สคริปต์เริ่มระบบคำสั่งเดียวและคู่มือผู้ใช้ workbench

ต้นฉบับภาษาอังกฤษ: `2026-11-29_332_workbench-start-script-and-guide-plan.md`

Status: Completed

## วัตถุประสงค์

ส่งมอบครึ่งแรกของแผนแถว 319 (hand-in): `scripts/run_workbench.ps1`
ที่ build UI ด้วย npm แล้วเริ่ม `formula_ultimate.workbench` บน `127.0.0.1`
ในคำสั่งเดียว และคู่มือผู้ใช้สองภาษา `docs/workbench/USER_GUIDE.md` /
`USER_GUIDE.th.md`

## เหตุที่ทำแถว 319 ก่อนแถว 318

แถว 318 (Playwright e2e บน Edge) ต้องใช้ Gate 5 แต่ `verify.ps1` หยุดที่ Gate 3
ตราบที่การทดสอบ hand-in สองข้อยังล้มเหลว และใน session นี้การรันสคริปต์ Gate 5
แยก (`pwsh -File artifacts/e2e-run/gate5.ps1`) ต้องให้มนุษย์อนุมัติ ซึ่งจะไม่มีใน
loop ที่ไม่มีคนเฝ้า การทำไฟล์ hand-in ก่อนทำให้ `verify.ps1` ไปถึง Gate 4 และ 5
ได้ แถว 318 จึงรันได้ในรอบถัดไป นี่คือทางสำรองที่ Work 331 บันทึกไว้

## ขอบเขต

- `scripts/run_workbench.ps1` (Codex เขียน): พารามิเตอร์ `-Port` (ค่าเริ่มต้น
  8765), `-DataDir` (ค่าเริ่มต้น `artifacts/workbench`), `-SkipInstall`,
  `-SkipBuild`; รัน `npm --prefix ui ci` เมื่อไม่มี `ui/node_modules`,
  `npm --prefix ui run build` แล้ว
  `python -m formula_ultimate.workbench --host 127.0.0.1 --port P --data-dir D --static-dir ui/dist`
  โดย `PYTHONPATH` มี `src`; หยุดทันทีเมื่อ exit ไม่เป็นศูนย์; bind เฉพาะ
  `127.0.0.1`; ไม่อ่านหรือพิมพ์ค่า key
- การทดสอบใหม่ `tests/test_workbench_start_script.py`: ตรวจแบบ static (host,
  คำสั่ง build, การหยุดเมื่อผิดพลาด, ไม่มี `0.0.0.0`, ไม่มีค่า key) และตรวจการ
  parse ของ PowerShell เมื่อมี `pwsh`
- `docs/workbench/USER_GUIDE.md` และ `USER_GUIDE.th.md` (Claude เขียน):
  สคริปต์เริ่มระบบ ทุก workspace (Setup, Circuit, Simulate, Results, AI Tune),
  bottom panel, ปุ่มลัด, ความหมายของ Level-0, ผู้ให้บริการ assistant และตัวแปร
  สภาพแวดล้อมทุกตัว, การแก้ปัญหา

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_start_script -v`
2. การทดสอบ hand-in ผ่าน `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`
   แบบเต็ม (บันทึกผลแต่ละ gate)
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)

## เกณฑ์ความสำเร็จ

การทดสอบ hand-in ทั้งสองข้อผ่าน Gate 1 และ 2 ผ่าน และ verify ไปถึง Gate 4
หรือไกลกว่า

## ความเสี่ยง

- คู่มืออาจบรรยายพฤติกรรม UI ที่ไม่มีจริง: เขียนจาก source
  (`ui/src/shell/workspaces.ts` และ panels) เท่านั้น
- สคริปต์เริ่มระบบรันจริงตั้งแต่ต้นจนจบไม่ได้ที่นี่หากไม่มีการอนุมัติ จึงตรวจแบบ
  static และด้วย parser ของ PowerShell

## สิ่งที่ไม่ทำ

Demo setups และภาพหน้าจอ (ส่วนที่เหลือของแถว 319 เป็นงานถัดไปหลังแถว 318);
ไม่เปลี่ยน UI, API หรือฟิสิกส์
