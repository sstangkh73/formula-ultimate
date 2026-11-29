# ผล Work 329: ชั้นผู้ให้บริการผู้ช่วย AI (แผนแถว 317a)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_329_assistant-provider-layer-result.md`

แผน: `2026-11-29_329_assistant-provider-layer-plan.md` Status: Completed

## Files changed

- ไฟล์ใหม่ `src/formula_ultimate/workbench/providers.py`: ตาราง `ProviderInfo`
  (`fake`, `anthropic`, `openai`, `gemini`, `openai_compatible`; `key_env`,
  โมเดลเริ่มต้น), `is_configured`, `list_providers`, `resolve_provider_name`
  (คำขอ, `FU_ASSISTANT_PROVIDER`, แล้วลำดับอัตโนมัติ), `ToolSpec`,
  `ToolCall`, `ProviderReply`, ABC `AssistantProvider`, `FakeProvider`,
  `AnthropicProvider` (tool use), `OpenAIProvider` (function calling ใช้กับ
  `openai_compatible` ผ่าน `FU_ASSISTANT_BASE_URL` ด้วย), `GeminiProvider`
  (REST ผ่าน `httpx` คีย์อยู่ใน header `x-goog-api-key` ทำความสะอาด schema),
  `build_provider` ข้อผิดพลาดของผู้ให้บริการกลายเป็น `AssistantProviderError`
  โดยแทนค่าคีย์ด้วย `***` คลาสข้อผิดพลาดย้ายมาที่นี่และ re-export จาก
  `assistant.py`
- `src/formula_ultimate/workbench/assistant.py`: `explain_run` ใช้ได้กับทุก
  ผู้ให้บริการ (อาร์กิวเมนต์ `provider`, `model`, `client_factories`,
  `http_client`) มี `_explain_prompt` และ `_parse_explain_reply` ใช้ร่วมกัน
- `src/formula_ultimate/workbench/app.py`: `GET /api/assistant/providers`
- `pyproject.toml`: `openai>=2.32` ใน extra `workbench`
- ไฟล์ใหม่ `tests/test_workbench_providers.py` (9 เทสต์ ใช้ client จำลองและ
  `httpx.MockTransport` ไม่ใช้เครือข่าย ไม่ใช้คีย์จริง)

## Decisions

- **explain คงค่าเริ่มต้นตามสัญญาเดิม** สัญญา explain ใน `GOAL.md` ระบุว่า
  `anthropic` เป็นค่าเริ่มต้นเมื่อมี `ANTHROPIC_API_KEY` และไม่มีผู้ให้บริการ
  → 503 เครื่องนี้ตั้ง `OPENAI_API_KEY` ไว้ เมื่อใช้ลำดับอัตโนมัติเต็ม เทสต์
  HTTP เดิมใน `tests/test_workbench_assistant.py` ส่งคำขอจริงไป OpenAI และได้
  502 จึงให้ `explain_run` และ `select_provider` ใช้
  `EXPLAIN_AUTO_ORDER = ("anthropic",)` ผู้ให้บริการอื่นใช้กับ explain ได้เมื่อ
  ระบุชื่อเท่านั้น (`FU_ASSISTANT_PROVIDER` หรืออาร์กิวเมนต์)
  `resolve_provider_name` มีอาร์กิวเมนต์ `auto_order` เพิ่ม endpoint chat
  (แถว 317b) จะใช้ลำดับเต็ม `anthropic, openai, gemini, openai_compatible`
  เทสต์ถดถอย `test_explain_auto_selects_only_anthropic`
- โมเดลเริ่มต้น: `claude-sonnet-5-5`, `gpt-5`, `gemini-2.5-flash`;
  `openai_compatible` ไม่มีค่าเริ่มต้น ต้องตั้ง `FU_ASSISTANT_MODEL` ยังไม่ได้
  ตรวจกับรายการโมเดลจริงของผู้ให้บริการ (ไม่มีเครือข่าย)
- `FakeProvider.complete` คืนข้อความคงที่ไม่มีการเรียกเครื่องมือ การใช้เครื่องมือ
  แบบมีสคริปต์มาพร้อมทะเบียนเครื่องมือ (แถว 317b)

## Validation

- `python -m unittest tests.test_workbench_providers tests.test_workbench_assistant`
  → exit 0, `Ran 17 tests`, `OK`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` →
  exit 0: Gate 1 PASS, Gate 2 `Ran 1283 tests`, `OK (skipped=11)`,
  `REGRESSION GATES PASSED (1-2)`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` → Gate 1 PASS,
  Gate 2 PASS, Gate 3 FAIL `Ran 23 tests`, `FAILED (failures=8)` (เดิม 9):
  `test_providers_are_listed_without_keys` ผ่านแล้ว เทสต์ chat/tools 6 ตัว
  รอแถว 317b และเทสต์ hand-in 2 ตัวรอแถว 319 ไม่ได้รัน Gate 4 และ 5
  (verify หยุดที่ Gate 3; ไม่มีการเปลี่ยน UI) ผลอยู่ใน
  `artifacts/verify329.txt`

## Done by

Codex เขียน `providers.py` การเปลี่ยน `assistant.py`/`app.py`/`pyproject.toml`
และเทสต์ (`artifacts/codex329_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-151421.log`; การขยายเทสต์
`artifacts/codex329b_task.md`, log `.loop/codex/20261129-152022.log`)
Claude เขียนสเปก ตรวจด้วย `git diff` คืนการห่อข้อผิดพลาดตอนสร้าง client
anthropic ค่าเริ่มต้นใน `explain_run` แยก `_explain_prompt` เพิ่ม
`EXPLAIN_AUTO_ORDER` พร้อมเทสต์ถดถอย และลบ work log Work 330 ที่ Codex
สร้างเกินมา sandbox ของ Codex รัน Python ที่ใช้ temp directory ไม่ได้
(`WinError 5`, `CreateProcessAsUserW failed: 5`) Claude รันเทสต์ทั้งหมดนอก
sandbox

## Limitations

- ตรวจรูปแบบคำขอและคำตอบกับ mock เท่านั้น ไม่ใช่ API จริง ไม่มีการเรียกจริง
- ยังไม่มี endpoint chat ทะเบียนเครื่องมือ หรือตัวเลือกใน UI

## Follow-up

- Work 330: แผนแถว 317b (ทะเบียนเครื่องมือ, `GET /api/assistant/tools`,
  `POST /api/assistant/chat`, การใช้เครื่องมือแบบมีสคริปต์ของ fake)
