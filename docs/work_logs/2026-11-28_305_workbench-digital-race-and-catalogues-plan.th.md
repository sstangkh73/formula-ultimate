# แผนงาน Work 305: ตัวรัน `digital_race` และแคตตาล็อกสนามกับคอริดอร์

ต้นฉบับภาษาอังกฤษ: `2026-11-28_305_workbench-digital-race-and-catalogues-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1 แถว "304"
(การศึกษา `digital_race` และ `corridor_lap`, `/api/circuits`,
`/api/corridors`) งานนี้ทำเพียงบางส่วนของแถวนั้น ดูหัวข้อ "การแบ่งงาน"

## เป้าหมาย

ให้ไคลเอนต์รันการศึกษา `digital_race` ผ่าน HTTP และอ่านค่า metrics,
ข้อมูล replay, hash และ telemetry ได้ ให้ดึงรายการสนาม 10 แห่งในแคตตาล็อก
และคอริดอร์สังเคราะห์เป็น polyline ที่ UI วาดได้

## การแบ่งงาน

ตัวรัน `corridor_lap` ถูกแยกออกจากงานนี้โดยตั้งใจ เทสต์ที่ commit แล้ว
`tests/test_workbench_runs.py::ObservableFailureTests::test_unmapped_study_fails_with_message`
(Work 304) ยืนยันว่าการรัน `corridor_lap` ต้องล้มเหลวด้วยข้อความ
"no model mapping" ถ้าเชื่อมการศึกษานี้กับโมเดล Gate 2 จะล้มเหลว
ลูปห้ามแก้ไฟล์เทสต์ที่อยู่ใน git แล้ว จึงต้องให้มนุษย์ตัดสินใจ คำถามถูกบันทึกใน
`auto-loop-workbench/progress.md` (หัวข้อ "Needs a human decision") และในรายงานปัญหา
`docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`
ลูปไม่ถูกหยุด เพราะรายการที่เหลือในแผนไม่ขึ้นกับ `corridor_lap`
การหยุดจะทำให้งบรอบการทำงานว่างเปล่า ส่วนเรขาคณิตคอริดอร์
(`/api/corridors`) ไม่ขึ้นกับเทสต์นั้น จึงอยู่ในขอบเขต

## ขอบเขต

- `src/formula_ultimate/workbench/executors.py`: `run_digital_race_study`
  สร้าง `DigitalRaceScenario` บนสนามที่กำหนดตายตัว (`monaco_2026`):
  สามเซกเตอร์ (lap fraction 0.3, 0.4, 0.3) ใช้ความเร็วฐาน พลังงาน
  อัตราเสื่อมและอัตราความเสียหายจาก schema ร่วมกัน; `LapStrategyCommand`
  หนึ่งคำสั่งต่อหนึ่งรอบที่ประกาศ ใช้ pace factor จาก schema; สภาพอากาศที่มี
  `weather_speed_multiplier` ทุกเซกเตอร์ตั้งแต่รอบ `race_laps // 2`
  เป็นต้นไป; เหตุการณ์จราจรหนึ่งครั้ง (lap index 1, sector 0) ด้วย
  `traffic_delay_s` ค่าสัมประสิทธิ์ hazard ของความเสื่อมและความเสียหายเป็น 0
  (ไม่มีใน schema) และค่าเริ่มต้นของความเสื่อมและความเสียหายเป็น 0
  `DigitalRaceInputError` → `ModelInputError` (`invalid`) ผลลัพธ์โมเดล
  `invalid` → สถานะ `invalid` พร้อมเหตุผล ผลลัพธ์อื่น (`finished`, `failed`,
  `depleted`, `timeout`) → สถานะ `completed`
  Telemetry: หนึ่งจุดที่ t = 0 บวกหนึ่งจุดต่อการจบแต่ละเหตุการณ์ (zero-order
  hold ของปริมาณในเหตุการณ์) ช่องสัญญาณ: `distance_m`, `speed_mps`
  (ความเร็วเดินทางจริงของเหตุการณ์), `remaining_energy_j`, `degradation`,
  `damage`, `pace_factor`, `lap_index`, `energy_accounting_residual_j`
  Metrics: `race_time_s` มีค่าเมื่อจบการแข่งเท่านั้น มิฉะนั้นเป็น `null`
- `src/formula_ultimate/workbench/catalogues.py` (ใหม่): `list_circuits()`
  จาก `config/circuits/real_circuits_v1.json` ผ่าน `load_circuit_catalog`;
  `list_corridors()` จาก
  `config/circuits/closed_loop_controller_corridors_v1.json` ผ่าน
  `load_corridors` และ `integrate_corridor` (เลือกระยะห่างสถานีให้ทุกคอริดอร์
  มีอย่างน้อย 50 จุด) แต่ละคอริดอร์มี `corridor_id`, `circuit_id`,
  `closed_loop`, `length_m`, `points` (`[x_m, y_m]`), `closure_gap_m`,
  ขอบเขตความกว้าง และหมายเหตุหลักฐาน ไม่มีข้อมูลวัสดุ
- `src/formula_ultimate/workbench/app.py`: `GET /api/circuits`,
  `GET /api/corridors`
- `src/formula_ultimate/workbench/studies.py`: known limits ของ
  `digital_race` ระบุการแบ่งเซกเตอร์และตารางเหตุการณ์ที่กำหนดตายตัว
- `tests/test_workbench_digital_race.py` และ
  `tests/test_workbench_catalogues.py` (ใหม่) เทสต์ HTTP ข้ามเมื่อไม่มี FastAPI

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_digital_race tests.test_workbench_catalogues -v`
2. `python -m unittest tests.test_workbench_runs tests.test_workbench_studies tests.test_workbench_health -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; บันทึกผลแต่ละ gate

## เกณฑ์ความสำเร็จ

- เทสต์ใหม่ผ่าน; Gate 1 และ 2 ผ่าน
- Gate 3: `test_circuits`, `test_corridors` และ subtest `digital_race` ของ
  `test_every_study_runs_with_defaults` ผ่าน subtest ของ `corridor_lap`
  ยังล้มเหลว (ถูกบล็อก ดู "การแบ่งงาน")

## การทดสอบเพื่อหักล้าง

- พารามิเตอร์และ seed เดียวกันให้ hash เดียวกัน; seed ต่างกันเมื่อ hazard
  ไม่เป็นศูนย์ให้ผลจากลำดับการสุ่มความน่าเชื่อถือต่างกัน
- pace สูงกับอัตราสึกหรอสูงจบด้วย outcome `failed` (degradation หรือ damage)
  ไม่ใช่ `finished` และ `race_time_s` เป็น `null`
- พลังงานปิดสมดุล: ใช้ไป + เหลือ = เริ่มต้น ภายใน 1e-3 J

## ความเสี่ยง

- กลยุทธ์ digital race มี 78 คำสั่งรอบ การใช้ pace factor เดียวทุกรอบซ่อน
  กลยุทธ์รายรอบไว้ บันทึกเป็นข้อจำกัดที่ทราบ

## สิ่งที่ไม่ทำ

- ไม่มีตัวรัน `corridor_lap` (ถูกบล็อก) ไม่เปลี่ยนโมเดลฟิสิกส์ ไม่มีเรขาคณิต
  เส้นกึ่งกลางของสนามจริง
