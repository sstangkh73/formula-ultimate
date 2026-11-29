# รายงานปัญหา 328: ปุ่มลัด `r` อาจเรียกตัวจัดการรันที่ค้างจากเรนเดอร์ก่อน

ต้นฉบับภาษาอังกฤษ: `2026-11-29_328_stale-run-shortcut-handler.md`

Status: Resolved (fixed in Work 328)

## Problem

การกด `r` ทันทีหลังรายการ study โหลดเสร็จอาจถูกเพิกเฉย ใน 1 จาก 5 ครั้งของการรัน
Vitest เต็มชุดระหว่าง Work 325 เทสต์
`src/run/useRunManager.test.tsx > starts from the r shortcut` ล้มเพราะ
`createRun` ถูกเรียก 0 ครั้ง ทั้งที่ `run-button` เปิดใช้งานแล้ว

## How it was found

เทสต์ไม่เสถียรที่บันทึกไว้ใน progress ของ Work 325 พบสาเหตุโดยอ่าน
`ui/src/shell/useShortcuts.ts` ใน Work 328

## Introduced in

`d385b34` (Work 313) ซึ่งเพิ่ม `ui/src/shell/useShortcuts.ts`

## Impact

ผู้ใช้ที่กด `r` (หรือ `Escape`, `f`) ในช่วงสั้น ๆ หลังสถานะเปลี่ยนจะเรียก callback
ของเรนเดอร์ก่อนหน้า: รันอาจไม่เริ่ม หรือ Stop อาจทำงานกับสถานะเก่า
ไม่มีผลลัพธ์ฟิสิกส์ใดเปลี่ยน

## Root cause

hook ผูก listener `keydown` ภายใน `useEffect` (passive effect) โดยมี callback
อยู่ใน dependency list หลัง commit ที่เปิด `run-button` DOM อัปเดตก่อนที่
passive effect จะผูก listener ใหม่ ดังนั้นเหตุการณ์คีย์ในช่วงนั้นไปถึง closure
`onRun` เก่าที่ยังไม่เห็น study ที่โหลดแล้ว

## Fix

เก็บ callback ล่าสุดใน ref ที่อัปเดตใน `useLayoutEffect` (ทำงานใน commit เดียวกัน
ก่อนจะมีเหตุการณ์ใดถูกจัดการ) และลงทะเบียน listener ครั้งเดียว

## Regression test

ไฟล์ใหม่ `ui/src/shell/useShortcuts.test.tsx`: คอมโพเนนต์ส่ง `keydown` ของ `r`
จาก layout effect ทันทีหลัง callback `onRun` เปลี่ยน hook เดิมเรียก callback เก่า
hook ที่แก้แล้วเรียก callback ใหม่
