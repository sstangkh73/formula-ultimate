# ผล Work 321: ให้ Gate 2 ผ่านใน verify ที่ runner รันเอง

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_321_gate2-runner-environment-fixes-result.md`

แผน: `2026-11-29_321_gate2-runner-environment-fixes-plan.md`

รายงานบั๊ก (Resolved ทั้งสอง):
- `docs/problem_reports/2026-11-29_308_bridge-test-resolves-wsl-bash.md` (เกิดใน `dbb2904`/Work 307)
- `docs/problem_reports/2026-11-29_312_bilingual-test-scans-ui-node-modules.md` (ขัดกันระหว่าง `6b2d4cd` และ `a468cfd`/Work 300)

## ไฟล์ที่เปลี่ยน

- `tests/test_workbench_loop_failover.py`: `find_bash()` หา Git Bash จากที่ติดตั้ง `git` บน Windows และไม่คืนตัวเรียกใน WindowsApps;
  `bash -n` รันกับ `auto-loop-workbench/tools/codex.sh` ด้วย `cwd=ROOT`; เทสต์ใหม่ `test_windowsapps_launcher_first_on_path_is_not_used`
- `tests/test_repository_contract.py`: `node_modules` ใน `excluded_parts`
- รายงานบั๊กทั้งสองและฉบับไทย: `Status: Resolved`
- `auto-loop-workbench/progress.md`, `progress.th.md`: รายการใน Bugs, ยกเลิกขั้นตอน "ย้าย `ui/node_modules` ออก", log ของ Work 321
- แผนและผลคู่นี้ ทั้งภาษาอังกฤษและไทย

## คำสั่งและผล

| คำสั่ง | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_loop_failover` โดยวางโฟลเดอร์ WindowsApps ไว้หน้าสุดของ `PATH` (`Get-Command bash` = `...\WindowsApps\bash.exe`) | 0 | `Ran 14 tests`, `OK` |
| `python -m unittest tests.test_repository_contract` โดยมี `ui/node_modules` อยู่ | 0 | `Ran 6 tests`, `OK` (ก่อนหน้านี้ fail 177 subtest) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` โดยมี `ui/node_modules` อยู่ | 0 | Gate 1 PASS; Gate 2 `Ran 1273 tests in 577.984s`, `OK (skipped=11)` |

## ข้อจำกัด

- บน Windows ที่ไม่มี Git for Windows เทสต์ bridge จะถูกข้ามแทนการ fail เพราะไม่มี bash ที่ใช้ได้

## งานต่อเนื่อง

ลูปไม่ต้องย้าย `ui/node_modules` ออกอีก และ verify ของ runner เองผ่าน Gate 2 ได้
