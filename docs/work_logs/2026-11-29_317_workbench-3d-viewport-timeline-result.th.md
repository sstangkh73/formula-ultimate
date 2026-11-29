# ผลงาน Work 317: วิวพอร์ต 3 มิติพร้อม View Cube และแถบนำทาง และการเล่นซ้ำด้วยไทม์ไลน์

ต้นฉบับภาษาอังกฤษ: `2026-11-29_317_workbench-3d-viewport-timeline-result.md`

แผน: `2026-11-29_317_workbench-3d-viewport-timeline-plan.md`
(`docs/plans/workbench_ui_v1/PLAN.md` Phase 3 แถว "314")

Status: Completed

## ไฟล์ที่เปลี่ยน

- `ui/package.json`, `ui/package-lock.json`: `three` 0.187.0 (dependency)
  และ `@types/three` 0.187.0 (dev dependency) เวอร์ชันตายตัว ติดตั้งโดย Claude
- `ui/src/viewport3d/scene.ts` (ใหม่): `cameraPose(face, bounds, zoom, panX)`
  สำหรับ TOP / FRONT / RIGHT (แกน Z ของโลกชี้ขึ้น, สนามอยู่ในระนาบ XY, มุมเงย 35°
  สำหรับ FRONT และ RIGHT, ระยะ `1.6 · span / zoom`, pan เป็นพิกเซลของแถบนำทาง
  แปลงเป็นเมตรตามทิศขวาของจอ), `pathSegmentArrays` (ตำแหน่ง line segment และสีตามความเร็ว
  ต่อ vertex; ตัวอย่าง null หรือไม่ finite ทำให้เส้นขาด ไม่ประมาณค่าแทรก),
  `carSample` (`x_m`/`y_m` ที่ finite ณ ดัชนี หรือ `null`)
- `ui/src/viewport3d/TrackView3D.tsx` (ใหม่): canvas `track-view-3d` วาดด้วย three.js
  `WebGLRenderer` (ฉีด `RendererFactory` ได้สำหรับการทดสอบ): กริดเมตร, เส้นกึ่งกลาง corridor,
  เส้นทางรถระบายสีตามความเร็ว, เครื่องหมายรถ สร้าง scene ครั้งเดียวต่อ corridor/telemetry;
  effect ของเครื่องหมายและกล้องแค่ขยับวัตถุแล้ว render ใหม่; ResizeObserver;
  dispose geometry, material และ renderer เมื่อ renderer ล้มเหลวจะแสดง `view3d-unavailable`
  พร้อม error และเรียก `onError` ครั้งเดียว (บันทึกลง Console) overlay `track-3d-claim`
  ระบุว่าเป็น corridor สังเคราะห์ Level-0
- `ui/src/shell/Viewport.tsx`: `view` / `onViewChange` แบบ controlled ที่เป็นทางเลือก;
  หน้าที่เลือกของ cube มี `aria-pressed`
- `ui/src/shell/Timeline.tsx`: การเล่นซ้ำจริงบน `time_s`: play/pause
  (ช่วง 50 ms, stride `ceil(n/200)`, หยุดที่ตัวอย่างสุดท้าย, เริ่มใหม่จาก 0),
  step back/forward (clamp), แถบเลื่อน, ป้าย `timeline-time` `t = … s (sample i/n)`
  ปิดเมื่อไม่มี telemetry
- `ui/src/shell/Shell.tsx`: หน้ามุมมอง, โหมด `2d`/`3d` พร้อมปุ่ม `view-mode-2d` /
  `view-mode-3d` ใน workspace Circuit, ดัชนีไทม์ไลน์ (รีเซ็ตเมื่อ run ของ telemetry เปลี่ยน)
  ส่งให้ทั้งสองมุมมอง; prop `createRenderer3D` ที่เป็นทางเลือก `ui/src/App.tsx` ส่งต่อให้
- `ui/src/circuit/TrackMap.tsx`: `timeIndex` ที่เป็นทางเลือก, วงกลม `car-marker`
  ที่ตัวอย่างตามดัชนี ไม่แสดงเมื่อตัวอย่างเป็น null
- `ui/src/shell/shell.css`: สไตล์มุมมอง 3 มิติ, overlay, แถบเครื่องมือโหมดมุมมอง
- การทดสอบใหม่: `ui/src/viewport3d/scene.test.ts`,
  `ui/src/viewport3d/TrackView3D.test.tsx`,
  `ui/src/viewport3d/Shell3D.test.tsx`, `ui/src/shell/Timeline.test.tsx`,
  `ui/src/circuit/CarMarker.test.tsx` (10 การทดสอบ)

## ใครทำอะไร

- Codex เขียนโค้ด (`artifacts/codex317_task.md`, log
  `auto-loop-workbench/.loop/codex/20261129-070324.log`) และการแก้ไขหลังรีวิวพร้อมการทดสอบทั้งหมด
  (`artifacts/codex317_fix.md`, log
  `auto-loop-workbench/.loop/codex/20261129-070945.log`)
- Claude ติดตั้งแพ็กเกจ เขียน spec รีวิวด้วย `git diff` และพบว่า: (1) รอบแรกไม่ได้เขียน
  ไฟล์ทดสอบเลย (57 การทดสอบเท่าเดิม); (2) `TrackView3D` สร้าง geometry ใหม่ทั้งหมด
  ทุก tick ของไทม์ไลน์ (ทุก 50 ms ระหว่างเล่น); (3) ใช้ `Math.min(...spread)` หาช่วงความเร็ว
  แทน `finiteRange` Codex แก้ทั้งสามข้อในรอบที่สอง Claude รันทุก gate และเขียนเอกสาร

## การตัดสินใจ

- มุมมอง 3 มิติอยู่ใน workspace Circuit หลังปุ่มสลับ 2D/3D แผนที่ 2 มิติยังเป็นค่าเริ่มต้น
  การทดสอบ Circuit และ Simulate เดิมและการตรวจ `track-map` ของ e2e จึงไม่ได้รับผลกระทบ
- render เมื่อจำเป็นเท่านั้น (ไม่มี animation loop) เพื่อให้ CPU ว่างเป็นศูนย์
- สนามแบน (z = 0): ไม่มีข้อมูลความสูง overlay ระบุไว้
- ไทม์ไลน์ขยับเฉพาะเครื่องหมายรถ การเลื่อน cursor ของกราฟ telemetry ตามไทม์ไลน์เก็บไว้ทีหลัง
  (สิ่งที่ไม่ทำในแผน)
- bundle 800 kB (217 kB gzip) ทำให้ Vite เตือนเรื่องขนาด chunk เป็นคำเตือน ไม่ใช่ความล้มเหลว
  และการแบ่ง code ไม่อยู่ในขอบเขต

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ built`, คำเตือนขนาด chunk (799.95 kB) |
| `npm --prefix ui run test` | 0 | `Test Files 20 passed (20)`, `Tests 67 passed (67)` |
| `mv ui/node_modules artifacts/ui-node_modules-parked` แล้ว `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 `PASS`; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)` |
| `mv artifacts/ui-node_modules-parked ui/node_modules` แล้ว `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | `Ran 14 tests`, `OK` |
| Gate 4 อีกครั้งหลังคืน `ui/node_modules` | 0 | build OK, `Tests 67 passed (67)` |

Gate 5 (Playwright บน Edge) ไม่ได้รัน เป็นของแผนแถว "318"

## ข้อจำกัด

- ยังไม่ได้ตรวจการ render WebGL ในเบราว์เซอร์จริงในงานนี้: Vitest รันใน jsdom
  ด้วย renderer ปลอม เส้นทาง `WebGLRenderer` จริงและผลทางภาพจะถูกใช้ครั้งแรกใน Gate 5 /
  ภาพหน้าจอของการส่งงาน
- ไฟล์ทดสอบใหม่เขียนแน่น (หลายคำสั่งต่อบรรทัด) ต่างจากการทดสอบเก่าที่เขียนหลายบรรทัด
  พฤติกรรมครอบคลุม แต่สไตล์ยังไม่ดีนัก
- Level-0 เท่านั้น: เส้นทาง 3 มิติคือรอบ corridor สังเคราะห์ ไม่มีเรขาคณิตสนามจริง
  ไม่มีความสูง ไม่มีเรขาคณิตของรถ
- `verify.ps1` เต็มยังล้มที่ Gate 2 เมื่อมี `ui/node_modules` (รายงาน 312 ที่ยังเปิด)
  และใน runner ที่การทดสอบ bridge (รายงาน 308 ที่ยังเปิด)

## งานต่อไป

- แผนแถวถัดไป "315" (Work 318): บันทึก/โหลด setup และ diff, overlay เปรียบเทียบ run พร้อมค่าต่าง
- ทางเลือก: เชื่อม cursor ของกราฟ telemetry กับดัชนีไทม์ไลน์
