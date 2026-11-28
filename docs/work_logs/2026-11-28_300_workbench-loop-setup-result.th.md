# ผล Work 300: แผน Workbench UI และ Auto-Loop ของงานนี้

สถานะ: Completed

ต้นฉบับภาษาอังกฤษ: `2026-11-28_300_workbench-loop-setup-result.md`

แผน: `2026-11-28_300_workbench-loop-setup-plan.md`

## ไฟล์ที่เปลี่ยน

- `docs/plans/workbench_ui_v1/PLAN.md`, `PLAN.th.md` (ใหม่)
- `auto-loop-workbench/GOAL.md`, `GOAL.th.md`, `PROMPT.md`, `PROMPT.th.md`,
  `README.md`, `README.th.md`, `progress.md`, `progress.th.md`,
  `run-loop.ps1`, `verify.ps1`, `tools/codex.sh`, `.gitignore` (ใหม่)
- `auto-loop-workbench/acceptance/test_workbench_api.py` (ใหม่ 14 เทสต์)
- `auto-loop-workbench/acceptance/e2e/playwright.config.ts`, `workbench.spec.ts` (ใหม่ 5 เทสต์)
- `.gitignore`: `node_modules/`, `ui/e2e-acceptance/`, `ui/test-results/`, `ui/playwright-report/`
- แผนและผลคู่นี้ ทั้งภาษาอังกฤษและไทย

## การตัดสินใจ

- **ลูปแยก branch แยก** `auto-loop-workbench/` และ `loop/workbench-ui` ไม่แตะลูปวิจัยใน `auto-loop/`
  และเพิ่มลูปวิจัยเข้าไปในรายการไฟล์ที่ป้องกันของลูป workbench
- **ต้นแบบหน้าตา** รูปแบบ layout ของ CAD แบบ parametric ของ Autodesk Fusion (ใช้ร่วมกับ SolidWorks และ
  Inventor) ลอกเฉพาะ layout ไม่ใช้ทรัพย์สินของผู้ผลิต สถิติการใช้งานที่เปิดเผยไม่น่าเชื่อถือพอจะจัดอันดับโปรแกรมได้
  จึงเลือก Fusion เพราะนักเรียนคุ้นเคยและมีโมเดล workspace แบบ Design/Simulation
- **ค่าเริ่มต้นของคำถามที่ยังไม่ได้คำตอบ** (เจ้าของโปรเจกต์ยังไม่ตอบ): เว็บแอปบนเครื่องแทน desktop app,
  ส่วน AI ทั้งสองแบบ (optimizer และ Claude assistant), study แรกในเดโมคือ `full_race` และ `corridor_lap`
- **สัญญาทดสอบเฉพาะพฤติกรรมภายนอก** (HTTP API, `data-testid`) ลูปจึงออกแบบภายในได้อิสระ
- **ข้อความ commit** ถูกตรวจโดย runner (`Test-CommitMessage`) หัวข้อที่บอกแค่ชื่อลูปหรือตัวนับ หัวข้อที่มี
  น้อยกว่าหกคำ หรือ body ที่ไม่มี `Summary:`, `Changes:` และ `Validation:` จะทำให้ลูปหยุด
- **บั๊กในงานที่ commit แล้ว** ต้องทำก่อน แต่ละตัวมี problem report สองภาษา, work item สำหรับแก้แยกต่างหาก
  พร้อม regression test, บรรทัด `Bug report:` ใน body ของ commit และรายการในหัวข้อ Bugs ของ `progress.md`
- **Codex ไม่มีเครือข่าย** Claude เป็นผู้ติดตั้ง package โดยระบุเวอร์ชันแน่นอน
- **เลข work เริ่มที่ 300** เพื่อไม่ให้ชนกับลูปวิจัย

## คำสั่งและผล

| คำสั่ง | Exit | Output |
|---|---|---|
| `python -m py_compile auto-loop-workbench/acceptance/test_workbench_api.py` | 0 | OK |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 1 | ตามคาด: `ModuleNotFoundError: No module named 'formula_ultimate.workbench'` |
| PowerShell `Parser::ParseFile` กับ `run-loop.ps1`, `verify.ps1` | 0 | parse error 0 ทั้งสองไฟล์ |
| `bash -n auto-loop-workbench/tools/codex.sh` | 0 | OK |
| `Test-CommitMessage` กับ `e06ece2`, `9517089` และตัวอย่าง `Auto 1 (Work 301)` | n/a | ถูกปฏิเสธทั้งหมด; ข้อความ commit ของ item นี้ผ่าน |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1163 tests in 623.227s`, `OK (skipped=11)` |

`run-loop.ps1 -PreflightOnly` ต้องใช้ tree ที่สะอาด จึงรันทันทีหลัง commit นี้ ผลรายงานในการส่งมอบงาน
ถ้า fail จะเปิด work item ใหม่

## ข้อจำกัด

- ยังไม่มีโค้ด workbench Gate 3, 4 และ 5 fail ตามที่ออกแบบไว้
- สเปก e2e ยังไม่ได้รันกับ UI จริง ถ้าพบว่าสัญญาผิดภายหลัง จะนับเป็นบั๊กของ Work 300 และทำตามกฎ bug report
- catalogue สนามจริงยังไม่มีรูปทรงเส้นกลางสนาม lap แบบ closed-loop จึงรันได้บน corridor สังเคราะห์เท่านั้น
- ผลทุกชิ้นของ workbench เป็น Level-0

## งานต่อเนื่อง

Work 301 เป็นต้นไป ลูปเป็นผู้ทำ:
`pwsh -File auto-loop-workbench/run-loop.ps1 -MaxIterations 20 -MaxHours 8`
