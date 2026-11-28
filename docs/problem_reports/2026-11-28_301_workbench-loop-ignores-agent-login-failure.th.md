# รายงานปัญหา: Workbench Loop ไม่สนใจเมื่อ agent login ไม่ผ่าน

สถานะ: Resolved (Work 301)

ต้นฉบับภาษาอังกฤษ: `2026-11-28_301_workbench-loop-ignores-agent-login-failure.md`

## ปัญหา

`auto-loop-workbench/run-loop.ps1` วนรอบต่อไปทั้งที่ agent แบบ headless เริ่มทำงานไม่ได้ ทุกรอบพิมพ์แค่

```
Failed to authenticate: OAuth session expired and could not be refreshed
```

จากนั้น runner รัน `verify.ps1` เต็มชุด (ประมาณ 10 นาที) แล้วเริ่มรอบถัดไป รอบที่ 1 ถึง 9
(2026-11-28 20:10 ถึง 21:33) ไม่มี commit และไม่มีการเปลี่ยนแปลง: `history.txt` แสดง
`commits=0 dirty=False verify=3` ทุกรอบ

## พบได้อย่างไร

เจ้าของโปรเจกต์ขออัปเดตสถานะ เทอร์มินัลของลูปและ `auto-loop-workbench/.loop/iter-001.log` ถึง
`iter-009.log` มีแค่ข้อความ login error

## เกิดใน

`a468cfd` (Work 300) runner ส่ง prompt ให้ `claude -p` แต่ไม่ตรวจ exit status หรือ output เลย
preflight ตรวจแค่ว่ามีคำสั่ง `claude` ไม่ได้ตรวจว่า login ได้

## ผลกระทบ

- เสียเวลาประมาณ 90 นาที และรัน verify เต็มชุดเปล่าไป 9 ครั้ง
- ไม่มีงาน workbench เกิดขึ้น ไม่มีโค้ดผิดถูก commit
- ถ้าปล่อยไว้ ลูปจะใช้งบเวลา 8 ชั่วโมงหมดแบบเดียวกัน

## สาเหตุ

ไม่มีการตรวจสุขภาพของ agent ทั้งก่อนรอบแรกและหลังการเรียก `claude -p` แต่ละครั้ง

## วิธีแก้

Work 301:

- ไฟล์ใหม่ `auto-loop-workbench/tools/agent-health.ps1` มีฟังก์ชัน
  `Get-AgentFailureReason -Output <text> -ExitCode <int>` คืนเหตุผลเมื่อเจอ login หรือ authentication
  error, ข้อความ usage หรือ rate limit, หรือ exit ไม่เป็นศูนย์ และคืนสตริงว่างในกรณีอื่น
- preflight ส่ง probe หนึ่ง turn ไปที่ `claude -p` ก่อน verify รอบแรกที่ช้า และหยุดด้วย exit code 5 ถ้า probe ไม่ผ่าน
- หลังทุกรอบที่ไม่มี commit และไม่มีการเปลี่ยนแปลง runner ตรวจ output และ exit code ของ agent ก่อนรัน verify
  ถ้าล้มเหลวจะเขียน `STOPPED:` ลง `history.txt` และออกด้วย exit code 5
- เพิ่ม helper ใหม่เข้าไปในรายการไฟล์ที่ป้องกัน

## Regression test

`tests/test_workbench_loop_agent_health.py` ส่งบรรทัด error ข้างบน (และกรณีอื่น) ให้
`Get-AgentFailureReason` ผ่าน `pwsh` เทสต์นี้ fail ก่อนแก้เพราะยังไม่มี helper และจะถูกข้ามเมื่อไม่มี `pwsh`
