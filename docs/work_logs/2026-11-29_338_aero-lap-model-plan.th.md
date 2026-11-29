# แผน Work 338: โมเดลรอบสนาม Level-0 พร้อมแรงกด `aero_lap` (แผนแถว 8a)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_338_aero-lap-model-plan.md`

Status: Completed

## วัตถุประสงค์

เพิ่มโมเดลฟิสิกส์ใหม่ตัวเดียวที่การแก้ไขของเจ้าของโครงการใน Work 337 อนุญาต คือ
`src/formula_ultimate/physics/aero_lap.py`: โมเดลมวลจุดแบบกึ่งคงตัวบนสนามปิดสังเคราะห์
ที่ประกอบด้วยทางตรงและโค้งรัศมีคงที่ มีแรงกด (downforce) แรงต้านอากาศ แรงต้านการหมุน
สัมประสิทธิ์แรงเสียดทานยางค่าเดียว เชื้อเพลิงเป็นลิตรโดยมวลลดลงเมื่อเผาเชื้อเพลิง
ผลลัพธ์ `fuel_exhausted` และค่าคงเหลือพลังงาน (energy residual) ต่อรอบ พร้อม unit test
ของทุกกฎใน `tests/`

## ขอบเขต

- ไฟล์ใหม่ `src/formula_ultimate/physics/aero_lap.py` (ใช้ standard library เท่านั้น):
  - `corner_speed_limit_mps(...)` และ `power_limited_top_speed_mps(...)` ตาม signature
    และสูตรปิดใน GOAL
  - `CircuitSegment`, `default_circuit()` (โค้ง 90 องศาสี่โค้ง รัศมี 25, 90, 200 และ 60 m
    ในกรอบ 1500 m x 700 m ทางตรงคำนวณให้เส้นทางปิด ยาวประมาณ 4.24 km),
    `discretise_circuit(...)` คืนระยะทาง x, y และรัศมีโค้งของแต่ละจุด
  - `AeroLapInputs` (พารามิเตอร์ทั้งหมดของ study หน่วย SI ยกเว้นลิตร 1 L = 0.001 m^3),
    `simulate_aero_lap_race(inputs, circuit=None)` คืนผลลัพธ์ที่มีบันทึกต่อรอบ telemetry
    ต่อจุด และผลลัพธ์ `finished` หรือ `fuel_exhausted`
  - โปรไฟล์ความเร็ว: ค่าต่ำสุดของขีดจำกัดโค้ง, forward pass
    `m a = min(P / v, mu (m g + F_z)) - F_d - F_r`, backward pass การเบรก
    `m a = -(mu (m g + F_z) + F_d + F_r)` แบบวนต่อเนื่องที่รอยต่อรอบ
  - บัญชีพลังงานต่อก้าว: แรงที่ต้องใช้จากการเปลี่ยนความเร็วบวกแรงต้านอากาศและแรงต้านการหมุน
    ที่ความเร็วเฉลี่ยของก้าว ส่วนบวกเป็นแรงขับ ส่วนลบเป็นแรงเบรก ค่าคงเหลือ
    `W_tractive - W_drag - W_rolling - W_brake - delta KE` ต่อรอบ
  - เชื้อเพลิง: งานขับ / `engine_efficiency` / `fuel_energy_density_j_per_l`;
    มวล `dry_mass_kg + fuel_l * fuel_density_kg_per_l` ปรับทุกต้นรอบ
  - อินพุตไม่ถูกต้องยก `AeroLapInputError`; ความล้มเหลวเชิงตัวเลขยก `AeroLapNumericalError`
- ไฟล์ใหม่ `tests/test_aero_lap.py`: สูตรปิด สมดุลแรง ขีดจำกัดโค้งอนันต์ สมดุลกำลังที่ความเร็วสูงสุด
  การปิดของสนาม ค่าคงเหลือพลังงาน การเผาเชื้อเพลิงและมวล เชื้อเพลิงหมด แนวโน้มของแรงกด
  และเชื้อเพลิง ความเป็น deterministic และการตรวจอินพุต

## ผู้ทำ

Codex เขียนโมเดลและการทดสอบจากสเปกใน `artifacts/codex338_task.md`; Claude ตรวจด้วย
`git diff` แก้ไข และเขียนบันทึกและ commit

## การตรวจสอบ

- `python -m unittest tests.test_aero_lap -v`
- `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_vehicles.py -k AeroLapPhysics`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gate 1 และ 2 ต้องผ่าน)

## เกณฑ์ความสำเร็จ

การทดสอบใหม่ผ่าน; acceptance test `AeroLapPhysics` ทั้งสี่ผ่าน; Gate 1 และ 2 ผ่าน;
ไม่มีไฟล์ฟิสิกส์หรือ simulation เดิมเปลี่ยน

## ความเสี่ยง

- ก้าวแบบ Euler ทำให้เวลาต่อรอบขึ้นกับ `distance_step_m`; บันทึกเป็นข้อจำกัด Level-0
- ค่าคงเหลือพลังงานเป็นเอกลักษณ์ทางบัญชีบนโปรไฟล์ความเร็ว จึงตรวจการทำบัญชี
  ไม่ได้ตรวจขีดจำกัดแรง; บันทึกเป็นข้อจำกัด

## สิ่งที่ไม่ทำ

ไม่มีรายการ study ใน registry (แถว 8b) ไม่มี API หรือที่เก็บรถ (8c) ไม่มี UI (8d)
ไม่มีคู่มือ (8e) ไม่เปลี่ยนโมเดลเดิม ไม่มีข้อมูลสนามจริงหรือรถจริง
