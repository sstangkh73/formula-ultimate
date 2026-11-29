# แผน Work 336: ให้ไอคอนมุม viewport มีขนาดเล็กตามเดิม

ต้นฉบับภาษาอังกฤษ: `2026-11-29_336_viewport-mark-icon-size-plan.md`

Status: Completed

รายงานปัญหา: `docs/problem_reports/2026-11-29_336_viewport-mark-icon-covers-view.md`

## วัตถุประสงค์

แก้บั๊กที่ไอคอน `Box` ขนาด 22 px ที่มุมถูกยืดจนบังทั้ง viewport และเพิ่มการทดสอบ
ที่จับบั๊กนี้ได้

## ขอบเขต

- `ui/src/shell/shell.css`: จำกัดกฎขนาดเต็มให้ใช้กับภาพหลักเท่านั้น
  (`.fu-viewport > svg:not(.fu-viewport-mark)`) และกำหนดขนาด 22 px กับ
  `pointer-events: none` ให้ `.fu-viewport-mark` ชัดเจน
- spec acceptance ใหม่ที่ป้องกันการแก้
  `auto-loop-workbench/acceptance/e2e/viewport-layout.spec.ts` (แก้ใน owner
  session ขณะ loop หยุดอยู่): ในทุก workspace เครื่องหมายมุมต้องไม่เกิน 32 px
  และภาพ viewport หลักต้องกินพื้นที่ส่วนใหญ่ของ viewport
- ตั้งรายงานปัญหา 336 (EN/TH) เป็น Resolved และเขียนแผนนี้กับผล (EN/TH)

## การตรวจสอบ

- `npm --prefix ui run build` และ `npm --prefix ui run test`
- รัน Playwright ของ Gate 5 ครั้งแรกกับ CSS เดิมเพื่อดูว่าการทดสอบใหม่ล้มเหลว
  จากนั้นรันกับการแก้เพื่อดูว่าทุก spec ผ่าน
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (ทุก gate)
- `git diff --cached --check`

## เกณฑ์ความสำเร็จ

spec ใหม่ล้มเหลวก่อนแก้และผ่านหลังแก้ และทุก gate ผ่าน

## ความเสี่ยง

workspace อื่นอาจส่ง `content` ของ viewport เอง การทดสอบครอบคลุมทุก workspace
จึงจะเห็นการทับกันจุดอื่นด้วย

## สิ่งที่ไม่ทำ

ไม่ออกแบบหน้าตาส่วนอื่นใหม่ ไม่แก้เซิร์ฟเวอร์ แบบจำลองฟิสิกส์ หรือแบบจำลองการจำลอง
