# แผน Work 301: หยุด Workbench Loop เมื่อ agent ทำงานไม่ได้

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-28_301_workbench-loop-agent-health-plan.md`

รายงานบั๊ก: `docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md`

## วัตถุประสงค์

แก้บั๊กจาก Work 300 (`a468cfd`): runner วนรอบต่อและรัน verify 10 นาทีทุกรอบ ทั้งที่ `claude -p` login ไม่ผ่าน

## ขอบเขต

- ไฟล์ใหม่ `auto-loop-workbench/tools/agent-health.ps1` (`Get-AgentFailureReason`)
- `auto-loop-workbench/run-loop.ps1`: probe agent ใน preflight (ก่อน verify รอบแรก), ตรวจความล้มเหลวหลังรอบที่ไม่มี
  commit และไม่มีการเปลี่ยนแปลง (ก่อน verify), exit code 5, บรรทัด `STOPPED:` ใน `history.txt`,
  เพิ่ม helper เข้าไฟล์ที่ป้องกัน
- `auto-loop-workbench/README.md` (+ `.th.md`): exit code 5 และวิธีแก้
- regression test ใหม่ `tests/test_workbench_loop_agent_health.py`
- `auto-loop-workbench/progress.md` (+ `.th.md`): รายการใน Bugs, log ของ Work 301, เลขว่างถัดไป 302

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_loop_agent_health` ผ่าน (และ fail ก่อนมี helper)
2. PowerShell parser: error 0 ใน `run-loop.ps1` และ `agent-health.ps1`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` คืนค่า 0 (Gate 1 และ 2)
4. หลัง commit: `run-loop.ps1 -PreflightOnly` คืนค่า 0

## เกณฑ์ความสำเร็จ

login ไม่ผ่านแล้วลูปหยุดภายในไม่กี่วินาที ด้วย exit code 5 และข้อความชัดเจน แทนที่จะเริ่มรอบใหม่

## ความเสี่ยง

- pattern ข้อความอาจตรงกับ output ปกติของ agent วิธีลด: ตรวจเฉพาะรอบที่ไม่มี commit และไม่มีการเปลี่ยนแปลง
- probe ใช้การเรียกโมเดลสั้นๆ หนึ่งครั้งต่อการเริ่มลูป

## สิ่งที่ไม่ทำ

- ไม่แก้ gate ของ verify, acceptance test, PROMPT หรือ GOAL
- ไม่มีโค้ด workbench (Work 302 เป็นต้นไป)
