# รายงานปัญหา: การทดสอบ Markdown สองภาษาสแกน `ui/node_modules`

ต้นฉบับภาษาอังกฤษ: `2026-11-29_312_bilingual-test-scans-ui-node-modules.md`

Status: Resolved (Work 321, session ของเจ้าของ, 2026-11-29)

การแก้: เพิ่ม `node_modules` ใน `excluded_parts` ของเทสต์ Markdown สองภาษา ตรวจโดยมี `ui/node_modules` อยู่:
`pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` exit 0
ดู `docs/work_logs/2026-11-29_321_gate2-runner-environment-fixes-result.md`

## ปัญหา

`tests/test_repository_contract.py::RepositoryContractTests::test_every_english_markdown_has_a_thai_companion`
ไล่ทั้ง checkout ด้วย `ROOT.rglob("*.md")` และยกเว้นเฉพาะ `.agents`, `.git`,
`.tools`, `.venv`, `artifacts`, `cadquery-contrib-master`, `runs` และ
`*.egg-info` เมื่อติดตั้ง dependency ของ UI ใน `ui/node_modules/` (ถูก
gitignore และจำเป็นสำหรับ Gate 4 และ 5) การทดสอบจะพบ README และ changelog
ของแพ็กเกจภายนอก และล้มเหลวหนึ่งครั้งต่อไฟล์:

```
FAIL: test_every_english_markdown_has_a_thai_companion (...) (english='ui\\node_modules\\@babel\\code-frame\\README.md')
...
Ran 1272 tests in 573.980s
FAILED (failures=177, skipped=11)
Gate 2 FAILED (exit 1)
```

## พบได้อย่างไร

Work 312 ติดตั้งแพ็กเกจ UI (`npm --prefix ui install --save-exact`) และรัน
`verify.ps1` เต็ม (`artifacts/verify312.txt`) ความล้มเหลวทั้ง 177 รายการมาจาก
การทดสอบนี้ตัวเดียว หนึ่ง subtest ต่อไฟล์ Markdown ของ vendor

## เกิดขึ้นใน

ความขัดแย้งมาจากสองส่วนที่ commit แล้วและถูกต้องเมื่อแยกกัน: การทดสอบ
(`6b2d4cd`, bootstrap โปรเจกต์) และเป้าหมายกับแผนของ workbench (`a468cfd`,
Work 300) ที่ต้องมี `ui/node_modules/` ใน checkout นี้สำหรับ Gate 4 และ 5
ขณะที่ Gate 2 รันบน tree เดียวกัน

## ผลกระทบ

เมื่อมี `ui/node_modules/` Gate 2 ล้มเหลวเสมอ `verify.ps1` จึงไม่มีทาง exit 0
และสถานะ "done" ของเป้าหมายไปไม่ถึง tree ที่ track อยู่ไม่มีปัญหา: เมื่อไม่มี
`ui/node_modules/` (checkout สะอาดหรือ CI) Gate 2 ผ่าน

## สาเหตุราก

รายการยกเว้นของการทดสอบเกิดก่อนมีเครื่องมือ Node.js และไม่มี `node_modules`
Markdown ของแพ็กเกจภายนอกไม่ใช่เอกสารที่โปรเจกต์ดูแล กฎสองภาษาใน `AGENTS.md`
จึงไม่ครอบคลุม

ทางเลี่ยงที่ลองใน Work 312:

- directory junction ไปยัง `artifacts/`: Python 3.14 `Path.rglob` เข้าไปใน
  junction (probe `artifacts/junction312/probe.py`: พบ README หลัง junction)
- directory symlink จริง (ซึ่ง `rglob` ไม่ตาม): สร้างไม่ได้ ได้ `WinError 1314`
  (ไม่มีสิทธิ์) ในสภาพแวดล้อมนี้

## การแก้ไข

ต้องให้เจ้าของโปรเจกต์ทำ เพราะการทดสอบถูกป้องกัน ข้อแนะนำ: เพิ่ม
`"node_modules"` ใน `excluded_parts` ของการทดสอบ ทางเลือก: อนุญาตให้ loop
แก้เฉพาะจุดนั้น

ขั้นตอนชั่วคราว (ตั้งแต่ Work 312 บันทึกใน `progress.md`): รัน Gate 1 และ 2
โดยย้าย `ui/node_modules` ไปที่ `artifacts/ui-node_modules-parked` แล้วย้าย
กลับสำหรับ Gate 4 และ 5 วิธีนี้ตรวจเฉพาะ tree ที่ track และไม่แก้การทดสอบใด
ไม่ทำให้ verify เต็มของ runner ผ่าน

## การทดสอบถดถอย

การทดสอบเดิมเป็นการทดสอบถดถอยเมื่อยกเว้น `node_modules` แล้ว: ต้องผ่านเมื่อ
ติดตั้ง `ui/node_modules/`
