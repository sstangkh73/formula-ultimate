# ผลของ Work 332: สคริปต์เริ่มระบบคำสั่งเดียวและคู่มือผู้ใช้ workbench

ต้นฉบับภาษาอังกฤษ: `2026-11-29_332_workbench-start-script-and-guide-result.md`

แผน: `2026-11-29_332_workbench-start-script-and-guide-plan.md`

Status: Completed

## ไฟล์ที่เปลี่ยน

- `scripts/run_workbench.ps1` (ใหม่): ติดตั้งแพ็กเกจ UI เมื่อไม่มี
  `ui/node_modules`, build UI, ตรวจ FastAPI/uvicorn, เพิ่ม `src` ใน
  `PYTHONPATH` แล้วเริ่ม
  `python -m formula_ultimate.workbench --host 127.0.0.1 --port P --data-dir D --static-dir ui/dist`
  พารามิเตอร์ `-Port`, `-DataDir`, `-SkipInstall`, `-SkipBuild`; exit code 2
  (พอร์ตผิด), 3 (ไม่พบเครื่องมือ), 4 (`-SkipBuild` แต่ไม่มี `ui/dist`), 5 (ไม่มี
  extra) นอกนั้นเป็นรหัสของคำสั่งที่ล้มเหลว
- `tests/test_workbench_start_script.py` (ใหม่ 9 เทสต์ ใช้เฉพาะ stdlib)
- `docs/workbench/USER_GUIDE.md` และ `USER_GUIDE.th.md` (ใหม่): สคริปต์เริ่มระบบ
  ผังหน้าจอ ปุ่มลัด สาม studies ทุก workspace, bottom panel, ความหมายของ Level-0,
  provider ของผู้ช่วยและตัวแปรสภาพแวดล้อม, การแก้ปัญหา
- คู่แผน/ผลนี้, `auto-loop-workbench/progress.md` และ `progress.th.md`

## การตัดสินใจ

- ทำแถว 319 ก่อนแถว 318 เพราะ `verify.ps1` หยุดที่ Gate 3 จากไฟล์ hand-in ที่ยัง
  ไม่มี และการรันสคริปต์ Gate 5 แยกต้องขออนุมัติ ซึ่ง loop ที่ไม่มีคนเฝ้าไม่ได้รับ
  แถว 319 ถูกแบ่ง: สคริปต์เริ่มระบบและคู่มือทำที่นี่ ส่วน demo setups และภาพหน้าจอ
  เป็นงานถัดไป
- การแก้หลังรีวิว: สคริปต์ของ Codex ใช้ `Write-Error` ตามด้วย `exit N` หลัง
  `$ErrorActionPreference = 'Stop'` ซึ่งทำให้ `Write-Error` throw และสคริปต์ออก
  ด้วยรหัส 1 แทนรหัสที่ระบุไว้ จึงเปลี่ยนเป็น helper `Stop-Workbench` ที่เขียนลง
  stderr แล้วออกด้วยรหัสที่กำหนด และเพิ่ม `test_error_exits_keep_their_exit_codes`
- คู่มือเขียนจาก source ของ UI (`ui/src/shell/workspaces.ts`, `useShortcuts.ts`,
  panels) และทะเบียน study ไม่ได้เขียนจากแผน

## การตรวจสอบ

| คำสั่ง | Exit | ผลลัพธ์ |
|---|---|---|
| `python -m unittest tests.test_workbench_start_script -v` | 0 | `Ran 9 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 0 | Gate 1 PASS; Gate 2 `Ran 1307 tests`, `OK (skipped=11)`; Gate 3 `Ran 23 tests`, `OK`; Gate 4 build OK, `116 passed`; Gate 5 `6 passed (34.7s)`; `ALL GATES PASSED` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (หลังเขียนเอกสาร) | 0 | `REGRESSION GATES PASSED (1-2)` |

Gate 5 รัน spec e2e ทั้งหกบน Edge ที่ติดตั้งไว้ รวมถึง `ai-chat.spec.ts` (แชต AI
รัน study ผ่านเครื่องมือ) และแผนที่สนามแบบ closed-loop ดังนั้นแผนแถว 318 ไม่ต้อง
แก้โค้ด หลักฐานคือการรันนี้

## ข้อจำกัด

- ไม่ได้รันสคริปต์เริ่มระบบตั้งแต่ต้นจนจบ (มันเริ่มเซิร์ฟเวอร์ที่ทำงานยาว) ตรวจด้วย
  เทสต์แบบ static, parser ของ PowerShell และเทสต์ออกก่อนด้วย `-Port 0` ส่วน Gate 5
  เริ่มเซิร์ฟเวอร์ด้วยคำสั่งเดียวกันเอง
- Demo setups และภาพหน้าจอใต้ `artifacts/` (ส่วนที่เหลือของแถว 319) ยังไม่ได้ทำ
- ผลลัพธ์ทั้งหมดยังเป็น Level-0

## งานต่อไป

งานถัดไป: ส่วนที่เหลือของแถว 319: demo setups และภาพหน้าจอใต้ `artifacts/` และ
ตรวจสุดท้ายว่า `verify.ps1` ออกด้วย 0 บน tree ที่ commit แล้วและสะอาด
