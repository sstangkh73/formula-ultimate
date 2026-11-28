# ผลงาน Work 306: ตัวรัน `corridor_lap`

ต้นฉบับภาษาอังกฤษ: `2026-11-29_306_workbench-corridor-lap-executor-result.md`

แผน: `2026-11-29_306_workbench-corridor-lap-executor-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/executors.py`: ค่าคงที่ `CORRIDOR_LAP_*`,
  `_corridor_lap_static_chain()` (โหลดลำดับโมเดลแบบแคช เหมือน
  `scripts/experiments/run_integrated_lap_gate.py`), `corridor_lap_inputs`,
  `run_corridor_lap_study` และ `EXECUTORS["corridor_lap"]` ชี้ไปที่ตัวรันนี้แล้ว
  (ยังคง `_not_mapped` ไว้สำหรับเส้นทางตัวแทน)
- `tests/test_workbench_corridor_lap.py` (ใหม่ 7 เทสต์ เทสต์ HTTP ข้ามเมื่อไม่มี FastAPI)
- `docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`
  และ `.th.md`: `Status: Resolved` และเพิ่มหัวข้อการแก้ไขต่อท้าย
- แผนและผลงานนี้ (อังกฤษและไทย), `auto-loop-workbench/progress.md` และ
  `progress.th.md`

## การตัดสินใจ

- คอริดอร์กำหนดเป็น `synthetic_circle_left_r50` (คอริดอร์อ้างอิงของ config)
  พารามิเตอร์แปดตัวใน schema แทนค่าในส่วน `lap` ของสำเนา
  `config/vehicle/integrated_level0_lap_gate_v1.json` และให้ตัวโหลดของโมเดลตรวจ
  ความถูกต้องเอง (`IntegratedLapGateError` → `invalid`)
- `sample_stride=1` telemetry จึงมีหนึ่งตัวอย่างต่อ step บวกตัวอย่างเริ่มที่ t = 0
  run manager ลดจำนวนจุดเหลือ ≤ 5000 (รอบค่าเริ่มต้นประมาณ 4420 step)
- ตำแหน่งรถ = จุดฉายบน centreline + cross-track error × normal ด้านซ้ายของ
  desired heading ความเร็ว = ระยะทางเชิงพื้นที่ของ step / time step
- โมเดลให้ `status == "failed"` (energy residual เกิน tolerance) หรือ outcome
  `invalid` → workbench `invalid` พร้อม terminal reason และตัวเลข residual
  `DNF` → `completed` outcome `DNF` และ `lap_time_s` มีค่าเมื่อจบรอบเท่านั้น
- seed ถูกบันทึกแต่โมเดลเป็น deterministic (`replay.deterministic_model = true`)
- การแก้หลังรีวิว: สเปก (ของ Claude) คาดว่า gain เป็นศูนย์จะให้
  `corridor_departure` แต่โมเดลรายงาน DNF `differential_branch_overspeed`
  เทสต์จึงยืนยันว่าเป็น DNF ที่ไม่จบรอบ และบันทึกเหตุผลที่สังเกตได้ แทนการตรึงเหตุผล
  ที่โมเดลไม่ได้ให้
- การแก้หลังรีวิว: เทสต์ HTTP ยอมรับ 201 หรือ 202 ตามสัญญา
- Codex เขียนผลงานแบบ `Stopped` และตั้งแผนเป็น `Stopped` เพราะ sandbox ของมัน
  เขียนไดเรกทอรี run ไม่ได้ ไฟล์เหล่านั้นถูกลบและคืนแผนเป็น `In progress`
  ทุกอย่างผ่านเมื่อรันนอก sandbox (ด้านล่าง)

## คำสั่งและผลลัพธ์

1. `python -m unittest tests.test_workbench_corridor_lap -v` → exit 0,
   `Ran 7 tests in 50.213s`, `OK`
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (ก่อนเปลี่ยน เพื่อตรวจ verify ที่ล้มก่อนหน้า) → exit 0, `Ran 1233 tests`,
   `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (หลังเปลี่ยน) → exit 3
   Gate 1 PASS, Gate 2 PASS (`Ran 1240 tests in 576.505s`, `OK (skipped=11)`)
   Gate 3 FAIL ตามคาด (`Ran 14 tests`, `failures=7` ลดจาก 9) ความล้มเหลวที่เหลือ
   ทั้งหมดเป็น 404 จาก endpoint ของงานถัดไป (`test_setups`, `test_compare`,
   `test_sweeps` ×3, `test_optimizer`, `test_assistant`) subtest `corridor_lap`
   ของ `test_every_study_runs_with_defaults` และ `test_telemetry` ผ่าน
   ยังไม่ถึง Gate 4 และ 5

หลักฐานรอบค่าเริ่มต้น: completed / finished / `lap_complete` เวลาต่อรอบอยู่ระหว่าง
20 ถึง 25 s (อ้างอิงประมาณ 22.1 s) relative energy residual สูงสุด ≤ 1e-3
เส้นทางปิดภายใน 0.5 m

## verify ที่ล้มก่อนหน้า

`.loop/last-verify.txt` (01:16) แสดง `test_bridge_has_quota_exit_code` ล้มด้วย
`/bin/bash: C:\...\codex.sh: No such file or directory` แต่ไฟล์มีอยู่ และเทสต์ผ่าน
ใน verify ทั้งสองรอบด้านบน ข้อความชี้ว่าใน environment ของ runner ครั้งนั้น `bash`
ชี้ไปยังตัวเรียกที่อ่าน path ของ Windows ไม่ได้ (เช่น `bash.exe` ของ WSL) ทำซ้ำ
ไม่ได้ จึงไม่เปิดรายงานบั๊ก บันทึกไว้ใน progress.md

## ข้อจำกัด

- เป็นรอบสังเคราะห์ Level-0 เท่านั้น ไม่มี centreline ของสนามจริง มีคอริดอร์เดียว
- การรันค่าเริ่มต้นใช้เวลาจริงประมาณ 40 s การ sweep และ optimizer บน
  `corridor_lap` จึงช้า
- seed ไม่มีผลต่อผลลัพธ์ของโมเดล

## งานต่อ

- รายการถัดไปในแผน: setups (บันทึก/แสดงรายการ, เก็บถาวร) และการเปรียบเทียบรัน
  (`POST/GET /api/setups`, `GET /api/compare`) เป็น Work 308
