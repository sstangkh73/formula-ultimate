# ผลงาน Work 305: ตัวรัน `digital_race` และแคตตาล็อกสนามกับคอริดอร์

ต้นฉบับภาษาอังกฤษ: `2026-11-28_305_workbench-digital-race-and-catalogues-result.md`

แผน: `2026-11-28_305_workbench-digital-race-and-catalogues-plan.md`

Status: Completed (ทำบางส่วนของแถวในแผน; `corridor_lap` ถูกบล็อก ดูด้านล่าง)

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/executors.py`: `digital_race_inputs`,
  `run_digital_race_study`, `DIGITAL_RACE_SECTOR_FRACTIONS`,
  `DIGITAL_RACE_TRAFFIC_EVENT`; `EXECUTORS["digital_race"]` รันโมเดลจริงแล้ว
- `src/formula_ultimate/workbench/catalogues.py` (ใหม่): `list_circuits`,
  `list_corridors`
- `src/formula_ultimate/workbench/app.py`: `GET /api/circuits`,
  `GET /api/corridors`
- `src/formula_ultimate/workbench/studies.py`: known limits ใหม่สามข้อของ
  `digital_race` (การแบ่งเซกเตอร์, ตารางเหตุการณ์, hazard ขึ้นกับ pace เท่านั้น)
- `tests/test_workbench_digital_race.py` (ใหม่, 10 เทสต์),
  `tests/test_workbench_catalogues.py` (ใหม่, 5 เทสต์)
- `docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`
  และ `.th.md` (ใหม่, Status: Open)
- `auto-loop-workbench/progress.md` และ `.th.md`

## การตัดสินใจ

- การแมป `digital_race`: สามเซกเตอร์ (0.3, 0.4, 0.3) ใช้อัตราร่วมกัน;
  คำสั่ง pace เดียวสำหรับทุกรอบที่ประกาศ; ตัวคูณความเร็วจากสภาพอากาศทุกเซกเตอร์
  ตั้งแต่รอบ `race_laps // 2`; เหตุการณ์จราจรหนึ่งครั้ง (lap index 1, sector 0)
  ความเสื่อมและความเสียหายเริ่มต้นเป็น 0 สัมประสิทธิ์ hazard ของความเสื่อมและ
  ความเสียหายเป็น 0 เพราะ schema ไม่มีพารามิเตอร์นี้
- การแมปสถานะเหมือน `full_race`: ผลลัพธ์โมเดล `finished`, `failed`
  (reliability, damage, degradation), `depleted` และ `timeout` ให้สถานะ
  `completed`; โมเดล `invalid` ให้สถานะ `invalid`; `DigitalRaceInputError`
  ให้ `invalid` ผ่าน `ModelInputError` ค่า `failure_mode` อยู่ใน `replay`
- Telemetry: จุดที่ 0 คือสถานะเริ่มต้น; จุดที่ *i* คือการจบเหตุการณ์ *i − 1*
  พร้อม pace, ความเร็ว และ lap index ของเหตุการณ์นั้น ระยะทางคือผลรวมสะสมของ
  `executed_distance_m` ซึ่งเป็นวิธีที่โมเดลเพิ่มระยะทาง
- คอริดอร์: polyline มาจาก `integrate_corridor` ของโมเดลเอง ระยะห่างสถานี
  min(2 m, length / 49) ทุกคอริดอร์จึงมีอย่างน้อย 50 จุด วงกลมปิดห่าง 6e-13 m
- ยังไม่ลงทะเบียน `corridor_lap` เพราะเทสต์ที่ commit แล้วยืนยันว่าไม่มีโมเดล
  (รายงานปัญหาด้านบน) ลูปทำรายการถัดไปต่อแทนการหยุด เพราะไม่ขึ้นกับรายการนี้
- ค่าที่วัดไว้สำหรับตัวรัน `corridor_lap` ที่จะทำ: รอบอ้างอิง (throttle 0.3,
  time step 0.005 s) ใช้เวลาจริง 43 s สำหรับเวลาจำลอง 22.1 s และจบ
  `lap_complete` time step 0.01 s จบ DNF `shaft_connection_failure` หลัง 2 ถึง
  4 ก้าว throttle 0.5 หรือ 0.8 ที่ 0.005 s จบ DNF
  `differential_branch_overspeed` ค่าเริ่มต้นคงไว้ที่ค่าอ้างอิง ตำแหน่งรถไม่อยู่ใน
  trace ของแต่ละก้าว ตัวรันจึงต้องสร้างใหม่จาก projection บนเส้นกึ่งกลาง
  (`x = px − e·sin h`, `y = py + e·cos h`) ซึ่งตรงเป๊ะเมื่อ projection ตกภายใน
  chord ระหว่างสถานี

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_digital_race tests.test_workbench_catalogues tests.test_workbench_runs tests.test_workbench_studies tests.test_workbench_health`
   → exit 0, `Ran 51 tests`, `OK`
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 > artifacts/verify305.txt 2>&1`
   → exit 3 (แผนยังไม่ถึง Gate 3) การรันเต็มนี้รวม Gate 1 และ 2 แล้ว
   จึงไม่ได้รัน `-RegressionOnly` ซ้ำแยก
   - Gate 1: `material publication boundary: PASS`
   - Gate 2: `Ran 1220 tests in 660.507s`, `OK (skipped=11)`
   - Gate 3: `Ran 14 tests`, `FAILED (failures=9)` ลดจาก 12 ที่ผ่านใหม่:
     `test_circuits`, `test_corridors`, subtest `digital_race` ของ
     `test_every_study_runs_with_defaults` และที่ผ่านอยู่แล้ว
     (`test_health`, `test_study_schema`, `test_input_validation`,
     `test_run_list_and_persistence`, `test_determinism_and_sensitivity`)
     ยังล้มเหลว: subtest `corridor_lap` (ถูกบล็อก), `test_setups`,
     `test_compare`, `test_sweeps`, `test_optimizer`, `test_assistant`
     (รายการถัดไป)
   - Gate 4 และ 5: ยังไม่ถึง
3. สคริปต์ smoke `artifacts/wb305/smoke.py`: การแข่งค่าเริ่มต้น `finished` ที่เวลา
   จำลอง 3253.7 s (เวลาจริง 4 ms); pace 1.5 กับ degradation 1e-5 /m →
   `failed` (degradation) หลัง 13 รอบ; hazard 1e-3 /s → `failed`
   (reliability); สมดุลพลังงานปิดภายใน 8e-6 J ทุกกรณี

## ข้อจำกัด

- Level-0 เท่านั้น digital race ใช้อัตราของเซกเตอร์แบบสังเคราะห์บนระยะทางแข่ง
  Monaco ที่ประกาศ ไม่ใช่การทำนายเวลาต่อรอบ
- คำสั่ง pace เดียวทุกรอบ ยังไม่เปิดให้ตั้งกลยุทธ์รายรอบ
- `corridor_lap` ยังล้มเหลวด้วย "no model mapping" จนกว่ามนุษย์จะแก้เทสต์ที่ถูกป้องกัน

## งานต่อไป

- Work 306 (หลังมนุษย์ตัดสินใจ): ลงทะเบียนตัวรัน `corridor_lap`
- มิฉะนั้นรายการถัดไปในแผน: setups (บันทึก/แสดงรายการ, เก็บถาวร) และการเปรียบเทียบรัน
