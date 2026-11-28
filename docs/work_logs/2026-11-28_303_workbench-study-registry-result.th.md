# ผลงาน Work 303: ทะเบียนการศึกษา (study registry) และสคีมาพารามิเตอร์ของ Workbench

ต้นฉบับภาษาอังกฤษ: `2026-11-28_303_workbench-study-registry-result.md`

แผน: `2026-11-28_303_workbench-study-registry-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/studies.py` (ใหม่): `ParameterSpec`,
  `MetricSpec`, `StudySpec`, ทะเบียน `STUDIES` ที่มี `full_race`,
  `digital_race`, `corridor_lap`; `get_study`, `list_studies`,
  `resolve_parameters`, `ParameterValidationError`, `full_race_inputs`
- `src/formula_ultimate/workbench/app.py`: `GET /api/studies` และ
  `GET /api/studies/{study_id}` (id ที่ไม่รู้จัก → 404)
- `tests/test_workbench_studies.py` (ใหม่): 15 test (คุณสมบัติคงที่ของทะเบียน,
  การ resolve และการปฏิเสธพารามิเตอร์, การแมป `full_race` ที่รันโมเดลจริง,
  route HTTP; คลาส HTTP ข้ามเมื่อไม่มี FastAPI)

## การตัดสินใจ

- ทะเบียนเป็นข้อมูลล้วนที่ไม่ import FastAPI หรือฟิสิกส์ CI (มีแค่ numpy)
  จึงทดสอบได้ `full_race_inputs` import ฟิสิกส์เมื่อถูกเรียกเท่านั้น และสร้าง
  `RaceVehicle` กับ `RaceControl` ผ่าน constructor สาธารณะ ข้อผิดพลาดของ
  อินพุตโมเดลถูกส่งต่อโดยไม่แก้ run manager จึงบันทึกเป็นการรัน `invalid`
  ได้แทนที่จะซ่อนไว้
- `resolve_parameters` ไม่ clamp ค่าเลย ชื่อที่ไม่รู้จัก, ค่าที่ไม่ใช่ตัวเลข
  (รวมถึง boolean), ค่าที่ไม่ finite และค่านอกขอบเขต จะ raise
  `ParameterValidationError` พร้อมชื่อพารามิเตอร์
- สนามของ `full_race` ตรึงไว้ที่ `monaco_2026` เพราะสัญญากำหนดให้พารามิเตอร์
  เป็นตัวเลข ระบุไว้ใน `known_limits`
- ขอบเขต `derating_start_temperature_k` [320, 380] K และ
  `failure_temperature_k` [385, 450] K ไม่ซ้อนกัน จึงไม่มีชุดค่าในขอบเขตใด
  ที่ละเมิดกฎ `derating < failure` ของโมเดล
- `initial_temperature_k` ใช้ค่าเดียวกับ `ambient_temperature_k` (พารามิเตอร์เดียว)
- `digital_race` และ `corridor_lap` ได้สคีมาในงานนี้ การแมปไปยังโมเดล
  (การแบ่ง sector, เหตุการณ์สภาพอากาศและการจราจร, การเลือก corridor)
  เป็นงาน Work 304 และสคีมาอาจปรับในงานนั้น
- พบระหว่างทดสอบ: `dataclasses.asdict` คงชนิด tuple ไว้ `to_dict` จึงแปลง
  `metrics` และ `parameters` เป็น list พบก่อน commit จึงไม่ต้องเขียน
  problem report

## คำสั่งและผล

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python artifacts/workbench_proto/proto_full_race.py` | 0 | ค่า default `finished` ที่ 3371.3 s ใช้เวลา 0.16 s |
| `python -m unittest tests.test_workbench_studies -v` | 0 | `Ran 15 tests`, `OK` |
| `python -m unittest auto-loop-workbench/acceptance/test_workbench_api.py -k test_study_schema` | 0 | `Ran 1 test`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 `Ran 1189 tests`, `OK (skipped=11)`; Gate 3 FAIL ตามคาด: `test_health` และ `test_study_schema` ผ่าน, `Ran 14 tests`, `FAILED (failures=19)` เพราะยังไม่มี endpoint run, setup, sweep, optimizer, assistant, circuit และ corridor จำนวน failure เพิ่มจาก 16 เพราะ test ผ่าน `/api/studies` ไปได้แล้วและนับ failure รายตัวย่อย (subtest); Gate 4 และ 5 ยังไม่ถึง |

## ข้อจำกัด

- เป็นผล Level-0 เท่านั้น ค่า default เป็นรถทั่วไป ไม่ใช่ข้อมูลที่วัดจริง
- `CIRCUIT_CATALOG_PATH` อิงตำแหน่งใน source checkout ยังไม่รองรับการติดตั้ง
  แบบ wheel
- ยังไม่มี endpoint การรัน test ส่วนใหญ่ของ Gate 3 จึงยังล้มเหลว

## งานต่อไป

- Work 304: run manager (thread pool, สถานะ, การเก็บถาวร, `result_sha256`,
  telemetry แบบ downsample, ความล้มเหลวที่สังเกตได้) สำหรับ `full_race`
