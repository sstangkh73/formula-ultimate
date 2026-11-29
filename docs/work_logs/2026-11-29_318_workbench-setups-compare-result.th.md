# ผลงาน Work 318: บันทึก โหลด และเทียบความต่างของ setup และการเปรียบเทียบ run พร้อมค่าต่างและกราฟ telemetry ซ้อนกัน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_318_workbench-setups-compare-result.md`

แผน: `2026-11-29_318_workbench-setups-compare-plan.md` (Status: Completed)

## ผลลัพธ์

- workspace Setup: วิวพอร์ตแสดง `setups-panel` ผู้ใช้ตั้งชื่อและบันทึกค่าในฟอร์ม
  (`setup-name`, `setup-save`, `POST /api/setups`; ปุ่มถูกปิดเมื่อชื่อว่างหรือฟอร์มมี
  error และ `setup-save-blocked` อธิบายเหตุผล) เห็น setup ที่บันทึกไว้ของ study ที่เลือก
  (`setup-item`, `GET /api/setups`, โหลดใหม่หลังบันทึกทุกครั้ง) โหลด setup ลงฟอร์ม
  (`setup-load`) และเทียบสอง setup (`setup-diff-a`, `setup-diff-b`, ตาราง
  `setup-diff` มี label, หน่วย, A, B และ Δ (B − A) แถวที่ต่างกันมีคลาส `is-changed`
  สรุปใน `setup-diff-summary`)
- workspace Results: วิวพอร์ตแสดง `compare-panel` ผู้ใช้ติ๊ก run ที่จบแล้ว 2 ถึง 10 run
  ของ study เดียวกัน (`compare-select-<run_id>`) แล้วกด `compare-run`
  (`GET /api/compare`) ตาราง `compare-table` แสดงทุก metric พร้อมหน่วย ค่าหนึ่งค่าต่อ run
  และค่าต่างจาก run แรก (`—` สำหรับ null) metric หลักเป็นตัวหนา และ caption แสดงระดับ
  ข้อกล่าวอ้าง Level-0; `compare-parameters` แสดงพารามิเตอร์ที่ต่างกัน telemetry ของ
  run ที่ completed ถูกซ้อนใน `compare-overlay` (หนึ่ง path ต่อ run, select
  `compare-channel`, คำอธิบายสี, ช่วงแกนพร้อมหน่วย) error ของ compare และ telemetry
  แสดงใน `compare-error` / `compare-overlay-error` และใน Console

## ไฟล์ที่เปลี่ยน

- `ui/src/setups/diff.ts`, `ui/src/setups/SetupsPanel.tsx` (ใหม่)
- `ui/src/results/overlay.ts`, `ui/src/results/ComparePanel.tsx` (ใหม่)
- `ui/src/shell/Shell.tsx` (client สำหรับ setup และ compare, state ของ setup,
  ตัวจัดการบันทึกและโหลด, เนื้อหาวิวพอร์ตของ workspace Setup และ Results)
- `ui/src/App.tsx` (client เลือก `createSetup`, `listSetups`, `compareRuns`)
- `ui/src/api/types.ts` (ค่าใน `CompareResult` เป็น null ได้; ฟิลด์เสริม
  `study_id`, `claim_level`, `primary_metric`, `run_ids`, `statuses`, `parameters`)
- `ui/src/shell/shell.css` (สไตล์แผงและตาราง)
- ไฟล์ทดสอบใหม่: `ui/src/setups/diff.test.ts`,
  `ui/src/setups/SetupsShell.test.tsx`, `ui/src/results/overlay.test.ts`,
  `ui/src/results/ComparePanel.test.tsx`

## ผู้ทำงาน

Codex เขียนโค้ดและการทดสอบจาก `artifacts/codex318_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-074306.log`) Claude เขียน spec และ review
แล้วแก้หลัง review:

- ตาราง compare และกราฟซ้อนใช้คอลัมน์จาก checkbox ที่ติ๊กอยู่ขณะนั้น เมื่อเอาติ๊กออกหลัง
  เปรียบเทียบ คอลัมน์จึงเลื่อนไม่ตรงกับค่า ตอนนี้คอลัมน์ใช้ run id ที่ถูกเปรียบเทียบ
  (`result.run_ids` หรือ id ของคำขอ) เพิ่มการทดสอบ regression
  "keeps the compared columns when the ticks change afterwards"
- ตาราง "Changed parameters" ว่างถูกแสดงเมื่อไม่มีพารามิเตอร์ที่ต่าง ตอนนี้ซ่อนไว้
- การเปรียบเทียบที่ล้าสมัยอาจล้างสถานะ loading ของคำขอใหม่ ตอนนี้เฉพาะคำขอล่าสุดทำได้
- แยก JSX บรรทัดเดียวยาว ๆ เป็นคอมโพเนนต์ `RowsTable` และบรรทัดที่อ่านง่าย ลบกฎ CSS
  `.fu-num` ที่ซ้ำและคำสั่ง ESLint (โปรเจกต์ไม่มี ESLint)
- การทดสอบการบันทึกตอนนี้ตรวจว่ารายการโหลดใหม่และแสดง setup ใหม่

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run build` | 0 | build สำเร็จ; Vite เตือนขนาด chunk (> 500 kB, three.js) เหมือน Work 317 |
| `npm --prefix ui run test` | 0 | `Test Files 24 passed (24)`, `Tests 82 passed (82)` (ก่อนหน้า 67, ใหม่ 15) |
| `mv ui/node_modules artifacts/ui-node_modules-parked`, `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`, ย้ายกลับ | 0 | Gate 1 ผ่าน; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | Gate 3 `Ran 14 tests`, `OK` |

ไม่ได้รัน Gate 5 (Playwright) ซึ่งเป็น Work 321 (แผนแถว "318")
ย้าย `ui/node_modules` ออกชั่วคราวเพราะรายงานปัญหา 312 ที่ยังเปิดอยู่

## ข้อจำกัด

- แสดงและโหลด setup เฉพาะของ study ที่เลือก ไม่มีการเปลี่ยนชื่อหรือลบ (API ไม่มี)
- กราฟซ้อนพล็อตช่องสัญญาณเดียวเทียบกับเวลา run ที่จำนวนขั้นเวลาต่างกันใช้แกนเวลาร่วมกัน
  โดยไม่จัดแนวตามรอบ
- การเปรียบเทียบเป็นผลจากแบบจำลอง Level-0 ไม่ใช่ผลที่ผ่านการตรวจสอบความถูกต้อง
- ยังไม่ได้ตรวจเลย์เอาต์จริงในเบราว์เซอร์ที่ 1280×800 (Gate 5)

## งานต่อไป

Work 319 (แผนแถว "316"): แผง sweep และ heatmap ของ metric หลัก
