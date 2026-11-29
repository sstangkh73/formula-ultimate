# แผนงาน Work 317: วิวพอร์ต 3 มิติพร้อม View Cube และแถบนำทาง และการเล่นซ้ำด้วยไทม์ไลน์

ต้นฉบับภาษาอังกฤษ: `2026-11-29_317_workbench-3d-viewport-timeline-plan.md`

Status: Completed

รายการในแผน: `docs/plans/workbench_ui_v1/PLAN.md` Phase 3 แถว "314"
(วิวพอร์ต 3 มิติด้วย three.js พร้อม view cube และแถบนำทาง; การเล่นซ้ำบนไทม์ไลน์ทำให้รถเคลื่อนที่)
หมายเลขงานเลื่อนไปสาม จึงใช้หมายเลข 317

## วัตถุประสงค์

- workspace Circuit มีปุ่มสลับ `2D map` / `3D view` (`view-mode-2d`, `view-mode-3d`)
  มุมมอง 3 มิติ (`track-view-3d` คือ `<canvas>` ที่วาดด้วย three.js `WebGLRenderer`)
  แสดงเส้นกึ่งกลาง corridor, เส้นทางรถของ `corridor_lap` ที่ระบายสีตาม `speed_mps`
  (ตัวอย่างที่เป็น null ทำให้เส้นขาด), กริดพื้นเป็นเมตร และเครื่องหมายรถ
- view cube (TOP / FRONT / RIGHT) และแถบนำทาง (pan, zoom in, zoom out, fit)
  ควบคุมกล้อง 3 มิติ สถานะหน้ามุมมองย้ายออกจาก `Viewport` ไปไว้ที่ `Shell`
  เพื่อให้ทั้งสองมุมมองใช้ร่วมกัน
- ถ้า WebGL เริ่มไม่ได้ มุมมอง 3 มิติแสดงข้อความพร้อม error (`view3d-unavailable`)
  และบันทึกลง Console ไม่ล้มเหลวแบบเงียบ
- `Timeline` ใช้งานได้จริง: เมื่อ run ผลลัพธ์มี telemetry ปุ่ม play / pause,
  step back / forward และแถบเลื่อนจะเลื่อนดัชนีตัวอย่างทีละหนึ่งบน `time_s`
  และป้ายแสดง `t = <time_s[index]> s` ถ้าไม่มี telemetry ปุ่มยังปิดอยู่
  ดัชนีกลับเป็น 0 เมื่อ run ผลลัพธ์เปลี่ยน การเล่นหยุดที่ตัวอย่างสุดท้าย
- เครื่องหมายรถ (`car-marker`) อยู่ที่ `x_m[index]`, `y_m[index]` ทั้งบนแผนที่ 2 มิติ
  และมุมมอง 3 มิติ และซ่อนเมื่อตัวอย่างนั้นเป็น null หรือไม่ finite (ไม่ประมาณค่าแทรก)

## ขอบเขตและไฟล์ที่วางแผน

- Claude: ติดตั้ง `three@0.187.0` และ `@types/three@0.187.0` (เวอร์ชันตายตัว,
  commit lockfile), เขียน spec, รีวิว, เอกสาร, commit
- Codex เขียน: `ui/src/viewport3d/` (ตัวช่วย scene แบบ pure: ท่ากล้องต่อหน้า,
  zoom และ pan; ตำแหน่งและสีของ segment เส้นทาง; `TrackView3D.tsx`
  ที่ฉีด renderer factory ได้สำหรับการทดสอบ; การทดสอบ), `ui/src/shell/Timeline.tsx`,
  `ui/src/shell/Viewport.tsx` (หน้ามุมมองแบบ controlled ที่เป็นทางเลือก),
  `ui/src/shell/Shell.tsx` (โหมดมุมมอง, หน้ามุมมอง, ดัชนีไทม์ไลน์),
  `ui/src/circuit/TrackMap.tsx` (เครื่องหมายรถ), `ui/src/shell/shell.css`, ไฟล์ทดสอบใหม่
- ไม่เปลี่ยน API หรือฟิสิกส์

## การตรวจสอบ

- `npm --prefix ui run build` และ `npm --prefix ui run test` exit 0
  โดยไม่แก้ไฟล์ทดสอบเดิม
- `verify.ps1 -RegressionOnly` โดยย้าย `ui/node_modules` ออกชั่วคราว (รายงาน 312 ที่ยังเปิดอยู่)
  แล้วรัน Gate 3 และ Gate 4 โดยตรง

## เกณฑ์ความสำเร็จ

Gates 1–4 ผ่าน Vitest ครอบคลุม: ท่ากล้องของแต่ละหน้ามองไปที่กึ่งกลางสนามด้วยเวกเตอร์ up
ที่ถูกต้อง; zoom และ fit เปลี่ยนระยะกล้อง; segment เส้นทางขาดเมื่อเจอ null;
มุมมอง 3 มิติแสดงข้อความ unavailable เมื่อ renderer factory โยน error;
ไทม์ไลน์ปิดเมื่อไม่มี telemetry, step, scrub, เล่นจนจบแล้วหยุด;
เครื่องหมายรถตามดัชนีและซ่อนเมื่อตัวอย่างเป็น null

## ความเสี่ยง

- jsdom ไม่มี WebGL: การทดสอบฉีด renderer factory ปลอม ใช้ renderer จริงเฉพาะในเบราว์เซอร์
- ขนาด bundle เพิ่มขึ้นจาก three.js (~600 kB) Vite อาจเตือนเรื่องขนาด chunk
  ยอมรับคำเตือนได้ แต่ไม่ยอมรับ build ล้มเหลว
- `Shell.test.tsx` อ่าน `g` ตัวแรกในวิวพอร์ต Simulate เริ่มต้น: วิวพอร์ตเริ่มต้นไม่เปลี่ยน
  มุมมอง 3 มิติอยู่ใน workspace Circuit
- ล้นแนวนอนที่ 1280×800: canvas ใช้ขนาดตาม container

## สิ่งที่ไม่ทำ

การเลื่อน cursor ของกราฟ telemetry ตามไทม์ไลน์, โมเดลรถ 3 มิติหรือข้อมูลความสูง,
เรขาคณิตสนามจริง, การเปลี่ยน API หรือฟิสิกส์
