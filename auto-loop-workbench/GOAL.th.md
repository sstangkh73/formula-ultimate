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
- ธีมมืด (ความสว่างของพื้นหลัง body ต่ำกว่า 0.2), ไม่มีการเลื่อนหน้าแนวนอนที่ 1280×800, ไม่มี page error
  ที่ไม่ถูกจับ

## กฎความซื่อตรง

- ห้ามโกง gate: ห้าม hard-code คำตอบสำหรับ input ของเทสต์ ห้ามทำกรณีพิเศษให้ acceptance check ห้ามข้ามหรือทำ
  เทสต์ให้อ่อนลง
- Metric มาจากการรันโมเดลจริง UI และ API ห้ามเปลี่ยนป้ายผล Level-0 ให้ดูเหมือนผ่านการ validate แล้ว
- Provider assistant แบบ fake มีไว้สำหรับเทสต์และเดโมแบบออฟไลน์ UI ต้องแสดงว่า provider ไหนเป็นผู้ตอบ
