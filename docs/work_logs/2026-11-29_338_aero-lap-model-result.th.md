# ผลลัพธ์ Work 338: โมเดลรอบสนาม Level-0 พร้อมแรงกด `aero_lap` (แผนแถว 8a)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_338_aero-lap-model-result.md`

แผน: `2026-11-29_338_aero-lap-model-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- ไฟล์ใหม่ `src/formula_ultimate/physics/aero_lap.py`: `corner_speed_limit_mps`,
  `power_limited_top_speed_mps` (bisection บนสมการกำลังสามที่เป็นฟังก์ชันทางเดียว),
  `CircuitSegment`, `default_circuit()` (สนามสังเคราะห์สี่โค้งในกรอบ 2800 m x 800 m
  รัศมีโค้ง 25/90/200/60 m รอบละประมาณ 7039 m), `discretise_circuit`, `AeroLapInputs`,
  `AeroLapRecord`, `AeroLapRaceResult`, `simulate_aero_lap_race`, `AeroLapInputError`,
  `AeroLapNumericalError` ใช้ standard library เท่านั้น
- ไฟล์ใหม่ `tests/test_aero_lap.py`: 10 เทสต์ (สูตรปิด สมดุลแรง ขีดจำกัดโค้งอนันต์
  สมดุลกำลัง การปิดและช่วงกว้างของสนาม ค่าคงเหลือพลังงาน บัญชีเชื้อเพลิงและมวลต้นรอบ
  ความเร็วไม่เกินความเร็วสูงสุดและขีดจำกัดโค้ง แนวโน้มของแรงกดและเชื้อเพลิง เชื้อเพลิงหมด
  รวมถึงเชื้อเพลิงศูนย์ ความเป็น deterministic การตรวจอินพุต การปิดและชื่อของสนามกำหนดเอง)
- บันทึกงาน 338 (แผนและผลลัพธ์ EN/TH), `auto-loop-workbench/progress.md` และ
  `progress.th.md`

ไม่มีไฟล์ฟิสิกส์หรือ simulation เดิมเปลี่ยน

## การตัดสินใจ

- ทางตรงยาว (2715 m และ 2510 m) ทำให้รถเข้าใกล้ความเร็วสูงสุดที่จำกัดด้วยกำลัง
  การลดแรงกดจึงเพิ่มความเร็วสูงสุดตามการทดลองที่เจ้าของคาดไว้; บนทางตรงสั้น การเบรก
  เร็วขึ้นเพราะยึดเกาะน้อยลงอาจทำให้ความเร็วสูงสุดลดลง
- รอบที่ 1 ออกตัวจากหยุดนิ่ง รอบต่อไปเริ่มที่ความเร็วสุดท้ายของรอบก่อน backward pass
  การเบรกกวาดสองครั้งเพื่อให้ต่อเนื่องที่รอยต่อรอบ
- บัญชีพลังงานต่อก้าวระยะทาง: แรงที่ต้องใช้จากการเปลี่ยนความเร็วบวกแรงต้านอากาศและ
  แรงต้านการหมุนที่ความเร็วเฉลี่ยของก้าว ส่วนบวกเป็นงานขับ ส่วนลบเป็นงานเบรก
- เมื่อเชื้อเพลิงหมด การแข่งหยุดที่ต้นก้าวที่เชื้อเพลิงที่เหลือไม่พอ ส่วนที่เหลือนั้น
  (น้อยกว่าหนึ่งก้าว) นับว่าใช้แล้ว `fuel_remaining_l` จึงเป็น 0.0 พอดี

## ใครทำอะไร

- Codex เขียนโมเดลและหกเทสต์แรกจาก `artifacts/codex338_task.md` (log
  `auto-loop-workbench/.loop/codex/20261129-224039.log`)
- Claude ตรวจด้วย `git diff`/การอ่าน: เทสต์ขาดบัญชีเชื้อเพลิง การตรวจขีดจำกัดความเร็ว
  แนวโน้มเชื้อเพลิงมากขึ้น telemetry เมื่อเชื้อเพลิงหมด และจำนวนรอบเป็นจำนวนเต็ม และทุกสนาม
  ถูกตั้งชื่อเป็นชื่อสนามเริ่มต้น จึงส่งกลับให้ Codex (log
  `auto-loop-workbench/.loop/codex/20261129-224517.log`) ซึ่งเพิ่มคลาส
  `AeroLapReviewGapTests` (4 เทสต์) ชื่อสนามกำหนดเอง และ docstring ข้อจำกัด
  Claude ตรวจอีกครั้ง

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python -m unittest tests.test_aero_lap` | 0 | `Ran 10 tests` `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_vehicles.py -k AeroLapPhysics` | 0 | `Ran 4 tests` `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 `PASS`; Gate 2 `Ran 1340 tests` `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |

ไม่ได้รัน `verify.ps1` เต็ม: งานนี้ไม่เพิ่ม API หรือ UI Gate 3 ยังล้มเหลวที่ชุดเทสต์รถ
จนกว่าแถว 8b และ 8c จะเสร็จ

## ข้อจำกัด

- Level-0 เท่านั้น: มวลจุดบนสนามสังเคราะห์ ไม่ใช่สนามหรือรถจริง
- ก้าวระยะทางแบบ Euler ชัดแจ้ง เวลาต่อรอบจึงขึ้นกับ `distance_step_m`
- มวลคงที่ภายในรอบและปรับทุกต้นรอบ
- ค่าคงเหลือพลังงานเป็นเอกลักษณ์ทางบัญชีบนโปรไฟล์ความเร็ว ตรวจการทำบัญชี
  ไม่ได้ตรวจว่าแรงขับอยู่ในขีดจำกัดกำลังและการยึดเกาะทุกก้าว
- ช่อง telemetry `fuel_remaining_l` ที่จุดหยุดแสดงเชื้อเพลิงก่อนก้าวที่ไม่พอ ส่วนค่าในผลลัพธ์เป็น 0.0

## งานต่อไป

แผนแถว 8b: study `aero_lap_race` ใน registry ของ workbench พร้อม executor mapping
metrics และ telemetry (ลดจำนวนจุดให้ไม่เกิน 5000)
