# รายงานปัญหา: เทสต์ของ Run Manager ล็อก `corridor_lap` ให้เป็นการศึกษาที่ไม่มีโมเดล

ต้นฉบับภาษาอังกฤษ: `2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`

Status: Resolved (Work 306; เซสชันของเจ้าของแก้เทสต์ใน `3327812`)

## ปัญหา

`tests/test_workbench_runs.py::ObservableFailureTests::test_unmapped_study_fails_with_message`
รันการศึกษา `corridor_lap` จริงผ่าน executors ค่าเริ่มต้น และยืนยันว่า:

```python
run = manager.wait(manager.submit("corridor_lap", {}, 0)["run_id"])
self.assertEqual(run["status"], "failed")
self.assertIn("no model mapping", run["error"])
```

เทสต์นี้ตรึงสถานะชั่วคราวของ Work 304 ให้เป็นพฤติกรรมถาวร แผน
(`docs/plans/workbench_ui_v1/PLAN.md`, Phase 1) และสัญญา Gate 3
(`auto-loop-workbench/GOAL.md`) กำหนดให้ `corridor_lap` ต้องรันจนเสร็จ
เมื่อเชื่อมการศึกษานี้กับ `run_integrated_lap_gate` เทสต์นี้จะล้มเหลว:
รอบอ้างอิงใช้เวลาจริงราว 43 s บนเครื่องนี้และจบด้วย `completed` ไม่ใช่ `failed`
(บนเครื่องที่ช้ากว่าอาจเกินค่า `wait` เริ่มต้น 60 s ด้วย) Gate 2 จึงล้มเหลว

## พบได้อย่างไร

Work 305 เตรียมตัวรัน `corridor_lap` ก่อนลงทะเบียนได้ค้น `tests/` หาคำว่า
`no model mapping` และพบความขัดแย้งนี้

## เกิดขึ้นใน

`3c471a7` (Work 304, run manager สำหรับ `full_race`)

## ผลกระทบ

- ลูปห้ามแก้ไฟล์เทสต์ที่อยู่ใน git แล้ว (กฎใน `auto-loop-workbench/PROMPT.md`)
  จึงเชื่อม `corridor_lap` ไม่ได้โดยไม่ทำให้ Gate 2 ล้ม ทำให้ Gate 3
  (`test_every_study_runs_with_defaults` และ `test_telemetry` ของ
  `corridor_lap`) ผ่านไม่ได้ และลูปไม่สามารถบรรลุเป้าหมายได้ด้วยตัวเอง
- ไม่มีข้อบกพร่องขณะรัน: API ทำงานตามที่บันทึกไว้สำหรับ Work 304

## สาเหตุราก

เทสต์ตรวจเส้นทาง "การศึกษาที่ไม่มีโมเดลล้มเหลวแบบสังเกตได้" ด้วย study id จริง
แทนที่จะฉีด executor เข้าไป ควรใช้
`RunManager(..., executors={**EXECUTORS, "corridor_lap": unmapped})` หรือ
การศึกษาสำหรับเทสต์โดยเฉพาะ แบบเดียวกับที่
`test_invalid_model_outcome_and_exceptions_are_observable` ฉีด executors

## การแก้ไข

ต้องให้มนุษย์ทำ เพราะไฟล์ถูกป้องกัน ทางเลือก:

1. (แนะนำ) เจ้าของโครงการแก้เทสต์ให้ฉีด executor ที่ไม่มีโมเดล
   โดยยังตรวจความล้มเหลวแบบสังเกตได้ แต่ไม่ตรึง `corridor_lap` ให้ไม่มีโมเดล เช่น
   `manager = self.manager(executors={**EXECUTORS, "corridor_lap": _not_mapped})`
   โดย import `_not_mapped` จาก `formula_ultimate.workbench.executors`
2. เจ้าของโครงการอนุญาตให้ลูปแก้ไขนี้ได้หนึ่งครั้งเป็น Work 306
3. คง `corridor_lap` ไว้โดยไม่มีโมเดล และยอมรับว่า Gate 3 ผ่านไม่ได้

## เทสต์กันถดถอย

หลังแก้ `python -m unittest tests.test_workbench_runs` ต้องยังตรวจว่าการศึกษาที่ไม่มี
โมเดลจบด้วย `failed` พร้อมข้อความ "no model mapping" และ subtest
`corridor_lap` ของ Gate 3 ต้องผ่านเมื่อลงทะเบียน executor แล้ว

## การแก้ไข (Work 306)

เลือกทางที่ 1 เซสชันของเจ้าของโครงการแก้เทสต์ใน `3327812` ให้ฉีด executor ตัวแทน
`not_mapped` ของตัวเอง จึงไม่อ้างถึงการแมปของการศึกษาจริงอีก จากนั้น Work 306
ลงทะเบียน `run_corridor_lap_study` เป็น `EXECUTORS["corridor_lap"]` โดยไม่แตะเทสต์นั้น
หลักฐาน: `python -m unittest tests.test_workbench_runs` ยังตรวจเส้นทาง "no model
mapping" และผ่าน และ `tests/test_workbench_corridor_lap.py` (ใหม่) ครอบคลุมการศึกษาที่
แมปแล้ว ดู `docs/work_logs/2026-11-29_306_workbench-corridor-lap-executor-result.md`
