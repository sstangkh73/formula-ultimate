# ผลงาน Work 309: การกวาดพารามิเตอร์ (sweep)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_309_workbench-parameter-sweeps-result.md`

แผน: `2026-11-29_309_workbench-parameter-sweeps-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `src/formula_ultimate/workbench/sweeps.py` (ใหม่): `SweepManager`,
  `SweepValidationError`, `MAX_SWEEP_POINTS = 400`
- `src/formula_ultimate/workbench/app.py`: `POST /api/sweeps` (202),
  `GET /api/sweeps`, `GET /api/sweeps/{id}` (404 เมื่อไม่รู้จัก)
- `tests/test_workbench_sweeps.py` (ใหม่ 6 เทสต์ เทสต์ HTTP ข้ามเมื่อไม่มี FastAPI
  และ httpx)

## การตัดสินใจ

- ทุกจุดกริดเป็นการรันจริงที่ส่งผ่าน `RunManager.submit` จึงมี `run_id`,
  `result_sha256` และ telemetry ของตัวเอง sweep ไม่คำนวณ metric เอง
- ตรวจสอบทุกอย่างก่อนเข้าคิวการรันแรก ขีดจำกัดขนาดกริดตรวจก่อนการตรวจค่าแต่ละค่า
  กริด 21×20 จึงถูกปฏิเสธอย่างรวดเร็ว ค่าซ้ำบนแกนเดียวกันและชื่อแกนซ้ำให้ 422
  เพราะจะทำให้ช่องกริดซ้ำ
- เก็บเฉพาะนิยาม (`<data_dir>/sweeps/<sweep_id>.json`) สถานะ จุด `counts` และ
  `best` คำนวณสดจากบันทึกการรัน หลังโหลดใหม่ การรันที่ถูกขัดจังหวะจึงแสดงเป็น
  `failed` (จาก `RunManager`) และบันทึกการรันที่หายไปแสดงเป็นจุด `failed` ที่มี
  `error "run record not found"`
- `status` ของ sweep เป็น `completed` เมื่อทุกจุดถึงสถานะสิ้นสุด แม้บางจุดจะ
  `failed` หรือ `invalid` จุดเหล่านั้นคงสถานะไว้และมี `metric_value` เป็น `null`
  `best` ใช้เฉพาะจุด `completed` ที่มี metric จำกัด ตาม `direction` ของ metric
  ถ้าเท่ากันเลือก index ต่ำสุด

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python -m unittest tests.test_workbench_sweeps -v` | 0 | `Ran 6 tests`, `OK` |
| `python -m unittest tests.test_workbench_runs tests.test_workbench_setups_compare` | 0 | `Ran 22 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 PASS (`Ran 1252 tests`, `OK (skipped=11)`); Gate 3 FAIL ตามคาด (`Ran 14 tests`, `failures=2`: `test_optimizer`, `test_assistant`; `test_sweeps` ผ่าน); ยังไม่ถึง Gate 4 และ 5 |

verify แบบเต็มครอบคลุม gate ของ regression (1 และ 2) แล้ว จึงไม่ได้รัน
`-RegressionOnly` แยก

## การทดสอบเพื่อหักล้าง

- คำขอที่ค่าเกินขอบเขต ไม่ใช่ตัวเลข ชื่อไม่รู้จัก ลิสต์ว่าง ค่าซ้ำ มี 3 แกน เกิน 400 จุด
  หรือ seed เป็น bool จะ raise และไม่มีการรันหรือไฟล์ใน `sweeps/` เลย
  (`test_validation_queues_nothing`)
- ผ่าน HTTP ด้วยโมเดล `full_race` จริง `metric_value` ของจุด sweep เท่ากับ metric
  ของการรัน และ `POST /api/runs` แยกที่ใช้พารามิเตอร์และ seed ของจุดนั้นให้
  `result_sha256` เท่ากัน
- รับกริด 400 จุดพอดีได้ และได้ 400 คู่ที่ไม่ซ้ำกัน

## ผู้ทำ

Codex เขียน `sweeps.py` route และเทสต์จาก `artifacts/codex309_task.md`
(log `.loop/codex/20261129-021913.log`) Claude รีวิว diff แล้วพบว่าเทสต์รอบแรก
ขาดหลายกรณีในสเปก และมีกรณีหนึ่งที่ทดสอบผิด error (ชื่อไม่รู้จักแทนลิสต์ว่าง)
Codex แก้เทสต์ตาม `artifacts/codex309_fix.md` (log
`.loop/codex/20261129-022334.log`) sandbox ของ Codex สร้าง temp directory ไม่ได้
Claude จึงเป็นผู้รันเทสต์ทั้งหมด

## ข้อจำกัด

- ไม่มีการยกเลิก: sweep ของ `corridor_lap` 400 จุด (ประมาณ 43 s ต่อรอบ สอง worker)
  ใช้เวลาหลายชั่วโมง ทั้งหมดเป็น Level-0
- การรันของ sweep ใช้ pool สอง worker ร่วมกับการรันเดี่ยว
- รายงานเทสต์ bridge ที่ยังเปิดอยู่ (Work 308) ยังกระทบ verify ของ runner เอง
  Gate 2 ผ่านใน shell นี้

## งานต่อ

- Work 310: optimizer แบบกำหนด seed (`POST/GET /api/optimizations`)
