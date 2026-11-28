# แผนงาน Work 310: ตัวหาค่าเหมาะสมแบบกำหนด seed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_310_workbench-seeded-optimizer-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1 แถว "307" (seeded
optimizer) หมายเลขงานเลื่อน เพราะ 301 และ 307 ถูกใช้กับการแก้ loop แถวนี้จึงใช้ 310

## วัตถุประสงค์

ให้ไคลเอนต์สั่ง workbench ค้นหาในกล่องขอบเขตของพารามิเตอร์ของ study หนึ่งถึงแปดตัว
เพื่อให้ primary metric ดีขึ้น ภายในงบจำนวนการประเมินที่กำหนด และใช้ seed ทำให้
การค้นหาทำซ้ำได้ การประเมินทุกครั้งคือการรันโมเดลจริงที่มี `run_id` ของตัวเอง

## ขอบเขต

- `src/formula_ultimate/workbench/optimizer.py` (ใหม่):
  `OptimizationManager(data_dir, runs)`, `OptimizationValidationError`,
  `MAX_OPTIMIZATION_BUDGET = 200`, `MAX_OPTIMIZATION_VARIABLES = 8`
  - ตรวจสอบก่อนเข้าคิวรันใด ๆ: study (ไม่รู้จัก → `KeyError`), seed เป็นจำนวนเต็ม,
    `base_parameters` ผ่าน `resolve_parameters`, `variables` เป็นรายการไม่ว่างของ
    พารามิเตอร์ของ study ที่ไม่ซ้ำกัน มี `minimum < maximum` เป็นตัวเลขจำกัด
    และอยู่ในขอบเขตของ study (ไม่เช่นนั้น `ParameterValidationError` ระบุชื่อ
    พารามิเตอร์ → 422), `budget` เป็นจำนวนเต็ม 2 ถึง 200
  - อัลกอริทึม (numpy เท่านั้น, `numpy.random.default_rng(seed)`): การประเมินที่ 0
    คือ baseline (base parameters; ตัวแปรที่ค่าฐานอยู่นอกกล่องจะถูกย้ายไปที่ขอบกล่อง
    ที่ใกล้ที่สุดและระบุใน `projected_variables`) ต่อด้วยช่วงสำรวจแบบสุ่มสม่ำเสมอ
    `(budget - 1) // 2` จุด แล้วเป็น (1+1) evolution strategy รอบจุดที่ดีที่สุด
    ในพิกัดที่ normalise แล้ว (ก้าวเริ่ม 0.2, ×1.5 เมื่อสำเร็จ, ×0.6 เมื่อไม่สำเร็จ,
    ต่ำสุด 1e-3) จุดผู้สมัครถูก clip เข้ากล่อง รันถูกส่งทีละครั้งผ่าน `RunManager`
    และรอผล เพราะแต่ละก้าวขึ้นกับก้าวก่อน
  - รันที่จบด้วย `failed`/`invalid` หรือ metric เป็น `null`/ไม่จำกัด นับว่าแย่กว่า
    ค่าจำกัดใด ๆ และยังแสดงอยู่ใน `evaluations` `best` คือการประเมินค่าจำกัด
    ที่ดีที่สุด (เท่ากัน → ตัวแรก) ถ้าไม่มีค่าจำกัดเลย `best` คือ baseline พร้อม
    metric `null`
  - บันทึกเรคคอร์ด `<data_dir>/optimizations/<id>.json` (atomic) ทุกครั้งหลัง
    การประเมิน เรคคอร์ดที่ยัง `queued`/`running` ตอนโหลดใหม่จะกลายเป็น `failed`
    พร้อมข้อความ "interrupted" งานเบื้องหลังรันใน thread pool หนึ่ง worker
    และปิดพร้อมแอป
- `src/formula_ultimate/workbench/app.py`: `POST /api/optimizations` (202),
  `GET /api/optimizations`, `GET /api/optimizations/{id}` (404 เมื่อไม่รู้จัก),
  ปิดใน lifespan
- `tests/test_workbench_optimizer.py` (ใหม่) ข้ามเฉพาะกรณี HTTP เมื่อไม่มี FastAPI

## ผู้ทำ

Codex เขียนโมดูล route และเทสต์จากสเปกของ Claude (`artifacts/codex310_task.md`)
Claude รีวิวด้วย `git diff` แก้ไข เขียนเอกสาร และ commit

## นิยามการทดลอง

- ตัวแปรอิสระ: ตัวแปรที่หาค่าเหมาะสมและกล่องของมัน, budget, seed
- ตัวแปรตาม: primary metric ของ study ในแต่ละการประเมิน
- ตัวควบคุม: base parameters เดียวกัน, seed ของรันเดียวกัน, model version เดียวกัน
- สำเร็จ: การประเมินไม่เกิน `budget` ครั้ง ทุกครั้งอยู่ในกล่อง `best` ไม่แย่กว่า
  `baseline` คำขอเดียวกัน → การประเมินและ `best` เดียวกัน
- ล้มเหลว: การประเมินนอกกล่อง `best` แย่กว่า baseline metric ที่ไม่ได้มาจากรัน
  หรือการประเมินที่ล้มเหลวถูกซ่อน

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_optimizer -v`
2. `python -m unittest tests.test_workbench_sweeps tests.test_workbench_runs -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; บันทึกผลแต่ละ gate

## เกณฑ์ความสำเร็จ

- เทสต์ใหม่ผ่าน; Gate 1 และ 2 ผ่านใน shell ของเอเจนต์
- Gate 3: `test_optimizer` ผ่าน; เหลือเพียง `test_assistant`

## การพยายามหักล้าง

- บน executor ปลอมที่รู้จุดต่ำสุด ตัวหาค่าเหมาะสมต้องเข้าใกล้จุดนั้นมากกว่า baseline
  (ค้นหาจริง ไม่ใช่คืน baseline อย่างเดียว)
- สองคำขอที่ seed เดียวกันให้พารามิเตอร์การประเมินเหมือนกัน seed ต่างกันให้ต่างกัน
- ขอบเขตนอกขอบเขตของ study, `minimum >= maximum`, budget 1 หรือ 201
  หรือตัวแปรที่ไม่รู้จัก → 422 และไม่มีรันเข้าคิว
- executor ที่ล้มเหลวทำให้การประเมินมีสถานะ `failed` และ metric `null`;
  การหาค่าเหมาะสมยังจบได้ และ `best` คือ baseline

## ความเสี่ยง

- การประเมิน `corridor_lap` ใช้ราว 43 วินาทีต่อครั้ง budget 200 จึงใช้หลายชั่วโมง
  ยังไม่มีการยกเลิก บันทึกเป็นข้อจำกัด
- (1+1) ES เป็นวิธีเฉพาะที่ หาจุดที่ดีกว่าได้ แต่ไม่ใช่จุดเหมาะสมที่สุดที่พิสูจน์แล้ว
  ห้ามอธิบายผลว่าเหมาะสมที่สุด

## สิ่งที่ไม่ทำ

- ไม่มีการยกเลิก ไม่มี UI ไม่มีการค้นหาหลายวัตถุประสงค์ ไม่เปลี่ยนฟิสิกส์
