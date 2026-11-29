# ผลงาน Work 340: API ยานพาหนะและรถเดโม (แถวแผน 8c)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_340_vehicles-api-demo-car-result.md`

แผน: `2026-11-29_340_vehicles-api-demo-car-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- ไฟล์ใหม่ `src/formula_ultimate/workbench/vehicles.py`: `VehicleStore`
  (`<data_dir>/vehicles/<id>/vehicle.json` และ `model.glb`, มี thread lock,
  คำนวณ SHA-256 ของโมเดลครั้งเดียวตอนโหลดและตอนอัปโหลด), `validate_vehicle_file`
  (ข้อความ error ขึ้นต้นด้วยชื่อฟิลด์), `validate_glb` (header, version 2, ความยาว,
  chunk แรกเป็น JSON, จำกัด 25 MiB; ข้อความขึ้นต้นด้วย `glb:`), `vehicle_sha256`,
  `DEMO_VEHICLE` ในตัว (ตรวจผ่าน `resolve_parameters`), `BuiltinVehicleError`
- ไฟล์ใหม่ `src/formula_ultimate/workbench/demo_model.py`: `build_demo_vehicle_glb()`
  สร้างรถล้อเปิดแบบ low-poly เป็น binary glTF 2.0 ด้วย Python ล้วนแบบ deterministic
  (chassis, nose, cockpit, ปีกหน้าและปีกหลัง, ล้อ 16 segment สี่ล้อ; 9 mesh, 2 material,
  normal แบบ flat, 29 520 ไบต์) และ CLI `--output`
- ไฟล์ใหม่ `scripts/make_demo_vehicle_glb.py`: เขียน `.glb` ของรถเดโม
  (ค่าเริ่มต้น `artifacts/demo_vehicle.glb`)
- `src/formula_ultimate/workbench/runs.py`: `submit(..., vehicle=None)`; record มี
  `vehicle_id` และ `vehicle_name` (null เมื่อไม่มียานพาหนะ รวมถึง record เก่าที่โหลดกลับ);
  `replay` มี `vehicle_id` และ `vehicle_sha256` เมื่อใช้ยานพาหนะ; `list()` มีทั้งสองฟิลด์
  `result_sha256` ไม่เปลี่ยน
- `src/formula_ultimate/workbench/app.py`: `GET/POST /api/vehicles`,
  `GET /api/vehicles/{id}`, `GET .../export`, `PUT/GET .../model`,
  `DELETE /api/vehicles/{id}`; `POST /api/runs` รับ `vehicle_id` (พารามิเตอร์ของยานพาหนะ
  เป็นฐาน พารามิเตอร์ในคำขอทับค่า; 404 เมื่อไม่รู้จักยานพาหนะ; 422 ระบุ `vehicle_id`
  เมื่อ study ไม่ตรง)
- `src/formula_ultimate/workbench/tools.py`: เครื่องมือยานพาหนะเจ็ดตัว
  (`list_vehicles`, `get_vehicle`, `import_vehicle`, `export_vehicle`,
  `delete_vehicle`, `get_vehicle_model_info` (ขนาดและ hash ไม่ส่งไบต์),
  `upload_vehicle_model` (base64)); `start_run` รับ `vehicle_id`
- ไฟล์ใหม่ `tests/test_workbench_vehicles_store.py` (18 เทสต์ ข้ามเมื่อไม่มี FastAPI/httpx)

## การตัดสินใจ

- `.glb` ของรถเดโมสร้างในหน่วยความจำเมื่อใช้ครั้งแรก แทนการ commit ไฟล์ไบนารี;
  สคริปต์เขียนไบต์เดียวกันออกมาเพื่อตรวจดู
- ไฟล์ยานพาหนะปฏิเสธคีย์ระดับบนที่ไม่รู้จัก (ระบุชื่อคีย์) เพื่อไม่ให้คำพิมพ์ผิดอย่าง
  `paramters` ถูกละเลยเงียบ ๆ
- โมเดล 3D ไม่เข้า `result_sha256`; id และ hash ของยานพาหนะบันทึกใน `replay`
  เพื่อ replay แบบ deterministic
- ค่าของรถเดโมเป็นค่าสังเคราะห์ทั่วไป (750 kg, CdA 1.1 m^2, ClA 3.0 m^2, mu 1.6,
  400 kW, เชื้อเพลิง 50 L, 10 รอบ)

## การรีวิว

Codex เขียน implementation แรก (`artifacts/codex340_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-235218.log`) การรีวิวของ Claude พบ:
(1) บั๊กเรขาคณิต: หน้าของกล่องเป็นรูปโบว์ไท (สามเหลี่ยมสองรูปซ้อนกันต่อหน้า ขาดครึ่งหน้า
ทิศ winding ปนกัน); (2) run ที่มียานพาหนะแต่ไม่มีคีย์ `parameters` ใช้ค่าเริ่มต้นของ study
แทนค่าของยานพาหนะ; (3) ไม่มี lock, อ่านและ hash โมเดลใหม่ทุกครั้งที่ `get`, ใช้ dict
พารามิเตอร์ร่วมกัน; (4) โค้ดบรรทัดเดียวคั่นด้วย `;` และเทสต์บางที่เขียนลงใน repository
Codex แก้ทั้งหมดตาม `artifacts/codex340_fix.md` (log
`auto-loop-workbench/.loop/codex/20261130-000049.log`) จากนั้น Claude ลบเนื้อฟังก์ชัน
hash ที่ซ้ำและการค้นหาที่ไม่จำเป็น และพิสูจน์ว่าเทสต์เรขาคณิตใหม่ล้มเหลวกับ `_box` รุ่นแรก
(`python artifacts/prove340.py` → `AssertionError: -1.0 != 1.0`, `OLD_BOX_FAILS`)
ข้อบกพร่องเหล่านี้ไม่เคยถูก commit จึงไม่มี problem report

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python -m unittest tests.test_workbench_vehicles_store` | 0 | `Ran 18 tests`, `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -p "test_workbench_vehicles.py"` | 0 | `Ran 22 tests`, `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -p "test_workbench_ai_tools.py"` | 0 | `Ran 7 tests`, `OK` |
| `python -m unittest tests.test_workbench_vehicles_store tests.test_workbench_runs tests.test_workbench_chat tests.test_workbench_aero_lap_study` | 0 | `Ran 60 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (`artifacts/verify340.txt`) | 5 | Gate 1 PASS; Gate 2 `Ran 1369 tests` `OK (skipped=11)`; Gate 3 `Ran 45 tests` `OK`; Gate 4 build OK, `Tests 121 passed (121)`; Gate 5 `7 passed`, `2 failed` (ทั้งคู่ใน `vehicle.spec.ts`: ยังไม่มี `vehicle-select` / `vehicle-import-file` แถวแผน 8d) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | หลังเขียนเอกสาร: Gate 1 PASS; Gate 2 `Ran 1369 tests` `OK (skipped=11)` |

## ข้อจำกัด

- Level-0 เท่านั้น: ค่าของยานพาหนะเป็นค่าสังเคราะห์; โมเดลและสนามไม่ใช่รถหรือสนามจริง
  โมเดล 3D ใช้แสดงผลเท่านั้น
- `validate_glb` ตรวจเฉพาะ header ของ GLB และชนิดของ chunk แรก ไม่ตรวจ schema glTF
  ทั้งหมดของไฟล์ที่อัปโหลด
- ยังไม่ได้สร้าง UI ยานพาหนะ (แถว 8d) และคู่มือ (แถว 8e) จึงทำให้ Gate 5 ล้มเหลวในเทสต์
  e2e ยานพาหนะสองเทสต์

## งานต่อเนื่อง

- Work 341 แถวแผน 8d: UI ยานพาหนะใน Setup workspace (`vehicle-select`,
  `vehicle-name`, `vehicle-3d` ด้วย `GLTFLoader` จาก `three` ที่ติดตั้งแล้ว,
  `vehicle-import-file`, `vehicle-model-file`, `vehicle-export`), run ส่ง `vehicle_id`,
  แผนที่สนามสำหรับ run ของ `aero_lap_race`
