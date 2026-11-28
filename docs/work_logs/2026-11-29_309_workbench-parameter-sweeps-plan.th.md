# แผนงาน Work 309: การกวาดพารามิเตอร์ (sweep)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_309_workbench-parameter-sweeps-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1 แถว "306" (sweep
พารามิเตอร์ 1D และ 2D พร้อมขีดจำกัดกริด) หมายเลขงานเลื่อนไป เพราะ 301 และ 307
ถูกใช้กับการแก้ลูป แถวนี้จึงใช้หมายเลข 309

## เป้าหมาย

ให้ไคลเอนต์รันกริด 1D หรือ 2D ของการศึกษาหนึ่งบนพารามิเตอร์หนึ่งหรือสองตัว และอ่าน
primary metric ของการศึกษาในทุกช่องกริด โดยแต่ละช่องเป็นการรันโมเดลจริงที่มี
`run_id` ของตัวเอง

## ขอบเขต

- `src/formula_ultimate/workbench/sweeps.py` (ใหม่): `SweepManager(data_dir,
  runs)`, `SweepValidationError`, `MAX_SWEEP_POINTS = 400`
  - ตรวจสอบก่อนเข้าคิวการรันใด ๆ: การศึกษา (ไม่รู้จัก → `KeyError`),
    `base_parameters` ผ่าน `resolve_parameters`, `axes` เป็นลิสต์ 1 หรือ 2
    อ็อบเจกต์ที่มี `name` เป็นพารามิเตอร์ของการศึกษาและไม่ซ้ำกัน และมีลิสต์
    `values` ที่ไม่ว่างและไม่มีค่าซ้ำ; ทุกค่าตรวจด้วย `resolve_parameters`
    (422 จึงระบุชื่อพารามิเตอร์ และไม่ clamp); ขนาดกริด (ผลคูณความยาวแกน)
    ไม่เกิน 400; seed เป็นจำนวนเต็ม
  - จุดกริด: ผลคูณคาร์ทีเซียน แกนแรกอยู่วงนอก; แต่ละจุดส่งผ่าน
    `RunManager.submit` ด้วย seed เดียวกัน
  - เก็บนิยามไว้ที่ `<data_dir>/sweeps/<sweep_id>.json` (atomic) สถานะและค่า
    ของแต่ละจุดคำนวณสดจากบันทึกการรัน: `queued` เมื่อทุกจุดอยู่ในคิว,
    `running` ขณะที่ยังมีจุดที่ไม่ถึงสถานะสิ้นสุด, `completed` เมื่อทุกจุดถึง
    สถานะสิ้นสุด จุดที่การรัน failed หรือ invalid คงสถานะนั้นไว้และมี
    `metric_value` เป็น `null`; sweep ไม่ซ่อนจุดนั้น
- `src/formula_ultimate/workbench/app.py`: `POST /api/sweeps` (202),
  `GET /api/sweeps`, `GET /api/sweeps/{id}` (404 เมื่อไม่รู้จัก)
- `tests/test_workbench_sweeps.py` (ใหม่) ข้ามเมื่อไม่มี FastAPI

## ผู้ทำ

Codex เขียนโมดูล route และเทสต์ตามสเปกของ Claude
(`artifacts/codex309_task.md`) Claude รีวิวด้วย `git diff` แก้ไข เขียนเอกสาร
และ commit

## นิยามการทดลอง

- ตัวแปรอิสระ: พารามิเตอร์ของแกนและค่าของมัน
- ตัวแปรตาม: `primary_metric` ของการศึกษาในแต่ละช่องกริด
- ตัวควบคุม: `base_parameters` เดียวกัน seed เดียวกัน รุ่นโมเดลเดียวกันทุกจุด
- สำเร็จ: มีจุดที่ถึงสถานะสิ้นสุดหนึ่งจุดต่อหนึ่งช่องกริด และค่าเท่ากับการรันแยก
  ที่ใช้อินพุตเดียวกัน ล้มเหลว: จุดหาย ซ้ำ หรือถูก clamp

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_sweeps -v`
2. `python -m unittest tests.test_workbench_runs tests.test_workbench_setups_compare -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` แล้วบันทึกผลแต่ละ gate

## เกณฑ์ความสำเร็จ

- เทสต์ใหม่ผ่าน Gate 1 และ 2 ผ่าน
- Gate 3: `test_sweeps` ผ่าน เหลือเพียง optimizer และ assistant

## การทดสอบเพื่อหักล้าง

- ค่าบนแกนที่เกินขอบเขต หรือกริด 401 จุด ให้ 422 และไม่เข้าคิวการรันใดเลย
  (จำนวนการรันไม่เปลี่ยน)
- `metric_value` ของจุด sweep เท่ากับ metric ของการรันแยกที่มีพารามิเตอร์ที่
  resolve แล้วและ seed เดียวกัน (`result_sha256` เท่ากัน)
- แอปใหม่บน `data_dir` เดิมยังคืน sweep นั้นได้

## ความเสี่ยง

- sweep ของ `corridor_lap` 400 จุดใช้เวลาหลายชั่วโมง (ประมาณ 43 s ต่อรอบ)
  ขีดจำกัดนี้มาจากสัญญา และยังไม่มีการยกเลิก บันทึกเป็นข้อจำกัด

## สิ่งที่ไม่ทำ

- ไม่มีการยกเลิก ไม่มี heatmap หรือ UI ไม่มี optimizer ไม่เปลี่ยนฟิสิกส์
