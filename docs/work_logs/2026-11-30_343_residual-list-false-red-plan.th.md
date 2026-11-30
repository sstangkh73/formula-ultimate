# แผน Work 343: residual ที่เป็น list ถูกแสดงเป็น non-finite

ต้นฉบับภาษาอังกฤษ: `2026-11-30_343_residual-list-false-red-plan.md`

Status: Completed

## วัตถุประสงค์

ไม่ให้แท็บ Residuals แสดง list ของ residual รายรอบที่ถูกต้องเป็นสีแดง

## ขอบเขตและไฟล์

- `ui/src/results/residuals.ts`, `ui/src/results/ResidualsPanel.tsx`
- `ui/src/results/residuals.test.ts` (เขียนเทสต์ที่ล้มเหลวก่อน)
- รายงานปัญหา 343 และ work log สองภาษา

list แสดงสมาชิกที่ค่าสัมบูรณ์มากที่สุดและจำนวนสมาชิก หากมีสมาชิกไม่ finite
แถวยังเป็น `non_finite` และ list ว่างเป็น `not_applicable` ไม่เปลี่ยน tolerance

## การตรวจสอบและเกณฑ์ความสำเร็จ

เทสต์ใหม่ล้มเหลวก่อนแก้และผ่านหลังแก้
`pwsh -NoProfile -File auto-loop-workbench/verify.ps1` exit 0 และ
`git diff --cached --check` exit 0

## ความเสี่ยงและสิ่งที่ไม่ทำ

ต้องไม่ซ่อนสมาชิกที่ผิดปกติ ไม่แก้ฟิสิกส์ API หรือ tolerance
