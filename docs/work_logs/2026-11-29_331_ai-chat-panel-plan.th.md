# แผนงาน Work 331: แผงแชต AI ใน workspace AI Tune (แผนแถว 317c)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_331_ai-chat-panel-plan.md`

Status: Completed

หมายเหตุ: แผนนี้เขียนครั้งแรกผ่าน heredoc ของ Bash ก่อนแก้โค้ดใด ๆ แต่การเขียน
นั้นไม่ถูกบันทึกลงดิสก์ จึงสร้างใหม่ด้วยเนื้อหาเดิมหลัง implementation ดูไฟล์ผลงาน

## วัตถุประสงค์

ให้ผู้ใช้แชตกับผู้ให้บริการ AI ที่ตั้งค่าไว้จาก workspace AI Tune และเห็นทุก
การเรียกเครื่องมือ (tool call) ที่ AI ทำ โดย run ที่ AI เริ่มจะปรากฏในประวัติ
run เพื่อให้สัญญา e2e ของ Work 327 (`acceptance/e2e/ai-chat.spec.ts`) ผ่านได้

## ขอบเขต

- `ui/src/api/types.ts`, `ui/src/api/client.ts`: `ProviderInfo`,
  `ChatMessage`, `ChatToolCall`, `ChatResponse`; `listProviders()` และ
  `chat(body, signal)`
- ไฟล์ใหม่ `ui/src/tune/ChatPanel.tsx`: ตัวเลือก provider
  (`assistant-provider-select` provider ที่ยังไม่ตั้งค่าจะถูกปิดและบอกตัวแปร
  key ที่ต้องตั้ง) ช่อง model ช่องพิมพ์ (`assistant-chat-input`) ปุ่มส่ง
  (`assistant-chat-send`) ปุ่ม Stop (`assistant-chat-stop` ยกเลิก fetch)
  `assistant-chat-reply` และ `assistant-chat-provider` หนึ่งรายการต่อคำตอบ
  `tool-call-card` ที่พับได้หนึ่งใบต่อ tool call พร้อม arguments และ result
  หรือ error, claim Level-0 ทุกคำตอบ, ช่องงบ run (`max_runs`) ที่ถามยืนยัน
  เมื่อเกิน 20
- `ui/src/run/useRunManager.ts`: `addExternalRun(record)` เพื่อให้ run จาก
  AI ปรากฏเป็น `run-item` ใน `run-history`
- `ui/src/shell/Shell.tsx`, `ui/src/App.tsx`: ต่อแผงเข้ากับ AI Tune
- ไฟล์ทดสอบ Vitest ใหม่ `ui/src/tune/ChatPanel.test.tsx`

## การตรวจสอบ

- `npm --prefix ui run build`, `npm --prefix ui run test`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gate 1, 2 ต้องผ่าน)
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (เต็ม; บันทึก gate)

## เกณฑ์ความสำเร็จ

- build และ Vitest ทั้งหมดผ่าน; Gate 1 และ 2 ผ่าน
- Gate 3 ยังล้มเฉพาะการทดสอบ hand-in 2 รายการ (แถว 319)

## ความเสี่ยง

- การทดสอบ e2e นับ `run-item`: run ที่ AI เริ่มต้องถูกเพิ่มครั้งเดียว
  (กันซ้ำด้วย `run_id`)
- คำขอแชตอาจใช้เวลานาน (fake รอ run เต็ม): ไม่มี timeout ฝั่ง client
  นอกจากปุ่ม Stop ของผู้ใช้

## สิ่งที่ไม่ทำ

- ไม่แก้ backend ไม่มี streaming ไม่เก็บประวัติแชต ไม่ติดตั้ง Playwright
  หรือแก้ e2e (แถว 318) ไม่ทำเอกสารส่งงาน (แถว 319)
