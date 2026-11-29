# ผล Work 322: แผนเพิ่มสำหรับ AI ทุกเจ้าและการเข้าถึง tool ทั้งหมด

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_322_any-provider-tool-using-ai-plan-amendment-result.md`

แผน: `2026-11-29_322_any-provider-tool-using-ai-plan-amendment-plan.md`

## ไฟล์ที่เปลี่ยน

- `docs/plans/workbench_ui_v1/PLAN.md`, `PLAN.th.md`: Phase 5b แถว 317a, 317b, 317c
- `auto-loop-workbench/progress.md`, `progress.th.md`: log ของ Work 322
- แผนและผลคู่นี้ ทั้งภาษาอังกฤษและไทย

## การตัดสินใจ

- **provider:** `fake`, `anthropic`, `openai`, `gemini` และ `openai_compatible` ตัว compatible ครอบคลุม OpenRouter, Groq,
  Mistral, DeepSeek, xAI, Together และ server ในเครื่อง (Ollama, LM Studio, vLLM) ผ่าน `FU_ASSISTANT_BASE_URL`
  Gemini ใช้ REST ผ่าน `httpx` ที่ติดตั้งแล้ว จึงไม่ต้องเพิ่ม package SDK `openai` (2.32.0) ติดตั้งอยู่แล้ว
  การออกแบบนี้ใช้ได้กับ Codex ที่ไม่มีเครือข่าย
- **key:** อ่านจาก environment เท่านั้น ไม่เก็บ ไม่บันทึก log และไม่คืนค่า `GET /api/assistant/providers` แสดงแค่ว่าตั้งค่าแล้วหรือยัง
- **tool ทั้งหมด:** ทุกความสามารถใน `/api/` เป็น tool ที่สร้างจากฟังก์ชันเดียวกับ HTTP API เทสต์ครอบคลุม route ทำให้รายการ tool
  ครบเสมอเมื่อ API โตขึ้น
- **ขีดจำกัด:** ไม่เกิน 12 tool call และเริ่มรันไม่เกิน 50 รันต่อคำขอแชท และ UI ถามผู้ใช้ก่อนคำขอที่จะเริ่มรันเกิน 20 รัน
  ผลยังมีป้าย claim Level-0
- **ลำดับ:** หลังแถว 317 (workspace AI Tune) และก่อนแถว 318 (e2e) เพื่อให้ phase end-to-end ครอบคลุมแผง AI ตัวสุดท้าย

## คำสั่งและผล

| คำสั่ง | Exit | Output |
|---|---|---|
| `python -c "import openai, anthropic, httpx; ..."` | 0 | `2.32.0 1.8.0 0.28.1` |
| `python -m unittest tests.test_repository_contract` | 0 | `Ran 6 tests`, `OK` |

## ข้อจำกัด

- เป็นแผนเท่านั้น ยังไม่มีโค้ดของ provider หรือ tool
- ไม่มีการทดสอบเรียก API จริงของผู้ให้บริการแบบอัตโนมัติ แต่ละ provider ทดสอบด้วย reply จำลองเท่านั้น
  การเรียกจริงครั้งแรกด้วย key จึงต้องตรวจเอง

## งานต่อเนื่อง

ลูปทำแถว 317 แล้ว 317a, 317b และ 317c ตั้งแต่ Work 323 เป็นต้นไป
