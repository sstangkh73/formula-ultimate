# แผนงาน Work 311: ผู้ช่วย AI

ต้นฉบับภาษาอังกฤษ: `2026-11-29_311_workbench-ai-assistant-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1 แถว "308" (AI
assistant) หมายเลขงานเลื่อน เพราะ 301 และ 307 ถูกใช้กับการแก้ loop แถวนี้จึงใช้ 311
และเป็นรายการสุดท้ายของ Phase 1

## วัตถุประสงค์

ให้ไคลเอนต์ขอให้ผู้ช่วยอธิบายรันที่จบแล้วและเสนอการเปลี่ยนพารามิเตอร์ ข้อเสนอถูกตรวจ
กับ schema ของ study และติดป้ายว่ายังไม่ได้ทดสอบจนกว่าจะมีคนรัน ระบุผู้ให้บริการ
(provider) ที่ตอบทุกครั้ง

## ขอบเขต

- `src/formula_ultimate/workbench/assistant.py` (ใหม่):
  - `AssistantUnavailableError` (→ 503 ข้อความระบุ `ANTHROPIC_API_KEY`),
    `AssistantProviderError` (→ 502 การเรียก provider หรือคำตอบล้มเหลว),
    `RunNotFinishedError` (→ 409 รันยัง `queued`/`running`)
  - `select_provider(environ)`: อ่าน `FU_ASSISTANT_PROVIDER` ทุกคำขอ
    `fake` → fake; `anthropic` → Anthropic ต้องมี `ANTHROPIC_API_KEY`;
    ไม่ตั้ง/ว่าง → Anthropic เมื่อมี `ANTHROPIC_API_KEY` ไม่เช่นนั้นใช้ไม่ได้;
    ค่าอื่น → ใช้ไม่ได้ พร้อมระบุค่าที่ถูกต้อง
  - Fake provider: กำหนดแน่นอน ทำงานออฟไลน์ ข้อความสรุปสถานะ outcome error
    และ metric พร้อมหน่วยจากเรคคอร์ดรันจริง และบอกว่าเป็นตัวแทนออฟไลน์แบบกฎ
    ไม่ใช่โมเดลภาษา ข้อเสนอใช้กฎตายตัวหนึ่งข้อ (ขยับพารามิเตอร์ไม่เกินสองตัว
    10 % ของช่วงเข้าหากลางช่วง ภายในขอบเขต)
  - Anthropic provider: SDK ทางการ `anthropic` โมเดลจาก `FU_ASSISTANT_MODEL`
    (ค่าเริ่มต้น `claude-sonnet-5-5`) คีย์อ่านจาก environment เท่านั้น prompt มี
    schema ของ study และเรคคอร์ดรัน คำตอบต้องเป็น JSON object
    `{"text", "suggestions"}` ฉีด client factory ได้ เพื่อให้เทสต์ไม่เรียกเครือข่าย
  - การตรวจข้อเสนอ: ข้อเสนอที่พารามิเตอร์ไม่รู้จัก ค่าไม่ใช่ตัวเลขจำกัด หรืออยู่นอก
    ขอบเขตของ study จะไม่ถูก clamp แต่ย้ายไป `rejected_suggestions` พร้อมเหตุผล
  - คำตอบ: `provider`, `model`, `run_id`, `study_id`, `text`,
    `suggestions` (`parameter`, `value`, `unit`, `rationale`),
    `rejected_suggestions`, `evidence_note` (ยังไม่ได้ทดสอบจนกว่าจะรัน), `claim_level`
- `src/formula_ultimate/workbench/app.py`: `POST /api/assistant/explain`
  (รันไม่รู้จัก 404, body ผิด 422, 409, 502, 503 ตามข้างบน)
- `tests/test_workbench_assistant.py` (ใหม่) กรณี HTTP ข้ามเมื่อไม่มี FastAPI

## ผู้ทำ

Codex เขียนโมดูล route และเทสต์จากสเปกของ Claude (`artifacts/codex311_task.md`)
Claude รีวิวด้วย `git diff` แก้ไข เขียนเอกสาร และ commit

## นิยามการทดลอง

ไม่ใช่การทดลองฟิสิกส์ ตัวแปรอิสระ: การเลือก provider (environment) ตัวแปรตาม:
HTTP status และฟิลด์ของคำตอบ ตัวควบคุม: เรคคอร์ดรันเดียวกัน สำเร็จ: แถวสัญญาใน
`GOAL.md` เป็นจริง ล้มเหลว: ข้อเสนอนอกขอบเขตถูกคืนว่าใช้ได้ ไม่มีชื่อ provider
เทสต์เรียกเครือข่าย หรืออ่าน API key จากที่อื่นที่ไม่ใช่ environment

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_assistant -v`
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; บันทึกผลแต่ละ gate

## เกณฑ์ความสำเร็จ

- เทสต์ใหม่ผ่าน; Gate 1 และ 2 ผ่านใน shell ของเอเจนต์
- Gate 3 ผ่าน (ชุด API ทั้งหมดเขียว)

## การพยายามหักล้าง

- คำตอบ Anthropic ที่ฉีดเข้าไปซึ่งมีข้อเสนอนอกขอบเขตหรือไม่รู้จัก ต้องไปอยู่ใน
  `rejected_suggestions` ไม่ใช่ `suggestions`
- คำตอบ Anthropic ที่ผิดรูปแบบให้ 502 ไม่ใช่ 500 และไม่ใช่ 200 ว่าง
- ไม่มี provider และไม่มีคีย์ → 503 ระบุ `ANTHROPIC_API_KEY`

## ความเสี่ยง

- การเรียก Anthropic จริงไม่ถูกทดสอบใน CI (ไม่มีคีย์ ไม่มีเครือข่าย) ทดสอบเฉพาะ
  ทาง client ที่ฉีดเข้าไป
- ค่าเริ่มต้นของ model id อาจต้องเปลี่ยนเมื่อสายโมเดลเปลี่ยน ปรับได้ผ่าน
  `FU_ASSISTANT_MODEL`

## สิ่งที่ไม่ทำ

- ไม่มี UI ไม่มีประวัติแชต ไม่รันข้อเสนออัตโนมัติ ไม่เปลี่ยนฟิสิกส์
