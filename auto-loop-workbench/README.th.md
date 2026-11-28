# Workbench Auto Loop (Claude + Codex)

ต้นฉบับภาษาอังกฤษ: `README.md`

ลูปที่ทำงานเองโดยไม่มีคนเฝ้าสำหรับ workbench ของงาน hackathon (Work 300) ใช้การออกแบบเดียวกับลูปวิจัยใน
`auto-loop/` (Work 148) แต่มี goal, ตัวตัดสิน และ branch ของตัวเอง ไม่แตะลูปวิจัย

```
run-loop.ps1 ──► claude -p (อ่าน PROMPT.md) ที่ root ของ repository
     ▲               ├─ วางแผน / ติดตั้ง dep / ดีบั๊ก / ตรวจงาน / commit  ← Claude
     │               └─ bash auto-loop-workbench/tools/codex.sh          ← Codex (ไม่มีเครือข่าย ไม่ stage ไม่ commit)
     │
     ├─ ตัวกัน: ไฟล์ที่ป้องกันไม่ถูกแก้, branch เดิม, ไม่เขียนประวัติใหม่, main ไม่ขยับ,
     │          ข้อความ commit ใหม่ทุกอันต้องตามกฎใน PROMPT.md
     └─ verify.ps1 ── Gate 1 ขอบเขตข้อมูลวัสดุ      Gate 4 build UI + unit test
                      Gate 2 เทสต์ทั้ง repository    Gate 5 e2e ของ UI (Playwright บน Edge)
                      Gate 3 acceptance ของ API     ผ่านทั้งหมด + tree สะอาด → หยุด
```

## ไฟล์

| ไฟล์ | หน้าที่ | ผู้แก้ |
|---|---|---|
| `GOAL.md` | goal และสัญญา API/UI | มนุษย์ |
| `acceptance/` | สัญญาในรูปเทสต์ที่รันได้ (ชุดทดสอบ API ภาษา Python, สเปก Playwright) | มนุษย์ |
| `verify.ps1` | ตัวตัดสิน: คืนค่า 0 = เสร็จ; `-RegressionOnly` = Gate 1-2 | มนุษย์ |
| `PROMPT.md` | คำสั่งให้ Claude ทุกรอบ รวมกฎข้อความ commit และกฎ bug report | มนุษย์ |
| `run-loop.ps1`, `tools/codex.sh` | runner และสะพานไป Codex | มนุษย์ |
| `progress.md` | ความจำระหว่างรอบ มีหัวข้อ Bugs (ถูก commit) | agent |
| `.loop/` | log แต่ละรอบ, log ของ Codex, ผล verify ล่าสุด, ประวัติ, ร่างข้อความ commit | runner (ถูก gitignore) |

แผนที่ลูปทำตามคือ `docs/plans/workbench_ui_v1/PLAN.md`

## สิ่งที่ต้องมี (ครั้งเดียว)

- CLI `claude` และ `codex` ที่ login แล้ว (`claude` แล้ว `/exit`; `codex login`)
- Python ที่มี `fastapi`, `httpx`, `uvicorn` (และ `anthropic` สำหรับ assistant ตัวจริง), Node.js กับ npm
  และ Microsoft Edge

## การรัน

```
pwsh -File auto-loop-workbench/run-loop.ps1 -PreflightOnly            # ตรวจอย่างเดียว ไม่เริ่ม agent
pwsh -File auto-loop-workbench/run-loop.ps1 -MaxIterations 20 -MaxHours 8
```

runner ต้องเริ่มบน branch `loop/workbench-ui`

- **หยุด:** สร้างไฟล์ `auto-loop-workbench/STOP` หรือกด Ctrl+C
- **agent ทำงานไม่ได้ (exit code 5, Work 301):** runner ส่ง probe ไปที่ `claude -p` ก่อน verify รอบแรก และตรวจทุกรอบ
  ที่ไม่มีการเปลี่ยนแปลง ถ้าเจอ login error, usage หรือ rate limit, หรือ agent exit ไม่เป็นศูนย์ ลูปจะหยุดและเขียนบรรทัด
  `STOPPED:` ลง `.loop/history.txt` ให้แก้สาเหตุ (ถ้า login error ให้รัน `claude` แล้ว `/login`) แล้วเริ่มลูปใหม่
- **สลับเมื่อโควต้าหมด (Work 307):** Claude เป็นตัวนำ ถ้า Codex โควต้าหมด `tools/codex.sh` exit 75 และ Claude เขียนโค้ดเอง
  ถ้า Claude หมด runner ให้ Codex เป็นตัวนำในรอบนั้น Codex เขียนคำขอ commit ไว้ใน `.loop/codex-commit/` แล้ว runner
  ตรวจคำขอ รัน `verify.ps1 -RegressionOnly` และ commit ให้ ถ้าหมดทั้งสอง runner รอจนถึงเวลารีเซ็ตที่เร็วที่สุดที่อ่านได้
  (ค่าเริ่มต้น 30 นาที) ตรวจ STOP ทุกนาที ขยายงบเวลาเท่ากับเวลาที่รอ แล้วทำต่อ agent ที่ login ไม่ผ่านจะไม่ถูกใช้ตลอดการรันนั้น
  `-MaxWaitHours` (ค่าเริ่มต้น 168) จำกัดการรอแต่ละครั้ง (exit 6) `history.txt` บันทึกบรรทัด `AGENT-LIMIT`, `WAIT`,
  `RESUME`, `RUNNER-COMMIT` และ `CODEX-COMMIT-REJECTED`
- **ติดตาม:** `auto-loop-workbench/progress.md`, `git log`, `auto-loop-workbench/.loop/iter-*.log`,
  `auto-loop-workbench/.loop/history.txt`
- **บั๊ก:** `docs/problem_reports/` และหัวข้อ Bugs ใน `progress.md`
- **ตรวจงาน:** ทุกรอบเป็น commit ปกติที่อธิบายละเอียดบน branch ของลูป ให้ตรวจก่อน merge อะไรเข้า `main`

## ค่าใช้จ่ายและความปลอดภัย

- ทุกรอบใช้งบทั้ง Claude และ OpenAI จำกัดด้วย `-MaxIterations`, `-MaxHours` และ `-MaxTurnsPerIteration`
- Gate 2 รันเทสต์ทั้ง repository (หลายนาที) ก่อน commit ทุกครั้ง
- Codex รันด้วย `--sandbox workspace-write` และไม่มีเครือข่าย Claude เป็นผู้ติดตั้ง package โดยระบุเวอร์ชันแน่นอน
- Workbench เป็นเครื่องมือระดับ Level-0 การผ่าน gate ไม่ใช่การ validate ทางฟิสิกส์
