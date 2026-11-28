# ผลงาน Work 308: Setup และการเปรียบเทียบการรัน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_308_workbench-setups-and-compare-result.md`

แผน: `2026-11-29_308_workbench-setups-and-compare-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/setups.py` (ใหม่): `SetupStore`,
  `SetupValidationError` setup เก็บใน `<data_dir>/setups/<setup_id>.json`
  เขียนแบบ atomic หลังตรวจครบทุกอย่าง โหลดใหม่เมื่อเริ่ม (ข้ามไฟล์เสีย)
  พารามิเตอร์ resolve พร้อมค่า default และไม่ clamp
- `src/formula_ultimate/workbench/compare.py` (ใหม่): `compare_runs`,
  `CompareError`, `MAX_COMPARE_RUNS = 10` metric (มี `unit`, `direction`)
  และพารามิเตอร์ (มี `unit`) แต่ละตัวมี `values` และ `delta_from_first`
  ค่าที่ไม่ใช่ตัวเลข ไม่จำกัด หรือเป็น boolean กลายเป็น `null` delta ที่มีฝั่งใด
  เป็น `null` จะเป็น `null` ไม่ใช่ 0
- `src/formula_ultimate/workbench/app.py`: `POST /api/setups` (201),
  `GET /api/setups`, `GET /api/setups/{id}`, `GET /api/compare?run_ids=...`
- `tests/test_workbench_setups_compare.py` (ใหม่ 6 เทสต์ เทสต์ HTTP ข้ามเมื่อ
  ไม่มี FastAPI)
- `docs/problem_reports/2026-11-29_308_bridge-test-resolves-wsl-bash.md`
  และ `.th.md` (ใหม่ Status: Open)
- ผลงานนี้ แผน (สถานะ) `auto-loop-workbench/progress.md` และ `progress.th.md`

## การตัดสินใจ

- compare ต้องมี 2 ถึง 10 การรันของการศึกษาเดียวกัน การศึกษาปนกัน → 422 เพราะ
  metric ต่างการศึกษาเทียบกันไม่ได้ การรันที่ไม่รู้จัก → 404
- ผล compare มี `study_id`, `claim_level`, `primary_metric`, `run_ids`,
  `statuses` และ `outcomes` ด้วย เพื่อให้ UI ติดป้าย Level-0 และแสดงการรันที่
  ยังไม่จบ
- ชื่อ setup ถูกตัดช่องว่างหัวท้ายและจำกัด 200 อักขระ
- ความล้มของเทสต์ bridge ใน verify ของ runner เป็นข้อบกพร่องในเทสต์ที่ได้รับการ
  ป้องกัน (`dbb2904`, Work 307) วินิจฉัยและรายงานแล้ว แต่ไม่ได้แก้

## ผู้ทำ

Codex เขียน `setups.py`, `compare.py`, route และเทสต์ตาม
`artifacts/codex308_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-015129.log`; 4 จาก 6 เทสต์ "not run"
ใน sandbox เพราะ `PermissionError` ตอนสร้าง temp dir) Claude รีวิวด้วย
`git diff` เพิ่ม assertion (delta เมื่อค่าหลังเป็น `null`, จำนวน metric ที่เทียบได้
มากกว่าศูนย์, ค่าพารามิเตอร์, 422 เมื่อการศึกษาปนกันผ่าน HTTP) เพิ่ม docstring
ของโมดูล ลบ import ที่ไม่ใช้ และเขียนเอกสาร

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python -m unittest tests.test_workbench_setups_compare -v` | 0 | `Ran 6 tests`, `OK` |
| `python -m unittest tests.test_workbench_setups_compare tests.test_workbench_runs tests.test_workbench_studies` | 0 | `Ran 37 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (ผลใน `artifacts/verify308.txt`) | 3 | Gate 1 PASS; Gate 2 `Ran 1246 tests`, `OK (skipped=11)`; Gate 3 `Ran 14 tests`, `FAILED (failures=5)` |

verify เต็มรวม Gate 1 และ 2 จึงใช้แทนการรัน `-RegressionOnly` ได้ Gate 3:
`test_setups` และ `test_compare` ผ่านแล้ว (failures ลดจาก 7 เป็น 5) ที่เหลือคือ
`test_sweeps` (3 รวม subtest), `test_optimizer` และ `test_assistant` ซึ่งเป็นงาน
ในแผนลำดับถัดไป ยังไม่ถึง Gate 4 และ 5

## ข้อจำกัด

- ยังไม่มีการแก้ เปลี่ยนชื่อ หรือลบ setup (การ duplicate/rename ใน UI ตามแผนอาจ
  ต้องใช้ใน Work 315)
- compare ใช้ metric ที่เก็บไว้ ไม่รันใหม่ ค่าทั้งหมดยังเป็น Level-0
- รายงานเทสต์ bridge ที่ยังเปิดอยู่หมายความว่า Gate 2 ยังล้มเมื่อ runner รัน verify
  โดยมี `bash` ของ WSL อยู่ต้น `PATH`

## งานต่อไป

- รายการถัดไปในแผน: parameter sweep แบบ 1D และ 2D พร้อมขีดจำกัด grid (Work 309)
- เจ้าของ: แก้ `tests/test_workbench_loop_failover.py::CodexBridgeTest` หรือ
  `PATH` ของ runner (ดูรายงานปัญหา)
