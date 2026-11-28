# แผนงาน Work 314: แผงพารามิเตอร์ตามสคีมาและปุ่มควบคุมการรัน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_314_workbench-parameter-panel-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 2 แถว "311" (property
panel ตามสคีมา, การเลือก study, run/stop, ประวัติการรัน) หมายเลขงานเลื่อนไปสาม
แถวนี้จึงใช้ 314

## วัตถุประสงค์

แทนรายการพารามิเตอร์แบบอ่านอย่างเดียวด้วยฟอร์มตามสคีมา และให้ workbench เริ่ม
การรันจริงผ่าน API:

- ช่องกรอก `param-<name>` หนึ่งช่องต่อพารามิเตอร์ของ study จัดกลุ่มตาม `group`
  มีป้ายหน่วย `unit-<name>` และขอบเขตกับคำอธิบายเป็น tooltip
- ข้อความผิดพลาดในบรรทัด `param-error-<name>` (แสดงหลัง blur หรือกด OK) เมื่อค่า
  ไม่ใช่ตัวเลขหรืออยู่นอกขอบเขต ข้อผิดพลาดใด ๆ จะปิดใช้ `run-button`
- OK ใช้ค่าที่แก้ไข Cancel คืนค่าที่ใช้ล่าสุด Run ใช้ร่างที่ถูกต้องปัจจุบัน
- ช่อง seed (`run-seed` จำนวนเต็ม ค่าเริ่มต้น 0)
- `run-button` / `stop-button` (รวมถึง Run/Stop ใน ribbon และคีย์ลัด `r` /
  `Escape`): Run ส่ง `POST /api/runs` เพิ่ม `run-item` ใน `run-history` ถาม
  `GET /api/runs/{id}` ซ้ำจนถึงสถานะสิ้นสุด และแสดงข้อความสถานะใน `run-status`
- Stop หยุดติดตามการรันที่กำลังทำงาน API ไม่มี endpoint ยกเลิก UI จึงบอกว่า
  การรันบนเซิร์ฟเวอร์ไม่ได้ถูกยกเลิก (ไม่อ้างเงียบ ๆ)
- ข้อผิดพลาดของการรัน (ฟิลด์ `error`, รายละเอียด HTTP 422) แสดงให้เห็นเสมอ

## ขอบเขตและไฟล์ที่วางแผน

- Codex เขียน: `ui/src/params/*` (ตัวช่วยตรวจค่า, `ParameterForm`),
  `ui/src/run/*` (hook จัดการการรัน), แก้ `ui/src/App.tsx`,
  `ui/src/shell/Shell.tsx`, `PropertyPanel.tsx`, `StatusBar.tsx`,
  `BrowserTree.tsx` (โฟลเดอร์ runs), `shell.css` และทดสอบใหม่
  `ui/src/params/*.test.ts(x)`, `ui/src/run/*.test.ts(x)`
- Claude: สเปก, รีวิว, เอกสาร, commit
- ไม่มีแพ็กเกจใหม่ ไม่แก้ API หรือฟิสิกส์

## การตรวจสอบ

- `npm --prefix ui run build` และ `npm --prefix ui run test` ออกด้วย 0
  ทดสอบเดิม `App.test.tsx`, `Shell.test.tsx`, `client.test.ts`,
  `tokens.test.ts` ไม่แก้และผ่าน
- `verify.ps1 -RegressionOnly` โดยย้าย `ui/node_modules` ออกชั่วคราว (รายงาน
  312 ที่ยังเปิด) จากนั้นรัน Gate 3 และ Gate 4 โดยตรง

## เกณฑ์ความสำเร็จ

Gates 1–4 ผ่าน Vitest ครอบคลุม: ค่านอกขอบเขตและค่าที่ไม่ใช่ตัวเลขปิดใช้ Run;
Cancel คืนค่า; Run ส่งพารามิเตอร์ที่ resolve แล้วและ seed; ประวัติเพิ่มหนึ่งรายการ
ต่อการรัน; `run-status` แสดง `completed`/`failed`/`invalid` จากเรคอร์ดที่ถาม;
Stop ยังคงซื่อตรงเรื่องสถานะการรัน

## ความเสี่ยง

- `App.test.tsx` นับ `<option>` ได้สองตัวพอดี ฟอร์มต้องไม่สร้าง `<option>` อื่น
- ตัวจับเวลาการถามซ้ำในทดสอบ: ฉีด client และช่วงเวลาสั้น
- ความล้มเหลวที่ถูกซ่อน: `createRun` ที่ล้มเหลวต้องแสดงรายละเอียด

## สิ่งที่ไม่ทำ

กราฟ telemetry, residuals, replay (Work 315 เป็นต้นไป), บันทึก/โหลด setup,
sweep, optimizer, assistant ไม่มีการยกเลิกฝั่งเซิร์ฟเวอร์ ไม่แก้ฟิสิกส์
