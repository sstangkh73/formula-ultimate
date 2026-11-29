# ผลงาน Work 330: ทะเบียนเครื่องมือของผู้ช่วยและลูปแชต (แผนแถว 317b)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_330_assistant-tools-and-chat-result.md`

แผน: `2026-11-29_330_assistant-tools-and-chat-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/tools.py` (ใหม่): เครื่องมือ 20 ตัว (`list_studies`,
  `get_study`, `list_circuits`, `list_corridors`, `start_run`, `get_run`,
  `wait_for_run`, `list_runs`, `get_telemetry`, `compare_runs`, `save_setup`,
  `list_setups`, `get_setup`, `start_sweep`, `get_sweep`, `list_sweeps`,
  `start_optimization`, `get_optimization`, `list_optimizations`,
  `explain_run`) handler เรียกฟังก์ชัน endpoint ของแอปเองที่ค้นจาก `app.routes`
  ด้วย `"METHOD /path"` ถ้า route ไม่มีจะล้มตั้งแต่สร้างแอป `execute_tool` ไม่โยน
  ข้อผิดพลาด (`HTTPException` → `"HTTP 404: ..."`) บังคับงบจำนวนรันต่อคำขอ
  (`start_run` 1, sweep = ขนาดกริด, optimization = `budget` ซึ่งรวม baseline แล้ว)
  และห่อผลทุกตัวเป็น `{"claim_level": CLAIM_LEVEL, "data": ...}` `get_telemetry`
  ลดจุดเหลือ `max_points` (2..500 ค่าเริ่มต้น 200) `wait_for_run` จำกัดเวลารอที่ 300 s
- `src/formula_ultimate/workbench/chat.py` (ใหม่): `run_chat` ตรวจ `messages`,
  `max_tool_calls` (0..12) และ `max_runs` (0..50) ก่อนสร้างผู้ให้บริการ แล้วรันลูป
  แบบมีขอบเขต คืน `provider`, `model`, `reply`, `claim_level`, `tool_calls`,
  `runs_started`, `limits`
- `src/formula_ultimate/workbench/providers.py`: `FakeProvider` ใช้เครื่องมือตาม
  สคริปต์ (มี study id ในข้อความผู้ใช้ล่าสุด → `start_run`, `wait_for_run` แล้วตอบด้วย
  run id และ `repr` ของเมตริกหลัก; ไม่มี → `list_studies`; ไม่มีเครื่องมือ → ข้อความเท่านั้น)
- `src/formula_ultimate/workbench/app.py`: `GET /api/assistant/tools`,
  `POST /api/assistant/chat` (แมป 422/503/502) พารามิเตอร์ใหม่แบบไม่บังคับ
  `create_app(..., assistant_client_factories=None, assistant_http_client=None)`
- `tests/test_workbench_chat.py` (ใหม่ 15 การทดสอบ ข้ามเมื่อไม่มี FastAPI)

## การตัดสินใจ (Claude แก้หลังรีวิว)

- `runs_started` เก็บ run id จาก `start_run`, `start_sweep` และ
  `start_optimization` เท่านั้น เวอร์ชันของ Codex สแกนทุกผลลัพธ์ ทำให้การเรียก
  `list_runs` รายงานรันเก่าทั้งหมดว่าเพิ่งเริ่ม
- ประวัติการสนทนาใส่เฉพาะ tool call ที่รันจริง OpenAI ปฏิเสธข้อความ assistant ที่มี
  `tool_calls` ไม่มีคำตอบ `tool` คู่กัน ซึ่งเกิดเมื่อคำตอบมี call มากกว่าขีดที่เหลือ
- เมื่อมีเครื่องมือรันไปแล้ว ทุกคำขอต่อจากนั้นยังส่งนิยามเครื่องมือ รวมถึงคำขอสุดท้าย
  หลังถึงขีดจำกัด และ call ที่ได้กลับมาตอนนั้นจะถูกละเลย Anthropic ปฏิเสธประวัติ
  `tool_use` ที่ไม่มี `tools`
- ผู้ให้บริการ fake ดูเฉพาะผลเครื่องมือหลังข้อความผู้ใช้ล่าสุด (แชตหลายรอบ) จับ study id
  ตามลำดับแคตตาล็อก (กำหนดแน่นอน) และรับมือรันที่เสร็จแต่ไม่มีค่าเมตริกโดยไม่เกิด `TypeError`

## การตรวจสอบ

- `python -m unittest tests.test_workbench_chat tests.test_workbench_providers tests.test_workbench_assistant`
  → `Ran 21 tests`, `OK` (ก่อนขยายการทดสอบ);
  `python -m unittest tests.test_workbench_chat` → `Ran 15 tests`, `OK`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` → exit 3:
  Gate 1 `material publication boundary: PASS`; Gate 2 `Ran 1298 tests`,
  `OK (skipped=11)`; Gate 3 `Ran 23 tests`, `FAILED (failures=2)`: การทดสอบ
  `test_workbench_ai_tools` ผ่านครบ 7 รายการ ที่ไม่ผ่าน 2 รายการคือ
  `test_one_command_start_script` และ `test_user_guide_in_both_languages`
  (แผนแถว 319 ยังไม่สร้าง) Gate 4 และ 5 ไม่ได้รัน (ไม่มีการเปลี่ยน UI)
- การรันเต็มครอบคลุม Gate 1 และ 2 แล้ว จึงไม่รัน `-RegressionOnly` ซ้ำ (gate เดียวกัน โค้ดเดียวกัน)

## ข้อจำกัด

- `runs_started` แสดงรันของ optimization เฉพาะเมื่อคำตอบตอนเริ่มมี run id อยู่แล้ว
  รันของ optimization เริ่มภายหลังในเบื้องหลัง
- เมื่อถึงขีดจำกัด tool call กลางคำตอบ คำขอสุดท้ายยังเสนอเครื่องมือ โมเดลจริงอาจเสีย
  หนึ่งคำตอบไปกับ call ที่ถูกละเลย
- ไม่ได้เรียก API ของผู้ให้บริการจริง เส้นทางของแต่ละรายทดสอบด้วยไคลเอนต์จำลอง
- ยังไม่มี UI (แถว 317c) ผลทั้งหมดยังเป็น Level-0

## งานต่อไป

- แผนแถว 317c: แผงแชต AI ใน UI (`acceptance/e2e/ai-chat.spec.ts`)
- จากนั้นแถว 318 และ 319 (hand-in)

## ผู้ทำ

Codex เขียน `tools.py`, `chat.py`, ผู้ให้บริการ fake, route และการทดสอบ
(`artifacts/codex330_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-160841.log`; ขยายการทดสอบจาก
`artifacts/codex330b_task.md`, log `.loop/codex/20261129-161601.log`)
Claude เขียนสเปก รีวิวด้วย `git diff` แก้ 4 ประเด็นข้างต้น และรันการตรวจสอบ
(sandbox ของ Codex เปิด Python ไม่ได้ในงานแรก)
