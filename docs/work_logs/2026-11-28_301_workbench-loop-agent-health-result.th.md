# ผล Work 301: หยุด Workbench Loop เมื่อ agent ทำงานไม่ได้

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-28_301_workbench-loop-agent-health-result.md`

แผน: `2026-11-28_301_workbench-loop-agent-health-plan.md`

รายงานบั๊ก: `docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md` (Resolved)

## ไฟล์ที่เปลี่ยน

- `auto-loop-workbench/tools/agent-health.ps1` (ใหม่): `Get-AgentFailureReason`
- `auto-loop-workbench/run-loop.ps1`: โหลด helper, ป้องกันไฟล์ helper, probe `claude -p` ใน preflight ก่อน verify รอบแรก,
  ตรวจทุกรอบที่ไม่มี commit และไม่มีการเปลี่ยนแปลงก่อน verify, exit code 5 และบรรทัด `STOPPED:` ใน `history.txt`
- `auto-loop-workbench/README.md`, `README.th.md`: exit code 5
- `auto-loop-workbench/progress.md`, `progress.th.md`: รายการใน Bugs, log ของ Work 301
- `tests/test_workbench_loop_agent_health.py` (ใหม่ 6 เทสต์)
- รายงานบั๊กคู่นี้ และแผนกับผลคู่นี้ ทั้งภาษาอังกฤษและไทย

## การตัดสินใจ

- pattern ข้อความครอบคลุม login error, usage หรือ rate limit และ exit ไม่เป็นศูนย์ ตรวจเฉพาะรอบที่ไม่มีการเปลี่ยนแปลง
  คำใน output ปกติจึงหยุดรอบที่ทำงานได้จริงไม่ได้
- probe รันก่อน verify รอบแรกที่ใช้ 10 นาที จึงรู้ภายในไม่กี่วินาทีว่า login ไม่ผ่าน
- งานแก้นี้ใช้เลข 301 item ในแผนที่ติดเลข 301 (โครง package) ใช้ 302 และ item ถัดไปใช้เลขว่างถัดไป

## คำสั่งและผล

| คำสั่ง | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_loop_agent_health` ก่อนมี helper | 1 | `FAILED (failures=6, errors=1)` |
| คำสั่งเดียวกัน หลังแก้ | 0 | `Ran 6 tests`, `OK` |
| PowerShell `Parser::ParseFile` กับ `run-loop.ps1`, `agent-health.ps1` | 0 | error 0 ทั้งสองไฟล์ |
| probe `claude -p` หนึ่ง turn หลังเจ้าของโปรเจกต์ login ใหม่ | 0 | `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1169 tests in 656.536s`, `OK (skipped=11)` |

## ข้อจำกัด

- เส้นทางใน runner (probe ใน preflight, การหยุดรายรอบ) ตรวจด้วย parser และ unit test ของ helper
  ไม่ได้จำลองการรัน runner ทั้งตัวกับ `claude` ที่ล้มเหลว
- ข้อความล้มเหลวที่ไม่รู้จัก ที่ exit 0 และไม่มีการเปลี่ยนแปลง ยังตรวจไม่ได้ เสีย verify หนึ่งรอบต่อรอบเหมือนเดิม

## งานต่อเนื่อง

เริ่มลูปใหม่ ลูปจะทำต่อที่ Work 302
