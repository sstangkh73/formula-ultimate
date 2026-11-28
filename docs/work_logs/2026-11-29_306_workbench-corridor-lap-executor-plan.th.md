# แผนงาน Work 306: ตัวรัน `corridor_lap`

ต้นฉบับภาษาอังกฤษ: `2026-11-29_306_workbench-corridor-lap-executor-plan.md`

Status: Completed

เหตุผลที่หยุด: เทสต์ของ implementation ไปถึงโมเดลแล้ว แต่เงื่อนไข zero-gain ที่
กำหนดไว้ไม่ตรงกับ terminal reason ของโมเดลที่ไม่ถูกแก้ไข
(`differential_branch_overspeed` แทน `corridor_departure`) และเทสต์
HTTP/manager ไม่สามารถสร้างไดเรกทอรี `runs` ใน sandbox ได้
(`PermissionError: [WinError 5] Access is denied`)

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1 แถว "304" ส่วน
`corridor_lap` ที่ Work 305 แยกออกไว้ (ดูหัวข้อ "Split" ของ Work 305)

## เป้าหมาย

ให้ไคลเอนต์รันการศึกษา `corridor_lap` ผ่าน HTTP ได้: หนึ่งรอบแบบ closed-loop
ระดับ Level-0 บนคอริดอร์สังเคราะห์ `synthetic_circle_left_r50` โดยพารามิเตอร์ของ
workbench แทนค่าในส่วน `lap` ของ
`config/vehicle/integrated_level0_lap_gate_v1.json` ผลการรันรายงานเวลาต่อรอบ
เส้นทางรถ (`x_m`, `y_m`) ค่าคลาดเคลื่อนด้านข้าง ระยะยุบตัวของช่วงล่าง และ
energy residual

## การปลดล็อก

เทสต์ `tests/test_workbench_runs.py::ObservableFailureTests::test_unmapped_study_fails_with_message`
ไม่ได้อิงการศึกษา `corridor_lap` จริงอีกแล้ว เซสชันของเจ้าของโครงการแก้ไว้ใน
commit `3327812` ให้ฉีดตัวแทน `not_mapped` ของตัวเอง (บันทึกการอนุญาตไว้ใน
`a2c69f5`) งานนี้ไม่แก้เทสต์นั้น และปิดรายงานปัญหา
`docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`

## ขอบเขต

- `src/formula_ultimate/workbench/executors.py`:
  - `corridor_lap_inputs(parameters, seed)` โหลดลำดับโมเดลแบบเดียวกับ
    `scripts/experiments/run_integrated_lap_gate.py` (controller, linkage,
    sprung-body vertical, transient, coupled planar, differential,
    architecture variant, support gate, powertrain) นำพารามิเตอร์ทั้งแปดตัวใน
    schema ไปแทนค่าในส่วน `lap` ของสำเนา config ดิบ แล้วคืน `config`,
    `vertical` (`linkage.transformed_vertical`), `powertrain` และ `corridor`
  - `run_corridor_lap_study` เรียก `run_integrated_lap_gate(...,
    sample_stride=1)` โดย `IntegratedLapGateError` → `ModelInputError`
    (`invalid`) ถ้าโมเดลให้ `status == "failed"` (energy residual เกิน
    tolerance) หรือ `outcome == "invalid"` → workbench `invalid` พร้อม
    terminal reason ส่วน `DNF` → `completed` outcome `DNF` reason = terminal
    reason และ `finished` → `completed`
  - Telemetry: ตัวอย่างที่ 0 ที่ t = 0 (ตำแหน่งเริ่มจากจุดเริ่มคอริดอร์บวก
    lateral offset เริ่มต้น เหมือนที่โมเดลคำนวณ) จากนั้นหนึ่งตัวอย่างต่อหนึ่ง
    step ที่เวลาสิ้นสุด step ช่องข้อมูล: `x_m`, `y_m` (ตำแหน่งรถ = จุดฉายบน
    centreline + cross-track error × normal ด้านซ้ายของ desired heading),
    `speed_mps` (ระยะทางเชิงพื้นที่ของ step / time step; ตัวอย่างที่ 0 ใช้ค่า
    ของ step แรก), `progress_m`, `cross_track_error_m`, `applied_steer_rad`,
    `maximum_abs_suspension_travel_m` (ทุก contact), `minimum_normal_load_n`,
    `total_global_relative_energy_residual`
  - Metrics: หกค่าตาม schema (`lap_time_s` เฉพาะเมื่อจบรอบ มิฉะนั้นเป็น
    `null`) บวก `credited_progress_m`, `minimum_actual_normal_load_n`
  - Replay และ residuals: model version, protocol, corridor, time step,
    timeout, `result_sha256` ของโมเดล, จำนวน step, terminal reason,
    sample stride; energy residual และ tolerance, progress-spatial residual,
    residual การปิดรอบ
  - `EXECUTORS["corridor_lap"] = run_corridor_lap_study`
- `tests/test_workbench_corridor_lap.py` (ใหม่) เทสต์ HTTP ข้ามเมื่อไม่มี FastAPI
- ผลงานสองภาษา progress และสถานะรายงานปัญหา

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_corridor_lap -v`
2. `python -m unittest tests.test_workbench_runs tests.test_workbench_studies tests.test_workbench_digital_race tests.test_workbench_catalogues -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` แล้วบันทึกผลแต่ละ gate

## เกณฑ์ความสำเร็จ

- เทสต์ใหม่ผ่าน Gate 1 และ 2 ผ่าน
- Gate 3: subtest `corridor_lap` ของ `test_every_study_runs_with_defaults`
  และ `test_telemetry` ผ่าน

## การทดสอบเพื่อหักล้าง

- รอบค่าเริ่มต้นจบรอบ และเวลาต่อรอบตรงกับหลักฐานอ้างอิงของสคริปต์ (ประมาณ
  22.1 s) โดย energy residual ≤ 1e-3
- เส้นทางปิด: ตัวอย่างสุดท้ายห่างจากตัวอย่างแรกไม่เกิน 0.5 m
- heading gain และ cross-track gain เป็นศูนย์ให้ DNF `corridor_departure`
  ไม่ใช่รอบที่จบ และ `lap_time_s` เป็น `null`
- timeout สั้นให้ DNF `timeout`

## ความเสี่ยง

- การรันค่าเริ่มต้นใช้เวลาจริงประมาณ 43 s ขีดจำกัดการรอของ acceptance คือ
  300 s การ sweep และ optimizer บนการศึกษานี้จะช้า บันทึกเป็นข้อจำกัด
- seed ถูกบันทึกแต่โมเดลเป็นแบบ deterministic ดังนั้น seed ต่างกันให้ผลโมเดล
  เหมือนกัน

## สิ่งที่ไม่ทำ

- ไม่แก้โมเดลฟิสิกส์หรือ simulation ไม่เพิ่มคอริดอร์อื่นใน schema (corridor id
  ตายตัว) ไม่ทำงาน UI
