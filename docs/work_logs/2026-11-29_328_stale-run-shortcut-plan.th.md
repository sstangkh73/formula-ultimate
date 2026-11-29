# แผน Work 328: ตัวจัดการปุ่มลัด `r` ค้าง (bug 328)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_328_stale-run-shortcut-plan.md`

Status: Completed

## Objective

ปุ่มลัดเรียก `onRun`, `onStop` และ `onFit` ล่าสุดเสมอ
รายงานปัญหา: `docs/problem_reports/2026-11-29_328_stale-run-shortcut-handler.md`

## Scope and planned files

- `ui/src/shell/useShortcuts.ts`: เก็บ callback ใน ref ที่อัปเดตใน
  `useLayoutEffect` ลงทะเบียน listener ครั้งเดียว
- ไฟล์ใหม่ `ui/src/shell/useShortcuts.test.tsx`: เทสต์ถดถอยแบบกำหนดผลได้
  (ล้มกับ hook เดิม) พร้อมตรวจเป้าหมายฟอร์มและปุ่ม modifier
- รายงานปัญหา แผนนี้ ผลลัพธ์ และไฟล์ progress (อังกฤษและไทย)

## Validation

- `npm --prefix ui run test -- src/shell/useShortcuts.test.tsx src/run/useRunManager.test.tsx`
- พิสูจน์ว่าเทสต์ใหม่ล้มกับ hook เดิม (คัดลอกจาก `git show HEAD:`)
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  แล้วรัน verify เต็ม (แตะ UI)

## Success criteria

เทสต์ใหม่ผ่านเมื่อแก้แล้วและล้มกับ hook เดิม Gate 1, 2 และ 4 ผ่าน

## Risks

คาดว่า Gate 3 ล้มที่เทสต์ของ Work 327 (แถว 317a, 317b, 319 ยังไม่ได้สร้าง)
และ Gate 5 ล้มที่ spec แชท AI (แถว 317c)

## Non-goals

ไม่เปลี่ยน API ฟิสิกส์ หรือเลย์เอาต์ แถว 317a เป็นต้นไปเป็นงานถัดไป
