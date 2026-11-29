# แผนงาน Work 341: หน้าจอยานพาหนะใน Setup workspace (แผนแถว 8d)

Status: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-30_341_vehicle-ui-plan.md`

## วัตถุประสงค์

ให้ผู้ใช้เลือก นำเข้า ส่งออก และดูยานพาหนะใน Setup workspace อัปโหลดโมเดล
3D `.glb` และรัน `aero_lap_race` ด้วยยานพาหนะนั้น ตามที่กำหนดใน
`auto-loop-workbench/GOAL.md` หัวข้อ "Vehicle UI" และ
`auto-loop-workbench/acceptance/e2e/vehicle.spec.ts` (Gate 5)

## ขอบเขต

- API client: `listVehicles`, `getVehicle`, `createVehicle`,
  `exportVehicle`, `uploadVehicleModel` (body เป็น `.glb` ดิบ),
  `getVehicleModel` (ArrayBuffer); `createRun` รับ `vehicle_id` ได้ (ไม่บังคับ)
- ชนิด `Vehicle` ใน `ui/src/api/types.ts`
- โมดูลใหม่ `ui/src/vehicles/`: `VehiclePanel.tsx` (select, ชื่อ, นำเข้า,
  อัปโหลดโมเดล, ส่งออก, ข้อผิดพลาด), `VehicleView3D.tsx` (canvas `vehicle-3d`,
  `GLTFLoader.parse` ของ three.js จาก `three` 0.187.0 ที่ติดตั้งแล้ว, กล่อง
  placeholder อย่างง่ายเมื่อไม่มีโมเดล), ฟังก์ชันช่วยพร้อมเทสต์
- `Shell.tsx`: state ของยานพาหนะ; การเลือกยานพาหนะจะเลือก study
  `aero_lap_race` และเติมฟอร์มพารามิเตอร์ด้วยค่าของยานพาหนะ; การรันส่ง
  `vehicle_id` เฉพาะเมื่อ study ที่เลือกตรงกับ study ของยานพาหนะ; แสดง
  `track-map` ใน Simulate สำหรับรัน `aero_lap_race` ที่เสร็จแล้ว (เส้นทางสร้างจาก
  telemetry `x_m`/`y_m`)
- `useRunManager.start` รับ `vehicle_id` ได้ (ไม่บังคับ)
- เทสต์ Vitest สำหรับพฤติกรรมใหม่

## ไฟล์ที่วางแผน

`ui/src/api/client.ts`, `ui/src/api/types.ts`, `ui/src/App.tsx`,
`ui/src/run/useRunManager.ts`, `ui/src/shell/Shell.tsx`,
`ui/src/shell/shell.css`, ไฟล์ใหม่ `ui/src/vehicles/*` (โค้ดและเทสต์), ไฟล์เทสต์ใหม่ใน
`ui/src/run/*`/`ui/src/shell/*` หากจำเป็น, work log และ progress

## การตรวจสอบ

1. `npm --prefix ui test` และ `npm --prefix ui run build`
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gate 1 และ 2 ต้องผ่าน)
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` แบบเต็ม (มีการเปลี่ยน UI):
   Gate 5 ต้องผ่านทั้งสองเทสต์ของ `vehicle.spec.ts`

## เกณฑ์ความสำเร็จ

เทสต์ Vitest ทั้งหมดผ่าน build ผ่าน และ Gate 1-5 ผ่าน

## ความเสี่ยง

- ฟอร์มพารามิเตอร์รีเซ็ตเมื่อเปลี่ยน study; ค่าของยานพาหนะต้องคงอยู่หลังรีเซ็ต
  (ใช้ค่าของยานพาหนะในการรีเซ็ตเมื่อยานพาหนะเป็นของ study ใหม่)
- WebGL ใน Chromium แบบ headless: มุมมอง 3D เดิมเรนเดอร์ได้อยู่แล้ว
- รันพร้อมโมเดลต้องไม่เปลี่ยนผลลัพธ์: `.glb` ใช้แสดงผลเท่านั้น

## สิ่งที่ไม่ทำ

ไม่เพิ่มแพ็กเกจ npm ใหม่ ไม่เปลี่ยน server หรือฟิสิกส์ ไม่เขียนคู่มือ (แถว 8e)
