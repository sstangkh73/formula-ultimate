# รายงานปัญหา 343: list ของ residual รายรอบแสดงเป็น non-finite

ต้นฉบับภาษาอังกฤษ: `2026-11-30_343_residual-list-shown-non-finite.md`

Status: Resolved (แก้ใน Work 343)

## ปัญหา

แท็บ Residuals แสดง `lap_energy_residuals_j` ของ `aero_lap_race` เป็นสีแดง

## พบอย่างไร

ตรวจภาพจากคลิปเดโมที่อัด 2026-11-30

## เริ่มเกิดใน

helper ที่รับเฉพาะค่าเดี่ยวมากับ `e2eb470` (Work 315) และ executor ที่รายงาน list
มากับ `d59c6ff` (Work 339)

## ผลกระทบ

ผลที่ถูกต้องดูเหมือนผิด (ค่ามากสุดต่ำกว่า 2e-7 J, display tolerance 1 J) กระทบเฉพาะ
การแสดงผล ฟิสิกส์และผลที่เก็บไว้ไม่เปลี่ยน

## สาเหตุ

executor รายงาน residual ต่อรอบเป็น list แต่ `stateFor` ใน
`ui/src/results/residuals.ts` ถือว่าค่าที่ไม่ใช่ตัวเลขเป็น `non_finite`

## ทำไมเทสต์จับไม่ได้

unit test ใช้เฉพาะ residual ค่าเดี่ยว

## การแก้ไขและเทสต์ป้องกัน

แถว list แสดงและตัดสินจากสมาชิกที่แย่ที่สุด สมาชิกไม่ finite ยังทำให้แถวเป็น
`non_finite` เทสต์ใหม่ใน `residuals.test.ts` ล้มเหลวก่อนแก้ (`value: NaN`,
`state: non_finite`) และผ่านหลังแก้
