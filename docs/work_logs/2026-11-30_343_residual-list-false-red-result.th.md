# ผล Work 343: residual ที่เป็น list ถูกแสดงเป็น non-finite

ต้นฉบับภาษาอังกฤษ: `2026-11-30_343_residual-list-false-red-result.md`

Status: Completed

ไฟล์: `ui/src/results/residuals.ts`, `ResidualsPanel.tsx`,
`residuals.test.ts`, `ui/src/api/types.ts` (ชนิด list ไม่ได้ระบุในแผน) และรายงาน
ปัญหา 343

การตัดสินใจ: ตัดสินแถว list จากสมาชิกที่แย่ที่สุด และไม่ซ่อนสมาชิกที่ไม่ finite

## การตรวจสอบ

- `npx vitest run src/results/residuals.test.ts` ก่อนแก้: 1 failed, 2 passed
  (`value: NaN`, `state: non_finite`)
- `npx vitest run src/results` หลังแก้: 18 passed
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`: exit 0, repository 1369
  tests OK (11 skipped), API 45 tests OK, UI 131 และ e2e 9 ผ่าน
- `git diff --cached --check`: exit 0

ข้อจำกัด: ไม่มี end-to-end test อ่านแถวนี้ งานต่อ: ไม่มีที่จำเป็น
