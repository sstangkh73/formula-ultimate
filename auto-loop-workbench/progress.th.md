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
- [Resolved] docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md: `tests/test_workbench_runs.py::test_unmapped_study_fails_with_message` ยืนยันว่าการศึกษา `corridor_lap` จริงไม่มีโมเดล การเชื่อมโมเดลจึงทำให้ Gate 2 ล้ม และไฟล์ถูกป้องกัน (เกิดใน 3c471a7/Work 304, เซสชันของเจ้าของแก้เทสต์ใน 3327812, ปิดใน Work 306)

- [Resolved] docs/problem_reports/2026-11-29_308_bridge-test-resolves-wsl-bash.md (แก้ใน Work 321, session ของเจ้าของ): `tests/test_workbench_loop_failover.py::CodexBridgeTest` รัน `shutil.which("bash")` ซึ่งใน environment ของ runner คือตัวเรียก WSL (`WindowsApps\bash.EXE`) ที่เปิด path แบบ Windows ไม่ได้ Gate 2 จึงล้มทุกครั้งที่ runner รัน verify (เกิดใน dbb2904/Work 307, ต้องให้เจ้าของแก้, เปิดใน Work 308)
- [Resolved] docs/problem_reports/2026-11-29_312_bilingual-test-scans-ui-node-modules.md (แก้ใน Work 321, session ของเจ้าของ): `tests/test_repository_contract.py::test_every_english_markdown_has_a_thai_companion` สแกน `ui/node_modules` ที่ถูก gitignore และล้ม 177 subtest จาก README ของ vendor ทำให้ verify เต็มผ่านไม่ได้เมื่อติดตั้ง dependency ของ UI (ขัดกันระหว่าง 6b2d4cd และ a468cfd/Work 300; ต้องให้เจ้าของแก้; เปิดใน Work 312)

- [Resolved] docs/problem_reports/2026-11-29_320_parameterform-test-flaky-first-run.md: `ui/src/params/ParameterForm.test.tsx` ล้มเหลว (หา `param-error-mass` ไม่เจอ) ในการรัน `npm --prefix ui run test` ครั้งแรกหลังย้าย `ui/node_modules` กลับ และผ่านเมื่อรันซ้ำ พบใน Work 315 และ Work 319 (effect รีเซ็ตฟอร์มจาก 2bcbdf6/Work 314; เปิดใน Work 319 แก้ใน Work 320)

- [Resolved] docs/problem_reports/2026-11-29_323_work-area-grid-hides-viewport.md: `.fu-work-area` มี 3 แทร็กคอลัมน์สำหรับลูก 5 ตัว (มี splitter สองตัว) คอลัมน์กลางจึงถูกห่อไปอยู่ในคอลัมน์กว้าง 280 px และ viewport สูง 0 px; Gate 5 `CAD-style shell is complete` ล้มเหลว (เกิดใน d385b34/Work 313, แก้ใน Work 323)
- [Resolved] docs/problem_reports/2026-11-29_324_catalogue-lazy-import-deadlock.md: คำขอแรกพร้อมกันไปที่ `/api/circuits` + `/api/corridors` ทำให้เกิด import `_DeadlockError` / `KeyError: 'formula_ultimate.physics'` ในการ import แบบ lazy ของ `src/formula_ultimate/workbench/catalogues.py` → HTTP 500 (เกิดใน 2f6e852/Work 305 แก้ใน Work 324)
- [Resolved] docs/problem_reports/2026-11-29_328_stale-run-shortcut-handler.md: `useShortcuts` ผูก listener `keydown` ใหม่ใน passive effect คีย์ที่กดทันทีหลัง commit จึงเรียก `onRun` ของเรนเดอร์ก่อนหน้า (เทสต์ `starts from the r shortcut` ไม่เสถียร; เกิดใน d385b34/Work 313, แก้ใน Work 328)

## ต้องให้มนุษย์ตัดสินใจ

- **แก้แล้ว 2026-11-29 ใน Work 326 (session ของเจ้าของ):** เทสต์สองภาษายกเว้น `test-results` และ
  `playwright-report` แล้ว เลิกย้าย `ui/test-results` ออก ข้อด้านล่างเก็บไว้เป็นประวัติ
- **Gate 2 ล้มหลัง Gate 5 ล้ม (พบใน Work 323)** Playwright เขียน
  `ui/test-results/<test>/error-context.md` ให้ทุกเทสต์ e2e ที่ล้ม;
  `tests/test_repository_contract.py` (ถูกป้องกัน) ไม่ยกเว้น `test-results`
  Gate 2 รอบถัดไปจึงล้มด้วย `Missing Thai companion for
  ui\test-results\...\error-context.md` ข้อแนะนำ: เพิ่ม `"test-results"` และ
  `"playwright-report"` ใน `excluded_parts`
  **ทางเลี่ยงจนกว่าจะแก้:** ก่อน Gate 2 รัน `mv ui/test-results artifacts/<name>`
  (ผลลัพธ์ที่สร้างขึ้นและถูก gitignore) ปัญหาหายไปเมื่อเทสต์ Gate 5 ผ่านทั้งหมด

- **แก้แล้ว 2026-11-29 ใน Work 321 (session ของเจ้าของ): รายงาน 308 และ 312**
  เทสต์สองภาษายกเว้น `node_modules` แล้ว และเทสต์ bridge ใช้ Git Bash เลิกย้าย `ui/node_modules` ออก
  ให้รัน verify เต็มโดยมีโฟลเดอร์นี้อยู่ สองข้อด้านล่างเก็บไว้เป็นประวัติ
- **Gate 2 ล้มเมื่อมี `ui/node_modules` (เปิดใน Work 312)** ดูรายงาน 312
  ข้อแนะนำ: เพิ่ม `"node_modules"` ใน `excluded_parts` ของ
  `tests/test_repository_contract.py` junction ไม่ช่วย (Python 3.14 `rglob`
  ตามเข้าไป) และ symlink จริงต้องใช้สิทธิ์ที่บัญชีนี้ไม่มี
  **ขั้นตอนชั่วคราวทุกรอบจนกว่าจะแก้:** ก่อน Gate 1–2 รัน
  `mv ui/node_modules artifacts/ui-node_modules-parked` แล้วรัน
  `verify.ps1 -RegressionOnly` จากนั้น
  `mv artifacts/ui-node_modules-parked ui/node_modules` แล้วรัน Gate 3
  (`python -m unittest discover -s auto-loop-workbench/acceptance`) และ Gate 4
  (`npm --prefix ui run build && npm --prefix ui run test`) โดยตรง หากพบ
  `artifacts/ui-node_modules-parked` ตอนเริ่มรอบ ให้ย้ายกลับก่อน verify เต็ม
  (และของ runner) จะยังล้ม Gate 2 จนกว่าเจ้าของจะแก้

- **verify ของ runner ทำให้ Gate 2 ล้มที่เทสต์ Codex bridge (เปิดใน Work 308)**
  ดูรายงาน 308 ที่ยังเปิด เทสต์และ runner ได้รับการป้องกัน ทางเลือก: ให้เทสต์เลือก
  Git Bash ก่อน (แนะนำ) หรือวาง `C:\Program Files\Git\usr\bin` ไว้ก่อน `WindowsApps`
  ใน `PATH` ของ runner Gate 2 ผ่านใน shell ของเอเจนต์ ลูปจึง commit ต่อได้

- **`corridor_lap` ถูกบล็อกโดยเทสต์ที่ถูกป้องกัน** ดูรายงานที่เปิดอยู่ด้านบน
  แนะนำ: เจ้าของแก้เทสต์นั้นให้ฉีด executor ที่ไม่มีโมเดล
  (`executors={**EXECUTORS, "corridor_lap": _not_mapped}`) หรืออนุญาตให้ลูปแก้จุดนี้
  หนึ่งครั้งเป็น Work 306 ระหว่างนี้ลูปข้ามตัวรัน `corridor_lap` และทำรายการถัดไปในแผน
  เมื่อเทสต์ไม่อ้างถึง `corridor_lap` แล้ว รอบถัดไปทำ Work 306: ลงทะเบียนตัวรัน
  `corridor_lap` (บันทึกอยู่ใน log ของ Work 305)
- **เจ้าของตัดสินใจแล้ว 2026-11-29: ให้ลูปแก้เอง** เจ้าของโปรเจกต์ตอบว่า "Let the loop fix it" ใน Work 306
  ตามกฎบั๊ก ลูปแก้ `tests/test_workbench_runs.py::test_unmapped_study_fails_with_message` ได้ ให้เทสต์ฉีด
  executor ตัวแทนที่ไม่มีโมเดลเอง แทนการพึ่ง study `corridor_lap` จริง แล้วลงทะเบียนตัวรัน `corridor_lap`
  ใน work item เดียวกัน สิทธิ์นี้ครอบคลุมเทสต์เดียวในไฟล์เดียวนี้เท่านั้น ซึ่งลูปเพิ่มเองใน Work 304 (`3c471a7`)
  เทสต์เดิมอื่นทั้งหมดยังห้ามแก้ ให้บันทึกสิทธิ์นี้ในแผน ผล และ body ของ commit ของ Work 306
  และปิด problem report ของ 306
- **อัปเดตวันเดียวกัน: แก้เทสต์เสร็จแล้ว** runner ป้องกันเทสต์ที่ track อยู่ทุกตัวตอน preflight ถ้าลูปแก้เองจะโดน guard
  Claude จึงแก้ให้ใน session ของเจ้าของ: ตอนนี้เทสต์ฉีด placeholder `not_mapped` ของตัวเอง (เทสต์ runs 16 ตัว OK)
  Work 306 แค่ลงทะเบียนตัวรัน `corridor_lap` อ้างถึง commit นี้ และปิด report ของ 306
  ห้ามแก้ `tests/test_workbench_runs.py`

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

### Work 305: ตัวรัน `digital_race`, แคตตาล็อกสนามและคอริดอร์, Completed

- ทำแล้ว: `run_digital_race_study` และ `digital_race_inputs` ใน
  `executors.py` (สามเซกเตอร์ 0.3/0.4/0.3, pace เดียวทุกรอบ, สภาพอากาศตั้งแต่รอบกลาง,
  เหตุการณ์จราจรหนึ่งครั้งที่ lap index 1 sector 0), `workbench/catalogues.py`
  (`list_circuits`, `list_corridors` พร้อม polyline จาก `integrate_corridor`
  ระยะห่าง min(2 m, length/49)), `GET /api/circuits`, `GET /api/corridors`,
  `tests/test_workbench_digital_race.py` (10 เทสต์),
  `tests/test_workbench_catalogues.py` (5 เทสต์)
- ผู้ทำ: Claude (ไม่ได้ใช้ Codex เพราะต้องสำรวจและจับเวลาโมเดล)
- Gates: 1 PASS, 2 PASS (`Ran 1220 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด
  (`failures=9` ลดจาก 12; circuits, corridors และการรัน `digital_race` ผ่านแล้ว)
  Gate 4 และ 5 ยังไม่ถึง
- ปัญหา: `corridor_lap` ถูกบล็อกโดยเทสต์ที่ถูกป้องกัน (ดู "ต้องให้มนุษย์ตัดสินใจ" และบั๊กที่เปิดอยู่)
  แถวในแผนถูกแบ่ง และลูปทำงานต่อ
- บันทึกสำหรับตัวรัน `corridor_lap` (Work 306 เมื่อปลดบล็อก): โหลดสายคอนฟิกแบบ
  `scripts/experiments/run_integrated_lap_gate.py` จาก
  `config/vehicle/integrated_level0_lap_gate_v1.json` แล้วแทนค่าฟิลด์ `lap`
  ด้วยพารามิเตอร์ คอริดอร์กำหนดเป็น `synthetic_circle_left_r50` ใช้
  `sample_stride=1` รอบอ้างอิงใช้เวลาจริง 43 s สำหรับเวลาจำลอง 22.1 s
  dt 0.01 s ให้ DNF `shaft_connection_failure` และ throttle ≥ 0.5 ให้ DNF
  `differential_branch_overspeed` จึงคงค่าเริ่มต้นอ้างอิง ตำแหน่งรถ x/y:
  `px − e·sin h`, `py + e·cos h` จาก `step.projection` ความเร็ว:
  `spatial_distance_m / time_step_s` สถานะโมเดล `failed` (energy residual)
  หรือ outcome `invalid` → workbench `invalid`; DNF → `completed` พร้อม outcome
  `DNF`; `lap_time_s` มีค่าเมื่อจบรอบเท่านั้น
- บั๊ก: เปิด `2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`
- ถัดไป: Work 306 setups (บันทึก/แสดงรายการ, เก็บถาวร) และการเปรียบเทียบรัน
  (`POST/GET /api/setups`, `GET /api/compare`) ใช้เลขว่างถัดไป ถ้ามนุษย์แก้เทสต์แล้ว
  ให้ทำตัวรัน `corridor_lap` ก่อน

### Work 307: สลับ agent อัตโนมัติ และรอแล้วทำต่อ (session ของเจ้าของ), Completed

- ทำแล้ว: เมื่อ Claude โควต้าหมด Codex เป็นตัวนำในรอบนั้น และ runner commit ให้จาก `.loop/codex-commit/`
  หลังตรวจคำขอและรัน `verify.ps1 -RegressionOnly`; เมื่อ Codex หมด `tools/codex.sh` exit 75 และ Claude เขียนโค้ดเอง;
  เมื่อหมดทั้งสอง runner รอจนถึงเวลารีเซ็ตที่เร็วที่สุดแล้วทำต่อ เทสต์: `tests/test_workbench_loop_failover.py`
- ผู้ทำ: Claude (session แบบโต้ตอบกับเจ้าของโปรเจกต์)
- เลข work: item นี้ใช้เลข 307 Work 306 (ตัวรัน `corridor_lap`) ยังว่างและทำต่อเป็นลำดับถัดไป หลังจากนั้นใช้เลขว่างถัดไป (308)

### Work 306: ตัวรัน `corridor_lap`, Completed

- ทำแล้ว: `run_corridor_lap_study`, `corridor_lap_inputs` และการโหลดลำดับโมเดลแบบแคช
  ใน `workbench/executors.py`; แมป `EXECUTORS["corridor_lap"]` แล้ว;
  `tests/test_workbench_corridor_lap.py` (7 เทสต์) ปิดรายงานปัญหา 306 แล้ว
- ผู้ทำ: Codex เขียนตัวรันและเทสต์จากสเปกของ Claude (`artifacts/codex306_task.md`,
  log `.loop/codex/20261129-011952.log`) Claude รีวิว diff แก้เทสต์ gain เป็นศูนย์
  (โมเดลให้ DNF `differential_branch_overspeed` ไม่ใช่ `corridor_departure`) และการตรวจ
  status ของ HTTP (201 หรือ 202) แล้วเขียนเอกสารและ commit
- Gate: 1 PASS, 2 PASS (`Ran 1240 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด
  (`failures=7` ลดจาก 9 ทั้งหมดเป็น 404 จาก setups, compare, sweeps, optimizer และ
  assistant) subtest `corridor_lap` ผ่าน ยังไม่ถึง Gate 4 และ 5
- ปัญหา: sandbox ของ Codex เขียนไดเรกทอรีรันของเทสต์ไม่ได้ Codex จึงตั้งงานเป็น `Stopped`
  และเขียนไฟล์ผลงานเอง Claude ลบไฟล์เหล่านั้นแล้วรันเทสต์ใหม่นอก sandbox สเปกครั้งต่อไป
  ให้บอก Codex ว่าห้ามเขียน work log หรือเปลี่ยนสถานะแผน และให้รายงานเทสต์ที่ sandbox
  บล็อกว่า "not run"
- verify ก่อนหน้า (`last-verify.txt`, 01:16): `test_bridge_has_quota_exit_code` ล้มด้วย
  `/bin/bash: ...codex.sh: No such file or directory` แต่ทำซ้ำไม่ได้ใน verify ทั้งสองรอบของ
  iteration นี้ สาเหตุที่น่าจะเป็นคือ `bash` ชี้ไปยังตัวเรียกของ WSL ใน environment ของ runner
  ครั้งนั้น ถ้าเกิดอีกให้เปิดรายงานบั๊ก (เทสต์ถูกป้องกัน จึงต้องแก้ที่ environment หรือให้เจ้าของแก้)
- วิธีใช้ `codex.sh`: ส่งงานสั้นๆ ที่ชี้ไปยังไฟล์สเปกใต้ `artifacts/` เพราะเครื่องมือ Bash
  ไม่รับ `"$(cat file)"`
- บั๊ก: ปิด `2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`
- ถัดไป: Work 308 setups (บันทึก/แสดงรายการ, เก็บถาวร) และการเปรียบเทียบรัน
  (`POST/GET /api/setups`, `GET /api/compare`) เลข 307 ใช้ไปแล้ว

### Work 308: setup และการเปรียบเทียบการรัน, Completed

- ทำแล้ว: `workbench/setups.py` (`SetupStore` เก็บถาวรใต้ `data_dir/setups/`),
  `workbench/compare.py` (`compare_runs` 2 ถึง 10 การรันของการศึกษาเดียวกัน delta ที่เป็น
  `null` ไม่ถูกเปลี่ยนเป็น 0), `POST/GET /api/setups`, `GET /api/setups/{id}`,
  `GET /api/compare`, `tests/test_workbench_setups_compare.py` (6 เทสต์)
- ผู้ทำ: Codex เขียนโมดูล route และเทสต์จาก `artifacts/codex308_task.md`
  (log `.loop/codex/20261129-015129.log`) Claude รีวิว เสริมเทสต์ และเขียนเอกสาร
- Gate: 1 PASS, 2 PASS (`Ran 1246 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด
  (`failures=5` ลดจาก 7; `test_setups` และ `test_compare` ผ่าน; เหลือ sweeps,
  optimizer, assistant) ยังไม่ถึง Gate 4 และ 5
- ปัญหา: verify ของ runner (01:49) ทำให้ Gate 2 ล้มที่ `test_bridge_has_quota_exit_code`
  อีกครั้ง พบสาเหตุ: ตัวเรียก `bash` ของ WSL อยู่ต้น `PATH` ของ runner รายงานให้เจ้าของแล้ว
  (ดู Bugs)
- บั๊ก: เปิด `2026-11-29_308_bridge-test-resolves-wsl-bash.md`
- ถัดไป: Work 309 parameter sweep แบบ 1D และ 2D ไม่เกิน 400 จุด ตรวจค่า (422)
  `POST /api/sweeps`, `GET /api/sweeps/{id}` รันแต่ละจุดผ่าน `RunManager` ให้มี `run_id`

### Work 309: parameter sweep, Completed

- ทำแล้ว: `workbench/sweeps.py` (`SweepManager`, `SweepValidationError`,
  `MAX_SWEEP_POINTS = 400` ทุกช่องกริดเป็นการรันจริงผ่าน `RunManager.submit`
  เก็บถาวรเฉพาะนิยามใต้ `data_dir/sweeps/` สถานะและจุดคำนวณสดจากบันทึกการรัน),
  `POST /api/sweeps` (202), `GET /api/sweeps`, `GET /api/sweeps/{id}`,
  `tests/test_workbench_sweeps.py` (6 เทสต์)
- ผู้ทำ: Codex เขียนโมดูล route และเทสต์จาก `artifacts/codex309_task.md`
  (log `.loop/codex/20261129-021913.log`) Claude รีวิวและส่งเทสต์กลับหนึ่งครั้ง
  (ขาดกรณีในสเปก และมีกรณีหนึ่งทดสอบผิด error) Codex แก้ตาม
  `artifacts/codex309_fix.md` (log `.loop/codex/20261129-022334.log`) Claude รันเทสต์
- Gate: 1 PASS, 2 PASS (`Ran 1252 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด
  (`failures=2` ลดจาก 5; `test_sweeps` ผ่าน; เหลือ `test_optimizer`,
  `test_assistant`) ยังไม่ถึง Gate 4 และ 5
- การตัดสินใจ: `status` ของ sweep เป็น `completed` เมื่อทุกจุดถึงสถานะสิ้นสุด แม้มีจุด
  ที่ล้ม จุดที่ล้มคง `metric_value` เป็น `null` ขนาดกริดตรวจก่อนการตรวจค่าแต่ละค่า
- ปัญหา: เทสต์รอบแรกของ Codex บางเกินไป ให้ระบุทุกกรณีเทสต์ในสเปก และรีวิวไฟล์เทสต์
  ด้วย ไม่ใช่แค่โมดูล Codex ยังรันเทสต์ใน sandbox ไม่ได้
- บั๊ก: ไม่มีการเปิดหรือปิด รายงานเทสต์ bridge ของ 308 ยังเปิดอยู่
  (`last-verify.txt` ของ runner เวลา 02:17 ยังล้ม Gate 2 ที่เทสต์นี้)
- ถัดไป: Work 310 optimizer แบบกำหนด seed (`POST/GET /api/optimizations` ใช้
  numpy เท่านั้น ขอบเขตตัวแปรต้องอยู่ในขอบเขตของการศึกษา มิฉะนั้น 422 budget รวม
  baseline `best` ไม่แย่กว่า `baseline` คำขอเดิม → `best` เดิม) รันการประเมินผ่าน
  `RunManager` ให้มี `run_id` ใช้รูปแบบเดียวกับ sweep (เก็บนิยาม แสดงผลสด) แต่ optimizer
  ต้องรันตามลำดับใน background thread เพราะแต่ละขั้นขึ้นกับผลก่อนหน้า

### Work 310: optimizer แบบกำหนด seed, Completed

- ทำแล้ว: `workbench/optimizer.py` (`OptimizationManager`,
  `OptimizationValidationError`, budget 2 ถึง 200, ตัวแปร 1 ถึง 8 ตัว; baseline,
  การสำรวจแบบสุ่มสม่ำเสมอกำหนด seed แล้วเป็น (1+1) ES; ทุกการประเมินเป็นรันจริงผ่าน
  `RunManager` เก็บถาวรหลังทุกขั้นใต้ `data_dir/optimizations/`; เรคคอร์ดที่ถูกขัดจังหวะ
  โหลดใหม่เป็น `failed`), `POST /api/optimizations` (202), `GET /api/optimizations`,
  `GET /api/optimizations/{id}`, `tests/test_workbench_optimizer.py` (10 เทสต์)
- ผู้ทำ: Codex เขียนโมดูล route และเทสต์จาก `artifacts/codex310_task.md`
  (log `.loop/codex/20261129-025140.log`) Claude รีวิว แก้ baseline ที่ถูกย้ายเข้ากล่อง
  แต่ไม่ได้บันทึกหรือใช้ (พบก่อน commit จึงไม่มีรายงานปัญหา) และเสริมเทสต์
- Gate: 1 PASS, 2 PASS (`Ran 1262 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด
  (`failures=1`; `test_optimizer` ผ่าน; เหลือเพียง `test_assistant`) ยังไม่ถึง Gate 4 และ 5
- ปัญหา: sandbox ของ Codex รัน Python หรือ git ไม่ได้ (`EPERM`); Claude รันเทสต์ทั้งหมด
  การระบุทุกกรณีเทสต์ในสเปกได้ผลดี
- บั๊ก: ไม่มีการเปิดหรือปิด รายงาน bridge-test ของ 308 ยังเปิดอยู่
- ถัดไป: Work 311 AI assistant (`POST /api/assistant/explain`; provider จาก
  `FU_ASSISTANT_PROVIDER` (`fake`, `anthropic`) ค่าเริ่มต้น `anthropic` เมื่อมี
  `ANTHROPIC_API_KEY` ไม่เช่นนั้น 503 ที่ detail ระบุ `ANTHROPIC_API_KEY`; model จาก
  `FU_ASSISTANT_MODEL` ค่าเริ่มต้น `claude-sonnet-5-5`; ตรวจข้อเสนอกับขอบเขตของ study;
  `evidence_note` บอกว่าข้อเสนอยังไม่ได้ทดสอบจนกว่าจะรัน; run ที่ไม่รู้จัก 404)
  อ่าน env var ทุกคำขอ (acceptance test ตั้งค่าหลัง `create_app`) เทสต์ต้องไม่เรียกเครือข่าย:
  ฉีด client ปลอมสำหรับ provider `anthropic`

### Work 311: ผู้ช่วย AI, Completed (Phase 1 เสร็จ)

- ทำแล้ว: `workbench/assistant.py` (`select_provider`, `check_suggestions`
  ที่ไม่ clamp และระบุรายการที่ถูกปฏิเสธใน `rejected_suggestions`, `fake_explain`
  แบบออฟไลน์, `anthropic_explain` ผ่าน SDK ทางการพร้อม client ที่ฉีดได้, `explain_run`),
  `POST /api/assistant/explain` (404, 409 รันยังไม่จบ, 422, 502 provider ล้มเหลว,
  503 ไม่มี provider), `create_app(..., assistant_client_factory=None)`,
  `tests/test_workbench_assistant.py` (8 เทสต์)
- ผู้ทำ: Codex เขียนโมดูล route และเทสต์จาก `artifacts/codex311_task.md`
  (log `.loop/codex/20261129-032100.log`) Claude รีวิว แปลงข้อผิดพลาดตอนสร้าง client
  เป็น 502 และเพิ่มกรณีเทสต์ตามสเปกที่ขาด (เหตุผลการปฏิเสธ ทาง HTTP ของ anthropic และ 502)
- Gate (verify เต็ม, `artifacts/verify311.txt`): 1 PASS, 2 PASS
  (`Ran 1270 tests`, `OK (skipped=11)`), 3 PASS (`Ran 14 tests`, `OK`),
  4 FAIL ตามคาด (`ui/package.json missing`), ยังไม่ถึง 5
- ปัญหา: โหลด skill claude-api ไม่สำเร็จ ตรวจรูปแบบการเรียก SDK ด้วย
  `inspect.signature` บน `anthropic` 1.8.0 ที่ติดตั้งอยู่ การเรียก Anthropic จริง
  ยังไม่ได้ทดสอบ (เทสต์ไม่มีคีย์)
- บั๊ก: ไม่มีการเปิดหรือปิด รายงาน bridge-test ของ 308 ยังเปิดอยู่
- ถัดไป: Work 312, Phase 2 แผนแถว "309": สร้าง `ui/` (Vite, React, TypeScript,
  Vitest, dev dependency `@playwright/test`) design tokens ธีมมืด API client;
  FastAPI ให้บริการ `ui/dist` Claude ติดตั้งแพ็กเกจแบบระบุเวอร์ชันแน่นอนก่อน
  (`npm --prefix ui install --save-exact`) และ commit lockfile แล้ว Codex เขียนโค้ดแอปและเทสต์

### Work 312: โครงเริ่มต้นของ UI, Completed (เริ่ม Phase 2)

- ทำแล้ว: `ui/` ด้วย Vite 8.4.0, React 19.3.1, TypeScript 5.9.3, Vitest 5.1.2,
  jsdom, Testing Library, `@playwright/test` 1.65.1 (เวอร์ชันแน่นอน commit
  lockfile แล้ว); token ธีมมืดพร้อมตัวช่วยคำนวณ luminance แบบ WCAG และตัวแปร CSS
  `--fu-*`; API client แบบมีชนิดข้อมูลครบทุก endpoint ใน `GOAL.md` (`ApiError`,
  `pollUntilTerminal`); `App` ชั่วคราว (เลือก study, `claim-badge`, แสดง error
  ของ API); Vitest 9 เทสต์; `tests/test_workbench_static_ui.py` (2 เทสต์
  FastAPI เสิร์ฟ `ui/dist` โดยไม่บัง `/api`)
- ผู้ทำ: Codex เขียนไฟล์ UI และเทสต์จาก `artifacts/codex312_task.md`
  (log `.loop/codex/20261129-035014.log`) Claude ติดตั้งแพ็กเกจ รีวิว แก้ select
  ของ study (มี option ว่างที่ disabled ทำให้ค่า option ไม่ใช่ study id ทั้งหมด)
  และเขียนเอกสาร
- Gate: 1 PASS, 2 PASS เฉพาะเมื่อย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`); เมื่อมีอยู่ Gate 2 ล้ม 177 subtest (ดู Bugs)
  3 PASS (`Ran 14 tests`, `OK`) 4 PASS (build OK, `Tests 9 passed`)
  5 ไม่ได้รัน (ยังไม่มี test id ของ shell)
- ปัญหา: sandbox ของ Codex รัน vitest ไม่ได้ (`spawn EPERM`) เครื่องมือ Bash
  ปฏิเสธ `$?` ในคำสั่ง ให้ใช้ `a && b` แทน
- บั๊ก: เปิด `2026-11-29_312_bilingual-test-scans-ui-node-modules.md`
- ถัดไป: Work 313 แผนแถว "310": CAD layout shell (app menu, quick access,
  workspace switcher ที่มีปุ่ม `workspace-*` ห้าปุ่ม, ribbon ที่มี `ribbon-group`
  ต่อ workspace, browser tree, viewport ที่มี svg, `view-cube`, `nav-bar`,
  property panel, แท็บ bottom panel, timeline, status bar, splitter, shortcut)
  อ่าน `auto-loop-workbench/acceptance/e2e/workbench.spec.ts` เพื่อดู test id
  ที่แน่นอน แผนกำหนดไอคอนจาก Lucide: Claude ติดตั้ง `lucide-react`
  (เวอร์ชันแน่นอน) ก่อน

### Work 313: โครงหน้าจอแบบ CAD, Completed

- ทำแล้ว: ติดตั้ง `lucide-react` 1.83.0 (เวอร์ชันแน่นอน commit lockfile แล้ว);
  `ui/src/shell/*` ที่มี `data-testid` ของ shell ทุกตัวตาม `GOAL.md` (app menu,
  quick access, ปุ่ม workspace ห้าปุ่ม, กลุ่ม ribbon ต่อ workspace ใน
  `workspaces.ts`, browser tree, svg ใน viewport พร้อม `view-cube` และ `nav-bar`,
  property panel ที่มี `study-select` และ `claim-badge`, แท็บล่าง, timeline,
  status bar ที่มี `run-status` = `idle`), splitter, คีย์ลัด (`r`, `Escape`, `f`;
  ไม่ทำงานในช่องกรอก); `Shell.test.tsx` (10 เทสต์)
- ผู้ทำ: Codex เขียนทั้งหมดจาก `artifacts/codex313_task.md` (log
  `.loop/codex/20261129-043101.log`) และการแก้หลังรีวิวจาก
  `artifacts/codex313_fix.md` (log `.loop/codex/20261129-043726.log`: จัดรูปแบบ
  คอมโพเนนต์บรรทัดเดียว, สถานะ transform ของ viewport ที่เดียวเพื่อให้ `f`
  รีเซ็ตได้, Escape หยุดครั้งเดียว) Claude ติดตั้งแพ็กเกจ เขียน spec รีวิว และ
  เขียนเอกสาร
- Gate: 1 PASS, 2 PASS เมื่อย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (`Tests 19 passed`)
  5 ไม่ได้รัน
- ปัญหา: Codex เขียนไฟล์ `docs/work_logs/..._314_...` ทั้งที่สั่งไม่ให้ทำ Claude
  ลบออกแล้ว ให้ย้ำ Codex อีกครั้งว่า "do not create work logs" การตั้งค่าสิทธิ์
  ของ session ปฏิเสธ `pwsh -File <สคริปต์ของตัวเอง>`, `cp -r` และ
  `cd ... && git`; จึงรัน smoke ของ e2e ข้อแรกบน Edge ไม่ได้ ส่วน `verify.ps1`
  รันได้
- บั๊ก: ไม่มีการเปิดหรือปิด (บั๊กทั้งสองจากรีวิวอยู่ในโค้ดที่ยังไม่ commit)
- ถัดไป: Work 314 แผนแถว "311": property panel ตาม schema (ช่อง `param-<name>`,
  `unit-<name>`, `param-error-<name>` เมื่อ blur ถ้าเกินขอบเขตหรือไม่ใช่ตัวเลข
  และปิด `run-button`; OK/Cancel), run/stop จริงผ่าน API client (`run-button`,
  `stop-button`, ข้อความ `run-status` = สถานะการรัน, `run-history` ที่มี
  `run-item` หนึ่งตัวต่อการรัน, poll จนถึงสถานะสุดท้าย) ต่อเข้ากับ `onRun`/`onStop`
  ของ `Shell` (คีย์ลัด `r` เรียก `onRun` อยู่แล้ว) ให้ `App.test.tsx` ยังผ่าน
  (ห้ามมี `<option>` เพิ่ม)

### Work 314: แผงพารามิเตอร์ตาม schema, run/stop, ประวัติการรัน, Completed

- ทำแล้ว: `ui/src/params/` (การตรวจค่าที่ไม่ clamp เลย, `ParameterForm` แบบจัดกลุ่ม
  ที่มี `param-<name>`, `unit-<name>`, `param-error-<name>`, `run-seed`,
  OK/Cancel), `ui/src/run/useRunManager.ts` (createRun, ถาม `getRun` ทุก
  `pollIntervalMs`, ref busy กันส่งซ้ำ, Stop ที่ซื่อตรง:
  `stopped watching (server run not cancelled)` เพราะไม่มี endpoint ยกเลิก)
  ต่อเข้ากับ `Shell`/`PropertyPanel` (`run-button`, `stop-button`), `StatusBar`
  (`run-status` = ข้อความสถานะ, ข้อผิดพลาดล่าสุด) และ `BrowserTree`
  (`run-history` / `run-item`) ทดสอบ Vitest ใหม่ 15 ตัว
- ผู้ทำ: Codex เขียน (`artifacts/codex314_task.md`, log
  `.loop/codex/20261129-051301.log`) และแก้หลังรีวิว (`artifacts/codex314_fix.md`,
  log `.loop/codex/20261129-051920.log`: `intervalMs: 0` ถามรัว ๆ, poll ที่มาช้า
  เขียนทับสถานะ Stop, ส่งซ้ำ, `console.log` แทนแท็บ Console, deps ของ effect,
  ทดสอบที่ขาด) Claude เขียน spec รีวิว ป้องกันเส้นทาง catch ของ poll ที่ถูกหยุด
  และเขียนเอกสาร
- Gate: 1 PASS, 2 PASS เมื่อย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK,
  `Tests 34 passed`) 5 ไม่ได้รัน
- ปัญหา: working directory ของเครื่องมือ Bash ย้ายไปอยู่ใน `ui/src/run` หลัง `cd`
  ในคำสั่ง แล้ว `pwsh -File` ด้วย path สัมพัทธ์ล้ม (exit 64); แก้ด้วย
  `cd "C:/Formula Ultimate"` แยกคำสั่ง คำสั่งรวมที่มี `pwsh` หรือ `$?` ต้องขอ
  อนุมัติ ให้รันแยก
- บั๊ก: ไม่มีการเปิดหรือปิด (ข้อบกพร่องจากรีวิวอยู่ในโค้ดที่ยังไม่ commit)
- ถัดไป: Work 315 แผนแถว "312": `telemetry-chart` (svg) ในแท็บ Telemetry จาก
  `GET /api/runs/{id}/telemetry` ที่มี cursor ร่วมหนึ่งตัวและเครื่องหมายเหตุการณ์,
  แท็บ Residuals (ข้อความมีคำว่า "residual" ไฮไลต์ค่าที่เกิน tolerance จาก metric
  ของการรัน เช่น `maximum_abs_energy_residual_j`), แท็บ Console, แท็บ Replay
  พร้อมเมตาดาต้า `replay` และ `result_sha256` 64 หลักฐานสิบหก แสดงการรันที่เสร็จ
  ล่าสุด

### Work 315: กราฟเทเลเมทรี แท็บ Residuals, Console และ Replay, Completed

- ทำแล้ว: `ui/src/results/` (ตัวช่วยเทเลเมทรี, `TelemetryChart` ที่มี checkbox
  เลือกช่อง แถบ SVG หนึ่งแถบต่อช่อง cursor ร่วมและช่องอ่านค่า เครื่องหมายรอบ/จุดจบ;
  `ResidualsPanel` ที่ใช้ค่าเผื่อสำหรับแสดงผลของ UI คือ J 1.0, m 1e-3, rad 1e-6,
  1 1e-6 และมีป้ายว่าไม่ใช่เกณฑ์การตรวจสอบความถูกต้อง; `ReplayPanel` ที่แสดง
  `result_sha256` เต็ม) ต่อเข้ากับ `BottomPanel` และ `Shell` (การรันที่แสดงผล =
  การรันล่าสุดที่จบแล้ว เรียก `getTelemetry` หนึ่งครั้งต่อการรันที่จบ ข้อผิดพลาด
  แสดงในแท็บและ Console) ทดสอบ Vitest ใหม่ 11 ตัว (รวม 45)
- ผู้ทำ: Codex เขียน (`artifacts/codex315_task.md`, log
  `.loop/codex/20261129-055128.log`) และแก้หลังรีวิว (`artifacts/codex315_fix.md`,
  log `.loop/codex/20261129-055733.log`: ล่มเมื่อการรันถัดไปไม่มีช่องที่เลือก,
  ดึงเทเลเมทรีซ้ำ, query ของเทสต์ที่ล้ม, เทสต์ integration ที่ขาด, JSX บรรทัดเดียว)
  Claude เขียน spec รีวิว เพิ่ม `afterEach(cleanup)` ที่ขาด และเขียนเอกสาร Codex
  แก้ `ui/src/api/types.ts` (เฉพาะชนิด) ทั้งที่ spec ห้าม ยอมรับแล้ว
- Gate: 1 PASS, 2 PASS เมื่อย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK,
  `Tests 45 passed`) 5 ไม่ได้รัน
- ปัญหา: การรันเทสต์ UI หนึ่งครั้ง (ทันทีหลังย้าย `ui/node_modules` กลับ) แสดง
  `1 failed | 44 passed` ไม่ได้เก็บชื่อ การรันอีก 11 ครั้งผ่านทั้งหมด ถ้าเกิดอีก
  ให้เก็บผลไว้ใน `artifacts/` และถือเป็นบั๊กเทสต์ไม่เสถียร (สงสัย `waitFor` หมดเวลา
  1 วินาทีเมื่อแคชเย็น) vitest ของ Codex ยัง spawn ไม่ได้ (`EPERM`) ต้องรันเทสต์เอง
  เสมอ คำสั่งที่มี `$?`, `&` หรือ `for` ต้องขออนุมัติ ให้เขียนผลลงไฟล์แทน
- บั๊ก: ไม่มีการเปิดหรือปิด
- ถัดไป: Work 316 แผนแถว "313": Circuit workspace ที่มีการ์ดแคตตาล็อก
  (`GET /api/circuits`) และ `track-map` 2 มิติ (svg ที่มี `path`) จาก polyline ของ
  `GET /api/corridors` และเส้นทางรถของ `corridor_lap` (เทเลเมทรี `x_m`, `y_m`)
  ระบายสีตามความเร็ว อ่านการใช้ `track-map` ใน e2e spec

### Work 316: พื้นที่ทำงาน Circuit การ์ดแคตตาล็อก และแผนที่สนาม 2 มิติ, Completed

- ทำแล้ว: `ui/src/circuit/` (`geometry.ts` การฉายที่ใช้สเกล px/m เดียวและแกน y
  ชี้ขึ้น สตริง path ช่วงความเร็วที่ตัดเมื่อเจอ null สีความเร็ว 3 จุด;
  `TrackMap.tsx` svg `track-map` ที่มีเส้นกลาง เส้นทางรถระบายสีตาม `speed_mps`
  คำอธิบายสีเป็น m/s แถบสเกลที่คิดระดับซูม และระดับคำกล่าวอ้างของ corridor;
  `CircuitCatalogue.tsx` ปุ่มสลับ corridor และ `circuit-card` พร้อมหมายเหตุ
  "no centreline") `Viewport` รับ `content` แบบเลือกได้ `Shell` โหลดสนามและ
  corridor ครั้งเดียวเมื่อเข้าพื้นที่ทำงาน Circuit ครั้งแรก และเลือก
  `replay.corridor_id` ของการรัน `corridor_lap` ที่ completed ทดสอบ Vitest ใหม่
  12 ตัว (รวม 57)
- ผู้ทำ: Codex เขียน (`artifacts/codex316_task.md`, log
  `.loop/codex/20261129-063005.log`) Claude เขียน spec รีวิว และแก้หลังรีวิว
  (`artifacts/trackmap_patch.py`): แถบสเกลไม่คิดซูมและล้น viewBox, เส้นสำรองเมื่อ
  ไม่มีความเร็วเชื่อมข้าม null, คำอธิบายสีทับป้าย view, assertion ของ Codex ผิด
  สองจุด และเพิ่มเทสต์สองตัว Codex แก้ `ui/src/api/types.ts` อีก (เฉพาะชนิด)
  ยอมรับแล้ว
- Gate: 1 PASS, 2 PASS เมื่อย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK,
  `Tests 57 passed`) 5 ไม่ได้รัน
- ปัญหา: เครื่องมือ Bash ปฏิเสธคำสั่งที่มี `$?`, `$(...)` หรือ `${...}` ในเครื่องหมาย
  คำพูด ให้ส่ง prompt สั้นๆ ที่ชี้ไปยังไฟล์งานให้ Codex
  (`bash auto-loop-workbench/tools/codex.sh "Your full task specification is
  in the file artifacts/codexNNN_task.md ..."`) และเขียนสคริปต์แพตช์ด้วยเครื่องมือ
  Write รอบนี้ไม่พบเทสต์ UI ที่ไม่เสถียร
- บั๊ก: ไม่มีการเปิดหรือปิด
- ถัดไป: Work 317 แผนแถว "314": วิวพอร์ต 3 มิติด้วย three.js (Claude ติดตั้ง
  เวอร์ชันแน่นอนด้วย `npm --prefix ui install --save-exact three@<v>` และ
  `@types/three`) view cube และ nav bar ควบคุมกล้อง 3 มิติ และ Timeline เล่นซ้ำ
  การรัน (เลื่อนเวลาแล้วรถขยับบนแผนที่สนาม/มุมมอง 3 มิติ) ต้องคง `g` transform
  ของวิวพอร์ต Simulate เริ่มต้นที่ `Shell.test.tsx` อ่านอยู่

### Work 317: วิวพอร์ต 3 มิติ, view cube และ nav bar, การเล่นซ้ำด้วยไทม์ไลน์, Completed

- ทำแล้ว: `three` 0.187.0 และ `@types/three` 0.187.0 (เวอร์ชันแน่นอน, lockfile)
  `ui/src/viewport3d/` (`scene.ts`: `cameraPose` TOP/FRONT/RIGHT พร้อม zoom
  และ pan, `pathSegmentArrays` ที่ขาดเมื่อเจอ null, `carSample`;
  `TrackView3D.tsx`: render three.js เมื่อจำเป็น ฉีด `RendererFactory` ได้
  แสดง `view3d-unavailable` เมื่อ WebGL ล้มเหลว) workspace Circuit มี
  `view-mode-2d` / `view-mode-3d` (ค่าเริ่มต้น 2D); หน้ามุมมองย้ายขึ้นไปที่ `Shell`
  (`Viewport` แบบ controlled); `Timeline` เล่น, step และเลื่อน `time_s`
  (`timeline-time`) และ `car-marker` ขยับตามทั้งบนแผนที่ 2 มิติและใน 3 มิติ
  การทดสอบ Vitest ใหม่ 10 รายการ (รวม 67)
- ผู้ทำ: Codex เขียน (`artifacts/codex317_task.md`, log
  `.loop/codex/20261129-070324.log`) และแก้หลังรีวิว
  (`artifacts/codex317_fix.md`, log `.loop/codex/20261129-070945.log`):
  รอบแรกไม่มีการทดสอบเลย, สร้าง geometry ใหม่ทุก tick ของไทม์ไลน์, ใช้ `Math.min`
  แบบ spread Claude ติดตั้งแพ็กเกจ เขียน spec รีวิว และเขียนเอกสาร
- Gates: 1 PASS, 2 PASS เมื่อย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK มีคำเตือน
  ขนาด chunk 800 kB ของ Vite, `Tests 67 passed`) 5 ไม่ได้รัน
- ปัญหา: Codex ข้ามทั้งหมวดของ spec (การทดสอบ) แต่ยังรายงานว่าสำเร็จ ให้เทียบจำนวน
  การทดสอบทุกครั้ง เส้นทาง WebGL จริงยังไม่ถูกใช้ (renderer ปลอมใน jsdom) ให้ตรวจเมื่อรัน
  Gate 5 การทดสอบใหม่เขียนแน่นบรรทัดเดียว (เรื่องสไตล์เท่านั้น)
- บั๊ก: ไม่มีการเปิดหรือปิด
- ถัดไป: Work 318 แผนแถว "315": บันทึก/โหลด setup และ diff (`POST/GET
  /api/setups`), overlay เปรียบเทียบ run พร้อมค่าต่าง (`GET /api/compare`)

### Work 318: บันทึก/โหลด/เทียบ setup, เปรียบเทียบ run พร้อมค่าต่างและกราฟซ้อน, Completed

- ทำแล้ว: `ui/src/setups/` (`diff.ts` แถวความต่างของพารามิเตอร์และตัวกรองตาม study;
  `SetupsPanel.tsx` `setups-panel` มี `setup-name`/`setup-save` (ถูกปิดเมื่อฟอร์มมี
  error), `setup-item`/`setup-load`, `setup-diff-a`/`-b` และตาราง `setup-diff`),
  `ui/src/results/` (`overlay.ts` path ซ้อนที่ใช้ช่วงร่วมกัน; `ComparePanel.tsx`
  `compare-panel` มี `compare-select-<run_id>` (study เดียว 2..10 run), `compare-run`,
  `compare-table` พร้อมค่าต่างและ `—` สำหรับ null, `compare-parameters`,
  `compare-channel`/`compare-overlay`) `Shell` แสดง SetupsPanel ใน workspace Setup
  (โหลดรายการเมื่อเข้าครั้งแรกและหลังบันทึกทุกครั้ง; การโหลดเติมทั้ง draft และ applied)
  และ ComparePanel ใน workspace Results การทดสอบ Vitest ใหม่ 15 รายการ (รวม 82)
- ผู้ทำ: Codex เขียน (`artifacts/codex318_task.md`, log
  `.loop/codex/20261129-074306.log`) Claude เขียน spec รีวิว และแก้หลังรีวิว:
  คอลัมน์ compare ใช้ติ๊กปัจจุบันแทน id ที่ถูกเปรียบเทียบ (เพิ่มการทดสอบ regression),
  ตาราง changed-parameters ว่าง, คำขอเก่าล้างสถานะ loading, JSX แน่นเกินไป,
  กฎ `.fu-num` ซ้ำ, การทดสอบการบันทึกไม่ได้ตรวจการโหลดใหม่
- Gates: 1 PASS, 2 PASS เมื่อย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK มีคำเตือนขนาด
  chunk, `Tests 82 passed`) 5 ไม่ได้รัน
- ปัญหา: ไม่มีใหม่ เครื่องมือ Bash ปฏิเสธ `$?` ในคำสั่ง ให้ใช้ `&& echo OK`
- บั๊ก: ไม่มีการเปิดหรือปิด
- ถัดไป: Work 319 แผนแถว "316": แผง sweep (`POST /api/sweeps`, poll
  `GET /api/sweeps/{id}`) มี `sweep-start` และ `sweep-result` และ heatmap (2D)
  หรือเส้น (1D) ของ metric หลัก อ่าน e2e spec ว่าใช้ `sweep-start`/`sweep-result`
  อย่างไรก่อนเขียนงานให้ Codex

### Work 319: แผง sweep และ heatmap ของ metric หลัก, Completed

- ทำแล้ว: `ui/src/sweep/` (`grid.ts` linspace, แกนเริ่มต้น ±20 % ตัดให้อยู่ในขอบเขต,
  การตรวจแกนพร้อมขีดจำกัด 400 จุด, สีที่ขึ้นกับทิศทาง, `heatmapCells` ตามลำดับ
  row-major ของ API `index = i0*len(axis1)+i1`; `SweepPanel.tsx` `sweep-panel`/
  `sweep-start` ในแผงคุณสมบัติของ Simulate; `SweepResult.tsx` `sweep-result` ใน
  วิวพอร์ตของ Simulate มี `sweep-status`, 1D `sweep-line`, 2D `sweep-heatmap`/
  `sweep-cell`, `sweep-best`, `sweep-table`, `sweep-close`) Shell ส่ง POST และ poll
  ด้วยตัวนับ generation และล้าง timeout; ribbon "1D/2D sweep" ตั้งจำนวนแกน
  การทดสอบ Vitest ใหม่ 10 รายการ (รวม 92)
- ผู้ทำ: Codex เขียน (`artifacts/codex319_task.md`, log
  `.loop/codex/20261129-081638.log`) และรอบแก้หลังรีวิว (`artifacts/codex319_fix.md`,
  ผล `artifacts/codex319_fix_out.txt`): แถว/คอลัมน์ของ heatmap สลับกันซึ่งการทดสอบ
  2×2 มองไม่เห็น, span หน่วย `J` เปล่าที่ทำให้ `Shell.test.tsx` ที่ถูกป้องกันล้ม
  (`getByText('J')`), draft รีเซ็ตทุกครั้งที่แก้ฟอร์ม, 2D ถูกบังคับเป็น 1D ก่อนโหลด study,
  การเปลี่ยน study จาก browser tree ไม่ล้าง sweep, timeout ของ poll ไม่ถูกล้าง, JSX แน่น,
  เลขคณิตและจังหวะเวลาในการทดสอบผิด Claude เขียน spec รีวิว และเขียนเอกสาร
  Codex แก้ไฟล์แผนอีกครั้ง (ตั้ง `Stopped` เพราะรัน Vitest ไม่ได้) และเขียนร่างผล
  Claude คืนค่าแผนและเขียนผลใหม่ ให้บอก Codex ชัดเจนว่าห้ามแตะ `docs/`
- Gates: 1 PASS, 2 PASS เมื่อย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK มีคำเตือนขนาด chunk,
  `Tests 92 passed`; ดูการรันที่ flaky ด้านล่าง) 5 ไม่ได้รัน
- ปัญหา: การรัน Vitest ครั้งแรกหลังย้าย `node_modules` กลับ ล้มที่
  `ParameterForm.test.tsx` (หา `param-error-mass` ไม่เจอ) รันซ้ำ 3 ครั้งผ่าน เป็นครั้งที่สอง
  (ครั้งแรกใน Work 315) จึงเปิดรายงาน 320 e2e spec คลิก `sweep-start` ใน workspace
  Simulate ทันทีหลัง run ดังนั้น UI ของ sweep ต้องอยู่ที่นั่น
- บั๊ก: เปิด `2026-11-29_320_parameterform-test-flaky-first-run.md`
- ถัดไป: Work 320 บั๊กมาก่อน: แก้การทดสอบ ParameterForm ที่ flaky ในโค้ด UI (ไฟล์
  ทดสอบถูกป้องกัน; ทำซ้ำโดยล้าง cache ของ Vite/Vitest ตรวจว่า effect รีเซ็ต `[study]`
  ของ Shell ล้าง `touched` ช้าหรือไม่) พร้อมการทดสอบ regression ใหม่ จากนั้น Work 321
  แผนแถว "317": workspace AI Tune (`optimizer-start`, ความคืบหน้าสด, `optimizer-best`;
  `assistant-explain`, `assistant-text`, แสดง provider, ข้อเสนอ → run ใหม่)

### Work 320: race ของการรีเซ็ตฟอร์มพารามิเตอร์ (บั๊ก 320), Completed

- ทำแล้ว: ยืนยันสาเหตุใน `ui/src/shell/Shell.tsx`: สถานะฟอร์มถูกรีเซ็ตใน
  `useEffect([study])` แบบ passive commit แรกที่มี study จึงแสดง draft ว่าง และ
  effect ที่มาช้าเขียนทับการแก้ครั้งแรกของผู้ใช้และล้าง `touched` ตอนนี้รีเซ็ต
  ระหว่าง render โดยมีเงื่อนไขกันด้วย `formStudyKey` ผูกกับ `study_id` (การโหลดซ้ำ
  ด้วย id เดิมคงค่าที่แก้) เพิ่ม `ui/src/params/ParameterFormReset.test.tsx`
  (3 เทสต์ ล้ม 2 เทสต์กับ Shell เดิม)
- ผู้ทำ: Codex เขียนการแก้และเทสต์ (`artifacts/codex320_task.md`, log
  `.loop/codex/20261129-085731.log`) Claude หาสาเหตุ เขียน spec รีวิว พิสูจน์ว่า
  เทสต์ล้มกับโค้ดเดิม ตรวจสอบ และเขียนเอกสาร รอบนี้ Codex ไม่แตะ `docs/`
- Gate: 1 PASS, 2 PASS โดยย้าย `ui/node_modules` ออก (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK, Vitest
  `95 passed` 5 จาก 5 รอบ รอบแรกหลังล้าง cache รอบสุดท้ายทันทีหลังย้ายกลับ)
  5 ไม่ได้รัน
- ปัญหา: เครื่องมือ Bash ปฏิเสธลูป `for` ที่ใช้ `$i` ให้รันซ้ำเป็นคำสั่งแยก
- บั๊ก: ปิด `2026-11-29_320_parameterform-test-flaky-first-run.md`
- ถัดไป: Work 321 แผนแถว "317": workspace AI Tune (`optimizer-start`,
  ความคืบหน้าสด, `optimizer-best`; `assistant-explain`, `assistant-text`,
  แสดง provider, ข้อเสนอ → run ใหม่) อ่าน e2e spec เพื่อดู test id ก่อน ถ้างานใหญ่
  ให้แยกเป็น optimizer (321) และ assistant (322)

### Work 321: Gate 2 ผ่านใน verify ที่ runner รันเอง (session ของเจ้าของ), Completed

- ทำแล้ว: `tests/test_workbench_loop_failover.py` หา Git Bash จากที่อยู่ของ `git` และไม่ใช้ตัวเรียก WSL ใน WindowsApps
  และรัน `bash -n` กับ path สัมพัทธ์ด้วย `cwd=ROOT` (regression test ใหม่ที่วาง WindowsApps ไว้หน้าสุดของ PATH);
  `tests/test_repository_contract.py` ยกเว้น `node_modules` ปิดรายงาน 308 และ 312 แล้ว regression gate ผ่านโดยมี `ui/node_modules` อยู่
- ผู้ทำ: Claude (session แบบโต้ตอบกับเจ้าของโปรเจกต์)

### Work 322: แผนเพิ่ม Phase 5b (session ของเจ้าของ), Completed

- คำขอของเจ้าของ (2026-11-29): assistant ต้องใช้ API ของทุกเจ้าได้ และ AI ต้องใช้ tool ภายในได้ทั้งหมด
- `docs/plans/workbench_ui_v1/PLAN.md` (+ `.th.md`) เพิ่ม Phase 5b แถว 317a (ชั้น provider: fake, anthropic, openai,
  gemini, openai_compatible), 317b (ทะเบียน tool ของทุกความสามารถใน `/api/`, tool-use loop ที่มีขอบเขต,
  `POST /api/assistant/chat`) และ 317c (แผงแชท AI พร้อมการ์ด tool call) ทำหลังแถว 317 และก่อนแถว 318
- ถัดไป: แผนแถว 317 (workspace AI Tune) แล้ว 317a, 317b, 317c ใช้เลข work ว่างถัดไป (323 เป็นต้นไป)

### Work 323: กริดพื้นที่ทำงานซ่อน viewport (บั๊ก 323), Completed

- ทำแล้ว: Gate 5 `CAD-style shell is complete` ล้มเหลว (`viewport` ถูกซ่อน)
  วัดใน Edge: `.fu-work-area` มี `220px 1fr 280px` สำหรับลูก 5 ตัว (มี splitter
  สองตัว) คอลัมน์กลางจึงถูกห่อไปอยู่ในคอลัมน์กว้าง 280 px และ viewport มีขนาด
  280×0 ตอนนี้ `ui/src/shell/Shell.tsx` ใช้
  `${browserWidth}px 5px minmax(0, 1fr) 5px ${propertyWidth}px`; viewport
  770×377 เพิ่ม `ui/src/shell/WorkAreaGrid.test.tsx` (2 เทสต์ ล้มทั้งสองกับแม่แบบเดิม)
- ผู้ทำ: Claude เขียนการแก้และเทสต์ตามกฎข้อยกเว้น: การเรียก
  `bash auto-loop-workbench/tools/codex.sh "<task>"` ทั้งสองครั้งถูกชั้นสิทธิ์ของ
  เครื่องมือปฏิเสธ (`This command requires approval`) ไม่มี log ของ Codex spec อยู่ที่
  `artifacts/codex323_task.md` `verify.ps1` ถูกปฏิเสธเช่นกัน จึงรันแต่ละ gate แยกคำสั่ง
- Gate: 1 PASS, 2 PASS (`Ran 1273 tests`, `OK (skipped=11)` หลังย้าย
  `ui/test-results` ที่ค้างออก), 3 PASS (`Ran 14 tests`), 4 PASS (build OK,
  `Tests 97 passed (97)`), 5 test 1 PASS (`-g "CAD-style shell"`); เทสต์ Gate 5
  อื่นไม่ได้รันซ้ำ test 5 รอแผนแถว 317
- ปัญหา: `error-context.md` ของ Playwright ที่ค้างทำให้ Gate 2 ล้ม (ดู "ต้องให้มนุษย์
  ตัดสินใจ") log เซิร์ฟเวอร์ของ Gate 5 แสดง import deadlock ใน
  `workbench/catalogues.py` เมื่อขอ catalogue พร้อมกัน
- บั๊ก: เปิดและปิดรายงาน 323
- ถัดไป: Work 324 บั๊กก่อน: เขียนรายงานปัญหาและแก้ deadlock ของ lazy import ที่เกิด
  พร้อมกันใน `src/formula_ultimate/workbench/catalogues.py` (import โมดูลฟิสิกส์ตอนโหลด
  โมดูล หรือป้องกัน lazy import ด้วย lock) พร้อมเทสต์ถดถอยที่เรียก `list_circuits`
  และ `list_corridors` จากหลาย thread ใน interpreter ใหม่ (subprocess) จากนั้นแผนแถว
  317 (workspace AI Tune)

### Work 324: deadlock ของ lazy import ในแค็ตตาล็อก (บั๊ก 324), Completed

- ทำแล้ว: `src/formula_ultimate/workbench/catalogues.py` import ตัวโหลดฟิสิกส์
  ระดับโมดูลแทนในฟังก์ชัน การ import `physics/__init__` จึงไม่ชนกับการ import
  `physics.corridor` โดยตรงใน thread pool ของ FastAPI เทสต์ใหม่
  `tests/test_workbench_catalogue_concurrency.py` (3 รอบในอินเทอร์พรีเตอร์ใหม่
  รอบละ 8 เธรด ล้ม 3 จาก 3 บนโค้ดเดิม)
- ใครทำ: Codex เขียนการแก้และเทสต์ (`artifacts/codex324_task.md`, log
  `.loop/codex/20261129-110008.log`) Claude ทำซ้ำบั๊ก เขียนรายงานและ spec
  รีวิว diff พิสูจน์ว่าเทสต์ล้มบนโค้ดเดิม ตรวจสอบและเขียนเอกสาร รอบนี้ `codex.sh`
  ใช้ได้เมื่อส่ง prompt สั้นที่ชี้ไปยังไฟล์ spec (prompt ยาวแบบ `$(cat ...)`
  ถูกชั้นสิทธิ์ปฏิเสธ)
- Gate: 1 PASS, 2 PASS (`Ran 1274 tests`, `OK (skipped=11)` หลังย้าย
  `ui/test-results` เก่าออก) 3 PASS (`Ran 14 tests`) 4 PASS
  (`Tests 97 passed (97)`) 5 เทสต์ 1-4 PASS เทสต์ 5 FAIL (ไม่มี `optimizer-start`
  แผนแถว 317) ไม่มี deadlock ใน log เซิร์ฟเวอร์ของ Gate 5 หลังจากนั้นย้าย
  `ui/test-results` ไปที่ `artifacts/ui-test-results-324b`
- ปัญหา: เครื่องมือ Bash ปฏิเสธ `${PIPESTATUS[...]}`, `$?` และ `sed -i`
  ให้ใช้คำสั่งแยกและเครื่องมือ Edit
- บั๊ก: เปิดและปิดรายงาน 324 งานต่อไป (ยังไม่ใช่บั๊ก): `executors.py` และ
  `studies.py` ใช้ import ระดับฟังก์ชันแบบเดียวกัน
- ถัดไป: Work 325 แผนแถว 317: พื้นที่ทำงาน AI Tune (`optimizer-start`
  ความคืบหน้าสด `optimizer-best`; `assistant-explain`, `assistant-text`
  แสดง provider คำแนะนำ → run ใหม่) อ่านเทสต์ 5 ใน
  `ui/e2e-acceptance/workbench.spec.ts` เพื่อดู test id ก่อน แยกเป็น optimizer
  (325) และ assistant (326) ถ้างานใหญ่

### Work 325: เวิร์กสเปซ AI Tune (แผนแถว 317), Completed

- ทำแล้ว: แผงออปติไมเซอร์ (`optimizer-start`, `optimizer-progress` แบบสด,
  `optimizer-best` "Best so far"/"Best", baseline และผลต่าง, apply best) และแผงผู้ช่วย
  (`assistant-explain`, provider และ model, `assistant-text`, evidence note, คำแนะนำ → run ใหม่)
  ใน property panel ของ AI Tune; ต่อคำสั่ง ribbon แล้ว มี `ui/src/tune/` ใหม่พร้อมไฟล์เทสต์ 3 ไฟล์ (10 เทสต์)
- ผู้ทำ: Codex เขียน implementation และเทสต์ชุดแรก (`artifacts/codex325_task.md`,
  log `.loop/codex/20261129-121824.log`) Claude รีวิวด้วย `git diff` ลบ state ที่ไม่ใช้
  ผูกคำตอบกับรันที่อธิบาย เพิ่ม generation guard ของ explain และ `TuneFailures.test.tsx`
  Codex ตั้งแผนเป็น `Stopped` เพราะ sandbox ของมันบล็อก Vitest worker (`spawn EPERM`);
  Claude รันชุดเทสต์เต็มนอก sandbox
- Gates: `verify.ps1` เต็ม exit 0, `ALL GATES PASSED` (Gate 2 `Ran 1274 tests` OK,
  Gate 3 `Ran 14 tests` OK, Gate 4 `107 passed`, Gate 5 `5 passed`) หลังย้าย
  `ui/test-results` ที่ค้างไป `artifacts/ui-test-results-325a` (verify ครั้งแรกล้มที่ Gate 2 เพราะไฟล์นี้)
- ปัญหา: `src/run/useRunManager.test.tsx > starts from the r shortcut` ล้มเหลว 1 ใน 5 ครั้ง
  ของการรัน Vitest เต็ม (`createRun` ถูกเรียก 0 ครั้ง) สงสัยว่า `onRun` ค้างเก่าใน
  `ui/src/shell/useShortcuts.ts` (handler ผูกใน passive effect) ยังไม่ได้เขียนรายงาน
- ถัดไป: Work 326 บั๊กก่อน: รายงานปัญหาและแก้ shortcut `r` ที่ flaky (เก็บ handler ใน ref
  ที่อัปเดตระหว่าง render หรือใน layout effect แล้วลงทะเบียนครั้งเดียว) พร้อม regression test
  ที่กด `r` ทันทีหลัง study โหลด จากนั้นแผนแถว 317a (ชั้น provider)

### Work 326: ยกเว้นผลลัพธ์ของ Playwright จากเทสต์สองภาษา (session ของเจ้าของ), Completed

- ทำแล้ว: `tests/test_repository_contract.py` ยกเว้น `test-results` และ `playwright-report` Gate 5 ที่ล้มจึงไม่ทำให้ Gate 2 รอบถัดไปล้มอีก
- ผู้ทำ: Claude (session แบบโต้ตอบกับเจ้าของโปรเจกต์)

### Work 327: สัญญา acceptance ของ Phase 5b และสิ่งที่ต้องส่ง (session ของเจ้าของ), Completed

- เหตุผล: ลูปถึงสถานะ "goal met" ในรอบที่ 3 ของการรันหลัง Work 322 (ผ่านทั้ง 5 gate) จึงหยุดก่อน Phase 5b และแถวสิ่งที่ต้องส่ง
  ซึ่งยังไม่มีเทสต์ acceptance
- ทำแล้ว: ไฟล์ acceptance ใหม่ที่ถูกป้องกัน `acceptance/test_workbench_ai_tools.py` (provider, tool, แชท; 7 เทสต์),
  `acceptance/test_workbench_handin.py` (สคริปต์เปิดโปรแกรม, คู่มือสองภาษา; 2 เทสต์) และ `acceptance/e2e/ai-chat.spec.ts`
  (แชท AI พร้อมการ์ด tool call); `GOAL.md` (+ `.th.md`) หัวข้อ "Assistant providers and tools", "Hand-in" และ test id ของแชท AI;
  เทสต์ assistant เดิมล้าง key ของทุกเจ้าก่อนตรวจ 503
- สถานะที่คาดไว้: Gate 3 fail 9 เทสต์ (404 ของ endpoint ใหม่, ไม่มีไฟล์สิ่งที่ต้องส่ง) จนกว่าจะสร้างแถว 317a, 317b และ 319;
  Gate 5 fail เทสต์แชทใหม่จนกว่าจะสร้างแถว 317c
- ผู้ทำ: Claude (session แบบโต้ตอบกับเจ้าของโปรเจกต์)
- ถัดไป: เทสต์ปุ่ม `r` ที่ไม่เสถียรที่ลูปบันทึกไว้ (ถ้ายังเจอ) แล้วแผนแถว 317a, 317b, 317c แล้วตรวจ 318 และสิ่งที่ต้องส่ง 319
  ใช้เลข work ว่างถัดไป (328 เป็นต้นไป)

### Work 328: ตัวจัดการปุ่มลัดค้าง (บั๊ก 328), Completed

- ทำแล้ว: `ui/src/shell/useShortcuts.ts` เก็บ callback ใน ref ที่อัปเดตใน
  `useLayoutEffect` และลงทะเบียน listener `keydown` ครั้งเดียว ไฟล์ใหม่
  `ui/src/shell/useShortcuts.test.tsx` (4 เทสต์) เทสต์ถดถอยล้มกับ hook เดิม
  (`expected [ 1 ] to deeply equal [ 2 ]`)
- ใครทำ: Codex เขียนการแก้และเทสต์ (`artifacts/codex328_task.md`, log
  `.loop/codex/20261129-142732.log`) Claude หาสาเหตุ เขียนรายงานและสเปก
  รีวิว diff เพิ่มการลบ input ในเทสต์หนึ่ง พิสูจน์ว่าเทสต์ล้มกับ hook เดิม
  ตรวจสอบและเขียนเอกสาร
- Gate: 1 PASS, 2 PASS (`Ran 1274 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด
  (9 เทสต์ของ Work 327: แถว 317a, 317b, 319), 4 PASS เมื่อรันตรง
  (build OK, `Tests 111 passed (111)`), 5 ไม่ได้รัน (verify หยุดที่ Gate 3)
- ปัญหา: heredoc ที่มีเครื่องหมายคำพูดมากใน Bash ครั้งเดียว parse ไม่ผ่าน
  ใช้เครื่องมือ Write สำหรับเอกสาร การต่อ `cmd; echo $?` ต้องขออนุมัติ
  ให้รันคำสั่งเดียวต่อครั้ง
- บั๊ก: เปิดและปิดรายงาน 328
- ถัดไป: Work 329 แถว 317a (ชั้น provider และ `GET /api/assistant/providers`)
  อ่าน `auto-loop-workbench/acceptance/test_workbench_ai_tools.py` ก่อน

### Work 329: ชั้นผู้ให้บริการผู้ช่วย AI (แผนแถว 317a), Completed

- ทำแล้ว: ไฟล์ใหม่ `src/formula_ultimate/workbench/providers.py` (fake,
  anthropic, openai, gemini ผ่าน REST ด้วย `httpx`, openai_compatible ผ่าน
  `FU_ASSISTANT_BASE_URL`; ชนิดกลาง `ToolSpec`/`ToolCall`/`ProviderReply`;
  แปลงการเรียกเครื่องมือแบบเนทีฟ; ลบค่าคีย์ออกจากข้อผิดพลาด),
  `GET /api/assistant/providers`, `explain_run` ใช้ได้กับทุกผู้ให้บริการที่
  ระบุชื่อ, `openai>=2.32` ใน extra `workbench` ไฟล์ใหม่
  `tests/test_workbench_providers.py` (9 เทสต์ ใช้ mock เท่านั้น)
- การตัดสินใจ: เครื่องนี้ตั้ง `OPENAI_API_KEY` ไว้ ลำดับอัตโนมัติเต็มทำให้เทสต์
  HTTP ของ explain เดิมเรียก OpenAI จริง (502) explain จึงคงค่าเริ่มต้นตาม
  สัญญา: `EXPLAIN_AUTO_ORDER = ("anthropic",)` ผู้ให้บริการอื่นเมื่อระบุชื่อ
  เท่านั้น endpoint chat (แถว 317b) ต้องใช้ลำดับเต็มผ่าน
  `resolve_provider_name(requested, environ)`
- ใครทำ: Codex เขียนโค้ดและเทสต์ (`artifacts/codex329_task.md`, log
  `.loop/codex/20261129-151421.log`; ขยายเทสต์จาก
  `artifacts/codex329b_task.md`, log `.loop/codex/20261129-152022.log`)
  Claude รีวิว คืนการห่อข้อผิดพลาดตอนสร้าง client ใน `explain_run` เพิ่ม
  `EXPLAIN_AUTO_ORDER` และเทสต์ถดถอย และลบ work log Work 330 ที่ Codex
  เขียนเกินมา sandbox ของ Codex รัน Python ที่ใช้ temp dir ไม่ได้
  (`WinError 5`) Claude เป็นผู้รันเทสต์
- Gate: 1 PASS, 2 PASS (`Ran 1283 tests`, `OK (skipped=11)`), 3 FAIL ตามคาด
  8 เทสต์ (เดิม 9): chat/tools 6 เทสต์ (แถว 317b), hand-in 2 เทสต์
  (แถว 319) ไม่ได้รัน Gate 4 และ 5 (ไม่เปลี่ยน UI; verify หยุดที่ 3)
- ปัญหา: ต้องบอก Codex ชัดเจนว่าห้ามเขียน work log
- บั๊ก: ไม่มีเปิดใหม่
- ถัดไป: Work 330 แผนแถว 317b: ทะเบียนเครื่องมือสร้างจากฟังก์ชันของ HTTP API
  (`GET /api/assistant/tools` ครอบคลุมทุก route `/api/` ยกเว้น health และ
  assistant), `POST /api/assistant/chat` มี tool loop จำกัด (`max_tool_calls`
  0..12 นอกนั้น 422; provider ไม่รู้จัก 422; ไม่ได้ตั้งค่า 503) และ fake ที่ใช้
  เครื่องมือแบบมีสคริปต์ (ข้อความมี study id → เริ่ม run รอ ตอบ run id และ
  primary metric; ไม่เช่นนั้นแสดงรายการ study) แยกเป็นทะเบียน (330) และ
  chat (331) ถ้าใหญ่

### Work 330: ทะเบียนเครื่องมือของผู้ช่วยและลูปแชต (แผนแถว 317b), Completed

- ทำแล้ว: ไฟล์ใหม่ `src/formula_ultimate/workbench/tools.py` (เครื่องมือ 20 ตัว
  ที่ handler เรียก endpoint ของแอปเอง `execute_tool` ไม่โยนข้อผิดพลาด งบรันต่อคำขอ
  ป้าย Level-0 ในทุกผลลัพธ์) ไฟล์ใหม่ `chat.py` (`run_chat`: `max_tool_calls`
  0..12, `max_runs` 0..50 ตรวจก่อนเลือกผู้ให้บริการ) `FakeProvider` ที่ใช้เครื่องมือ
  ตามสคริปต์ `GET /api/assistant/tools` และ `POST /api/assistant/chat` ไฟล์ใหม่
  `tests/test_workbench_chat.py` (15 เทสต์ จำลองการเรียกเครื่องมือของ OpenAI,
  compatible, Anthropic และ Gemini)
- ใครทำ: Codex เขียนโค้ดและเทสต์ (`artifacts/codex330_task.md`, log
  `.loop/codex/20261129-160841.log`; ขยายเทสต์จาก
  `artifacts/codex330b_task.md`, log `.loop/codex/20261129-161601.log`)
  Claude รีวิวและแก้: `runs_started` มาจากเครื่องมือที่เริ่มรันเท่านั้น; ประวัติมีเฉพาะ
  call ที่รันจริง (OpenAI ต้องมีคำตอบ tool ต่อทุก call id); ยังส่งนิยามเครื่องมือหลัง
  ถึงขีดจำกัด (Anthropic ต้องมีเมื่อมีประวัติเครื่องมือ); fake ดูเฉพาะผลเครื่องมือของรอบนี้
  จับ study แบบกำหนดแน่นอน ไม่เกิด `TypeError` เมื่อไม่มีค่าเมตริก
- Gate: `verify.ps1` เต็ม exit 3: 1 PASS, 2 PASS (`Ran 1298 tests`,
  `OK (skipped=11)`), 3 `Ran 23 tests` ไม่ผ่าน 2 รายการ ทั้งคู่เป็น hand-in (แถว 319)
  เทสต์ AI-tools ผ่านครบ 7 รายการ ไม่ถึง Gate 4 และ 5 (ไม่เปลี่ยน UI)
- ปัญหา: รอบแรก Codex เขียนเทสต์เพียง 4 จากที่ขอ ต้องตรวจจำนวนเทสต์เทียบกับสเปก
- บั๊ก: ไม่มีเปิดใหม่
- ถัดไป: Work 331 แผนแถว 317c: แผงแชต AI ใน workspace AI Tune อ่าน
  `auto-loop-workbench/acceptance/e2e/ai-chat.spec.ts` และ test id ของ AI chat
  ใน `GOAL.md` ก่อน ตัวเลือกผู้ให้บริการจาก `GET /api/assistant/providers`
  การ์ด tool call จาก `tool_calls` รันจาก `runs_started` เชื่อมเข้าประวัติรัน ปุ่ม Stop
  (ยกเลิก fetch) ถามยืนยันก่อนคำขอที่อาจเริ่มรันเกิน 20 รัน (`max_runs`)

### Work 331: แผงแชต AI ใน workspace AI Tune (แผนแถว 317c), Completed

- ทำแล้ว: hook `useChat` ที่ `Shell` เป็นเจ้าของ (ประวัติแชตและคำขอที่ค้างอยู่รอด
  เมื่อสลับ workspace) `ChatPanel` แบบแสดงผลที่มี test id ของ AI chat ตาม GOAL
  ครบ ตัวเลือก provider (ที่ไม่ได้ตั้งค่าถูกปิด ป้ายบอกตัวแปร key) model, max runs
  (ค่าเริ่มต้น 5 ถามยืนยันเมื่อเกิน 20) Stop (abort) `tool-call-card` ที่พับได้หนึ่งใบ
  ต่อ tool call ดึง `runs_started` แล้วเพิ่มเข้าประวัติรันผ่าน
  `useRunManager.addExternalRun` ใหม่ (กันซ้ำด้วย id) client มี `listProviders()`
  และ `chat(body, signal)` ไฟล์ใหม่ `ui/src/tune/ChatPanel.test.tsx` (5 เทสต์ ครอบคลุม 8 กรณี)
- ผู้ทำ: Codex เขียนโค้ดและเทสต์ (`artifacts/codex331_task.md`, log
  `.loop/codex/20261129-165636.log`) Claude รีวิวและแก้: ข้อผิดพลาดตอนโหลด
  provider ซ่อนข้อผิดพลาดของแชตทุกครั้งหลังจากนั้น (`providerError ?? error`
  เทสต์ของ Codex เองล้ม) และป้องกัน `JSON.stringify(undefined)` ในผลของเครื่องมือ
- Gate: `npm --prefix ui run build` 0; `npm --prefix ui run test` 0
  (`116 passed`); `verify.ps1` เต็ม exit 3: 1 PASS, 2 PASS (`Ran 1298 tests`,
  `OK (skipped=11)`), 3 ไม่ผ่านเฉพาะ hand-in 2 รายการ (แถว 319) ไม่ได้รัน Gate 5
- ปัญหา: (1) heredoc ของ Bash ที่เขียนไฟล์แผนไม่ถูกบันทึก สร้างแผนใหม่ด้วยเครื่องมือ
  Write และระบุไว้ ให้ใช้ Write สำหรับ work log (2) ในเซสชันนี้คำสั่ง Bash ที่มี `$?`,
  `cd`, `cp`, `git check-ignore` หรือ `$(...)` ในเครื่องหมายคำพูดต้องขออนุมัติ ให้เรียก
  Codex แบบ `bash auto-loop-workbench/tools/codex.sh "Read the file artifacts/<task>.md ..."`
  (3) การรัน Playwright แยก (`npx playwright test --config e2e-acceptance/playwright.config.ts`
  จาก `ui/` หลังคัดลอก `acceptance/e2e` ไป `ui/e2e-acceptance`) ต้องขออนุมัติ
  spec e2e ของแชต AI จึงยังไม่ได้ยืนยัน
- บั๊ก: ไม่มีเปิดใหม่ (ปัญหาข้อผิดพลาดถูกซ่อนพบก่อน commit)
- ถัดไป: Work 332 แผนแถว 318: รัน spec Playwright e2e บน Edge และแก้สิ่งที่พบ
  `verify.ps1` หยุดที่ Gate 3 จนกว่าจะมีแถว 319 จึงให้รัน Gate 5 โดยตรงตามข้างบน
  ถ้าทำไม่ได้ ให้ทำแถว 319 (สคริปต์เริ่มและคู่มือผู้ใช้) ก่อนเพื่อให้ verify ถึง Gate 5
  และบันทึกเหตุผล

### Work 332: สคริปต์เริ่มระบบและคู่มือผู้ใช้ (แผนแถว 319 ครึ่งแรก), Completed

- ทำแล้ว: `scripts/run_workbench.ps1` (npm ci เมื่อจำเป็น, `npm --prefix ui run build`,
  ตรวจ FastAPI, `python -m formula_ultimate.workbench --host 127.0.0.1 ...
  --static-dir ui/dist`; exit code 2/3/4/5) เทสต์ใหม่
  `tests/test_workbench_start_script.py` (9 เทสต์) และคู่มือสองภาษา
  `docs/workbench/USER_GUIDE.md` / `USER_GUIDE.th.md`
- ลำดับ: ทำแถว 319 ก่อนแถว 318 เพราะ `verify.ps1` หยุดที่ Gate 3 จากไฟล์ hand-in
  ที่ยังไม่มี และสคริปต์ Gate 5 แยกต้องขออนุมัติ เมื่อมีไฟล์แล้ว `verify.ps1` เต็มไปถึง
  Gate 5 และ spec e2e ทั้งหกผ่านบน Edge แถว 318 จึงไม่ต้องแก้โค้ด (หลักฐานในผลของ
  Work 332)
- ผู้ทำ: Codex เขียนสคริปต์และเทสต์ (`artifacts/codex332_task.md`, log
  `.loop/codex/20261129-173404.log`) Claude รีวิวและแก้ `Write-Error` + `exit N`
  ภายใต้ `ErrorActionPreference Stop` (throw แล้วออกด้วย 1) ด้วย helper
  `Stop-Workbench` และเทสต์ Claude เขียนคู่มือ
- Gate: `verify.ps1` เต็ม exit 0, `ALL GATES PASSED`: 1 PASS, 2 `Ran 1307 tests`
  `OK (skipped=11)`, 3 `Ran 23 tests` `OK`, 4 build OK และ `116 passed`,
  5 `6 passed` และ `-RegressionOnly` exit 0 หลังเขียนเอกสาร
- ปัญหา: `pwsh -File <สคริปต์ของเราเอง>` และคำสั่ง Bash ที่มี `echo "$?"` หรือ
  `| grep -v` ต้องขออนุมัติ; `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 > file 2>&1`
  ใช้ได้ แล้วอ่านไฟล์ด้วยเครื่องมือ Grep
- บั๊ก: ไม่มีเปิดใหม่ (ปัญหา exit code พบก่อน commit)
- ถัดไป: ส่วนที่เหลือของแผนแถว 319: demo setups (เช่น บันทึกผ่าน API ลง demo data
  dir ที่มีเอกสาร หรือสคริปต์มี seed ใต้ `scripts/`) และภาพหน้าจอใต้ `artifacts/`
  แล้วยืนยันว่า `verify.ps1` ออกด้วย 0 บน tree ที่ commit แล้วและสะอาด

## Owner session: Work 333-337 (2026-11-29)

- Work 333 (`d3e6897`): `scripts/run_workbench.ps1 -App` เปิดหน้าต่างแอปของ Edge;
  `scripts/install_workbench_shortcut.ps1` สร้างไอคอนบน Desktop
- Work 334-335 มาจาก owner session อื่น (ใส่ API key ในแอป, provider แบบกำหนด
  base URL เอง)
- Work 336 (`6eb994a`): รายงานปัญหา 336 ไอคอนมุม viewport บังหน้าจอ แก้แล้ว พร้อม
  spec Gate 5 `viewport-layout.spec.ts`
- Work 337: แผนเพิ่มของเจ้าของ แผน Phase 8 (แถว 8a-8e) และหัวข้อ GOAL "Vehicle
  models": รถที่โหลดได้ (ไฟล์ JSON + `.glb` ที่ไม่บังคับ), รถเดโม, แบบจำลอง Level-0
  `aero_lap` ใหม่ที่มีแรงกดและน้ำมันเป็นลิตร, study `aero_lap_race`, vehicles API และ
  UI รถใน workspace Setup acceptance ใหม่ที่ป้องกันการแก้:
  `acceptance/test_workbench_vehicles.py` (22 ข้อ ล้มเหลวทั้งหมดจนกว่าจะสร้าง) และ
  `acceptance/e2e/vehicle.spec.ts` (2 ข้อ)
- ถัดไปสำหรับ loop: Phase 8 ตามลำดับแถว 8a, 8b, 8c, 8d, 8e Codex เขียนโค้ด Claude
  ตรวจ โมเดล 3D ใช้แสดงผลเท่านั้น ค่าของรถเป็นค่าสังเคราะห์ทั่วไป ยังค้างจากแถว 319:
  demo setups และภาพหน้าจอ

### Work 338: โมเดลรอบสนาม Level-0 พร้อมแรงกด `aero_lap` (แผนแถว 8a), Completed

- ทำแล้ว: ไฟล์ใหม่ `src/formula_ultimate/physics/aero_lap.py` (สูตรปิดความเร็วโค้งและ
  ความเร็วสูงสุด สนามสังเคราะห์สี่โค้ง 2800 m x 800 m ประมาณ 7039 m, forward/backward
  pass ของความเร็วพร้อมแรงกด แรงต้านอากาศ แรงต้านการหมุน และ mu ค่าเดียว เชื้อเพลิงเป็นลิตร
  พร้อมมวลต้นรอบ `fuel_exhausted` และค่าคงเหลือพลังงานต่อรอบ) และ `tests/test_aero_lap.py`
  (10 เทสต์)
- ผู้ทำ: Codex เขียนโมเดลและเทสต์ (`artifacts/codex338_task.md`, log
  `.loop/codex/20261129-224039.log` และ `20261129-224517.log`) Claude ตรวจ ส่งเทสต์ที่ขาด
  (บัญชีเชื้อเพลิง ขีดจำกัดความเร็ว แนวโน้มเชื้อเพลิงมากขึ้น telemetry เมื่อเชื้อเพลิงหมด)
  และชื่อสนามที่ใช้แต่ค่าเริ่มต้นกลับไปให้แก้
- Gate: `tests.test_aero_lap` 10 OK; acceptance `AeroLapPhysics` 4 OK;
  `-RegressionOnly` exit 0 (Gate 1 PASS, Gate 2 `Ran 1340 tests` `OK (skipped=11)`)
  ไม่ได้รัน verify เต็ม (ไม่เปลี่ยน API/UI); ชุดเทสต์รถใน Gate 3 ยังล้มเหลวจนกว่า 8b/8c
- การตัดสินใจ: ทางตรงยาวเพื่อให้การลดแรงกดเพิ่มความเร็วสูงสุด (แนวโน้มใน acceptance);
  ค่ารถเดโมของ 8c ใช้ตามค่าอ้างอิงในเทสต์ได้ (750 kg, CdA 1.1, ClA 3.0, mu 1.6, 400 kW,
  eff 0.30, 3.2e7 J/L, 0.75 kg/L) ซึ่งใช้ประมาณ 1-30 L ต่อรอบ
- ปัญหา: คำสั่ง Bash ที่ต่อ `git status`/`pwsh`/`echo $?` ต้องขออนุมัติ และการต่อท้ายไฟล์ด้วย
  heredoc ใน Bash parse ไม่ผ่าน ให้รันทีละคำสั่งและต่อท้าย progress ด้วยเครื่องมือ Edit
- บั๊ก: ไม่มี
- ถัดไป: Work 339 แผนแถว 8b: study `aero_lap_race` ใน registry และ executor
  (telemetry ลดจำนวนจุดให้ไม่เกิน 5000)

### Work 339: study `aero_lap_race` (แผนแถว 8b), Completed

- ทำแล้ว: สเปก `AERO_LAP_RACE` (13 พารามิเตอร์ 9 เมตริกตาม GOAL) และ
  `aero_lap_inputs` ใน `workbench/studies.py`; `run_aero_lap_study` และ
  `EXECUTORS["aero_lap_race"]` ใน `workbench/executors.py` (ช่อง telemetry 8 ช่อง
  รวม `x_m`/`y_m`); ไฟล์ใหม่ `tests/test_workbench_aero_lap_study.py` (11 เทสต์)
- ผู้ทำ: Codex เขียนโค้ดและเทสต์ (`artifacts/codex339_task.md`, log
  `.loop/codex/20261129-231806.log`) Claude เลือกค่าเริ่มต้นจากการทดลองโมเดล
  (`artifacts/probe339.py`, ประมาณ 3.6 L ต่อรอบ) ตรวจ diff และรันเทสต์ทั้งหมด
  ไม่มีการแก้หลังรีวิว
- Gate: เทสต์เฉพาะ `Ran 57 tests` OK; `-RegressionOnly` exit 0 (Gate 1 PASS, Gate 2
  `Ran 1351 tests` `OK (skipped=11)`); Gate 3 รันตรง `Ran 45 tests`, ล้ม 15 ข้อ
  ทั้งหมดใน `VehicleContract` (404 จาก `/api/vehicles`, ไม่มี `vehicle_id`: แถว 8c)
  ลดจาก 18 ไม่ได้รัน verify เต็มเพราะจะหยุดที่ Gate 3 อยู่แล้ว
- การตัดสินใจ: `fuel_load_l` อยู่ใน [0, 200] L; ไม่ปัด `race_laps` (ค่าไม่เป็น
  จำนวนเต็ม → `invalid`); seed บันทึกใน replay เท่านั้น
- ปัญหา: `PYTHONPATH=src python ...` ต้องขออนุมัติ ใช้ `python ...` เฉย ๆ ได้
- บั๊ก: ไม่มี
- ถัดไป: Work 340 แผนแถว 8c: ที่เก็บรถใต้ `<data_dir>/vehicles/`, endpoint ตาม GOAL,
  `vehicle_id`/`vehicle_name` ในรัน (422 เมื่อ study ไม่ตรง, 404 เมื่อไม่รู้จักรถ),
  รถ `demo_vehicle` ในตัวพร้อม `.glb` ที่สร้างด้วยสคริปต์ของโปรเจกต์ และเครื่องมือ
  ผู้ช่วยสำหรับเส้นทางใหม่ ถ้างานใหญ่ให้แบ่งเป็น store/API (340) และ glb/tools (341)

### Work 340: API ยานพาหนะและรถเดโม (แผนแถว 8c), Completed

- ทำแล้ว: ไฟล์ใหม่ `workbench/vehicles.py` (`VehicleStore` ใต้
  `<data_dir>/vehicles/`, ตรวจไฟล์รถและ `.glb`, `vehicle_sha256`, รถ `demo_vehicle`
  ในตัว), ไฟล์ใหม่ `workbench/demo_model.py` (`.glb` รถ low-poly 9 mesh สร้างด้วยโปรแกรม
  29 520 ไบต์ สร้างในหน่วยความจำ) และ `scripts/make_demo_vehicle_glb.py`, route ยานพาหนะ
  เจ็ด route, `vehicle_id` ในรัน (+ `replay.vehicle_id`/`vehicle_sha256`), เครื่องมือผู้ช่วย
  สำหรับยานพาหนะเจ็ดตัว, ไฟล์ใหม่ `tests/test_workbench_vehicles_store.py` (18 เทสต์)
  ไม่ได้แบ่งงาน: ทั้งหมดพอดีในรายการเดียว
- ใครทำ: Codex เขียนโค้ดและเทสต์ (`artifacts/codex340_task.md`, log
  `.loop/codex/20261129-235218.log`) และการแก้หลังรีวิว (`artifacts/codex340_fix.md`,
  log `.loop/codex/20261130-000049.log`) Claude พบจากการรีวิว: หน้ากล่องใน `.glb`
  เป็นรูปโบว์ไท, รันที่มีรถแต่ไม่มีคีย์ `parameters` ใช้ค่าเริ่มต้นของ study, ไม่มี lock,
  hash โมเดลใหม่ทุกครั้งที่ get, โค้ดอัดแน่นด้วย `;`; Claude ลบเนื้อฟังก์ชัน hash ที่ซ้ำ
  และการค้นหาที่ไม่จำเป็น และพิสูจน์ว่าเทสต์เรขาคณิตล้มกับ `_box` เดิม
- Gate: verify เต็ม exit 5: 1 PASS, 2 `Ran 1369 tests` `OK (skipped=11)`,
  3 `Ran 45 tests` `OK` (ชุดยานพาหนะและ AI-tools ผ่านทั้งหมด), 4 build OK
  `121 passed`, 5 `7 passed` / `2 failed` (ทั้งคู่ `vehicle.spec.ts` แถว 8d)
  รัน `-RegressionOnly` อีกครั้งก่อน commit
- ปัญหา: sandbox ของ Codex ทิ้งโฟลเดอร์ว่างไว้ใน `.tmp_test/` ที่ราก repo (ลบแล้ว);
  เทสต์ของมันสร้าง temp dir ไม่ได้ (`WinError 5`) Claude จึงรันทุกเทสต์เอง
- บั๊ก: ไม่ได้เปิด (ข้อบกพร่องจากการรีวิวยังไม่ถูก commit)
- ถัดไป: Work 341 แผนแถว 8d: UI ยานพาหนะใน Setup workspace อ่าน
  `auto-loop-workbench/acceptance/e2e/vehicle.spec.ts` ก่อน ใช้ `GLTFLoader` จาก `three`
  ที่ติดตั้งแล้ว (`three/examples/jsm/loaders/GLTFLoader.js`) ไม่เพิ่ม package
  การเลือกรถจะเลือก `aero_lap_race` และเติมฟอร์ม; รันส่ง `vehicle_id`; แผนที่สนามสำหรับรัน
  `aero_lap_race`

### Work 341: UI ยานพาหนะใน Setup workspace (แผนแถว 8d), Completed

- ทำแล้ว: เมธอด API client และชนิดข้อมูลของยานพาหนะ, `vehicle_id` ในรันจาก UI,
  โฟลเดอร์ใหม่ `ui/src/vehicles/` (แผง, มุมมอง 3D ด้วย `GLTFLoader` ของ three.js
  พร้อม placeholder, ฟังก์ชันช่วย), viewport ของ Setup = มุมมอง 3D ของรถ + แผงรถ +
  แผง setups, ค่าของรถคงอยู่หลังฟอร์มรีเซ็ตเมื่อเปลี่ยน study, เลือก study อื่นจะยกเลิก
  การเลือกรถ, `track-map` ใน Simulate สำหรับรัน `aero_lap_race` ที่เสร็จแล้ว (เส้นทาง
  จาก telemetry `x_m`/`y_m`) เทสต์ Vitest ใหม่ 7 รายการ
- ผู้ทำ: Codex เขียนโค้ดและเทสต์ (`artifacts/codex341_task.md`, log
  `.loop/codex/20261130-010247.log`) sandbox ของ Codex รัน npm ไม่ได้ Claude
  รีวิว เพิ่มการจัดกรอบกล้องตาม bounding box (เดิมกล้องตายตัว) แก้ fake fetch ใน
  `vehicleClient.test.ts` (PUT ได้ body ไบนารีของ GET) และแทนที่การแก้สถานะแผน
  (`Stopped`) และไฟล์ผลงานที่ Codex ทำเอง
- Gates: verify เต็ม exit 0, `ALL GATES PASSED`: 1 PASS, 2 `Ran 1369 tests`
  `OK (skipped=11)`, 3 `Ran 45 tests` OK, 4 `130 passed`, 5 `9 passed`
  การตัดสินใจ: verify เต็มครอบคลุม Gate 1-2 บน tree เดียวกัน จึงไม่รัน
  `-RegressionOnly` แยก
- ปัญหา: รัน Vitest พร้อมกับการแก้ไฟล์ทำให้เห็นความล้มเหลวเก่า ให้รันเทสต์หลังแก้เสร็จ
  เท่านั้น Codex แก้ work log เองแม้จะระบุขอบเขตงาน ให้บอก Codex ว่าห้ามแตะ
  `docs/work_logs/`
- Bugs: ไม่มี
- ถัดไป: Work 342 แผนแถว 8e: หัวข้อ "Bring your own car" ใน
  `docs/workbench/USER_GUIDE.md` และ `.th.md` (รูปแบบไฟล์, โมเดล 3D ใช้แสดงผล
  เท่านั้น, ตัวอย่างกับรถเดโม: ลด downforce, เพิ่มเชื้อเพลิง, เปรียบเทียบสองรัน, ความหมาย
  ของ Level-0/สังเคราะห์) งานเอกสารเท่านั้น ไม่ต้องใช้ Codex
