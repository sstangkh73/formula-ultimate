# ผลงาน Work 314: แผงพารามิเตอร์ตามสคีมาและปุ่มควบคุมการรัน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_314_workbench-parameter-panel-result.md`

Status: Completed

แผน: `2026-11-29_314_workbench-parameter-panel-plan.md`

## ไฟล์ที่เปลี่ยน

- ใหม่ `ui/src/params/validation.ts`: `parseParameterValue` (ตรวจว่าเป็นตัวเลข
  จำกัด ข้อความผิดพลาดเรื่องขอบเขตระบุชื่อ ขอบเขต และหน่วย ไม่ clamp ค่าเลย),
  `defaultDraft`, `parseSeed` (จำนวนเต็ม 0 … 2^31−1)
- ใหม่ `ui/src/params/ParameterForm.tsx`: fieldset ต่อ `group` ของพารามิเตอร์,
  ช่อง `param-<name>`, ป้ายหน่วย `unit-<name>`, tooltip ที่มีคำอธิบายและขอบเขต,
  `param-error-<name>` หลัง blur หรือกด OK, `run-seed`, ปุ่ม OK (`params-ok`)
  และ Cancel (`params-cancel`)
- ใหม่ `ui/src/run/useRunManager.ts`: ส่งผ่าน `createRun`, ถาม `getRun` ด้วย
  `pollUntilTerminal` ทุก `pollIntervalMs` (ค่าเริ่มต้น 500 ms), รายการประวัติ,
  `statusText`, ref `busy` กันการส่งซ้ำ, Stop ที่ยกเลิกการถามซ้ำและแสดง
  `stopped watching (server run not cancelled)` เพราะ API ไม่มี endpoint ยกเลิก
  ผลการถามที่มาช้าหรือล้มเหลวหลัง Stop เปลี่ยนสถานะของการรันที่ใหม่กว่าไม่ได้
- `ui/src/App.tsx`: ชนิดของ client รับ `createRun` / `getRun` แบบไม่บังคับ,
  prop `pollIntervalMs` แบบไม่บังคับ
- `ui/src/shell/Shell.tsx`: สถานะร่าง ค่าที่ใช้ seed และ touched; `onRun`
  (บันทึก `Run requested` และบล็อกพร้อมบรรทัด console เมื่อร่างไม่ถูกต้อง) และ
  `onStop` (บันทึก `Stop requested`) ใช้ร่วมกันระหว่างปุ่ม ribbon และคีย์ลัด
- `ui/src/shell/PropertyPanel.tsx`: ฟอร์ม, alert ข้อผิดพลาดการรัน, `run-button`
  (ปิดเมื่อมีค่าไม่ถูกต้องใด ๆ ระหว่าง busy หรือไม่มี study) และ `stop-button`
- `ui/src/shell/StatusBar.tsx`: `run-status` แสดงข้อความสถานะการรัน, id การรัน
  ปัจจุบันหรือล่าสุด, `error` ของการรันล่าสุด
- `ui/src/shell/BrowserTree.tsx`: `run-history` ที่มี `run-item` หนึ่งตัวต่อการรัน
  (id แบบสั้น, study, ป้ายสถานะ)
- `ui/src/shell/shell.css`: สไตล์ฟอร์ม ข้อผิดพลาด แถบรัน และป้ายสถานะ
- ทดสอบใหม่: `ui/src/params/validation.test.ts` (3),
  `ui/src/params/ParameterForm.test.tsx` (3),
  `ui/src/run/useRunManager.test.tsx` (9)

## การตัดสินใจ

- Stop คือการเลิกติดตามฝั่ง client อย่างซื่อตรง ไม่มี endpoint ยกเลิก UI จึงไม่
  อ้างว่าการรันบนเซิร์ฟเวอร์ถูกยกเลิก
- ข้อผิดพลาดแสดงหลัง blur หรือ OK แต่ `run-button` ถูกปิดเมื่อมีค่าไม่ถูกต้องใด ๆ
  แม้ยังไม่ blur จึงส่งการรันที่ไม่ถูกต้องไม่ได้
- Run ใช้ร่างที่ถูกต้องปัจจุบัน OK/Cancel จัดการสำเนาค่าที่ใช้

## ผู้ทำ

Codex เขียนโค้ดและทดสอบรุ่นแรกจาก `artifacts/codex314_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-051301.log`) Claude รีวิวแล้วพบข้อบกพร่อง
ห้าข้อในโค้ดที่ยังไม่ commit: poll ด้วย `intervalMs: 0` (ถามรัว ๆ), ผล poll ที่มาช้า
เขียนทับสถานะ Stop, ดับเบิลคลิกส่งซ้ำ, ใช้ `console.log` แทนแท็บ Console และ
dependency ของ effect ที่ไม่ครบ และพบว่าทดสอบการรันยังขาด Codex แก้จาก
`artifacts/codex314_fix.md` (log `.loop/codex/20261129-051920.log`) จากนั้น Claude
ป้องกันเส้นทาง catch ไม่ให้ poll ที่ถูกหยุดแล้วและล้มเหลวล้างสถานะ busy ของการรัน
ที่ใหม่กว่า และเขียนเอกสาร

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ built` |
| `npm --prefix ui run test` | 0 | `Test Files 7 passed (7)`, `Tests 34 passed (34)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (ย้าย `ui/node_modules` ออกชั่วคราว ตามรายงาน 312 ที่ยังเปิด) | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | `Ran 14 tests`, `OK` (Gate 3) |

ไม่ได้รัน Gate 5 (Playwright บน Edge) สัญญา test-id ของมันวางไว้ที่ Work 321
(แผนแถว "318") `verify.ps1` แบบเต็มจะยังล้มที่ Gate 2 ตราบที่มี `ui/node_modules`
อยู่ (รายงาน 312 ที่ยังเปิด)

## ข้อจำกัด

- ไม่มีการยกเลิกฝั่งเซิร์ฟเวอร์ การรันที่หยุดติดตามยังทำงานต่อ และไม่ได้ติดตาม
  สถานะภายหลัง
- ประวัติการรันแสดงเฉพาะการรันที่เริ่มในเซสชันเบราว์เซอร์นี้ ยังไม่ได้โหลดการรัน
  จาก `GET /api/runs` ตอนเริ่ม
- Telemetry, residuals และ replay อยู่ในรายการถัดไป ผลทุกอย่างเป็น Level-0

## งานต่อ

- Work 315 แผนแถว "312": กราฟ telemetry (`telemetry-chart`) ที่มี cursor ร่วมหนึ่งตัว,
  แท็บ Residuals, Console, แท็บ Replay พร้อม `result_sha256`
- อาจโหลดการรันที่มีอยู่จาก `GET /api/runs` เข้าประวัติ
