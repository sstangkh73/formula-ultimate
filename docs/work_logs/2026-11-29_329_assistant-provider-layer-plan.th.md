# แผน Work 329: ชั้นผู้ให้บริการผู้ช่วย AI (แผนแถว 317a)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_329_assistant-provider-layer-plan.md`

Status: Completed

## Objective

อินเทอร์เฟซ `AssistantProvider` เดียว กับผู้ให้บริการห้าราย (`fake`,
`anthropic`, `openai`, `gemini`, `openai_compatible`) ตั้งค่าจากตัวแปร
สภาพแวดล้อมเท่านั้น เลือกผู้ให้บริการตาม `auto-loop-workbench/GOAL.md`
(หัวข้อ "Assistant providers and tools") และ `GET /api/assistant/providers`

## Scope and planned files

- ไฟล์ใหม่ `src/formula_ultimate/workbench/providers.py`: ตารางผู้ให้บริการ
  (`key_env`, โมเดลเริ่มต้น), `list_providers`, `resolve_provider_name`
  (จากคำขอ แล้ว `FU_ASSISTANT_PROVIDER` แล้วรายแรกที่ตั้งค่าไว้ตามลำดับ
  `anthropic`, `openai`, `gemini`, `openai_compatible`), `build_provider`,
  ชนิดข้อความและการเรียกเครื่องมือแบบกลาง และการแปลงการเรียกเครื่องมือแบบ
  เนทีฟสำหรับ Anthropic tool use, OpenAI function calling (ใช้กับ endpoint
  ที่เข้ากันได้ผ่าน `FU_ASSISTANT_BASE_URL` ด้วย) และ Gemini function
  declarations ผ่าน REST ด้วย `httpx` ข้อผิดพลาดของผู้ให้บริการกลายเป็น
  `AssistantProviderError` โดยลบค่าคีย์ออก
- `src/formula_ultimate/workbench/assistant.py`: `select_provider` และ
  `explain_run` ใช้การเลือกแบบใหม่ ให้ explain ใช้ได้กับทุกผู้ให้บริการ
  ข้อความ "ใช้ไม่ได้" ทุกข้อความระบุชื่อตัวแปรคีย์ทั้งหมด
- `src/formula_ultimate/workbench/app.py`: `GET /api/assistant/providers`
- `pyproject.toml`: `openai>=2.32` ใน extra `workbench`
- ไฟล์ใหม่ `tests/test_workbench_providers.py` (client จำลองและ
  `httpx.MockTransport` ไม่ใช้เครือข่าย ไม่ใช้คีย์จริง ข้ามเมื่อไม่มี FastAPI)

## Validation

- `python -m unittest tests.test_workbench_providers tests.test_workbench_assistant -v`
- Gate 3 รันชุด acceptance: `test_providers_are_listed_without_keys` ต้องผ่าน
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  แล้ว verify เต็ม (แตะ API)

## Success criteria

เทสต์ใหม่ผ่าน เทสต์ผู้ช่วยเดิมไม่แก้และยังผ่าน Gate 1 และ 2 ผ่าน
เทสต์ acceptance ของรายการผู้ให้บริการผ่าน

## Risks

Gate 3 ยังล้มที่เทสต์ chat, tools และ hand-in (แถว 317b, 319) รูปแบบคำขอ SDK
ของผู้ให้บริการตรวจกับ mock เท่านั้น ไม่ใช่ API จริง

## Non-goals

ไม่มี endpoint chat, ทะเบียนเครื่องมือหรือ agent loop (แถว 317b) ไม่มี UI
(แถว 317c) ไม่เรียกผู้ให้บริการจริง
