# ผลลัพธ์ Work 328: ตัวจัดการปุ่มลัด `r` ค้าง (bug 328)

ต้นฉบับภาษาอังกฤษ: `2026-11-29_328_stale-run-shortcut-result.md`

Status: Completed

รายงานปัญหา: `docs/problem_reports/2026-11-29_328_stale-run-shortcut-handler.md` (Resolved)

## Files changed

- `ui/src/shell/useShortcuts.ts`: เก็บ callback ใน `useRef` ที่อัปเดตใน
  `useLayoutEffect` listener `keydown` ของ window ลงทะเบียนครั้งเดียวและถูกลบ
  เมื่อ unmount กฎของคีย์ไม่เปลี่ยน
- `ui/src/shell/useShortcuts.test.tsx` (ใหม่ 4 เทสต์): เทสต์ถดถอยที่ส่ง `r`
  จาก layout effect ทันทีหลัง `onRun` เปลี่ยน การส่งปุ่มลัด การกรอง modifier
  และเป้าหมายฟอร์ม และการ unmount
- รายงานปัญหา แผน ผลลัพธ์ และไฟล์ progress (อังกฤษและไทย)

## Decisions

- ใช้ layout effect ไม่ใช่การเขียน ref ระหว่างเรนเดอร์ ref จึงเปลี่ยนเฉพาะ
  เรนเดอร์ที่ commit แล้ว
- เทสต์ถดถอยกำหนดผลได้แน่นอน ไม่ขึ้นกับจังหวะ scheduler ต่างจากเทสต์
  `useRunManager` ที่ไม่เสถียรซึ่งเผยบั๊กนี้

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run test -- src/shell/useShortcuts.test.tsx src/run/useRunManager.test.tsx` | 0 | `Tests 13 passed (13)` |
| ไฟล์เทสต์เดียวกันเมื่อคืน hook ของ `HEAD` | 1 | `expected [ 1 ] to deeply equal [ 2 ]`, `1 failed, 3 passed` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests`, `OK (skipped=11)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1, 2 PASS; Gate 3 `Ran 23 tests`, `FAILED (failures=9)` (ตามคาด: เทสต์ของ Work 327 สำหรับแถว 317a, 317b, 319) |
| `npm --prefix ui run build` แล้ว `npm --prefix ui run test` | 0 | `built in 1.46s`; `Test Files 32 passed (32)`, `Tests 111 passed (111)` |

## Limitations

- ไม่ได้รัน Gate 5 เพราะ verify หยุดที่ Gate 3 ที่ล้ม
- เทสต์เดิมที่ไม่เสถียรล้มประมาณ 1 ใน 5 ครั้ง ไม่ได้รันซ้ำหลายครั้ง
  เทสต์ใหม่พิสูจน์สาเหตุโดยตรงแทน

## Follow-up

Work 329: แผนแถว 317a (ชั้น provider)

Done by: Codex เขียนการแก้และเทสต์ (log
`auto-loop-workbench/.loop/codex/20261129-142732.log`) Claude หาสาเหตุ
รีวิว diff เพิ่มการลบ input ในเทสต์หนึ่ง และตรวจสอบ
