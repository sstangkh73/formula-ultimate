# แผน Work 321: ให้ Gate 2 ผ่านใน verify ที่ runner รันเอง

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_321_gate2-runner-environment-fixes-plan.md`

รายงานบั๊ก:
- `docs/problem_reports/2026-11-29_308_bridge-test-resolves-wsl-bash.md`
- `docs/problem_reports/2026-11-29_312_bilingual-test-scans-ui-node-modules.md`

## วัตถุประสงค์

Gate 2 fail ในทุก verify ที่ runner รัน (`verify=2` ใน `history.txt` ตั้งแต่รอบที่ 2 ถึง 13) ลูปจึงไปถึงสถานะ "เสร็จ" ไม่ได้
เจ้าของขอให้แก้ทั้งสองสาเหตุตอนนี้ เทสต์ทั้งสองถูกป้องกันจากการแก้ของลูป งานนี้จึงทำใน session ของเจ้าของ

## ขอบเขต

- `tests/test_workbench_loop_failover.py` (บั๊กจาก Work 307, `dbb2904`): บน Windows ให้หา Git Bash จากที่ติดตั้ง `git`
  แทน `bash` ตัวแรกบน `PATH` (ซึ่งเป็นตัวเรียกของ WSL ใน environment ของ runner) และรัน `bash -n` กับ path แบบสัมพัทธ์
  ใน repository ด้วย `cwd=ROOT` เพิ่ม regression test ที่วางโฟลเดอร์ WindowsApps ไว้หน้าสุดของ `PATH`
- `tests/test_repository_contract.py`: เพิ่ม `node_modules` ในรายการโฟลเดอร์ที่ยกเว้นของเทสต์ Markdown สองภาษา
  Markdown ของ package ภายนอกไม่ใช่เอกสารที่โปรเจกต์ดูแล
- report ทั้งสอง: `Status: Resolved (Work 321)`
- `auto-loop-workbench/progress.md` (+ `.th.md`): รายการใน Bugs, log ของ Work 321, ยกเลิกขั้นตอนชั่วคราว
  "ย้าย `ui/node_modules` ออก"

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_loop_failover` ผ่าน รวมเทสต์ใหม่ ในเครื่องที่มีทั้ง Git Bash และ WindowsApps
2. เมื่อมี `ui/node_modules`: `python -m unittest tests.test_repository_contract` ผ่าน (ก่อนหน้านี้ fail 177 subtest)
3. เมื่อมี `ui/node_modules`: `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` คืนค่า 0

## สิ่งที่ไม่ทำ

- ไม่แก้ runner, gate ของ verify หรือเทสต์อื่น
- ไม่เปลี่ยนกฎสองภาษาของเอกสารโปรเจกต์
