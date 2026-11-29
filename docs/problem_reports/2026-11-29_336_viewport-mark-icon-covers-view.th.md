# รายงานปัญหา 336: ไอคอนมุม viewport ขยายจนบังทั้งหน้าจอ

ต้นฉบับภาษาอังกฤษ: `2026-11-29_336_viewport-mark-icon-covers-view.md`

Status: Resolved (fixed in Work 336)

## ปัญหา

มีเส้นรูปลูกบาศก์สีฟ้าขนาดใหญ่บัง viewport ตรงกลาง เส้นกราฟของรัน ข้อความ
"No run selected" และชื่อ study ถูกวาดอยู่ข้างหลังและถูกบังบางส่วน

## พบได้อย่างไร

ผู้ใช้แจ้งพร้อมภาพหน้าจอหลังเปิด workbench จาก shortcut บน Desktop (หน้าต่างแอป
ของ Work 333) วันที่ 2026-11-29

## เกิดขึ้นใน

`d385b34` (Work 313) ซึ่งเพิ่มทั้งกฎ CSS `.fu-viewport > svg` ใน
`ui/src/shell/shell.css` และไอคอน `<Box className="fu-viewport-mark" size={22} />`
ใน `ui/src/shell/Viewport.tsx`

## ผลกระทบ

ทุก workspace ที่แสดง viewport อ่านยาก ไม่มีผลฟิสิกส์ บันทึกรัน หรือคำตอบของ API
เปลี่ยน เป็นบั๊กด้านการแสดงผลเท่านั้น

## สาเหตุ

`.fu-viewport > svg { width: 100%; height: 100%; }` ตั้งใจใช้กับภาพ viewport
หลัก แต่ไอคอน `Box` ของ lucide ก็แสดงเป็น `<svg>` ที่เป็นลูกโดยตรงของ
`.fu-viewport` กฎนี้จึงยืดเครื่องหมายมุมขนาด 22 px ให้เต็มขนาด viewport กฎนี้
(specificity 0,1,1) ชนะ attribute `width="22" height="22"` ของไอคอน เพราะ CSS
มีลำดับสูงกว่า presentation attribute

## ทำไมการทดสอบไม่พบ

Vitest รันใน jsdom ซึ่งไม่คำนวณ layout ส่วนการทดสอบ end-to-end ใน Gate 5 ตรวจว่า
element มองเห็นได้ แต่ไม่ตรวจขนาดหรือการทับกัน

## การแก้

Work 336: กฎขนาดเต็มข้ามเครื่องหมายมุมแล้ว
(`.fu-viewport > svg:not(.fu-viewport-mark)`) และ `.fu-viewport-mark` มีขนาด
22 px ชัดเจนพร้อม `pointer-events: none`

## การทดสอบกันถดถอย

spec ใหม่ของ Gate 5 `auto-loop-workbench/acceptance/e2e/viewport-layout.spec.ts`
วัดเครื่องหมายมุมในทุก workspace (ไม่เกิน 32 px) และตรวจว่าไม่มีไอคอนใน viewport
กินพื้นที่เกินหนึ่งในสี่ ก่อนแก้ล้มเหลวด้วยความกว้าง 770 px หลังแก้ผ่าน
