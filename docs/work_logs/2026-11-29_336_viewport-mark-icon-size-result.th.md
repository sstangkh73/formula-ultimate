# ผล Work 336: ให้ไอคอนมุม viewport มีขนาดเล็กตามเดิม

ต้นฉบับภาษาอังกฤษ: `2026-11-29_336_viewport-mark-icon-size-result.md`

แผน: `2026-11-29_336_viewport-mark-icon-size-plan.md`

รายงานปัญหา: `docs/problem_reports/2026-11-29_336_viewport-mark-icon-covers-view.md`

Status: Completed

ทำใน owner session Claude เขียนการแก้ loop ไม่ได้รันอยู่

## ไฟล์ที่เปลี่ยน

- `ui/src/shell/shell.css`: `.fu-viewport > svg` เปลี่ยนเป็น
  `.fu-viewport > svg:not(.fu-viewport-mark)` และ `.fu-viewport-mark` เพิ่ม
  `width: 22px; height: 22px; pointer-events: none`
- `auto-loop-workbench/acceptance/e2e/viewport-layout.spec.ts` (ใหม่ เป็น spec
  acceptance ที่ป้องกันการแก้): ใน Setup, Circuit, Simulate, Results และ AI Tune
  เครื่องหมายมุมต้องไม่เกิน 32 x 32 px และไม่มีไอคอน lucide ใดใน viewport กิน
  พื้นที่เกินหนึ่งในสี่
- รายงานปัญหา 336 (EN/TH) ตอนนี้เป็น Resolved
- แผนและผลนี้ (EN/TH)

## การตรวจสอบ

- spec ใหม่กับ CSS เดิม (build UI ด้วย `npm --prefix ui run build`):
  ล้มเหลวตามคาด `mark width` ได้ `770` ขีดจำกัด 32
- หลังแก้: `npx playwright test --config e2e-acceptance/<สำเนาที่ใช้พอร์ต 8790>`
  -> `7 passed (54.8s)` (spec ทั้งหมดของ Gate 5: ai-chat, viewport-layout และ
  workbench 5 ข้อ) ใช้พอร์ต 8790 เพราะแอป workbench ของผู้ใช้เปิดอยู่บน 8765
  สำเนานี้เปลี่ยนแค่พอร์ตและลบทิ้งหลังใช้
- `npm --prefix ui run test` -> exit 0
- `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3)
  -> `Ran 23 tests`, `OK`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gate 1-2) -> exit 0 (regression gate ผ่าน)

## ข้อจำกัด

- ไม่ได้รัน `verify.ps1` แบบเต็มในคำสั่งเดียว เพราะ Gate 5 ของมันใช้พอร์ต 8765
  ซึ่งแอปของผู้ใช้ใช้อยู่ Gate 3, 4 (build + unit test) และ 5 รันแยกตามที่ระบุ
- ยังไม่ได้ตรวจการแก้ในหน้าต่างที่ผู้ใช้เปิดอยู่ ต้องเปิดแอปใหม่ (หรือ reload
  หน้าต่าง) เพื่อโหลด build ใหม่

## งานต่อ

ไม่มี
