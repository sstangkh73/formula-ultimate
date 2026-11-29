# Goal ของลูป: Formula Ultimate Workbench v1

ต้นฉบับภาษาอังกฤษ: `GOAL.md`

ไฟล์ที่ป้องกันไว้: ลูปจะหยุดถ้าไฟล์นี้เปลี่ยน กำหนดโดย Work 300

## สิ่งที่เจ้าของโปรเจกต์ต้องการ

แพลตฟอร์มทดลองและปรับจูนรถสำหรับ STEM2Connect AI Hackathon ความสามารถภายในทุกอย่างที่งานส่งต้องใช้
ต้องเข้าถึงได้ด้วยการคลิกใน UI บนเบราว์เซอร์แบบโปรแกรม CAD ไม่ใช่ผ่าน CLI แผนละเอียด work item และลำดับ
อยู่ใน `docs/plans/workbench_ui_v1/PLAN.md` ให้ทำตามนั้น

ฟิสิกส์ยังอยู่ในโมเดลเดิม Workbench ครอบโมเดลเหล่านั้น ไม่เขียนใหม่และไม่แก้ ผลทุกชิ้นยังเป็นผล Level-0
และต้องบอกเช่นนั้น

## "เสร็จ" หมายถึง

`auto-loop-workbench/verify.ps1` คืนค่า 0 บน tree ที่สะอาดและ commit แล้ว:

| Gate | คำสั่ง | ความหมาย |
|---|---|---|
| 1 | `python scripts/validation/check_material_publication_boundary.py` | กฎของ repository |
| 2 | `python -m unittest discover -s tests` | ไม่มีอะไรถดถอย |
| 3 | `python -m unittest discover -s auto-loop-workbench/acceptance` | สัญญา HTTP API ด้านล่าง |
| 4 | `npm --prefix ui run build` และ `npm --prefix ui run test` | UI build ได้, unit test ของ UI ผ่าน |
| 5 | Playwright กับ `auto-loop-workbench/acceptance/e2e/` | สัญญา UI ด้านล่าง บน Edge ที่ติดตั้งอยู่ |

## สัญญา API (Gate 3)

Package `formula_ultimate.workbench` ฟังก์ชัน `formula_ultimate.workbench.app.create_app(data_dir, static_dir=None)`
คืนค่า FastAPI app สถานะทั้งหมดอยู่ใต้ `data_dir` app ใหม่บน `data_dir` เดิมต้องเห็นผลรันและ setup ก่อนหน้า
คำสั่ง `python -m formula_ultimate.workbench --host 127.0.0.1 --port N --data-dir D --static-dir S`
เสิร์ฟ API และเมื่อระบุ `S` จะเสิร์ฟ UI ที่ build แล้วที่ `/`

สถานะสุดท้ายของงานคือ `completed`, `failed` และ `invalid` สถานะที่ยังไม่จบคือ `queued` และ `running`
error ทางฟิสิกส์หรือตัวเลขระหว่างรันทำให้รันเป็น `invalid` หรือ `failed` พร้อมข้อความ `error`
ต้องไม่ทำให้เกิด HTTP 500 และต้องไม่ถูกซ่อน

| Endpoint | สัญญา |
|---|---|
| `GET /api/health` | `{"status": "ok", ...}` |
| `GET /api/studies` | รายการ แต่ละอันมี `study_id`, `title`, `claim_level` (มีคำว่า `Level-0`), `primary_metric`, `metrics` (แต่ละอันมี `name`, `unit`, `direction` เป็น `minimize`/`maximize`), `parameters` (แต่ละอันมี `name`, `label`, `unit`, `default`, `minimum`, `maximum`, `group`, `description`) ต้องมี `full_race`, `digital_race`, `corridor_lap` ค่า default ทุกตัวอยู่ในขอบเขต `full_race` มีพารามิเตอร์ `commanded_tractive_force_n` และ `initial_onboard_energy_j` |
| `GET /api/studies/{id}` | study เดียว; id ที่ไม่รู้จัก → 404 |
| `GET /api/circuits` | สนามใน catalogue ทั้ง 10 แต่ละอันมี `circuit_id`, `name`, `lap_length_m`, `race_laps` |
| `GET /api/corridors` | แต่ละอันมี `corridor_id`, `closed_loop`, `points` (คู่ `[x_m, y_m]` อย่างน้อย 50 คู่ จุดแรกและจุดสุดท้ายห่างกันไม่เกิน 0.5 m เมื่อเป็นวงปิด) |
| `POST /api/runs` | body `{"study_id", "parameters": {...}, "seed": int}`; พารามิเตอร์ที่ไม่ส่งใช้ค่า default study ที่ไม่รู้จัก → 404 พารามิเตอร์ที่ไม่รู้จัก ค่าที่ไม่ใช่ตัวเลข หรือค่านอกขอบเขต → 422 โดยมีชื่อพารามิเตอร์ใน `detail` สำเร็จ → 201/202 พร้อม `run_id`, `status` |
| `GET /api/runs` | รายการสรุปผลรัน |
| `GET /api/runs/{id}` | `run_id`, `study_id`, `status`, `outcome`, `parameters` (ค่าที่ใช้จริงรวม default), `seed`, `metrics` (ชื่อ → ตัวเลขหรือ null), `claim_level`, `replay` (มี `seed` และ `model_version`), `result_sha256` (hex 64 ตัว), `error` ที่ไม่รู้จัก → 404 |
| `GET /api/runs/{id}/telemetry` | `{"time_s": [...], "channels": {name: {"unit", "values"}}}`; `time_s` ไม่ลดลง; ทุก channel ยาวเท่า `time_s`; ไม่เกิน 5000 จุด `full_race` มี `speed_mps` และ `remaining_energy_j`; `corridor_lap` มี `x_m` และ `y_m` |
| `GET /api/compare?run_ids=a,b` | `metrics`: ชื่อ → `{"unit", "values": [a, b], "delta_from_first": [0, b-a]}` |
| `POST /api/setups`, `GET /api/setups` | `{"name", "study_id", "parameters"}` ตรวจแบบเดียวกับรัน → 201 พร้อม `setup_id`; เก็บถาวร |
| `POST /api/sweeps`, `GET /api/sweeps/{id}` | body `{"study_id", "base_parameters", "axes": [{"name", "values"}], "seed"}`, 1 หรือ 2 แกน, ไม่เกิน 400 จุด, ตรวจค่า (422) ผล: `status`, `metric`, `points` (แต่ละจุดมี `parameters`, `run_id`, `status`, `metric_value`); หนึ่งจุดต่อหนึ่งช่องของ grid |
| `POST /api/optimizations`, `GET /api/optimizations/{id}` | body `{"study_id", "base_parameters", "variables": [{"name", "minimum", "maximum"}], "budget", "seed"}`; ขอบเขตตัวแปรต้องอยู่ในขอบเขตของ study (ไม่เช่นนั้น 422) ผล: `status`, `metric`, `direction`, `baseline` (`parameters`, `metric_value`), `best` (`parameters`, `metric_value`, `run_id`), `evaluations` (แต่ละอันมี `parameters`, `metric_value`, `run_id`) จำนวน evaluation ไม่เกิน `budget` รวม baseline; ตัวแปรทุกค่าที่ประเมินอยู่ในขอบเขต; `best` ไม่แย่กว่า `baseline`; request เดิม → `best` เดิม ใช้แค่ numpy |
| `POST /api/assistant/explain` | body `{"run_id"}` เมื่อ `FU_ASSISTANT_PROVIDER=fake`: 200 พร้อม `provider` = `fake`, `text` ไม่ว่าง, `suggestions` (แต่ละอันมี `parameter` จาก study, `value` ในขอบเขต, `rationale`) และ `evidence_note` ที่บอกว่าคำแนะนำยังไม่ได้ทดสอบจนกว่าจะรัน provider `anthropic` (ค่าเริ่มต้นเมื่อตั้ง `ANTHROPIC_API_KEY`) ใช้ SDK ทางการ `anthropic` โมเดลจาก `FU_ASSISTANT_MODEL` (ค่าเริ่มต้น `claude-sonnet-5-5`) ไม่มี provider ใช้ได้ → 503 โดย `detail` ระบุ `ANTHROPIC_API_KEY` รันที่ไม่รู้จัก → 404 |

## Provider และ tool ของ assistant (Gate 3, เพิ่มโดย Work 327)

แผนเพิ่มของเจ้าของ 2026-11-29: assistant ใช้ API ของทุกเจ้าได้ และ AI ใช้ tool ภายในได้ทั้งหมด (แผน Phase 5b)
ทดสอบโดย `acceptance/test_workbench_ai_tools.py` ไม่มีเทสต์ใดเรียก API จริงของผู้ให้บริการ

| Endpoint | สัญญา |
|---|---|
| `GET /api/assistant/providers` | list แต่ละรายการมี `provider`, `configured` (bool), `default_model` (str), `key_env` (list ชื่อตัวแปร environment) ต้องมี `fake`, `anthropic`, `openai`, `gemini`, `openai_compatible` `fake` ตั้งค่าแล้วเสมอ `anthropic` ระบุ `ANTHROPIC_API_KEY` และ `openai` ระบุ `OPENAI_API_KEY` provider ถือว่าตั้งค่าแล้วเมื่อมี key ตัวใดตัวหนึ่ง (endpoint `openai_compatible` ในเครื่องที่ `FU_ASSISTANT_BASE_URL` อาจไม่ต้องมี key) ไม่มี response ใดมีค่าของ key เลย |
| `GET /api/assistant/tools` | list แต่ละ tool มี `name` (ไม่ซ้ำ, `[a-zA-Z0-9_-]{1,64}`), `description`, `input_schema` (JSON schema ที่มี `"type": "object"`), `api` (list ไม่ว่างของสตริง `"METHOD /path"` ตาม route template ของแอป) ทุก route ใน `/api/` ยกเว้น `/api/health` และ `/api/assistant/...` ต้องอยู่ใน `api` ของ tool ใด tool หนึ่ง |
| `POST /api/assistant/chat` | body `{"messages": [{"role", "content"}], "provider"?, "model"?, "max_tool_calls"?}` `max_tool_calls` อยู่ระหว่าง 0 ถึง 12 (ค่าเริ่มต้น 12) ไม่เช่นนั้น 422 ที่ระบุ `max_tool_calls` provider ที่ไม่รู้จัก → 422 provider ที่ระบุแต่ยังไม่ตั้งค่า → 503 ที่ระบุตัวแปร key ของมัน ไม่มี provider เลย → 503 ที่ระบุ `ANTHROPIC_API_KEY` สำเร็จ → 200 พร้อม `provider`, `model`, `reply` (ไม่ว่าง), `claim_level` (มี `Level-0`) และ `tool_calls` (แต่ละอันมี `name`, `arguments` แบบ object และ `result` หรือ `error`) tool รันผ่าน run manager เดียวกับผู้ใช้ error ของ tool ส่งกลับให้โมเดล ไม่เป็น HTTP 500 |

การเลือก provider: `provider` ในคำขอ ถ้าไม่มีใช้ `FU_ASSISTANT_PROVIDER` ถ้าไม่มีใช้เจ้าแรกที่ตั้งค่าแล้วตามลำดับ
`anthropic`, `openai`, `gemini`, `openai_compatible` key มาจาก environment เท่านั้น (`ANTHROPIC_API_KEY`,
`OPENAI_API_KEY`, `GEMINI_API_KEY` หรือ `GOOGLE_API_KEY`, `FU_ASSISTANT_API_KEY`) พร้อม `FU_ASSISTANT_MODEL`
และ `FU_ASSISTANT_BASE_URL`

provider `fake` ทำงานแบบ deterministic และ offline และใช้ tool จริง: เมื่อข้อความล่าสุดของผู้ใช้ระบุ study id
มันเรียก tool ที่เริ่มรัน study นั้นด้วยค่าเริ่มต้น รอรันเสร็จ และตอบพร้อม run id และค่า primary metric จากรันนั้น
ถ้าไม่ระบุ study จะเรียก tool ที่แสดงรายการ study และตอบด้วย id ของ study เมื่อ `max_tool_calls` เป็น 0 จะไม่เรียก tool ใดเลย

## สิ่งที่ต้องส่ง (Gate 3, เพิ่มโดย Work 327)

ทดสอบโดย `acceptance/test_workbench_handin.py`: `scripts/run_workbench.ps1` build UI ด้วย npm และเปิด
`formula_ultimate.workbench` บน `127.0.0.1` ในคำสั่งเดียว และ parse ได้โดยไม่มี error `docs/workbench/USER_GUIDE.md`
และฉบับไทย `USER_GUIDE.th.md` เป็นคู่มือจริง (มากกว่า 60 บรรทัดแต่ละไฟล์) คู่มือภาษาอังกฤษครอบคลุมสคริปต์เปิดโปรแกรม,
ทุก workspace (Setup, Circuit, Simulate, Results, AI Tune), ความหมายของ Level-0 และการตั้งค่า assistant
(`FU_ASSISTANT_PROVIDER`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `FU_ASSISTANT_BASE_URL`,
`openai_compatible`)

## สัญญา UI (Gate 4 และ 5)

`ui/` เป็นแอป Vite + React + TypeScript มี script `build` และ `test` และมี Playwright
(`@playwright/test`) เป็น dev dependency หน้าตาตาม layout ของ CAD แบบ parametric ที่อธิบายในแผน
(ลอกเฉพาะรูปแบบการจัดหน้าจอ ไม่ใช้ทรัพย์สินของผู้ผลิต) สเปก e2e ใน `acceptance/e2e/` อ้างอิง element
ด้วยค่า `data-testid` เหล่านี้:

- เปลือก: `app-menu`, `quick-access`, `workspace-switcher` ที่มีปุ่ม `workspace-setup`,
  `workspace-circuit`, `workspace-simulate`, `workspace-results`, `workspace-ai-tune`; `ribbon`
  (มี `ribbon-group` อย่างน้อยหนึ่งอัน เนื้อหาเปลี่ยนตาม workspace); `browser-tree`; `viewport`
  (มี canvas หรือ svg) พร้อม `view-cube` และ `nav-bar`; `property-panel`; `bottom-panel` ที่มีแท็บ
  `tab-telemetry`, `tab-residuals`, `tab-console`, `tab-replay`; `timeline`; `status-bar`
- Study และพารามิเตอร์: `study-select` (`<select>` ที่ค่า option คือ study id); ทุกพารามิเตอร์มี input
  `param-<name>` และป้ายหน่วย `unit-<name>`; ค่านอกขอบเขตแสดง `param-error-<name>` และปิดการใช้งาน
  `run-button`
- การรัน: `run-button`, `stop-button`, `run-status` ใน status bar (แสดงข้อความสถานะรัน), `claim-badge`
  (มีคำว่า `Level-0`), `run-history` ที่มี `run-item` หนึ่งอันต่อหนึ่งรัน, `telemetry-chart` (canvas หรือ
  svg) หลังรัน กด `r` นอกช่อง input เพื่อเริ่มรัน
- สนาม: `track-map` (svg ที่มี `path`) สำหรับ `corridor_lap`
- การปรับจูน: `sweep-start` และ `sweep-result`; workspace AI Tune ที่มี `optimizer-start`,
  `optimizer-best` (แสดงตัวเลขเมื่อเสร็จ), `assistant-explain` และ `assistant-text`
- แชท AI (Work 327, `acceptance/e2e/ai-chat.spec.ts`): ใน workspace AI Tune มี `assistant-provider-select`
  (`<select>` ที่ค่า option เป็น id ของ provider รวมถึง `fake`), `assistant-chat-input`, `assistant-chat-send`,
  `assistant-chat-reply` หนึ่งอันต่อคำตอบ, `assistant-chat-provider` หนึ่งอันต่อคำตอบที่แสดงว่า provider ใดตอบ
  และ `tool-call-card` หนึ่งใบต่อ tool call รันที่ AI เริ่มต้องแสดงใน `run-history` เป็น `run-item`
- ธีมมืด (ความสว่างของพื้นหลัง body ต่ำกว่า 0.2), ไม่มีการเลื่อนหน้าแนวนอนที่ 1280×800, ไม่มี page error
  ที่ไม่ถูกจับ

## กฎความซื่อตรง

- ห้ามโกง gate: ห้าม hard-code คำตอบสำหรับ input ของเทสต์ ห้ามทำกรณีพิเศษให้ acceptance check ห้ามข้ามหรือทำ
  เทสต์ให้อ่อนลง
- Metric มาจากการรันโมเดลจริง UI และ API ห้ามเปลี่ยนป้ายผล Level-0 ให้ดูเหมือนผ่านการ validate แล้ว
- Provider assistant แบบ fake มีไว้สำหรับเทสต์และเดโมแบบออฟไลน์ UI ต้องแสดงว่า provider ไหนเป็นผู้ตอบ
