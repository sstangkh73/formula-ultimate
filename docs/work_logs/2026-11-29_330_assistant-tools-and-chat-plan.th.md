# แผนงาน Work 330: ทะเบียนเครื่องมือของผู้ช่วยและลูปแชต (แผนแถว 317b)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_330_assistant-tools-and-chat-plan.md`

Status: Completed

## วัตถุประสงค์

ให้ผู้ช่วยของ workbench ใช้ความสามารถภายในทุกอย่างเป็นเครื่องมือ (tool) และมี
endpoint แชตที่ใช้เครื่องมือแบบมีขอบเขต เพื่อให้ผู้ให้บริการทุกราย (fake,
anthropic, openai, gemini, openai_compatible) รันการศึกษา Level-0 จริงผ่าน
run manager ตัวเดียวกับที่ผู้ใช้ใช้

## ขอบเขต

- ไฟล์ใหม่ `src/formula_ultimate/workbench/tools.py`: ทะเบียนเครื่องมือที่สร้างจาก
  ฟังก์ชัน endpoint ของแอปเอง (เครื่องมือแต่ละตัวระบุ route `"METHOD /path"`
  ที่ใช้) มี JSON input schema ตัวส่งต่อที่แปลง `HTTPException` และข้อผิดพลาดอื่น
  เป็นข้อผิดพลาดของเครื่องมือ งบจำนวนรันต่อคำขอ และป้ายระดับ Level-0 ในทุกผลลัพธ์
- ไฟล์ใหม่ `src/formula_ultimate/workbench/chat.py`: ลูป `run_chat` แบบมีขอบเขต
  (`max_tool_calls` 0..12 ค่าเริ่มต้น 12; `max_runs` 0..50 ค่าเริ่มต้น 50) บน
  อินเทอร์เฟซกลาง `AssistantProvider.complete`
- `providers.py`: ผู้ให้บริการ `fake` เป็นผู้ใช้เครื่องมือตามสคริปต์ (ถ้าข้อความ
  ผู้ใช้ล่าสุดมี study id: เริ่มรัน รอ แล้วตอบด้วย run id และค่าเมตริกหลัก
  ถ้าไม่มี: แสดงรายการการศึกษาแล้วตอบด้วย id; ไม่มีเครื่องมือ: ตอบข้อความเท่านั้น)
- `app.py`: `GET /api/assistant/tools`, `POST /api/assistant/chat`
- ทดสอบใหม่ `tests/test_workbench_chat.py` (ข้ามเมื่อไม่มี FastAPI): ความครอบคลุม
  route ข้อผิดพลาดของเครื่องมือเป็นผลลัพธ์ ขีดจำกัด คำตอบ tool-call จำลองของ
  OpenAI/Anthropic/Gemini และไม่มีคีย์ในคำตอบ

## การตรวจสอบ

- `python -m unittest tests.test_workbench_chat tests.test_workbench_providers tests.test_workbench_assistant -v`
- Gate 3 ใน `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (เต็ม เพราะแตะ API)
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gate 1, 2 ต้องผ่าน)

## เกณฑ์ความสำเร็จ

- การทดสอบ acceptance ด้านแชต/เครื่องมือ 6 รายการใน `test_workbench_ai_tools.py`
  ผ่าน เหลือเพียงการทดสอบ hand-in 2 รายการ (แถว 319) ที่ยังไม่ผ่านใน Gate 3
- Gate 1 และ 2 ผ่าน

## ความเสี่ยง

- โมเดลอาจขอรันจำนวนมาก: จำกัดด้วย `max_runs` และ `max_tool_calls`
- `wait_for_run` ที่นานจะบล็อกคำขอ: จำกัดเวลารอ (≤ 300 s)
- เครื่องนี้ตั้ง `OPENAI_API_KEY` ไว้: การทดสอบแชตตั้งค่าสภาพแวดล้อมเองและไม่เรียก
  ผู้ให้บริการจริง

## สิ่งที่ไม่ทำ

- ไม่ทำแผงแชตใน UI (แถว 317c) ไม่มี streaming ไม่บันทึกแชต ไม่แก้โมเดลฟิสิกส์
  และไม่เปลี่ยนพฤติกรรมของ `/api/assistant/explain`
