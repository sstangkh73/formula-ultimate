# ผลงาน Work 311: ผู้ช่วย AI

ต้นฉบับภาษาอังกฤษ: `2026-11-29_311_workbench-ai-assistant-result.md`

แผน: `2026-11-29_311_workbench-ai-assistant-plan.md`

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/assistant.py` (ใหม่): `select_provider`,
  `check_suggestions`, `fake_explain`, `anthropic_explain`, `explain_run`,
  `AssistantUnavailableError`, `AssistantProviderError`,
  `RunNotFinishedError`, `DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"`,
  `EVIDENCE_NOTE`, `SYSTEM_PROMPT`
- `src/formula_ultimate/workbench/app.py`: `create_app(...,
  assistant_client_factory=None)`; `POST /api/assistant/explain` (200; 404
  รันไม่รู้จัก; 422 `run_id` ไม่ใช่สตริง; 409 รันยังไม่จบ; 502 provider ล้มเหลว;
  503 ไม่มี provider)
- `tests/test_workbench_assistant.py` (ใหม่ 8 เทสต์; เทสต์ HTTP ข้ามเมื่อไม่มี FastAPI)

## การตัดสินใจ

- อ่านตัวแปร environment จาก `os.environ` ทุกคำขอ ไม่ใช่ตอน `create_app`
  เพราะเทสต์ acceptance ตั้งค่าหลังสร้างแอป
- เมื่อไม่ตั้ง `FU_ASSISTANT_PROVIDER` จะเลือก Anthropic เฉพาะเมื่อมี
  `ANTHROPIC_API_KEY` ค่า provider ที่ไม่รู้จักให้ 503 พร้อมรายการค่าที่ถูกต้อง
  ไม่ถอยไปใช้ `fake` แบบเงียบ ๆ
- ไม่ clamp ข้อเสนอ พารามิเตอร์ที่ไม่รู้จัก ค่าไม่จำกัดหรือเป็น boolean ค่านอกขอบเขต
  ข้อเสนอซ้ำ หรือ rationale ว่าง จะไปอยู่ใน `rejected_suggestions` พร้อมเหตุผล
  เพื่อให้ UI แสดงได้ว่า provider เสนออะไรและทำไมถูกปฏิเสธ
- fake provider บอกว่าเป็น "Offline rule-based assistant (not a language
  model)" และใช้กฎตายตัวหนึ่งข้อ (ขยับพารามิเตอร์ไม่เกินสองตัว 10 % ของช่วงเข้าหา
  กลางช่วง) ข้อความสร้างจากเรคคอร์ดรันจริงและ schema ของ study เท่านั้น
- client ของ Anthropic อ่านคีย์จาก environment เอง (`anthropic.Anthropic()`)
  ไม่ส่ง ไม่เก็บ ไม่บันทึกคีย์ คำตอบที่ไม่ใช่ JSON object ตามที่คาด ข้อผิดพลาดของ
  คำขอ หรือข้อผิดพลาดตอนสร้าง client ให้ 502 พร้อมเหตุผล

## ผู้ทำ

- Codex เขียนโมดูล route และเทสต์จาก `artifacts/codex311_task.md`
  (log `auto-loop-workbench/.loop/codex/20261129-032100.log`; sandbox ของมันรัน
  เทสต์โมดูล 7 ตัวได้ แต่รันเทสต์ HTTP ไม่ได้)
- Claude รีวิวด้วย `git diff` เพิ่มการแปลงข้อผิดพลาดตอนสร้าง client เป็น 502 และ
  เพิ่มกรณีตามสเปกที่ Codex ขาดไป: เหตุผลการปฏิเสธและลำดับที่แน่นอน ค่าต่ำกว่า
  minimum ที่ไม่ถูก clamp ทาง HTTP ของ Anthropic ผ่าน client ที่ฉีดเข้าไป (200,
  provider `anthropic`) และทาง HTTP 502

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_assistant -v` → exit 0,
   `Ran 8 tests`, `OK`
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (เต็ม; Gate 1 และ 2
   เป็นคำสั่งเดียวกับ `-RegressionOnly`): ดู "ผล gate"

## ผล gate

verify เต็ม ผลอยู่ใน `artifacts/verify311.txt` exit 4 (ยังไม่ถึง Gate 4):

- Gate 1 PASS (`material publication boundary: PASS`)
- Gate 2 PASS (`Ran 1270 tests in 578.706s`, `OK (skipped=11)`) เทสต์ bridge
  ของ 308 ผ่านใน shell ของเอเจนต์
- Gate 3 PASS (`Ran 14 tests in 71.530s`, `OK`) ชุด API ทั้งหมดเขียว
  Phase 1 จึงเสร็จ
- Gate 4 FAIL ตามคาด (`Gate 4 FAILED: ui/package.json missing`); ยังไม่ถึง Gate 5
  ทั้งสองเป็นงานของ Phase 2 เป็นต้นไป

## ข้อจำกัด

- ไม่ได้ทดสอบการเรียก Anthropic API จริง (เทสต์ไม่มีคีย์และไม่มีเครือข่าย) ทดสอบ
  เฉพาะทาง client ที่ฉีดเข้าไป prompt และการแยกคำตอบยังไม่ได้ทดสอบกับโมเดลจริง
- ข้อเสนอของ fake provider เป็นกฎตายตัวสำหรับทดลองความไว ไม่ใช่คำแนะนำ
- คำอธิบายทุกครั้งเป็นเรื่องของรัน Level-0 และระบุผ่าน `claim_level`

## งานต่อไป

- Phase 2 แผนแถว "309": สร้าง `ui/` (Vite, React, TypeScript, Vitest) ธีมมืด
  API client; FastAPI ให้บริการ `ui/dist`
