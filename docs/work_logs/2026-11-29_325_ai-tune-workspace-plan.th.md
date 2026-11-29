# แผนงาน Work 325: เวิร์กสเปซ AI Tune (แผงออปติไมเซอร์และผู้ช่วย)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_325_ai-tune-workspace-plan.md`

Status: Completed

ประวัติสถานะ: Codex ตั้งเป็น `Stopped` ใน sandbox ของตัวเอง เพราะ Vitest worker ล้มเหลวที่นั่นด้วย
`spawn EPERM` จากนั้น Claude รันชุดเทสต์เต็มนอก sandbox และทั้งห้า gate ของ `verify.ps1` ผ่าน
(ดูไฟล์ผลลัพธ์)

## วัตถุประสงค์

ทำแถว 317 ของแผน: เวิร์กสเปซ AI Tune ที่มีแผงออปติไมเซอร์ (แสดงความคืบหน้าสดและชุดค่าที่ดีที่สุด)
และแผงผู้ช่วยที่อธิบายรันล่าสุด แสดงว่าผู้ให้บริการรายใดตอบ และเปลี่ยนคำแนะนำเป็นรันใหม่ได้
งานนี้ปิด Gate 5 test 5 (`optimizer-start`, `optimizer-best`, `assistant-explain`, `assistant-text`)

## ขอบเขต

- `ui/src/tune/OptimizerPanel.tsx`: ตัวเลือกตัวแปร (พารามิเตอร์ของ study, min/max ในหน่วยของ study,
  ค่าเริ่มต้น ±10 % ของค่าฐานและจำกัดในขอบเขต), budget (ค่าเริ่มต้น 6, 2 ถึง 200), ปุ่มเริ่ม
  `optimizer-start`, ความคืบหน้า `optimizer-progress` (`evaluations/budget`), ค่าดีที่สุด
  `optimizer-best` (ค่าเมตริก หน่วย พารามิเตอร์), baseline, หมายเหตุ Level-0, การแสดงข้อผิดพลาด
- `ui/src/tune/AssistantPanel.tsx`: ปุ่ม `assistant-explain` (ปิดเมื่อยังไม่มีรันที่จบ), `assistant-text`,
  `assistant-provider` (provider และ model), `assistant-evidence` (evidence note), หนึ่ง
  `assistant-suggestion` ต่อคำแนะนำ พร้อม `assistant-apply-<i>` ที่ตั้งค่าพารามิเตอร์ในฟอร์มและเริ่มรันใหม่
- `ui/src/shell/Shell.tsx`: แสดงทั้งสองแผงในเวิร์กสเปซ `ai-tune`, poll `getOptimization`, บันทึกความคืบหน้าลงคอนโซล,
  ต่อคำสั่ง ribbon
- `ui/src/shell/workspaces.ts`, `ui/src/shell/Ribbon.tsx`: action ใหม่ของ ribbon
- `ui/src/App.tsx`: ส่ง `createOptimization`, `getOptimization`, `explainRun` ให้ shell
- `ui/src/api/types.ts`: `best` เป็น null ได้ระหว่างรัน; `model` เป็นตัวเลือกใน `AssistantResponse`
- เทสต์ใหม่: `ui/src/tune/TuneShell.test.tsx`

## การตรวจสอบ

- `npm --prefix ui run build`, `npm --prefix ui run test`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (เต็ม; Gate 1 ถึง 5) หรือรันแต่ละ gate แยกคำสั่ง
  ถ้าชั้นสิทธิ์ปฏิเสธ verify.ps1

## เกณฑ์ความสำเร็จ

Gate 1 ถึง 4 ผ่าน; Gate 5 test 5 ผ่าน; เทสต์ Vitest ใหม่ครอบคลุมการ poll ออปติไมเซอร์, best เป็น null ระหว่างรัน,
การแสดง provider ของผู้ช่วย และคำแนะนำเป็นรัน

## ความเสี่ยง

- เวลารันออปติไมเซอร์บน `full_race` เทียบกับ timeout 150 s ของ e2e: ใช้ budget ค่าเริ่มต้นเล็ก (6) และตัวแปรเดียว
- งานฝั่งเซิร์ฟเวอร์อยู่นอกขอบเขต; API มีอยู่แล้ว (Work 307, 308)

## สิ่งที่ไม่ทำ

- ชั้น provider, tool registry และ chat (แถว 317a ถึง 317c)
- ไม่เปลี่ยนฟิสิกส์หรืออัลกอริทึมออปติไมเซอร์
