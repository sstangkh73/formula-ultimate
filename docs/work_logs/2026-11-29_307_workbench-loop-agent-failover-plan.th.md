# แผน Work 307: สลับ agent อัตโนมัติ และรอแล้วทำต่อ สำหรับ Workbench Loop

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-29_307_workbench-loop-agent-failover-plan.md`

## วัตถุประสงค์

คำขอของเจ้าของ (2026-11-29): ถ้า agent ตัวใดตัวหนึ่ง (Claude หรือ Codex) โควต้าหมด อีกตัวรับงานที่เหลือต่อ
ถ้าหมดทั้งสองตัว ลูปรอจนโควต้ารีเซ็ตแล้วทำต่อเอง

## การออกแบบ

- **Claude นำ, Codex หมด:** `tools/codex.sh` จับ usage หรือ rate limit ของ Codex ได้ พิมพ์
  `CODEX_UNAVAILABLE: <เหตุผล>` และ exit 75 runner บอก Claude ใน loop context ด้วยเมื่อรู้ว่า Codex หมด
  PROMPT ข้อ 6: เมื่อเจอ exit 75 ให้ Claude เขียนโค้ดเองทันทีและบันทึกไว้
- **Claude หมด, Codex นำ:** runner รัน `codex exec --sandbox workspace-write` ด้วย PROMPT และส่วนเสริมสำหรับตัวนำ
  Codex เขียน `.git` ไม่ได้ (ตรวจแล้ว: `index.lock: Permission denied`) จึงเขียนคำขอ commit
  (`.loop/codex-commit/files.txt` และ `message.txt`) runner ตรวจคำขอ (ไฟล์มีการเปลี่ยนจริง ไม่ใช่ไฟล์ที่ป้องกัน
  ไม่ใช่ไฟล์ที่ ignore และข้อความผ่านตัวตรวจ commit) รัน `verify.ps1 -RegressionOnly` แล้ว stage เฉพาะไฟล์เหล่านั้นและ commit
  ถ้าคำขอไม่ผ่าน จะรายงานกลับไปในรอบถัดไปและไม่ commit อะไร
- **หมดทั้งสอง:** runner หลับจนถึงเวลารีเซ็ตที่เร็วที่สุดที่อ่านได้จากข้อความของ agent (`resets 12:40am`,
  `try again in 2 hours 15 minutes`, `try again at 3:05 PM`; ค่าเริ่มต้น 30 นาที; บวกเผื่อ 2 นาที) ตรวจไฟล์ STOP
  ทุกนาที ขยายงบเวลาเท่ากับเวลาที่หลับ แล้วทำต่อ `-MaxWaitHours` (ค่าเริ่มต้น 168) จำกัดการรอแต่ละครั้ง
- **login ไม่ผ่าน** ไม่รอ agent ที่ login ไม่ผ่านจะไม่ถูกใช้ตลอดการรันนั้น ถ้าไม่เหลือ agent เลย runner exit 5
- ข้อความ limit หรือ login ในบรรทัดท้ายของ output ถูกตรวจแม้รอบนั้นจะมีการเปลี่ยนแปลงค้างไว้ งานที่ถูกตัดกลางคันจึงส่งต่อให้อีกตัว

## ขอบเขต

- `auto-loop-workbench/tools/agent-health.ps1`: `Get-AgentFailureKind` (`login`, `limit`, `crash`, ว่าง),
  `Get-AgentRetryAt`, pattern ของ limit ทั้งสอง agent `Get-AgentFailureReason` คงสัญญาเดิม
- `auto-loop-workbench/tools/codex-lead.ps1` (ใหม่): ข้อความส่วนเสริมสำหรับตัวนำ และ `Test-CodexCommitRequest`
- `auto-loop-workbench/run-loop.ps1`: ตัวเลือก agent, รอบที่ Codex นำ, runner commit แทน Codex, รอแล้วทำต่อ,
  probe ทั้งสองตัวใน preflight, `-MaxWaitHours`, ตรวจข้อความ commit จากข้อความ
- `auto-loop-workbench/tools/codex.sh`: exit 75 เมื่อ Codex ติด limit
- `auto-loop-workbench/PROMPT.md` (+ `.th.md`), `README.md` (+ `.th.md`)
- เทสต์ใหม่ `tests/test_workbench_loop_failover.py`
- `auto-loop-workbench/progress.md` (+ `.th.md`)

## การตรวจสอบ

1. `python -m unittest tests.test_workbench_loop_failover tests.test_workbench_loop_agent_health`
2. PowerShell parser: error 0 ในไฟล์ `.ps1` ที่แก้ทุกไฟล์; `bash -n` กับ `codex.sh`
3. `codex exec -` อ่าน prompt จาก stdin ได้ (งานทดสอบสั้นๆ)
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` คืนค่า 0

## ความเสี่ยง

- runner ต้อง commit เองในโหมด Codex นำ ซึ่ง Work 300 เคยห้ามไว้ commit จะเกิดหลังผ่านการตรวจเดียวกับที่ commit ของ Claude ต้องผ่าน
- ข้อความรีเซ็ตอาจมีรูปแบบที่ตัวอ่านไม่รู้จัก จะใช้ค่าเริ่มต้น 30 นาทีและรอซ้ำ
- Codex ไม่มีเครือข่าย item ที่ Codex นำและต้องใช้ package ใหม่จะทำไม่เสร็จ ส่วนเสริมบอกให้เลือก item อื่นและบันทึกความต้องการไว้

## สิ่งที่ไม่ทำ

- ไม่แก้ gate ของ verify, acceptance test หรือ GOAL
- ไม่มีโค้ดฟีเจอร์ของ workbench
