# แผน Work 327: สัญญา acceptance ของ Phase 5b และสิ่งที่ต้องส่ง

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_327_phase5b-and-handin-acceptance-plan.md`

## วัตถุประสงค์

ลูปถึงสถานะ "goal met" (ผ่านทั้ง 5 gate ในรอบที่ 3 เวลา 13:23) ก่อนถึงแผน Phase 5b (assistant ทุกเจ้าที่ใช้ tool ภายในได้ทั้งหมด,
Work 322) และแถว 319 (สิ่งที่ต้องส่ง) เพราะทั้งสองยังไม่มีเทสต์ acceptance จึงเพิ่มเข้าสัญญาที่ถูกป้องกัน เพื่อให้ลูปสร้างและไม่หยุดก่อนเวลา

## ขอบเขต

- ใหม่ `auto-loop-workbench/acceptance/test_workbench_ai_tools.py`: `GET /api/assistant/providers`,
  `GET /api/assistant/tools` ที่ครอบคลุมทุก route, `POST /api/assistant/chat` ที่ provider `fake` รัน study จริงผ่าน tool,
  ขีดจำกัด, error และไม่รั่วไหลของ key
- ใหม่ `auto-loop-workbench/acceptance/test_workbench_handin.py`: `scripts/run_workbench.ps1` และ
  `docs/workbench/USER_GUIDE.md` (+ `.th.md`)
- ใหม่ `auto-loop-workbench/acceptance/e2e/ai-chat.spec.ts`: แชท AI ใน workspace AI Tune พร้อมการ์ด tool call และรันที่เริ่มแสดงใน run history
- `auto-loop-workbench/acceptance/test_workbench_api.py`: เทสต์ assistant เดิมล้าง key ของทุกเจ้าก่อนตรวจ 503
  เครื่องที่ตั้ง `OPENAI_API_KEY` ไว้จึงไม่ทำให้เทสต์ผ่านหรือล้มโดยบังเอิญ
- `auto-loop-workbench/GOAL.md` (+ `.th.md`): ข้อความสัญญาของทั้งหมดข้างบน
- `docs/plans/workbench_ui_v1/PLAN.md` (+ `.th.md`): ลิงก์แถวกับเทสต์
- `auto-loop-workbench/progress.md` (+ `.th.md`)

## การตรวจสอบ

1. `python -m unittest discover -s auto-loop-workbench/acceptance`: เทสต์เดิม 14 ตัวผ่าน เทสต์ใหม่ 9 ตัว fail เพียงเพราะ endpoint
   คืน 404 และยังไม่มีไฟล์สิ่งที่ต้องส่ง
2. `npx playwright test --config e2e-acceptance/playwright.config.ts --list` แสดง 6 เทสต์ใน 2 ไฟล์
3. Gate 1 และ 2 ผ่าน

## ความเสี่ยง

- สัญญาที่เขียนก่อนมีโค้ดอาจผิด สัญญาทดสอบเฉพาะพฤติกรรมภายนอก (HTTP และ test id) และระบุพฤติกรรมของ provider `fake`
  ไว้ใน GOAL ลูปจึงไม่ต้องเดา

## สิ่งที่ไม่ทำ

ไม่มีการ implement ลูปเป็นผู้สร้างแถว 317a, 317b, 317c และ 319
