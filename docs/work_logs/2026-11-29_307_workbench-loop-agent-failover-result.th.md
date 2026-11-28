# ผล Work 307: สลับ agent อัตโนมัติ และรอแล้วทำต่อ สำหรับ Workbench Loop

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_307_workbench-loop-agent-failover-result.md`

แผน: `2026-11-29_307_workbench-loop-agent-failover-plan.md`

## ไฟล์ที่เปลี่ยน

- `auto-loop-workbench/tools/agent-health.ps1`: `Get-AgentFailureKind`, `Get-AgentRetryAt`, `Get-OutputTail`,
  pattern ของ limit และ login ของ Codex; `Get-AgentFailureReason` คงสัญญาจาก Work 301
- `auto-loop-workbench/tools/codex-lead.ps1` (ใหม่): `Get-CodexLeadAddendum`, `Test-CodexCommitRequest`
- `auto-loop-workbench/run-loop.ps1`: probe ของ Claude และ Codex ใน preflight, ตัวเลือก agent, รอบที่ Codex นำ,
  runner commit แทน Codex, รอแล้วทำต่อพร้อมตรวจ STOP และขยายงบเวลา, `-MaxWaitHours`, `Test-CommitMessageText`,
  เวลาแบบ invariant culture (เครื่องนี้ใช้ปฏิทินพุทธศักราช), เพิ่ม helper ใหม่เข้าไฟล์ที่ป้องกัน
- `auto-loop-workbench/tools/codex.sh`: exit 75 และ `.loop/codex-limit.txt` เมื่อ Codex ติด usage หรือ rate limit
- `auto-loop-workbench/PROMPT.md`, `PROMPT.th.md`: Claude ต้องทำอะไรเมื่อเจอ exit 75 และเมื่อตัวเองอาจถูกตัด
- `auto-loop-workbench/README.md`, `README.th.md`, `progress.md`, `progress.th.md`
- `tests/test_workbench_loop_failover.py` (ใหม่ 13 เทสต์)
- แผนและผลคู่นี้ ทั้งภาษาอังกฤษและไทย

## การตัดสินใจ

- **Claude ยังเป็นตัวนำ** เมื่อมีโควต้า เพราะเป็นผู้ตรวจ diff ของ Codex และติดตั้ง package Codex นำเฉพาะช่วงที่ Claude หมด
- **runner commit แทน Codex** การทดสอบใน sandbox แสดงว่า Codex เขียน `.git` ไม่ได้
  (`fatal: Unable to create '.../.git/index.lock': Permission denied`) runner commit เฉพาะไฟล์ที่ขอ เฉพาะเมื่อไม่มีไฟล์ที่ป้องกัน
  หรือ ignore ข้อความผ่านตัวตรวจเดียวกับ commit ของ Claude ไม่มีอะไรอื่นถูก stage `git diff --cached --check` สะอาด และ
  `verify.ps1 -RegressionOnly` ผ่าน ไม่เช่นนั้นจะไม่ commit อะไรและส่งเหตุผลให้ Codex ในรอบถัดไป
- **อ่านความล้มเหลวจากท้าย output** (15 บรรทัดสุดท้าย) และรอบที่มีงานและ exit 0 จะไม่ถูกนับว่าล้มเหลว
- **การรอขยายงบเวลา** `-MaxHours` จึงนับเฉพาะเวลาทำงาน
- crash ที่ไม่มีการเปลี่ยนแปลงยังหยุดลูป (exit 5) เหมือน Work 301

## คำสั่งและผล

| คำสั่ง | Exit | Output |
|---|---|---|
| `codex exec --sandbox workspace-write` สั่งให้ `git add` และ `git commit` ใน repo ทดลอง | 0 | คำสั่ง git ทั้งสอง fail: `index.lock: Permission denied`; ไม่มี commit |
| `echo "Reply with the single word OK." \| codex exec --sandbox read-only -` | 0 | `OK` |
| `python -m unittest tests.test_workbench_loop_failover tests.test_workbench_loop_agent_health` | 0 | `Ran 19 tests`, `OK` |
| PowerShell `Parser::ParseFile` กับ `run-loop.ps1`, `agent-health.ps1`, `codex-lead.ps1` | 0 | error 0 ทุกไฟล์ |
| `bash -n auto-loop-workbench/tools/codex.sh` | 0 | OK |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1233 tests in 534.540s`, `OK (skipped=11)` |

การรันเทสต์ครั้งแรก fail 7 เทสต์เพราะตัวช่วยของเทสต์ ไม่ใช่ helper `ConvertFrom-Json` แปลงวันที่ ISO เป็น `DateTime`,
PowerShell คลี่ array ที่ว่างหรือมีตัวเดียว และปฏิทินพุทธศักราชทำให้ปีที่ parse ได้กลายเป็น 1483 ตอนนี้ตัวช่วยส่งวันที่แบบเว้นวรรค,
คืน array ด้วย `,@(...)` และ parse กับพิมพ์ด้วย `InvariantCulture`

## ข้อจำกัด

- ยังไม่ได้รัน runner ทั้งตัวในสถานการณ์จำลองโควต้าหมด helper มี unit test และ runner ตรวจด้วย parser และการเชื่อมต่อของมัน
- ข้อความรีเซ็ตรูปแบบที่ไม่รู้จักจะรอ 30 นาที และรอซ้ำจนกว่า agent จะตอบได้
- item ที่ Codex นำและต้องใช้ package ใหม่ทำไม่เสร็จ Codex จะบันทึกความต้องการไว้และไปทำ item อื่น
- output ของ Codex อาจมีบรรทัดรบกวน (เช่น error ของ MCP transport `rmcp`) นับเฉพาะ pattern ของ limit และ login ที่ระบุไว้

## งานต่อเนื่อง

เริ่มลูปใหม่ ลำดับถัดไปคือ Work 306 (ตัวรัน `corridor_lap`)
