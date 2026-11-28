# ความคืบหน้าของ Workbench Loop

ต้นฉบับภาษาอังกฤษ: `progress.md`

ความจำระหว่างรอบ agent เพิ่มบันทึกในหัวข้อ Log ทุกรอบ และ commit พร้อม work item ของรอบนั้น
ฉบับไทยอัปเดตใน commit เดียวกัน

## สถานะเริ่มต้น (Work 300)

- Goal: `auto-loop-workbench/GOAL.md` แผน: `docs/plans/workbench_ui_v1/PLAN.md`
- Branch `loop/workbench-ui` แยกจาก `loop/functional-composition-v2` ที่ `9517089`
- เลข work ว่างถัดไป: 301 (เลขของ workbench เริ่มที่ 300)
- Gate 1 และ 2 ผ่าน Gate 3 fail เพราะยังไม่มี `formula_ultimate.workbench` Gate 4 และ 5 fail เพราะยังไม่มี `ui/`
- สภาพแวดล้อมที่เห็นเมื่อ 2026-11-28: Python 3.14.3 พร้อม fastapi 0.135.3, uvicorn 0.44.0,
  httpx 0.28.1, pydantic 2.12.5, anthropic 1.8.0; Node 24.15.0, npm 11.12.1; มี Microsoft Edge
- `pyproject.toml` พึ่งแค่ numpy และ CI ติดตั้งแค่นั้น เทสต์ workbench ใหม่ใน `tests/` ต้องข้ามเมื่อไม่มี FastAPI
- เทสต์เดิมหลายตัวอ่านหลักฐานในเครื่องที่ถูก gitignore (`artifacts/`, `papers/`) ให้รันลูปใน checkout นี้เท่านั้น
- ถ้า Gate 2 fail ในเทสต์ที่ไม่เกี่ยวกับการเปลี่ยนแปลงของคุณ ให้รันซ้ำหนึ่งครั้งและบันทึกชื่อเทสต์ไว้ที่นี่

## Bugs

problem report ที่เปิดอยู่และแก้แล้วของงาน workbench รูปแบบ:
`- [Open|Resolved] docs/problem_reports/<file>.md: หนึ่งบรรทัด (เกิดใน <hash>/Work NNN, แก้ใน Work MMM)`

- [Resolved] docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md: runner วนรอบและรัน verify ต่อทั้งที่ `claude -p` login ไม่ได้ (เกิดใน a468cfd/Work 300, แก้ใน Work 301)

## Log

### Work 300: แผนและการตั้งลูป, Completed

- ทำแล้ว: แผนละเอียด, ลูปนี้, สัญญา acceptance (ชุดทดสอบ API และสเปก e2e), กฎข้อความ commit และกฎ bug report
- ผู้ทำ: Claude (session แบบโต้ตอบกับเจ้าของโปรเจกต์)
- ถัดไป: Work 301 โครง package (`create_app`, `/api/health`, CLI, กลุ่ม dependency เสริม,
  เทสต์ที่ข้ามเมื่อไม่มี FastAPI)

### Work 301: หยุดลูปเมื่อ agent ทำงานไม่ได้ (แก้บั๊ก), Completed

- ทำแล้ว: `tools/agent-health.ps1` (`Get-AgentFailureReason`), probe agent ใน preflight, ตรวจความล้มเหลวทุกรอบ,
  exit code 5, regression test `tests/test_workbench_loop_agent_health.py`
- ผู้ทำ: Claude (session แบบโต้ตอบกับเจ้าของโปรเจกต์) หลังจากรอบที่ 1 ถึง 9 ของการรันลูปครั้งแรก fail เพราะ OAuth session หมดอายุ
- เลข work: งานแก้นี้ใช้เลข 301 ไปแล้ว item ในแผนที่ติดเลข 301 (โครง package) จะใช้เลขว่างถัดไปคือ 302
  และ item ถัดๆ ไปในแผนใช้เลขว่างถัดไปตามลำดับ
- ถัดไป: Work 302 โครง package (`create_app`, `/api/health`, CLI, กลุ่ม dependency เสริม, เทสต์ที่ข้ามเมื่อไม่มี FastAPI)

### Work 302: โครงแพ็กเกจ workbench, Completed

- ทำแล้ว: `formula_ultimate.workbench` (`create_app`, `GET /api/health`, mount UI แบบ static, CLI
  `python -m formula_ultimate.workbench`), กลุ่ม dependency เสริม `workbench` ใน `pyproject.toml`,
  `tests/test_workbench_health.py` (5 test, ข้ามเมื่อไม่มี FastAPI)
- ผู้ทำ: Claude (งานเล็ก ไม่ได้ใช้ Codex)
- Gate: 1 PASS, 2 PASS (`Ran 1174 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด (`test_health` ผ่าน, 16 failure
  ที่ studies/runs), 4 และ 5 ยังไม่ได้รัน
- ปัญหา: Bash tool ของลูปบล็อกคำสั่งหลายขั้นตอน (`&&`, `$?`, `sed -i`, `kill`) ให้ใช้คำสั่งเดียวต่อครั้ง,
  เครื่องมือ Write/Edit และสคริปต์ Python ใน `artifacts/` สำหรับ smoke test
- บั๊ก: ไม่มีเปิดหรือปิด
- ถัดไป: Work 303 study registry และ parameter schema (`/api/studies`, การแมป `full_race`)

### Work 303: ทะเบียน study และสคีมาพารามิเตอร์, Completed

- ทำแล้ว: `workbench/studies.py` (dataclass ของสคีมา, ทะเบียน `full_race`, `digital_race`, `corridor_lap`,
  `resolve_parameters` ที่ไม่ clamp ค่า, `ParameterValidationError` ที่ระบุชื่อพารามิเตอร์, `full_race_inputs`
  ที่แมปไปยัง `run_full_race`), `GET /api/studies` และ `GET /api/studies/{id}`,
  `tests/test_workbench_studies.py` (15 test)
- ผู้ทำ: Claude (งานออกแบบเป็นหลักและเล็ก ไม่ได้ใช้ Codex)
- Gate: 1 PASS, 2 PASS (`Ran 1189 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด (`test_health` และ
  `test_study_schema` ผ่าน, `failures=19` เพิ่มจาก 16 เพราะ test ผ่าน `/api/studies` ไปได้แล้วและนับ failure
  รายตัวย่อย (subtest)), 4 และ 5 ยังไม่ถึง
- การตัดสินใจ: สนามของ `full_race` ตรึงไว้ที่ `monaco_2026` เพราะพารามิเตอร์ต้องเป็นตัวเลข; สคีมาของ
  `digital_race` และ `corridor_lap` มีแล้วแต่ยังไม่แมปไปยังโมเดล Work 304 อาจปรับได้; `full_race` ค่า default
  ใช้เวลาประมาณ 0.16 s (เวลาจำลอง 3371.3 s)
- ปัญหา: verify ทั้งชุดใช้เวลาประมาณ 13 นาที (Gate 2 744 s) ให้รันเบื้องหลังและใช้เครื่องมือ Grep อ่านผล
  เพราะการ pipe คำสั่ง shell เข้า grep ต้องขออนุมัติ
- บั๊ก: ไม่มีเปิดหรือปิด
- ถัดไป: Work 304 run manager สำหรับ `full_race` (thread pool, สถานะ, เก็บถาวรใน `data_dir`, `result_sha256`,
  telemetry ลดเหลือ ≤ 5000 จุด, ข้อผิดพลาดของโมเดล → `invalid`/`failed` พร้อม `error`, `POST/GET /api/runs`,
  422 จาก `ParameterValidationError`) งานนี้มีขอบเขตชัดเจน เหมาะให้ Codex ทำ

### Work 304: run manager สำหรับ `full_race`, Completed

- ทำแล้ว: `workbench/executors.py` (`run_full_race_study`, `StudyResult`,
  `ModelInputError`, `EXECUTORS`), `workbench/runs.py` (`RunManager`, thread
  pool, บันทึกแบบ atomic ใต้ `data_dir/runs/`, โหลดกลับ, `result_sha256`,
  telemetry ≤ 5000 จุด), `POST/GET /api/runs`, `GET /api/runs/{id}`,
  `GET /api/runs/{id}/telemetry`, `tests/test_workbench_runs.py` (16 test)
- ผู้ทำ: Claude (ออกแบบเรคอร์ดการรัน การแมปสถานะ และ hash; ไม่ได้ใช้ Codex)
- Gate: 1 PASS, 2 PASS (`Ran 1205 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด
  (`failures=12` ลดจาก 19; การตรวจสอบอินพุต, persistence, determinism และ
  subtest การรันและ telemetry ของ `full_race` ผ่านแล้ว) Gate 4 และ 5 ยังไม่ถึง
- การตัดสินใจ: outcome ของโมเดล `finished`/`depleted`/`failed`/`timeout` ให้สถานะ
  `completed` พร้อม `outcome` นั้น; โมเดล `invalid` → สถานะ `invalid`;
  exception อื่น → `failed` `race_time_s` เป็น `null` เว้นแต่จบการแข่ง study ที่ยัง
  ไม่แมปจบเป็น `failed` พร้อม "no model mapping yet"
- ปัญหา: `echo "exit=$?"` ต่อท้ายคำสั่งต้องขออนุมัติ ให้ redirect ผล verify ไปที่
  `artifacts/verify<NNN>.txt` แล้วอ่านด้วยเครื่องมือ Grep
- บั๊ก: ไม่มีเปิดหรือปิด
- ถัดไป: Work 305 executor ของ `digital_race` และ `corridor_lap` (เพิ่มใน
  `EXECUTORS` ใน `executors.py`), `/api/circuits`, `/api/corridors` พร้อม polyline
  (≥ 50 จุด, วงปิดห่างไม่เกิน 0.5 m) telemetry ของ `corridor_lap` ต้องมี `x_m` และ `y_m`
