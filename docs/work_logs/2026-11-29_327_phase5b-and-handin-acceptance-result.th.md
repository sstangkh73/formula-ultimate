# ผล Work 327: สัญญา acceptance ของ Phase 5b และสิ่งที่ต้องส่ง

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_327_phase5b-and-handin-acceptance-result.md`

แผน: `2026-11-29_327_phase5b-and-handin-acceptance-plan.md`

## ไฟล์ที่เปลี่ยน

- `auto-loop-workbench/acceptance/test_workbench_ai_tools.py` (ใหม่ 7 เทสต์)
- `auto-loop-workbench/acceptance/test_workbench_handin.py` (ใหม่ 2 เทสต์)
- `auto-loop-workbench/acceptance/e2e/ai-chat.spec.ts` (ใหม่ 1 เทสต์)
- `auto-loop-workbench/acceptance/test_workbench_api.py`: `test_assistant` ล้าง key ของทุกเจ้า
- `auto-loop-workbench/GOAL.md`, `GOAL.th.md`
- `docs/plans/workbench_ui_v1/PLAN.md`, `PLAN.th.md`
- `auto-loop-workbench/progress.md`, `progress.th.md`
- แผนและผลคู่นี้ ทั้งภาษาอังกฤษและไทย

## การตัดสินใจ

- **ทำไมต้องทำตอนนี้:** runner ถือว่า verify exit 0 คือเสร็จ เมื่อทั้ง 5 gate ผ่านตอน 13:23 ลูปจึงหยุด ทั้งที่ยังไม่ได้สร้าง Phase 5b
  และสิ่งที่ต้องส่ง แถวในแผนที่ไม่มีเทสต์ acceptance จึงไม่ถูกบังคับ
- **การครอบคลุม route** ตรวจกับ route ของแอปจริง route API ใหม่ที่ไม่มี tool จึงทำให้ Gate 3 ล้ม
- **provider `fake` ต้องใช้ tool จริง** เทสต์ตรวจว่ามีรันใหม่หนึ่งรันพอดี id ของรันอยู่ในคำตอบ และคำตอบมีค่า primary metric ของรันนั้น
  คำตอบที่เขียนตายตัวจึงผ่านไม่ได้
- **ความปลอดภัยของ key:** ตั้ง key ทดสอบให้ `openai` และ `gemini` และห้ามมี response ใดมีค่านั้น

## คำสั่งและผล

| คำสั่ง | Exit | Output |
|---|---|---|
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 1 | `Ran 23 tests`, `FAILED (failures=9)`: เทสต์ AI ใหม่ 7 ตัวได้ `404 Not Found`, เทสต์สิ่งที่ต้องส่ง 2 ตัวรายงานว่าไม่มี `scripts/run_workbench.ps1` และ `docs/workbench/USER_GUIDE.md`; เทสต์เดิม 14 ตัวผ่าน |
| `npx playwright test --config e2e-acceptance/playwright.config.ts --list` (ใน `ui/` คัดลอกแบบเดียวกับ verify) | 0 | `Total: 6 tests in 2 files` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests in 719.872s`, `OK (skipped=11)` |

## ข้อจำกัด

- เทสต์แชท e2e ยังไม่ได้รันกับ UI จริง ถ้าสัญญาผิด นับเป็นบั๊กของ work item นี้
- Gate 3 และ Gate 5 จะ fail จนกว่าลูปสร้างแถว 317a ถึง 317c และ 319 ซึ่งเป็นไปตามที่ตั้งใจ

## งานต่อเนื่อง

เริ่มลูปใหม่ ลูปสร้างแถว 317a, 317b, 317c และ 319 ตั้งแต่ Work 328 เป็นต้นไป
