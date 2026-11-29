# ผลงาน Work 341: หน้าจอยานพาหนะใน Setup workspace (แผนแถว 8d)

Status: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-30_341_vehicle-ui-result.md`

แผน: `2026-11-30_341_vehicle-ui-plan.md`

## ไฟล์ที่เปลี่ยน

- `ui/src/api/types.ts`: ชนิด `Vehicle` และ `VehicleFile`
- `ui/src/api/client.ts`: `listVehicles`, `getVehicle`, `createVehicle`,
  `exportVehicle`, `uploadVehicleModel` (body ดิบ,
  `Content-Type: model/gltf-binary`), `getVehicleModel` (ArrayBuffer, ใช้
  `ApiError` เดียวกันเมื่อผิดพลาด); `createRun` รับ `vehicle_id`
- `ui/src/run/useRunManager.ts`: `start(studyId, parameters, seed, vehicleId?)`
  ส่ง `vehicle_id` เฉพาะเมื่อมีค่า
- `ui/src/App.tsx`: ส่ง client เป็น `vehicleClient`
- `ui/src/shell/Shell.tsx`: state ของยานพาหนะและโหลดเมื่อเปิด Setup ครั้งแรก;
  การเลือกยานพาหนะจะเลือก `aero_lap_race` และเติมฟอร์มด้วยค่าของยานพาหนะ
  (รวมถึงตอนรีเซ็ตฟอร์มเมื่อเปลี่ยน study); เลือก study อื่นจะยกเลิกการเลือก
  ยานพาหนะ; การรันและการรันตามคำแนะนำของผู้ช่วยส่ง `vehicle_id` เมื่อ study
  ตรงกัน; ตัวจัดการนำเข้า อัปโหลดโมเดล และส่งออก; viewport ของ Setup = มุมมอง
  3D ของยานพาหนะ และคอลัมน์ด้านข้างที่มีแผงยานพาหนะและแผง setups เดิม;
  viewport ของ Simulate แสดง `track-map` สำหรับรัน `aero_lap_race` ที่เสร็จแล้ว
- `ui/src/shell/shell.css`: สไตล์ของ Setup view, มุมมองยานพาหนะ และแผงยานพาหนะ
- ไฟล์ใหม่ `ui/src/vehicles/vehicleDraft.ts` (`vehicleDraft`, `exportFileName`,
  `circuitFromTelemetry`, `readJsonFile`), `VehiclePanel.tsx`,
  `VehicleView3D.tsx` (`GLTFLoader.parse` ของ three.js จาก `three` 0.187.0 ที่
  ติดตั้งแล้ว, placeholder กล่องและล้อ, ข้อความแจ้งข้อผิดพลาด, กล้องจัดกรอบตาม
  bounding box ของโมเดล, ข้อความ "3D model is display only")
- เทสต์ใหม่: `ui/src/api/vehicleClient.test.ts` (2),
  `ui/src/vehicles/vehicleDraft.test.ts`, `VehicleView3D.test.tsx`,
  `VehicleShell.test.tsx` (3)

## ผู้ทำงาน

- Codex เขียนโค้ดทั้งหมดและเทสต์จาก `artifacts/codex341_task.md` (log
  `auto-loop-workbench/.loop/codex/20261130-010247.log`) sandbox ของ Codex
  รัน npm ไม่ได้ จึงไม่ได้รันเทสต์ Codex ยังแก้สถานะแผนเป็น `Stopped` และเขียน
  ไฟล์ผลงานเอง Claude แทนที่ทั้งสองอย่าง
- Claude รีวิว diff และแก้: กล้อง 3D ถูกตั้งตายตัวที่ (5, 3.5, 5) ตอนนี้จัดกรอบ
  ตาม bounding box ของโมเดลหรือ placeholder (`frameCamera` ใน
  `VehicleView3D.tsx`) ตามที่ spec กำหนด fake fetch ใน `vehicleClient.test.ts`
  คืน body ไบนารีของ GET ให้กับการอัปโหลด PUT ด้วย
  (`SyntaxError: "" is not valid JSON`) ตอนนี้ตรวจ method ก่อน

## การตัดสินใจ

- วงจรที่วาดสำหรับรัน `aero_lap_race` มาจาก telemetry `x_m`/`y_m` ของรันนั้น
  เอง (วงจรสังเคราะห์ไม่มีระเบียน corridor)
- ยานพาหนะจะยังถูกเลือกอยู่เฉพาะเมื่อ study ของมันถูกเลือก การรันจึงไม่ส่ง
  `vehicle_id` ที่ไม่ตรงกัน (server จะตอบ 422)
- Sweep และ optimizer ไม่ส่ง `vehicle_id` (ไม่อยู่ในสัญญา) แต่ใช้ค่าในฟอร์ม
  ซึ่งเป็นค่าของยานพาหนะอยู่แล้ว

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui test` | 0 | `Test Files 38 passed (38)`, `Tests 130 passed (130)` (รันสองครั้ง) |
| `npm --prefix ui run build` | 0 | `built in 867ms` (มีเพียงคำเตือนขนาด chunk) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 0 | Gate 1 PASS; Gate 2 `Ran 1369 tests` `OK (skipped=11)`; Gate 3 `Ran 45 tests` `OK`; Gate 4 `130 passed`; Gate 5 `9 passed (48.1s)`; `ALL GATES PASSED` |

verify แบบเต็มรวม Gate 1 และ 2 บน tree เดียวกัน จึงใช้แทนการรัน
`-RegressionOnly` แยก

## ข้อจำกัด

- มุมมอง 3D ใช้แสดงผลเท่านั้น ไม่ได้ตรวจด้วยตาเกินกว่าการตรวจขนาดใน e2e และ
  unit test ที่ใช้ renderer ปลอม
- `GLTFLoader` ถูกรวมไว้ใน chunk หลัก (คำเตือนขนาด chunk)
- ผลลัพธ์ของยานพาหนะทั้งหมดยังเป็น Level-0 สังเคราะห์

## งานต่อไป

Work 342, แผนแถว 8e: หัวข้อ "Bring your own car" ในคู่มือ
`docs/workbench/USER_GUIDE.md` และ `.th.md`
