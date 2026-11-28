# ผลงาน Work 316: พื้นที่ทำงาน Circuit พร้อมการ์ดแคตตาล็อกและแผนที่สนาม 2 มิติ

ต้นฉบับภาษาอังกฤษ: `2026-11-29_316_workbench-circuit-track-map-result.md`

Status: Completed

แผน: `2026-11-29_316_workbench-circuit-track-map-plan.md`

## สิ่งที่เปลี่ยน

- `ui/src/circuit/geometry.ts` (ใหม่): `boundsOf`, `makeProjection` (สเกล px/m
  เดียวทั้งสองแกน จัดกึ่งกลาง กลับแกน y ช่วงศูนย์ถือเป็น 1 m), `polylinePath`,
  `speedSegments` (วาดคู่จุดเฉพาะเมื่อทั้งสองจุดและความเร็วต้นช่วงเป็นค่าจำกัด
  null/NaN ตัดเส้น ไม่ประมาณค่าเติม), `speedColour` (สเกลลำดับ 3 จุด `#2b5c8a` →
  `#69b7ff` → `#f3bd54`), `finiteRange`
- `ui/src/circuit/TrackMap.tsx` (ใหม่): `<svg data-testid="track-map">` มีเส้นกลาง
  corridor (`track-centreline`, ปิดด้วย `Z` เมื่อเป็นวงปิด) จุดเริ่ม ช่วงเส้นทางรถ
  (`car-path-segment`) ระบายสีตาม `speed_mps` คำอธิบายสีแสดงค่าต่ำสุด/สูงสุดเป็น
  m/s แถบสเกลเป็นเมตรที่ยาว 60–200 px ที่ระดับซูมปัจจุบัน และ `claim_level` ของ
  corridor พร้อม id (`track-claim`) เมื่อไม่มีเส้นทางรถจะแสดง
  "No corridor_lap run on this corridor yet"
- `ui/src/circuit/CircuitCatalogue.tsx` (ใหม่): ปุ่มสลับ corridor
  (`corridor-option-<id>`, `aria-pressed`, ความยาวเป็น m, closed/open) และการ์ด
  สนาม (`circuit-card`: ชื่อ ประเทศ ความยาวรอบเป็น m จำนวนรอบ จำนวนโค้ง ป้าย
  "no centreline") พร้อมหมายเหตุว่ารอบรันบน corridor สังเคราะห์เท่านั้น มีสถานะ
  กำลังโหลดและข้อผิดพลาด `role="alert"`
- `ui/src/shell/Viewport.tsx`: เพิ่ม `content` และ `className` แบบเลือกได้ ถ้าไม่
  ให้ก็เรนเดอร์เหมือนเดิมทุกประการ
- `ui/src/shell/Shell.tsx`: `catalogueClient` แบบเลือกได้ แคตตาล็อกโหลดครั้งเดียว
  เมื่อเข้าพื้นที่ทำงาน Circuit ครั้งแรก ข้อผิดพลาดแสดงในแคตตาล็อกและ Console
  (`Catalogue error: ...`) การรัน `corridor_lap` ที่ completed เลือก
  `replay.corridor_id` ของตน เทเลเมทรีรถส่งให้แผนที่เฉพาะเมื่อเป็นของการรันนั้น
  และ corridor ที่แสดงอยู่
- `ui/src/App.tsx`: ชนิด client เพิ่ม `listCircuits`, `listCorridors` ส่งเป็น
  `catalogueClient`
- `ui/src/api/types.ts`: ฟิลด์เลือกได้ของ `Circuit` คือ `country`, `turns`,
  `has_centreline` และของ `Corridor` คือ `length_m`, `claim_level` (เฉพาะชนิด
  Codex แก้ไฟล์นี้แม้สเปกห้าม ยอมรับเพราะเป็นการแก้ชนิดเท่านั้น)
- `ui/src/shell/shell.css`: แถว flex ของมุมมอง circuit คอลัมน์แคตตาล็อก 220 px
  และเลื่อน view cube ไปทางซ้ายของคอลัมน์ในพื้นที่ทำงาน Circuit
- เทสต์ (ใหม่): `ui/src/circuit/geometry.test.ts`,
  `ui/src/circuit/TrackMap.test.tsx`, `ui/src/circuit/CircuitShell.test.tsx`
  (12 เทสต์ รวมทั้ง UI 57)

## ผู้ทำ

- Codex เขียนโค้ดและเทสต์จาก `artifacts/codex316_task.md` (log
  `auto-loop-workbench/.loop/codex/20261129-063005.log`) vitest ของ Codex
  spawn ไม่ได้ (`EPERM`) แต่ tsc และ build ผ่าน
- Claude เขียนสเปก รีวิวด้วย `git diff` และแก้หลังรีวิว
  (`artifacts/trackmap_patch.py`): แถบสเกลไม่คิดระดับซูมและตกไปใช้ 10 m จนวาดเกิน
  viewBox 800 px ไป 380 px (ตอนนี้คูณด้วยซูม ตัวเลือก 0.1 m–5 km มีเทสต์ถดถอยที่ซูม
  0.2/1/8); เส้นทางสำรองเมื่อไม่มีช่องความเร็วเชื่อมจุดข้าม null (ตอนนี้วาดเป็นช่วง
  ที่ตัดได้); คำอธิบายสีทับป้าย "View:" (เลื่อนลง); assertion ของ Codex ผิดสองจุด
  (หา `'B'` ในข้อความปุ่มที่ไม่มี และ `getByText` กับข้อความที่แยกโหนด) Claude
  เพิ่มเทสต์ใหม่สองเทสต์

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `npm --prefix ui run test` (ครั้งแรก โค้ดของ Codex) | 1 | `2 failed \| 53 passed` (assertion ที่ผิดข้างต้น) |
| `npm --prefix ui run test` (หลังแก้) | 0 | `Tests 57 passed (57)` |
| `npm --prefix ui run build` | 0 | `built in 574ms` |
| `mv ui/node_modules artifacts/ui-node_modules-parked` แล้ว `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 0 | `Ran 14 tests`, `OK` |
| `npm --prefix ui run build && npm --prefix ui run test` (Gate 4 หลังคืน node_modules) | 0 | `Tests 57 passed (57)` |

ไม่ได้รัน Gate 5 (Playwright e2e) ซึ่งเป็นของ Work 321 (แถว "318" ในแผน)

## ข้อจำกัด

- corridor เป็นเรขาคณิตสังเคราะห์ระดับ Level-0 แคตตาล็อกสนามจริงไม่มีเส้นกลาง
  สนามจริงจึงแสดงเป็นการ์ดเท่านั้น
- ความเร็วคือระยะเชิงพื้นที่ต่อขั้นของโมเดลหารด้วยช่วงเวลา แสดงตามที่ได้ สเกลสีอิง
  ค่าต่ำสุด/สูงสุดของการรันนั้นเอง
- ยังไม่ได้ตรวจในเบราว์เซอร์จริงในงานนี้ (ไม่ได้รัน Playwright) กฎไม่เลื่อนแนวนอน
  ที่ 1280 px ทำได้ด้วยการออกแบบเลย์เอาต์ (คอลัมน์ 220 px คงที่ แผนที่
  `min-width: 0`) และจะตรวจด้วย Gate 5 ภายหลัง

## งานต่อไป

- ถัดไป: Work 317 แถว "314" ในแผน: วิวพอร์ต 3 มิติ (three.js เวอร์ชันแน่นอนที่
  Claude ติดตั้ง) พร้อม view cube และ nav bar การเล่นซ้ำบนไทม์ไลน์ขยับรถ
